#!/usr/bin/env python3
"""Find Monomate counter by template value: scan for bytes == 7 in T0 that
monotonically decrement to 5 in T2 (after 2 mates used).

Template count is 7 per NOL's prepared buffer (byte +0x0D of each stackable
item). If the counter lives in the instance, a fresh NOL should have a byte
with value 7 that goes 7->6->5 across our 3 dumps.

Also checks u16 LE interpretations and values == 10 (some NPCs override).
"""

from pathlib import Path

RAM_BASE = 0x8C000000
RAM_SIZE = 0x01000000

# Extend scan to WHOLE RAM, not just NOL's instance, in case counter lives
# in a separate heap allocation.
SCAN_START = RAM_BASE
SCAN_END = 0x8D000000  # end of RAM


def load(p):
    d = Path(p).read_bytes()
    assert len(d) == RAM_SIZE
    return d


t0 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T0.bin'))
t1 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T1.bin'))
t2 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T2.bin'))


def scan_u8(start_addr, candidates, label):
    """Find offsets where T0==candidates, T1<T0, T2<T1 (monotonic -1 or more)."""
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE, len(t0))
    hits = []
    for i in range(start, end):
        a, b, c = t0[i], t1[i], t2[i]
        if a in candidates and a > b > c and (a - b) <= 3 and (b - c) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"=== {label} u8 scan (T0 in {candidates}, monotonic decrement -1 to -3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


def scan_u16_le(start_addr, candidates, label):
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE - 1, len(t0) - 1)
    hits = []
    for i in range(start, end):
        a = int.from_bytes(t0[i:i+2], "little")
        b = int.from_bytes(t1[i:i+2], "little")
        c = int.from_bytes(t2[i:i+2], "little")
        if a in candidates and a > b > c and (a - b) <= 3 and (b - c) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"\n=== {label} u16 LE scan (T0 in {candidates}, monotonic decrement -1 to -3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


def scan_u32_le(start_addr, candidates, label):
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE - 3, len(t0) - 3)
    hits = []
    for i in range(start, end):
        a = int.from_bytes(t0[i:i+4], "little")
        b = int.from_bytes(t1[i:i+4], "little")
        c = int.from_bytes(t2[i:i+4], "little")
        if a in candidates and a > b > c and (a - b) <= 3 and (b - c) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"\n=== {label} u32 LE scan (T0 in {candidates}, monotonic decrement -1 to -3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


def scan_u8_inc(start_addr, candidates, label):
    """T0 in candidates, T1 > T0, T2 > T1, small deltas."""
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE, len(t0))
    hits = []
    for i in range(start, end):
        a, b, c = t0[i], t1[i], t2[i]
        if a in candidates and c > b > a and (b - a) <= 3 and (c - b) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"\n=== {label} u8 INC scan (T0 in {candidates}, monotonic increment +1..+3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


def scan_u16_le_inc(start_addr, candidates, label):
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE - 1, len(t0) - 1)
    hits = []
    for i in range(start, end):
        a = int.from_bytes(t0[i:i+2], "little")
        b = int.from_bytes(t1[i:i+2], "little")
        c = int.from_bytes(t2[i:i+2], "little")
        if a in candidates and c > b > a and (b - a) <= 3 and (c - b) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"\n=== {label} u16 LE INC scan (T0 in {candidates}, monotonic increment +1..+3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


def scan_u32_le_inc(start_addr, candidates, label):
    start = start_addr - RAM_BASE
    end = min(SCAN_END - RAM_BASE - 3, len(t0) - 3)
    hits = []
    for i in range(start, end):
        a = int.from_bytes(t0[i:i+4], "little")
        b = int.from_bytes(t1[i:i+4], "little")
        c = int.from_bytes(t2[i:i+4], "little")
        if a in candidates and c > b > a and (b - a) <= 3 and (c - b) <= 3:
            hits.append((RAM_BASE + i, a, b, c))
    print(f"\n=== {label} u32 LE INC scan (T0 in {candidates}, monotonic increment +1..+3) ===")
    print(f"{len(hits)} hits")
    for addr, a, b, c in hits[:30]:
        print(f"  0x{addr:08X} : {a} -> {b} -> {c}")
    return hits


# Scan whole RAM for u8 = 7 or 10 (template count) with monotonic decrement
print("Scanning whole RAM for u8 starting at 7 or 10, monotonic decrement...")
scan_u8(RAM_BASE, {7, 10}, "whole RAM")

# Same for u16 LE
scan_u16_le(RAM_BASE, {7, 10}, "whole RAM")

# And u32 LE
scan_u32_le(RAM_BASE, {7, 10}, "whole RAM")

# Increment scans (for "items used" counter starting at 0)
scan_u8_inc(RAM_BASE, {0}, "whole RAM")
scan_u16_le_inc(RAM_BASE, {0}, "whole RAM")
scan_u32_le_inc(RAM_BASE, {0}, "whole RAM")
