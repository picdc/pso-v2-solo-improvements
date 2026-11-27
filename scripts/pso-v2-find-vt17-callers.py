#!/usr/bin/env python3
"""Find callers of 0x8C02B258 (player's add_exp wrapper) via vtable slot 17 (offset 0x44).

Dispatch pattern:
  mov.l @(0x18, rThis), rVT   ; 0x5N46 (disp/4=6) for offset 0x18
  mov.l @(0x44, rVT), rFn     ; 0x5NMD with D = 0x44/4 = 0x11
  jsr @rFn                     ; 0x4N0B
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000


def u16(data, off):
    return struct.unpack_from('<H', data, off)[0]


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    matches = []
    # Pattern: mov.l @(0x44, Rm), Rn  = 0x5NM1 where D=0x44/4=0x11=17, low nibble = 0x1,
    # but SH-4 mov.l disp is encoded as a 4-bit field, so max disp = 0x3C. 0x44 is OUT OF RANGE.

    # For offset > 0x3C, the compiler uses:
    #   mov.l @(pc+), r0        ; r0 = offset
    #   mov.l @(r0, rVT), rFn   ; 0x0NME
    # Then jsr @rFn.

    # So scan: find a `mov.l @(pc+), r0` loading 0x44, followed closely by
    # `mov.l @(r0, rVT), rFn` (0x0NME) and `jsr @rFn`.
    for i in range(0, len(data) - 20, 2):
        inst = u16(data, i)
        # mov.l @(disp, pc), r0  = 0xD0xx
        if (inst & 0xFF00) != 0xD000:
            continue
        disp = inst & 0xFF
        lit_target = ((BASE + i + 4) & ~3) + disp * 4
        lit_off = lit_target - BASE
        if lit_off < 0 or lit_off + 4 > len(data):
            continue
        lit = struct.unpack_from('<I', data, lit_off)[0]
        if lit != 0x44:
            continue
        # Next: mov.l @(r0, rVT), rFn within 8 insts
        for j in range(2, 16, 2):
            if i + j + 2 > len(data):
                break
            nxt = u16(data, i + j)
            if (nxt & 0xF00F) == 0x000E:  # mov.l @(r0, Rm), Rn
                rn = (nxt >> 8) & 0xF
                # Then jsr @rn
                for k in range(j + 2, j + 16, 2):
                    if i + k + 2 > len(data):
                        break
                    jsr = u16(data, i + k)
                    if jsr == (0x400B | (rn << 8)):
                        matches.append((BASE + i, rn, j, k - j))
                        break
                break

    print(f'Found {len(matches)} candidate sites for vtable-slot-17 (0x44) dispatch:\n')
    for va, rn, d1, d2 in matches[:200]:
        print(f'  0x{va:08X}: mov.l #0x44, r0 ; +{d1}=mov.l @(r0,rVT), r{rn} ; +{d2}=jsr @r{rn}')


if __name__ == '__main__':
    main()
