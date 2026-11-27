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
| Custom drop tables (offline) | Modified EP CDI with replaced `ITEMRT.AFS` via in-place Mode 2 Form 1 sector patch | ✅ Validated end-to-end (2026-04-24) — `cdi-work/pso-v2-solo-custom.cdi` is playable |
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

## Part 2 — Custom drop tables on EP CDI (in-place Mode 2 Form 1 patch)

**Validated end-to-end 2026-04-24.** This track produces a playable modified EP CDI in **a few minutes** with no full extract-rebuild cycle.

### 2.1 Prerequisites

- EP CDI (`IVES_PSOV2_US_R2_EP.cdi`, 813 MB), path in `$EP_CDI` below. Community-distributed, not in this repo.
- `newserv` built at `newserv/build/newserv`.
- `python3` 3.11+.
- That's it. No `cdirip`/`mksdiso`/`genisoimage` rebuild chain needed for the drops-only case.

### 2.2 Why this works — the insight

PSO v2 EP's `ITEMRT.AFS` (rare drop table, 606208 bytes) lives in **Mode 2 Form 1** sectors inside the CDI file. Each 2336-byte sector contains:
```
+0    8-byte subheader  (00 00 08 00 00 00 08 00 — file=0 chan=0 submode=data)
+8    2048-byte user data
+2056 4-byte EDC + 276-byte ECC (280 bytes trailing)
```

The AFS file starts at CDI byte offset **0x27E40400** (first sector) and spans **296 consecutive sectors**. Since `newserv convert-rare-item-set JSON→AFS` produces an AFS of the **same total size** (606208 bytes), we can overwrite only the 2048 user-data bytes of each sector **in-place** without shifting any LBA, without touching the ISO9660 filesystem TOC, and without recomputing any sector checksums that Flycast never verifies.

For a physical CD-R burn, EDC/ECC would need recomputation (hardware readers verify them). Out of scope for Flycast.

### 2.3 Generate the new `ITEMRT.AFS`

```bash
cd pso-v2-solo-playground   # repository root
# Strip multi-drop monsters (native .afs supports only 1 drop per monster)
python3 scripts/collapse-rare-table-monsters.py \
    data/rare-table-v2-redesigned.json \
    data/rare-table-v2-redesigned.cdi.json
# Expected: "Collapsed 352 monster entries, removed 508 extra drops"

# Convert JSON → AFS using newserv
cd newserv
./build/newserv convert-rare-item-set \
    ../data/rare-table-v2-redesigned.cdi.json \
    ../cdi-work/ITEMRT.AFS
```

The output `cdi-work/ITEMRT.AFS` must be exactly 606208 bytes. Verify :
```bash
wc -c cdi-work/ITEMRT.AFS    # 606208
head -c 4 cdi-work/ITEMRT.AFS | xxd    # 00000000: 4146 5300    AFS.
```

### 2.4 Patch the CDI directly

```bash
cd pso-v2-solo-playground   # repository root
python3 scripts/patch-itemrt-in-cdi.py \
    "$EP_CDI" \
    cdi-work/ITEMRT.AFS \
    cdi-work/pso-v2-solo-custom.cdi
# Expected output: "✅ Wrote 606,208 bytes across 296 sectors"
```

The script (`scripts/patch-itemrt-in-cdi.py`) validates the subheader pattern at every sector boundary before writing. If the EP CDI's layout shifts (different version, different build), it aborts instead of corrupting the file.

### 2.5 Verification

**Roundtrip (automated check)** — extract the modified CDI and confirm our AFS comes out :
```bash
mkdir -p cdi-work/roundtrip
cd cdi-work/roundtrip
../../cdirip/cdirip ../pso-v2-solo-custom.cdi . -iso
# After extraction, the ITEMRT.AFS inside tdata02.iso (at file offset 0x1782A000)
# should match cdi-work/ITEMRT.AFS byte-for-byte.
```

Python one-liner to confirm :
```bash
python3 -c "
import sys
with open('cdi-work/roundtrip/tdata02.iso','rb') as f:
    f.seek(0x1782A000); extracted = f.read(606208)
with open('cdi-work/ITEMRT.AFS','rb') as f:
    source = f.read()
print('Match:', extracted == source)
"
# Expected: Match: True
```

**In-game check** — load `cdi-work/pso-v2-solo-custom.cdi` in Flycast :
- Offline play (no newserv), Forest 1, section Skyly.
- Kill 30-50 enemies, record rare drops.
- Compare against `docs/pso-v2-loot-review-table.md` — should match Hunter-only distribution (no Force or Ranger rares in Skyly).

If in-game drops match the expected rates, the full chain is validated.

### 2.6 (Optional) Burn to CD-R

The patched CDI has **stale EDC/ECC** in the ITEMRT.AFS sectors (280 trailing bytes per sector were not recomputed). Flycast ignores these, but a real Dreamcast reading a CD-R may reject the disc or fail to read the drop table cleanly.

To burn physically, add an EDC/ECC recompute pass (not yet implemented in this repo — would require a small Python routine computing CRC-32 EDC + Reed-Solomon ECC per sector, applied only to the 296 modified sectors). Out of scope for v1 ; noted as a future enhancement.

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
- `scripts/patch-itemrt-in-cdi.py` — in-place Mode 2 Form 1 sector-aware patcher (Part 2.4)
- `pso_patcher/patcher/patches.h` — where the NoWeaponDrop entry will be added (Part 1.2)
- `pso_patcher/patcher/patch.S` — SH-4 assembly for the in-RAM patch loop
- `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s` — reference spec of the SH-4 patch (decoded to the u32 constant `0xE001000B` for pso_patcher use)
- [docs/no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md) — reverse engineering of the patch target
- [docs/pso-v2-loot-redesign-plan.md](pso-v2-loot-redesign-plan.md) — motivation for the drop-table redesign
