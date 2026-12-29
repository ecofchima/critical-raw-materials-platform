"""Step 15. Which countries report which years, and a preliminary extension after the last BACI year.

1. outputs/reporting_by_country_year.csv: did the country report annual trade to UN
   Comtrade in that year? If not, BACI knows its trade only from its partners. The same
   holds for "released after BACI": reported now, but after CEPII built this release.
2. outputs/recent_months_reported.csv: months of 2026 already reported.
3. outputs/recent_missing_countries.csv: countries without 2025 data and their weight in 2024.
4. data/raw/comtrade_2025: total imports and exports of the dataset codes in 2025, as
   reported. It is a separate, preliminary series. It is not reconciled like BACI and must
   not be joined to it.
"""
import csv
import json

import duckdb

from comtrade_api import available, total_trade
from config import DERIVED, OUT, RAW
from hs_versions import comtrade_codes

LAST = 2025
STORE = RAW / f'comtrade_{LAST}'
STORE.mkdir(exist_ok=True)
CACHE = RAW / 'comtrade_availability.json'


def keep(rows):
    return [[r['reporterCode'], r['reporterDesc'], r['reporterISO'], r['firstReleased'][:10]] for r in rows]


if not CACHE.exists():
    a = {str(y): keep(available(y)) for y in range(2007, LAST + 2)}
    a |= {str(m): keep(available(m, 'M')) for m in range(202601, 202613)}
    CACHE.write_text(json.dumps(a))
seen = json.loads(CACHE.read_text())
years = {int(k): {r[0] for r in v} for k, v in seen.items() if len(k) == 4}
CUT = '2026-01-22'  # last update of BACI V202601. Later releases are not in it.
con = duckdb.connect()
late = {(r[0], int(k)) for k, v in seen.items() if len(k) == 4 for r in v if r[3] > CUT and int(k) < LAST}
flows = f"'{DERIVED / 'flows_raw.parquet'}'"
# A release date can be reset when a country's file is replaced. If BACI holds trade between a "late" country and
# countries that never reported that year, the late country must be the source, so it was in BACI after all.
con.execute('create table late (c int, year int)')
con.executemany('insert into late values (?, ?)', sorted(late))
con.execute('create table told (c int, year int)')
con.executemany('insert into told values (?, ?)', [(c, y) for y, v in years.items() if y < LAST for c in v])
for c, y, n in con.execute(f"""select l.c, l.year, count(*) from late l join {flows} f on f.year = l.year and (f.i = l.c or f.j = l.c)
        left join told t on t.year = f.year and t.c = case when f.i = l.c then f.j else f.i end where t.c is null group by 1, 2""").fetchall():
    if n >= 3:
        late.discard((c, y))
with open(DERIVED / 'reporters_in_baci.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['code', 'year']] + sorted((c, y) for y, v in years.items() if y < LAST for c in v if (c, y) not in late))
ctry = {int(c): (n, i) for c, n, i in con.execute("select country_code, country_name, country_iso3 from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')]).fetchall()}
val = con.execute(f"select c, sum(v) / 1e6 from (select i c, v from {flows} where year = 2024 union all select j, v from {flows} where year = 2024) group by 1").fetchall()
total = sum(v for _, v in val)
print('released after BACI:', sorted((y, ctry[c][1]) for c, y in late if c in ctry))
active = {(c, y) for c, y in con.execute(f'select distinct i, year from {flows} union select distinct j, year from {flows}').fetchall()}


def save(name, head, rows):
    with open(OUT / name, 'w', newline='') as f:
        csv.writer(f).writerows([head] + rows)


codes = sorted({c for c, _ in active})
save('reporting_by_country_year.csv', ['code', 'country', 'iso3'] + list(range(2007, LAST + 1)),
     [[c, *ctry[c]] + ['released after BACI' if (c, y) in late else 'reported' if c in years[y] else ('partners only' if (c, y) in active else ('not reported' if y == LAST else 'no trade in dataset')) for y in range(2007, LAST + 1)] for c in codes])
missing = sorted(((ctry[c][0], ctry[c][1], round(v, 2), round(100 * v / total, 2)) for c, v in val if c not in years[LAST]), key=lambda r: -r[2])
save('recent_missing_countries.csv', ['country', 'iso3', 'trade_2024_bn', 'pct_of_dataset_trade_2024'], missing)
save('recent_months_reported.csv', ['month', 'countries', 'pct_of_dataset_trade_2024'],
     [[k, len(v), round(100 * sum(x for c, x in val if c in {r[0] for r in v}) / total, 1)] for k, v in seen.items() if len(k) == 6])
for y in years:
    print(y, len(years[y]), 'countries,', round(100 * sum(x for c, x in val if c in years[y]) / total, 1), '% of 2024 trade')
print(open(OUT / 'recent_months_reported.csv').read())
print('missing in', LAST, ':', len(missing), missing[:14])
size = dict(val)
todo = [r for r in sorted(years[LAST], key=lambda c: -size.get(c, 0)) if not (STORE / f'{r}.json').exists()]
print(len(todo), 'countries to download', flush=True)
for r in todo:
    (STORE / f'{r}.json').write_text(json.dumps(total_trade(r, LAST, comtrade_codes(), size.get(r, 0) > total * 0.004)))
