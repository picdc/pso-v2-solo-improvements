#!/usr/bin/env python3
"""Find sites that dispatch through a vtable at slot 15 (offset 0x3C) —
these call FUN_0x8C04AC84 (EXP-add) when the target class is a player.

SH-4 vtable dispatch pattern:
  mov.l @(0, rThis), rVT       ; 0x6Xy0 where X=VT reg, Y=This reg (disp=0 → low nibble 0)
                                ; OR 0x61X0 for specific reg encoding
                                ; General form: 0x6NM0 = mov.l @Rm, Rn (disp=0)
  mov.l @(0x3C, rVT), rFn       ; 0x5NMF (N=Fn reg, M=VT reg, F=disp/4=15)
  jsr @rFn                       ; 0x4N0B (N=Fn reg)

We'll scan for the pair:
  mov.l @(0x3C, Rm), Rn  [0x5NMF]  followed shortly by  jsr @Rn  [0x4N0B]
with same Rn.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000


def u16(data, off):
    return struct.unpack_from('<H', data, off)[0]


def u32(data, off):
    return struct.unpack_from('<I', data, off)[0]


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    matches = []
    for i in range(0, len(data) - 16, 2):
        inst = u16(data, i)
        # mov.l @(0x3C, Rm), Rn  = 0x5NMF
        if (inst & 0xF00F) != 0x500F:
            continue
        rn = (inst >> 8) & 0xF
        rm = (inst >> 4) & 0xF

        # Look for jsr @Rn within 8 instructions (16 bytes)
        jsr_inst = 0x400B | (rn << 8)  # 0x4N0B
        found_jsr = False
        for j in range(2, 20, 2):
            if i + j + 2 > len(data):
                break
            nxt = u16(data, i + j)
            if nxt == jsr_inst:
                found_jsr = True
                jsr_off = j
                break
        if not found_jsr:
            continue

        matches.append((BASE + i, rm, rn, jsr_off))

    print(f'Found {len(matches)} vtable-slot-15 dispatch sites\n')
    for va, rm, rn, jd in matches[:200]:
        print(f'  0x{va:08X}: mov.l @(0x3C, r{rm}), r{rn} ; ... ; jsr @r{rn} (+{jd})')


if __name__ == '__main__':
    main()
