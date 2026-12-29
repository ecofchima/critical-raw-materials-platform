"""Step 12. Compare BACI with the trade each country reported to UN Comtrade.

For every downloaded reporter and year: total imports and exports by HS2007 code.
Reported HS2012, HS2017 and HS2022 codes are added up to HS2007 where the UN
tables allow an exact match (see hs_versions.groups). The rest is skipped.

BACI is built from Comtrade, so this checks its processing. Small differences are
expected: imports are reported with freight and insurance, BACI removes them and
reconciles the two sides, and Comtrade is revised after each BACI release.
"""
import collections
import csv
import json
import re

import duckdb

from config import DERIVED, OUT, RAW
from hs_versions import dataset_codes, groups

con = duckdb.connect()
flows = f"'{DERIVED / 'flows_raw.parquet'}'"
baci = {}
for side, col in (('imports', 'j'), ('exports', 'i')):
    for c, y, h, v in con.execute(f'select {col}, year, hs, sum(v) from {flows} group by 1, 2, 3').fetchall():
        baci[c, y, h, side] = v * 1000
baci_t = {(c, y, h): q or 0 for c, y, h, q in con.execute(f'select j, year, hs, sum(q) from {flows} group by 1, 2, 3').fetchall()}
name = {int(r[0]): r[1] for r in con.execute("select country_code, country_name from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')]).fetchall()}
comparable = {v: groups(v) for v in ('H0', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6')}
cells, both, empty, versions = [], [], [], collections.Counter()
for p in sorted((RAW / 'comtrade').glob('*.json')):
    rep, year = map(int, re.match(r'(\d+)_(\d+)', p.stem).groups())
    rows = json.loads(p.read_text())
    if not rows:
        empty.append((name[rep], year))
        continue
    val, ton = collections.defaultdict(float), collections.defaultdict(float)
    ver = collections.Counter(r['classificationCode'] for r in rows).most_common(1)[0][0]
    for r in rows:
        val[r['cmdCode'], r['flowCode']] += r['primaryValue'] or 0
        if r['flowCode'] == 'M':
            ton[r['cmdCode']] += (r['netWgt'] or 0) / 1000
    versions[ver] += 1
    sides = {r['flowCode'] for r in rows}
    for h, new in comparable[ver].items():
        for f, side in (('M', 'imports'), ('X', 'exports')):
            if f in sides:
                a, b = baci.get((rep, year, h, side), 0), sum(val.get((n, f), 0) for n in new)
                if a or b:
                    cells.append((rep, year, h, side, a, b))
                    if side == 'imports':
                        both.append((rep, year, h, a, b, baci_t.get((rep, year, h), 0), sum(ton.get(n, 0) for n in new)))
con.execute('create table x (rep int, year int, hs varchar, side varchar, b double, c double)')
import tempfile, os
fd, tmp = tempfile.mkstemp(suffix='.csv')
with os.fdopen(fd, 'w', newline='') as f:
    csv.writer(f).writerows(cells)
con.execute(f"insert into x select * from read_csv('{tmp}', header=false, columns={{'a':'int','b':'int','c':'varchar','d':'varchar','e':'double','f':'double'}})")
os.unlink(tmp)
STATS = """count(*), round(sum(b)/1e9, 1), round(sum(c)/1e9, 1), round(sum(b)/nullif(sum(c), 0), 3),
    round(100*sum(case when b between 0.8*c and 1.25*c then c else 0 end)/nullif(sum(c), 0), 1),
    round(sum(case when c = 0 then b else 0 end)/1e9, 2), round(sum(case when b = 0 then c else 0 end)/1e9, 2)"""
HEAD = ['cells', 'baci_bn', 'comtrade_bn', 'baci_over_comtrade', 'pct_of_value_within_25pct', 'only_in_baci_bn', 'only_in_comtrade_bn']


def save(file, head, query):
    rows = con.execute(query).fetchall()
    with open(OUT / file, 'w', newline='') as f:
        csv.writer(f).writerows([head] + rows)
    return rows


by_year = save('comtrade_by_year.csv', ['year', 'side'] + HEAD, f'select year, side, {STATS} from x group by 1, 2 order by 2 desc, 1')
save('comtrade_by_code.csv', ['hs2007', 'side'] + HEAD, f'select hs, side, {STATS} from x group by 1, 2 order by 1, 2')
con.execute('create table n (code int, name varchar)')
con.executemany('insert into n values (?, ?)', list(name.items()))
save('comtrade_by_country.csv', ['country', 'side'] + HEAD, f'select n.name, side, {STATS} from x join n on code = rep group by 1, 2 order by 1, 2')
big = save('comtrade_large_differences.csv', ['country', 'year', 'hs2007', 'side', 'baci_bn', 'kind'],
           """select n.name, year, hs, side, round(b/1e9, 3), case when c < 0.05*b then 'BACI has it, the country reports almost nothing'
           when b < 0.05*c then 'The country reports it, BACI has almost nothing' when b > c then 'BACI more than twice' else 'BACI less than half' end
           from x join n on code = rep where abs(b-c) > 1e8 and (b > 2*c or c > 2*b) order by abs(b-c) desc""")
print(len(cells), 'cells compared;', len(empty), 'reporter-years without data;', dict(versions))
for r in by_year:
    print(*r)
print(len(big), 'large differences')
for r in big[:40]:
    print(*r, sep=' | ')
with open(OUT / 'comtrade_no_data.csv', 'w', newline='') as f:
    csv.writer(f).writerows([('country', 'year')] + sorted(empty))

# imports as reported against BACI, in value and tonnes, by code and year for the same countries
agg = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for rep, year, h, a, b, qa, qb in both:
    t = agg[h, year]
    t[0] += a
    t[1] += b
    t[2] += 1
    if qa and qb:  # tonnes are compared only where both sources have them
        t[3] += qa
        t[4] += qb
        t[5] += 1
rows = [[h, y, t[2], round(t[0] / 1e6, 3), round(t[1] / 1e6, 3), round(t[0] / t[1], 3) if t[1] else '', t[5], round(t[3]), round(t[4]), round(t[3] / t[4], 3) if t[4] else ''] for (h, y), t in sorted(agg.items())]
with open(OUT / 'imports_baci_vs_reported.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['hs2007', 'year', 'countries', 'baci_musd', 'reported_musd', 'value_ratio', 'countries_with_tonnes', 'baci_tonnes', 'reported_tonnes', 'tonnes_ratio']] + rows)
for i, j, what in ((3, 5, 'value'), (8, 9, 'tonnes')):
    ok = [r for r in rows if r[j] != '']
    print(what, 'code-years:', len(ok), '; within 10%:', round(100 * sum(0.9 <= r[j] <= 1.1 for r in ok) / len(ok), 1), '; within 25%:', round(100 * sum(0.8 <= r[j] <= 1.25 for r in ok) / len(ok), 1), '; more than double or under half:', round(100 * sum(not 0.5 <= r[j] <= 2 for r in ok) / len(ok), 1))
