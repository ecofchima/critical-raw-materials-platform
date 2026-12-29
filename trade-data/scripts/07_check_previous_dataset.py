"""Step 7 (optional). Compare the earlier crm_dataset.csv with BACI HS07 V202601.

Usage: python scripts/07_check_previous_dataset.py path/to/crm_dataset.csv
Shows what changes when 2023 and 2024 come from HS2022 files (see docs/DECISIONS.md, D1).
"""
import csv
import sys

import duckdb

from config import DERIVED, OUT

con = duckdb.connect()
con.execute("create table d as select year, lpad(product, 6, '0') k, crm_gp, value v from read_csv(?, header=true, nullstr='NA', types={'product':'VARCHAR','value':'DOUBLE','quantity':'DOUBLE'})", [sys.argv[1]])
con.execute("create table o as select year, k, sum(v) / count(distinct crm_gp) v from d group by 1, 2")  # a shared code repeats once per material
con.execute("create table n as select yr as year, k, v from read_csv(?, header=true, types={'k':'VARCHAR'})", [str(DERIVED / 'baci_hs6_totals.csv')])
rows = con.execute("""select o.year, o.k, round(o.v/1e6, 4), round(n.v/1e6, 4), round(o.v/n.v, 3)
    from o left join n using (year, k) order by o.k, o.year""").fetchall()
with open(OUT / 'previous_dataset_check.csv', 'w', newline='') as f:
    csv.writer(f).writerows([('year', 'hs6', 'previous_bn', 'baci_hs07_v202601_bn', 'ratio')] + rows)
print('year, codes, codes missing in HS2007, codes more than 10% apart')
for r in con.execute("select o.year, count(*), sum((n.v is null)::int), sum((abs(o.v/n.v-1)>0.1)::int) from o left join n using (year,k) group by 1 order by 1").fetchall():
    print(*r, sep=', ')
print('Largest differences, USD billion')
for r in con.execute("select o.year, o.k, round(o.v/1e6,2), round(n.v/1e6,2) from o join n using (year,k) order by abs(o.v-n.v) desc limit 12").fetchall():
    print(*r, sep=', ')
