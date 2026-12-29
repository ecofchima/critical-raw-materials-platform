"""Step 16. Codes added by this study for later production stages: definition and coverage by country and year.

380110 artificial graphite, 850511 permanent magnets of metal, 853400 printed circuits.
No official critical materials list names these codes, so they stay in their own file,
data/final/study_codes_flows.csv.gz.

A country-year is "reported" when the country itself reported to UN Comtrade that year,
"partners only" when it did not, or reported after this BACI release, so BACI knows its trade only from partners, and "no trade" when BACI
has no flow of the code. "No trade" is not proof of zero trade when the country did not report.
"""
import csv
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import duckdb

from config import DERIVED, INPUTS, OUT, RAW, ROOT

CODES = {'380110': 'Artificial graphite', '850511': 'Permanent magnets of metal', '853400': 'Printed circuits'}
shutil.copy(INPUTS / 'study_codes.csv', ROOT / 'data' / 'final' / 'study_codes.csv')
con = duckdb.connect()
con.execute('create table f (year int, i int, j int, hs varchar, v double, q double)')


def one(year):
    name = f'BACI_HS07_Y{year}_V202601.csv'
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['unzip', '-q', str(RAW / 'BACI_HS07_V202601.zip'), name, '-d', d], check=True)
        return duckdb.sql(f"""select t, i, j, k, v, try_cast(trim(q) as double) from read_csv('{d}/{name}', header=true, types={{'k': 'VARCHAR', 'q': 'VARCHAR'}})
            where k in ({','.join(repr(c) for c in CODES)})""", connection=duckdb.connect()).fetchall()


with ThreadPoolExecutor(4) as pool:
    rows = [r for part in pool.map(one, range(2007, 2025)) for r in part]
with tempfile.NamedTemporaryFile('w', suffix='.csv', newline='') as t:
    csv.writer(t).writerows(rows)
    t.flush()
    con.execute(f"insert into f select * from read_csv('{t.name}', header=false, columns={{'t': 'INT', 'i': 'INT', 'j': 'INT', 'k': 'VARCHAR', 'v': 'DOUBLE', 'q': 'DOUBLE'}})")
con.execute(f"create table rep as select code, year, true as ok from read_csv('{DERIVED / 'reporters_in_baci.csv'}', header=true)")
con.execute(f"create table c as select country_code::int code, country_name as name, country_iso3 iso3 from read_csv('{DERIVED / 'countries.csv'}', header=true, all_varchar=true)")
con.execute("""copy (select f.year, e.iso3 as exporter_iso3, d.iso3 as importer_iso3, hs as hs2007, v as value_kusd, q as quantity_t,
    case when coalesce(a.ok, false) and coalesce(b.ok, false) then 'both' when coalesce(b.ok, false) then 'importer only' when coalesce(a.ok, false) then 'exporter only' else 'neither found' end as countries_reporting,
    'Added by this study' as layer from f join c e on e.code = i join c d on d.code = j left join rep a on a.code = i and a.year = f.year left join rep b on b.code = j and b.year = f.year order by all)
    to '%s' (header, compression gzip)""" % (ROOT / 'data' / 'final' / 'study_codes_flows.csv.gz'))


def save(name, head, query):
    rows = con.execute(query).fetchall()
    with open(OUT / name, 'w', newline='', encoding='utf8') as g:
        csv.writer(g).writerows([head] + rows)
    return rows


a = save('study_codes_by_year.csv', ['hs2007', 'year', 'value_bn', 'exporters', 'importers', 'pct_value_both_reported', 'pct_value_one_reported', 'pct_value_neither_reported', 'pct_value_without_quantity'],
         """select hs, f.year, round(sum(v) / 1e6, 3), count(distinct i), count(distinct j),
         round(100 * sum(case when a.ok and b.ok then v else 0 end) / sum(v), 1), round(100 * sum(case when coalesce(a.ok, false) <> coalesce(b.ok, false) then v else 0 end) / sum(v), 1),
         round(100 * sum(case when not coalesce(a.ok, false) and not coalesce(b.ok, false) then v else 0 end) / sum(v), 1), round(100 * sum(case when q is null then v else 0 end) / sum(v), 1)
         from (select * from f) f left join rep a on a.code = i and a.year = f.year left join rep b on b.code = j and b.year = f.year group by 1, 2 order by 1, 2""")
for r in a:
    if r[1] in (2007, 2012, 2016, 2020, 2024):
        print(*r)
b = save('study_codes_by_country_year.csv', ['hs2007', 'country', 'iso3', 'year', 'exports_musd', 'imports_musd', 'state'],
         """with t as (select hs, c, year, sum(x) x, sum(m) m from (select hs, i c, year, v x, 0 m from f union all select hs, j, year, 0, v from f) group by 1, 2, 3),
         p as (select distinct hs, c from t), y as (select range::int as year from range(2007, 2025))
         select p.hs, c.name, c.iso3, y.year, round(coalesce(x, 0) / 1e3, 3), round(coalesce(m, 0) / 1e3, 3),
         case when t.c is null then case when rep.ok then 'no trade, reported' else 'no trade, country did not report' end when rep.ok then 'reported' else 'partners only' end
         from p cross join y left join t on t.hs = p.hs and t.c = p.c and t.year = y.year join c on c.code = p.c left join rep on rep.code = p.c and rep.year = y.year order by 1, 2, 4""")
con.execute(f"create table b as select * from read_csv('{OUT / 'study_codes_by_country_year.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
s = save('study_codes_gaps.csv', ['hs2007', 'country', 'iso3', 'years_partners_only', 'years_without_trade', 'trade_2007_2024_musd'],
         """select hs2007, country, iso3, coalesce(string_agg(case when state = 'partners only' then year::varchar end, ' ' order by year), ''), coalesce(string_agg(case when state like 'no trade%' then year::varchar end, ' ' order by year), ''),
         round(sum(exports_musd + imports_musd), 1) t from b group by 1, 2, 3 having sum(case when state <> 'reported' then 1 else 0 end) > 0 order by 1, t desc""")
print(con.execute("select hs2007, state, count(*), round(sum(exports_musd + imports_musd) / 1e3, 1) from b group by 1, 2 order by 1, 2").fetchall())
print(con.execute("select hs2007, count(*) filter (n = 18), count(*) from (select hs2007, iso3, count(*) filter (state = 'reported') n from b group by 1, 2) group by 1 order by 1").fetchall())
for c in CODES:
    print(c, [r[1:5] for r in s if r[0] == c][:9])
    print(con.execute('select country, round(sum(exports_musd)/1e3,1) from b where hs2007=? group by 1 order by 2 desc limit 6', [c]).fetchall())
