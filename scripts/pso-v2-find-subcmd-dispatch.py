#!/usr/bin/env python3
"""Locate the subcommand dispatch table in PSO v2 DC RAM.

Approach: a subcommand dispatch table is a consecutive array of 32-bit
function pointers into the code region (0x8C010000-0x8C800000). PSO v2
has 256 subcommands (some unused), so we look for a contiguous run of
≥50 valid code pointers aligned on 4 bytes.

For each candidate, we print the address, length, and the entry for
subcommand 0x0A (update enemy state = our entry point).
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000

# Code region in PSO v2 RAM
CODE_LO = 0x8C010000
CODE_HI = 0x8C800000

# Structural data region (literal pools, tables)
DATA_LO = 0x8C010000
DATA_HI = 0x8C800000


def is_code_ptr(v: int) -> bool:
    return CODE_LO <= v <= CODE_HI and (v & 1) == 0  # aligned


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    # Slide a window, looking for runs of consecutive code pointers
    candidates = []
    i = 0
    while i < len(data) - 4:
        # Try to read 4 bytes LE at position i
        v = struct.unpack_from('<I', data, i)[0]
        if is_code_ptr(v):
            # start of a run
            start = i
            run_ptrs = []
            j = i
            while j + 4 <= len(data):
                v = struct.unpack_from('<I', data, j)[0]
                if is_code_ptr(v):
                    run_ptrs.append(v)
                    j += 4
                else:
                    break
            if len(run_ptrs) >= 50:
                candidates.append((start, run_ptrs))
            i = j
        else:
            i += 4

    print(f'Found {len(candidates)} candidate dispatch tables (≥50 code ptrs):')
    for start, ptrs in candidates[:20]:
        va = BASE + start
        # Peek at entry for subcommand 0x0A
        if len(ptrs) > 0x0A:
            entry_0a = ptrs[0x0A]
            entry_0a_str = f'  entry[0x0A] = 0x{entry_0a:08X}'
        else:
            entry_0a_str = '  (table too short for 0x0A)'
        # Unique pointers for diversity check (real dispatch table has mostly
        # unique handlers, data like literal pools have duplicates)
        unique_frac = len(set(ptrs)) / len(ptrs)
        print(f'  VA 0x{va:08X}  len={len(ptrs)}  unique={unique_frac:.0%}')
        print(entry_0a_str)


if __name__ == '__main__':
    main()
