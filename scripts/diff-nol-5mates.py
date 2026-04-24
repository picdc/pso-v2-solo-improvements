#!/usr/bin/env python3
"""Diff two PSO v2 DC RAM dumps (NOL before vs after 5 Monomates consumed).

Searches for byte/u16/u32 values that DECREASED by exactly N_USED (=5).
Looks both inside NOL's TObjPlayer instance and in the prepared-template buffer.
Filters out pointer-like values and noise.

Usage: python3 scripts/diff-nol-5mates.py
"""

from pathlib import Path

RAM_BASE = 0x8C000000
RAM_SIZE = 0x01000000

# NOL instance address (from `x /4wx 0x8C42D92C` → slot 3 = 0x8cfbb870).
INST_BASE = 0x8CFBB870
INST_SIZE = 0x3000  # typical TObjPlayer footprint

# Prepared-template buffer (from docs/pso-v2-npc-inventory-re.md Découverte 7).
PREP_BASE = 0x8C4E8838
PREP_SIZE = 0x200  # 5 items * 28 bytes + header + slack

N_USED = 5

FRESH = Path("dumps/pso-ram-nol-INIT.bin")
USED = Path("dumps/pso-ram-nol-5mates.bin")


def is_pointer(v: int) -> bool:
    return 0x8C000000 <= v < 0x8D000000


def load(path: Path) -> bytes:
    data = path.read_bytes()
    assert len(data) == RAM_SIZE, f"{path}: expected {RAM_SIZE:#x}, got {len(data):#x}"
    return data


def diff_range(fresh: bytes, used: bytes, base: int, size: int, label: str) -> None:
    off0 = base - RAM_BASE
    print(f"\n=== {label}: {base:#010x} .. {base+size:#010x} ===")

    # u8
    exact_u8 = []
    other_u8 = []
    for i in range(size):
        f, u = fresh[off0 + i], used[off0 + i]
        if f == u:
            continue
        if f > u:
            d = f - u
            if d == N_USED:
                exact_u8.append((i, f, u))
            else:
                other_u8.append((i, f, u, d))

    # u16 LE
    exact_u16 = []
    for i in range(size - 1):
        f = int.from_bytes(fresh[off0 + i : off0 + i + 2], "little")
        u = int.from_bytes(used[off0 + i : off0 + i + 2], "little")
        if f - u == N_USED:
            exact_u16.append((i, f, u))

    # u32 LE (non-pointer)
    exact_u32 = []
    for i in range(size - 3):
        f = int.from_bytes(fresh[off0 + i : off0 + i + 4], "little")
        u = int.from_bytes(used[off0 + i : off0 + i + 4], "little")
        if f - u == N_USED and not is_pointer(f) and not is_pointer(u):
            exact_u32.append((i, f, u))

    total_changed_bytes = sum(1 for i in range(size) if fresh[off0 + i] != used[off0 + i])

    print(f"  total changed bytes : {total_changed_bytes}")
    print(f"  u8 decrements by {N_USED} : {len(exact_u8)}")
    for off, f, u in exact_u8[:30]:
        print(f"    +0x{off:04X} (abs 0x{base+off:08X}) : {f} -> {u}")

    print(f"  u16 LE decrements by {N_USED} : {len(exact_u16)}")
    for off, f, u in exact_u16[:30]:
        print(f"    +0x{off:04X} (abs 0x{base+off:08X}) : {f} -> {u}")

    print(f"  u32 LE decrements by {N_USED} (non-pointer) : {len(exact_u32)}")
    for off, f, u in exact_u32[:30]:
        print(f"    +0x{off:04X} (abs 0x{base+off:08X}) : {f} -> {u}")

    print(f"  u8 decrements by other amounts (>0) : {len(other_u8)}")
    for off, f, u, d in sorted(other_u8, key=lambda x: -x[3])[:10]:
        print(f"    +0x{off:04X} (abs 0x{base+off:08X}) : {f} -> {u} (delta {d})")


def main() -> None:
    print(f"Loading {FRESH}...")
    fresh = load(FRESH)
    print(f"Loading {USED}...")
    used = load(USED)

    diff_range(fresh, used, INST_BASE, INST_SIZE, "NOL instance")
    diff_range(fresh, used, PREP_BASE, PREP_SIZE, "Prepared template buffer")


if __name__ == "__main__":
    main()
