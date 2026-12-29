"""Step 13. Look for cargo that BACI may count twice, because the exporter and the importer use different codes.

Starts from imports of over 300 million dollars that BACI has and the importer
reports as almost zero. For the largest exporter behind each case, asks UN
Comtrade what the importer declared from that country under the other codes of
the same material. A case is listed when BACI holds both codes on the route and
the importer reports only the other one. Tonnes under the two codes must be within a factor of 0.5 to 1.5.
Cases are candidates. Only the ones in data/inputs/flow_adjustments.csv change the dataset.
"""
import collections
import csv
import json
import time
import urllib.error
import urllib.request

import duckdb

from config import DERIVED, OUT, RAW
from hs_versions import MAP

URL = ('https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={}&period={}&cmdCode={}&flowCode=M'
       '&partnerCode={}&partner2Code=0&customsCode=C00&motCode=0')
CACHE = RAW / 'comtrade_routes'
CACHE.mkdir(exist_ok=True)
con = duckdb.connect()
names = {r[1]: int(r[0]) for r in con.execute("select country_code, country_name from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')]).fetchall()}
back = {v: k for k, v in names.items()}
mats = collections.defaultdict(set)
codes = collections.defaultdict(set)
for r in csv.DictReader(open(MAP)):
    if not r['status'].startswith('Residual'):
        mats[r['hs2007']].add(r['material'])
        codes[r['material']].add(r['hs2007'])


def ask(rep, year, ks, par):
    f = CACHE / f'{rep}_{year}_{par}_{ks[0]}_{len(ks)}.json'
    if not f.exists():
        for _ in range(12):
            try:
                rows = json.load(urllib.request.urlopen(URL.format(rep, year, ','.join(ks), par), timeout=60))['data']
                break
            except urllib.error.HTTPError as e:
                time.sleep(int(e.headers.get('Retry-After') or 3) + 1)
        else:
            raise SystemExit('no answer')
        f.write_text(json.dumps(rows))
        time.sleep(1.5)
    return {r['cmdCode']: (r['primaryValue'] or 0, (r['netWgt'] or 0) / 1000) for r in json.loads(f.read_text())}


out = []
cases = [r for r in csv.DictReader(open(OUT / 'comtrade_large_differences.csv')) if r['side'] == 'imports' and r['kind'].startswith('BACI has it') and float(r['baci_bn']) >= 0.3]
for r in cases:
    rep, year, hs = names[r['country']], int(r['year']), r['hs2007']
    exp, v, q = con.execute(f"select i, v, q from '{DERIVED / 'flows_raw.parquet'}' where j = ? and year = ? and hs = ? order by v desc limit 1", [rep, year, hs]).fetchone()
    if v < 5e4:
        continue
    sib = sorted({c for m in mats[hs] for c in codes[m]})
    said = ask(rep, year, sib, exp)
    if said.get(hs, (0, 0))[0] > 0.05 * v * 1000:
        continue
    for c in sib:
        if c != hs and c in said and said[c][0] > 0.3 * v * 1000:
            b = con.execute(f"select v, q from '{DERIVED / 'flows_raw.parquet'}' where j = ? and i = ? and year = ? and hs = ?", [rep, exp, year, c]).fetchone()
            if b and b[0] > 0.3 * v:
                ratio = round(q / said[c][1], 2) if q and said[c][1] else ''
                if ratio == '' or not 0.5 <= ratio <= 1.5:
                    continue
                out.append([year, back[exp], r['country'], hs, round(v / 1e6, 3), c, round(b[0] / 1e6, 3), ratio])
out.sort(key=lambda r: -r[4])
with open(OUT / 'same_cargo_candidates.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['year', 'exporter', 'importer', 'hs_only_in_baci', 'value_bn', 'hs_importer_reports', 'baci_value_of_that_code_bn', 'tonnes_ratio']] + out)
print(len(cases), 'cases,', len(out), 'candidates')
for r in out[:40]:
    print(*r)
