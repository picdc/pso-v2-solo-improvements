#!/usr/bin/env python3
"""Post-process the redesigned JSON to apply EP Ludicrous rates where
available.

For each drop on Skyly/Purplenum/Pinkal, look up (enemy, item_name) in
pso-v2-ep-rates.py. If found, replace the probability. Otherwise keep the
current (vanilla-derived) probability.

Outputs:
  - rare-table-v2-redesigned.json : in-place update
  - pso-v2-ep-rates-applied-report.md : diff log
"""

import json
import os
import re
import sys
from collections import defaultdict
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JSON_PATH = os.path.join(ROOT, 'data', 'rare-table-v2-redesigned.json')
OUT_REPORT = os.path.join(ROOT, 'docs', 'pso-v2-ep-rates-applied-report.md')

# Load ep_rates module by path (hyphenated filename)
spec = importlib.util.spec_from_file_location(
    'ep_rates', os.path.join(HERE, 'pso-v2-ep-rates.py'))
ep_rates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ep_rates)


TARGETS = ['Skyly', 'Purplenum', 'Pinkal']
DIFFS = ['Normal', 'Hard', 'VeryHard', 'Ultimate']


def fmt_prob(fr):
    return f'{fr.numerator}/{fr.denominator}'


def parse_prob(s):
    n, d = s.split('/')
    return Fraction(int(n), int(d))


def main():
    with open(JSON_PATH) as f:
        data = json.load(f)

    report = []
    report.append('# EP rates applied — rapport')
    report.append('')
    report.append(
        '_Post-traitement : remplace les probas des drops sur Skyly/'
        'Purplenum/Pinkal par les taux Enhancement Pack Ludicrous (Ultimate) '
        'ou EP Very Hard quand disponibles. Les autres drops conservent leur '
        'proba actuelle._')
    report.append('')

    stats = defaultdict(lambda: {'applied': 0, 'unchanged': 0,
                                 'no_ep_data': 0})

    for diff in DIFFS:
        applied_rows = []
        for mode in ['Battle', 'Challenge', 'Normal', 'Solo']:
            for sec in TARGETS:
                enemies = data[mode]['Episode1'][diff][sec]
                for enemy, drops in enemies.items():
                    new_drops = []
                    for prob_s, code, name in drops:
                        old_prob = parse_prob(prob_s)
                        ep_rate = ep_rates.lookup(enemy, name, diff)
                        if ep_rate is not None:
                            if ep_rate != old_prob:
                                stats[(sec, diff)]['applied'] += 1
                                if mode == 'Battle':
                                    applied_rows.append(
                                        (sec, enemy, name, old_prob, ep_rate))
                            else:
                                stats[(sec, diff)]['unchanged'] += 1
                            new_drops.append([fmt_prob(ep_rate), code, name])
                        else:
                            stats[(sec, diff)]['no_ep_data'] += 1
                            new_drops.append([prob_s, code, name])
                    enemies[enemy] = new_drops

        if applied_rows:
            report.append(f'## {diff}')
            report.append('')
            report.append('| Section | Ennemi | Item | Avant | Après |')
            report.append('|---|---|---|---|---|')
            for sec, enemy, name, old_p, new_p in sorted(applied_rows):
                report.append(
                    f'| {sec} | {enemy} | {name} | '
                    f'{fmt_prob(old_p)} | **{fmt_prob(new_p)}** |')
            report.append('')

    report.insert(3, '## Stats')
    insert_at = 4
    for sec in TARGETS:
        for diff in DIFFS:
            s = stats[(sec, diff)]
            if sum(s.values()) == 0:
                continue
            report.insert(
                insert_at,
                f'- **{sec}/{diff}** : EP appliqué sur {s["applied"]} drops, '
                f'{s["unchanged"]} déjà à la bonne valeur, '
                f'{s["no_ep_data"]} gardent le rate vanilla (pas de donnée EP)')
            insert_at += 1
    report.insert(insert_at, '')

    with open(JSON_PATH, 'w') as f:
        json.dump(data, f, indent=2)
    with open(OUT_REPORT, 'w') as f:
        f.write('\n'.join(report))

    print(f'Wrote {JSON_PATH} (updated rates)')
    print(f'Wrote {OUT_REPORT}')
    for sec in TARGETS:
        total_applied = sum(stats[(sec, d)]['applied'] for d in DIFFS)
        total_no_data = sum(stats[(sec, d)]['no_ep_data'] for d in DIFFS)
        print(f'  {sec}: {total_applied} rates EP appliqués, '
              f'{total_no_data} sans donnée EP (vanilla)')


if __name__ == '__main__':
    main()
