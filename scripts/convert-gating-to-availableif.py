#!/usr/bin/env python3
"""
Convert quest gating JSONs from EnabledIf-based to AvailableIf-based.

Rationale: on DC v2 the menu packet has no `disabled` field, so DISABLED
quests appear identical to AVAILABLE ones in the menu — only refused at
click. To get a real "disappear from menu" behavior, we fold the gating
into AvailableIf (=> HIDDEN state).

Each quest's new AvailableIf = (existing_prereqs) && (!own_flag || all_done).
EnabledIf is dropped entirely.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SYS = REPO / "newserv" / "system" / "quests"

GOV_DIR = SYS / "government-console-ep1"
OFFLINE_DIR = SYS / "offline-quests"

# ---------------------------------------------------------------------------
# Government quests q151..q165 — sequential chain
# ---------------------------------------------------------------------------
GOV_FLAGS = [
    0x01F5, 0x01F7, 0x01F9, 0x01FB, 0x01FD,
    0x01FF, 0x0201, 0x0203, 0x0205, 0x0207,
    0x0209, 0x020B, 0x020D, 0x020F, 0x0211,
]
GOV_ALL_DONE = " && ".join(f"F_{f:04X}" for f in GOV_FLAGS)

GOV_BASE = "!V_V1Present"


def gov_prereq(idx: int) -> str:
    """idx 0 == q151 (no extra prereq), idx N == q15(N+1) needs F_<prev_completion>."""
    if idx == 0:
        return GOV_BASE
    return f"{GOV_BASE} && F_{GOV_FLAGS[idx - 1]:04X}"


# ---------------------------------------------------------------------------
# Offline-quests q601..q625 (with gaps) — own flag + bespoke prereq per quest
# ---------------------------------------------------------------------------
OFFLINE_OWN_FLAGS = {
    "q601": 0x0065, "q602": 0x0067, "q603": 0x0069, "q604": 0x006B,
    "q605": 0x006D, "q606": 0x006F, "q607": 0x0071, "q608": 0x0073,
    "q609": 0x0075, "q610": 0x0077, "q611": 0x0079, "q612": 0x007B,
    "q613": 0x007D, "q614": 0x007F, "q617": 0x0085, "q618": 0x0087,
    "q620": 0x008B, "q621": 0x008D, "q623": 0x0091, "q624": 0x0093,
    "q625": 0x0095,
}
OFFLINE_ALL_DONE = " && ".join(f"F_{f:04X}" for f in sorted(OFFLINE_OWN_FLAGS.values()))

OFFLINE_PREREQS = {
    "q601": None,
    "q602": None,
    "q603": "F_0065 && F_0067 && F_006B && F_0018",
    "q604": None,
    "q605": "F_0065 && F_0067 && F_006B",
    "q606": "F_0065 && F_0067 && F_006B",
    "q607": "F_0065 && F_0067 && F_006B",
    "q608": "F_0071",
    "q609": "F_0065 && F_0067 && F_006B",
    "q610": "F_0065 && F_0067 && F_006B && F_0018",
    "q611": "F_0065 && F_0067 && F_006B && F_0018",
    "q612": "F_0077 && F_0079 && F_007F && F_0085",
    "q613": "F_007B",
    "q614": "F_0065 && F_0067 && F_006B && F_0018",
    "q617": "F_0065 && F_0067 && F_006B && F_0018",
    "q618": "F_0065 && F_0067 && F_006B && F_0021",
    "q620": "F_0065 && F_0067 && F_006B && F_0021",
    "q621": "F_008B",
    "q623": "F_0065 && F_0067 && F_006B && F_006F && F_002A",
    "q624": "F_0065 && F_0067 && F_006B && F_002A",
    "q625": "F_0065 && F_0067 && F_006B && F_008D && F_002A",
}


def build_available_if(prereq: str | None, own_flag: int, all_done: str) -> str:
    own = f"F_{own_flag:04X}"
    not_done_or_all_done = f"(!{own} || ({all_done}))"
    if prereq:
        return f"({prereq}) && {not_done_or_all_done}"
    return not_done_or_all_done


def write_json(path: Path, payload: dict) -> None:
    body = json.dumps(payload, indent=2) + "\n"
    path.write_text(body, encoding="utf-8")


def convert_government() -> list[Path]:
    written = []
    for idx, own in enumerate(GOV_FLAGS):
        quest = f"q{151 + idx}"
        path = GOV_DIR / f"{quest}.json"
        prereq = gov_prereq(idx)
        avail = build_available_if(prereq, own, GOV_ALL_DONE)
        write_json(path, {"AvailableIf": avail})
        written.append(path)
    return written


def convert_offline() -> list[Path]:
    written = []
    for quest, own in OFFLINE_OWN_FLAGS.items():
        path = OFFLINE_DIR / f"{quest}.json"
        prereq = OFFLINE_PREREQS[quest]
        avail = build_available_if(prereq, own, OFFLINE_ALL_DONE)
        write_json(path, {"AvailableIf": avail})
        written.append(path)
    return written


def main() -> None:
    gov = convert_government()
    off = convert_offline()
    for p in gov + off:
        print(p.relative_to(REPO))


if __name__ == "__main__":
    main()
