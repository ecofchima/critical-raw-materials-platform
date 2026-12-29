"""Set 3. Inputs and results of the scenario "one supplier stops selling to one economy".
A step is used only where the same product has published output by country, so that trade and output can be compared.
  NI = yearly quantity the economy buys from the supplier (mean of 2022 to 2024), after subtracting what it sells to that supplier
  S  = world output outside the supplier (USGS, 2024)
  n  = NI / (NI + S); price range from price_method.py
Outputs: scenario_steps.csv, scenario_supply.csv, scenario_flows.csv.gz, scenario_results.csv"""
import sys,pandas as pd,numpy as np; sys.path.insert(0,sys.path[0]); from price_method import low,high
inp,repo,data=sys.argv[1:4]
S=pd.read_csv(f'{inp}/scenario_steps.csv',dtype={'hs2007':str,'contents':str}); EL=pd.read_csv(f'{inp}/elasticities_usgs.csv').set_index('usgs_row'); P=pd.read_csv(f'{data}/production_reserves.csv')
LME={2022:8822,2023:8490,2024:9142}
EU='AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split()
codes=sorted({c for r in S.hs2007 for c in r.split(';')})
f=pd.read_parquet(f'{repo}/data/final/flows.parquet',filters=[('year','>=',2022),('year','<=',2024),('hs2007','in',codes)])
f['q']=f.quantity_t_adjusted; f.loc[f.quantity_flag.astype(str).str.contains('error',case=False),'q']=np.nan
F=[];SU=[];R=[];ST=[]
for s in S.itertuples():
    cs=s.hs2007.split(';'); g=f[f.hs2007.isin(cs)].copy()
    if s.contents=='value/price': g['t']=g.value_kusd_adjusted*1000/g.year.map(LME)
    else: g['t']=g.q*g.hs2007.map(dict(zip(cs,map(float,s.contents.split(';')))))
    nq=g.t.isna(); miss=g.value_kusd_adjusted[nq].sum()/g.value_kusd_adjusted.sum()
    a=g.groupby(['exporter_iso3','importer_iso3']).agg(tonnes=('t','sum'),value_musd=('value_kusd_adjusted','sum')).reset_index(); a.tonnes/=3; a.value_musd/=3000
    a.insert(0,'step',s.step); F.append(a)
    p=P[(P.material==s.production_material)&(P.detail==s.production_detail)&(P.measure==s.production_measure)&(P.year==2024)].copy(); p['tonnes']=p.value*s.production_to_tonnes
    assert len(p)>4,s.step
    for r in p[p.row_type!='world total'].itertuples(): SU.append([s.step,r.iso3 if isinstance(r.iso3,str) else '',r.country_as_printed,r.tonnes,r.qualifier])
    e=EL.loc[s.elasticity_row]; W=p[p.row_type!='world total'].tonnes.sum(); wt=p[p.row_type=='world total'].tonnes.iloc[0]
    ST.append([s.step,s.material,s.hs2007,s.contents,s.unit,s.elasticity_row,e.supply_elasticity,e.demand_elasticity,f'USGS MCS 2026, page {int(p.mcs2026_pdf_page.iloc[0])}, {s.production_measure} output 2024',W,wt,round(miss,4),s.note if isinstance(s.note,str) else ''])
    out=p.set_index('iso3').tonnes; m=a[a.tonnes>0]
    for eco in ['EU','USA','CHN','MEX','JPN','KOR','S19','IND','CAN','BRA']:
        mem=EU if eco=='EU' else [eco]
        im=m[m.importer_iso3.isin(mem)&~m.exporter_iso3.isin(mem)].groupby('exporter_iso3')[['tonnes','value_musd']].sum()
        ex=m[m.exporter_iso3.isin(mem)&~m.importer_iso3.isin(mem)].groupby('importer_iso3').tonnes.sum()
        if im.empty: continue
        for sup in im.value_musd.sort_values(ascending=False).index[:3]:
            ni=im.tonnes[sup]-ex.get(sup,0); o=out.get(sup,0); o=0 if pd.isna(o) else o; rest=W-o
            fl=[]
            if o==0: fl.append('supplier has no published output: it may resell')
            elif ni>o: fl.append('buys more than the supplier produces: part is resold')
            if ni<=0: n=0;fl.append('the economy sells more to this supplier than it buys')
            else: n=ni/(ni+rest)
            R.append([s.step,eco,sup,im.value_musd[sup]/im.value_musd.sum(),im.value_musd.sum(),ni,rest,n,low(n,e.supply_elasticity,e.demand_elasticity)-1,high(n,e.demand_elasticity)-1,'; '.join(fl)])
pd.concat(F).round({'tonnes':3,'value_musd':4}).to_csv(f'{data}/scenario_flows.csv.gz',index=False)
pd.DataFrame(SU,columns='step iso3 country_as_printed tonnes_2024 qualifier'.split()).to_csv(f'{data}/scenario_supply.csv',index=False)
st=pd.DataFrame(ST,columns='step material hs2007 content_factor unit usgs_elasticity_row supply_elasticity demand_elasticity supply_base sum_of_rows printed_world_total share_of_trade_value_without_tonnes note'.split()); st.to_csv(f'{data}/scenario_steps.csv',index=False)
r=pd.DataFrame(R,columns='step economy supplier supplier_share_of_import_value imports_musd net_imports_tonnes output_outside_supplier_tonnes share_of_supply_lost price_change_low price_change_high flag'.split()); r.to_csv(f'{data}/scenario_results.csv',index=False)
pd.set_option('display.width',250); print(st.iloc[:,[0,9,10,11]].to_string()); t=r.sort_values('imports_musd').groupby(['step','economy']).head(1)
x=r[r.duplicated(['step','economy'])==False]; print(x[x.economy.isin(['EU','USA','CHN','MEX','JPN'])].drop(columns='imports_musd').round(3).to_string())
