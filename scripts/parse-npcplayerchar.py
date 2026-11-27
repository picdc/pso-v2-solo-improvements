#!/usr/bin/env python3
"""Parse npcplayerchar.dat — 64 × 80-byte NPC templates.

Structure (per entry, 80 bytes):
  0x00-0x1F (32): name (null-terminated ASCII)
  0x20-0x2F (16): unknown (sometimes 0xFF markers)
  0x30     (1):  skin/body variant
  0x31     (1):  class (0-8)
  0x32-33  (2):  padding / section id partial
  0x34-37  (4):  flags or id (values: 0x2A, 0x86, 0x25, 0x8A, 0x52, 0x00)
  0x38-39  (2):  section id?
  0x3A-3F  (6):  more config
  0x40-41  (u16): field_a (small: 0-8)
  0x42-43  (u16): field_b (large: ~70-230) - likely HP
  0x44-45  (u16): field_c - likely MST/TP
  0x46-47  (u16): field_d
  0x48-4B  (float): probably a ratio (often 0.333)
  0x4C-4F  (float): another ratio
"""

import struct
import sys
from pathlib import Path

CLASSES = {
    0: "HUmar",
    1: "HUnewearl",
    2: "HUcast",
    3: "RAmar",
    4: "RAcast",
    5: "RAcaseal",
    6: "FOmarl",
    7: "FOnewm",
    8: "FOnewearl",
}

# Base levels from AI params table at 0x8C31789A (1 byte per NPC per difficulty)
# Order: Normal, Hard, Very Hard, Ultimate — from pso-v2-npc-reference.md
AI_BASE = {
    0:  (5,  60, 90, 140),   # NOL
    1:  (6,  40, 80, 120),   # CICIL
    2:  (4,  30, 60, 110),   # CICIL (weaker)
    3:  (3,  20, 50, 100),   # MARACA (? placeholder name per AI)
    4:  (2,  10, 40, 90),    # ELLY
    5:  (9,  9,  9,  9),     # placeholder guess? - we'll verify
}
# Will be replaced by reading the actual AI params from a dump

def parse_entry(data: bytes, idx: int) -> dict:
    assert len(data) == 80
    name_bytes = data[:0x20].split(b'\x00', 1)[0]
    try:
        name = name_bytes.decode('ascii')
    except UnicodeDecodeError:
        name = name_bytes.hex()

    unknown_20 = data[0x20:0x30].hex()
    skin = data[0x30]
    cls = data[0x31]
    pad_32 = struct.unpack('<H', data[0x32:0x34])[0]
    flag_34 = struct.unpack('<I', data[0x34:0x38])[0]
    conf_38 = struct.unpack('<HHHH', data[0x38:0x40])
    stats = struct.unpack('<HHHH', data[0x40:0x48])
    f_48, f_4c = struct.unpack('<ff', data[0x48:0x50])

    return {
        'idx': idx,
        'name': name,
        'skin': skin,
        'class_id': cls,
        'class_name': CLASSES.get(cls, f'?{cls}'),
        'pad_32': pad_32,
        'flag_34': flag_34,
        'conf_38': conf_38,
        'stats': stats,
        'f_48': f_48,
        'f_4c': f_4c,
        'unknown_20_hex': unknown_20,
        'raw': data,
    }

def main():
    path = Path(__file__).resolve().parent.parent / 'data' / 'npcplayerchar.dat'
    blob = path.read_bytes()
    assert len(blob) == 5120, f"unexpected size: {len(blob)}"

    entries = []
    for i in range(64):
        entry = parse_entry(blob[i*80:(i+1)*80], i)
        entries.append(entry)

    # Summary table
    print(f"{'idx':>3} {'name':<12} {'skin':>4} {'class':<10} {'flag34':>8} "
          f"{'conf38':<24} {'stats':<24} {'f48':>8} {'f4c':>8}")
    print("-" * 110)
    for e in entries:
        stats_str = " ".join(f"{s:>4}" for s in e['stats'])
        conf_str = " ".join(f"{c:>4}" for c in e['conf_38'])
        print(f"{e['idx']:>3} {e['name']:<12} {e['skin']:>4} {e['class_name']:<10} "
              f"{e['flag_34']:>8x} {conf_str:<24} {stats_str:<24} "
              f"{e['f_48']:>8.4f} {e['f_4c']:>8.4f}")

    # Detect duplicates / placeholders
    print("\n=== Duplicate names ===")
    name_counts = {}
    for e in entries:
        name_counts.setdefault(e['name'], []).append(e['idx'])
    for name, idxs in name_counts.items():
        if len(idxs) > 1:
            print(f"  {name!r}: slots {idxs}")

    # Detect empty / suspicious entries
    print("\n=== Zero-stat entries (suspected placeholders) ===")
    for e in entries:
        if all(s == 0 for s in e['stats']) and e['class_id'] == 0 and e['name'] == '':
            print(f"  slot {e['idx']}: fully zeroed")

    print("\n=== By class ===")
    by_class = {}
    for e in entries:
        by_class.setdefault(e['class_id'], []).append(e)
    for cid in sorted(by_class):
        members = ', '.join('{}:{}'.format(e['idx'], e['name']) for e in by_class[cid])
        print(f"  {CLASSES.get(cid, f'?{cid}')}: {len(by_class[cid])} NPCs ({members})")

if __name__ == '__main__':
    main()
