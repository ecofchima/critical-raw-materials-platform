"""Step 3. World trade by HS2007 code and year from BACI HS07 V202601.

Values in thousand USD, quantities in metric tons, as in BACI. "qna" counts
flows without a quantity. Also saves the DR Congo to China cobalt flows for step 5.
Each year is unpacked, read and deleted, four at a time (about 1.5 GB of free disk).
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor

import duckdb

from config import DERIVED, RAW

ZIP = RAW / 'BACI_HS07_V202601.zip'
subprocess.run(['unzip', '-qo', str(ZIP), 'product_codes_HS07_V202601.csv', 'country_codes_V202601.csv', '-d', str(RAW)], check=True)


def one(year):
    name = f'BACI_HS07_Y{year}_V202601.csv'
    subprocess.run(['unzip', '-qo', str(ZIP), name, '-d', str(RAW)], check=True)
    con = duckdb.connect()
    con.execute('set threads=1')
    con.execute(f"""create view b as select i, j, lpad(trim(k), 6, '0') k, v, try_cast(trim(q) as double) q
        from read_csv('{RAW / name}', header=true, types={{'k': 'VARCHAR', 'q': 'VARCHAR'}})""")
    tot = con.execute('select k, count(*), sum(v), sum(q), count(*) - count(q) from b group by k order by k').fetchall()
    cob = con.execute("select k, v, q from b where i=180 and j=156 and k in ('282200','810520') order by k").fetchall()
    con.close()
    (RAW / name).unlink()
    return year, tot, cob


with ThreadPoolExecutor(4) as pool:
    res = list(pool.map(one, range(2007, 2025)))
with open(DERIVED / 'baci_hs6_totals.csv', 'w') as f:
    f.write('yr,k,n,v,q,qna\n')
    for y, tot, _ in res:
        for k, n, v, q, m in tot:
            f.write(f'{y},{k},{n},{v:.3f},{q or 0:.3f},{m}\n')
with open(DERIVED / 'baci_cobalt_drc_china.csv', 'w') as f:
    f.write('year,hs,value_kusd,quantity_t\n')
    for y, _, cob in res:
        for k, v, q in cob:
            f.write(f'{y},{k},{v},{q}\n')
for y, tot, _ in res:
    print(y, len(tot), 'codes', round(sum(t[2] for t in tot) / 1e9, 2), 'trillion USD')
