"""Step 23. List where BACI (the main version) and importer reports (the comparison) disagree. Nothing is corrected.

outputs/discrepancies.csv              importer, code and year: BACI value and how the importer's own report compares
outputs/discrepancies_by_material.csv  the same by material and year, as ratios
UN Comtrade terms: only ratios, classes and aggregates are written, never the reported records.

A row is listed when BACI has at least 10 million USD and the importer reports under two thirds or over one
and a half times that value. "likely_reason" is a rule, not a proof. See docs/DISCREPANCIES.md.
"""
import csv

import duckdb

from config import OUT, ROOT

FINAL = ROOT / 'data' / 'final'
TRANSIT = ('NLD', 'BEL', 'CHE', 'SGP', 'HKG', 'ARE', 'MOZ', 'TZA')  # trading, port or transit places, chosen by the author of this script
con = duckdb.connect()
con.execute(f"""create table b as select year, importer_iso3 m, hs2007 hs, sum(value_kusd) v, sum(value_kusd) - sum(value_kusd_adjusted) twice from '{FINAL / 'flows.parquet'}' group by all""")
con.execute(f"""create table r as select year, importer_iso3 m, hs2007 hs, sum(value_kusd) v, any_value(hs_version_reported) ver from '{FINAL / 'imports_flows.parquet'}' group by all""")
con.execute('create table told as select year, m, any_value(ver) ver from r group by 1, 2')
con.execute('create table codes as select distinct ver, hs from r')
con.execute(f"create table n as select iso3, any_value(name) as name from read_csv('{FINAL / 'countries.csv'}', header=true) group by 1")
con.execute(f"create table t as select hs2007 hs, description, materials_all from read_csv('{FINAL / 'codes.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
con.execute(f"""create table d as select b.year, b.m, b.hs, b.v, r.v / b.v as ratio, twice, told.ver is not null as reported, codes.hs is not null as readable
    from b left join told on told.year = b.year and told.m = b.m left join codes on codes.ver = told.ver and codes.hs = b.hs left join r on r.year = b.year and r.m = b.m and r.hs = b.hs""")
rows = con.execute(f"""select d.year, n.name, d.m, d.hs, materials_all, round(d.v / 1e3, 1),
    case when not reported then 'importer did not report that year' when not readable then 'code cannot be compared' when ratio is null then 'importer reports none'
        when ratio < 0.5 then 'importer reports under half' when ratio < 1 then 'importer reports half to two thirds' when ratio <= 2 then 'importer reports 1.5 to 2 times' else 'importer reports over twice' end,
    case when reported and readable then round(coalesce(ratio, 0), 1) end,
    case when not reported then 'missing report: BACI uses the exporter''s figure' when not readable then 'HS version: the reported code does not match one HS2007 code'
        when twice > 0 then 'same cargo under two codes in BACI (checked)' when coalesce(ratio, 0) < 1 and d.m in {TRANSIT} then 'possible transit or trading place' else 'not explained' end
    from d join n on n.iso3 = d.m join t on t.hs = d.hs where d.v >= 1e4 and (not reported or not readable or coalesce(ratio, 0) < 2 / 3 or ratio > 1.5) order by d.v desc""").fetchall()


def save(name, head, data):
    with open(OUT / name, 'w', newline='', encoding='utf8') as f:
        csv.writer(f).writerows([head] + data)


save('discrepancies.csv', ['year', 'importer', 'importer_iso3', 'hs2007', 'materials', 'baci_musd', 'difference', 'importer_report_over_baci', 'likely_reason'], rows)
con.execute(f"create table cm as select hs2007 hs, material, layer from read_csv('{FINAL / 'code_materials.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
mat = con.execute("""select material, d.year, round(sum(v) / 1e6, 3), round(sum(case when reported and readable then coalesce(ratio, 0) * v end) / sum(case when reported and readable then v end), 2),
    round(100 * sum(case when not reported then v else 0 end) / sum(v), 1), round(100 * sum(case when reported and not readable then v else 0 end) / sum(v), 1)
    from d join cm using (hs) group by 1, 2 order by 1, 2""").fetchall()
save('discrepancies_by_material.csv', ['material', 'year', 'baci_bn', 'importer_reports_over_baci', 'pct_value_importer_did_not_report', 'pct_value_code_not_comparable'], mat)
tot = con.execute('select sum(v) from d').fetchone()[0]
con.execute('create table o (y int, a varchar, m varchar, hs varchar, mt varchar, v double, c varchar, r double, why varchar)')
con.executemany('insert into o values (?, ?, ?, ?, ?, ?, ?, ?, ?)', rows)
print(len(rows), 'rows,', len(mat), 'material-years')
print(*con.execute(f'select why, count(*), round(sum(v) / 1e3, 1), round(100 * sum(v) * 1e3 / {tot}, 1) from o group by 1 order by 3 desc').fetchall(), sep='\n')
print(con.execute("select a, count(*), round(sum(v) / 1e3, 1) from o where why = 'not explained' group by 1 order by 3 desc limit 10").fetchall())
print(con.execute("select hs, any_value(mt), c, count(*), round(sum(v) / 1e3, 1) from o where why = 'not explained' group by 1, 3 order by 5 desc limit 10").fetchall())
print(con.execute("select material, round(sum(coalesce(ratio, 0) * v) / sum(v), 2) x from d join cm using (hs) where reported and readable group by 1 order by 2").fetchall())
