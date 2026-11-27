#!/usr/bin/env python3
"""Scan for SH-4 'field += delta' pattern on plausible EXP offsets.

The EXP award code should look roughly like:
  mov.l @(OFFSET, r_this), r_val   ; load current EXP
  add   r_delta, r_val               ; add delta
  mov.l r_val, @(OFFSET, r_this)    ; store back

We scan the binary for this 3-instruction pattern with:
 - Same r_this register and same disp in load/store
 - r_val is the target of load, source of store
 - r_delta adds into r_val

Two forms are checked:
 (a) Short disp (<=0x3C): using `mov.l @(d*4, Rm), Rn` (0x5nmd)
 (b) Zero disp with pre-computed address: `mov.l @Rm, Rn` (0x6nm2)

We filter output by function size (prefer smaller functions, likely
simple accessors), and by offset (ignoring 0x00 and 0x04 which are
noise for list traversal).
"""

from pathlib import Path
import struct
from collections import Counter, defaultdict

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000


def scan():
    with open(BIN, 'rb') as f:
        data = f.read()

    matches = []  # list of (va, r_base, r_val, r_delta, disp, kind)

    # Scan code range
    code_start = 0x10000
    code_end = 0x200000

    for i in range(code_start, code_end - 6, 2):
        w1 = struct.unpack_from('<H', data, i)[0]
        w2 = struct.unpack_from('<H', data, i + 2)[0]
        w3 = struct.unpack_from('<H', data, i + 4)[0]

        # Form (a): mov.l @(d*4, rM), rN | add rP, rN | mov.l rN, @(d*4, rM)
        # w1 = 0x5NMD, w2 = 0x3NPC, w3 = 0x1NMD
        if (w1 & 0xF000) == 0x5000 and (w3 & 0xF000) == 0x1000:
            n1 = (w1 >> 8) & 0xF
            m1 = (w1 >> 4) & 0xF
            d1 = w1 & 0xF
            n3 = (w3 >> 4) & 0xF  # stored reg
            m3 = (w3 >> 8) & 0xF  # base reg
            d3 = w3 & 0xF
            if (w2 & 0xF00F) == 0x300C:
                w2n = (w2 >> 8) & 0xF
                w2p = (w2 >> 4) & 0xF
                # Same base, same disp, loaded/stored reg matches
                if m1 == m3 and d1 == d3 and n1 == n3 and w2n == n1:
                    va = BASE + i
                    matches.append((va, m1, n1, w2p, d1 * 4, 'form_a'))

    return data, matches


def find_function_start(data, va):
    """Scan backward from va to find function prologue `mov.l rN, @-r15`
    (pattern 0x2F_6). Returns the function start VA or None."""
    base = BASE
    # Look for 0x2FE6 (save r14) or 0x4F22 (save pr) with preceding stack
    # allocations
    for back in range(0, 0x200, 2):
        pa = va - back
        if pa < base + 0x10000:
            break
        off = pa - base
        inst = struct.unpack_from('<H', data, off)[0]
        # Check for a typical prologue: save r14 (0x2FE6)
        if inst == 0x2FE6:
            # Check the immediate next instruction is another save or pr save
            nxt = struct.unpack_from('<H', data, off + 2)[0]
            if nxt in (0x2FD6, 0x2FC6, 0x4F22):
                return pa
    return None


def find_function_end(data, start_va, max_scan=0x400):
    """Look forward from start for rts (0x000B)."""
    base = BASE
    for fwd in range(0, max_scan, 2):
        pa = start_va + fwd
        off = pa - base
        inst = struct.unpack_from('<H', data, off)[0]
        if inst == 0x000B:
            return pa + 4  # include delay slot
    return start_va + max_scan


def main():
    data, matches = scan()
    print(f'Found {len(matches)} "field += delta" patterns (form_a)\n')

    # Group by disp and show the distribution
    by_disp = Counter(m[4] for m in matches)
    print('Distribution by offset:')
    for disp, cnt in sorted(by_disp.items()):
        print(f'  offset 0x{disp:03X}: {cnt} occurrences')
    print()

    # Focus on offsets that likely hold stats-like values (not 0x00, 0x04, 0x08 — too common)
    IGNORE = {0x00, 0x04, 0x08}
    interesting = [m for m in matches if m[4] not in IGNORE]
    print(f'Filtered (excluding 0x00/0x04/0x08): {len(interesting)} candidates\n')

    for va, rbase, rval, rdelta, disp, kind in interesting:
        fn_start = find_function_start(data, va)
        fn_end = find_function_end(data, fn_start or va, max_scan=0x300) if fn_start else None
        fn_size = (fn_end - fn_start) if fn_start else 0
        tag = ''
        # Heuristic: a small function that does only this += is suspicious (compiler-generated accessor)
        if fn_size and fn_size < 0x80:
            tag = ' <- small function'
        print(f'  0x{va:08X} @(0x{disp:02X}, r{rbase}), r{rval} += r{rdelta}  (fn {hex(fn_start) if fn_start else "?"}, size 0x{fn_size:x}){tag}')


if __name__ == '__main__':
    main()
