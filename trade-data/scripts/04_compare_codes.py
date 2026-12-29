"""Step 4. Match the USGS codes to HS2007 and compare them with the earlier mapping.

Writes data/derived/code_comparison.csv, data/derived/us_code_conversion.csv
and outputs/proposed_code_map_hs2007.csv.
"""
import collections
import csv
import glob
import json
import re

import openpyxl

from config import DERIVED, INPUTS, OUT, RAW

desc={}
for r in csv.DictReader(open(RAW / 'product_codes_HS07_V202601.csv')):
    r=list(r.values());desc[r[0].zfill(6)]=r[1]
c22=collections.defaultdict(list)
wb=openpyxl.load_workbook(RAW / 'hs2022_hs2007.xlsx',read_only=True)
for a,b,r in list(wb.worksheets[1].iter_rows(values_only=True))[2:]: c22[str(a).zfill(6)].append((str(b).zfill(6),r))
conv={str(r[0]).zfill(6):str(r[1]).zfill(6) for r in list(wb.worksheets[0].iter_rows(values_only=True))[1:]}
mcs={'ALUMINUM1':'Aluminium','BAUXITE AND ALUMINA1':'Aluminium','BARITE':'Barytes','BORON':'Borates','CESIUM':'Caesium','PHOSPHATE ROCK':'Phosphates','GRAPHITE (NATURAL)':'Natural graphite','NIOBIUM (COLUMBIUM)':'Niobium','RARE EARTHS1':'Rare-earth elements','RARE EARTHS (HEAVY)1':'Rare-earth elements','SCANDIUM1':'Rare-earth elements','YTTRIUM1':'Rare-earth elements','MAGNESIUM COMPOUNDS1':'Magnesium','MAGNESIUM METAL1':'Magnesium','TITANIUM AND TITANIUM DIOXIDE1':'Titanium','TITANIUM MINERAL CONCENTRATES1':'Titanium','FELDSPAR AND NEPHELINE SYENITE':'Feldspar','HELIUM AND RARE GASES':'Helium'}
for x in 'ANTIMONY ARSENIC BERYLLIUM BISMUTH CHROMIUM COBALT COPPER FLUORSPAR GALLIUM GERMANIUM INDIUM LEAD LITHIUM MANGANESE MOLYBDENUM NICKEL POTASH RHENIUM RUBIDIUM SELENIUM SILICON SILVER STRONTIUM TANTALUM TELLURIUM THALLIUM TIN TUNGSTEN VANADIUM ZINC'.split(): mcs[x]=x.capitalize()
P=collections.defaultdict(lambda:collections.defaultdict(set)) # (mat)->hs22->{(src,code,item)}
for r in csv.DictReader(open(DERIVED / 'mcs2026_tariff.csv')):
    c,i,h=r['commodity'],re.split(r'\s{4,}',r['item'])[0],r['hts']
    if c=='ZIRCONIUM AND HAFNIUM': m='Hafnium' if h.startswith('8112.3') else 'Zirconium'
    else: m=mcs.get(c)
    if not m or h.startswith(('2529.30','2804.21')): continue
    d=h.replace('.','')
    if d=='7403000000':
        for k in '740311 740312 740313 740319 740321 740322 740329'.split(): P[m][k].add(('MCS',h,i))
        continue
    P[m][d[:6]].add(('MCS',h,i))
for h in '7110.11.0010 7110.11.0020 7110.11.0050 7110.19 7110.21 7110.29 7110.31 7110.39 7110.41.0010 7110.41.0020 7110.41.0030 7110.49.0010 7118.90.0020 7112.92.0100'.split(): P['Platinum-group metals'][h.replace('.','')[:6]].add(('MCS',h,'PGM footnote 2'))
REE='Cerium Dysprosium Erbium Europium Gadolinium Holmium Lanthanum Lutetium Neodymium Praseodymium Samarium Terbium Thulium Ytterbium Yttrium Scandium'.split()
PGM='Iridium Palladium Platinum Rhodium Ruthenium'.split()
unm=set()
allm=set(mcs.values())|{'Hafnium','Zirconium'}
for r in csv.DictReader(open(DERIVED / 'ofr_table21.csv')):
    if r['side']=='export': continue
    n=r['commodity'];w=n.split()[0].strip(',')
    m='Rare-earth elements' if w in REE else 'Platinum-group metals' if w in PGM else {'Chromite':'Chromium','Alumina':'Aluminium','Aluminum':'Aluminium','Bauxite':'Aluminium','Barite':'Barytes','Graphite':'Natural graphite','Boron':'Borates'}.get(w,w)
    if m not in allm and m!='Platinum-group metals': unm.add(n);continue
    if n=='Lead' or 1: P[m][r['code'][:6]].add(('OFR',r['code'],n))
print('USGS names left out on purpose:',sorted(unm))
O=collections.defaultdict(set)
ren={'PMG (Platinum Metal Group)':'Platinum-group metals'}
allO=collections.defaultdict(set)
for r in csv.DictReader(open(DERIVED / 'previous_mapping.csv')):
    for k in r['HSCodes'].split(', '): O[ren.get(r['crm_gp'],r['crm_gp'])].add(k);allO[k].add(ren.get(r['crm_gp'],r['crm_gp']))
# HTS leaf lines
leaf=collections.defaultdict(dict)
for f in glob.glob(str(RAW / 'hts_*.json')):
    for r in json.load(open(f)):
        d=(r['htsno'] or '').replace('.','')
        if len(d)==10: leaf[d[:6]][d]=r['description']
        elif len(d)==8: leaf[d[:6]].setdefault(d+'~',r['description'])
for k,v in leaf.items():
    for d in [d for d in v if d.endswith('~')]:
        if any(x!=d and x.startswith(d[:-1]) for x in v): del v[d]
CR=[r['material'] for r in csv.DictReader(open(INPUTS / 'official_lists.csv'))]
OVR={r['hs2022']:r['hs2007_used'] for r in csv.DictReader(open(INPUTS / 'hs_conversion_overrides.csv'))}
rows=[];nomap=[]
for m in CR:
    u07=collections.defaultdict(set)
    for k,s in P[m].items():
        t=c22.get(k)
        if not t:
            if k in desc: t=[(k,'')]   # code already HS2007-form (older HTS)
            else: nomap.append((m,k,s));continue
        # official conversion target (single)
        t=[(OVR.get(k,conv.get(k,t[0][0])),'')]
        for h,_ in t: u07[h]|={(a,b,c,k) for a,b,c in s}
    for h in sorted(set(u07)|O[m]): rows.append((m,h,h in O[m],u07.get(h,set())))
assert not nomap,nomap
# Conversion overrides, decisions and trade values
dec={(r['material'],r['hs2007']):r for r in csv.DictReader(open(INPUTS / 'code_decisions.csv'))}
V={(r['k'],int(r['yr'])):float(r['v'])/1e6 for r in csv.DictReader(open(DERIVED / 'baci_hs6_totals.csv'))}  # USD billion
have={(m,h) for m,h,*_ in rows}
for (m,h),r in dec.items():      # codes added from the HS text alone (uranium)
    if r['decision']=='Add' and (m,h) not in have: rows.append((m,h,False,set()))
rows.sort(key=lambda r:(CR.index(r[0]),r[1]))
def status(m,h,o,u):
    d=dec.get((m,h),{}).get('decision')
    if d=='Keep, with a note': return 'Keep, with a note'
    if o: return 'Confirmed' if u else 'Keep (OECD only)'
    return 'Add' if d=='Add' else 'Residual, do not use'
KEPT=('Confirmed','Keep (OECD only)','Add','Keep, with a note')
P=[(m,h,o,u,status(m,h,o,u)) for m,h,o,u in rows]
used=collections.defaultdict(list)
for m,h,o,u,s in P:
    assert h in desc,(m,h)
    if s in KEPT: used[h].append(m)
def lines(u,m):
    # US tariff lines assigned to the material / all US lines in the same HS2022 code(s)
    t=n=0
    for k in {k for *_,k in u}:
        a=leaf.get(k,{}); t+=len(a)
        cs={re.sub(r'\D','',c) for s,c,i,kk in u if kk==k}
        n+=sum(any(d.rstrip('~').startswith(c.rstrip('0') if len(c)<10 else c) or d.rstrip('~')==c for c in cs) for d in a)
    return f'{n} of {t}' if t and n else ''
lists={r['material']:r for r in csv.DictReader(open(INPUTS / 'official_lists.csv'))}
L6=['usgs_2025','eu_2024','japan_2026','korea_38','korea_51','cmi_2025']
j=lambda u,src:'; '.join(sorted({c for a,c,*_ in u if a==src}))
with open(DERIVED / 'code_comparison.csv','w',newline='') as f, open(OUT / 'proposed_code_map_hs2007.csv','w',newline='') as g, open(DERIVED / 'us_code_conversion.csv','w',newline='') as q:
    a,b,c=csv.writer(f),csv.writer(g),csv.writer(q)
    a.writerow('material,hs2007,description,in_oecd,mcs_codes,status,ofr_codes,us_lines,n_sharing,shared_with,value_2022_bn,value_2024_bn,note'.split(','))
    b.writerow('material,hs2007,description,status,in_oecd,in_usgs_mcs2026,in_usgs_ofr2025_1047,n_materials_sharing,shared_with'.split(',')+L6)
    c.writerow('material,source,pdf_page,code,item,hs2022,hs2007,un_correlation'.split(','))
    page={r['hts']:r['pdf_page'] for r in csv.DictReader(open(DERIVED / 'mcs2026_tariff.csv'))}
    for m,h,o,u,s in P:
        kept=s in KEPT;sh=[x for x in used[h] if x!=m] if kept else []
        a.writerow([m,h,desc[h],'x' if o else '',j(u,'MCS'),s,j(u,'OFR'),lines(u,m),max(1,len(used[h])) if kept else 1,', '.join(sh),round(V.get((h,2022),0),4),round(V.get((h,2024),0),4),dec.get((m,h),{}).get('reason','')])
        b.writerow([m,h,desc[h],s,'OECD Annex 2' if o else '','USGS MCS 2026' if j(u,'MCS') else '','USGS OFR 2025-1047' if j(u,'OFR') else '',len(used[h]) if kept else 0,'; '.join(sh)]+[lists[m][x] for x in L6])
        for src,code,item,k in sorted(u):
            c.writerow([m,{'MCS':'MCS 2026','OFR':'OFR 2025-1047'}[src],page.get(code,'') if src=='MCS' else '',code,item,k,h,'; '.join(f'{x} ({t})' for x,t in c22.get(k,[])) or 'Code already in HS2007 form'])
print(len(P),'pairs',dict(collections.Counter(p[4] for p in P)))
