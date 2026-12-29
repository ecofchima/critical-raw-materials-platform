"""Step 20. Second version of the dataset: imports as each importer reported them.

data/final/imports_flows.parquet  one row per year, exporter, importer and HS2007 code (not committed: UN terms)
data/final/imports_study_codes_flows.csv.gz  the same for 850511 and 853400, the codes added by this study
data/final/crm_dataset_imports_hs07.csv.gz  the same trade in the layout of the earlier crm_dataset.csv
outputs/imports_version_checks.csv  what was read, kept and left out, by year

- Nothing is filled in. An importer that did not report has no rows, and exporter reports are never used.
- Values are as reported (primaryValue), in thousand USD. They usually include freight and insurance.
- Codes reported in another HS version are added up to HS2007 only where the UN tables allow an exact
  match (hs_versions.groups). The other codes stay empty for that importer and year.
- Tonnes are net weight / 1000. A zero weight is empty. weight_estimated marks weights the UN estimated.
- Left out: partners that are not a country (areas not specified, bunkers, free zones) and goods a country
  reports as imported from itself. Their size is in the checks file.
"""
import csv

import duckdb

from config import DERIVED, OUT, RAW, ROOT
from hs_versions import groups
from quantity_flags import flag_quantities

FINAL = ROOT / 'data' / 'final'
con = duckdb.connect()
con.execute(f"""create table raw as select split_part(split_part(filename, '/', -1), '_', 1)::int as year, reporterCode j, partnerCode i, classificationCode ver, cmdCode code,
    primaryValue / 1000 v, netWgt / 1000 q, coalesce(isNetWgtEstimated, false) est
    from read_csv('{RAW / 'comtrade_imports'}/*.csv.gz', header=true, filename=true,
    columns={{'reporterCode': 'INT', 'partnerCode': 'INT', 'classificationCode': 'VARCHAR', 'cmdCode': 'VARCHAR', 'primaryValue': 'DOUBLE', 'netWgt': 'DOUBLE', 'isNetWgtEstimated': 'BOOLEAN'}})""")
double = con.execute('select count(*) from (select 1 from raw group by year, j, i, ver, code having count(*) > 1)').fetchone()[0]
assert double == 0, f'{double} repeated rows'
mixed = con.execute('select count(*) from (select 1 from raw group by year, j having count(distinct ver) > 1)').fetchone()[0]
con.execute('create table map (ver varchar, code varchar, hs varchar)')
for ver, in con.execute('select distinct ver from raw').fetchall():
    con.executemany('insert into map values (?, ?, ?)', [(ver, c, h) for h, new in groups(ver).items() for c in new] + [(ver, c, c) for c in ('850511', '853400')])
con.execute(f"create table c as select country_code::int code, country_iso3 iso3 from read_csv('{DERIVED / 'countries.csv'}', header=true, all_varchar=true)")
con.execute("""create table x as select year, i, j, hs, ver, sum(v) v, case when count(*) filter (coalesce(q, 0) = 0 and v > 0) = 0 then sum(q) end q, bool_or(est) est
    from raw join map using (ver, code) group by all having sum(v) > 0""")
con.execute("create table f as select year, i, j, hs, v, q from x where i <> j and i in (select code from c) and j in (select code from c)")
flag_quantities(con, DERIVED / 'quantity_flags_imports.parquet')
con.execute(f"""create table flows as select x.year, e.iso3 as exporter_iso3, d.iso3 as importer_iso3, i as exporter_code, j as importer_code, hs as hs2007,
    round(v, 3) as value_kusd, round(q, 3) as quantity_t, case when q is null then null else est end as weight_estimated, ver as hs_version_reported, coalesce(k.flag, '') as quantity_flag
    from x left join '{DERIVED / 'quantity_flags_imports.parquet'}' k using (year, i, j, hs) join c e on e.code = i join c d on d.code = j where i <> j order by x.year, hs, i, j""")
con.execute(f"copy (select * from flows where hs2007 in ('850511', '853400')) to '{FINAL / 'imports_study_codes_flows.csv.gz'}' (header, compression gzip)")
con.execute("delete from flows where hs2007 in ('850511', '853400')")
con.execute("delete from x where hs in ('850511', '853400')")
con.execute(f"copy flows to '{FINAL / 'imports_flows.parquet'}' (format parquet, compression zstd)")
con.execute(f"create table m as select hs2007, material, layer, \"use\" from read_csv('{FINAL / 'code_materials.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
con.execute(f"""copy (select year, exporter_iso3, importer_iso3, hs2007 as product, case material when 'Natural graphite' then 'Graphite' when 'Platinum-group metals' then 'Platinum metal group'
        when 'Rare-earth elements' then 'Rare earths' else material end as crm_gp, value_kusd as value, quantity_t as quantity, layer, "use", quantity_flag
    from flows join m using (hs2007) order by year, crm_gp, product, exporter_iso3, importer_iso3) to '{FINAL / 'crm_dataset_imports_hs07.csv.gz'}' (header, compression gzip)""")
rows = con.execute("""with a as (select year, count(distinct j) importers, sum(v) read from x group by 1),
    s as (select year, sum(v) self from x where i = j group by 1), n as (select year, sum(v) nes from x where i not in (select code from c) group by 1),
    k as (select year, count(*) flows, count(distinct importer_code) importers_kept, sum(value_kusd) kept, sum(case when quantity_t is null then value_kusd else 0 end) noq, sum(case when weight_estimated then value_kusd else 0 end) est from flows group by 1)
    select a.year, importers, importers_kept, flows, round(read / 1e6, 1), round(kept / 1e6, 1), round(100 * coalesce(self, 0) / read, 2), round(100 * coalesce(nes, 0) / read, 2), round(100 * noq / kept, 2), round(100 * est / kept, 2)
    from a join k using (year) left join s using (year) left join n using (year) order by 1""").fetchall()
with open(OUT / 'imports_version_checks.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['year', 'importers_read', 'importers_kept', 'flows', 'value_read_bn', 'value_kept_bn', 'pct_left_out_from_itself', 'pct_left_out_partner_not_a_country', 'pct_value_without_tonnes', 'pct_value_with_estimated_weight']] + rows)
print(con.execute('select count(*), count(distinct hs2007), count(distinct importer_iso3), count(distinct exporter_iso3), round(sum(value_kusd) / 1e9, 2) from flows').fetchone(), '= flows, codes, importers, exporters, trillion USD;', mixed, 'importer-years in more than one HS version')
print('importers without a country code:', con.execute('select j, round(sum(v) / 1e6, 1) from x where j not in (select code from c) group by 1').fetchall())
print('largest partners left out:', con.execute('select i, round(sum(v) / 1e6, 1) from x where i not in (select code from c) group by 1 order by 2 desc limit 6').fetchall())
print(con.execute('select quantity_flag, count(*), round(100 * sum(value_kusd) / (select sum(value_kusd) from flows), 2) from flows group by 1 order by 1').fetchall())
for r in rows:
    print(*r)
