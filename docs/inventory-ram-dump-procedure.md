# PSO v2 DC inventory RAM dump procedure

Goal: find the **live** PlayerInventory in RAM by capturing dumps before
and after a known item consumption, then diffing.

## Status (2026-04-25)

We've confirmed the inventory format from `newserv/src/PlayerInventory.hh`:

- 30 slots × 28 bytes (`PlayerInventoryItem`)
- Per slot at offset 0x0D inside the slot: `data1[5]` = stack count for tools

A first analysis found a static snapshot at **`0x8CFA3670`** in the existing
`dumps/pso-ram-nol-{T0,T1,T2}.bin` triplet:

| slot | item | id |
|------|------|----|
| 0 | Monomate ×5 | 0x00010002 |
| 1 | Monofluid ×6 | 0x00010003 |
| 2 | Weapon (Saber) | 0x00010004 |
| 3 | Frame | 0x00010005 |
| 4 | Mag | 0x00010006 |
| 5 | Sol Atomizer ×1 | 0x00010007 |
| 6-11 | Various weapons | 0x00010008+ |

But the inventory was **identical** in T0/T1/T2 — so either:
1. The existing dumps don't capture a consumption event between snapshots, or
2. `0x8CFA3670` is a serialization snapshot and the live inventory is elsewhere.

We need fresh dumps with a guaranteed consumption between them.

## Procedure (next session)

### Setup

1. Boot Flycast with the EP CDI + connect to newserv as usual.
2. Use a character with a **simple, known inventory state**:
   - Have at least 1 Monomate (count ≥ 5 ideally for clear diff signal)
   - Note the exact count beforehand
3. Drop everything except the Monomate to keep the dump simple
   (or just record the exact inventory state).

### Capture sequence

| Dump | When | Event |
|------|------|-------|
| `inv-T0.bin` | Standing in Pioneer 2, no recent action | baseline |
| `inv-T1.bin` | After using ONE Monomate on yourself | one consumption |
| `inv-T2.bin` | After using a SECOND Monomate | two consumptions |

Each dump should be the full 16 MB RAM region (`0x8C000000..0x8D000000`).
Use whatever RAM dump mechanism you used for the existing
`dumps/pso-ram-nol-*.bin` files.

### Analysis

Run:
```bash
python3 scripts/find-inventory-in-ram.py diff dumps/inv-T0.bin dumps/inv-T1.bin dumps/inv-T2.bin --decreasing-only
```

This finds all addresses where a Tool slot's count byte decremented monotonically
across the three dumps.

Expected: at least one hit with `Monomate: 5 -> 4 -> 3` (or whatever the
starting count was). The address of that hit is the **live player
inventory** address.

### Once located

If the diff finds a unique candidate `inv_live_addr`:

1. Compute relative offset: `inv_offset_in_TObjPlayer = inv_live_addr - 0x8CFB7150`
   (player TObjPlayer instance address — read from `player_array[local_slot]`).
2. Spawn an NPC via `$npc Matha`, find its instance address.
3. Read at `npc_instance + inv_offset_in_TObjPlayer` — should be Matha's
   inventory in the same `PlayerInventoryItem` format (5 items per the
   per-NPC template at 0x8C318xxx).
4. To restock the NPC: `write_byte(npc_inv_base + slot*0x1C + 0x0D, template_count)`.

If multiple candidates, narrow by:
- Filtering by item id (must be unique per item, e.g., 0x00010002 for our Monomate).
- Cross-checking with the player's TObjPlayer instance address (the live
  inventory should be reachable from there via some pointer chain or fixed
  offset).

## Why the existing dumps failed

Hypothesis: The dumps `pso-ram-nol-T0/T1/T2.bin` were taken focused on
NOL's behavior. The "+1 Monomate" annotation refers to the NPC GAINING
or RECEIVING a Monomate (e.g., from a quest action), not consuming one.
And no consumption happened between captures. The static `0x8CFA3670`
buffer is just one of several inventory snapshots maintained for
display / network sync purposes.

A fresh consumption-focused dump should resolve this.

## Tooling notes

- `scripts/find-inventory-in-ram.py` has two modes:
  - `scan FILE` — list all plausible Tool slots + group into inventories.
  - `diff FILES...` — compare counts across multiple dumps, with `--decreasing-only`
    to filter out noise.
- The script's heuristic accepts: `present=1`, `data1[0]=0x03` (Tool),
  `data1[1..2]` in known sub-types, `data1[3] in {0, 0x40}`,
  `count in 1..99`, `data1[6..7]=0`. Strict mode adds `data2=0` and `flags low byte ∈ {0, 8}`.

## Useful addresses (from existing RE work)

| Symbol | Address | Notes |
|--------|---------|-------|
| `local_slot` | 0x8C428D48 | u32, current player slot |
| `player_array` | 0x8C42D92C | 4 × ptr32 to TObjPlayer instances |
| `TObjPlayer_vtable` | 0x8C26C83C | shared by player + `$npc` NPCs |
| Player inst (slot 0) | 0x8CFB7150 | TObjPlayer instance |
| NOL inst (slot 3) | 0x8CFBB870 | when NOL is spawned via `$npc` |
| Player inv snapshot | 0x8CFA3670 | full inventory (probably stale) |
| NPC inventory templates | 0x8C318xxx | per-NPC initial loadout, 5 × 28 bytes |
