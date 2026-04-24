#!/usr/bin/env python3
"""Inject one offline PSO v2 DC quest into newserv's quest index (all languages).

Source (all read from cdi-work/stage1-extract/tdata02.iso):
  - BINs : /PSO/QUEST/QUEST##_{E,F,G,J,S}.BIN (5 language versions per quest)
  - DAT  : /PSO/QUEST##_J.DAT (single shared DAT at /PSO/ top level — the
           J suffix is historical; the layout format is language-independent)

All CDI-extracted files are RAW (uncompressed). newserv expects the quest
index to contain PRS-compressed BIN+DAT, so this script pipes them through
`newserv compress-prs` before writing.

Target :
  - newserv/system/quests/offline-quests/q{target_id}-dc-{e,f,g,j,s}.bin
  - newserv/system/quests/offline-quests/q{target_id}-dc.dat

Usage:
    python3 scripts/inject-offline-quest.py SRC_QUEST_NUM DST_QUEST_ID

Example: `python3 scripts/inject-offline-quest.py 5 505` imports QUEST05 in
all 5 languages and its shared DAT as quest id 505 under offline-quests.
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DAT_ISO = REPO / "cdi-work" / "stage1-extract" / "tdata02.iso"
DST_DIR = REPO / "newserv" / "system" / "quests" / "offline-quests"
NEWSERV = REPO / "newserv" / "build" / "newserv"
NEWSERV_CWD = REPO / "newserv"  # config.json is here

PREGAP = 105000

# Map CDI language suffix → newserv language suffix.
LANG_MAP = {"E": "e", "F": "f", "G": "g", "J": "j", "S": "s"}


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


def extract_quest_bin_from_iso(f, quest_dir_entries, quest_num: int, cdi_lang: str) -> bytes:
    """Read /PSO/QUEST/QUEST##_{LANG}.BIN from the ISO (already-located directory entries)."""
    target = f"QUEST{quest_num:02d}_{cdi_lang}.BIN;1"
    entry = next((e for e in quest_dir_entries if e[0].upper() == target.upper()), None)
    if entry is None:
        raise RuntimeError(f"{target} not found in PSO/QUEST/")
    _, ext, sz, _ = entry
    f.seek((ext - PREGAP) * 2048)
    return f.read(sz)


def extract_dat_from_iso(f, pso_dir_entries, quest_num: int) -> bytes:
    """Read /PSO/QUEST##_J.DAT from the ISO (shared DAT, lives at PSO/ top level, not in PSO/QUEST/)."""
    target = f"QUEST{quest_num:02d}_J.DAT;1"
    entry = next((e for e in pso_dir_entries if e[0].upper() == target.upper()), None)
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

    if not DAT_ISO.exists():
        sys.exit(f"tdata02.iso not found: {DAT_ISO}")

    DST_DIR.mkdir(parents=True, exist_ok=True)

    # Check no language's target exists yet (avoid partial overwrite).
    dst_dat = DST_DIR / f"q{dst_id:03d}-dc.dat"
    all_targets = [DST_DIR / f"q{dst_id:03d}-dc-{l}.bin" for l in LANG_MAP.values()] + [dst_dat]
    existing = [p for p in all_targets if p.exists()]
    if existing:
        sys.exit(f"Destination files already exist: {existing}")

    # One ISO open — locate PSO/ and PSO/QUEST/ directory entries once.
    with DAT_ISO.open("rb") as f:
        root = read_iso_dir(f, 105023, 2048)
        pso_dir = next((e for e in root if e[0] == "PSO" and e[3]), None)
        if pso_dir is None:
            sys.exit("PSO/ dir not found in tdata02.iso")
        pso_entries = read_iso_dir(f, pso_dir[1], pso_dir[2])

        quest_dir = next((e for e in pso_entries if e[0] == "QUEST" and e[3]), None)
        if quest_dir is None:
            sys.exit("PSO/QUEST/ dir not found in tdata02.iso")
        quest_entries = read_iso_dir(f, quest_dir[1], quest_dir[2])

        # BIN per language.
        for cdi_lang, newserv_lang in LANG_MAP.items():
            dst_bin = DST_DIR / f"q{dst_id:03d}-dc-{newserv_lang}.bin"
            raw = extract_quest_bin_from_iso(f, quest_entries, src_num, cdi_lang)
            print(f"BIN ({cdi_lang}): QUEST{src_num:02d}_{cdi_lang}.BIN ({len(raw):,} raw bytes)")
            compressed = compress_prs(raw, f"BIN-{cdi_lang}")
            dst_bin.write_bytes(compressed)

        # Shared DAT.
        dat_raw = extract_dat_from_iso(f, pso_entries, src_num)
        print(f"DAT: QUEST{src_num:02d}_J.DAT ({len(dat_raw):,} raw bytes)")
        dat_compressed = compress_prs(dat_raw, "DAT")
        dst_dat.write_bytes(dat_compressed)

    print(f"\n✅ Injected q{dst_id:03d} (QUEST{src_num:02d}, 5 languages) into offline-quests category.")
    print(f"   Remember: ensure QuestCategories in config.json includes 'offline-quests' entry.")


if __name__ == "__main__":
    main()
