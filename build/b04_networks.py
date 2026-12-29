"""Network measures for every material, stage and year. Usage: python3 b04_networks.py PATH/crm-trade-dataset   (after b01 and b02)
The same functions as the study (study/scripts/network.py), the same 150 economies, the European Union as one economy, values before rounding.
Writes site/data/centrality/<material>.csv (stage, year, economy, six measures) and site/data/networks_summary.csv.
At the end it compares the rows "all" with the centralities of the study and stops if they differ."""
import sys,re
from pathlib import Path
import numpy as np, pandas as pd
DS=Path(sys.argv[1]); HERE=Path(__file__).resolve().parents[1]; OUT=HERE/'site/data'; sys.path.insert(0,str(HERE/'study/scripts')); from network import centralities
EU='AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split()
slug=lambda m:re.sub(r'[^a-z0-9]+','-',m.lower()).strip('-')
study=pd.read_csv(HERE/'inputs/from_study/centralities.csv.gz',keep_default_na=False); keep=sorted(study.economy.unique()); ix={a:j for j,a in enumerate(keep)}
code=pd.read_csv(OUT/'codes.csv',dtype=str,keep_default_na=False); code=code[code.used=='1']
f=pd.read_parquet(DS/'data/final/flows.parquet',columns=['year','exporter_iso3','importer_iso3','hs2007','value_kusd_adjusted']); f.columns=['y','o','d','hs','v']; f=f[f.hs!='380110']
s=pd.read_csv(DS/'data/final/study_codes_flows.csv.gz',dtype={'hs2007':str},keep_default_na=False,na_values=[''])[['year','exporter_iso3','importer_iso3','hs2007','value_kusd']]; s.columns=['y','o','d','hs','v']
f=pd.concat([f,s[s.hs=='380110']]); f=f[f.hs.isin(code.hs2007)]
for k in 'od': f[k]=f[k].astype(str); f[k]=f[k].where(~f[k].isin(EU),'EU')
f=f[(f.o!=f.d)&(f.v>0)].groupby(['hs','y','o','d'],as_index=False).v.sum(); f['v']/=1000; f['kept']=f.o.isin(ix)&f.d.isin(ix)
KC=['out_strength_share','in_strength_share','out_closeness','in_closeness','out_eigenvector','in_eigenvector']; SM=[]; bad=n=0
(OUT/'centrality').mkdir(exist_ok=True)
for old in (OUT/'centrality').glob('*.csv'): old.unlink()
for name,c in code.groupby('material'):
    if (c.shared=='0').any(): c=c[c.shared=='0']
    x=f.merge(c[['hs2007','stage']],left_on='hs',right_on='hs2007'); R=[]; stages=['all']+sorted(x.stage.unique())
    if len(stages)==2: stages=['all']
    for st in stages:
        g0=x if st=='all' else x[x.stage==st]
        for y,g in g0.groupby('y'):
            k=g[g.kept]; M=np.zeros((150,150)); np.add.at(M,(k.o.map(ix).values,k.d.map(ix).values),k.v.values); on=np.where((M.sum(0)+M.sum(1))>0)[0]; M=M[np.ix_(on,on)]; N=len(on)
            if N<2: continue
            d=pd.DataFrame(centralities(M)); d.loc[d.countries_reached<(N-1)/2,'out_closeness']=np.nan; d.loc[d.countries_reached_by<(N-1)/2,'in_closeness']=np.nan
            d=d[KC]; d.insert(0,'economy',[keep[j] for j in on]); d.insert(0,'year',y); d.insert(0,'stage',st); R.append(d); L=int((M>0).sum())
            SM.append([name,st,y,N,L,L/N/(N-1),M.sum()*1000,M.sum()/g.v.sum()])
    if not R: continue
    r=pd.concat(R)
    q=study[study.network==name]
    if len(q) and (c.shared=='0').all():
        m=r[r.stage=='all'].merge(q[['year','economy']+KC],on=['year','economy'],suffixes=('','_s'),how='outer'); 
        for a in KC: u=pd.to_numeric(m[a],errors='coerce'); w=pd.to_numeric(m[a+'_s'],errors='coerce'); e=(u.isna()!=w.isna())|((u-w).abs()>1e-4*np.maximum(1,w.abs())); bad+=int(e.sum()); n+=len(m)
    r[KC]=r[KC].map(lambda v:v if pd.isna(v) else float(f'{v:.4g}')); r.to_csv(OUT/f'centrality/{slug(name)}.csv',index=False)
pd.DataFrame(SM,columns='material stage year economies lines density value_kusd share_of_recorded_value'.split()).round(5).to_csv(OUT/'networks_summary.csv',index=False)
print(len(SM),'networks;',n,'values compared with the study,',bad,'different'); sys.exit(1 if bad else 0)
