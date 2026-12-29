"""Step 9. Extract every flow of the dataset codes from BACI HS07 V202601.

One row per year, exporter, importer and HS2007 code. Nothing is changed:
values in thousand USD, quantities in metric tons, missing quantities stay empty.
"""
import csv
import subprocess
from concurrent.futures import ThreadPoolExecutor

import duckdb

from config import DERIVED, RAW
from hs_versions import dataset_codes

codes = ','.join(f"'{c}'" for c in dataset_codes())


def one(year):
    name = f'BACI_HS07_Y{year}_V202601.csv'
    subprocess.run(['unzip', '-qo', str(RAW / 'BACI_HS07_V202601.zip'), name, '-d', str(RAW)], check=True)
    con = duckdb.connect()
    con.execute('set threads=1')
    con.execute(f"""copy (select t::int as year, i::int as i, j::int as j, lpad(trim(k), 6, '0') as hs, v::double as v, try_cast(trim(q) as double) as q
        from read_csv('{RAW / name}', header=true, types={{'k': 'VARCHAR', 'q': 'VARCHAR'}}) where lpad(trim(k), 6, '0') in ({codes}))
        to '{DERIVED / f'part_{year}.parquet'}' (format parquet)""")
    con.close()
    (RAW / name).unlink()


with ThreadPoolExecutor(4) as pool:
    list(pool.map(one, range(2007, 2025)))
con = duckdb.connect()
con.execute(f"copy (select * from '{DERIVED}/part_*.parquet' order by year, hs, i, j) to '{DERIVED / 'flows_raw.parquet'}' (format parquet, compression zstd)")
for p in DERIVED.glob('part_*.parquet'):
    p.unlink()
print(con.execute(f"select count(*), count(distinct hs), round(sum(v)/1e9, 2) from '{DERIVED / 'flows_raw.parquet'}'").fetchone(), '= rows, codes, trillion USD')

# Country names with accents are encoded twice in the CEPII file. Write a clean copy for the later steps.
with open(RAW / 'country_codes_V202601.csv', encoding='utf8', newline='') as f, open(DERIVED / 'countries.csv', 'w', encoding='utf8', newline='') as g:
    w = csv.writer(g)
    for r in csv.reader(f):
        w.writerow([x.encode('latin1').decode('utf8') if 'Ã' in x or 'Â' in x else x for x in r])
