"""Step 21. Compare the two versions: BACI and importer reports.

outputs/versions_by_year.csv       totals and how much trade is in both versions
outputs/versions_by_code_year.csv  value and tonnes of each code and year in both, for the same importers
outputs/versions_top_supplier.csv  does the largest supplier of a code change with the version?

Same importers means: only importers present in the import version that year. BACI also covers importers
that did not report. Import values usually include freight and insurance, so they should be a little higher.
"""
import csv

import duckdb

from config import OUT, ROOT

FINAL = ROOT / 'data' / 'final'
con = duckdb.connect()
con.execute(f"create table b as select year, exporter_iso3 e, importer_iso3 m, hs2007 hs, sum(value_kusd) v, sum(quantity_t) q from '{FINAL / 'flows.parquet'}' group by all")
con.execute(f"create table r as select year, exporter_iso3 e, importer_iso3 m, hs2007 hs, sum(value_kusd) v, sum(quantity_t) q, any_value(hs_version_reported) ver from '{FINAL / 'imports_flows.parquet'}' group by all")
con.execute('create table told as select distinct year, m, ver from r')
con.execute('create table codes as select distinct ver, hs from r')  # codes that can be read in each HS version
con.execute("""create table f as select coalesce(b.year, r.year) as year, coalesce(b.e, r.e) e, coalesce(b.m, r.m) m, coalesce(b.hs, r.hs) hs, coalesce(b.v, 0) bv, coalesce(r.v, 0) rv, b.q bq, r.q rq
    from b full join r on b.year = r.year and b.e = r.e and b.m = r.m and b.hs = r.hs""")
con.execute("create table s as select f.*, e <> 'ZZZ' as ok from f join told using (year, m) semi join codes on codes.ver = told.ver and codes.hs = f.hs")


def save(name, head, query):
    rows = con.execute(query).fetchall()
    with open(OUT / name, 'w', newline='') as h:
        csv.writer(h).writerows([head] + rows)
    return rows


y = save('versions_by_year.csv', ['year', 'baci_all_bn', 'baci_same_importers_bn', 'imports_bn', 'imports_over_baci', 'pct_of_baci_only_in_baci', 'pct_of_imports_only_in_imports', 'pct_of_imports_value_within_25pct', 'tonnes_imports_over_baci'],
         """select s.year, any_value(t.v), round(sum(bv) / 1e6, 1), round(sum(rv) / 1e6, 1), round(sum(rv) / sum(bv), 3), round(100 * sum(case when rv = 0 then bv else 0 end) / sum(bv), 1),
         round(100 * sum(case when bv = 0 then rv else 0 end) / sum(rv), 2), round(100 * sum(case when bv between 0.8 * rv and 1.25 * rv then rv else 0 end) / sum(rv), 1),
         round(sum(case when bq > 0 and rq > 0 then rq end) / sum(case when bq > 0 and rq > 0 then bq end), 3)
         from s join (select year, round(sum(v) / 1e6, 1) v from b group by 1) t on t.year = s.year group by 1 order by 1""")
c = save('versions_by_code_year.csv', ['hs2007', 'year', 'importers', 'baci_musd', 'imports_musd', 'imports_over_baci', 'baci_tonnes', 'imports_tonnes', 'tonnes_imports_over_baci'],
         """select hs, year, count(distinct m), round(sum(bv) / 1e3, 3), round(sum(rv) / 1e3, 3), round(sum(rv) / nullif(sum(bv), 0), 3), round(sum(case when bq > 0 and rq > 0 then bq end)), round(sum(case when bq > 0 and rq > 0 then rq end)),
         round(sum(case when bq > 0 and rq > 0 then rq end) / sum(case when bq > 0 and rq > 0 then bq end), 3) from s group by 1, 2 order by 1, 2""")
con.execute("""create table top as with t as (select hs, year, e, sum(bv) bv, sum(rv) rv from s group by 1, 2, 3)
    select hs, year, arg_max(e, bv) be, max(bv) / sum(bv) bs, arg_max(e, rv) re, max(rv) / nullif(sum(rv), 0) rs, sum(bv) v from t group by 1, 2 having sum(rv) > 0 and sum(bv) > 0""")
save('versions_top_supplier.csv', ['hs2007', 'year', 'largest_supplier_baci', 'share', 'largest_supplier_imports', 'share_', 'value_baci_musd'], 'select hs, year, be, round(bs, 3), re, round(rs, 3), round(v / 1e3, 1) from top order by hs, year')
for r in y:
    print(*r)
n = [r for r in c if r[5]]
for i, what in ((5, 'value'), (8, 'tonnes')):
    z = [r[i] for r in n if r[i]]
    print(what, 'code-years', len(z), 'within 10%:', round(100 * sum(0.9 <= x <= 1.1 for x in z) / len(z), 1), 'within 25%:', round(100 * sum(0.8 <= x <= 1.25 for x in z) / len(z), 1), 'more than double or under half:', round(100 * sum(not 0.5 <= x <= 2 for x in z) / len(z), 1))
print('same largest supplier, % of code-years and of value:', con.execute('select round(100 * avg((be = re)::int), 1), round(100 * sum(case when be = re then v end) / sum(v), 1), round(avg(abs(bs - rs)) * 100, 1) from top').fetchone())
print('largest importer gaps, bn over all years (imports minus BACI):', con.execute('select m, round(sum(rv - bv) / 1e6, 1), round(sum(rv) / sum(bv), 2) from s group by 1 order by abs(sum(rv - bv)) desc limit 14').fetchall())
