"""How a stop at one step reaches the next, for every economy.
One supplier stops selling one step to everybody. A buyer loses the share of its imports that came from it, makes less of the next step in the same proportion, and exports less of it.
This is an upper reading: it takes imports as the only source and has no stocks, no new suppliers and no substitutes. It shows exposure and is not a forecast. It uses only trade shares, mean of the last three years of the step.
Tungstates in China and similar cases with home ore are therefore overstated; the page must say so.
Output: chain_spread.csv.gz (stops by the three largest exporters of each step, all economies that lose 0.1% or more)"""
import sys,pandas as pd
inp,repo,data=sys.argv[1:4]
EU=set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
C=pd.read_csv(f'{inp}/chains.csv',dtype={'hs2007':str}); H={h:(r.chain,r.step,r.last_year) for r in C.itertuples() for h in r.hs2007.split(';')}
f=pd.read_parquet(f'{repo}/data/final/flows.parquet',filters=[('year','>=',2021),('hs2007','in',list(H))],columns=['year','exporter_iso3','importer_iso3','hs2007','value_kusd_adjusted']).rename(columns={'value_kusd_adjusted':'v'})
g=pd.read_csv(f'{repo}/data/final/study_codes_flows.csv.gz',dtype={'hs2007':str}).rename(columns={'value_kusd':'v'}); g=g[g.hs2007.isin(H)&(g.year>=2021)][f.columns]
f=pd.concat([f[~f.hs2007.isin(g.hs2007.unique())],g]); f['step']=f.hs2007.map(lambda h:H[h][1]); f['l']=f.hs2007.map(lambda h:H[h][2]); f=f[(f.year<=f.l)&(f.year>f.l-3)]
for a,b in(('exporter_iso3','o'),('importer_iso3','d')): f[b]=f[a].astype(str).where(~f[a].isin(EU),'EU')
f=f[f.o!=f.d]; F=f.groupby(['step','o','d']).v.sum()/3000
R=[]
for ch,q in C.groupby('chain',sort=False):
    st=list(q.step)
    for k,s in enumerate(st):
        w=F[s].groupby('o').sum().sort_values(ascending=False)
        for rk,stop in enumerate(w.index[:3],1):
            fall={stop:1.0}
            for s2 in st[k:]:
                x=F[s2].reset_index(); m=x.groupby('d').v.sum(); x['l']=x.v*x.o.map(fall).fillna(0); loss=(x.groupby('d').l.sum()/m).clip(0,1)
                R+=[[ch,s,stop,rk,w[stop]/w.sum(),s2,e,v,m[e]] for e,v in loss.items() if v>=.001 and e!=stop]; fall=loss.drop(stop,errors='ignore').to_dict()
o=pd.DataFrame(R,columns='chain stop_step stop_economy stop_rank share_of_world_exports at_step economy share_of_imports_lost imports_musd'.split()).round(5); o.to_csv(f'{data}/chain_spread.csv.gz',index=False)
print(len(o)); z=o[(o.stop_rank==1)&o.economy.isin(['EU','USA','CHN','MEX','S19','JPN'])]; print(z.pivot_table(index=['chain','stop_step','stop_economy','at_step'],columns='economy',values='share_of_imports_lost',sort=False).round(2).to_string())
# compare with the report figures (upper case, EU)
old=pd.read_csv(f'{repo}/report/results/chain_spread.csv'); a=old[(old.case=='high')&(old.stop_rank==1)&(old.material=='Copper')&(old.market=='EU')][['stop_step','at_step','share_lost']]; print(a.to_string())
