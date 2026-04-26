#!/usr/bin/env python3
"""Dump quest_flags from a backup_player_*.psochar file.

PSOCHARFile layout:
  +0x0000  PSOCommandHeaderBB header (8 bytes)
  +0x0008  PSOBBCharacterFile character {
              ...
              +0x04F4  QuestFlags quest_flags  (FlagsTable<0x400, 4, Difficulty>)
              ...
           }
=> quest_flags absolute offset in file: 0x0008 + 0x04F4 = 0x04FC

QuestFlags = 4 difficulties × 0x80 bytes = 0x200 bytes.
Bit ordering (MSB-first per byte): flag N is bit (0x80 >> (N & 7)) of byte (N >> 3).

Usage:
    python3 scripts/check-psochar-flags.py PSOCHAR_PATH [FLAG_HEX [FLAG_HEX ...]]

If FLAG_HEX is provided, reports whether each flag is set in each difficulty.
Otherwise lists all set flags in all difficulties.
"""
import sys
from pathlib import Path

DIFF_NAMES = ['NORMAL', 'HARD', 'VHARD', 'ULTIMATE']
QUEST_FLAGS_OFFSET = 0x04FC

KNOWN_NAMES = {
    0x0017: "Dragon defeated",
    0x0018: "Caves unlocked",
    0x0020: "De Rol Le defeated",
    0x0021: "Mines unlocked",
    0x002A: "Vol Opt defeated",
    0x002B: "Post-Vol Opt rico capsule",
    0x0035: "Dark Falz Normal defeated",
    0x0037: "Dark Falz Hard+ defeated",
    0x0065: "quest01 cleared",
    0x0067: "quest02 cleared",
    0x006B: "quest04 cleared",
}


def bit(data: bytes, i: int) -> bool:
    return bool(data[i >> 3] & (0x80 >> (i & 7)))


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} PSOCHAR_PATH [FLAG_HEX ...]", file=sys.stderr)
        sys.exit(1)

    path = Path(sys.argv[1])
    data = path.read_bytes()
    print(f"File: {path}  size={len(data)} bytes")

    requested = [int(s, 16) for s in sys.argv[2:]]

    for d in range(4):
        section = data[QUEST_FLAGS_OFFSET + d * 0x80 : QUEST_FLAGS_OFFSET + (d + 1) * 0x80]

        if requested:
            print(f"\n[{DIFF_NAMES[d]}]")
            for f in requested:
                v = bit(section, f)
                name = KNOWN_NAMES.get(f, "")
                marker = "✅" if v else "❌"
                suffix = f"  ({name})" if name else ""
                print(f"  {marker} F_{f:04X}{suffix}")
        else:
            set_flags = [i for i in range(0x400) if bit(section, i)]
            if set_flags:
                print(f"\n[{DIFF_NAMES[d]}] {len(set_flags)} flags set:")
                for f in set_flags:
                    name = KNOWN_NAMES.get(f, "")
                    suffix = f"  ({name})" if name else ""
                    print(f"  F_{f:04X}{suffix}")
            else:
                print(f"\n[{DIFF_NAMES[d]}] no flags set")


if __name__ == "__main__":
    main()
