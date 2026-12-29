"""Test of the price method on past export restrictions. Every event for which both the lost quantity and the price are published is kept, also when the method fails.
Input: past_events.csv, elasticities.csv, flows.parquet. Output: past_events_test.csv"""
import sys,pandas as pd; sys.path.insert(0,sys.path[0]); from price_method import low,high
inp,repo,out=sys.argv[1:4]
E=pd.read_csv(f'{inp}/past_events.csv'); EL=pd.read_csv(f'{inp}/elasticities_usgs.csv').set_index('usgs_row')
f=pd.read_parquet(f'{repo}/data/final/flows.parquet',filters=[('exporter_iso3','==','CHN')])
C={'Rare-earth elements':{'280530':1,'284610':1,'284690':1},'Antimony':{'811010':1,'282580':.835},'Natural graphite':{'250410':1,'250490':1},'Bismuth':{'810600':1}}
def q(m,ys):
    g=f[f.hs2007.isin(C[m])&f.year.isin(ys)]; t=(g.quantity_t_adjusted*g.hs2007.map(C[m])).sum()/len(ys); return t,g.value_kusd_adjusted.sum()/len(ys)
R=[]
for e in E.itertuples():
    d=e._asdict(); es,ed=EL.loc[e.elasticity_row,['supply_elasticity','demand_elasticity']]
    a,b,p0,p1=e.quantity_before,e.quantity_after,e.price_before,e.price_after
    if e.loss_method=='BACI':
        ys=[2008,2009] if 'mean' in e.baseline else [int(e.baseline)]
        a,va=q(e.material,ys); b,vb=q(e.material,[int(e.year)])
        if p0=='BACI': p0,p1=va/a,vb/b
    p0,p1=float(p0),float(p1); obs=p1/p0-1
    r=dict(id=e.id,event=e.event,material=e.material,economy=e.restricting_economy,baseline=e.baseline,year=e.year,elasticity_row=e.elasticity_row,supply_elasticity=es,demand_elasticity=ed,quantity_before=a,quantity_after=b,world_supply_before=e.world_supply_before,unit=e.unit,price_before=round(p0,2),price_after=round(p1,2),price_unit=e.price_unit,observed_price_change=obs)
    if e.loss_method=='not measured': r.update(share_of_world_supply_lost=None,low=None,high=None,result='cannot be tested: the lost quantity is not published')
    else:
        n=(a-b)/e.world_supply_before; l,h=low(n,es,ed)-1,high(n,ed)-1
        r.update(share_of_world_supply_lost=n,low=l,high=h,result='inside the range' if l<=obs<=h else 'price rose more than the range' if obs>h else 'price rose less than the range' if obs>0 else 'price did not rise')
    r.update(quantity_source=e.quantity_source,price_source=e.price_source,note=e.note); R.append(r)
o=pd.DataFrame(R); o.to_csv(f'{out}/past_events_test.csv',index=False)
print(o[['id','share_of_world_supply_lost','low','high','observed_price_change','result']].round(3).to_string()); print(o.result.value_counts())
