#!/usr/bin/env python3
"""Inject one offline PSO v2 DC quest into newserv's quest index.

Source :
  - BIN : offline-quests/QUEST##_E.BIN (extracted from the EP CDI)
  - DAT : PSO/QUEST##_J.DAT inside cdi-work/stage1-extract/tdata02.iso

Both CDI-extracted files are RAW (uncompressed). newserv expects the quest
index to contain PRS-compressed BIN+DAT, so this script pipes them through
`newserv compress-prs` after copying.

Target :
  - newserv/system/quests/offline-quests/q{target_id}-dc-e.bin  (PRS-compressed)
  - newserv/system/quests/offline-quests/q{target_id}-dc.dat    (PRS-compressed)

The DAT naming in newserv's convention is version-specific (no language suffix —
layouts are shared across EN/JP/FR/etc.). The BIN IS language-specific so we
keep the `-e` suffix.

Usage:
    python3 scripts/inject-offline-quest.py SRC_QUEST_NUM DST_QUEST_ID

Example: `python3 scripts/inject-offline-quest.py 5 505` imports QUEST05_E.BIN +
QUEST05_J.DAT as q505 in the offline-quests category.
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BIN_SRC = REPO / "offline-quests"
DAT_ISO = REPO / "cdi-work" / "stage1-extract" / "tdata02.iso"
DST_DIR = REPO / "newserv" / "system" / "quests" / "offline-quests"
NEWSERV = REPO / "newserv" / "build" / "newserv"
NEWSERV_CWD = REPO / "newserv"  # config.json is here

PREGAP = 105000


def compress_prs(raw: bytes, label: str) -> bytes:
    """Run raw bytes through newserv's compress-prs CLI."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp_in:
        tmp_in.write(raw)
        tmp_in_path = Path(tmp_in.name)
    tmp_out_path = tmp_in_path.with_suffix(".prs")
    try:
        subprocess.run(
            [str(NEWSERV), "compress-prs", str(tmp_in_path), str(tmp_out_path)],
            cwd=str(NEWSERV_CWD),
            check=True,
            capture_output=True,
        )
        compressed = tmp_out_path.read_bytes()
        print(f"  compressed {label}: {len(raw):,} → {len(compressed):,} bytes ({100*len(compressed)/len(raw):.1f}%)")
        return compressed
    finally:
        tmp_in_path.unlink(missing_ok=True)
        tmp_out_path.unlink(missing_ok=True)


def read_iso_dir(f, lba, size):
    f.seek((lba - PREGAP) * 2048)
    data = f.read(size)
    out, idx = [], 0
    while idx < len(data):
        rec_len = data[idx]
        if rec_len == 0:
            idx = (idx + 2048) & ~0x7FF
            if idx >= len(data):
                break
            continue
        n_len = data[idx + 32]
        name = data[idx + 33 : idx + 33 + n_len].decode("ascii", errors="replace")
        extent = struct.unpack("<I", data[idx + 2 : idx + 6])[0]
        sz = struct.unpack("<I", data[idx + 10 : idx + 14])[0]
        is_dir = bool(data[idx + 25] & 0x02)
        out.append((name, extent, sz, is_dir))
        idx += rec_len
    return out


def extract_dat_from_iso(quest_num: int) -> bytes:
    """Read PSO/QUEST{NN}_J.DAT from the tdata02 ISO (GD-ROM pregap-adjusted)."""
    target = f"QUEST{quest_num:02d}_J.DAT;1"
    with DAT_ISO.open("rb") as f:
        root = read_iso_dir(f, 105023, 2048)
        pso_dir = next((e for e in root if e[0] == "PSO" and e[3]), None)
        if pso_dir is None:
            raise RuntimeError("PSO/ dir not found in tdata02.iso")
        pso = read_iso_dir(f, pso_dir[1], pso_dir[2])
        entry = next((e for e in pso if e[0].upper() == target.upper()), None)
        if entry is None:
            raise RuntimeError(f"{target} not found in PSO/")
        _, ext, sz, _ = entry
        f.seek((ext - PREGAP) * 2048)
        return f.read(sz)


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} SRC_QUEST_NUM DST_QUEST_ID", file=sys.stderr)
        sys.exit(1)

    src_num = int(sys.argv[1])
    dst_id = int(sys.argv[2])

    bin_src = BIN_SRC / f"QUEST{src_num:02d}_E.BIN"
    if not bin_src.exists():
        sys.exit(f"Source BIN not found: {bin_src}")
    if not DAT_ISO.exists():
        sys.exit(f"tdata02.iso not found: {DAT_ISO}")

    DST_DIR.mkdir(parents=True, exist_ok=True)
    dst_bin = DST_DIR / f"q{dst_id:03d}-dc-e.bin"
    dst_dat = DST_DIR / f"q{dst_id:03d}-dc.dat"

    if dst_bin.exists() or dst_dat.exists():
        sys.exit(f"Destination files already exist ({dst_bin} or {dst_dat})")

    bin_raw = bin_src.read_bytes()
    print(f"BIN: {bin_src} ({len(bin_raw):,} raw bytes)")
    bin_compressed = compress_prs(bin_raw, "BIN")
    dst_bin.write_bytes(bin_compressed)

    dat_raw = extract_dat_from_iso(src_num)
    print(f"DAT: QUEST{src_num:02d}_J.DAT ({len(dat_raw):,} raw bytes)")
    dat_compressed = compress_prs(dat_raw, "DAT")
    dst_dat.write_bytes(dat_compressed)

    print(f"\n✅ Injected q{dst_id:03d} (QUEST{src_num:02d}_E) into offline-quests category.")
    print(f"   Remember: ensure QuestCategories in config.json includes 'offline-quests' entry.")


if __name__ == "__main__":
    main()
