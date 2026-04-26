#!/usr/bin/env python3
"""Find PlayerInventory structures in a PSO v2 DC RAM dump.

PSO v2 DC inventory format (from newserv/src/PlayerInventory.hh):
- PlayerInventoryItem = 28 bytes:
    +0x00  present (1 = item exists)
    +0x01  unknown_a1
    +0x02  extension_data1
    +0x03  extension_data2
    +0x04  flags (u32, bit 8 = equipped)
    +0x08  ItemData (20 bytes)
        +0x00  data1[0]   = 0x03 for Tool, 0x02 Mag, 0x01 Weapon/Armor/etc
        +0x01  data1[1]   = sub-type (0x00 0x01 for Monomate)
        +0x02  data1[2]
        +0x03  data1[3]
        +0x04  data1[4]
        +0x05  data1[5]   = stack count (for stackable tools)
        +0x06  data1[6..7]
        +0x08  data1[8..11]
        +0x0C  id (u32)
        +0x10  data2[4]
- PlayerInventory = 0x34C bytes: header (4) + 30 × 28 bytes

Strategy:
1. Find every position where bytes look like a Tool slot:
   present=1, flags low bits == 0/8, data1[0]=0x03
2. Group adjacent matches (28-byte stride) to find inventory structures
3. For Monomate specifically (data1[0..2] = 03 00 01), report stack count

Diff mode: compare 2+ dumps at same addresses, report Tool slots whose count
byte (data1[5] = at offset 0x0D inside the 28-byte slot) decremented.
"""
import argparse
from pathlib import Path

# RAM region for PSO v2 DC: 0x8C000000..0x8D000000 (16 MB)
PSO_RAM_BASE = 0x8C000000
PSO_RAM_SIZE = 0x01000000

ITEM_SIZE = 0x1C  # PlayerInventoryItem
COUNT_OFFSET_IN_ITEM = 0x0D  # data1[5] in ItemData, at +0x08+0x05 in slot

# Known tool sub-types (data1[0..2]) for reference
TOOL_TYPES = {
    (0x03, 0x00, 0x00): "Monomate",
    (0x03, 0x00, 0x01): "Dimate",
    (0x03, 0x00, 0x02): "Trimate",
    (0x03, 0x01, 0x00): "Monofluid",
    (0x03, 0x01, 0x01): "Difluid",
    (0x03, 0x01, 0x02): "Trifluid",
    (0x03, 0x06, 0x00): "Sol Atomizer",
    (0x03, 0x06, 0x01): "Moon Atomizer",
    (0x03, 0x06, 0x02): "Star Atomizer",
    (0x03, 0x07, 0x00): "Antidote",
    (0x03, 0x07, 0x01): "Antiparalysis",
    (0x03, 0x08, 0x00): "Telepipe",
    (0x03, 0x08, 0x01): "Trap Vision",
    (0x03, 0x09, 0x00): "Monogrinder",
    (0x03, 0x09, 0x01): "Digrinder",
    (0x03, 0x09, 0x02): "Trigrinder",
}


def load_ram(path: Path) -> bytes:
    """Load a RAM dump. Expected to be 16 MB representing 0x8C000000..0x8D000000."""
    data = path.read_bytes()
    if len(data) != PSO_RAM_SIZE:
        raise SystemExit(
            f"{path}: expected {PSO_RAM_SIZE} bytes (16 MB), got {len(data)}. "
            "Make sure the dump covers the full PSO RAM region."
        )
    return data


def is_plausible_tool_slot(data: bytes, off: int, strict: bool = False) -> bool:
    """Heuristic: at `off`, do bytes look like a 28-byte PlayerInventoryItem with a Tool?

    strict=True applies the template-style filters (flags=0/8, data2=zeros).
    strict=False allows runtime items with different flags/data2.
    """
    if off + ITEM_SIZE > len(data):
        return False
    # +0x00 present must be 1
    if data[off] != 0x01:
        return False
    # ItemData at +0x08, data1[0] must be 0x03 for Tool
    if data[off + 0x08] != 0x03:
        return False
    # data1[1..2] are tool sub-type — must be in known list to reduce false positives
    sub = (data[off + 0x08], data[off + 0x09], data[off + 0x0A])
    if sub not in TOOL_TYPES:
        return False
    # data1[3] tool flags - usually 0 (or 0x40 if wrapped)
    if data[off + 0x0B] not in (0x00, 0x40):
        return False
    if strict:
        # +0x04..0x07 flags - low byte must be 0 or 8 (equipped bit)
        if data[off + 0x04] not in (0x00, 0x08):
            return False
        if data[off + 0x05] != 0 or data[off + 0x06] != 0 or data[off + 0x07] != 0:
            return False
        # data2 (+0x18..0x1B) typically all zero for tools
        if any(data[off + 0x18 + i] != 0 for i in range(4)):
            return False
    else:
        # Looser check: count must be plausible (1..99 — stack limit on PSO is ~10 anyway)
        count = data[off + COUNT_OFFSET_IN_ITEM]
        if count == 0 or count > 99:
            return False
        # data1[6..7] should be 0 (unused for tools)
        if data[off + 0x0E] != 0 or data[off + 0x0F] != 0:
            return False
    return True


def scan_tools(data: bytes):
    """Find all addresses that look like Tool slots."""
    hits = []
    for off in range(0, len(data) - ITEM_SIZE):
        if is_plausible_tool_slot(data, off):
            sub = (data[off + 0x08], data[off + 0x09], data[off + 0x0A])
            count = data[off + COUNT_OFFSET_IN_ITEM]
            item_id_bytes = data[off + 0x14:off + 0x18]
            hits.append({
                "addr": PSO_RAM_BASE + off,
                "off": off,
                "sub": sub,
                "name": TOOL_TYPES[sub],
                "count": count,
                "item_id": int.from_bytes(item_id_bytes, "little"),
                "raw": data[off:off + ITEM_SIZE],
            })
    return hits


def cluster_inventories(hits, max_gap: int = ITEM_SIZE):
    """Group consecutive hits (within 28-byte gap) into inventories."""
    clusters = []
    current = []
    for h in hits:
        if not current or h["off"] - current[-1]["off"] <= max_gap * 2:
            current.append(h)
        else:
            if len(current) >= 2:
                clusters.append(current)
            current = [h]
    if len(current) >= 2:
        clusters.append(current)
    return clusters


def fmt_hex(b: bytes) -> str:
    return " ".join(f"{x:02x}" for x in b)


def cmd_scan(args):
    data = load_ram(Path(args.dump))
    hits = scan_tools(data)
    print(f"# {args.dump}: {len(hits)} plausible Tool slots")
    print()

    # Print all hits, then cluster summary
    for h in hits:
        print(f"  {h['addr']:#010x}  count={h['count']:3d}  id={h['item_id']:#010x}  {h['name']}  raw={fmt_hex(h['raw'])}")

    clusters = cluster_inventories(hits)
    print()
    print(f"# {len(clusters)} inventory clusters (>= 2 adjacent Tool slots):")
    for c in clusters:
        first = c[0]["addr"]
        last = c[-1]["addr"]
        names = ", ".join(f"{x['name']}×{x['count']}" for x in c)
        print(f"  {first:#010x}..{last:#010x} ({len(c)} items): {names}")


def cmd_diff(args):
    """Compare counts at same addresses across multiple dumps."""
    dumps = [load_ram(Path(p)) for p in args.dumps]
    if len(dumps) < 2:
        raise SystemExit("Need at least 2 dumps to diff")

    # Scan only the first dump and look at same addresses in subsequent dumps
    base_hits = scan_tools(dumps[0])
    print(f"# Diff across {len(dumps)} dumps; {len(base_hits)} Tool slots in {args.dumps[0]}")
    print()

    decreasing_only = args.decreasing_only
    rows = []
    for h in base_hits:
        off = h["off"]
        counts = [d[off + COUNT_OFFSET_IN_ITEM] for d in dumps]
        # Also check subtype is consistent (not garbage)
        consistent = all(
            d[off + 0x08] == 0x03 and d[off + 0x09] == h["sub"][1] and d[off + 0x0A] == h["sub"][2]
            for d in dumps
        )
        if not consistent:
            continue
        # If all counts equal, skip unless --all
        if len(set(counts)) == 1 and not args.all:
            continue
        if decreasing_only:
            # Only keep monotonically decreasing series
            if not all(counts[i] >= counts[i + 1] for i in range(len(counts) - 1)):
                continue
            if counts[0] == counts[-1]:
                continue
        rows.append((h, counts))

    print(f"# {len(rows)} slots with changing counts:")
    for h, counts in rows:
        cstr = " -> ".join(f"{c:3d}" for c in counts)
        print(f"  {h['addr']:#010x}  {h['name']:14s}  {cstr}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s_scan = sub.add_parser("scan", help="Scan a single dump for Tool slots")
    s_scan.add_argument("dump")
    s_scan.set_defaults(func=cmd_scan)

    s_diff = sub.add_parser("diff", help="Diff Tool slot counts across dumps")
    s_diff.add_argument("dumps", nargs="+")
    s_diff.add_argument("--all", action="store_true", help="Show all slots, even unchanged")
    s_diff.add_argument("--decreasing-only", action="store_true", help="Only show monotonically decreasing series")
    s_diff.set_defaults(func=cmd_diff)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
