#!/usr/bin/env python3
"""Apply the NoWeaponDrop patch statically to an UNSCRAMBLED 1ST_READ.BIN.

The patch targets the "player has no-weapon-drop flag" reader function at RAM
address 0x8C02BBA0 on PSO v2 DC (2OEF and siblings). We overwrite the first
4 bytes of that function with `rts; mov #1, r0` so it always returns 1,
disabling weapon drops on death entirely.

This script **scans the binary for the 8-byte signature** of the reader function
instead of hard-coding a file offset. This is robust to:
  - Different load-base addresses (1ST_READ.BIN is typically loaded at
    0x8C010000 on Dreamcast, giving file offset 0x1BBA0; RAM dumps starting
    at 0x8C000000 have it at 0x2BBA0).
  - Enhancement Pack or other mods that may have shifted the binary.

Original bytes at reader (signature to find):
    04 D0 4E 03 04 D0 09 23  (2x `mov.l @(disp,pc),r0` + next instructions)

Patched bytes at reader:
    0B 00 01 E0 04 D0 09 23  (`rts; mov #1,r0` replaces the first 2 instructions)

Source patch: newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s

Usage:
    python3 scripts/patch-noweapondrop-static.py INPUT_UNSCRAMBLED.BIN OUTPUT.BIN

Requires the 1ST_READ.BIN to be UNSCRAMBLED first (use mksdiso/bin/scramble -u).
The output should be re-scrambled before placing back in the ISO.
"""
import sys
from pathlib import Path

# 28-byte signature uniquely identifies the "no-weapon-drop flag reader" at
# RAM address 0x8C02BBA0. The first 16 bytes appear 3 times in the binary
# (3 similar flag-reader functions); bytes 16-27 disambiguate to our target.
SIGNATURE = bytes.fromhex("04D04E0304D0092338231A3101710B00136000005003000000000010")
PATCH_BYTES = bytes.fromhex("0B0001E0")  # rts; mov #1, r0 (SH-4 LE)
# Post-patch: first 4 bytes become PATCH_BYTES, rest of signature unchanged
ALREADY_PATCHED = PATCH_BYTES + SIGNATURE[4:]


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} INPUT.BIN OUTPUT.BIN", file=sys.stderr)
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2])

    data = bytearray(inp.read_bytes())
    print(f"Loaded {inp} ({len(data):,} bytes)")

    # Check if already patched
    if ALREADY_PATCHED in bytes(data):
        idx = bytes(data).index(ALREADY_PATCHED)
        print(f"File already patched at offset {idx:#x}. Nothing to do.")
        out.write_bytes(bytes(data))
        return

    # Locate signature
    idx = bytes(data).find(SIGNATURE)
    if idx < 0:
        print(
            f"ERROR: signature not found in {inp}. "
            f"Expected bytes {SIGNATURE.hex(' ').upper()} somewhere in the "
            f"UNSCRAMBLED 1ST_READ.BIN for PSO v2 DC (2OEF or compatible).",
            file=sys.stderr,
        )
        sys.exit(2)

    # Check for uniqueness — there should be exactly ONE match to avoid patching
    # the wrong site.
    second = bytes(data).find(SIGNATURE, idx + 1)
    if second >= 0:
        print(
            f"ERROR: signature found at multiple offsets ({idx:#x}, {second:#x}, ...). "
            "Cannot safely patch — ambiguous target.",
            file=sys.stderr,
        )
        sys.exit(3)

    print(f"Signature found at offset {idx:#x}")
    print(f"Before: {' '.join(f'{b:02X}' for b in data[idx:idx+8])}")

    data[idx : idx + 4] = PATCH_BYTES

    print(f"After:  {' '.join(f'{b:02X}' for b in data[idx:idx+8])}")
    out.write_bytes(bytes(data))
    print(f"Wrote {out} ({len(data):,} bytes)")


if __name__ == "__main__":
    main()
