#!/usr/bin/env python3
"""Investigate the C++ class hierarchy found at 0x8C26Cxxx.

These are clearly vtables (virtual method tables). The method at index 0x0A
is 0x8C01345C = simple `return this + 0x324` (a getter). The fact that
many tables share this method means they share a base class.

Strategy:
1. Identify all vtables in this cluster and extract all 256 entries.
2. Find which methods are "inherited" (same across all vtables).
3. Find which methods are "overridden" (differ per subclass — likely the
   interesting ones like apply_damage, on_death, update).
4. Search references to base vtable to find constructors.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000

with open(BIN, 'rb') as f:
    data = f.read()


def u32(va):
    return struct.unpack_from('<I', data, va - BASE)[0]


def is_code(v):
    return 0x8C010000 <= v <= 0x8C800000 and (v & 1) == 0


def extract_vtable(start_va, max_len=128):
    """Extract contiguous code pointers from start_va."""
    ptrs = []
    va = start_va
    while len(ptrs) < max_len:
        v = u32(va)
        if not is_code(v):
            break
        ptrs.append(v)
        va += 4
    return ptrs


# Collect all vtables in the 0x8C26Cxxx-0x8C26Fxxx cluster
vtables = {}
va = 0x8C26C504
last_end = va
while va < 0x8C270000:
    v = u32(va)
    if is_code(v):
        ptrs = extract_vtable(va)
        if len(ptrs) >= 8:
            vtables[va] = ptrs
            va += len(ptrs) * 4
        else:
            va += 4
    else:
        va += 4

print(f'Found {len(vtables)} vtables in cluster')
lens = [len(p) for p in vtables.values()]
print(f'Length distribution: min={min(lens)} max={max(lens)} avg={sum(lens)/len(lens):.0f}')

# Analyze commonality: for each method index, how many unique values?
all_vts = list(vtables.values())
max_idx = max(len(v) for v in all_vts)

print('\nMethod commonality (index → unique functions across all vtables):')
for idx in range(min(max_idx, 32)):
    values = set()
    for vt in all_vts:
        if idx < len(vt):
            values.add(vt[idx])
    marker = ''
    if len(values) == 1:
        marker = '  ← INHERITED (always = 0x{:08X})'.format(next(iter(values)))
    elif len(values) <= 3:
        vals = ', '.join(f'0x{v:08X}' for v in sorted(values))
        marker = f'  ← NARROW ({vals})'
    print(f'  [0x{idx:02X}]: {len(values)} unique{marker}')

# Look at the extended range (0x10-0x7F) for method slots
print('\nMethod count at higher indices:')
for idx in [0x10, 0x20, 0x30, 0x40, 0x50, 0x60, 0x70, 0x80]:
    values = set()
    cnt = 0
    for vt in all_vts:
        if idx < len(vt):
            cnt += 1
            values.add(vt[idx])
    if cnt:
        print(f'  [0x{idx:02X}]: {cnt}/{len(all_vts)} vtables have entry, {len(values)} unique')
