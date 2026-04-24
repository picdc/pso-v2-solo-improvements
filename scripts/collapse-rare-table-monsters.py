#!/usr/bin/env python3
"""Collapse multi-drop monster entries in the rare drop table JSON for native .rel conversion.

PSO DC native .rel format stores only ONE rare drop per (monster, section, difficulty).
newserv's `convert-rare-item-set JSON→.rel` throws RuntimeError when a monster has
multiple distinct drops in the JSON (cf. src/RareItemSet.cc:179-197).

This script preprocesses the JSON:
  - For each monster entry (key NOT starting with "Box-"): keep only the first drop.
  - For each box entry (key starting with "Box-"): preserve all drops (native .rel
    supports per-box multi-drops via separate slots, max 30 boxes).

Usage:
    python3 scripts/collapse-rare-table-monsters.py \\
        data/rare-table-v2-redesigned.json \\
        data/rare-table-v2-redesigned.cdi.json
"""
import json
import sys
from pathlib import Path


def collapse(node):
    """Recursively walk the rare-drop JSON tree and collapse monster multi-drops."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if isinstance(value, list) and value and isinstance(value[0], list):
                # This is a leaf: an array of drops for a monster/box.
                if key.startswith("Box-"):
                    # Boxes support multi-drops natively; keep them all.
                    out[key] = value
                else:
                    # Monsters: keep only the first drop.
                    out[key] = value[:1]
            else:
                # Non-leaf: recurse.
                out[key] = collapse(value)
        return out
    return node


def count_stats(original, collapsed):
    """Return (monsters_collapsed, drops_removed) for reporting."""
    monsters_collapsed = 0
    drops_removed = 0

    def walk(orig_node, new_node):
        nonlocal monsters_collapsed, drops_removed
        if isinstance(orig_node, dict):
            for key, orig_val in orig_node.items():
                new_val = new_node.get(key)
                if isinstance(orig_val, list) and orig_val and isinstance(orig_val[0], list):
                    if not key.startswith("Box-") and len(orig_val) > len(new_val):
                        monsters_collapsed += 1
                        drops_removed += len(orig_val) - len(new_val)
                else:
                    walk(orig_val, new_val)

    walk(original, collapsed)
    return monsters_collapsed, drops_removed


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} INPUT.json OUTPUT.json", file=sys.stderr)
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2])

    original = json.loads(inp.read_text())
    collapsed = collapse(original)

    n_monsters, n_drops = count_stats(original, collapsed)
    print(f"Collapsed {n_monsters} monster entries, removed {n_drops} extra drops")

    out.write_text(json.dumps(collapsed, indent=2, ensure_ascii=False))
    print(f"Wrote {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
