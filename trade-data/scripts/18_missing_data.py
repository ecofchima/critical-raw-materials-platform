"""Step 18. List where the dataset rests on one side only, because a country did not report.

outputs/missing_data_points.csv   one row per country and year: size, share of world trade in the dataset,
                                  and the codes most affected
docs/MISSING_DATA.md keeps the notes. Nothing is estimated or filled in here.
"""
import csv

import duckdb

from config import INPUTS, OUT, ROOT

con = duckdb.connect()
con.execute(f"create table f as select * from '{ROOT / 'data' / 'final' / 'flows.parquet'}' where countries_reporting in ('importer only', 'exporter only')")
con.execute(f"create table t as select year, hs2007, sum(value_kusd) v from '{ROOT / 'data' / 'final' / 'flows.parquet'}' group by 1, 2")
con.execute(f"create table d as select hs2007, description, materials_all from read_csv('{ROOT / 'data' / 'final' / 'codes.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
con.execute(f"create table n as select iso3, any_value(name) as name from read_csv('{ROOT / 'data' / 'final' / 'countries.csv'}', header=true) group by 1")
con.execute("""create table g as select year, case when countries_reporting = 'importer only' then exporter_iso3 else importer_iso3 end as iso3,
    countries_reporting = 'importer only' as sells, hs2007, value_kusd from f""")
reason = {r['iso3']: r for r in csv.DictReader(open(INPUTS / 'reporting_reasons.csv'))}
rows = con.execute("""with c as (select iso3, year, hs2007, sum(value_kusd) v, sum(case when sells then value_kusd else 0 end) x from g group by 1, 2, 3),
    s as (select c.*, 100 * c.v / t.v as pct, row_number() over (partition by iso3, c.year order by c.v desc) k from c join t on t.year = c.year and t.hs2007 = c.hs2007)
    select s.iso3, n.name, s.year, round(sum(v) / 1e6, 3) bn, round(sum(x) / 1e6, 3), round(100 * sum(v) / (select sum(v) from t where t.year = s.year), 2),
    string_agg(case when k <= 5 then hs2007 || ' ' || materials_all || ' ' || round(v / 1e3)::int || ' musd (' || round(pct)::int || '% of world trade in the code)' end, ' | ' order by k),
    string_agg(case when pct >= 25 and v >= 1e4 then hs2007 || ' ' || materials_all || ' (' || round(pct)::int || '%, ' || round(v / 1e3)::int || ' musd)' end, ' | ' order by pct desc)
    from s join n using (iso3) join d using (hs2007) group by 1, 2, 3 having sum(v) > 1e5 order by bn desc""").fetchall()
with open(OUT / 'missing_data_points.csv', 'w', newline='', encoding='utf8') as h:
    csv.writer(h).writerows([['iso3', 'country', 'year', 'trade_known_from_partners_bn', 'of_which_exports_bn', 'pct_of_dataset_that_year', 'codes_most_affected', 'codes_where_it_is_over_a_quarter_of_world_trade', 'evidence_for_reason', 'reason']] +
                            [[*r, reason.get(r[0], {}).get('evidence', 'not researched'), reason.get(r[0], {}).get('reason', '')] for r in rows])
print(len(rows), 'country-years over 0.1 bn USD')
for r in rows[:22]:
    print(*r[:6], sep=' | ')
for c in ('VNM', 'RUS', 'MNG', 'ARE'):
    print(*[r[7] for r in rows if r[0] == c][:1])
