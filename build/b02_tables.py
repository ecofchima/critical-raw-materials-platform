"""Step 2. Every other table of the site.

Usage: python3 b02_tables.py DATASET_DIR MCS2026.pdf      (needs pdftotext; the PDF is at https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf)
Writes site/data/materials.json (profiles, official lists, USGS text), reserves.csv, lists.csv, restrictions.csv, laws.csv, technology_parts.csv, library.csv, glossary.csv
"""
import sys,re,json,subprocess,hashlib,shutil
from pathlib import Path
import pandas as pd
DS,PDF=Path(sys.argv[1]),Path(sys.argv[2]); H=Path(__file__).resolve().parents[1]; O=H/'site/data'; I=H/'inputs'
slug=lambda m:re.sub(r'[^a-z0-9]+','-',m.lower()).strip('-')
SHA='595e6e66674236dea40125a03eb1ea6b347f331c0bcf3411a1e77eba53c0d391'; assert hashlib.sha256(PDF.read_bytes()).hexdigest()==SHA,'not the edition of the summaries used here'
pages=subprocess.run(['pdftotext','-layout',str(PDF),'-'],capture_output=True,text=True,check=True).stdout.split('\f')
MCS=json.load(open(I/'mcs_pages.json'))
HEAD=[('uses','Domestic Production and Use'),('x','Salient Statistics'),('recycling','Recycling'),('x','Import Sources'),('x','Tariff'),('x','Depletion Allowance'),('x','Government Stockpile'),('x','Events, Trends, and Issues'),('x','World [^\n:]*(?:Production|Reserves|Capacity)[^\n:]*'),('resources','World Resources'),('substitutes','Substitutes')]
def usgs(p):
    """Four paragraphs of one commodity, word for word. Footnote numbers at the start and line breaks are removed."""
    x=re.sub(r'\n\s*(Prepared by|U\.S\. Geological Survey, Mineral)[^\n]*','\n',pages[p-1]+'\n'+pages[p]); pos=[]
    for k,h in HEAD:
        g=re.search(r'(?m)^\s*'+h+r'\s*:?\s*(?:\d[\d, ]*)?\s*[:—\-]',x)
        if g: pos.append((g.start(),g.end(),k))
    pos.sort(); d={}
    for i,(a,b,k) in enumerate(pos):
        if k=='x': continue
        s=x[b:pos[i+1][0] if i+1<len(pos) else len(x)]; s=re.split(r'\n\s*e\s*\n?\s*Estimated|\n\s*e\s*Estimated|\n\s*Import Sources|\n\s*See Appendix C|\n\s*1\s*\n',s)[0]
        s=re.sub(r'\s+',' ',re.sub(r'-\n\s*','-',s)).strip(); s=re.sub(r'^\d+(, ?\d+)*\s+(?=[A-Z])','',s); s=re.split(r' (?:Import Sources \(|See Appendix C)',s)[0]
        s=re.split(r' \d+ CESIUM| One metric ton \(1,000 kilograms\)',s)[0]; s=re.sub(r'(?<=[a-z%]\.)\d{1,2}$','',s); s=re.sub(r'\s+(?:\d|e)$','',s)
        d[k]=s
    return d
L=pd.read_csv(DS/'data/inputs/official_lists.csv',dtype=str,keep_default_na=False).set_index('material')
P={};cur=None
for l in open(I/'material_profiles.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    if l[0]=='@':
        n,s,z,k=l[2:].split('|'); cur=P[n]=dict(name=n,slug=slug(n),symbol=s,z=[int(i) for i in z.split(',')],kind=k,steps=[])
    else:
        k,v=l.split(': ',1); a=v.split('|')
        if k=='step': cur['steps'].append(dict(name=a[0],text=a[1],src=a[2]))
        else: cur[k]=dict(text=a[0],src=a[1])
assert set(P)==set(L.index),set(P)^set(L.index)
for n,m in P.items():
    m['lists']={k:int(L.loc[n,c]=='x') for k,c in dict(US='usgs_2025',EU='eu_2024',Japan='japan_2026',Korea='korea_38',Korea51='korea_51').items()}
    m['usgs']=[dict(page=p,**usgs(p)) for p in MCS.get(n,[])]
json.dump(list(P.values()),open(O/'materials.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
r=pd.read_csv(I/'from_study/production_reserves.csv',dtype=str,keep_default_na=False); r.to_csv(O/'reserves.csv',index=False)
# export limits: one row per material, country, year and measure, with the number of codes
MN=dict(M1='export tax',M2='export surtax',M3='export quota',M4='export ban',M5='fiscal tax on exports',M6='licence',M7='minimum price',M8='dual pricing',M9='VAT rebate cut',M10='customs point limits',M11='approved exporters list',M12='domestic sales obligation',M13='captive mining',M14='other measure')
R=pd.read_csv(DS/'report/results/oecd_restrictions_long.csv.gz',dtype=str); cm=pd.read_csv(O/'codes.csv',dtype=str); cm=cm[cm.origin!='Added by the study']
x=R[['iso3','hs2007','year','measure']].drop_duplicates().merge(cm[['hs2007','material']],on='hs2007'); x['measure']=x.measure.map(MN); assert x.measure.notna().all()
x=x.groupby(['material','iso3','year','measure']).hs2007.agg(lambda s:' '.join(sorted(set(s)))).reset_index(); x.to_csv(O/'restrictions.csv',index=False)
# laws and lists, from the study
g=pd.read_csv(DS/'report/results/cepii_agreements_2021.csv'); g.groupby('iso3_o').iso3_d.agg(' '.join).rename('partners').reset_index().rename(columns={'iso3_o':'iso3'}).to_csv(O/'agreements.csv',index=False)
for f in('industries','technologies','laws','list_counts','uses_summary'): shutil.copy(I/f'from_study/{f}.csv',O/f'{f}.csv')
n=pd.read_csv(DS/'data/final/countries.csv',dtype=str,keep_default_na=False).drop_duplicates('code').set_index('code').name; a=pd.read_csv(DS/'data/inputs/flow_adjustments.csv',dtype=str)
for k in('exporter','importer'): a[k]=a[k].str.zfill(3).map({c.zfill(3):v for c,v in n.items()})
assert a.notna().all().all(); a.rename(columns={'hs2007':'code_not_counted','use_instead':'code_counted'}).drop(columns='action').to_csv(O/'double_cargoes.csv',index=False)
for f in('prices','where_traded','home_resources'): shutil.copy(I/f'from_study/{f}.csv',O/f'{f}.csv')
h=pd.read_csv(I/'from_study/chain_spread.csv.gz',keep_default_na=False); h.to_csv(O/'chain_spread.csv',index=False)
# the 150 economies of the networks
x=pd.read_csv(I/'from_study/centralities.csv.gz',keep_default_na=False); pd.DataFrame({'economy':sorted(x.economy.unique())}).to_csv(O/'network_economies.csv',index=False)
q=pd.read_csv(I/'from_study/references.csv',keep_default_na=False); rows=q[~q.change.str.startswith('REMOVE')]; rows=rows.rename(columns={'full':'reference','url':'link'})[['key','short','reference','link']]; rows.to_csv(O/'library.csv',index=False)
for f in ('technology_parts','technology_steps','glossary'): shutil.copy(I/f'{f}.csv',O/f'{f}.csv')
# inputs of the export-limit scenario and the test against past events, from the study
for f in('scenario_steps','scenario_supply','past_events_test'): shutil.copy(I/f'from_study/{f}.csv',O/f'{f}.csv')
sf=pd.read_csv(I/'from_study/scenario_flows.csv.gz',keep_default_na=False); sf=sf[(sf.tonnes>0)|(sf.value_musd>0)]; sf.to_csv(O/'scenario_flows.csv',index=False)
print(len(P),'materials,',len(r),'production and reserve rows,',len(x),'export limit rows,',len(rows),'references')
