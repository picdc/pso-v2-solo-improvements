#!/usr/bin/env python3
"""Patch a .psochar file: set level/exp/stats and add items.

Usage:
  python3 patch-psochar.py INPUT.psochar OUTPUT.psochar

Edit the TARGET_* variables below to match your goal.
"""
import struct
import sys
import shutil
from pathlib import Path

INPUT_PATH = str(Path(__file__).resolve().parent.parent / 'data' / 'backup_player_XXXXXXXXXX_0.psochar')
OUTPUT_PATH = str(Path(__file__).resolve().parent.parent / 'data' / 'backup_player_XXXXXXXXXX_0.PATCHED.psochar')

# --- CONFIGURATION (à ajuster) ---

# Target display level. Character will be set at (display-1) stored level.
# E.g., 32 means stored_level=31 (almost 33).
TARGET_DISPLAY_LEVEL = 32

# Target EXP (cumulative total). Set to a value just before the next level-up threshold
# to simulate "almost level X+1".
# For RAmar: lvl 32 needs 89,373 cumulative EXP; lvl 33 needs 98,304.
TARGET_EXP = 97_000

# Items to ADD to the inventory. Each item is a dict with data1 and optional data2 bytes.
# data1 = 12 bytes describing the item.
# data2 = 4 bytes (default all zeros).
#
# Examples:
#   - Monomate × 10     : data1 = bytes.fromhex('03 00 00 00 00 0a 00 00 00 00 00 00'.replace(' ',''))
#   - Justy-23ST +0 (weapon type 0701) : data1 = bytes.fromhex('00 07 01 00 00 00 00 00 00 00 00 00'.replace(' ',''))
#   - Angel Harp +30   : data1 = bytes.fromhex('00 07 14 1e 00 00 ...'.replace(' ',''))
# You need to look up the weapon type codes in PSO v2 item tables.
ITEMS_TO_ADD = [
    # Repeater +6 Native/+20%  (Mechgun family, type 0802, grind +6, attr Native (01) +20 (0x14))
    {"data1": bytes.fromhex('00080206000001140000000000000000'[:24]),  # 12 bytes
     "data2": bytes.fromhex('00000000')},
    # Blaster +1  (Rifle family, type 0702, grind +1, no attrs)
    {"data1": bytes.fromhex('000702010000000000000000'),
     "data2": bytes.fromhex('00000000')},
]

# --- FIN CONFIGURATION ---

# RAmar level table data (class 3). Each row is:
# (stored_level, atp, mst, evp, hp, dfp, ata, lck, tp, cumul_exp)
RAMAR_LEVEL_DELTAS = [
    # Copié depuis PlayerTable-pc-v2 déjà décodé
    #  Format: LevelStatsDelta × 200 for RAmar
    # (Le stats field est le DELTA à appliquer pour passer au stored level correspondant)
]
# Load from file
def load_ramar_deltas():
    tbl_path = Path('/tmp/playertable-v2.bin')
    if not tbl_path.exists():
        print(f"!!! {tbl_path} not found. Run './build/newserv decompress-prs system/level-tables/PlayerTable-pc-v2.prs /tmp/playertable-v2.bin' first.")
        sys.exit(1)
    data = tbl_path.read_bytes()
    ramar_base = 0x1C28
    deltas = []
    for level in range(200):
        off = ramar_base + level * 12
        entry = struct.unpack('<BBBBBBBBI', data[off:off+12])
        deltas.append(entry)
    return deltas

def compute_stats_for_level(stored_level, base_stats, deltas):
    """Compute cumulative stats at given stored_level (0..199).
    base_stats = (atp, mst, evp, hp, dfp, ata, lck) tuple — level 0 base stats.
    Returns same tuple shape."""
    atp, mst, evp, hp, dfp, ata, lck = base_stats
    for lvl in range(1, stored_level + 1):
        d_atp, d_mst, d_evp, d_hp, d_dfp, d_ata, d_lck, d_tp, _exp = deltas[lvl]
        atp += d_atp
        mst += d_mst
        evp += d_evp
        hp += d_hp
        dfp += d_dfp
        ata += d_ata
        # Note: newserv source says lck is ignored by original game code. Keep adding anyway for accuracy.
        lck += d_lck
    return (atp, mst, evp, hp, dfp, ata, lck)

# RAmar base stats (level 0) — from PSO v2 table at file offset 0x57AC+3*stride
# From newserv code: base_stats[char_class]. Use the current saved stats at lvl 29 to back-compute
# base, OR load directly. Simpler: trust the existing stats in the psochar as baseline for THAT level.

def patch_psochar(input_path, output_path, target_stored_level, target_exp, items_to_add):
    # Read input
    with open(input_path, 'rb') as f:
        data = bytearray(f.read())
    print(f"Loaded {input_path} ({len(data)} bytes)")

    # PSOBBCharacterFile starts at +0x08
    char_start = 0x08
    # PlayerInventory at +0x00, size 0x34C
    # PlayerDispDataBB at +0x34C, size 0x190
    disp_start = char_start + 0x34C
    # PlayerStats is at disp+0 (size 0x24)
    stats_start = disp_start + 0x00

    # Current level and EXP
    cur_level = struct.unpack_from('<I', data, stats_start + 0x18)[0]
    cur_exp = struct.unpack_from('<I', data, stats_start + 0x1C)[0]
    cur_meseta = struct.unpack_from('<I', data, stats_start + 0x20)[0]
    cur_stats = struct.unpack_from('<7H', data, stats_start + 0x00)
    print(f"Current state: stored_level={cur_level} (display {cur_level + 1}), exp={cur_exp}, meseta={cur_meseta}")
    print(f"Current stats (ATP, MST, EVP, HP, DFP, ATA, LCK): {cur_stats}")

    # Char class at disp+0x24+0x31
    char_class = data[disp_start + 0x24 + 0x31]
    print(f"Char class: {char_class}")
    if char_class != 3:
        print(f"WARNING: this script assumes RAmar (class 3). Got {char_class}. Stats computation won't work correctly.")

    # Load deltas + base stats
    deltas = load_ramar_deltas()

    # Compute base stats by reversing from current state:
    # target_stats = base + sum(delta[1..target_level])
    # We have current_stats = base + sum(delta[1..cur_level])
    # So base = current_stats - sum(delta[1..cur_level])
    base = list(cur_stats)
    for lvl in range(1, cur_level + 1):
        d_atp, d_mst, d_evp, d_hp, d_dfp, d_ata, d_lck, d_tp, _exp = deltas[lvl]
        base[0] -= d_atp  # atp
        base[1] -= d_mst  # mst
        base[2] -= d_evp  # evp
        base[3] -= d_hp   # hp
        base[4] -= d_dfp  # dfp
        base[5] -= d_ata  # ata
        base[6] -= d_lck  # lck (note: original game ignores lck in sum, but we back-compute same way)
    base = tuple(base)
    print(f"Inferred base stats (level 0): {base}")

    # Compute new stats at target_stored_level
    new_stats = compute_stats_for_level(target_stored_level, base, deltas)
    print(f"New stats at stored_level={target_stored_level} (display {target_stored_level + 1}): {new_stats}")

    # Verify target_exp is within valid range for target_stored_level
    exp_min = deltas[target_stored_level][8] if target_stored_level > 0 else 0
    exp_max_exclusive = deltas[target_stored_level + 1][8] if target_stored_level + 1 < 200 else 0xFFFFFFFF
    if not (exp_min <= target_exp < exp_max_exclusive):
        print(f"WARNING: target_exp={target_exp} is outside range [{exp_min}, {exp_max_exclusive}) for stored_level={target_stored_level}")
        print(f"  → Consider adjusting to stay consistent. Patching anyway.")

    # Write new stats (7 × u16)
    struct.pack_into('<7H', data, stats_start + 0x00, *new_stats)
    # Write new level (u32) and exp (u32)
    struct.pack_into('<I', data, stats_start + 0x18, target_stored_level)
    struct.pack_into('<I', data, stats_start + 0x1C, target_exp)
    print(f"Patched: level → {target_stored_level} (display {target_stored_level + 1}), exp → {target_exp}")
    print(f"Patched stats: ATP={new_stats[0]}, MST={new_stats[1]}, EVP={new_stats[2]}, HP={new_stats[3]}, DFP={new_stats[4]}, ATA={new_stats[5]}, LCK={new_stats[6]}")

    # Add items to inventory
    if items_to_add:
        inv_start = char_start + 0x00
        num_items = data[inv_start + 0]
        print(f"Current inventory: {num_items} items")
        max_items = 30
        for item in items_to_add:
            if num_items >= max_items:
                print(f"Cannot add more items (already {num_items}/{max_items})")
                break
            # Build PlayerInventoryItem (0x1C bytes)
            # +0: present(u8)=1, unknown_a1(u8)=0, ext1(u8)=0, ext2(u8)=0
            # +4: flags(u32)=0 (not equipped)
            # +8..0x1C: ItemData (data1 12b, id 4b, data2 4b)
            item_buf = bytearray(0x1C)
            item_buf[0] = 1  # present
            # flags = 0 (not equipped) — leave 0
            # data1 at +8
            data1 = item["data1"]
            if len(data1) != 12:
                raise ValueError(f"data1 must be 12 bytes, got {len(data1)}")
            item_buf[8:8+12] = data1
            # item id at +8+12 = +0x14
            # Generate unique ID: use 0xCCXXXXXX pattern (newserv's "server-generated" range)
            # Let's increment from 0xCC000100 to avoid collision
            item_id = 0xCC000100 + num_items
            struct.pack_into('<I', item_buf, 0x14, item_id)
            # data2 at +0x18
            data2 = item.get("data2", bytes(4))
            if len(data2) != 4:
                raise ValueError(f"data2 must be 4 bytes, got {len(data2)}")
            item_buf[0x18:0x1C] = data2

            # Insert at slot num_items
            slot_offset = inv_start + 4 + num_items * 0x1C
            data[slot_offset:slot_offset + 0x1C] = bytes(item_buf)
            num_items += 1
            cat, sub, subsub = data1[0], data1[1], data1[2]
            print(f"Added item @ slot {num_items - 1}: cat={cat:02X} sub={sub:02X} subsub={subsub:02X}, id=0x{item_id:08X}")

        # Update num_items
        data[inv_start + 0] = num_items
        print(f"New inventory count: {num_items}")

    # Save
    with open(output_path, 'wb') as f:
        f.write(data)
    print(f"\nWrote patched file: {output_path} ({len(data)} bytes)")

if __name__ == '__main__':
    patch_psochar(INPUT_PATH, OUTPUT_PATH, TARGET_DISPLAY_LEVEL - 1, TARGET_EXP, ITEMS_TO_ADD)
