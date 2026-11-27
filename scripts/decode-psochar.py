#!/usr/bin/env python3
"""Decode a newserv .psochar file.

File layout (0x399C bytes total):
  +0x0000  PSOCommandHeaderBB header (8 bytes)
  +0x0008  PSOBBCharacterFile character (0x2EA4 bytes)
  +0x2EAC  PSOBBBaseSystemFile system (0x2B8 bytes)
  +0x3164  PSOBBFullTeamMembership team_membership (0x838 bytes)
"""
from pathlib import Path
import struct
import sys

CLASSES = {
    0: "HUmar", 1: "HUnewearl", 2: "HUcast",
    3: "RAmar", 4: "RAcast", 5: "RAcaseal",
    6: "FOmarl", 7: "FOnewm", 8: "FOnewearl",
    9: "HUcaseal", 10: "FOmar", 11: "RAmarl",
}
SECTION_IDS = [
    "Viridia", "Greenill", "Skyly", "Bluefull",
    "Purplenum", "Pinkal", "Redria", "Oran",
    "Yellowboze", "Whitill",
]

# ItemData code → name map (partial, most common items)
ITEM_NAMES = {
    # Weapons: 00ZZZZ... → ZZZZ = type
    # Too many to enumerate. We'll just show category + subtype.
    (0x03, 0x00, 0x00): "Monomate",
    (0x03, 0x00, 0x01): "Dimate",
    (0x03, 0x00, 0x02): "Trimate",
    (0x03, 0x01, 0x00): "Monofluid",
    (0x03, 0x01, 0x01): "Difluid",
    (0x03, 0x01, 0x02): "Trifluid",
    (0x03, 0x02, 0x00): "Sol Atomizer",
    (0x03, 0x02, 0x01): "Moon Atomizer",
    (0x03, 0x02, 0x02): "Star Atomizer",
    (0x03, 0x03, 0x00): "Antidote",
    (0x03, 0x03, 0x01): "Antiparalysis",
    (0x03, 0x04, 0x00): "Telepipe",
    (0x03, 0x05, 0x00): "Trap Vision",
    (0x03, 0x06, 0x00): "Scape Doll",
    (0x03, 0x07, 0x00): "Monogrinder",
    (0x03, 0x07, 0x01): "Digrinder",
    (0x03, 0x07, 0x02): "Trigrinder",
    (0x03, 0x08, 0x00): "Power Material",
    (0x03, 0x08, 0x01): "Mind Material",
    (0x03, 0x08, 0x02): "Evade Material",
    (0x03, 0x08, 0x03): "HP Material",
    (0x03, 0x08, 0x04): "TP Material",
    (0x03, 0x08, 0x05): "Def Material",
    (0x03, 0x08, 0x06): "Luck Material",
    (0x03, 0x09, 0x00): "Cell of MAG 502",
    (0x03, 0x0A, 0x00): "Photon Drop",
    (0x04, 0x00, 0x00): "Meseta",
}

CATEGORY_NAMES = {
    0x00: "Weapon",
    0x01: "Armor/Shield/Unit",
    0x02: "Mag",
    0x03: "Tool",
    0x04: "Meseta",
}

def describe_item(data1, data2):
    """Return a human-readable description of an ItemData's data1 (12 bytes) + data2 (4 bytes)."""
    cat = data1[0]
    sub = data1[1]
    subsub = data1[2]
    key = (cat, sub, subsub)
    name = ITEM_NAMES.get(key)
    if name:
        if cat == 0x03:
            # Tool: count at data1[5]
            count = data1[5]
            return f"{name} × {count}"
        return name
    # Fallback: describe by category
    if cat == 0x04:  # Meseta
        amount = struct.unpack('<I', bytes(data2))[0]
        return f"Meseta {amount}"
    if cat == 0x00:  # Weapon
        grind = data1[3]
        return f"Weapon (type {sub:02X}{subsub:02X}, grind +{grind})"
    if cat == 0x01:  # Armor/Shield/Unit
        armor_type = ["Frame", "Barrier", "Unit"][sub - 1] if 1 <= sub <= 3 else "?"
        return f"{armor_type} (type {subsub:02X})"
    if cat == 0x02:  # Mag
        level = data1[2]
        return f"Mag (lvl {level})"
    return f"Unknown (cat={cat:02X} sub={sub:02X} subsub={subsub:02X})"

def parse_inventory_item(raw):
    """Parse a 0x1C-byte PlayerInventoryItem."""
    present = raw[0]
    unknown_a1 = raw[1]
    ext1 = raw[2]
    ext2 = raw[3]
    flags = struct.unpack('<I', raw[4:8])[0]
    equipped = bool(flags & 8)
    data1 = list(raw[8:8+12])
    item_id = struct.unpack('<I', raw[0x14:0x18])[0]
    data2 = list(raw[0x18:0x1C])
    return {
        'present': present,
        'equipped': equipped,
        'flags': flags,
        'data1': data1,
        'id': item_id,
        'data2': data2,
        'description': describe_item(data1, data2),
    }

def parse_bank_item(raw):
    """Parse a 0x18-byte PlayerBankItem."""
    data1 = list(raw[0:12])
    item_id = struct.unpack('<I', raw[0x0C:0x10])[0]
    data2 = list(raw[0x10:0x14])
    amount = struct.unpack('<H', raw[0x14:0x16])[0]
    present = struct.unpack('<H', raw[0x16:0x18])[0]
    return {
        'present': present,
        'data1': data1,
        'id': item_id,
        'data2': data2,
        'amount': amount,
        'description': describe_item(data1, data2),
    }

def decode_psochar(path):
    with open(path, 'rb') as f:
        data = f.read()
    print(f"File: {path}")
    print(f"Size: {len(data)} bytes (expected 0x399C = {0x399C})")
    print()

    # Header (first 8 bytes) - PSOCommandHeaderBB
    # +0x00: size (u16)
    # +0x02: command (u16)
    # +0x04: flag (u32)
    header = data[0:8]
    print(f"=== Header (PSOCommandHeaderBB) ===")
    print(f"  Raw: {header.hex()}")
    size = struct.unpack('<H', header[0:2])[0]
    cmd = struct.unpack('<H', header[2:4])[0]
    flag = struct.unpack('<I', header[4:8])[0]
    expected_cmd = 0x00E7
    expected_size = 0x399C
    size_ok = '✓' if size == expected_size else f'✗ (expected 0x{expected_size:04X})'
    cmd_ok = '✓' if cmd == expected_cmd else f'✗ (expected 0x{expected_cmd:04X})'
    print(f"  size=0x{size:04X} {size_ok}")
    print(f"  command=0x{cmd:04X} {cmd_ok}")
    print(f"  flag=0x{flag:08X}")
    print()

    # Character file starts at +0x08 (0x2EA4 bytes)
    char_start = 0x08
    char_data = data[char_start:char_start + 0x2EA4]
    print(f"=== Character (0x2EA4 bytes) ===")

    # Parse PlayerInventory (0x34C)
    inv_raw = char_data[0:0x34C]
    num_items = inv_raw[0]
    hp_mats = inv_raw[1]
    tp_mats = inv_raw[2]
    language = inv_raw[3]
    print(f"  Inventory:")
    print(f"    num_items: {num_items}")
    print(f"    hp_mats_used: {hp_mats}")
    print(f"    tp_mats_used: {tp_mats}")
    print(f"    language: {language}")
    print(f"    items:")
    for i in range(num_items):
        item_raw = inv_raw[4 + i*0x1C : 4 + (i+1)*0x1C]
        item = parse_inventory_item(item_raw)
        eq = " [EQUIPPED]" if item['equipped'] else ""
        data1_hex = ' '.join(f'{b:02x}' for b in item['data1'])
        data2_hex = ' '.join(f'{b:02x}' for b in item['data2'])
        print(f"      [{i:2d}] {item['description']}{eq} (id=0x{item['id']:08x})")
        print(f"           data1: {data1_hex}  data2: {data2_hex}")
    print()

    # Parse PlayerDispDataBB (0x190)
    disp_raw = char_data[0x34C:0x34C + 0x190]
    # PlayerStats (0x24)
    atp, mst, evp, hp, dfp, ata, lck = struct.unpack('<7H', disp_raw[0:14])
    esp = struct.unpack('<H', disp_raw[0x0E:0x10])[0]
    attack_range = struct.unpack('<f', disp_raw[0x10:0x14])[0]
    knockback_range = struct.unpack('<f', disp_raw[0x14:0x18])[0]
    level, experience, meseta = struct.unpack('<3I', disp_raw[0x18:0x24])
    # Visual (0x50) at +0x24
    vis = disp_raw[0x24:0x24 + 0x50]
    visual_name = vis[0:0x10].decode('ascii', errors='replace').rstrip('\x00')
    name_color = struct.unpack('<I', vis[0x18:0x1C])[0]
    extra_model = vis[0x1C]
    section_id = vis[0x30]
    char_class = vis[0x31]
    costume = struct.unpack('<H', vis[0x38:0x3A])[0]
    skin = struct.unpack('<H', vis[0x3A:0x3C])[0]
    face = struct.unpack('<H', vis[0x3C:0x3E])[0]
    head = struct.unpack('<H', vis[0x3E:0x40])[0]
    hair = struct.unpack('<H', vis[0x40:0x42])[0]
    hair_r = struct.unpack('<H', vis[0x42:0x44])[0]
    hair_g = struct.unpack('<H', vis[0x44:0x46])[0]
    hair_b = struct.unpack('<H', vis[0x46:0x48])[0]
    # Name at disp+0x74 (UTF-16, 16 chars)
    name_utf16_raw = disp_raw[0x74:0x74 + 0x20]
    try:
        name_utf16 = name_utf16_raw.decode('utf-16-le', errors='replace').rstrip('\x00')
        # Remove leading marking byte if present (e.g., '\tE' prefix for English name)
        if name_utf16.startswith('\t'):
            name_utf16 = name_utf16[2:]
    except Exception:
        name_utf16 = '(decode error)'

    print(f"  Display:")
    print(f"    Name (UTF-16): {name_utf16!r}")
    print(f"    Name (ASCII visual):  {visual_name!r}")
    print(f"    Class: {char_class} ({CLASSES.get(char_class, '?')})")
    print(f"    Section ID: {section_id} ({SECTION_IDS[section_id] if section_id < len(SECTION_IDS) else '?'})")
    print(f"    Level: {level + 1} (experience: {experience})")
    print(f"    Meseta: {meseta}")
    print(f"    Stats: ATP={atp}, MST={mst}, EVP={evp}, HP={hp}, DFP={dfp}, ATA={ata}, LCK={lck}, ESP={esp}")
    print(f"    Name color: 0x{name_color:08x} (ARGB)")
    print(f"    Cosmetics: costume={costume}, skin={skin}, face={face}, head={head}, hair={hair}")
    print(f"    Hair color: RGB({hair_r}, {hair_g}, {hair_b})")
    print(f"    Extra model: {extra_model}")
    print()

    # Other character fields
    validation_flags = struct.unpack('<I', char_data[0x04DC:0x04E0])[0]
    creation_ts = struct.unpack('<I', char_data[0x04E0:0x04E4])[0]
    signature = struct.unpack('<I', char_data[0x04E4:0x04E8])[0]
    play_time = struct.unpack('<I', char_data[0x04E8:0x04EC])[0]
    option_flags = struct.unpack('<I', char_data[0x04EC:0x04F0])[0]
    save_count = struct.unpack('<I', char_data[0x04F0:0x04F4])[0]
    death_count = struct.unpack('<I', char_data[0x06F4:0x06F8])[0]

    print(f"  Metadata:")
    print(f"    signature: 0x{signature:08x} ({'OK' if signature == 0xC87ED5B1 else 'INVALID'})")
    print(f"    creation_timestamp: {creation_ts}")
    print(f"    play_time_seconds: {play_time} ({play_time // 3600}h {(play_time % 3600) // 60}m)")
    print(f"    save_count: {save_count}")
    print(f"    death_count: {death_count}")
    print(f"    option_flags: 0x{option_flags:08x}")
    print(f"    validation_flags: 0x{validation_flags:08x}")
    print()

    # Bank (0x12C8 bytes) at +0x06F8
    bank_raw = char_data[0x06F8:0x06F8 + 0x12C8]
    bank_meseta, bank_num_items = struct.unpack('<2I', bank_raw[0:8])
    # Actually PlayerBank200 layout: let me verify
    # Layout is probably: num_items(u32), meseta(u32), items[200] × 0x18
    # Total = 8 + 200 × 0x18 = 8 + 0x12C0 = 0x12C8 ✓
    num_items_bank = struct.unpack('<I', bank_raw[0:4])[0]
    meseta_bank = struct.unpack('<I', bank_raw[4:8])[0]
    print(f"  Bank:")
    print(f"    num_items: {num_items_bank}")
    print(f"    meseta: {meseta_bank}")
    print(f"    items:")
    for i in range(min(num_items_bank, 20)):
        item_raw = bank_raw[8 + i*0x18 : 8 + (i+1)*0x18]
        item = parse_bank_item(item_raw)
        present = " [present]" if item['present'] else ""
        data1_hex = ' '.join(f'{b:02x}' for b in item['data1'])
        print(f"      [{i:2d}] {item['description']} × {item['amount']}{present} (id=0x{item['id']:08x})")
        print(f"           data1: {data1_hex}")
    if num_items_bank > 20:
        print(f"      ... and {num_items_bank - 20} more")
    print()

    # GuildCardBB (0x108) at +0x19C0
    gc_raw = char_data[0x19C0:0x19C0 + 0x108]
    gc_number = struct.unpack('<I', gc_raw[0:4])[0]
    print(f"  GuildCard:")
    print(f"    guild_card_number: {gc_number}")
    print()

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / 'data' / 'backup_player_XXXXXXXXXX_0.psochar')
    decode_psochar(path)
