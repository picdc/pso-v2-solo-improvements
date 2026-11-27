#!/usr/bin/env python3
"""V2 scan — also handles offsets > 0x3C via literal pool + @(R0, Rm) addressing.

Form B (large offset):
  mov.l @(pc+literal), rX      ; rX = OFFSET (from literal pool)
  mov.l @(rX, rBase), rVal     ; rVal = *(rBase + rX)
  [arithmetic on rVal]
  mov.l rVal, @(rX, rBase)     ; store back

SH-4 opcodes:
  mov.l @(disp,pc), Rn       = 0xDnII
  mov.l @(R0, Rm), Rn        = 0x0NME
  mov.l Rm, @(R0, Rn)        = 0x0NM6

We search for:
  w1 = mov.l @(R0, Rm), Rn   [load via offset register]
  w2 = arithmetic: add/sub
  w3 = mov.l Rm, @(R0, Rn)   [store via same offset register, same base]

For each match, try to resolve the literal that's been loaded into r0,
by scanning backward a few instructions for `mov.l @(pc+), r0` = 0xD0II.

Note: r0 in SH-4 has special role — often used as an index register.
This pattern matches the structure we saw in FUN_8c02bac0 (no-weapon-drop
setter), which used offset 0x350.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000


def u16(data, off):
    return struct.unpack_from('<H', data, off)[0]


def u32(data, off):
    return struct.unpack_from('<I', data, off)[0]


def resolve_literal_load(data, va_of_mov_to_r0):
    """Given the VA of a `mov.l @(pc+disp), r0` instruction (0xD0II),
    return the literal value that r0 is loaded with."""
    off = va_of_mov_to_r0 - BASE
    inst = u16(data, off)
    if (inst & 0xFF00) != 0xD000:
        return None
    disp = inst & 0xFF
    target = ((va_of_mov_to_r0 + 4) & ~3) + disp * 4
    toff = target - BASE
    if 0 <= toff < len(data) - 4:
        return u32(data, toff)
    return None


def scan():
    with open(BIN, 'rb') as f:
        data = f.read()

    matches = []

    for i in range(0x10000, 0x200000, 2):
        # Look at 3 consecutive instructions
        w1 = u16(data, i)
        w2 = u16(data, i + 2)
        w3 = u16(data, i + 4)

        # w1: mov.l @(R0, Rm), Rn  = 0x0NME
        if (w1 & 0xF00F) != 0x000E:
            continue
        n1 = (w1 >> 8) & 0xF
        m1 = (w1 >> 4) & 0xF

        # w3: mov.l Rm, @(R0, Rn)  = 0x0NM6
        if (w3 & 0xF00F) != 0x0006:
            continue
        n3 = (w3 >> 8) & 0xF  # stored-to base reg
        m3 = (w3 >> 4) & 0xF  # stored reg

        # Same base, and loaded-reg == stored-reg == n1
        if m1 != n3 or m3 != n1:
            continue

        # w2: arithmetic on n1 (add rX, rN1)
        if (w2 & 0xF00F) != 0x300C:
            continue
        if ((w2 >> 8) & 0xF) != n1:
            continue
        r_delta = (w2 >> 4) & 0xF

        # Try to find the literal load to r0 just before (within 4 instructions)
        literal = None
        for back in range(2, 16, 2):
            prev_va = BASE + i - back
            prev_off = prev_va - BASE
            if prev_off < 0:
                break
            prev_inst = u16(data, prev_off)
            if (prev_inst & 0xFF00) == 0xD000:
                lit = resolve_literal_load(data, prev_va)
                if lit is not None and lit < 0x100000:
                    literal = lit
                    break

        va = BASE + i
        matches.append((va, m1, n1, r_delta, literal))

    return data, matches


def main():
    data, matches = scan()
    print(f'Found {len(matches)} "field += delta" patterns (form_b — large offset)\n')

    # Show all, grouped by literal offset
    from collections import Counter
    lit_counts = Counter(m[4] for m in matches if m[4] is not None)
    print('Offset literal distribution (most common first):')
    for lit, cnt in lit_counts.most_common(20):
        print(f'  offset 0x{lit:03X}: {cnt} occurrences')
    print()

    # Print details for each match with resolved literal
    print(f'Detailed matches with resolved offsets:')
    # Sort by literal for grouping
    matches_sorted = sorted(matches, key=lambda m: (m[4] if m[4] is not None else 999999))
    for va, rbase, rval, rdelta, lit in matches_sorted:
        lit_str = f'0x{lit:03X}' if lit is not None else '?'
        print(f'  0x{va:08X}: @(r0={lit_str}, r{rbase}), r{rval} += r{rdelta}')


if __name__ == '__main__':
    main()
