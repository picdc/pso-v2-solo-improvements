#!/usr/bin/env python3
"""Generate AvailableIf/EnabledIf JSONs for the patched DC government quests.

Sequential chain pattern (mirrors BB government-ep1):
- q151 (1-1): always available, disabled after completion until all 15 done
- q152..q165: available after previous cleared, same EnabledIf pattern

Existing JSONs in `government-console-ep1/q1NN.json` keep `!V_V1Present`
(quests are DC v2 only — no PSO v1 client allowed) and we AND that with the
new gating clauses.

Completion flags (set by the patched BINs, see patch-government-flag-injection.py):
    q151 → F_01F5    q156 → F_01FF    q161 → F_0209
    q152 → F_01F7    q157 → F_0201    q162 → F_020B
    q153 → F_01F9    q158 → F_0203    q163 → F_020D
    q154 → F_01FB    q159 → F_0205    q164 → F_020F
    q155 → F_01FD    q160 → F_0207    q165 → F_0211
"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GOV_DIR = REPO / "newserv" / "system" / "quests" / "government-console-ep1"

# (quest_num, completion_flag) for q151..q165
QUEST_FLAGS = [
    (151, 0x01F5),
    (152, 0x01F7),
    (153, 0x01F9),
    (154, 0x01FB),
    (155, 0x01FD),
    (156, 0x01FF),
    (157, 0x0201),
    (158, 0x0203),
    (159, 0x0205),
    (160, 0x0207),
    (161, 0x0209),
    (162, 0x020B),
    (163, 0x020D),
    (164, 0x020F),
    (165, 0x0211),
]

# All-done condition: every quest in the chain has been cleared
ALL_DONE = " && ".join(f"F_{flag:04X}" for _, flag in QUEST_FLAGS)


def write_json(path: Path, data: dict):
    body = "{\n"
    items = list(data.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i < len(items) - 1 else ""
        body += f'  "{k}": "{v}"{comma}\n'
    body += "}\n"
    path.write_text(body)


def main():
    if not GOV_DIR.exists():
        raise SystemExit(f"government-console-ep1 dir not found: {GOV_DIR}")

    written = []
    for i, (quest_num, this_flag) in enumerate(QUEST_FLAGS):
        path = GOV_DIR / f"q{quest_num}.json"
        clauses = {}

        # AvailableIf: always require !V_V1Present (DC v2 only).
        # First quest (q151) has no chain prereq — always visible.
        # Others require previous quest's completion flag.
        if i == 0:
            clauses["AvailableIf"] = "!V_V1Present"
        else:
            prev_flag = QUEST_FLAGS[i - 1][1]
            clauses["AvailableIf"] = f"!V_V1Present && F_{prev_flag:04X}"

        # EnabledIf: disabled after first completion until all 15 done.
        # Pattern: !this_flag || (all 15 cleared)
        clauses["EnabledIf"] = f"!F_{this_flag:04X} || ({ALL_DONE})"

        write_json(path, clauses)
        written.append((quest_num, clauses))

    print(f"Wrote {len(written)} JSON gate files in {GOV_DIR}:")
    for qn, c in written:
        avail = c["AvailableIf"]
        enabled = c["EnabledIf"]
        enabled_short = enabled if len(enabled) <= 80 else enabled[:77] + "..."
        print(f"  q{qn}.json")
        print(f"    AvailableIf: {avail}")
        print(f"    EnabledIf:   {enabled_short}")


if __name__ == "__main__":
    main()
