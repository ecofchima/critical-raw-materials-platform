"""Can the raw material be mined at home? For every economy and material: is there published mine output or a published reserve (USGS 2026)?
No row in the USGS table is not proof of absence: small producers are inside "other countries". The result is therefore "published" or "not published".
Output: home_resources.csv"""
import sys,pandas as pd
data=sys.argv[1]; EU=set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
p=pd.read_csv(f'{data}/production_reserves.csv'); q=p[(p.row_type=='country')&p.measure.isin(['mine','refinery','reserves'])].copy(); q['withheld']=q.qualifier.fillna('').str.contains('withheld|included'); q['large']=q.qualifier.fillna('').str.contains('large|small')
q=pd.concat([q,q[q.iso3.isin(EU)].assign(iso3='EU')]); R=[]
has=set(p[p.row_type!='no world table'].material)
for (m,i),g in q.groupby(['material','iso3']):
    mi=g[(g.measure=='mine')]; re=g[g.measure=='reserves']; rf=g[g.measure=='refinery']; y=lambda d:(d.value.fillna(0)>0).any() or d.withheld.any() or d.large.any()
    R.append([m,i,'yes' if y(mi) else 'not published','yes' if y(re) else 'not published','yes' if y(rf) else 'not published','yes' if y(mi) or y(re) else 'no published resource'])
o=pd.DataFrame(R,columns='material economy mine_output reserves refinery_output raw_material_at_home'.split()); o.to_csv(f'{data}/home_resources.csv',index=False)
print(len(o)); print(o[o.economy.isin(['EU','USA','CHN','MEX','JPN','TWN','S19'])].groupby(['economy','raw_material_at_home']).size())
print(o[o.economy.isin(['MEX','JPN'])].to_string())
