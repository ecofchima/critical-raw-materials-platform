"""Set 4. Where each material is used.
technologies.csv : material by technology and component, copied from table 13 of the UK 2024 Criticality Assessment (British Geological Survey, OR/24/059, pages 53 and 54)
industries.csv   : material by application and industry, copied from table 4.2 of USGS Open-File Report 2025-1047. The percentage is the part of that US industry's output that uses the material.
uses_summary.csv : counts for each material
Input: uk pdf text (pdftotext -layout), USGS pdf, official_lists.csv, codes.csv"""
import sys,re,pandas as pd,pdfplumber
uk,usgs,repo,data=sys.argv[1:5]
EL={'Al':'Aluminium','Sb':'Antimony','As':'Arsenic','Be':'Beryllium','Bi':'Bismuth','B':'Borates','Cr':'Chromium','Co':'Cobalt','Cu':'Copper','F':'Fluorspar','Ga':'Gallium','Ge':'Germanium','Hf':'Hafnium','In':'Indium','Pb':'Lead','Li':'Lithium','Mg':'Magnesium','Mn':'Manganese','Mo':'Molybdenum','graphite':'Natural graphite','Ni':'Nickel','Nb':'Niobium','P':'Phosphates','Pt':'Platinum-group metals','Pd':'Platinum-group metals','Ir':'Platinum-group metals','Ru':'Platinum-group metals','K':'Potash','Re':'Rhenium','Se':'Selenium','Si':'Silicon','Ag':'Silver','Sr':'Strontium','Ta':'Tantalum','Te':'Tellurium','Sn':'Tin','Ti':'Titanium','W':'Tungsten','U':'Uranium','V':'Vanadium','Zn':'Zinc','Zr':'Zirconium','Sc':'Rare-earth elements'}
OUT={'Fe':'Iron','Au':'Gold','Cd':'Cadmium','S':'Sulphur'}
T='''Electric vehicle batteries|Li-ion batteries|Al, graphite, Co, Cu, F, Fe, Li, Mn, Ni, P, Si
Electric vehicle batteries|Others (Na-ion, solid-state, etc.)|Na, V, Li, Nb, S, Ti
Energy storage systems|Redox-flow batteries|Cu, Fe, S, V
Electric vehicle traction motors|Permanent magnet motors|Al, B, Co, Cu, Fe, REE (Dy, Nd, Pr, Sm Tb), Si, Sr, Zr
Electric vehicle traction motors|Others (alternating current induction motors; wound rotor synchronous motors, etc.)|Al, Cu, Cr, Fe, Mo, Si
Hydrogen electrolysers and fuel cells|Proton exchange membrane|Al, Au, graphite, Co, Cu, Ir, Pt, Pd, Ru, Ti
Hydrogen electrolysers and fuel cells|Others (solid oxide, etc.)|Al, Co, Fe, Mn, Ni, Ir, Sr, REE (Ce, Y), Zr
Photovoltaic cells|Crystalline silicon cells|Ag, Bi, In, Sb, Sn, Si, Ga
Photovoltaic cells|Thin-film cells|Al, Ag, As, Cd, Cu, B, Bi, F, Ga, Ge, Mo, In, Sb, Se, Sn, Si, Te, Zn
Wind turbines|Generator|Al, B, Co, Cu, Fe, REE (Dy, Nd, Pr, Sm Tb), Si, Sr, Zr
Wind turbines|Other components|Al, Pb, Cr, Fe, Mn, Mo, Nb, Ni, Zn
Heat pumps|Compressor; expansion valve; condenser/evaporator|Al, B, Cu, Fe, REE (Dy, Nd, Pr, Tb), Zn
Thermoelectric devices|Thermoelectric generators|Ag, Bi, Ge, Pb, Te
Nuclear energy|Advanced modular reactors; small modular reactors|Ag, Al, B, Cd, Cr, Fe, REE (Gd), Mo, Nb, Ni, In, Sn, Si, Ti, U, Zr
National grid infrastructure|Cables; inverters; transformers|Cu, Al, Fe
Aerospace and defence|Steel and super alloys|Al, Co, Cr, Cu, Fe, Ge, Hf, Mn, Mo, Nb, Ni, Nb, Pb, Pt, Re, Ru, Ti, Ta, Te, V, W, Zr, (Be, Mg, Sc)
Digitisation and electronics|Mobile device batteries|Al, Li, Co, graphite
Digitisation and electronics|Microelectronics and chips|Ag, Au, Cu, Ta, Ni, REE (Dy, Gd, Nd, Pr, Tb), Si, Ga, As, Pd, Ru, Sb, Sn, Pb
Digitisation and electronics|Screens|Al, In, Sn, K, REE (Dy, Eu, Gd, La, Pr, Tb)'''
# check the copy against the last column of the printed table
src=open(uk,errors='replace').read().split('Table 13 Candidate materials')[-1].split('Figure 6 Materials')[0]
from collections import Counter
tok=lambda x:Counter(re.findall(r'\b(?:REE|graphite|[A-Z][a-z]?)\b',x))
A,B=tok('\n'.join(l.split('|')[2] for l in T.split('\n'))),tok('\n'.join(x[58:] for x in src.split('\n')))
B2=tok(src); print('elements in the copy that differ in number from the source:',{k:(v,B2[k]) for k,v in A.items() if B2[k]!=v})
R={}
for l in T.split('\n'):
    t,c,e=l.split('|')
    words=re.findall(r'REE \([^)]*\)|[A-Za-z]+',e)
    for w in words:
        if w.startswith('REE'): m,d='Rare-earth elements',w[5:-1].replace('Sm Tb','Sm, Tb')
        elif w=='Na': continue
        elif w in EL: m,d=EL[w],w
        elif w in OUT: m,d=OUT[w],w
        else: raise SystemExit(w)
        R.setdefault((t,c,m),[]).append(d)
t=pd.DataFrame([[a,b,m,', '.join(dict.fromkeys(d)),0 if m in OUT.values() else 1] for (a,b,m),d in R.items()],columns='technology component material elements on_official_lists'.split())
t['source']='UK 2024 Criticality Assessment, BGS OR/24/059, table 13'; t.to_csv(f'{data}/technologies.csv',index=False)
# industries
MAP={'Alumina':'Aluminium','Aluminum':'Aluminium','Bauxite':'Aluminium','Barite':'Barytes','Beryllium':'Beryllium','Boron':'Borates','Chromite':'Chromium','Chromium chemicals':'Chromium','Chromium ferroalloys':'Chromium','Chromium metal':'Chromium','Graphite, natural':'Natural graphite','Graphite, synthetic':'Artificial graphite','Phosphates':'Phosphates','Phosphate rock':'Phosphates','Potash':'Potash','Rhodium':'Platinum-group metals','Palladium':'Platinum-group metals','Platinum':'Platinum-group metals','Iridium':'Platinum-group metals','Ruthenium':'Platinum-group metals','Rare-earth elements':'Rare-earth elements'}
off=list(pd.read_csv(f'{repo}/data/inputs/official_lists.csv').material)
def mat(c):
    c=c.replace('\u200b','').strip()
    if c in MAP: return MAP[c]
    if c.lower().startswith('rare'): return 'Rare-earth elements'
    for o in off:
        if c.lower().startswith(o.lower()): return o
    return ''
rows=[];com='';cur=None;app='';state='';stop=False
def flush():
    global cur
    if cur and cur['p']: rows.append([com,cur['app'].strip(),cur['i'].strip(),cur['p'],cur['pg']])
    cur=None
with pdfplumber.open(usgs) as pdf:
  for n in range(110,207):
    pg=pdf.pages[n-1]; W=pg.extract_words(x_tolerance=1.5,extra_attrs=['fontname']); L={}
    for w in W: w['text']=w['text'].replace('\u200b',''); L.setdefault(round(w['bottom']/2),[]).append(w)
    ks=[]; 
    for k in sorted(L):
        if ks and k-ks[-1][0]<=1: ks[-1][1].extend(L[k])
        else: ks.append([k,L[k]])
    body=False
    # odd and even pages have a different left margin; the header words 'Application' and 'category' fix it
    hx=[w['x0'] for w in W if w['text']=='Application' and 'Bold' in w['fontname']]; sh=(min(hx)-54) if hx else 0
    for w in W: w['x0']-=sh
    for _,l in ks:
        l.sort(key=lambda w:w['x0']); tx=' '.join(w['text'] for w in l)
        if tx.startswith('of output') or tx=='of output' or 'of output' in tx and 'Bold' in l[0]['fontname']: body=True; continue
        if not body: continue
        if tx.startswith('References Cited'): stop=True;break
        if 'Bold' in l[0]['fontname']: continue
        if l[0]['x0']>200 and 'ondensed' in l[0]['fontname']:
            c=tx.replace('—Continued','').strip()
            if c!=com: flush(); com=c; app=''
            continue
        A=[w for w in l if w['x0']<140]; I=[w for w in l if 140<=w['x0']<240]; Pc=[w for w in l if 240<=w['x0']<280]
        if A and A[0]['x0']<51:
            ap=' '.join(w['text'] for w in A)
            flush(); app=ap
        elif A: 
            app+=' '+' '.join(w['text'] for w in A)
            if cur: cur['app']=app
        if I and I[0]['x0']<151:
            flush(); cur=dict(app=app,i='',p='',pg=n)
        if cur is None and I: cur=dict(app=app,i='',p='',pg=n)
        if I: cur['i']+=' '+' '.join(w['text'] for w in I)
        if Pc and cur and not cur['p']: cur['p']=Pc[0]['text']
        if cur: cur['app']=app
    if stop: break
flush()
o=pd.DataFrame(rows,columns='usgs_commodity application industry percent_of_industry_output pdf_page'.split())
o['bea_code']=o.industry.str.extract(r'\[([0-9A-Z]{6})\]')[0]; o['industry']=o.industry.str.replace(r'\s*\[.*','',regex=True).str.replace('- ','-'); o['application']=o.application.str.replace('—Continued','').str.replace(' Continued','')
o.insert(0,'material',o.usgs_commodity.map(mat)); fx=lambda x:re.sub(r'([—-]) ',r'\1',re.sub(r'-([a-z]) ([a-z])',r'-\1\2',x))
for c in('application','industry','usgs_commodity'): o[c]=o[c].map(fx)
o['industry']=o.industry.str.replace('manufactur-ing','manufacturing').str.replace('manu-facturing','manufacturing').str.replace('refrac-tory','refractory').str.replace('equip -ment','equipment')
o['source']='USGS Open-File Report 2025-1047, table 4.2'
o.to_csv(f'{data}/industries.csv',index=False)
print(len(o),'rows; no code:',o.bea_code.isna().sum(),'; not on the lists:',sorted(o[o.material==''].usgs_commodity.unique())); print('odd percent',o[~o.percent_of_industry_output.str.match(r'^<?[\d.]+$')].to_string())
print(o.groupby('material').agg(industries=('bea_code','nunique'),rows=('bea_code','size')).T.to_string())
# summary: how widely each material is used
lists=pd.read_csv(f'{repo}/data/inputs/official_lists.csv').set_index('material')
o=o[o.material!='']; o['pct']=o.percent_of_industry_output.astype(float)
nt=t.technology.nunique(); s=[]
for m in list(lists.index)+['Artificial graphite']:
    a=t[t.material==m]; b=o[o.material==m]
    top=b.sort_values('pct',ascending=False).drop_duplicates('bea_code').head(3)
    s.append([m,a.technology.nunique(),nt,'; '.join(a.technology.unique()),b.bea_code.nunique(),'; '.join(f'{r.industry} ({r.pct:g}%)' for r in top.itertuples()),
      'The USGS table links all of this metal to the industry that makes its first products, so the count is too low' if m in('Aluminium','Copper') else '' if len(b) else 'Not in the USGS table'])
pd.DataFrame(s,columns='material technologies_using_it technologies_in_source technologies direct_us_industries industries_with_largest_share note'.split()).to_csv(f'{data}/uses_summary.csv',index=False)
# material codes behind each technology, so that trade can be drawn for any technology
c=pd.read_csv(f'{data}/codes.csv',dtype=str); x=t[t.on_official_lists==1][['technology','material']].drop_duplicates().merge(c[['material','hs2007','stage','shared_code']],on='material'); x.to_csv(f'{data}/technology_codes.csv',index=False)
print(pd.DataFrame(s)[[0,1,4]].to_string())
