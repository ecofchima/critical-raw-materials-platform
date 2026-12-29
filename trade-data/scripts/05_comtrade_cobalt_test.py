"""Step 5. First BACI against UN Comtrade test: cobalt, DR Congo to China, 2020-2024.

Uses the public preview service, which needs no key. Comtrade is revised over
time, so the raw answers are saved in outputs/ with the date they were read.
"""
import csv
import datetime
import json
import time
import urllib.request

from config import DERIVED, OUT

URL = ('https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={}&period={}&cmdCode=282200,810520'
       '&flowCode={}&partnerCode={}&partner2Code=0&customsCode=C00&motCode=0')


def get(url):
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(url, timeout=30))['data']
        except Exception as e:
            err = e
            time.sleep(4)
    raise err


today = datetime.date.today().isoformat()
rows = {}
for rep, flow, par, name in ((156, 'M', 180, 'China imports'), (180, 'X', 156, 'DR Congo exports')):
    for y in range(2020, 2025):
        for hs in ('282200', '810520'):
            rows[y, name, hs] = [y, name, hs, 0, 0, today]
        for r in get(URL.format(rep, y, flow, par)):
            rows[y, name, r['cmdCode']] = [y, name, r['cmdCode'], round((r['primaryValue'] or 0) / 1e9, 4), round((r['netWgt'] or 0) / 1e3, 1), today]
        time.sleep(1.2)
for y in range(2020, 2025):
    for hs in ('282200', '810520'):
        rows[y, 'BACI', hs] = [y, 'BACI', hs, 0, 0, 'V202601']
for r in csv.DictReader(open(DERIVED / 'baci_cobalt_drc_china.csv')):
    if int(r['year']) >= 2020:
        q = r['quantity_t']
        rows[int(r['year']), 'BACI', r['hs']][3:5] = [round(float(r['value_kusd']) / 1e6, 4), round(float(q), 1) if q != 'None' else '']
with open(OUT / 'comtrade_cobalt_test.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['year', 'source', 'hs', 'value_bn', 'quantity_t', 'read_on']] + [rows[k] for k in sorted(rows)])
print(len(rows), 'rows')
