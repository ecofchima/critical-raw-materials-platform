"""Step 22. Check the candidates of step 13 with both countries' own reports. Needs the UN Comtrade key.

A double count is confirmed when BACI holds both codes on the route, the exporter reports the cargo only
under the first code, and the importer only under the second. Results: outputs/double_count_checks.csv.
"""
import csv

import duckdb

from comtrade_api import keyed
from config import DERIVED, OUT, ROOT

URL = 'https://comtradeapi.un.org/data/v1/get/C/A/HS?reporterCode={}&partnerCode={}&period={}&cmdCode={}&flowCode={}&partner2Code=0&customsCode=C00&motCode=0'
con = duckdb.connect()
code = {r['country_name']: r['country_code'] for r in csv.DictReader(open(DERIVED / 'countries.csv', encoding='utf8'))}


def ask(rep, par, year, codes, flow):
    rows = keyed(URL.format(rep, par, year, ','.join(codes), flow))
    return {r['cmdCode']: (r['primaryValue'] / 1e6, (r['netWgt'] or 0) / 1000) for r in rows}


out = []
for r in csv.DictReader(open(OUT / 'same_cargo_candidates.csv', encoding='utf8')):
    a, b, year, e, m = r['hs_only_in_baci'], r['hs_importer_reports'], r['year'], code[r['exporter']], code[r['importer']]
    x, i = ask(e, m, year, [a, b], 'X'), ask(m, e, year, [a, b], 'M')
    baci = dict(con.execute(f"select hs2007, round(value_kusd / 1e3, 1) from '{ROOT / 'data' / 'final' / 'flows.parquet'}' where year = {year} and exporter_code = {e} and importer_code = {m} and hs2007 in ('{a}', '{b}')").fetchall())
    xa, xb, ia, ib = (round(d.get(k, (0, 0))[0], 1) for d, k in ((x, a), (x, b), (i, a), (i, b)))
    if not x:
        verdict = 'exporter has no report of either code'
    elif xa > 0 and xb < 0.1 * xa and ia < 0.05 * xa and ib > 0:
        verdict = 'double count: exporter reports only the first code, importer only the second'
    elif xb >= 0.1 * xa and xa > 0:
        verdict = 'exporter reports both codes, so at least part is separate cargo'
    else:
        verdict = 'not clear'
    out.append([year, r['exporter'], r['importer'], a, b, baci.get(a, 0), baci.get(b, 0), xa, xb, ia, ib, verdict])
with open(OUT / 'double_count_checks.csv', 'w', newline='', encoding='utf8') as f:
    csv.writer(f).writerows([['year', 'exporter', 'importer', 'first_code', 'second_code', 'baci_first_musd', 'baci_second_musd', 'exporter_reports_first', 'exporter_reports_second', 'importer_reports_first', 'importer_reports_second', 'verdict']] + out)
for r in out:
    print(*r, sep=' | ')
