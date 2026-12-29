#!/usr/bin/env python3
"""Find items of each class that are NOT accessible from its target section
after redesign.

For each class and its target section:
  - Collect all items of that class that drop somewhere in the original data.
  - Check if each one appears on the target section in the redesigned JSON.
  - Report the missing ones with original locations.

Output: pso-v2-loot-missing-items.md
"""

import json
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ORIG_JSON = os.path.join(ROOT, 'newserv/system/tables/rare-table-v2.json')
if not os.path.exists(ORIG_JSON):  # older newserv
    ORIG_JSON = os.path.join(ROOT, 'newserv/system/item-tables/rare-table-v2.json')
NEW_JSON = os.path.join(ROOT, 'data', 'rare-table-v2-redesigned.json')
OUT = os.path.join(ROOT, 'docs', 'pso-v2-loot-missing-items.md')

BASE_TYPES = {
    0x01: ('Saber', 'flex'), 0x02: ('Sword', 'H'), 0x03: ('Dagger', 'H'),
    0x04: ('Partisan', 'H'), 0x05: ('Slicer', 'H'),
    0x06: ('Handgun', 'flex'), 0x07: ('Rifle', 'R'), 0x08: ('Mechgun', 'R'),
    0x09: ('Shot', 'R'),
    0x0A: ('Cane', 'F'), 0x0B: ('Rod', 'F'), 0x0C: ('Wand', 'F'),
}

NAMED_CLASS = {
    'PHOTON CLAW': 'H', 'SILENCE CLAW': 'H',
    'DOUBLE SABER': 'H', 'STAG CUTLERY': 'H', 'TWIN BRAND': 'H',
    'BRAVE KNUCKLE': 'H', 'ANGRY FIST': 'H', 'GOD HAND': 'H',
    'AGITO': 'H', 'SOUL BANISH': 'H', 'SPREAD NEEDLE': 'R',
    'HOLY RAY': 'R', 'INFERNO BAZOOKA': 'R', 'FLAME VISIT': 'R',
    'PSYCHO WAND': 'F', 'HEAVEN PUNISHER': 'R', 'LAVIS CANNON': 'H',
    'VICTOR AXE': 'H', 'CHAIN SAWD': 'H', 'CADUCEUS': 'F',
    'STING TIP': 'H', 'MAGICAL PIECE': 'H', 'TECHNICAL CROZIER': 'F',
    'SUPPRESSED GUN': 'R',
    'ANCIENT SABER': 'H', 'HARISEN BATTLE FAN': 'H', "AKIKO'S WOK": 'H',
    'ELYSION': 'F', 'RED SABER': 'H', 'METEOR CUDGEL': 'H',
    'MONKEY KING BAR': 'H', 'HUGE BATTLE FAN': 'H',
    'SEALED J-SWORD': 'H', 'RED SWORD': 'H', 'CRAZY TUNE': 'F',
    'TWIN CHAKRAM': 'H', 'LAVIS BLADE': 'H', 'RED DAGGER': 'H',
    "MADAM'S PARASOL": 'H', "MADAM'S UMBRELLA": 'H',
    'IMPERIAL PICK': 'H', 'BERDYSH': 'H', 'RED PARTISAN': 'H',
    'FLIGHT CUTTER': 'H', 'RED SLICER': 'H',
    'HANDGUN:GULD': 'R', 'HANDGUN:MILLA': 'R', 'RED HANDGUN': 'R',
    'FROZEN SHOOTER': 'R', 'SNOW QUEEN': 'R',
    'ANTI ANDROID RIFLE': 'R', 'ROCKET PUNCH': 'R', 'TWIN PSYCHOGUN': 'R',
    'RED MECHGUN': 'R', 'PANZER FAUST': 'R',
    'SUMMIT MOON': 'F', 'WINDMILL': 'H', 'EVIL CURST': 'F',
    'FLOWER CANE': 'F', 'RABBIT WAND': 'F', 'PLANTAIN LEAF': 'F',
    'DEMONIC FORK': 'H', 'PROPHETS OF MOTAV': 'F',
    'THE SIGH OF A GOD': 'F', 'TWINKLE STAR': 'F',
    'TWIN BLAZE': 'H', "PANTHER'S CLAW": 'H', 'BRANCH OF PAKUPAKU': 'F',
    'YASMINKOV 3000R': 'R', 'YASMINKOV 2000H': 'R',
    'YASMINKOV 7000V': 'R', 'YASMINKOV 9200M': 'R',
}

SECTIONS = ['Viridia', 'Greennill', 'Skyly', 'Bluefull', 'Purplenum',
            'Pinkal', 'Redria', 'Oran', 'Yellowboze', 'Whitill']
DIFFS = ['Normal', 'Hard', 'VeryHard', 'Ultimate']
TARGETS = {'H': 'Skyly', 'R': 'Purplenum', 'F': 'Pinkal'}


def classify(code, name):
    a = (code >> 16) & 0xFF
    b = (code >> 8) & 0xFF
    if a != 0x00:
        return 'neutral'
    if b in BASE_TYPES:
        _, cls = BASE_TYPES[b]
        return cls
    return NAMED_CLASS.get(name.upper().strip(), '?')


def load_json(path):
    with open(path) as f:
        raw = f.read()
    raw = re.sub(r'//.*', '', raw)
    raw = re.sub(r'0x([0-9A-Fa-f]+)',
                 lambda m: str(int(m.group(1), 16)), raw)
    return json.loads(raw)


def main():
    orig = load_json(ORIG_JSON)
    new = load_json(NEW_JSON)

    # For each class C, build the set of (code, name) items of class C that
    # drop somewhere in the original data. Also track where they drop.
    # Class 'neutral' is tracked separately because it should be accessible
    # to all 3 target sections (not class-specialized).
    items_by_class = defaultdict(dict)  # cls -> code -> (name, [(diff, sec, enemy, prob), ...])
    for diff in DIFFS:
        for sec in SECTIONS:
            for enemy, drops in orig['Battle']['Episode1'][diff].get(sec, {}).items():
                for prob, code, name in drops:
                    cls = classify(code, name)
                    if cls not in ('H', 'R', 'F', 'neutral'):
                        continue
                    entry = items_by_class[cls].setdefault(code, [name, []])
                    entry[1].append((diff, sec, enemy, prob))

    # For each target section, compute set of codes present after redesign.
    present_in_target = defaultdict(set)  # section -> set(code)
    for cls, sec in TARGETS.items():
        for diff in DIFFS:
            for enemy, drops in new['Battle']['Episode1'][diff].get(sec, {}).items():
                for prob, code, name in drops:
                    present_in_target[sec].add(code)

    lines = []
    lines.append('# Items de classe manquants sur chaque section cible')
    lines.append('')
    lines.append('_Généré par `pso-v2-loot-missing-items.py`._')
    lines.append('')
    lines.append(
        'Pour chaque classe, liste les items de cette classe qui droppent '
        "quelque part dans la donnée originale mais qui n'atterrissent "
        'sur la section cible correspondante **nulle part** après '
        'redesign. Ce sont les candidats à ajouter via une passe "zone-à-zone" '
        "ou à accepter comme perte consciente.")
    lines.append('')

    class_names = {'H': 'Hunter (Skyly)', 'R': 'Ranger (Purplenum)',
                   'F': 'Force (Pinkal)'}

    for cls in ['H', 'R', 'F']:
        sec = TARGETS[cls]
        cls_items = items_by_class[cls]
        missing = []
        present = []
        for code, (name, locs) in sorted(cls_items.items()):
            if code in present_in_target[sec]:
                present.append((code, name, len(locs)))
            else:
                missing.append((code, name, locs))

        lines.append(f'## {class_names[cls]}')
        lines.append('')
        lines.append(
            f'- Items de classe **{cls}** dans la donnée originale : '
            f'**{len(cls_items)}**')
        lines.append(
            f'- Présents sur {sec} après redesign : **{len(present)}**')
        lines.append(f'- **Manquants sur {sec} : {len(missing)}**')
        lines.append('')

        if missing:
            lines.append('### Items manquants')
            lines.append('')
            lines.append('| Code | Nom | Où ça dropait originalement |')
            lines.append('|---|---|---|')
            for code, name, locs in missing:
                origin = '<br>'.join(
                    f'{d}/{s}/{e} _{p}_' for d, s, e, p in locs)
                lines.append(f'| 0x{code:06X} | {name} | {origin} |')
            lines.append('')

        lines.append('')

    # Neutral items: should be accessible on each target section
    neutral_items = items_by_class['neutral']
    lines.append('## Items neutres (Armor / Shield / Unit / Mag / Tool)')
    lines.append('')
    lines.append(
        f'Les items neutres devraient idéalement être accessibles sur chacune '
        f'des 3 sections cibles, puisqu\'ils sont utilisables par toutes les '
        f'classes. Total items neutres dans la donnée originale : '
        f'**{len(neutral_items)}**.')
    lines.append('')

    for cls in ['H', 'R', 'F']:
        sec = TARGETS[cls]
        missing_neutrals = []
        for code, (name, locs) in sorted(neutral_items.items()):
            if code not in present_in_target[sec]:
                missing_neutrals.append((code, name, locs))

        lines.append(f'### Neutres manquants sur {sec}')
        lines.append('')
        lines.append(f'- **{len(missing_neutrals)}** items neutres manquants')
        lines.append('')

        if missing_neutrals:
            lines.append(
                '| Code | Nom | Où ça dropait originalement |')
            lines.append('|---|---|---|')
            for code, name, locs in missing_neutrals:
                origin = '<br>'.join(
                    f'{d}/{s}/{e} _{p}_' for d, s, e, p in locs)
                lines.append(f'| 0x{code:06X} | {name} | {origin} |')
            lines.append('')

        lines.append('')

    with open(OUT, 'w') as f:
        f.write('\n'.join(lines))
    print(f'Wrote {OUT}')
    for cls in ['H', 'R', 'F']:
        sec = TARGETS[cls]
        n = len([c for c in items_by_class[cls] if c not in present_in_target[sec]])
        print(f'  {sec} ({cls}): {n} items manquants')
    for cls in ['H', 'R', 'F']:
        sec = TARGETS[cls]
        n = len([c for c in items_by_class['neutral']
                 if c not in present_in_target[sec]])
        print(f'  {sec} neutres manquants: {n}')


if __name__ == '__main__':
    main()
