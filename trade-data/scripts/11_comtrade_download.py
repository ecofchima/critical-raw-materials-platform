"""Step 11. Download reported trade from UN Comtrade for the comparison with BACI.

One request asks for one reporter and year: total imports and exports (partner =
World) of every dataset code. Codes are "as reported", so the HS2012, HS2017 and
HS2022 codes that replaced a HS2007 code are requested too. The public preview
service needs no key, returns at most 500 rows and limits the request rate.
A full request is split in two until nothing is cut off.

Raw answers go to data/raw/comtrade (not committed: UN terms restrict republishing).
Run it again to continue after a stop. A full run takes 75 to 90 minutes.
"""
import json
import sys
import time

import duckdb

from comtrade_api import total_trade
from config import DERIVED, RAW
from hs_versions import comtrade_codes

STORE = RAW / 'comtrade'
STORE.mkdir(exist_ok=True)
# DR Congo and Zambia: the cobalt and copper route checked in step 13
EXTRA = [180, 894]


reporters = [r[0] for r in duckdb.sql(f"""with a as (select i c, v from '{DERIVED / 'flows_raw.parquet'}' union all select j, v from '{DERIVED / 'flows_raw.parquet'}')
    select c from a where c <> 490 group by c order by sum(v) desc limit 24""").fetchall()]  # 490 is not a reporter
reporters += [c for c in EXTRA if c not in reporters]
codes = comtrade_codes()
n_codes = dict(duckdb.sql(f"""with a as (select i c, hs, year, 'x' f, v from '{DERIVED / 'flows_raw.parquet'}' union all select j, hs, year, 'm', v from '{DERIVED / 'flows_raw.parquet'}')
    select c, count(distinct hs || f) from a where year = 2015 and v > 1 group by c""").fetchall())
stop = time.time() + float(sys.argv[1]) * 60 if len(sys.argv) > 1 else float('inf')
todo = [(r, y) for y in (2022, 2015, 2023, 2010, 2024, 2019, 2007, 2021, 2012, 2017, 2008, 2020, 2013, 2018, 2009, 2016, 2011, 2014) for r in reporters if not (STORE / f'{r}_{y}.json').exists()]
print(len(reporters), 'reporters,', len(codes), 'codes,', len(todo), 'requests to do', flush=True)
for n, (r, y) in enumerate(todo):
    if time.time() > stop:
        print(len(todo) - n, 'left')
        break
    rows = total_trade(r, y, codes, n_codes[r] > 500)  # large traders would go over 500 rows
    (STORE / f'{r}_{y}.json').write_text(json.dumps(rows))
