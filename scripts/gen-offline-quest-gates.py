#!/usr/bin/env python3
"""Generate AvailableIf / EnabledIf JSON meta files for the injected offline-quests.

Source of truth: `newserv/system/quests/solo-story/q0NN.json`. The 25 first quests
in solo-story (q001..q025) are the EXACT same quests as the offline-quests we
injected from the CDI (quest01..quest25), verified by name match (Magnitude of
Metal, Claiming a Stake, ..., From the Depths).

Mapping: q6NN (offline-quests) ↔ q0NN (solo-story), simple +600 offset.

We copy the expressions but **substitute BB-specific government flags for DC
native zone-unlock flags**, since on DC v2 the BB government quests don't
exist:

  F_01F9 (BB Ep1 gov 1-3) -> F_0018 (DC "Caves unlocked", post-Dragon)
  F_0201 (BB Ep1 gov 2-4) -> F_0021 (DC "Mines unlocked", post-De Rol Le)
  F_0207 (BB Ep1 gov 3-3) -> F_002A (DC "Vol Opt defeated" ≈ Ruins access)
  F_0209 (BB Ep1 gov 4-1) -> F_002A (same — Ruins-tier access)

The EnabledIf clauses (when present) reference all 25 quest-completion flags
F_0065..F_0095. Since we don't inject q615/q616/q619/q622 (DATs missing from
CDI), those flags must be set manually via `$qset` (or via offline progression
if the player plays them in offline mode and saves to VMU).
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOLO_STORY = REPO / "newserv" / "system" / "quests" / "solo-story"
OFFLINE_DIR = REPO / "newserv" / "system" / "quests" / "offline-quests"

# CDI quest numbers we successfully injected as q6NN. Others (q022 + q026/q027)
# have no offline-quests counterpart.
INJECTED_CDI_NUMBERS = [
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
    17, 18, 20, 21, 23, 24, 25,
]

# BB government-quest flags -> DC zone-unlock flags
BB_TO_DC_FLAG_MAP = {
    "F_01F9": "F_0018",
    "F_0201": "F_0021",
    "F_0207": "F_002A",
    "F_0209": "F_002A",
}

# Quest-completion flags for quests we did NOT inject (DATs missing from CDI).
# Solo-story EnabledIf clauses reference all 25 quests' completion flags; for
# our setup those four can never be set by playing, so we strip them out so
# the "all done" replay condition becomes reachable.
FLAGS_TO_STRIP = {
    "F_0081",  # q015 Soul of a Blacksmith
    "F_0083",  # q016 Letter from Lionel
    "F_0089",  # q019 The Retired Hunter
    "F_008F",  # q022 Soul of Steel (also missing from CDI menu)
}


def read_lenient_json(path: Path) -> dict:
    """Parse JSON tolerating trailing commas (newserv accepts these)."""
    text = path.read_text()
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return json.loads(text)


def swap_bb_flags(expr: str) -> str:
    """Replace BB government flags by DC zone-unlock equivalents."""
    for bb, dc in BB_TO_DC_FLAG_MAP.items():
        expr = re.sub(rf"\b{bb}\b", dc, expr)
    return expr


def strip_uninjected_flags(expr: str) -> str:
    """Remove `&& F_NNNN` (or `F_NNNN &&`) terms for quests we didn't inject.

    Solo-story expressions always join terms with ` && ` so we look for that
    exact pattern. Order-tolerant: a term may appear at start, middle, or end
    of a `&&`-chain.
    """
    for flag in FLAGS_TO_STRIP:
        # Remove ` && F_NNNN` (term in the middle/end of an &&-chain)
        expr = re.sub(rf"\s*&&\s*{flag}\b", "", expr)
        # Remove `F_NNNN && ` (term at the start of an &&-chain)
        expr = re.sub(rf"\b{flag}\s*&&\s*", "", expr)
    return expr


def write_json(path: Path, data: dict):
    body = "{\n"
    items = list(data.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i < len(items) - 1 else ""
        body += f'  "{k}": "{v}"{comma}\n'
    body += "}\n"
    path.write_text(body)


def main():
    if not SOLO_STORY.exists():
        raise SystemExit(f"solo-story dir not found: {SOLO_STORY}")
    if not OFFLINE_DIR.exists():
        raise SystemExit(f"offline-quests dir not found: {OFFLINE_DIR}")

    written = []
    deleted = []
    skipped_no_bin = []
    skipped_no_clauses = []
    swap_log = []

    for cdi_num in INJECTED_CDI_NUMBERS:
        newserv_id = 600 + cdi_num
        dat = OFFLINE_DIR / f"q{newserv_id:03d}-dc.dat"
        if not dat.exists():
            skipped_no_bin.append(newserv_id)
            continue

        src = SOLO_STORY / f"q{cdi_num:03d}.json"
        if not src.exists():
            print(f"WARN: solo-story/{src.name} missing — skipping q{newserv_id}")
            continue

        meta = read_lenient_json(src)
        clauses = {}
        for key in ("AvailableIf", "EnabledIf"):
            val = meta.get(key)
            if not val:
                continue
            new_val = swap_bb_flags(val)
            if new_val != val:
                swap_log.append(f"q{newserv_id} {key}: BB flag swapped")
            stripped = strip_uninjected_flags(new_val)
            if stripped != new_val:
                swap_log.append(f"q{newserv_id} {key}: stripped uninjected-quest flags")
            clauses[key] = stripped

        dst = OFFLINE_DIR / f"q{newserv_id:03d}.json"
        if not clauses:
            if dst.exists():
                dst.unlink()
                deleted.append(newserv_id)
            else:
                skipped_no_clauses.append(newserv_id)
            continue

        write_json(dst, clauses)
        written.append((newserv_id, cdi_num, clauses))

    print(f"Wrote {len(written)} JSON files (from solo-story, BB→DC flag swap):")
    for nid, cnum, clauses in written:
        avail = clauses.get("AvailableIf", "(none)")
        print(f"  q{nid:03d} (← solo-story/q{cnum:03d})")
        print(f"     AvailableIf: {avail}")
        if "EnabledIf" in clauses:
            ei = clauses["EnabledIf"]
            preview = ei if len(ei) <= 80 else ei[:77] + "..."
            print(f"     EnabledIf:   {preview}")

    if swap_log:
        print(f"\nFlag swaps applied ({len(swap_log)}):")
        for line in swap_log:
            print(f"  {line}")

    if deleted:
        print(f"\nDeleted {len(deleted)} stale JSON files (no gating in solo-story):")
        for nid in deleted:
            print(f"  q{nid:03d}.json")

    if skipped_no_clauses:
        print(f"\n{len(skipped_no_clauses)} quests with NO clauses in solo-story (always available):")
        for nid in skipped_no_clauses:
            print(f"  q{nid:03d}")

    if skipped_no_bin:
        print(f"\n{len(skipped_no_bin)} quests not injected (DAT missing):")
        for nid in skipped_no_bin:
            print(f"  q{nid:03d}")


if __name__ == "__main__":
    main()
