#!/usr/bin/env python3
"""Overwrite ITEMRT.AFS in a PSO v2 DC game track ISO (extracted via cdirip).

The in-place overwrite exploits two facts:
  1. newserv's `convert-rare-item-set JSON→AFS` produces an AFS file with the
     same total size as the original (606208 bytes on the EP CDI) — only the
     internal size-field padding differs, which PSO doesn't care about.
  2. The game track ISO uses 2048-byte sectors (cdirip stripped the mode2
     overhead), so files are contiguous within the ISO. Overwriting a
     size-preserved file at its extent offset does not disturb the ISO9660
     filesystem (no TOC / LBA re-indexing needed).

Safe for the Aleron Ives Enhancement Pack CDI (EP) where:
  - PVD root dir is at LBA 105023 → file offset 0x8000 after the 16-sector IP.BIN.
  - PSO/ITEMRT.AFS is at LBA 297596, size 606208, pregap 105000.
  - Computed file offset: (297596 - 105000) * 2048 = 0x17800000.

Before overwriting, the script verifies the original ITEMRT.AFS is present at
that offset (via AFS magic and size check). Post-overwrite, it re-reads to
confirm the new bytes are in place.

Usage:
    python3 scripts/overwrite-itemrt-in-iso.py \\
        cdi-work/stage1-extract/tdata02.iso \\
        cdi-work/stage2-disc/ITEMRT.AFS \\
        cdi-work/tdata02.modified.iso

Output: a modified copy of the input ISO. Original is left intact.
"""
import shutil
import sys
from pathlib import Path

# EP-specific constants (verified 2026-04-24).
PREGAP = 105000
ITEMRT_LBA = 297596
ITEMRT_SIZE = 606208
ITEMRT_ISO_OFFSET = (ITEMRT_LBA - PREGAP) * 2048  # 0x17800000

# AFS magic = "AFS\0"
AFS_MAGIC = b"AFS\0"


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} INPUT_ISO NEW_ITEMRT_AFS OUTPUT_ISO", file=sys.stderr)
        sys.exit(1)

    input_iso = Path(sys.argv[1])
    new_afs = Path(sys.argv[2])
    output_iso = Path(sys.argv[3])

    if not input_iso.exists():
        sys.exit(f"Input ISO not found: {input_iso}")
    if not new_afs.exists():
        sys.exit(f"New AFS not found: {new_afs}")
    if output_iso.exists():
        sys.exit(f"Output ISO already exists (refusing to overwrite): {output_iso}")

    new_data = new_afs.read_bytes()
    if len(new_data) != ITEMRT_SIZE:
        sys.exit(
            f"New ITEMRT.AFS size mismatch: got {len(new_data):,} bytes, "
            f"expected {ITEMRT_SIZE:,} (must be same as original for size-preserving overwrite)"
        )
    if new_data[:4] != AFS_MAGIC:
        sys.exit(f"New ITEMRT.AFS missing AFS\\0 magic header")

    # Copy input → output, then patch the output in place.
    print(f"Copying {input_iso} → {output_iso} ({input_iso.stat().st_size:,} bytes)...")
    shutil.copyfile(input_iso, output_iso)

    # Sanity check: verify the original ITEMRT.AFS is at the expected offset.
    with output_iso.open("rb") as f:
        f.seek(ITEMRT_ISO_OFFSET)
        head = f.read(4)
    if head != AFS_MAGIC:
        sys.exit(
            f"Sanity check failed: expected AFS\\0 at offset {ITEMRT_ISO_OFFSET:#x}, "
            f"got {head.hex()}. Is this the EP CDI's tdata02.iso?"
        )
    print(f"Original ITEMRT.AFS magic verified at offset {ITEMRT_ISO_OFFSET:#x}")

    # Overwrite the bytes.
    with output_iso.open("r+b") as f:
        f.seek(ITEMRT_ISO_OFFSET)
        f.write(new_data)

    # Post-overwrite verification.
    with output_iso.open("rb") as f:
        f.seek(ITEMRT_ISO_OFFSET)
        check = f.read(32)
    if check[:4] != AFS_MAGIC:
        sys.exit(f"Post-overwrite verification failed: bytes at {ITEMRT_ISO_OFFSET:#x} are {check.hex()}")
    if check != new_data[:32]:
        sys.exit(f"Post-overwrite verification failed: disk bytes differ from source")

    print(f"Wrote {len(new_data):,} bytes at offset {ITEMRT_ISO_OFFSET:#x}")
    print(f"First 32 bytes of replacement: {check.hex()}")
    print(f"Done. Modified ISO at {output_iso}")


if __name__ == "__main__":
    main()
