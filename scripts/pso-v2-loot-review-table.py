#!/usr/bin/env python3
"""Generate a side-by-side review table (before/after) for the 3 target
sections: Skyly, Purplenum, Pinkal.

Output: pso-v2-loot-review-table.md
Structure:
  - One table per (zone, difficulty)
  - Columns: Skyly orig | Skyly new | Purplenum orig | Purplenum new |
             Pinkal orig | Pinkal new
  - Rows: each enemy present in that (zone, diff) on any of the 3 sections
  - Cells: "<item name> (<prob>)" or "-"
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
OUT = os.path.join(ROOT, 'docs', 'pso-v2-loot-review-table.md')

TARGETS = ['Skyly', 'Purplenum', 'Pinkal']
DIFFS = ['Normal', 'Hard', 'VeryHard', 'Ultimate']

# Enemy → zone mapping (PSO Ep1). Bosses are their own "zone".
ZONE_MAP = {
    # Forest
    'HILDEBEAR': 'Forest', 'HILDEBLUE': 'Forest',
    'RAG_RAPPY': 'Forest', 'AL_RAPPY': 'Forest',
    'SAVAGE_WOLF': 'Forest', 'BARBAROUS_WOLF': 'Forest',
    'BOOMA': 'Forest', 'GOBOOMA': 'Forest', 'GIGOBOOMA': 'Forest',
    'MOTHMANT': 'Forest', 'MONEST': 'Forest',
    'Box-Forest1': 'Forest', 'Box-Forest2': 'Forest',
    'DRAGON': 'Dragon',
    # Caves
    'EVIL_SHARK': 'Caves', 'PAL_SHARK': 'Caves', 'GUIL_SHARK': 'Caves',
    'POISON_LILY': 'Caves', 'NAR_LILY': 'Caves',
    'NANO_DRAGON': 'Caves',
    'GRASS_ASSASSIN': 'Caves',
    'POFUILLY_SLIME': 'Caves', 'POUILLY_SLIME': 'Caves',
    'Box-Cave1': 'Caves', 'Box-Cave2': 'Caves', 'Box-Cave3': 'Caves',
    'DE_ROL_LE': 'De Rol Le',
    # Mines
    'DUBCHIC': 'Mines', 'GILLCHIC': 'Mines', 'GARANZ': 'Mines',
    'CANANE': 'Mines', 'CANADINE': 'Mines', 'CANADINE_GROUP': 'Mines',
    'SINOW_BEAT': 'Mines', 'SINOW_GOLD': 'Mines',
    'Box-Mine1': 'Mines', 'Box-Mine2': 'Mines',
    'VOL_OPT_2': 'Vol Opt',
    # Ruins
    'DIMENIAN': 'Ruins', 'LA_DIMENIAN': 'Ruins', 'SO_DIMENIAN': 'Ruins',
    'CLAW': 'Ruins', 'BULCLAW': 'Ruins', 'BULK': 'Ruins',
    'DARK_GUNNER': 'Ruins', 'DELSABER': 'Ruins', 'PAN_ARMS': 'Ruins',
    'HIDOOM': 'Ruins', 'MIGIUM': 'Ruins', 'DEATH_GUNNER': 'Ruins',
    'CHAOS_BRINGER': 'Ruins', 'CHAOS_SORCERER': 'Ruins',
    'DARK_BELRA': 'Ruins',
    'Box-Ruins1': 'Ruins', 'Box-Ruins2': 'Ruins', 'Box-Ruins3': 'Ruins',
    # Falz
    'DARK_FALZ_2': 'Dark Falz', 'DARK_FALZ_3': 'Dark Falz',
}

ZONE_ORDER = ['Forest', 'Dragon', 'Caves', 'De Rol Le', 'Mines', 'Vol Opt',
              'Ruins', 'Dark Falz']


def load_json(path):
    with open(path) as f:
        raw = f.read()
    raw = re.sub(r'//.*', '', raw)
    raw = re.sub(r'0x([0-9A-Fa-f]+)',
                 lambda m: str(int(m.group(1), 16)), raw)
    return json.loads(raw)


def short_name(name: str) -> str:
    """Trim very long item names to keep cells readable."""
    if len(name) > 32:
        return name[:29] + '…'
    return name


def cell(drops) -> str:
    """Format a list of (prob, code, name) into a single cell string."""
    if not drops:
        return '—'
    pieces = []
    for prob, code, name in drops:
        pieces.append(f'{short_name(name)} _{prob}_')
    return '<br>'.join(pieces)


def get_drops(data, mode, diff, sec, enemy):
    return data[mode]['Episode1'][diff].get(sec, {}).get(enemy, [])


def main():
    orig = load_json(ORIG_JSON)
    new = load_json(NEW_JSON)

    # Collect all unique enemies with a mapped zone
    unmapped = set()
    # Group by zone
    lines = []
    lines.append('# Review loot redesign — tables avant/après')
    lines.append('')
    lines.append('_Généré par `pso-v2-loot-review-table.py`._')
    lines.append('')
    lines.append('Colonnes : pour chaque section cible, drop rare actuel '
                 'puis drop après redesign (staging `rare-table-v2-redesigned'
                 '.json`). Cellule `—` = pas de drop rare sur cet ennemi pour '
                 'cette section à cette difficulté.')
    lines.append('')

    for diff in DIFFS:
        lines.append(f'## Difficulté : {diff}')
        lines.append('')
        # For each zone, build an enemy list
        enemies_by_zone = defaultdict(set)
        for sec in TARGETS:
            enemies_by_zone_sec = orig['Battle']['Episode1'][diff].get(
                sec, {}).keys()
            for e in enemies_by_zone_sec:
                z = ZONE_MAP.get(e)
                if z is None:
                    unmapped.add(e)
                    continue
                enemies_by_zone[z].add(e)
            for e in new['Battle']['Episode1'][diff].get(sec, {}).keys():
                z = ZONE_MAP.get(e)
                if z is None:
                    unmapped.add(e)
                    continue
                enemies_by_zone[z].add(e)

        for zone in ZONE_ORDER:
            enemies = sorted(enemies_by_zone.get(zone, []))
            if not enemies:
                continue
            lines.append(f'### {zone}')
            lines.append('')
            header = ('| Ennemi '
                      '| Skyly (H) avant | Skyly (H) après '
                      '| Purplenum (R) avant | Purplenum (R) après '
                      '| Pinkal (F) avant | Pinkal (F) après |')
            sep = '|---|---|---|---|---|---|---|'
            lines.append(header)
            lines.append(sep)
            for e in enemies:
                row = [e]
                for sec in TARGETS:
                    row.append(cell(get_drops(orig, 'Battle', diff, sec, e)))
                    row.append(cell(get_drops(new, 'Battle', diff, sec, e)))
                lines.append('| ' + ' | '.join(row) + ' |')
            lines.append('')
        lines.append('')

    with open(OUT, 'w') as f:
        f.write('\n'.join(lines))

    if unmapped:
        print(f'WARNING: unmapped enemies: {sorted(unmapped)}')
    print(f'Wrote {OUT}')


if __name__ == '__main__':
    main()
