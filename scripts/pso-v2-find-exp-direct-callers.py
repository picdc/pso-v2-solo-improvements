#!/usr/bin/env python3
"""Find direct callers of FUN_0x8C04AC84 (EXP-add).

Since this function is called through:
  mov.l @(pc+disp), rX    ; rX = 0x8C04AC84
  jsr @rX

We scan for `mov.l @(pc+), rX` loading value 0x8C04AC84 within 16 bytes of a jsr.

Also check bsr (direct branch-to-subroutine) with 12-bit signed displacement.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000
TARGET = 0x8C04AC84


def u16(data, off):
    return struct.unpack_from('<H', data, off)[0]


def u32(data, off):
    return struct.unpack_from('<I', data, off)[0]


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    # Pattern 1: literal load followed by jsr
    print(f'Scanning for literal loads of 0x{TARGET:08X} followed by jsr...\n')
    direct_call_sites = []
    for i in range(0, len(data) - 18, 2):
        inst = u16(data, i)
        # mov.l @(disp, pc), rN  = 0xDNxx (where N=0..F is dest reg, xx=disp/4)
        if (inst & 0xF000) != 0xD000:
            continue
        dest_reg = (inst >> 8) & 0xF
        disp = inst & 0xFF
        lit_target = ((BASE + i + 4) & ~3) + disp * 4
        lit_off = lit_target - BASE
        if lit_off < 0 or lit_off + 4 > len(data):
            continue
        lit = u32(data, lit_off)
        if lit != TARGET:
            continue
        # Look for `jsr @rX` with matching reg within 16 bytes
        jsr_inst = 0x400B | (dest_reg << 8)
        for j in range(2, 20, 2):
            if i + j + 2 > len(data):
                break
            nxt = u16(data, i + j)
            if nxt == jsr_inst:
                direct_call_sites.append((BASE + i, dest_reg, j))
                break

    print(f'Found {len(direct_call_sites)} direct call sites:')
    for va, reg, gap in direct_call_sites:
        print(f'  0x{va:08X}: mov.l @(pc+), r{reg} = 0x8C04AC84 ; ... ; jsr @r{reg} (+{gap})')

    # Pattern 2: bsr (SH-4 relative call, 12-bit disp)
    # opcode 0xBNNN where N is 12-bit signed disp
    print(f'\nScanning for BSR instructions that target 0x{TARGET:08X}...')
    bsr_sites = []
    for i in range(0, len(data) - 2, 2):
        inst = u16(data, i)
        if (inst & 0xF000) != 0xB000:
            continue
        disp = inst & 0xFFF
        if disp & 0x800:
            disp -= 0x1000
        target = (BASE + i) + 4 + disp * 2
        if target == TARGET:
            bsr_sites.append(BASE + i)

    print(f'Found {len(bsr_sites)} BSR sites:')
    for va in bsr_sites:
        print(f'  0x{va:08X}: bsr 0x{TARGET:08X}')


if __name__ == '__main__':
    main()
