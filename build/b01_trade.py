"""Step 1. Trade files of the site, one per material, from the flows of the CRM trade dataset.

Usage: python3 b01_trade.py DATASET_DIR        (the folder that holds data/final/flows.parquet)
Reads  DATASET/data/final/{flows.parquet, study_codes_flows.csv.gz, code_materials.csv, codes.csv, countries.csv}
       inputs/from_study/codes.csv: the position of every code in the chain, from the study
Writes site/data/trade/*.csv, site/data/{codes,countries,economy_materials,materials_world}.csv

Values: value_kusd_adjusted, rounded to thousand US dollars. Flows under 500 dollars become zero and are left out.
Nothing is estimated. Each line of a trade file is one exporter, year and group of codes, followed by buyer:value pairs.
Groups: raw, processed, component, scrap. A star means that the code is shared by several materials.
"""
import sys,re
from pathlib import Path
import pandas as pd
DS=Path(sys.argv[1]); HERE=Path(__file__).resolve().parents[1]; OUT=HERE/'site/data'; (OUT/'trade').mkdir(parents=True,exist_ok=True)
EU='AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split()
slug=lambda m:re.sub(r'[^a-z0-9]+','-',m.lower()).strip('-')
cm=pd.read_csv(DS/'data/final/code_materials.csv',dtype=str); desc=pd.read_csv(DS/'data/final/codes.csv',dtype=str).set_index('hs2007').description
st=pd.read_csv(HERE/'inputs/from_study/codes.csv',dtype=str); cm.loc[cm.hs2007=='380110','material']='Artificial graphite'; cm=cm[cm.hs2007!='380110'].copy()
cm=cm.merge(st[['hs2007','material','stage','position']],on=['hs2007','material'],how='left'); assert cm.stage.notna().all(),cm[cm.stage.isna()]
kept=~cm.use.str.startswith('Keep apart'); n=cm[kept].groupby('hs2007').material.nunique(); cm['shared']=cm.hs2007.map(n).fillna(1).gt(1).astype(int); cm['used']=kept.astype(int)
S=[('Artificial graphite','380110','processed',2024),('Metal permanent magnets','850511','component',2023),('Printed circuits','853400','component',2023)]
f=pd.read_parquet(DS/'data/final/flows.parquet',columns=['year','exporter_iso3','importer_iso3','hs2007','value_kusd_adjusted']); f.columns=['y','o','d','hs','v']
s=pd.read_csv(DS/'data/final/study_codes_flows.csv.gz',dtype={'hs2007':str},keep_default_na=False,na_values=[''])[['year','exporter_iso3','importer_iso3','hs2007','value_kusd']]; s.columns=['y','o','d','hs','v']
def write(name,x):
    g=x.groupby(['y','o','g','d'],as_index=False).v.sum(); g['v']=g.v.round().astype('int64'); g=g[g.v>0].sort_values(['y','o','g','v'],ascending=[True,True,True,False])
    g['p']=g.d+':'+g.v.astype(str); r=g.groupby(['y','o','g'],sort=False).p.agg(' '.join).reset_index()
    with open(OUT/'trade'/f'{slug(name)}.csv','w') as h:
        h.write('year,exporter,group,buyer_and_value_kusd\n'); h.writelines(f'{a.y},{a.o},{a.g},{a.p}\n' for a in r.itertuples())
    return g
eco,world,codes=[],[],[]
def economy(name,g,last,note):
    W=[last-2,last-1,last]; w=g[g.y.isin(W)].groupby(['o','d'],as_index=False).v.sum(); w['v']/=3
    e=w.copy(); e=e[~(e.o.isin(EU)&e.d.isin(EU))]; e.loc[e.o.isin(EU),'o']='EU'; e.loc[e.d.isin(EU),'d']='EU'; e=e.groupby(['o','d'],as_index=False).v.sum()
    m=w[w.d.isin(EU)|w.o.isin(EU)]                       # single EU members keep their trade with other members
    for tab,only in((e,None),(m,EU)):
        im=dict(list(tab.groupby('d'))); ex=tab.groupby('o').v.sum()
        for c in sorted(set(im)|set(ex.index)):
            if only and c not in only: continue
            t=im.get(c); V=float(t.v.sum()) if t is not None else 0; row=dict(iso3=c,material=name,window=f'{W[0]}-{W[2]}',imports_kusd=round(V),exports_kusd=round(float(ex.get(c,0))),top_supplier='',top_share='',hhi='',suppliers=0)
            if V>=1:
                z=t.set_index('o').v/V; row.update(top_supplier=z.idxmax(),top_share=round(z.max(),4),hhi=round(float((z**2).sum()),4),suppliers=len(z))
            eco.append(row)
    x=e.groupby('o').v.sum(); T=x.sum(); q=(x/T).sort_values(ascending=False)
    world.append(dict(material=name,slug=slug(name),window=f'{W[0]}-{W[2]}',world_exports_kusd=round(T),top_exporter=q.index[0],top_exporter_share=round(q.iloc[0],4),hhi_exports=round(float((q**2).sum()),4),basis=note))
for name,g in cm[cm.used==1].groupby('material'):
    own=g[g.shared==0]; k=dict(zip(g.hs2007,g.stage+g.shared.map({0:'',1:'*'}))); x=f[f.hs.isin(k)].copy(); x['g']=x.hs.map(k); r=write(name,x)
    note='own codes' if len(own) else 'shared codes only'; economy(name,r[~r.g.str.endswith('*')] if len(own) else r,2024,note)
for name,c,stage,last in S:
    x=s[(s.hs==c)&(s.y<=last)].copy(); x['g']=stage; economy(name,write(name,x),last,'code added by the study')
c=cm.rename(columns={'layer':'origin'}); c['description']=c.hs2007.map(desc); c[['hs2007','description','material','stage','position','shared','used','origin','use']].sort_values(['material','hs2007']).to_csv(OUT/'codes.csv',index=False)
extra=pd.DataFrame([dict(hs2007=c_,description={'380110':'Graphite: artificial','850511':'Magnets: permanent magnets and articles intended to become permanent magnets after magnetisation, of metal','853400':'Circuits: printed'}[c_],material=n_,stage=g_,position={'processed':'artificial graphite','component':'component'}[g_],shared=0,used=1,origin='Added by the study',use='Results until 2023' if l_==2023 else 'Main results') for n_,c_,g_,l_ in S]); extra.to_csv(OUT/'codes.csv',mode='a',header=False,index=False)
pd.DataFrame(eco).to_csv(OUT/'economy_materials.csv',index=False); pd.DataFrame(world).to_csv(OUT/'materials_world.csv',index=False)
n=pd.read_csv(DS/'data/final/countries.csv',keep_default_na=False)[['iso3','name']]; short={'USA':'United States','COD':'DR Congo','S19':'Taiwan*','KOR':'Korea','VNM':'Viet Nam','RUS':'Russia','LAO':'Laos','HKG':'Hong Kong','BOL':'Bolivia','TZA':'Tanzania','TUR':'Türkiye','CIV':"Côte d'Ivoire",'PRK':'North Korea','IRN':'Iran','SYR':'Syria','ARE':'United Arab Emirates','COG':'Congo Republic','CZE':'Czechia','VEN':'Venezuela','MKD':'North Macedonia','MDA':'Moldova','BRN':'Brunei','CHN':'China','DOM':'Dominican Republic','BIH':'Bosnia and Herzegovina','CAF':'Central African Republic'}
n['name']=[short.get(i,m) for i,m in zip(n.iso3,n.name)]; n['eu']=n.iso3.isin(EU).astype(int); n=pd.concat([pd.DataFrame([dict(iso3='EU',name='European Union',eu=0)]),n]).drop_duplicates('iso3'); n.to_csv(OUT/'countries.csv',index=False)
print(len(eco),'economy rows,',len(world),'materials,',sum(p.stat().st_size for p in (OUT/'trade').iterdir())/1e6,'MB of trade files')
