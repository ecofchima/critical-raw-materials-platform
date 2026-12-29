"""Step 19. Download what importers reported to UN Comtrade, by partner, for the second version of the dataset.

Needs a free UN Comtrade key, see comtrade_api.keyed.
Each request covers one year and a group of countries, packed by expected size, and is split when an answer is full.
Raw answers go to data/raw/comtrade_imports (not committed: UN terms restrict republishing).
Run it again to continue after a stop or after the daily limit.
"""
import csv
import gzip
import json

import duckdb


from comtrade_api import keyed
from config import DERIVED, RAW
from hs_versions import comtrade_codes

STORE = RAW / 'comtrade_imports'
STORE.mkdir(exist_ok=True)
URL = ('https://comtradeapi.un.org/data/v1/get/C/A/HS?reporterCode={}&period={}&cmdCode={}'
       '&flowCode=M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=100000')
KEEP = ('reporterCode', 'partnerCode', 'classificationCode', 'cmdCode', 'primaryValue', 'netWgt', 'isNetWgtEstimated')
LIMIT = 60000  # expected rows in one request, from the number of flows in BACI. Leaves room below 100,000.
codes = comtrade_codes()
calls = 0


def get(reps, year, part):
    global calls
    calls += 1
    return keyed(URL.format(','.join(map(str, reps)), year, ','.join(part)))


def ask(reps, year, part):
    rows = get(reps, year, part)
    if len(rows) < 100000:
        return rows
    if len(reps) > 1:
        h = len(reps) // 2
        return ask(reps[:h], year, part) + ask(reps[h:], year, part)
    h = len(part) // 2
    return ask(reps, year, part[:h]) + ask(reps, year, part[h:])




def save(out, rows):
    part = out.with_suffix('.part')
    with gzip.open(part, 'wt', newline='') as f:
        w = csv.writer(f)
        w.writerow(KEEP)
        w.writerows([r[c] for c in KEEP] for r in rows if r['partnerCode'] != 0)
    part.rename(out)


flows = {(y, c): n for y, c, n in duckdb.sql(f"select year, j, count(*) from '{DERIVED / 'flows_raw.parquet'}' group by 1, 2").fetchall()}
seen = json.loads((RAW / 'comtrade_availability.json').read_text())
for year in range(2024, 2006, -1):
    reps = sorted(r[0] for r in seen[str(year)])
    if not (STORE / f'{year}_done').exists():
        packs, size = [[]], 0
        for r in reps:
            n = 25000 if r == 97 else 1.2 * flows.get((year, r), 0) + 300  # 97 is the European Union
            if packs[-1] and size + n > LIMIT:
                packs.append([])
                size = 0
            packs[-1].append(r)
            size += n
        for k, pack in enumerate(packs):
            out = STORE / f'{year}_{k:02d}.csv.gz'
            if not out.exists():
                save(out, ask(pack, year, codes))
        (STORE / f'{year}_done').touch()
    # the two codes added by this study that are not in the main list. They keep the same number in every HS version.
    for k in range(0, len(reps), 60):
        out = STORE / f'{year}_study{k // 60}.csv.gz'
        if not out.exists():
            save(out, ask(reps[k:k + 60], year, ['850511', '853400']))
    print(year, len(reps), 'countries;', calls, 'requests so far', flush=True)
