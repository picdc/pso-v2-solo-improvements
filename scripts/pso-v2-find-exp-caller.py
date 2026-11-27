#!/usr/bin/env python3
"""Find the call site that invokes FUN_0x8C04AC84 (the EXP-add function).

Approach:
1. FUN_0x8C04AC84 is a virtual method shared by 143 vtables.
2. All vtables call it at the SAME slot offset (virtual method offsets are consistent within a class hierarchy).
3. Find occurrences of the target address in the binary (= vtable entries).
4. For each, determine its offset within the vtable (walking backward to find the vtable start).
5. The dominant slot offset = the virtual method slot.
6. Scan for `mov.l @(slot_offset, rY), rX ; jsr @rX` to find callers.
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


def is_plausible_fn_ptr(v):
    """Heuristic: is `v` plausibly a function pointer in the code region?"""
    return 0x8C000000 <= v < 0x8C300000 and (v & 1) == 0


def find_vtable_start(data, entry_off):
    """Walk backward from `entry_off` while u32 words look like function pointers."""
    off = entry_off
    while off >= 4:
        prev = u32(data, off - 4)
        if not is_plausible_fn_ptr(prev):
            break
        off -= 4
    return off


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    # Find all occurrences of TARGET (as little-endian u32)
    target_bytes = struct.pack('<I', TARGET)
    refs = []
    pos = 0
    while True:
        pos = data.find(target_bytes, pos)
        if pos < 0:
            break
        # Must be 4-byte aligned
        if pos % 4 == 0:
            refs.append(pos)
        pos += 1

    print(f'Found {len(refs)} 4-byte-aligned refs to 0x{TARGET:08X}\n')

    # Classify each ref: is it in a vtable, and at what slot?
    vtable_hits = []
    for ref_off in refs:
        vt_start = find_vtable_start(data, ref_off)
        slot = (ref_off - vt_start) // 4
        vtable_hits.append((BASE + vt_start, slot, BASE + ref_off))

    # Slot distribution
    from collections import Counter
    slot_counter = Counter(h[1] for h in vtable_hits)
    print('Slot distribution (method offset = slot * 4):')
    for slot, cnt in slot_counter.most_common(10):
        print(f'  slot {slot:3d} (offset 0x{slot*4:03X}): {cnt} occurrences')

    # The dominant slot is our target virtual method offset
    dominant_slot = slot_counter.most_common(1)[0][0]
    dominant_offset = dominant_slot * 4
    print(f'\nDominant slot = {dominant_slot} → virtual offset = 0x{dominant_offset:X}')

    # Now scan for `mov.l @(disp, rY), rX` where disp = dominant_offset
    # SH-4 opcode: mov.l @(disp, Rm), Rn = 0x5nmd (d = disp/4, for 4 <= disp <= 60)
    # For larger offsets, the compiler uses a literal load pattern:
    #   mov.l @(lit_disp, pc), r0  = 0xD0ii  ; r0 = offset value
    #   mov.l @(r0, rm), rn        = 0x0NM_E (actually 0x0NME where E = 0xE)
    # We'll search for both patterns.

    # Pattern A: mov.l @(disp, Rm), Rn  = 0x5NMD where D = disp/4
    # Only works if disp is in [0, 0x3C]
    if 0 <= dominant_offset <= 0x3C and dominant_offset % 4 == 0:
        d_nibble = dominant_offset // 4
        expected_low = 0x5000 | d_nibble
        print(f'\nPattern A (short disp): scanning for mov.l @(0x{dominant_offset:X}, Rm), Rn ...')
        count = 0
        sample_list = []
        for i in range(0, len(data) - 2, 2):
            inst = u16(data, i)
            if (inst & 0xF00F) == expected_low:
                count += 1
                if len(sample_list) < 30:
                    sample_list.append(BASE + i)
        print(f'  matches: {count}')
        print(f'  first {min(30, len(sample_list))} samples:')
        for va in sample_list:
            print(f'    0x{va:08X}')
    else:
        print(f'\nDominant offset 0x{dominant_offset:X} is out of short-disp range; need Pattern B.')
        # Pattern B: literal load pattern
        # Scan for `mov.l @(disp, pc), r0` where the literal loaded is the target offset,
        # followed closely by `mov.l @(r0, rm), rn`.
        print('Scanning literal-load pattern...')
        matches = []
        for i in range(0, len(data) - 8, 2):
            inst = u16(data, i)
            # mov.l @(disp, pc), r0  = 0xD0xx
            if (inst & 0xFF00) != 0xD000:
                continue
            disp = inst & 0xFF
            lit_target = ((BASE + i + 4) & ~3) + disp * 4
            lit_off = lit_target - BASE
            if lit_off < 0 or lit_off + 4 > len(data):
                continue
            lit = u32(data, lit_off)
            if lit != dominant_offset:
                continue
            # Look for `mov.l @(r0, Rm), Rn` within 10 bytes
            for j in range(2, 20, 2):
                if i + j + 2 > len(data):
                    break
                nxt = u16(data, i + j)
                if (nxt & 0xF00F) == 0x000E:
                    matches.append(BASE + i)
                    break
        print(f'  matches: {len(matches)}')
        for va in matches[:30]:
            print(f'    0x{va:08X}')


if __name__ == '__main__':
    main()
