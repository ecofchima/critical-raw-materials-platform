"""Set 2 and set 8. Trade by economy, and network measures for every material network and year.
The EU is one economy and trade inside it is left out. Codes that hold several materials are one network named after the code. 850511 and 853400 stop at 2023.
Outputs
 trade_by_economy.csv.gz : economy, network, stage, year: exports, imports, largest supplier and its share, concentration of suppliers (HHI, 0 to 1), number of suppliers with 1% or more. All economies with imports or exports of USD 1 million or more.
 world_concentration.csv : network, stage, year: world exports, largest exporter and share, HHI of exports
 centralities.csv.gz     : network, year, economy: strength, closeness and eigenvector of De Benedictis et al., for the 150 economies with the largest trade in the listed materials
 networks_summary.csv    : network, year: economies, links, density, average number of partners"""
import sys,re,numpy as np,pandas as pd; sys.path.insert(0,sys.path[0]); from network import centralities
repo,data=sys.argv[1:3]
EU=set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
c=pd.read_csv(f'{repo}/data/final/codes.csv',dtype=str); st=pd.read_csv(f'{data}/codes.csv',dtype=str).drop_duplicates('hs2007').set_index('hs2007').stage
c=c[~c.network_all.str.endswith('kept apart',na=False)]; net=dict(zip(c.hs2007,c.network_all))
f=pd.read_parquet(f'{repo}/data/final/flows.parquet',columns=['year','exporter_iso3','importer_iso3','hs2007','value_kusd_adjusted']); f=f[f.hs2007.isin(net)].rename(columns={'value_kusd_adjusted':'v'})
g=pd.read_csv(f'{repo}/data/final/study_codes_flows.csv.gz',dtype={'hs2007':str}).rename(columns={'value_kusd':'v'})[['year','exporter_iso3','importer_iso3','hs2007','v']]
g=g[(g.hs2007=='380110')|(g.year<=2023)]; net.update({'380110':'Artificial graphite','850511':'Permanent magnets (850511)','853400':'Printed circuits (853400)'})
f=pd.concat([f,g]); f['o']=f.exporter_iso3.astype(str); f['d']=f.importer_iso3.astype(str)
for k in 'od': f[k]=f[k].where(~f[k].isin(EU),'EU')
f=f[(f.o!=f.d)&(f.v>0)]; f['v']/=1000; f['network']=f.hs2007.map(net); f['stage']=f.hs2007.map(st).fillna('processed')
A=f.groupby(['network','stage','year','o','d'],as_index=False).v.sum()
allst=A.groupby(['network','year','o','d'],as_index=False).v.sum(); allst['stage']='all stages'; B=pd.concat([A,allst])
def side(B,me,ot):
    s=B.groupby(['network','stage','year',me]).v; t=s.sum(); x=B.sort_values('v').groupby(['network','stage','year',me]).tail(1).set_index(['network','stage','year',me])
    sh=B.v/s.transform('sum'); h=(sh**2).groupby([B[k] for k in('network','stage','year',me)]).sum(); n=(sh>=.01).groupby([B[k] for k in('network','stage','year',me)]).sum()
    return pd.DataFrame({'t':t,'top':x[ot],'share':x.v/t,'hhi':h,'n':n})
B=B.reset_index(drop=True); i=side(B,'d','o'); e=side(B,'o','d'); i.index.names=e.index.names=['network','stage','year','economy']
T=pd.DataFrame({'exports_musd':e.t,'imports_musd':i.t}).fillna(0).join(i[['top','share','hhi','n']].rename(columns={'top':'largest_supplier','share':'largest_supplier_share','hhi':'supplier_hhi','n':'suppliers_with_1pct'}))
T=T[(T.exports_musd>=1)|(T.imports_musd>=1)].reset_index().round(4); T.to_csv(f'{data}/trade_by_economy.csv.gz',index=False)
w=B.groupby(['network','stage','year','o']).v.sum().reset_index(); w['s']=w.v/w.groupby(['network','stage','year']).v.transform('sum'); k=['network','stage','year']
W=w.sort_values('s').groupby(k).tail(1).set_index(k)[['o','s']].rename(columns={'o':'largest_exporter','s':'largest_exporter_share'}); W['world_exports_musd']=w.groupby(k).v.sum(); W['export_hhi']=(w.s**2).groupby([w[x] for x in k]).sum(); W.reset_index().sort_values(k).round(4).to_csv(f'{data}/world_concentration.csv',index=False)
tot=pd.concat([allst.groupby('o').v.sum(),allst.groupby('d').v.sum()],axis=1).sum(axis=1).sort_values(ascending=False); keep=sorted(tot.index[:150]); ix={a:j for j,a in enumerate(keep)}; cov=allst[allst.o.isin(ix)&allst.d.isin(ix)].v.sum()/allst.v.sum(); print('150 economies hold',round(cov,4))
R=[];S=[]
for (n,y),g in allst[allst.o.isin(ix)&allst.d.isin(ix)].groupby(['network','year']):
    M=np.zeros((150,150)); M[g.o.map(ix),g.d.map(ix)]=g.v; on=np.where((M.sum(0)+M.sum(1))>0)[0]; M=M[np.ix_(on,on)]
    d=pd.DataFrame(centralities(M)); d.insert(0,'economy',[keep[j] for j in on]); d.insert(0,'year',y); d.insert(0,'network',n); R.append(d)
    N=len(on); L=int((M>0).sum()); S.append([n,y,N,L,L/N/(N-1),L/N,M.sum()])
r=pd.concat(R); n_=r.groupby(['network','year']).economy.transform('size')
# closeness is left empty for an economy that reaches (or is reached by) fewer than half of the others: with so few links the measure ranks accidents, not position
for q,k_ in(('out_closeness','countries_reached'),('out_closeness_unweighted','countries_reached'),('in_closeness','countries_reached_by'),('in_closeness_unweighted','countries_reached_by')): r.loc[r[k_]<(n_-1)/2,q]=np.nan
r.to_csv(f'{data}/centralities.csv.gz',index=False,float_format='%.6g')
pd.DataFrame(S,columns='network year economies links density average_partners trade_musd'.split()).round(4).to_csv(f'{data}/networks_summary.csv',index=False)
print(len(T),len(W),len(r),T.network.nunique()); z=r[(r.year==2024)&(r.network=='Rare-earth elements')]
for q in ('out_strength_share','out_closeness','out_eigenvector','in_strength_share','in_closeness','in_eigenvector'): print(q,z.nlargest(5,q)[['economy',q]].round(3).values.tolist())
