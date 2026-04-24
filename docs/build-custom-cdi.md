# Runbook — build a custom PSO v2 DC "solo edition" release

_Last updated: 2026-04-24_

Distributable package for Phantasy Star Online Ver.2 Dreamcast that combines:
- **NoWeaponDrop** applied in RAM via the **Sylverant PSO Patcher boot-disc** (no redistribution of PSO itself).
- **Custom rare drop tables** (`ITEMRT.AFS` generated from `rare-table-v2-redesigned.json`) for offline play, either bundled into an Aleron Ives EP-derived CDI or via newserv server-side override.

Network : unchanged. DreamPi/DNS handles redirection to the private newserv when the user plays online.

## Architecture overview

PSO v2 DC is **self-encrypted on disc**. The executable that contains the NoWeaponDrop reader function at RAM address `0x8C02BBA0` only exists in decrypted form in RAM, after PSO's own bootstrap runs. This has two concrete consequences:

1. **Static binary patching of the CDI is not viable** — the reader signature `04 D0 4E 03 04 D0 09 23 …` is nowhere in the unscrambled 1ST_READ.BIN or 2_DP.BIN of an Aleron Ives EP CDI. The bytes don't exist on disc at all, only in the post-decryption RAM image. I tried, it failed (see §"History — what didn't work").
2. **RAM-time patching via `pso_patcher` is the right approach** — the Sylverant PSO Patcher is a Dreamcast boot-disc that waits for PSO's self-decryption to complete (via a trigger address + pattern match) and then injects our patch bytes at the correct RAM address. This is exactly the mechanism newserv's AutoPatches use, but delivered via a standalone boot-disc so no server connection is needed.

For **drop tables**, the native `.afs` files on the disc are NOT encrypted (they live in the ISO filesystem and are loaded as data). They can be replaced directly on a modified CDI. This is tractable and already partially validated.

## Two parallel tracks

| Feature | Delivery mechanism | Status |
|---|---|---|
| NoWeaponDrop patch | Modified `pso_patcher` boot-disc (adds 1 entry in `patches.h`) | Design validated, build pending KOS toolchain setup |
| Custom drop tables (offline) | Modified EP CDI with replaced `ITEMRT.AFS` | Conversion path validated, ISO rebuild not tested |
| Custom drop tables (online) | newserv's `rare-table-v2.json` — server-side | Already deployed |

The user boots the **patcher disc**, swaps to a PSO (vanilla or EP) GD-ROM/CDI, gets NoWeaponDrop activated in RAM. Drop tables come from whichever PSO disc they insert (vanilla = Sega rates, EP = EP-modified rates, our-modified-EP = our redesigned rates).

## Part 1 — pso_patcher with NoWeaponDrop baked in

### 1.1 Prerequisites

- Sylverant PSO Patcher source at `pso_patcher/` (this repo).
- KallistiOS (KOS) + `sh-elf` cross-compiler for Dreamcast. **Not installed on our dev machine** as of 2026-04-24 ; setup reference : https://dreamcast.wiki/Getting_Started_with_Dreamcast_development.
- Burning chain : a blank CD-R, a working DC-compatible burner, or Flycast for testing without physical media.

### 1.2 Modification — add NoWeaponDrop entry

File : `pso_patcher/patcher/patches.h`

The patches table for PSO v2 US (index 4) currently has 9 entries. Array size is 23 u32 (count + 11 × addr/value pairs), so **2 slots are free** in the non-battle-music variant (`patch_tables[4]`).

**Diff to apply** in `patch_tables[4]` :
```diff
     /* PSOv2 US -- HL Check + Maps */
     {
-        9,
+        10,
         0x8C23859C, 0xE000000B, 0x8C32FED0, 0x8C0081FC, 0x8C32FED4, 0x00000006,
         0x8C32FEE0, 0x8C00822C, 0x8C32FEE4, 0x00000006, 0x8C32FEE8, 0x8C00825C,
         0x8C32FEEC, 0x00000006, 0x8C32FEF0, 0x8C00828C, 0x8C32FEF4, 0x00000006,
-        0x00000000, 0x00000000, 0x00000000, 0x00000000
+        0x8C02BBA0, 0xE001000B, 0x00000000, 0x00000000
     },
```

Where `0xE001000B` encodes the 4-byte SH-4 little-endian instructions `rts; mov #1, r0` (the bytes `0B 00 01 E0` at target address). Match exactly the `.patch.s` behaviour from `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s`.

**For the battle-music variant** (`patch_tables2[4]`), the array is full (11/11 patches). To include NoWeaponDrop there, either :
- Enlarge the array declaration from `[23]` to `[25]` (and patch `patch.S`'s `_patches` label to accept 12) — most flexible.
- Drop the battle-music patch (2 slots, lines with `0x8C336860 / 0x8C347D48 / 0x8C336874 / 0x8C347D52`) — easy but removes a feature.

Recommended : go with the non-battle-music variant only for the initial release. Users get NoWeaponDrop by pressing `A` at the launch prompt (standard patcher behavior : `Start` = all patches, `A` = no music patch).

For PSO v2 JP and PSO v2 EU (indexes 3 and 5) : the address `0x8C02BBA0` may differ by locale. Verify against the respective `.patch.s` files in `newserv/system/client-functions/NoWeaponDrop/` or by reverse-engineering each version's binary. If uniform, add the same entry ; if not, per-version addresses needed.

### 1.3 Build

```bash
cd pso_patcher
# Set up KOS environment first (see KOS wiki)
make
# Output: pso_patcher/loader/1ST_READ.BIN (scrambled, ready for burn)
```

### 1.4 Produce the boot-disc CDI

`pso_patcher` itself produces a `1ST_READ.BIN` + a small IP.BIN. Wrap into a bootable CDI using mksdiso's selfboot mode :

```bash
# (paths approximate, see mksdiso's README)
cd mksdiso
./bin/mksdiso -h <folder with 1ST_READ.BIN and other artifacts> pso-patcher-nwd.iso
# Then convert ISO to CDI if needed using burncdi or cdi4dc.
```

### 1.5 Verification

- Burn the patcher CDI to a CD-R, or load in Flycast.
- Boot patcher → swap in a PSOv2 US disc → press `A` at the patch prompt (to select non-battle-music variant with NoWeaponDrop).
- Game boots, enters a freeplay session.
- Die while holding a weapon → weapon does **not** drop on the ground.
- Repeat without our modified patcher as a control → weapon drops on death as usual.

## Part 2 — Custom drop tables on EP CDI

This track modifies data files on the Aleron Ives Enhancement Pack CDI (or any PSOv2 CDI) to swap the rare drop table.

### 2.1 Prerequisites

- EP CDI at `~/Downloads/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi` (520 MB). Community-distributed, not in this repo.
- `cdirip` (built at `cdirip/cdirip`).
- `mksdiso` and helpers (`scramble`, `isofix`) at `mksdiso/bin/`.
- `newserv` built at `newserv/build/newserv`.
- `genisoimage` / `mkisofs` (Linux ISO build tools).
- `python3` 3.11+.

### 2.2 Extract the CDI tracks

```bash
cd .
mkdir -p cdi-work/stage1-extract
cd cdi-work/stage1-extract
../../cdirip/cdirip ~/Downloads/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi -iso
# Expect: tdata01.iso (192 MB, DreamPassport selfboot), tdata02.iso (497 MB, PSO game track).
```

Confirm : `file tdata02.iso` reports `Sega Dreamcast disc image: "PSO VER.2" (MK-51193)`.

### 2.3 Extract `ITEMRT.AFS` from the PSO data track

The PSO track uses **GD-ROM pregap addressing** : LBAs in the PVD are offset by the pregap (empirically **105000** for EP). Standard `isoinfo` fails because of this. Use the Python extractor :

```python
import struct
from pathlib import Path

PREGAP = 105000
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
        sz = struct.unpack('<I', data[idx+10:idx+14])[0]
        is_dir = bool(data[idx+25] & 0x02)
        out.append((name, extent, sz, is_dir))
        idx += rec_len
    return out

with SRC.open('rb') as f:
    root = read_dir(f, 105023, 2048)
    for name, ext, sz, is_dir in root:
        if is_dir and name == 'PSO':
            pso = read_dir(f, ext, sz)
            for n, e, s, d in pso:
                if n.upper().startswith('ITEMRT.AFS'):
                    f.seek((e - PREGAP) * 2048)
                    (DST / n.rstrip(';1')).write_bytes(f.read(s))
                    print(f'Extracted PSO/{n}')
```

### 2.4 Generate the new `ITEMRT.AFS`

```bash
cd .
# Strip multi-drop monsters (native .afs takes only 1 per monster)
python3 scripts/collapse-rare-table-monsters.py \
    data/rare-table-v2-redesigned.json \
    data/rare-table-v2-redesigned.cdi.json
# Expected: "Collapsed 352 monster entries, removed 508 extra drops"

# Convert JSON → AFS using newserv
cd newserv
./build/newserv convert-rare-item-set \
    ../data/rare-table-v2-redesigned.cdi.json \
    ../cdi-work/stage2-disc/ITEMRT.AFS
```

**Validated 2026-04-24** : round-trip `ITEMRT.AFS → JSON → ITEMRT.AFS` produces a file with same size as original (606 208 bytes) but different size-field padding. PSO reads AFS via its TOC so padding difference is inert.

### 2.5 Rebuild the CDI

> **TODO** : not fully validated. The rebuild chain involves `genisoimage` + a Dreamcast-specific post-processing (IP.BIN preservation, GD-ROM pregap handling). Options to investigate :
> - `mksdiso -k <iso>` — Katana mode, supposed to produce a bootable CDI from an ISO. Documentation sparse.
> - Manual approach : extract all files from `tdata02.iso` preserving paths → replace `ITEMRT.AFS` → rebuild with `genisoimage -C <session_start,track_start>` → wrap with `mksdiso -k`.
> - Do a "no-modification roundtrip" first (extract → rebuild → boot) to validate the toolchain is correct before adding our modification.

### 2.6 Verification

- Load the custom CDI in Flycast.
- Play offline, tuer 20-30 ennemis dans une section précise (ex : Skyly, Hunter-only per notre redesign).
- Drops observés doivent matcher les rates de `docs/pso-v2-loot-review-table.md`.

## Part 3 — Putting it together for a release

The simplest distributable package :

1. **Modified pso_patcher CDI** (our build from Part 1) — handles NoWeaponDrop for any PSOv2 GD-ROM/CDI.
2. **Scripts + redesign JSON** — for users who want to build their own modified EP CDI with custom drops (Part 2).
3. **DreamPi server config pointer** — for users who want to connect to the private newserv (existing [docs/dc-dreampi-setup.md](dc-dreampi-setup.md)).

Do **not** redistribute :
- PSO v2 GD-ROM/CDI contents (copyrighted by Sega).
- The Aleron Ives Enhancement Pack CDI (community distribution, users fetch it themselves from psopalace).

Do redistribute :
- Modified `pso_patcher` binary (1ST_READ.BIN + IP.BIN wrapper) — GPLv3, just update README with credits.
- Scripts in `scripts/`.
- Redesign JSON in `data/`.
- This runbook.

## History — what didn't work

**Static patching of 1ST_READ.BIN in the extracted EP CDI** : we tried to locate the NoWeaponDrop reader signature (`04 D0 4E 03 04 D0 09 23 …`) in the CDI's `1ST_READ.BIN` and `2_DP.BIN`, scrambled and descrambled, with no success. Eventually understood that PSO v2 is **self-encrypted on disc** — the reader function only exists in cleartext in RAM after PSO's bootstrap runs. Patching the on-disc binary statically is not viable.

**`mksdiso/bin/scramble -d`** on `1ST_READ.BIN` : the result looks descrambled (no more NOP padding) but is still un-executable-looking data. This is normal ; the Dreamcast CDI's scramble is symmetric, and the "scrambled" form on disc is only a small transformation. The real executable is still encrypted by PSO itself and only materializes in RAM.

**ISO roundtrip without modification** : not attempted yet. Should be step #1 of validating the Part 2 toolchain.

## Related files

- `scripts/collapse-rare-table-monsters.py` — JSON collapse for monster multi-drops
- `scripts/patch-noweapondrop-static.py` — **NOT RECOMMENDED** for CDI use (kept as reference for the RAM-dump case, but PSO's self-encryption makes static CDI patching infeasible)
- `data/rare-table-v2-redesigned.json` — source drop-table redesign
- `data/rare-table-v2-redesigned.cdi.json` — collapsed to 1-drop-per-monster (generated by collapse script)
- `pso_patcher/patcher/patches.h` — where the NoWeaponDrop entry will be added (Part 1.2)
- `pso_patcher/patcher/patch.S` — SH-4 assembly for the in-RAM patch loop
- `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s` — reference spec of the SH-4 patch (decoded to the u32 constant `0xE001000B` for pso_patcher use)
- [docs/no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md) — reverse engineering of the patch target
- [docs/pso-v2-loot-redesign-plan.md](pso-v2-loot-redesign-plan.md) — motivation for the drop-table redesign
