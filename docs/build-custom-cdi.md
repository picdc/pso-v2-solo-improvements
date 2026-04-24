# Runbook — build a custom PSO v2 DC CDI

_Last updated: 2026-04-24_

This runbook describes how to produce a custom Phantasy Star Online Ver.2 Dreamcast CDI that bakes in :
- **NoWeaponDrop** patch applied statically to the PSO binary (no runtime AutoPatches needed).
- **Custom rare drop tables** (`ITEMRT.AFS`) — the `rare-table-v2-redesigned.json` output, collapsed to PSO's native 1-drop-per-monster constraint.

Source CDI : the Aleron Ives **Enhancement Pack** selfboot disc (`IVES_PSOV2_US_R2_EP.cdi`). The custom drops are layered on top of EP (our redesign uses EP's Ludicrous rates as input).

Network connection is **unchanged** — the CDI still connects to a private newserv via DreamPi/DNS (no IP patching in the binary).

> **Status** : path for drop-table modification is validated end-to-end. Path for static NoWeaponDrop patching is **blocked** (signature not found in extracted 1ST_READ.BIN / 2_DP.BIN — PSO binary likely loaded via selfboot-specific mechanism we haven't fully reverse-engineered yet). See §"Known blockers" at the end.

## Prerequisites

Installed tools :
- `cdirip` (built at `cdirip/cdirip` in this repo).
- `mksdiso` and its helpers (`scramble`, `isofix`, etc.) at `mksdiso/bin/`.
- `newserv` built at `newserv/build/newserv`.
- `python3` (3.11+ assumed).
- `isoinfo` (system package `cdrtools` or `genisoimage` on most distros).
- `genisoimage` or `mkisofs` (same package family) — for ISO rebuild.

Source files :
- EP CDI at `~/Downloads/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi` (520 MB). This is the Aleron Ives selfboot release (April 2015), downloadable from the community torrent / psopalace.funurl.com.
- `data/rare-table-v2-redesigned.json` — our custom drop table (this repo).

Work directory layout used below :
```
cdi-work/
├── stage1-extract/     # cdirip output: tdata01.iso + tdata02.iso
├── stage2-disc/        # extracted files from the data track (1ST_READ, ITEMRT.AFS, ...)
├── stage3-iso-root/    # modified file tree to rebuild the ISO
└── output/             # final custom CDI
```

## Procedure

### Step 1 — Extract the CDI tracks

```bash
cd .
mkdir -p cdi-work/stage1-extract
cd cdi-work/stage1-extract
../../cdirip/cdirip ~/Downloads/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi -iso
# Outputs: tdata01.iso (192 MB, DreamPassport/selfboot session) and tdata02.iso (497 MB, PSO game track).
```

Verify :
```bash
file tdata01.iso tdata02.iso
# tdata02.iso should report: 'Sega Dreamcast disc image: "PSO VER.2" (MK-51193, V1.004) (2048-byte sectors)'
```

### Step 2 — Extract files from the PSO data track

The data track (`tdata02.iso`) starts with a 0x8000-byte IP.BIN followed by an ISO9660 filesystem. PSO on Dreamcast uses **GD-ROM pregap addressing** : LBAs in the filesystem PVD are offset by the pregap (computed at **105000** for EP). Standard `isoinfo` fails because of this ; use a custom Python extractor.

```bash
mkdir -p ../stage2-disc
python3 <<'EOF'
import struct
from pathlib import Path

PREGAP = 105000  # verified empirically for EP CDI; re-check for other discs
SRC = Path('tdata02.iso')
DST = Path('../stage2-disc')
DST.mkdir(exist_ok=True)

def read_dir(f, lba, size):
    f.seek((lba - PREGAP) * 2048)
    data = f.read(size)
    out = []
    idx = 0
    while idx < len(data):
        rec_len = data[idx]
        if rec_len == 0:
            idx = (idx + 2048) & ~0x7FF
            if idx >= len(data):
                break
            continue
        name_len = data[idx + 32]
        name = data[idx + 33 : idx + 33 + name_len].decode('ascii', errors='replace')
        extent = struct.unpack('<I', data[idx+2:idx+6])[0]
        file_size = struct.unpack('<I', data[idx+10:idx+14])[0]
        is_dir = bool(data[idx+25] & 0x02)
        out.append((name, extent, file_size, is_dir))
        idx += rec_len
    return out

with SRC.open('rb') as f:
    # Root dir at LBA 105023 (from PVD), size 2048 bytes
    root = read_dir(f, 105023, 2048)
    for name, extent, size, is_dir in root:
        if name in ('\x00', '\x01'):  # self / parent
            continue
        if name == 'PSO':
            pso = read_dir(f, extent, size)
            for n, e, s, d in pso:
                if any(kw in n.upper() for kw in ('ITEMRT.AFS', 'ITEMPT.AFS', 'ITEMPMT.PRS')):
                    f.seek((e - PREGAP) * 2048)
                    (DST / n.rstrip(';1')).write_bytes(f.read(s))
                    print(f'Extracted PSO/{n}')
        elif name.upper() in ('1ST_READ.BIN;1', '2_DP.BIN;1'):
            f.seek((extent - PREGAP) * 2048)
            (DST / name.rstrip(';1')).write_bytes(f.read(size))
            print(f'Extracted {name}')
EOF
```

Expected extracted files in `stage2-disc/` :
- `1ST_READ.BIN` (157 KB — selfboot loader)
- `2_DP.BIN` (2.85 MB — DreamPassport loader)
- `ITEMRT.AFS` (592 KB — rare drop table)
- `ITEMPT.AFS` (672 KB — common drop probabilities)
- `ITEMPMT.PRS` (9 KB — item parameters)

Also preserve IP.BIN :
```bash
dd if=../stage1-extract/tdata02.iso of=../stage2-disc/IP.BIN bs=2048 count=16
```

### Step 3 — [BLOCKED] Unscramble and patch 1ST_READ.BIN

**Known blocker** : the NoWeaponDrop reader signature (`04 D0 4E 03 04 D0 09 23 38 23 1A 31 01 71 0B 00 …`) is not present in `1ST_READ.BIN` nor `2_DP.BIN`, before or after descrambling with `mksdiso/bin/scramble -d`. The PSO binary that contains this function must be loaded through a mechanism we haven't identified (probably an AFS archive or a PRS-compressed blob loaded at runtime). Until this is resolved, the NoWeaponDrop static patch cannot be applied to this CDI.

Expected workflow once resolved (reference) :
```bash
../../mksdiso/bin/scramble -d 1ST_READ.BIN 1ST_READ.UNSCRAMBLED.BIN
python3 ../../scripts/patch-noweapondrop-static.py 1ST_READ.UNSCRAMBLED.BIN 1ST_READ.UNSCRAMBLED.PATCHED.BIN
../../mksdiso/bin/scramble 1ST_READ.UNSCRAMBLED.PATCHED.BIN 1ST_READ.BIN
```

The patch script (`scripts/patch-noweapondrop-static.py`) locates a unique 28-byte signature and overwrites 4 bytes with `rts; mov #1, r0` (SH-4 little-endian `0B 00 01 E0`).

**To unblock** : identify which disc file contains the PSO main executable (reader function at RAM `0x8C02BBA0` in a running session). Candidates to investigate : scan every `.AFS` / `.PRS` archive for the 4-byte signature `04 D0 4E 03` ; or decompress large `.PRS` files (e.g. `ITEMRTT.PRS` at 1 MB) ; or check how the Aleron Ives selfboot wrapper hands control to PSO.

### Step 4 — Collapse multi-drop monsters in the redesigned JSON

PSO's native `.afs` rare-drop format supports only **one drop per (monster, section, difficulty)**. Boxes can have multiple drops. Our redesigned JSON has multi-drops for 352 monsters — they must be collapsed to the first drop.

```bash
cd .
python3 scripts/collapse-rare-table-monsters.py \
    data/rare-table-v2-redesigned.json \
    data/rare-table-v2-redesigned.cdi.json
# Expected : "Collapsed 352 monster entries, removed 508 extra drops"
```

If you skip this step, `convert-rare-item-set` will `runtime_error` (cf. `newserv/src/RareItemSet.cc:179-197`).

### Step 5 — Generate `ITEMRT.AFS` from the collapsed JSON

```bash
cd newserv
./build/newserv convert-rare-item-set \
    ../data/rare-table-v2-redesigned.cdi.json \
    ../cdi-work/stage2-disc/ITEMRT.AFS
# The new ITEMRT.AFS replaces the one extracted in step 2.
```

Sanity check : output size should be similar to the original (≈ 600 KB). Byte-level identical is not expected (newserv uses slightly different padding for AFS size fields), but both are valid AFS files.

Verification roundtrip : `AFS → JSON → AFS` on the **original** EP `ITEMRT.AFS` does NOT produce a byte-identical file (the padding difference above). This is expected. The game reads AFS via its TOC, so the padding difference is inert.

### Step 6 — [OUT OF SCOPE] Common drop probabilities

We do **not** modify `ITEMPT.AFS` (common item probabilities) in this pass. The EP CDI already has tweaked common rates ; our redesign only adjusts rare drops. If you want to touch commons, that's a separate effort :
1. Extract / convert `ITEMPT.AFS` via `newserv convert-common-item-set` (if available) or similar.
2. Modify.
3. Replace in `stage2-disc/`.

### Step 7 — Rebuild the ISO data track

Assemble a directory tree with the **entire original disc content** plus our replacements (new `ITEMRT.AFS`, new `1ST_READ.BIN` once unblocked). The simplest approach : do a full extract of tdata02.iso (all files, not just the ones in Step 2), then overwrite the files we changed.

> **TODO** : write a helper script (`scripts/extract-tdata-full.py`) that walks every directory on the disc and writes each file to `stage3-iso-root/` preserving paths. Currently the runbook only extracts the files we directly modify.

Then rebuild with `mkisofs` / `genisoimage` :
```bash
cd cdi-work
genisoimage -o stage3.iso \
    -V IVES_PSOV2_US_R2_EP \
    -l -C "<session_start,track_start>" -r \
    stage3-iso-root/
```

The `-C` values must be read from the original ISO — extract them via `isoinfo -d -i tdata02.iso`. For a Dreamcast disc this gets complicated because GD-ROM has two sessions ; standard `mkisofs` produces a single-session ISO.

> **TODO** : validate the rebuild toolchain end-to-end by doing a full **no-modification roundtrip** first : extract → repackage → CDI → boot in Flycast. If the roundtrip produces a working disc, the toolchain is correct.

### Step 8 — Repack into a CDI

```bash
../mksdiso/bin/mksdiso -k stage3.iso output/pso-v2-solo-custom.cdi
```

> **TODO** : confirm exact CLI of `mksdiso -k` (the readme in `mksdiso/` may have details we haven't documented yet).

## Verification

1. **AFS roundtrip sanity** : `newserv convert-rare-item-set ITEMRT.AFS /tmp/check.json` then re-convert JSON back to AFS — both AFS files should have the same size (606208 bytes for EP). **Validated 2026-04-24**.
2. **Toolchain roundtrip** : extract CDI → rebuild CDI without any modification → boots in Flycast with identical behaviour to the original. **TODO** (step 7 blocker).
3. **NoWeaponDrop activation** : once the static patch path is unblocked, in Flycast, kill the player while holding a weapon → it should not drop. Run a parallel test with the original CDI to confirm the behaviour difference.
4. **Drop table activation (offline)** : in Flycast, play offline (no newserv) in Forest 1 or similar zone, kill 50 enemies in a specific section ID (e.g. Skyly for Hunter-only per our redesign), verify drops match the expected rates from `docs/pso-v2-loot-review-table.md`.
5. **Drop table activation (online)** : connect to newserv via DreamPi ; drops should come from newserv's `rare-table-v2.json` (server-side overrides the CDI's `ITEMRT.AFS`). The CDI-side change is purely a fallback for offline play.
6. **Network** : verify `IP.BIN` and `1ST_READ.BIN` contain no hardcoded IP — we haven't introduced any network patches.

## Troubleshooting

**"Cannot open the file as archive" on tdata02.iso with 7z** : expected. tdata02 is a Dreamcast GD-ROM image (IP.BIN + ISO9660), not a standard ISO. Use the Python extractor in Step 2.

**`isoinfo -l` returns empty directory listing on tdata02** : this is the pregap offset issue. Standard `isoinfo` assumes LBA 0 at file start, but GD-ROM LBAs start at 45000 (standard) or 105000 (EP). Use the Python extractor that applies the pregap correction.

**`convert-rare-item-set` throws `monster spec contains multiple drops and cannot be converted to ItemRT format`** : you forgot Step 4 (collapse-rare-table-monsters.py).

**`scramble -d` produces a file that still looks scrambled** : the mksdiso scramble might use a different algorithm than the BIOS. Workaround : try `scramble` (without `-d`) to see if the algorithm is symmetric and both operations are identical.

## Redistribution notes

**Do not redistribute the CDI binary** — it contains copyrighted PSO code. Only distribute :
- The scripts in `scripts/` (`patch-noweapondrop-static.py`, `collapse-rare-table-monsters.py`).
- The redesigned JSON (`data/rare-table-v2-redesigned.json`).
- This runbook (`docs/build-custom-cdi.md`).

End users bring their own EP CDI and run the scripts themselves. This matches how the Enhancement Pack itself is distributed (via torrent from the original authors) — we add a modification layer on top but don't redistribute the base game.

## Known blockers (as of 2026-04-24)

1. **NoWeaponDrop signature not found** in extracted `1ST_READ.BIN` or `2_DP.BIN`, descrambled or not. Need to identify the selfboot bootstrap path that loads the PSO main executable. Likely candidates :
   - Scan all `.AFS` archives for the 4-byte pattern `04 D0 4E 03`.
   - Decompress the larger `.PRS` files and re-scan.
   - Trace the selfboot boot sequence (maybe DP loads PSO from a specific file via a scheme we don't know yet).
2. **ISO rebuild toolchain not validated** — Step 7/8 need a roundtrip test before being trusted for a release build.
3. **IP.BIN preservation** — we save the 16-sector IP.BIN but haven't confirmed that `genisoimage` can bundle it correctly into a Dreamcast-bootable image. `mksdiso -k` might handle this but the CLI details are not yet documented in our runbook.

## Related files

- `scripts/collapse-rare-table-monsters.py` — JSON collapse for monster multi-drops
- `scripts/patch-noweapondrop-static.py` — static SH-4 patch for 1ST_READ.BIN
- `data/rare-table-v2-redesigned.json` — input drop table
- `data/rare-table-v2-redesigned.cdi.json` — collapsed, CDI-ready (generated)
- `docs/pso-v2-loot-reference.md` — drop table reference
- `docs/pso-v2-loot-redesign-plan.md` — redesign algorithm
- `docs/no-weapon-drop-patch-writeup.md` — NoWeaponDrop patch reverse engineering
