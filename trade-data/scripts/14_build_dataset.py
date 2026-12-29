"""Step 14. Build the dataset files in data/final.

flows.parquet                 one row per year, exporter, importer and HS2007 code. Use this for totals and networks.
crm_dataset_hs07.csv.gz       same columns as the earlier crm_dataset.csv plus five. A shared code repeats once per material.
codes.csv                     one row per code: OECD group, materials, network and layer
code_materials.csv            one row per code and material, with list membership
networks.csv                  the networks, their codes and materials
countries.csv                 country codes used
"""
import collections
import csv

import duckdb

from config import DERIVED, INPUTS, OUT, ROOT
from hs_versions import MAP

FINAL = ROOT / 'data' / 'final'
FINAL.mkdir(exist_ok=True)
rules = {(r['material'], r['hs2007']): r['use'] for r in csv.DictReader(open(INPUTS / 'added_code_rules.csv'))}
uses = {r['material']: r['main_uses'] for r in csv.DictReader(open(INPUTS / 'material_uses.csv'))}
old_names = {'Natural graphite': 'Graphite', 'Platinum-group metals': 'Platinum metal group', 'Rare-earth elements': 'Rare earths'}
pairs = [r for r in csv.DictReader(open(MAP)) if not r['status'].startswith('Residual')]
oecd = collections.defaultdict(list)
for r in csv.DictReader(open(DERIVED / 'previous_mapping.csv')):
    for c in r['HSCodes'].split(','):
        oecd[c.strip()].append(r['crm_gp'])
for r in pairs:
    r['layer'] = 'OECD' if r['in_oecd'] else 'Added'
    r['use'] = 'Main results' if r['layer'] == 'OECD' else rules[r['material'], r['hs2007']]


def networks(rows):
    """One network per material for its own codes, and one per shared code (decision D4)."""
    mats = collections.defaultdict(list)
    for r in rows:
        mats[r['hs2007']].append(r['material'])
    return {c: m[0] if len(m) == 1 else f'Shared code {c}' for c, m in mats.items()}


net_oecd = networks([r for r in pairs if r['layer'] == 'OECD'])
net_all = networks([r for r in pairs if r['use'] != 'Keep apart from main results'])
for r in pairs:
    if r['use'] == 'Keep apart from main results':
        net_all[r['hs2007']] = f"{r['material']}, kept apart"
by_code = collections.defaultdict(list)
for r in pairs:
    by_code[r['hs2007']].append(r)


def save(path, head, rows):
    with open(path, 'w', newline='', encoding='utf8') as f:
        csv.writer(f).writerows([head] + rows)


save(FINAL / 'codes.csv', ['hs2007', 'description', 'oecd_groups', 'materials_oecd', 'materials_all', 'network_oecd', 'network_all'],
     [[c, v[0]['description'], '; '.join(oecd[c]), '; '.join(r['material'] for r in v if r['layer'] == 'OECD'), '; '.join(r['material'] for r in v), net_oecd.get(c, ''), net_all[c]] for c, v in sorted(by_code.items())])
L = ['usgs_2025', 'eu_2024', 'japan_2026', 'korea_38', 'korea_51', 'cmi_2025']
save(FINAL / 'code_materials.csv', ['hs2007', 'material', 'layer', 'use', 'status'] + L,
     [[r['hs2007'], r['material'], r['layer'], r['use'], r['status']] + [int(r[x] == 'x') for x in L] for r in sorted(pairs, key=lambda r: (r['hs2007'], r['material']))])
nets = []
for version, net in (('oecd', net_oecd), ('all', net_all)):
    for n in sorted(set(net.values())):
        cs = sorted(c for c in net if net[c] == n)
        ms = sorted({r['material'] for c in cs for r in by_code[c] if version == 'all' or r['layer'] == 'OECD'})
        note = '. '.join(f'{m}: {uses[m]}' for m in ms) if n.startswith('Shared') else ''
        nets.append([version, n, len(cs), '; '.join(cs), '; '.join(ms), note])
save(FINAL / 'networks.csv', ['version', 'network', 'codes', 'hs2007', 'materials', 'uses_of_each_material'], nets)

con = duckdb.connect()
ctry = [(int(a), b, d) for a, b, d in con.execute("select country_code, country_name, country_iso3 from read_csv(?, header=true, all_varchar=true)", [str(DERIVED / 'countries.csv')]).fetchall()]
con.execute('create table c (code int, name varchar, iso3 varchar)')
con.executemany('insert into c values (?, ?, ?)', ctry)
con.execute("create table adj as select * from read_csv(?, header=true, types={'hs2007': 'VARCHAR', 'use_instead': 'VARCHAR'})", [str(INPUTS / 'flow_adjustments.csv')])
# who reported to UN Comtrade in time for this BACI release (step 15)
con.execute(f"create table rep as select * from read_csv('{DERIVED / 'reporters_in_baci.csv'}', header=true)")
con.execute(f"""create table flows as
    select u.year, e.iso3 as exporter_iso3, d.iso3 as importer_iso3, u.i as exporter_code, u.j as importer_code, u.hs as hs2007,
        v as value_kusd, q as quantity_t,
        case when a.year is null then v else 0 end as value_kusd_adjusted,
        case when a.year is null then q else 0 end as quantity_t_adjusted,
        coalesce(k.flag, '') as quantity_flag,
        case when ri.code is not null and rj.code is not null then 'both' when rj.code is not null then 'importer only' when ri.code is not null then 'exporter only' else 'neither found' end as countries_reporting,
        coalesce('counted under ' || a.use_instead, '') as adjustment
    from '{DERIVED / 'flows_raw.parquet'}' u join c e on e.code = i join c d on d.code = j
    left join adj a on a.year = u.year and a.exporter = i and a.importer = j and a.hs2007 = hs
    left join '{DERIVED / 'quantity_flags.parquet'}' k on k.year = u.year and k.i = u.i and k.j = u.j and k.hs = u.hs
    left join rep ri on ri.code = u.i and ri.year = u.year left join rep rj on rj.code = u.j and rj.year = u.year
    order by u.year, u.hs, u.i, u.j""")
con.execute(f"copy flows to '{FINAL / 'flows.parquet'}' (format parquet, compression zstd)")
con.execute(f"create table m as select hs2007, material, layer, \"use\" from read_csv('{FINAL / 'code_materials.csv'}', header=true, types={{'hs2007': 'VARCHAR'}})")
con.execute('create table nm (a varchar, b varchar)')
con.executemany('insert into nm values (?, ?)', list(old_names.items()))
con.execute(f"""copy (select year, exporter_iso3, importer_iso3, f.hs2007 as product, coalesce(nm.b, material) as crm_gp, value_kusd as value, quantity_t as quantity,
        value_kusd_adjusted as value_adjusted, layer, "use", quantity_flag, countries_reporting from flows f join m using (hs2007) left join nm on nm.a = material order by year, crm_gp, product, exporter_iso3, importer_iso3)
    to '{FINAL / 'crm_dataset_hs07.csv.gz'}' (header, compression gzip)""")
seen = {x[0] for x in con.execute('select exporter_code from flows union select importer_code from flows').fetchall()}
save(FINAL / 'countries.csv', ['code', 'name', 'iso3'], sorted(r for r in ctry if r[0] in seen))

# totals must agree with the untouched BACI extract
raw, new, adj, n_raw, n = con.execute(f"select (select sum(v) from '{DERIVED / 'flows_raw.parquet'}'), sum(value_kusd), sum(value_kusd_adjusted), (select count(*) from '{DERIVED / 'flows_raw.parquet'}'), count(*) from flows").fetchone()
assert n == n_raw and abs(raw - new) < 1, (n, n_raw, raw, new)
hit = con.execute("select count(*), sum(value_kusd) from flows where adjustment <> ''").fetchone()
assert hit[0] == con.execute('select count(*) from adj').fetchone()[0] and abs(raw - adj - hit[1]) < 1
print(n, 'flows,', len(by_code), 'codes,', len(seen), 'countries,', round(raw / 1e9, 2), 'trillion USD; adjusted out', round(hit[1] / 1e6, 2), 'billion USD in', hit[0], 'flows')
print('networks:', len(set(net_oecd.values())), 'OECD only,', len(set(net_all.values())), 'with added codes')
y = con.execute("""select year, round(sum(value_kusd) / 1e6, 1), round(sum(value_kusd_adjusted) / 1e6, 1), count(*), count(distinct hs2007),
    round(sum(case when hs2007 in (select hs2007 from m where layer = 'OECD') then value_kusd end) / 1e6, 1) from flows group by 1 order by 1""").fetchall()
save(OUT / 'dataset_by_year.csv', ['year', 'value_bn', 'value_adjusted_bn', 'flows', 'codes', 'value_oecd_codes_bn'], y)
s = con.execute("""select f.year, material, layer, round(sum(value_kusd) / 1e6, 4), round(sum(value_kusd_adjusted) / 1e6, 4), round(sum(quantity_t)) from flows f join m using (hs2007) group by 1, 2, 3 order by 2, 3, 1""").fetchall()
save(OUT / 'dataset_by_material.csv', ['year', 'material', 'layer', 'value_bn', 'value_adjusted_bn', 'quantity_t'], s)
for r in y:
    print(*r)
w = con.execute("select year, countries_reporting, count(*), round(sum(value_kusd) / 1e6, 2) from flows group by 1, 2 order by 1, 2").fetchall()
save(OUT / 'dataset_reporting_by_year.csv', ['year', 'countries_reporting', 'flows', 'value_bn'], w)
print(*w, sep='\n')
