#!/usr/bin/env python3
"""Restore corrupted mag data2 fields (synchro, IQ, PB flags, color).

Background: the on_30 handler in newserv was double-decoding v2 inventories,
corrupting mags' data2 (see commit 9e3198b). data1 (level, DEF/POW/DEX/MIND)
was unaffected.

Two modes:

1. `from-good GOOD.psochar BAD.psochar` — copy the 4 data2 bytes of each mag
   from a known-good earlier save (matched by item id). Best fidelity but
   needs a backup pre-bug.

2. `unscramble BAD.psochar [--iq=N] [--color=N]` — recover synchro and
   PB_flags from their swapped positions in the corrupted data2, then set
   IQ and color to user-provided defaults (or 100/0 by default).
   The corruption math:
     data2_corrupt[0] = data2_orig[2]  (= PB_flags, intact)
     data2_corrupt[1] = data2_orig[0]  (= synchro,   intact)
     data2_corrupt[2] = 0              (color,       lost)
     data2_corrupt[3] = 0              (was data2_orig[3], also color, lost)
   Wait — data2_corrupt[3] in the bug is also forced to 0. So color is lost.
   IQ (data2_orig[1]) is also lost — its bits never appear in the result.
   We set IQ=100 (default reasonable for a leveled mag) and color=0 (Black,
   or override with --color=N).

PSOBBCharacterFile layout in a .psochar file:
  +0x0008  Character struct begins (after PSOCommandHeaderBB)
    +0x0000  PlayerInventory inventory {
              +0x0000  num_items (u8)
              +0x0001  hp_from_materials
              +0x0002  tp_from_materials
              +0x0003  language
              +0x0004  items[30]   (each 0x1C bytes)
            }

PlayerInventoryItem (0x1C bytes):
  +0x00 present (u8)
  +0x01 unknown_a1
  +0x02 ext_data1
  +0x03 ext_data2
  +0x04 flags (u32)
  +0x08 ItemData (0x14 bytes):
    +0x00  data1[12]    ← +0x08 absolute
    +0x0C  id (u32)     ← +0x14 absolute
    +0x10  data2[4]     ← +0x18 absolute

A mag has data1[0] = 0x02. We match mags between saves by their `id` field
(unique instance identifier preserved across saves).

Usage:
    python3 scripts/restore-mag-data2.py from-good GOOD.psochar BAD.psochar
    python3 scripts/restore-mag-data2.py unscramble BAD.psochar [--iq=N] [--color=N]
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

PSOCHAR_HEADER_SIZE = 0x0008
INV_OFFSET_IN_CHAR = 0x0000  # inventory is the very first member
ITEMS_OFFSET_IN_INV = 0x0004
ITEM_SIZE = 0x1C
ITEMS_BASE_ABS = PSOCHAR_HEADER_SIZE + INV_OFFSET_IN_CHAR + ITEMS_OFFSET_IN_INV
DATA1_OFFSET = 0x08  # within PlayerInventoryItem
ID_OFFSET = 0x14
DATA2_OFFSET = 0x18


def parse_inventory_mags(data: bytes):
    """Return dict {item_id: (slot_index, slot_offset, data1, data2)} for mags."""
    out = {}
    for slot in range(30):
        slot_off = ITEMS_BASE_ABS + slot * ITEM_SIZE
        if data[slot_off] == 0x00:
            continue  # absent (present=0)
        type_byte = data[slot_off + DATA1_OFFSET]
        if type_byte != 0x02:
            continue  # not a mag
        item_id = struct.unpack_from('<I', data, slot_off + ID_OFFSET)[0]
        data1 = data[slot_off + DATA1_OFFSET : slot_off + DATA1_OFFSET + 12]
        data2 = data[slot_off + DATA2_OFFSET : slot_off + DATA2_OFFSET + 4]
        out[item_id] = (slot, slot_off, data1, data2)
    return out


def fmt_data1(d1: bytes) -> str:
    """Decode mag data1 fields for display (post-decode layout)."""
    # Mag (post-decode): 02ZZLLWW HHHHIIII JJJJKKKK
    # Where Z = mag class, L = level, W = photon blasts (encoded), H/I/J/K = DEF/POW/DEX/MIND (LE u16)
    mag_class = d1[1]
    level = d1[2]
    pb = d1[3]
    defense = struct.unpack('<H', d1[4:6])[0]
    power = struct.unpack('<H', d1[6:8])[0]
    dex = struct.unpack('<H', d1[8:10])[0]
    mind = struct.unpack('<H', d1[10:12])[0]
    return (f"class={mag_class:#04x} lvl={level} pb_raw={pb:#04x} "
            f"DEF={defense / 100:.2f} POW={power / 100:.2f} "
            f"DEX={dex / 100:.2f} MIND={mind / 100:.2f}")


def fmt_data2(d2: bytes) -> str:
    """Decode mag data2 fields for display (post-decode layout)."""
    # Mag (post-decode): YYQQPPVV
    synchro = d2[0]
    iq = d2[1]
    pb_flags = d2[2]
    color = d2[3]
    return f"synchro={synchro} IQ={iq} PB_flags={pb_flags:#04x} color={color:#04x}"


def make_backup(path: Path, suffix: str = ".pre-mag-fix") -> Path:
    backup_path = path.with_suffix(path.suffix + suffix)
    if not backup_path.exists():
        shutil.copy2(path, backup_path)
        print(f"Backup: {backup_path}")
    else:
        print(f"Backup already exists: {backup_path}  (not overwriting)")
    return backup_path


def cmd_unscramble(args):
    """Reverse the double-decode swap and reset IQ/color to user-provided values."""
    bad_path = Path(args.bad)
    if not bad_path.exists():
        sys.exit(f"file not found: {bad_path}")

    bad = bytearray(bad_path.read_bytes())
    bad_mags = parse_inventory_mags(bad)

    print(f"FILE: {bad_path}")
    if not bad_mags:
        print("  no mags in inventory")
        return

    fixed = 0
    for mid, (slot, slot_off, d1, d2) in bad_mags.items():
        # Recovery defaults from the swapped positions of the double-decode bug:
        #   data2_corrupt[0] holds the original PB_flags
        #   data2_corrupt[1] holds the original synchro
        #   data2_corrupt[2,3] are zeroed (color and IQ are truly lost)
        # Each field can be overridden by a CLI flag (--synchro, --iq, --flags, --color)
        # to set any explicit value the user wants.
        synchro = args.synchro if args.synchro is not None else d2[1]
        iq = args.iq
        pb_flags = args.flags if args.flags is not None else d2[0]
        color = args.color
        new_data2 = bytes([
            synchro & 0xFF,
            iq & 0xFF,
            pb_flags & 0xFF,
            color & 0xFF,
        ])
        if not args.force and new_data2 == bytes(d2):
            print(f"  slot {slot} id={mid:#010x}: data2 already matches target (no-op)")
            continue
        print(f"  slot {slot} id={mid:#010x}:")
        print(f"    before: {fmt_data2(d2)}")
        print(f"    after:  {fmt_data2(new_data2)}")
        bad[slot_off + DATA2_OFFSET : slot_off + DATA2_OFFSET + 4] = new_data2
        fixed += 1

    if fixed:
        make_backup(bad_path)
        bad_path.write_bytes(bytes(bad))
        print(f"\nUnscrambled {fixed} mag(s).")
    else:
        print("\nNo mags needed unscrambling. Use --force to apply anyway.")


def cmd_from_good(args):
    good_path = Path(args.good)
    bad_path = Path(args.bad)
    if not good_path.exists():
        sys.exit(f"GOOD file not found: {good_path}")
    if not bad_path.exists():
        sys.exit(f"BAD file not found: {bad_path}")

    good = good_path.read_bytes()
    bad = bad_path.read_bytes()
    if len(good) != len(bad):
        print(f"WARN: file sizes differ (good={len(good)}, bad={len(bad)})")

    good_mags = parse_inventory_mags(good)
    bad_mags = parse_inventory_mags(bad)

    print(f"GOOD:      {good_path}")
    print(f"  {len(good_mags)} mag(s):")
    for mid, (slot, _, d1, d2) in good_mags.items():
        print(f"    slot {slot:2d}  id={mid:#010x}")
        print(f"      data1: {fmt_data1(d1)}")
        print(f"      data2: {fmt_data2(d2)}")

    print()
    print(f"CORRUPTED: {bad_path}")
    print(f"  {len(bad_mags)} mag(s):")
    for mid, (slot, _, d1, d2) in bad_mags.items():
        print(f"    slot {slot:2d}  id={mid:#010x}")
        print(f"      data1: {fmt_data1(d1)}")
        print(f"      data2: {fmt_data2(d2)}")

    # Match by id and patch
    common = set(good_mags) & set(bad_mags)
    print()
    print(f"Mags matched by id: {len(common)}")
    if not common:
        print("Nothing to patch.")
        return

    out = bytearray(bad)
    patched = 0
    for mid in sorted(common):
        good_slot, _, _, good_d2 = good_mags[mid]
        bad_slot, bad_off, bad_d1, bad_d2 = bad_mags[mid]
        if bad_d2 == good_d2:
            print(f"  id={mid:#010x}: data2 already matches GOOD — skipping")
            continue
        # Copy data2 from good into bad
        out[bad_off + DATA2_OFFSET : bad_off + DATA2_OFFSET + 4] = good_d2
        print(f"  id={mid:#010x}: patched slot {bad_slot}")
        print(f"    before: {fmt_data2(bad_d2)}")
        print(f"    after:  {fmt_data2(good_d2)}")
        patched += 1

    if patched:
        make_backup(bad_path)
        bad_path.write_bytes(bytes(out))
        print(f"\nWrote {patched} mag(s) back to {bad_path}")
    else:
        print("\nNo changes needed.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    p_fg = sub.add_parser("from-good", help="Copy data2 from a known-good psochar")
    p_fg.add_argument("good", help="Path to the GOOD psochar (pre-bug)")
    p_fg.add_argument("bad", help="Path to the corrupted psochar (will be modified)")
    p_fg.set_defaults(func=cmd_from_good)

    p_un = sub.add_parser("unscramble",
        help="Reverse the swap to recover synchro & PB_flags from corrupted data2; "
             "any of the four fields can also be overridden via flags")
    p_un.add_argument("bad", help="Path to the corrupted psochar (will be modified)")

    def auto_int(s):
        return int(s, 0)

    p_un.add_argument("--synchro", type=auto_int, default=None,
        help="Synchro override (default: recovered from corrupted data2[1])")
    p_un.add_argument("--iq", type=auto_int, default=100,
        help="IQ value (lost by the bug, default 100)")
    p_un.add_argument("--flags", type=auto_int, default=None,
        help="PB flags override (default: recovered from corrupted data2[0]). "
             "Bits: 0x01=center PB, 0x02=right PB, 0x04=left PB, 0x40=wrapped")
    p_un.add_argument("--color", type=auto_int, default=0,
        help="Color value (lost by the bug, default 0=Red). 0..F. Hex via 0xN.")
    p_un.add_argument("--force", action="store_true",
        help="Apply even if data2 already matches the target (overwrite anyway)")
    p_un.set_defaults(func=cmd_unscramble)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
