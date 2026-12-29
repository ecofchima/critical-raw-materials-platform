"""Step 2. Read the earlier mapping from the thesis appendix and check it.

Checks: counts, HS2007 validity, HS2022 survival, and the R pipeline code lists.
Optional: if data/raw/oecd_note.pdf exists (OECD Inventory methodological
note of 20 April 2026, downloaded by hand), every pair is also checked against its Annex 2.
"""
import collections
import csv
import json
import re
import subprocess

from bs4 import BeautifulSoup

from config import DERIVED, INPUTS, OUT, RAW

for page, target in (('previous_mapping.html', 'previous_mapping.csv'), ('previous_lists.html', 'previous_lists.csv')):
    table = BeautifulSoup(open(RAW / page, encoding='utf8'), 'html.parser').find('table')
    rows = [[c.get_text(' ', strip=True) for c in tr.find_all(['td', 'th'])] for tr in table.find_all('tr')]
    with open(DERIVED / target, 'w', newline='') as f:
        csv.writer(f).writerows(rows)

hs = {v: {x['id'] for x in json.load(open(RAW / f'hs{v}.json', encoding='utf-8-sig'))['results']} for v in (2007, 2022)}
prev, checks = {}, []
for r in csv.DictReader(open(DERIVED / 'previous_mapping.csv')):
    codes = [c.strip() for c in r['HSCodes'].split(',')]
    assert len(codes) == int(r['Count']) == len(set(codes)), r['crm_gp']
    prev[r['crm_gp']] = set(codes)
unique = set().union(*prev.values())
pairs = sum(map(len, prev.values()))
times = collections.Counter(c for s in prev.values() for c in s)
checks += [('groups in the earlier mapping', len(prev)), ('material and code pairs', pairs), ('distinct codes', len(unique)),
           ('codes under more than one material', sum(n > 1 for n in times.values())),
           ('codes not valid in HS2007', len(unique - hs[2007])),
           ('codes that no longer exist in HS2022', len(unique - hs[2022]))]

names = {'Graphite': 'Natural graphite', 'Platinum metal group': 'PMG (Platinum Metal Group)', 'Rare earths': 'Rare-earth elements'}
op = collections.defaultdict(set)
for r in csv.DictReader(open(INPUTS / 'codes_2007_2022.csv')):
    op[r['crm_gp']].add(r['product'])
checks += [('pairs in codes_2007_2022.csv', sum(map(len, op.values()))),
           ('groups there that differ from the appendix', sum(op[g] != prev.get(names.get(g, g)) for g in op))]
late = [r['product'] for r in csv.DictReader(open(INPUTS / 'codes_2023_2024.csv'))]
checks += [('pairs in codes_2023_2024.csv', len(late)), ('codes there not valid in HS2022', len(set(late) - hs[2022]))]

note = RAW / 'oecd_note.pdf'
if note.exists():
    text = subprocess.run(['pdftotext', '-layout', str(note), '-'], capture_output=True, text=True, check=True).stdout
    text = text[text.rindex('Annex 2. HS2007 code and product name used'):]
    annex = set()
    for line in text.split('\n'):
        for m in re.finditer(r'(?<!\S)(\d{6})(?!\S)', line):
            annex.add((re.split(r'\s{2,}', line[:m.start()].rstrip())[-1].strip(), m.group(1)))
    key = lambda s: re.sub(r'[^a-z]', '', s.lower())[:9]
    known = {(key(g), c) for g, c in annex}
    missing = [(g, c) for g, s in prev.items() for c in s if (key(g.replace('Natural graphite', 'Graphite')), c) not in known]
    checks.append(('pairs not found in OECD Annex 2', len(missing)))
else:
    checks.append(('pairs not found in OECD Annex 2', 'not checked, file missing'))
with open(OUT / 'previous_mapping_checks.csv', 'w', newline='') as f:
    csv.writer(f).writerows([('check', 'result')] + checks)
for c in checks:
    print(*c, sep=': ')
