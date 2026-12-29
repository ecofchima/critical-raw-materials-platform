"""Step 10. Check the extracted flows and list what looks wrong. Nothing is corrected here.

outputs/quality_summary.csv      one line per check
outputs/quality_code_years.csv   code totals that jump up or drop for one year, with the largest flow behind it
outputs/quality_quantities.csv   flows with an unusual price per tonne that weigh on the totals
data/derived/quantity_flags.parquet  the flag of every flow with a missing or unusual quantity

The rule for prices is in quantity_flags.py.
"""
import csv

import duckdb

from config import DERIVED, OUT
from quantity_flags import flag_quantities

con = duckdb.connect()
con.execute(f"create table f as select * from '{DERIVED / 'flows_raw.parquet'}'")
con.execute("create table c as select country_code::int code, country_name as name, country_iso3 iso3 from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')])
con.execute(f"create table t as select k as hs, yr as year, v as total from read_csv('{DERIVED / 'baci_hs6_totals.csv'}', header=true, types={{'k': 'VARCHAR'}})")
one = lambda q: con.execute(q).fetchone()[0]
rows = [
    ('rows', one('select count(*) from f')),
    ('distinct codes', one('select count(distinct hs) from f')),
    ('repeated year, exporter, importer and code', one('select count(*) from (select 1 from f group by year, i, j, hs having count(*) > 1)')),
    ('zero, negative or missing values', one('select count(*) from f where v is null or v <= 0')),
    ('flows from a country to itself', one('select count(*) from f where i = j')),
    ('country codes without a name', one('select count(*) from (select i x from f union select j from f) where x not in (select code from c)')),
    ('ISO3 codes used by two country codes in the same year', one('select count(*) from (select 1 from (select distinct year, i x from f union select distinct year, j from f) a join c on c.code = a.x group by year, iso3 having count(*) > 1)')),
    ('largest gap between code totals and step 3, thousand USD', round(one('select max(abs(a.v - t.total)) from (select hs, year, sum(v) v from f group by 1, 2) a join t using (hs, year)'), 2)),
    ('flows without a quantity, % of rows', round(one('select 100 * avg((q is null)::int) from f'), 2)),
    ('flows without a quantity, % of value', round(one('select 100 * sum(case when q is null then v else 0 end) / sum(v) from f'), 2)),
]
flag_quantities(con, DERIVED / 'quantity_flags.parquet')
con.execute(f"create table g as select g.*, v, q from '{DERIVED / 'quantity_flags.parquet'}' g join f using (year, i, j, hs)")
for flag, n, share in con.execute("select flag, count(*), round(100 * sum(v) / (select sum(v) from f), 2) from g where flag <> 'missing' group by 1 order by 1").fetchall():
    rows += [(f'flows flagged "{flag}"', n), (f'flows flagged "{flag}", % of value', share)]
rows += [(f'code-years where one flow priced far too low is over half of all tonnes, flagged "{flag}"', n) for flag, n in
         con.execute("select flag, count(distinct (hs, year)) from g where ratio < 0.05 and share_t > 0.5 group by 1 order by 1").fetchall()]
write = lambda name, head, data: csv.writer(open(OUT / name, 'w', newline='')).writerows([head] + data)
write('quality_summary.csv', ['check', 'result'], rows)

jump = con.execute("""with a as (select hs, year, sum(v) v from f group by 1, 2),
    b as (select *, lag(v) over (partition by hs order by year) p, lead(v) over (partition by hs order by year) x from a),
    m as (select hs, year, i, j, v mv, row_number() over (partition by hs, year order by v desc) n from f)
    select b.hs, b.year, case when b.v > greatest(p, x) then 'jump' else 'drop' end, round(p / 1e6, 3), round(b.v / 1e6, 3), round(x / 1e6, 3), e.name, d.name, round(mv / b.v, 2)
    from b join m on m.hs = b.hs and m.year = b.year and n = 1 join c e on e.code = i join c d on d.code = j
    where p is not null and x is not null and b.year not in (2008, 2009) and greatest(p, b.v, x) > 1e5 and (b.v > 2 * greatest(p, x) or b.v < 0.5 * least(p, x)) order by greatest(p, b.v, x) desc""").fetchall()
write('quality_code_years.csv', ['hs2007', 'year', 'kind', 'value_before_bn', 'value_bn', 'value_after_bn', 'largest_exporter', 'largest_importer', 'share_of_largest_flow'], jump)
qty = con.execute("""select hs, year, e.name, d.name, flag, round(v / 1e3, 3), round(q), price, usual_price, round(share_t, 3)
    from g join c e on e.code = i join c d on d.code = j where flag <> 'missing' and (ratio < 0.05 and share_t > 0.1 or v > 1e5) order by hs, year, v desc""").fetchall()
write('quality_quantities.csv', ['hs2007', 'year', 'exporter', 'importer', 'flag', 'value_musd', 'tonnes', 'price_usd_per_tonne', 'usual_price', 'share_of_tonnes'], qty)
for r in rows:
    print(*r, sep=': ')
print(len(jump), 'one-year jumps or drops;', len(qty), 'quantity rows to check')
for r in jump[:25]:
    print(*r)
