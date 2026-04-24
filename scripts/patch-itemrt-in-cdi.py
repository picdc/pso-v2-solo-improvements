#!/usr/bin/env python3
"""Patch ITEMRT.AFS directly in a PSO v2 DC CDI file (in-place sector overwrite).

Works on the Aleron Ives Enhancement Pack CDI, whose session 2 track 2 uses
Mode 2 Form 1 sectors (2336 bytes per sector on disc, storing 2048 user bytes
sandwiched between an 8-byte subheader and 280 bytes of EDC/ECC).

Validated with the EP CDI (2026-04-24) where ITEMRT.AFS starts at CDI file
offset 0x27E40400 (sector boundary). The AFS magic appears at 0x27E40408
(user data start = subheader end).

The new AFS must be **exactly the same size as the original** (606208 bytes =
296 sectors on the EP CDI). The script re-writes each 2048-byte chunk into
the user-data area of the corresponding sector. EDC/ECC trailing bytes are
**left untouched** — Flycast does not verify them (cf. flycast/core/imgread/
cdi.cpp parser). For a physical CD-R burn, EDC/ECC would need recomputation.

Usage:
    python3 scripts/patch-itemrt-in-cdi.py INPUT.cdi NEW_ITEMRT.AFS OUTPUT.cdi

Steps before running:
    1. Generate the new AFS from our redesigned JSON:
       cd newserv && ./build/newserv convert-rare-item-set \\
           ../data/rare-table-v2-redesigned.cdi.json ../data/ITEMRT.new.afs
    2. Ensure its size matches original (606208 bytes for EP).
    3. Run this script to produce the modified CDI.

The script validates every sector boundary it writes to (checking subheader
pattern 00000800 00000800 is present) before patching.
"""
import shutil
import sys
from pathlib import Path

# EP-specific constants (verified 2026-04-24). Other versions of PSO v2 DC
# may differ; re-run the "locate AFS magic in CDI" probe if porting to
# another image.
ITEMRT_FIRST_SECTOR_CDI_OFFSET = 0x27E40400
ITEMRT_SECTOR_COUNT = 296
SECTOR_SIZE = 2336
USER_DATA_SIZE = 2048
SUBHEADER_SIZE = 8

EXPECTED_SUBHEADER = bytes.fromhex("0000080000000800")
AFS_MAGIC = b"AFS\0"
EXPECTED_AFS_SIZE = ITEMRT_SECTOR_COUNT * USER_DATA_SIZE  # 606208


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} INPUT.cdi NEW_ITEMRT.AFS OUTPUT.cdi", file=sys.stderr)
        sys.exit(1)

    input_cdi = Path(sys.argv[1])
    new_afs_path = Path(sys.argv[2])
    output_cdi = Path(sys.argv[3])

    if not input_cdi.exists():
        sys.exit(f"Input CDI not found: {input_cdi}")
    if not new_afs_path.exists():
        sys.exit(f"New AFS not found: {new_afs_path}")
    if output_cdi.exists():
        sys.exit(f"Output CDI already exists (refusing to overwrite): {output_cdi}")

    new_afs = new_afs_path.read_bytes()
    if len(new_afs) != EXPECTED_AFS_SIZE:
        sys.exit(
            f"New AFS size mismatch: got {len(new_afs):,} bytes, "
            f"expected {EXPECTED_AFS_SIZE:,} (must match original for in-place overwrite)"
        )
    if new_afs[:4] != AFS_MAGIC:
        sys.exit("New AFS missing AFS\\0 magic header")

    # Copy input → output, then patch the output in place.
    print(f"Copying {input_cdi} → {output_cdi} ({input_cdi.stat().st_size:,} bytes)...")
    shutil.copyfile(input_cdi, output_cdi)

    # Sanity check: subheader + AFS magic at expected position.
    with output_cdi.open("rb") as f:
        f.seek(ITEMRT_FIRST_SECTOR_CDI_OFFSET)
        head = f.read(12)
    if head[:8] != EXPECTED_SUBHEADER:
        sys.exit(
            f"Sanity check failed: unexpected subheader at {ITEMRT_FIRST_SECTOR_CDI_OFFSET:#x}: "
            f"{head[:8].hex()} (expected {EXPECTED_SUBHEADER.hex()})"
        )
    if head[8:12] != AFS_MAGIC:
        sys.exit(
            f"Sanity check failed: no AFS magic at user-data offset in first sector: "
            f"{head[8:12].hex()}"
        )
    print(f"✅ Sector structure verified at {ITEMRT_FIRST_SECTOR_CDI_OFFSET:#x}")

    # Patch each sector.
    print(f"Patching {ITEMRT_SECTOR_COUNT} sectors × {USER_DATA_SIZE} bytes...")
    with output_cdi.open("r+b") as f:
        patched_bytes = 0
        for sector_idx in range(ITEMRT_SECTOR_COUNT):
            sector_offset = ITEMRT_FIRST_SECTOR_CDI_OFFSET + sector_idx * SECTOR_SIZE
            # Verify subheader at this sector boundary
            f.seek(sector_offset)
            subheader = f.read(SUBHEADER_SIZE)
            if subheader != EXPECTED_SUBHEADER:
                sys.exit(
                    f"Sector {sector_idx} at {sector_offset:#x}: unexpected subheader "
                    f"{subheader.hex()} (expected {EXPECTED_SUBHEADER.hex()}). "
                    f"Aborting — CDI layout not as assumed."
                )
            # Write user data for this sector
            user_data = new_afs[sector_idx * USER_DATA_SIZE : (sector_idx + 1) * USER_DATA_SIZE]
            f.seek(sector_offset + SUBHEADER_SIZE)
            f.write(user_data)
            patched_bytes += len(user_data)

    print(f"✅ Wrote {patched_bytes:,} bytes across {ITEMRT_SECTOR_COUNT} sectors")

    # Post-patch verification: read first sector's user data, compare to source
    with output_cdi.open("rb") as f:
        f.seek(ITEMRT_FIRST_SECTOR_CDI_OFFSET + SUBHEADER_SIZE)
        first_user = f.read(USER_DATA_SIZE)
    if first_user != new_afs[:USER_DATA_SIZE]:
        sys.exit("Post-patch verification failed: first sector's user data does not match new AFS")
    print(f"✅ Post-patch verification OK. Output CDI at {output_cdi}")
    print()
    print("Note: EDC/ECC trailing bytes were NOT recalculated. Flycast is fine with this.")
    print("For physical CD-R burning, a separate EDC/ECC recompute pass is needed.")


if __name__ == "__main__":
    main()
