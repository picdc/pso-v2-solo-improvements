#!/usr/bin/env python3
"""Find the actual vtables that contain 0x8C04AC84.

A vtable is a contiguous series of function pointers in the code range,
usually starting with two nulls (for RTTI slots in some C++ ABIs) or just
function pointers.

For each 4-byte-aligned occurrence of 0x8C04AC84:
  - Walk backward over valid function pointers to find the vtable base.
  - Record vtable base and slot offset.

Also: directly inspect a few known spots to find the vtable this belongs to.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000
TARGET = 0x8C04AC84


def u32(data, off):
    return struct.unpack_from('<I', data, off)[0]


def is_fn_ptr(v):
    """Plausible function pointer in code range."""
    return 0x8C000000 <= v < 0x8C2C0000 and (v & 1) == 0


def find_vtable_base(data, ref_off):
    """Walk backward over valid function pointers (allowing up to one 0x0 = padding or RTTI slot)."""
    off = ref_off
    zeros = 0
    while off >= 4:
        prev = u32(data, off - 4)
        if is_fn_ptr(prev):
            off -= 4
        elif prev == 0 and zeros < 2:
            zeros += 1
            off -= 4
        else:
            break
    return off


def find_vtable_end(data, ref_off):
    """Walk forward until we hit a non-function-pointer word."""
    off = ref_off + 4
    while off + 4 <= len(data):
        nxt = u32(data, off)
        if is_fn_ptr(nxt) or nxt == 0:
            off += 4
        else:
            break
    return off


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    target_bytes = struct.pack('<I', TARGET)
    refs = []
    pos = 0
    while True:
        pos = data.find(target_bytes, pos)
        if pos < 0:
            break
        if pos % 4 == 0:
            refs.append(pos)
        pos += 1

    print(f'Found {len(refs)} 4-byte-aligned refs to 0x{TARGET:08X}\n')

    vtables = []
    for ref_off in refs:
        base = find_vtable_base(data, ref_off)
        end = find_vtable_end(data, ref_off)
        slot = (ref_off - base) // 4
        size = (end - base) // 4
        vtables.append((BASE + base, slot, size))

    # First 20 summaries
    print(f'{"#":>3}  {"vtable":<12} {"slot":>5} {"size":>5}  slot*4')
    for i, (vt, slot, size) in enumerate(vtables[:30]):
        print(f'{i:>3}  0x{vt:08X} {slot:5d} {size:5d}   0x{slot*4:03X}')

    # Slot distribution
    from collections import Counter
    slot_counter = Counter(v[1] for v in vtables)
    print('\nSlot distribution:')
    for s, c in slot_counter.most_common(10):
        print(f'  slot {s:3d} (off 0x{s*4:03X}): {c} vtables')

    # Size distribution
    size_counter = Counter(v[2] for v in vtables)
    print('\nVtable size distribution:')
    for sz, c in size_counter.most_common(10):
        print(f'  size {sz:3d}: {c} vtables')

    # Sample: print the first vtable fully
    if vtables:
        vt_va, slot, size = vtables[0]
        vt_off = vt_va - BASE
        print(f'\nFirst vtable at 0x{vt_va:08X} (size {size}, TARGET at slot {slot}):')
        for s in range(min(size + 3, 25)):
            val = u32(data, vt_off + s * 4)
            mark = ' <-- TARGET' if val == TARGET else ''
            print(f'  slot {s:3d}: 0x{val:08X}{mark}')


if __name__ == '__main__':
    main()
