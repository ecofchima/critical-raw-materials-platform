"""Set 6. Which economies to show first. China, the EU, Mexico and the United States are fixed by the author. Two more are chosen from the data.
Fixed: China, the EU, Mexico, the United States (author). Two more, each with its own reason:
 Japan   the largest trader of the listed materials after the EU, the US and China (exports plus imports, mean 2022 to 2024, EU as one economy)
 Taiwan* the largest exporter of refined copper foil (741011, 741021; 2022 to 2024) and the second exporter of printed circuits (853400; 2021 to 2023), the steps before electronics
The method files run for every economy, so any other economy can be shown.
Output: economies_ranked.csv"""
import sys,pandas as pd
repo,out=sys.argv[1:3]
EU=set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
c=pd.read_csv(f'{repo}/data/final/code_materials.csv',dtype=str); m=set(c[c.use=='Main results'].hs2007)
f=pd.read_parquet(f'{repo}/data/final/flows.parquet',filters=[('year','>=',2022),('year','<=',2024)],columns=['year','exporter_iso3','importer_iso3','hs2007','value_kusd_adjusted']); f=f[f.hs2007.isin(m)]
for k in('exporter_iso3','importer_iso3'): f[k]=f[k].astype(str).where(~f[k].isin(EU),'EU')
f=f[f.exporter_iso3!=f.importer_iso3]; f['v']=f.value_kusd_adjusted/3e6
g=f.groupby(['exporter_iso3','importer_iso3']).v.sum().reset_index(); g.columns=['a','b','v']
x=pd.concat([g,g.rename(columns={'a':'b','b':'a'})]).groupby(['a','b']).v.sum().unstack(fill_value=0)
o=pd.DataFrame({'exports_busd':g.groupby('a').v.sum(),'imports_busd':g.groupby('b').v.sum()}).fillna(0); o['trade_busd']=o.sum(axis=1); o['share_with_china']=x['CHN']/o.trade_busd; o['share_with_us']=x['USA']/o.trade_busd
o=o.sort_values('trade_busd',ascending=False); o['world_rank']=range(1,len(o)+1); fixed=['EU','USA','CHN','MEX']
first=[i for i in o.index if i not in fixed][0]
cu=pd.read_parquet(f'{repo}/data/final/flows.parquet',filters=[('hs2007','in',['741011','741021']),('year','>=',2022)]); cu=cu[~(cu.exporter_iso3.isin(EU)&cu.importer_iso3.isin(EU))]; foil=cu.groupby(cu.exporter_iso3.astype(str).where(~cu.exporter_iso3.isin(EU),'EU')).value_kusd_adjusted.sum()
pc=pd.read_csv(f'{repo}/data/final/study_codes_flows.csv.gz',dtype={'hs2007':str}); pc=pc[(pc.hs2007=='853400')&pc.year.between(2021,2023)&~(pc.exporter_iso3.isin(EU)&pc.importer_iso3.isin(EU))]; pcb=pc.groupby(pc.exporter_iso3.where(~pc.exporter_iso3.isin(EU),'EU')).value_kusd.sum()
o['share_of_copper_foil_exports']=foil/foil.sum(); o['share_of_printed_circuit_exports']=pcb/pcb.sum()
pick=[first,foil.idxmax()]
o['shown']=['fixed by the author' if i in fixed else 'chosen from the data' if i in pick else '' for i in o.index]
n=pd.read_csv(f'{repo}/data/final/countries.csv',keep_default_na=False).drop_duplicates('iso3').set_index('iso3').name.to_dict(); n['EU']='European Union'
o.insert(0,'economy',[n.get(i,i) for i in o.index]); o.index.name='iso3'; o.round(4).to_csv(f'{out}/economies_ranked.csv'); print(pick); print(o.head(20).round(3).to_string())
