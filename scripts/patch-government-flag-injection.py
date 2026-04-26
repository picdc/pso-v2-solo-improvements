#!/usr/bin/env python3
"""Inject `gset F_NNNN` into the success handler of each DC government quest.

For each q151..q165 × 5 langs (e/f/g/j/s), this script:
1. Disassembles the BIN with `--reassembly` (label-based, editable).
2. Finds the `set_qt_success` directive's target label.
3. Injects `gset 0xNNNN` as the first instruction of that label.
4. Reassembles back to BIN with `assemble-quest-script --dc-v2`.

The completion flag mapping follows the convention documented in
`newserv/notes/quest-flags.txt` (= "Episode1: Cleared government X-Y") and
matches the BB government-ep1 BINs:

    q151 1-1 → F_01F5    q156 2-3 → F_01FF    q161 4-1 → F_0209
    q152 1-2 → F_01F7    q157 2-4 → F_0201    q162 4-2 → F_020B
    q153 1-3 → F_01F9    q158 3-1 → F_0203    q163 4-3 → F_020D
    q154 2-1 → F_01FB    q159 3-2 → F_0205    q164 4-4 → F_020F
    q155 2-2 → F_01FD    q160 3-3 → F_0207    q165 4-5 → F_0211

Note: q165 already sets F_0211 in its body (verified via grep). The injection
will add a redundant `gset 0x0211` at the top of its success handler — harmless
since gset is idempotent, but skip-on-collision could be added later if cleaner.

Output goes back to `newserv/system/quests/government-console-ep1/q1NN-dc-X.bin`,
overwriting in-place.
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NEWSERV = REPO / "newserv" / "build" / "newserv"
NEWSERV_CWD = REPO / "newserv"
GOV_DIR = REPO / "newserv" / "system" / "quests" / "government-console-ep1"

LANGS = ("e", "f", "g", "j", "s")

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


def run_newserv(args):
    """Run a newserv subcommand and return (stdout+stderr) as text."""
    res = subprocess.run(
        [str(NEWSERV)] + args,
        cwd=str(NEWSERV_CWD),
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout + res.stderr


def disassemble(bin_path: Path, out_txt: Path):
    run_newserv([
        "disassemble-quest-script", "--dc-v2", "--language=e", "--reassembly",
        str(bin_path), str(out_txt),
    ])


def assemble(in_txt: Path, out_bin: Path):
    run_newserv([
        "assemble-quest-script", "--dc-v2",
        str(in_txt), str(out_bin),
    ])


def inject_gset(text: str, flag: int) -> str:
    """Inject `gset 0xNNNN` at the top of the set_qt_success target label.

    The reassembly format is:
        start:
          set_qt_success                  labelNNNN
          ...

        labelNNNN@0xNNNN:
          ... existing body ...

    We find the labelNNNN, locate its definition line `labelNNNN@0xNNNN:`,
    and insert a `gset` line right after.
    """
    # Find the set_qt_success target label name
    m = re.search(r"set_qt_success\s+(label[0-9A-Fa-f]+)\b", text)
    if not m:
        raise RuntimeError("set_qt_success directive not found")
    target_label = m.group(1)

    # Find the line `<target_label>@0x...:` and insert `  gset 0xNNNN` after
    label_pattern = re.compile(rf"^({target_label})@0x[0-9A-Fa-f]+:$", re.MULTILINE)
    m2 = label_pattern.search(text)
    if not m2:
        raise RuntimeError(f"target label definition '{target_label}@0x...' not found")

    # Insert after the label line. The next char is \n, so insertion point is end of label line.
    insert_pos = m2.end()
    inject_line = f"\n  gset                            0x{flag:04X}"
    return text[:insert_pos] + inject_line + text[insert_pos:]


def patch_one(quest_num: int, flag: int, lang: str) -> tuple[str, bool, str]:
    """Patch a single (quest, lang). Returns (description, success, message)."""
    bin_path = GOV_DIR / f"q{quest_num}-dc-{lang}.bin"
    desc = f"q{quest_num}-dc-{lang}"
    if not bin_path.exists():
        return desc, False, "BIN not found"

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_txt = Path(tmpdir) / "asm.txt"
        tmp_txt_patched = Path(tmpdir) / "asm.patched.txt"
        tmp_bin = Path(tmpdir) / "out.bin"
        try:
            disassemble(bin_path, tmp_txt)
            text = tmp_txt.read_text()
            patched = inject_gset(text, flag)
            tmp_txt_patched.write_text(patched)
            assemble(tmp_txt_patched, tmp_bin)
            shutil.copy2(tmp_bin, bin_path)
        except subprocess.CalledProcessError as e:
            return desc, False, f"newserv error: {e.stderr or e.stdout or ''}".strip()
        except Exception as e:
            return desc, False, f"{type(e).__name__}: {e}"

    return desc, True, f"injected gset 0x{flag:04X}"


def main():
    if not NEWSERV.exists():
        raise SystemExit(f"newserv binary not found: {NEWSERV}")
    if not GOV_DIR.exists():
        raise SystemExit(f"government-console-ep1 dir not found: {GOV_DIR}")

    total = 0
    ok = 0
    failures = []
    for quest_num, flag in QUEST_FLAGS:
        for lang in LANGS:
            desc, success, msg = patch_one(quest_num, flag, lang)
            total += 1
            if success:
                ok += 1
                print(f"  ✓ {desc}: {msg}")
            else:
                failures.append((desc, msg))
                print(f"  ✗ {desc}: {msg}")

    print()
    print(f"Patched {ok}/{total} BINs.")
    if failures:
        print(f"\nFailures ({len(failures)}):")
        for desc, msg in failures:
            print(f"  {desc}: {msg}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
