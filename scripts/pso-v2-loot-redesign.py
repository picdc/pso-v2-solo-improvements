#!/usr/bin/env python3
"""Redesign rare-table-v2.json for class-specialized sections.

Applies the algorithm from pso-v2-loot-redesign-plan.md to 3 canonical
sections:
  - Skyly -> Hunter
  - Purplenum -> Ranger
  - Pinkal -> Force

Outputs (next to this script):
  - rare-table-v2-redesigned.json  : the new JSON (staging)
  - pso-v2-loot-redesign-report.md : human-readable diff + stats
"""

import json
import os
import re
from collections import defaultdict
from fractions import Fraction
from statistics import median_low

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_JSON = os.path.join(ROOT, 'newserv/system/tables/rare-table-v2.json')
if not os.path.exists(SRC_JSON):  # older newserv
    SRC_JSON = os.path.join(ROOT, 'newserv/system/item-tables/rare-table-v2.json')
OUT_JSON = os.path.join(ROOT, 'data', 'rare-table-v2-redesigned.json')
OUT_REPORT = os.path.join(ROOT, 'docs', 'pso-v2-loot-redesign-report.md')

TARGET = {'Skyly': 'H', 'Purplenum': 'R', 'Pinkal': 'F'}
CLS_TO_SEC = {v: k for k, v in TARGET.items()}
ALL_SECTIONS = ['Viridia', 'Greennill', 'Skyly', 'Bluefull', 'Purplenum',
                'Pinkal', 'Redria', 'Oran', 'Yellowboze', 'Whitill']
DIFFICULTIES = ['Normal', 'Hard', 'VeryHard', 'Ultimate']

ZONE_MAP = {
    'HILDEBEAR': 'Forest', 'HILDEBLUE': 'Forest',
    'RAG_RAPPY': 'Forest', 'AL_RAPPY': 'Forest',
    'SAVAGE_WOLF': 'Forest', 'BARBAROUS_WOLF': 'Forest',
    'BOOMA': 'Forest', 'GOBOOMA': 'Forest', 'GIGOBOOMA': 'Forest',
    'MOTHMANT': 'Forest', 'MONEST': 'Forest',
    'Box-Forest1': 'Forest', 'Box-Forest2': 'Forest',
    'DRAGON': 'Dragon',
    'EVIL_SHARK': 'Caves', 'PAL_SHARK': 'Caves', 'GUIL_SHARK': 'Caves',
    'POISON_LILY': 'Caves', 'NAR_LILY': 'Caves',
    'NANO_DRAGON': 'Caves',
    'GRASS_ASSASSIN': 'Caves',
    'POFUILLY_SLIME': 'Caves', 'POUILLY_SLIME': 'Caves',
    'Box-Cave1': 'Caves', 'Box-Cave2': 'Caves', 'Box-Cave3': 'Caves',
    'DE_ROL_LE': 'De Rol Le',
    'DUBCHIC': 'Mines', 'GILLCHIC': 'Mines', 'GARANZ': 'Mines',
    'CANANE': 'Mines', 'CANADINE': 'Mines', 'CANADINE_GROUP': 'Mines',
    'SINOW_BEAT': 'Mines', 'SINOW_GOLD': 'Mines',
    'Box-Mine1': 'Mines', 'Box-Mine2': 'Mines',
    'VOL_OPT_2': 'Vol Opt',
    'DIMENIAN': 'Ruins', 'LA_DIMENIAN': 'Ruins', 'SO_DIMENIAN': 'Ruins',
    'CLAW': 'Ruins', 'BULCLAW': 'Ruins', 'BULK': 'Ruins',
    'DARK_GUNNER': 'Ruins', 'DELSABER': 'Ruins', 'PAN_ARMS': 'Ruins',
    'HIDOOM': 'Ruins', 'MIGIUM': 'Ruins', 'DEATH_GUNNER': 'Ruins',
    'CHAOS_BRINGER': 'Ruins', 'CHAOS_SORCERER': 'Ruins',
    'DARK_BELRA': 'Ruins',
    'Box-Ruins1': 'Ruins', 'Box-Ruins2': 'Ruins', 'Box-Ruins3': 'Ruins',
    'DARK_FALZ_2': 'Dark Falz', 'DARK_FALZ_3': 'Dark Falz',
}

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


def classify_item(code: int, name: str) -> str:
    """Return one of: H, R, F, flex-sa, flex-hg, neutral."""
    a = (code >> 16) & 0xFF
    b = (code >> 8) & 0xFF
    if a == 0x00:
        if b in BASE_TYPES:
            t, cls = BASE_TYPES[b]
            if cls == 'flex':
                return 'flex-sa' if b == 0x01 else 'flex-hg'
            return cls
        cls = NAMED_CLASS.get(name.upper().strip(), '?')
        return cls if cls != '?' else 'neutral'
    # Non-weapon -> neutral (armor/shield/unit/mag/tool)
    return 'neutral'


def load_src():
    with open(SRC_JSON) as f:
        raw = f.read()
    stripped = re.sub(r'//.*', '', raw)
    hex_decoded = re.sub(r'0x([0-9A-Fa-f]+)',
                         lambda m: str(int(m.group(1), 16)), stripped)
    return json.loads(hex_decoded), raw


def parse_prob(s: str) -> Fraction:
    num, den = s.split('/')
    return Fraction(int(num), int(den))


def fmt_prob(f: Fraction) -> str:
    return f'{f.numerator}/{f.denominator}'


def item_priority_for(section_class: str) -> list:
    """Return the list of categories in priority order for a section class."""
    # Filler priority per plan:
    #   Skyly (H): H > Saber > neutral > Handgun
    #   Purplenum (R): R > Handgun > neutral > Saber
    #   Pinkal (F): F > neutral > Saber > Handgun
    if section_class == 'H':
        return ['H', 'flex-sa', 'neutral', 'flex-hg']
    if section_class == 'R':
        return ['R', 'flex-hg', 'neutral', 'flex-sa']
    if section_class == 'F':
        return ['F', 'neutral', 'flex-sa', 'flex-hg']
    raise ValueError(section_class)


def choose_item(pool: dict, section_class: str, current_codes=None):
    """Pick one item for a target section from the pool.

    pool: {category: [(code, name, section_count, probs_list), ...]}
    current_codes: set of codes already on the target section for this enemy.
                   Used as a tiebreaker: prefer keeping existing drops.
    Returns (code, name, prob_fraction, reason) or None if no candidate.
    """
    current_codes = current_codes or set()
    for cat in item_priority_for(section_class):
        candidates = pool.get(cat, [])
        if not candidates:
            continue
        # Preference order:
        # 1. Already on target section (preserve iconic exclusives)
        # 2. Most canonical (drops on more sections)
        # 3. Rarest (smallest minprob) — ties broken by code (deterministic)
        best = max(candidates,
                   key=lambda c: (c[0] in current_codes, c[2], -c[3][0], -c[0]))
        code, name, section_count, probs = best
        prob = median_low(probs)
        kept = ' [kept]' if code in current_codes else ''
        reason = (f'{cat} (drops on {section_count} '
                  f'section{"s" if section_count>1 else ""}){kept}')
        return code, name, prob, reason
    return None


def build_pools(data, diff):
    """For each enemy at diff, build the pool keyed by enemy name.

    pool[enemy] = {category: [(code, name, section_count, [probs_fraction, ...])]}
    Also return a view of the current state per section for the diff.
    """
    # enemy -> code -> (name, set(sections), [probs])
    agg = defaultdict(lambda: defaultdict(lambda: [None, set(), []]))
    # Also keep which items were on which (section, enemy) for "kept"
    current = defaultdict(dict)  # (section, enemy) -> {code: (name, prob)}
    for sec in ALL_SECTIONS:
        enemies = data['Battle']['Episode1'][diff].get(sec, {})
        for enemy, drops in enemies.items():
            for prob_s, code, name in drops:
                prob = parse_prob(prob_s)
                entry = agg[enemy][code]
                entry[0] = name
                entry[1].add(sec)
                entry[2].append(prob)
                current[(sec, enemy)][code] = (name, prob)
    # Rewrite as category-indexed pools
    pools = {}
    for enemy, by_code in agg.items():
        cat_pool = defaultdict(list)
        for code, (name, secs, probs) in by_code.items():
            cat = classify_item(code, name)
            probs_sorted = sorted(probs)
            cat_pool[cat].append((code, name, len(secs), probs_sorted))
        pools[enemy] = dict(cat_pool)
    return pools, current


def is_box(enemy: str) -> bool:
    return enemy.startswith('Box-')


def redesign_box(enemy, pool, current_for_section, section_class):
    """Boxes already have multiple drops per list. We keep all drops that
    match the section_class priorities, replacing slot-by-slot.

    Strategy: replace each current box-drop with an item from pool of the
    same category when possible; otherwise keep original (fallback).

    Simpler approach for boxes: we concatenate all items from the pool that
    match category priority, up to len(current) slots. If no current,
    default to 2 slots.
    """
    target_len = max(1, sum(len(v) for v in current_for_section.values()))
    current_codes = set()
    for drops in current_for_section.values():
        current_codes.update(drops.keys())
    # Sort each category: already-present items first (preserve), then by
    # section_count desc, then by rarity desc, then by code desc (determinism).
    chosen = []
    seen = set()
    for cat in item_priority_for(section_class):
        items = sorted(pool.get(cat, []),
                       key=lambda c: (c[0] in current_codes, c[2], -c[3][0],
                                      -c[0]),
                       reverse=True)
        for (code, name, sc, probs) in items:
            if code in seen:
                continue
            seen.add(code)
            prob = median_low(probs)
            kept = ' [kept]' if code in current_codes else ''
            chosen.append((code, name, prob, f'{cat} (box-slot){kept}'))
            if len(chosen) >= target_len:
                break
        if len(chosen) >= target_len:
            break
    return chosen


def phase2_place_missing(data, out, report_lines):
    """Phase 2: for each item of class C missing from the target section
    after Phase 1, try to place it on an empty slot in the same (diff, zone)
    on the target section. If no empty slot is available, fall back to
    multi-drop on the original enemy (option A).
    """
    # Build zone_enemies_at[(zone, diff)] = set(enemies that exist at that diff somewhere)
    zone_enemies_at = defaultdict(set)
    for diff in DIFFICULTIES:
        for sec in ALL_SECTIONS:
            for enemy in data['Battle']['Episode1'][diff].get(sec, {}).keys():
                z = ZONE_MAP.get(enemy)
                if z:
                    zone_enemies_at[(z, diff)].add(enemy)

    # Items of each class in the original data with their source locations.
    # Includes H/R/F (class-specific), flex-sa (Saber), flex-hg (Handgun),
    # and neutral (armor, shield, unit, mag, tool).
    from_classifier = classify_item
    items_by_class = defaultdict(dict)  # cls -> code -> (name, [(diff, sec, enemy, prob)])
    for diff in DIFFICULTIES:
        for sec in ALL_SECTIONS:
            for enemy, drops in data['Battle']['Episode1'][diff].get(sec, {}).items():
                for prob_s, code, name in drops:
                    cat = from_classifier(code, name)
                    if cat in ('H', 'R', 'F', 'neutral', 'flex-sa', 'flex-hg'):
                        entry = items_by_class[cat].setdefault(code, [name, []])
                        entry[1].append((diff, sec, enemy, parse_prob(prob_s)))

    def place_one(target_sec, code, name, locs, present_codes):
        """Try to place a single item onto target_sec. Returns (kind, d, E, p, origE)
        with kind in ('zone', 'multi')."""
        if code in present_codes:
            return None
        for diff_orig, sec_orig, enemy_orig, prob_orig in locs:
            zone = ZONE_MAP.get(enemy_orig)
            if not zone:
                continue
            zone_enemies = zone_enemies_at.get((zone, diff_orig), set())
            current_targets = out['Battle']['Episode1'][diff_orig][target_sec]
            empty_candidates = [
                e for e in zone_enemies
                if e not in current_targets and not is_box(e)
            ]
            if empty_candidates:
                if enemy_orig in empty_candidates:
                    pick_E = enemy_orig
                else:
                    pick_E = sorted(empty_candidates)[0]
                prob_str = fmt_prob(prob_orig)
                for mode in ['Battle', 'Challenge', 'Normal', 'Solo']:
                    out[mode]['Episode1'][diff_orig][target_sec][pick_E] = [
                        [prob_str, code, name]
                    ]
                present_codes.add(code)
                return ('zone', diff_orig, pick_E, prob_orig, enemy_orig)
        # Multi-drop fallback on original enemy
        diff_orig, sec_orig, enemy_orig, prob_orig = locs[0]
        prob_str = fmt_prob(prob_orig)
        for mode in ['Battle', 'Challenge', 'Normal', 'Solo']:
            tgt = out[mode]['Episode1'][diff_orig][target_sec]
            existing = tgt.get(enemy_orig, [])
            if not any(c == code for _, c, _ in existing):
                existing = existing + [[prob_str, code, name]]
                tgt[enemy_orig] = existing
        present_codes.add(code)
        return ('multi', diff_orig, enemy_orig, prob_orig, enemy_orig)

    p2_stats = defaultdict(lambda: {'zone': 0, 'multi': 0,
                                    'zone_neutral': 0, 'multi_neutral': 0,
                                    'zone_flex': 0, 'multi_flex': 0})
    report_lines.append('')
    report_lines.append('## Phase 2 : placement des items manquants')
    report_lines.append('')
    report_lines.append(
        '_Pour chaque item de classe manquant après la Phase 1, on cherche un '
        "slot vide dans la même (difficulté, zone) sur la section cible. "
        'Sinon, on empile sur l\'ennemi d\'origine (multi-drop). Les items '
        'neutres (armor/shield/unit/mag/tool) sont placés sur les 3 sections.'
        '_')
    report_lines.append('')

    # Phase 2a: class-specific items go on their matching target section.
    report_lines.append('### Phase 2a — items de classe')
    report_lines.append('')
    for cls in ['H', 'R', 'F']:
        target_sec = CLS_TO_SEC[cls]
        report_lines.append(f'#### {target_sec} ({cls})')
        report_lines.append('')
        present_codes = set()
        for diff in DIFFICULTIES:
            for enemy, drops in out['Battle']['Episode1'][diff][target_sec].items():
                for prob, code, name in drops:
                    present_codes.add(code)
        for code, (name, locs) in sorted(items_by_class[cls].items()):
            placed = place_one(target_sec, code, name, locs, present_codes)
            if placed is None:
                continue
            kind, d, E, p, origE = placed
            p2_stats[target_sec][kind] += 1
            z = ZONE_MAP.get(origE)
            if kind == 'zone':
                report_lines.append(
                    f'- 0x{code:06X} **{name}** → {d}/{target_sec}/{E} '
                    f'_{fmt_prob(p)}_ (slot vide zone {z}, origine {origE})')
            else:
                report_lines.append(
                    f'- 0x{code:06X} **{name}** → {d}/{target_sec}/{E} '
                    f'_{fmt_prob(p)}_ (multi-drop, zone {z} pleine)')
        report_lines.append('')
        s = p2_stats[target_sec]
        report_lines.append(
            f'_Résumé classe {target_sec} : zone={s["zone"]}, '
            f'multi-drop={s["multi"]}_')
        report_lines.append('')

    # Phase 2b: flex-weapons (Saber, Handgun) placed on sections that accept
    # them as filler.
    flex_targets = {
        'Skyly': ['flex-sa', 'flex-hg'],     # Hunter: Saber > Handgun
        'Purplenum': ['flex-hg', 'flex-sa'],  # Ranger: Handgun > Saber
        'Pinkal': ['flex-sa', 'flex-hg'],     # Force: Saber > Handgun
    }
    report_lines.append('### Phase 2b — flex weapons (Saber / Handgun)')
    report_lines.append('')
    for target_sec, cats in flex_targets.items():
        report_lines.append(f'#### {target_sec}')
        report_lines.append('')
        present_codes = set()
        for diff in DIFFICULTIES:
            for enemy, drops in out['Battle']['Episode1'][diff][target_sec].items():
                for prob, code, name in drops:
                    present_codes.add(code)
        for cat in cats:
            for code, (name, locs) in sorted(items_by_class[cat].items()):
                placed = place_one(target_sec, code, name, locs, present_codes)
                if placed is None:
                    continue
                kind, d, E, p, origE = placed
                k = 'zone_flex' if kind == 'zone' else 'multi_flex'
                p2_stats[target_sec][k] += 1
                z = ZONE_MAP.get(origE)
                tag = 'Saber' if cat == 'flex-sa' else 'Handgun'
                if kind == 'zone':
                    report_lines.append(
                        f'- 0x{code:06X} **{name}** ({tag}) → {d}/{target_sec}/{E} '
                        f'_{fmt_prob(p)}_ (slot vide zone {z}, origine {origE})')
                else:
                    report_lines.append(
                        f'- 0x{code:06X} **{name}** ({tag}) → {d}/{target_sec}/{E} '
                        f'_{fmt_prob(p)}_ (multi-drop, zone {z} pleine)')
        report_lines.append('')
        s = p2_stats[target_sec]
        report_lines.append(
            f'_Résumé flex {target_sec} : zone={s.get("zone_flex", 0)}, '
            f'multi-drop={s.get("multi_flex", 0)}_')
        report_lines.append('')

    # Phase 2c: neutral items go on all 3 target sections.
    report_lines.append('### Phase 2c — items neutres (armor/shield/unit/mag/tool)')
    report_lines.append('')
    for target_sec in ['Skyly', 'Purplenum', 'Pinkal']:
        report_lines.append(f'#### {target_sec}')
        report_lines.append('')
        present_codes = set()
        for diff in DIFFICULTIES:
            for enemy, drops in out['Battle']['Episode1'][diff][target_sec].items():
                for prob, code, name in drops:
                    present_codes.add(code)
        for code, (name, locs) in sorted(items_by_class['neutral'].items()):
            placed = place_one(target_sec, code, name, locs, present_codes)
            if placed is None:
                continue
            kind, d, E, p, origE = placed
            k = 'zone_neutral' if kind == 'zone' else 'multi_neutral'
            p2_stats[target_sec][k] += 1
            z = ZONE_MAP.get(origE)
            if kind == 'zone':
                report_lines.append(
                    f'- 0x{code:06X} **{name}** → {d}/{target_sec}/{E} '
                    f'_{fmt_prob(p)}_ (slot vide zone {z}, origine {origE})')
            else:
                report_lines.append(
                    f'- 0x{code:06X} **{name}** → {d}/{target_sec}/{E} '
                    f'_{fmt_prob(p)}_ (multi-drop, zone {z} pleine)')
        report_lines.append('')
        s = p2_stats[target_sec]
        report_lines.append(
            f'_Résumé neutres {target_sec} : zone={s["zone_neutral"]}, '
            f'multi-drop={s["multi_neutral"]}_')
        report_lines.append('')

    return p2_stats


def run():
    data, raw = load_src()
    out = json.loads(json.dumps(data))  # deep copy via JSON roundtrip

    report_lines = []
    report_lines.append('# Rapport de redesign loot v2 — diff par section/ennemi')
    report_lines.append('')
    report_lines.append('_Généré par `pso-v2-loot-redesign.py`._')
    report_lines.append('')
    report_lines.append(
        f'Sections redesign : Skyly (H), Purplenum (R), Pinkal (F).')
    report_lines.append('Les autres sections ne sont pas modifiées.')
    report_lines.append('')

    stats = {sec: defaultdict(int) for sec in TARGET}

    for diff in DIFFICULTIES:
        pools, current = build_pools(data, diff)
        report_lines.append(f'## Difficulté : {diff}')
        report_lines.append('')
        for enemy in sorted(pools.keys()):
            pool = pools[enemy]
            # Inspect current drops on the 3 target sections
            for tgt_sec, tgt_cls in TARGET.items():
                cur = current.get((tgt_sec, enemy), {})
                if is_box(enemy):
                    new_drops = redesign_box(enemy, pool, {tgt_sec: cur},
                                             tgt_cls)
                else:
                    pick = choose_item(pool, tgt_cls, set(cur.keys()))
                    new_drops = [pick] if pick else []

                # Compute diff vs current
                cur_codes = set(cur.keys())
                new_codes = {d[0] for d in new_drops}
                if cur_codes == new_codes and all(
                        cur[c][1] == next(x[2] for x in new_drops if x[0] == c)
                        for c in cur_codes):
                    stats[tgt_sec]['kept'] += 1
                    continue
                # Change happened — log
                removed = cur_codes - new_codes
                added = new_codes - cur_codes
                changed = cur_codes & new_codes
                before = ', '.join(f'0x{c:06X} {cur[c][0]} ({fmt_prob(cur[c][1])})'
                                   for c in sorted(cur_codes)) or '-'
                after = ', '.join(
                    f'0x{d[0]:06X} {d[1]} ({fmt_prob(d[2])}) _[{d[3]}]_'
                    for d in new_drops) or '-'
                report_lines.append(
                    f'- **{tgt_sec}/{enemy}** : {before} → {after}')
                if added:
                    stats[tgt_sec]['added'] += len(added)
                if removed:
                    stats[tgt_sec]['removed'] += len(removed)
                if new_codes == set() and cur_codes:
                    stats[tgt_sec]['cleared'] += 1

                # Apply to output JSON (for all 4 modes since v2 has
                # identical tables across modes)
                for mode in ['Battle', 'Challenge', 'Normal', 'Solo']:
                    tgt = out[mode]['Episode1'][diff][tgt_sec]
                    if new_drops:
                        tgt[enemy] = [
                            [fmt_prob(d[2]), d[0], d[1]] for d in new_drops
                        ]
                    else:
                        tgt.pop(enemy, None)
        report_lines.append('')

    # Phase 2: place missing class items
    p2_stats = phase2_place_missing(data, out, report_lines)

    # Stats section (insert at top)
    report_lines.insert(5, '## Stats Phase 1')
    insert_at = 6
    for sec in TARGET:
        s = stats[sec]
        report_lines.insert(insert_at,
                            f'- **{sec}** : {s["kept"]} kept, '
                            f'{s["added"]} added, {s["removed"]} removed, '
                            f'{s["cleared"]} enemies cleared')
        insert_at += 1
    report_lines.insert(insert_at, '')
    insert_at += 1
    report_lines.insert(insert_at, '## Stats Phase 2')
    insert_at += 1
    for sec in TARGET:
        s = p2_stats[sec]
        report_lines.insert(
            insert_at,
            f'- **{sec}** : classe z={s["zone"]}/m={s["multi"]}, '
            f'flex z={s["zone_flex"]}/m={s["multi_flex"]}, '
            f'neutre z={s["zone_neutral"]}/m={s["multi_neutral"]}')
        insert_at += 1
    report_lines.insert(insert_at, '')

    with open(OUT_JSON, 'w') as f:
        json.dump(out, f, indent=2)
    with open(OUT_REPORT, 'w') as f:
        f.write('\n'.join(report_lines))

    print(f'Wrote {OUT_JSON}')
    print(f'Wrote {OUT_REPORT}')
    for sec in TARGET:
        print(f'  Phase 1 {sec}: {dict(stats[sec])}')
        print(f'  Phase 2 {sec}: {dict(p2_stats[sec])}')


if __name__ == '__main__':
    run()
