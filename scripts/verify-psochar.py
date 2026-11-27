#!/usr/bin/env python3
"""Verify the legitimacy of a .psochar character.

Checks performed:
  1. Structural integrity (header size, command, flag)
  2. Signature (0xC87ED5B1)
  3. Stats coherence (level + class + mats → stats match)
  4. EXP coherence (EXP in valid range for current level)
  5. Inventory validity (item_ids unique, num_items in range)
  6. Materials usage consistency

A legit character passes all checks without WARNING/ERROR.
"""
import struct
import sys
from pathlib import Path

CLASSES = {
    0: "HUmar", 1: "HUnewearl", 2: "HUcast",
    3: "RAmar", 4: "RAcast", 5: "RAcaseal",
    6: "FOmarl", 7: "FOnewm", 8: "FOnewearl",
}

# Loaded from /tmp/playertable-v2.bin
CLASS_BASE_OFFSET = {
    0: 0x0008, 1: 0x0968, 2: 0x12c8, 3: 0x1c28, 4: 0x2588,
    5: 0x2ee8, 6: 0x3848, 7: 0x41a8, 8: 0x4b08,
}

def load_deltas(char_class):
    tbl = Path('/tmp/playertable-v2.bin')
    if not tbl.exists():
        print("!!! /tmp/playertable-v2.bin not found. Run:")
        print("  cd newserv && ./build/newserv decompress-prs system/level-tables/PlayerTable-pc-v2.prs /tmp/playertable-v2.bin")
        sys.exit(1)
    data = tbl.read_bytes()
    base = CLASS_BASE_OFFSET[char_class]
    deltas = []
    for level in range(200):
        off = base + level * 12
        entry = struct.unpack('<BBBBBBBBI', data[off:off+12])
        deltas.append(entry)
    return deltas

def compute_expected_stats_no_mats(char_class, stored_level, base_stats):
    """Compute stats at stored_level assuming no materials used."""
    deltas = load_deltas(char_class)
    atp, mst, evp, hp, dfp, ata, lck = base_stats
    for lvl in range(1, stored_level + 1):
        d_atp, d_mst, d_evp, d_hp, d_dfp, d_ata, d_lck, d_tp, _exp = deltas[lvl]
        atp += d_atp; mst += d_mst; evp += d_evp; hp += d_hp; dfp += d_dfp; ata += d_ata
        lck += d_lck
    return (atp, mst, evp, hp, dfp, ata, lck)

# Known base stats (level 0) for PSO v2 classes — derived empirically from the file
# These can be computed for a known-legit character by `base = actual_stats - deltas_summed`.
# For RAmar we inferred (24, 26, 38, 16, 19, 40, 10) from Perso. Verify for other classes as needed.
CLASS_BASE_STATS_GUESS = {
    # Level 0 base stats (pre-mat). Format: (atp, mst, evp, hp, dfp, ata, lck)
    # Derived by back-computing from a known legit character: base = actual - delta_sum - mat_contrib.
    3: (24, 26, 38, 14, 19, 40, 10),  # RAmar (validated against Perso with 1 HP mat)
    # TODO: compute for other classes when needed
}

def verify(path):
    with open(path, 'rb') as f:
        data = f.read()

    warnings = []
    errors = []

    def warn(msg): warnings.append(msg); print(f"  ⚠ WARNING: {msg}")
    def err(msg): errors.append(msg); print(f"  ✗ ERROR: {msg}")
    def ok(msg): print(f"  ✓ {msg}")

    print(f"=== Verifying {path} ===\n")

    # 1) Structural checks
    print("[1/6] Structure")
    if len(data) != 0x399C:
        err(f"file size is {len(data)}, expected {0x399C}")
    else:
        ok(f"file size = 0x399C ({len(data)} bytes)")
    header = data[0:8]
    size, cmd, flag = struct.unpack('<HHI', header)
    if size != 0x399C:
        err(f"header.size = 0x{size:04X}, expected 0x399C")
    else:
        ok(f"header.size = 0x399C")
    if cmd != 0x00E7:
        err(f"header.command = 0x{cmd:04X}, expected 0x00E7")
    else:
        ok(f"header.command = 0x00E7")
    if flag != 0:
        err(f"header.flag = 0x{flag:08X}, expected 0")
    else:
        ok(f"header.flag = 0")
    print()

    # Character at +0x08
    char_start = 0x08
    char = data[char_start:char_start + 0x2EA4]

    # 2) Signature
    print("[2/6] Signature")
    signature = struct.unpack('<I', char[0x04E4:0x04E8])[0]
    if signature != 0xC87ED5B1:
        err(f"signature = 0x{signature:08X}, expected 0xC87ED5B1")
    else:
        ok(f"signature = 0xC87ED5B1 (newserv-saved)")
    print()

    # 3) Stats coherence
    print("[3/6] Stats vs level")
    disp_start = 0x34C
    disp = char[disp_start:disp_start + 0x190]
    atp, mst, evp, hp, dfp, ata, lck = struct.unpack('<7H', disp[0:14])
    level = struct.unpack('<I', disp[0x18:0x1C])[0]
    exp = struct.unpack('<I', disp[0x1C:0x20])[0]
    char_class = disp[0x24 + 0x31]
    actual = (atp, mst, evp, hp, dfp, ata, lck)
    print(f"  Class: {char_class} ({CLASSES.get(char_class, '?')})")
    print(f"  Stored level: {level} (display {level + 1})")
    print(f"  Actual stats: ATP={atp}, MST={mst}, EVP={evp}, HP={hp}, DFP={dfp}, ATA={ata}, LCK={lck}")

    # Materials
    hp_mats_raw = char[0x01]
    tp_mats_raw = char[0x02]
    # Inventory item ext_data2 for mats 8..12 (POWER, MIND, EVADE, DEF, LUCK)
    inv_start = 0x00
    mats = {
        'HP': hp_mats_raw >> 1,
        'TP': tp_mats_raw >> 1,
    }
    for i, name in enumerate(['POWER', 'MIND', 'EVADE', 'DEF', 'LUCK']):
        item_off = inv_start + 4 + (8 + i) * 0x1C
        ext2 = char[item_off + 3]
        mats[name] = ext2
    print(f"  Materials used: {mats}")

    # Expected stats
    base = CLASS_BASE_STATS_GUESS.get(char_class)
    if not base:
        warn(f"no base stats known for class {char_class}, skipping stats verification")
    else:
        expected_no_mats = compute_expected_stats_no_mats(char_class, level, base)
        # Apply material contributions:
        #  hp_mats affect HP raw (+2 per mat → +hp_from_materials total)
        #  POWER mats affect ATP (+2 per mat)
        #  MIND mats affect MST (+2 per mat)
        #  EVADE mats affect EVP (+2 per mat)
        #  DEF mats affect DFP (+2 per mat)
        #  LUCK mats affect LCK (+2 per mat)
        # In newserv ResetToBase: hp/tp_from_materials directly added (2×count stored).
        # So: expected_atp = expected_no_mats[0] + 2 * POWER_mats
        expected = (
            expected_no_mats[0] + 2 * mats['POWER'],
            expected_no_mats[1] + 2 * mats['MIND'] + 2 * mats['TP'],  # MST/TP combined?
            expected_no_mats[2] + 2 * mats['EVADE'],
            expected_no_mats[3] + hp_mats_raw,  # +hp_from_materials directly
            expected_no_mats[4] + 2 * mats['DEF'],
            expected_no_mats[5],  # ATA no mats
            expected_no_mats[6] + 2 * mats['LUCK'],
        )
        print(f"  Expected:     ATP={expected[0]}, MST={expected[1]}, EVP={expected[2]}, HP={expected[3]}, DFP={expected[4]}, ATA={expected[5]}, LCK={expected[6]}")
        stat_names = ['ATP', 'MST', 'EVP', 'HP', 'DFP', 'ATA', 'LCK']
        any_diff = False
        for name, a, e in zip(stat_names, actual, expected):
            if a != e:
                warn(f"stat {name}: actual={a}, expected={e}, diff={a-e:+d}")
                any_diff = True
        if not any_diff:
            ok("all stats match expected values (LEGIT)")
    print()

    # 4) EXP coherence
    print("[4/6] EXP coherence")
    deltas = load_deltas(char_class)
    exp_at_level = deltas[level][8] if level > 0 else 0
    exp_at_next_level = deltas[level + 1][8] if level + 1 < 200 else 0xFFFFFFFF
    print(f"  EXP: {exp:,}")
    print(f"  Required for stored_level {level}: {exp_at_level:,}")
    print(f"  Required for stored_level {level+1}: {exp_at_next_level:,}")
    if exp < exp_at_level:
        err(f"EXP {exp} < required {exp_at_level} for stored_level {level}")
    elif exp >= exp_at_next_level:
        warn(f"EXP {exp} >= required {exp_at_next_level} for next level (should have leveled up)")
    else:
        ok(f"EXP in valid range [{exp_at_level:,}, {exp_at_next_level:,})")
    print()

    # 5) Inventory validity
    print("[5/6] Inventory")
    num_items = char[inv_start + 0]
    print(f"  num_items: {num_items}")
    if num_items > 30:
        err(f"num_items = {num_items}, max 30")
    else:
        ok(f"num_items ≤ 30")
    seen_ids = set()
    for i in range(num_items):
        item_off = inv_start + 4 + i * 0x1C
        item_id = struct.unpack('<I', char[item_off + 0x14:item_off + 0x18])[0]
        present = char[item_off + 0]
        # present = 1 for normal items, 2 for items that have their ext_data2 field used for mat storage
        # (slots 8-12 reserved for mat counts per newserv PlayerInventory.hh)
        # Slots 0, 10, 11, 12, 15 typically have present=2 in legit files (mat slot / equipped items on V2)
        if present not in (1, 2):
            warn(f"item[{i}] present={present}, expected 1 or 2")
        if item_id in seen_ids and item_id != 0:
            warn(f"duplicate item_id 0x{item_id:08X} in inventory")
        seen_ids.add(item_id)
        cat = char[item_off + 0x08]
        if cat > 0x04:
            warn(f"item[{i}] invalid category 0x{cat:02X}")
    if not warnings or len(warnings) == len([w for w in warnings if 'stat' in w or 'EXP' in w]):
        ok("inventory structure OK")
    print()

    # 6) Summary
    print("[6/6] Summary")
    if errors:
        print(f"  ✗ FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        print("  This file is NOT structurally valid.")
        return False
    elif warnings:
        print(f"  ⚠ PARTIAL: {len(warnings)} warning(s), 0 errors")
        print("  Structure OK but some checks suggest tampering or missing base-stats data.")
        return True
    else:
        print(f"  ✓ PASS: 0 errors, 0 warnings — character looks LEGIT")
        return True

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / 'data' / 'backup_player_XXXXXXXXXX_0.psochar')
    verify(path)
