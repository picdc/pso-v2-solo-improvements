#!/usr/bin/env python3
"""Scan PSO v2 DC binary for candidate 6xNN subcommand dispatch tables.

A real dispatch table has 256 DIFFERENT function handlers spread across the binary.
We filter for:
  1. 256 aligned u32 all in code range
  2. Reasonable diversity: lots of unique addresses (not all similar)
  3. Large range (pointers span a decent chunk of code area, not clustered)
"""
from pathlib import Path
import struct

BIN_PATH = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-fo-npc.bin')
CODE_START = 0x8C010000
CODE_END = 0x8C5DDC20
BASE = 0x8C000000
SCAN_START = 0x010000
SCAN_END = 0x5DDC20 - 256 * 4

def main():
    with open(BIN_PATH, 'rb') as f:
        data = f.read()

    print(f"Scanning for dispatch tables with diversity filter...")
    best = []
    for i in range(SCAN_START, SCAN_END, 4):
        sample = struct.unpack('<16I', data[i:i+64])
        ok_sample = sum(1 for p in sample if CODE_START <= p < CODE_END)
        if ok_sample < 14:
            continue
        ptrs = struct.unpack('<256I', data[i:i+1024])
        valid = sum(1 for p in ptrs if CODE_START <= p < CODE_END)
        if valid < 250:
            continue
        # Diversity: count unique values
        unique = len(set(ptrs))
        if unique < 100:
            continue
        # Range: span of pointer values
        only_valid = [p for p in ptrs if CODE_START <= p < CODE_END]
        span = max(only_valid) - min(only_valid)
        if span < 0x10000:  # real tables should span at least 64KB of code
            continue
        best.append((i, valid, unique, span))

    print(f"\nFound {len(best)} high-quality candidates:")
    for r, v, u, s in sorted(best, key=lambda x: -x[2]):
        addr = BASE + r
        print(f"  0x{addr:08x}  valid={v}/256  unique={u}  span=0x{s:06x}")

    # For each top candidate, inspect the 6x69 entry
    print("\n\n=== Top candidates — entries around [0x69] ===")
    for r, v, u, s in sorted(best, key=lambda x: -x[2])[:15]:
        table_addr = BASE + r
        entries = struct.unpack('<8I', data[r + 0x65*4 : r + 0x6D*4])
        addrs = [f"[0x{0x65+i:02x}]=0x{e:08x}" for i, e in enumerate(entries)]
        print(f"\n  Table @ 0x{table_addr:08x}")
        for a in addrs:
            print(f"    {a}")

if __name__ == '__main__':
    main()
