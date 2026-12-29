"""Step 17. Preliminary 2025 series: imports and exports each country reported, by HS2007 code.

Values are as reported to UN Comtrade: not reconciled, imports include freight and
insurance, and countries are missing (outputs/recent_missing_countries.csv). Do not
join this to the BACI series. Codes that HS2022 merged with other goods are left out.
Compares 2025 with 2024 only for countries that reported both, from the same source.

data/final/preliminary_2025.csv is not committed (UN terms restrict republishing).
"""
import collections
import csv
import json

import duckdb

from config import DERIVED, OUT, RAW, ROOT
from hs_versions import dataset_codes, groups

con = duckdb.connect()
ctry = {int(c): (n, i) for c, n, i in con.execute("select country_code, country_name, country_iso3 from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')]).fetchall()}
comparable = {v: groups(v) for v in ('H0', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6')}


def read(path):
    rows = json.loads(path.read_text())
    if not rows:
        return None, {}
    ver = collections.Counter(r['classificationCode'] for r in rows).most_common(1)[0][0]
    val = collections.defaultdict(float)
    for r in rows:
        val[r['cmdCode'], r['flowCode']] += r['primaryValue'] or 0
    return ver, {(h, f): sum(val.get((n, f), 0) for n in new) for h, new in comparable[ver].items() for f in 'MX'}


out, versions, now, before, both = [], collections.Counter(), collections.Counter(), collections.Counter(), 0
for p in sorted((RAW / 'comtrade_2025').glob('*.json')):
    c = int(p.stem)
    ver, v = read(p)
    if not v:
        continue
    versions[ver] += 1
    out += [[2025, *ctry.get(c, (p.stem, '')), h, 'imports' if f == 'M' else 'exports', round(x / 1000, 3), ver] for (h, f), x in sorted(v.items()) if x]
    old = RAW / 'comtrade' / f'{c}_2024.json'
    if old.exists():
        ver0, w = read(old)
        keys = set(v) & set(w)
        if keys:
            both += 1
        for k in keys:
            now[k] += v[k]
            before[k] += w[k]
with open(ROOT / 'data' / 'final' / 'preliminary_2025.csv', 'w', newline='', encoding='utf8') as f:
    csv.writer(f).writerows([['year', 'country', 'iso3', 'hs2007', 'side', 'reported_value_kusd', 'hs_version_reported']] + out)
with open(OUT / 'preliminary_2025_change.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['hs2007', 'side', 'countries_reporting_both_years', 'change_pct_2024_to_2025']] +
                            [[h, 'imports' if s == 'M' else 'exports', both, round(100 * (now[h, s] / before[h, s] - 1), 1) if before[h, s] else ''] for h, s in sorted(now)])
print(len(out), 'values from', sum(versions.values()), 'countries', dict(versions), '; codes left out:', sorted(set(dataset_codes()) - {r[3] for r in out}))
for s in 'MX':
    b, n = sum(x for (h, f), x in before.items() if f == s), sum(x for (h, f), x in now.items() if f == s)
    print(s, both, 'countries in both years:', round(b / 1e9, 1), '->', round(n / 1e9, 1), 'bn USD')
