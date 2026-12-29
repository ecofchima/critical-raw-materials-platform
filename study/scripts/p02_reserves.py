"""Set 2. World production, capacity and reserves, copied from the world tables of the USGS Mineral Commodity Summaries 2026.
Input : the PDF (https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf), countries.csv.  Output: production_reserves.csv, production_reserves_check.csv
Small raised footnote numbers are removed by font size, never by editing the figures. The check file compares the sum of the rows with the printed world total."""
import sys,re,subprocess,pandas as pd,pdfplumber
sys.path.insert(0,sys.path[0]); from mcs_words import lines
pdfp,cty,out=sys.argv[1:4]; pdf=pdfplumber.open(pdfp); H=1
# page: [(material, detail, [(right edge, measure, year, unit, estimated column)])]
def C(*a): return list(a)
kt='thousand t';t='t'
S={45:('Aluminium','primary aluminium smelting',C((263,'refinery',2024,kt,0),(326,'refinery',2025,kt,1),(462,'capacity',2024,kt,0),(535,'capacity',2025,kt,1))),
55:('Aluminium','alumina; bauxite',C((256,'refinery',2024,kt,0),(315,'refinery',2025,kt,1),(376,'mine',2024,'thousand dry t',0),(432,'mine',2025,'thousand dry t',1),(557,'reserves',2025,'thousand dry t',0))),
47:('Antimony','antimony content',C((307,'mine',2024,t,0),(355,'mine',2025,t,1),(531,'reserves',2025,t,0))),
49:('Arsenic','arsenic trioxide, gross weight',C((329,'refinery',2024,t,1),(396,'refinery',2025,t,1),(499,'capacity',2025,t,1))),
53:('Barytes','barite',C((307,'mine',2024,kt,1),(361,'mine',2025,kt,1),(540,'reserves',2025,kt,0))),
57:('Beryllium','beryllium content',C((238,'mine',2024,t,0),(301,'mine',2025,t,1))),
59:('Bismuth','bismuth metal',C((329,'refinery',2024,t,1),(383,'refinery',2025,t,1),(514,'capacity',2025,t,0))),
61:('Borates','all forms',C((302,'mine',2024,kt,1),(382,'mine',2025,kt,1),(535,'reserves',2025,kt,0))),
71:('Chromium','mine: marketable chromite ore, gross weight; reserves: ore and Cr2O3 content',C((301,'mine',2024,kt,0),(360,'mine',2025,kt,1),(436,'reserves_ore',2025,kt,0),(513,'reserves',2025,'thousand t Cr2O3',0))),
75:('Cobalt','cobalt content',C((307,'mine',2024,t,1),(361,'mine',2025,t,1),(526,'reserves',2025,t,0))),
77:('Copper','copper content',C((234,'mine',2024,kt,0),(292,'mine',2025,kt,1),(378,'refinery',2024,kt,0),(436,'refinery',2025,kt,1),(542,'reserves',2025,kt,0))),
83:('Feldspar','feldspar and nepheline syenite',C((325,'mine',2024,kt,1),(379,'mine',2025,kt,1),(544,'reserves',2025,kt,0))),
85:('Fluorspar','mine: gross weight; reserves: 100% calcium fluoride',C((320,'mine',2024,kt,1),(374,'mine',2025,kt,1),(517,'reserves',2025,'thousand t CaF2',0))),
87:('Gallium','primary low-purity gallium',C((333,'refinery',2024,'kg',0),(383,'refinery',2025,'kg',1),(514,'capacity',2025,'kg',0))),
97:('Natural graphite','natural graphite',C((301,'mine',2024,t,0),(364,'mine',2025,t,1),(555,'reserves',2025,t,0))),
101:('Helium','helium',C((183,'mine',2024,'million m3',0),(214,'mine',2025,'million m3',1),(269,'reserves',2025,'million m3',0))),
103:('Indium','indium metal',C((324,'refinery',2024,t,0),(391,'refinery',2025,t,1),(537,'capacity',2025,t,1))),
119:('Lead','lead content',C((316,'mine',2024,kt,0),(370,'mine',2025,kt,1),(535,'reserves',2025,kt,0))),
123:('Lithium','lithium content',C((319,'mine',2024,t,1),(385,'mine',2025,t,1),(526,'reserves',2025,t,0))),
125:('Magnesium','magnesite, gross weight',C((307,'mine',2024,kt,1),(361,'mine',2025,kt,1),(531,'reserves',2025,kt,0))),
127:('Magnesium','primary magnesium metal',C((329,'refinery',2024,kt,1),(383,'refinery',2025,kt,1),(514,'capacity',2025,kt,1))),
129:('Manganese','manganese content',C((330,'mine',2024,kt,0),(383,'mine',2025,kt,1),(561,'reserves',2025,kt,0))),
135:('Molybdenum','molybdenum content',C((333,'mine',2024,t,0),(387,'mine',2025,t,1),(490,'reserves',2025,kt,0))),
137:('Nickel','nickel content',C((306,'mine',2024,t,0),(360,'mine',2025,t,1),(535,'reserves',2025,t,0))),
139:('Niobium','niobium content',C((302,'mine',2024,t,0),(356,'mine',2025,t,1),(531,'reserves',2025,t,0))),
147:('Phosphates','marketable phosphate rock',C((324,'mine',2024,kt,1),(378,'mine',2025,kt,1),(544,'reserves',2025,kt,0))),
149:('Platinum-group metals','palladium; platinum',C((250,'mine|palladium',2024,'kg',0),(303,'mine|palladium',2025,'kg',1),(378,'mine|platinum',2024,'kg',0),(432,'mine|platinum',2025,'kg',1),(561,'reserves|all platinum-group metals',2025,'kg',0))),
151:('Potash','K2O equivalent',C((247,'mine',2024,kt,0),(301,'mine',2025,kt,1),(459,'reserves_ore',2025,kt,0),(544,'reserves',2025,'thousand t K2O',0))),
157:('Rare-earth elements','rare-earth-oxide equivalent',C((328,'mine',2024,t,1),(397,'mine',2025,t,1),(561,'reserves',2025,t,0))),
161:('Rhenium','rhenium content',C((327,'mine',2024,'kg',1),(381,'mine',2025,'kg',1),(540,'reserves',2025,'kg',0))),
173:('Selenium','selenium content',C((297,'refinery',2024,t,1),(369,'refinery',2025,t,1),(531,'capacity',2025,t,1))),
175:('Silicon','ferrosilicon; silicon metal, silicon content',C((277,'refinery|ferrosilicon',2024,kt,1),(347,'refinery|ferrosilicon',2025,kt,1),(414,'refinery|silicon metal',2024,kt,1),(487,'refinery|silicon metal',2025,kt,1))),
177:('Silver','silver content',C((315,'mine',2024,t,0),(369,'mine',2025,t,1),(538,'reserves',2025,t,0))),
185:('Strontium','celestite, strontium content',C((324,'mine',2024,t,1),(378,'mine',2025,t,1),(547,'reserves',2025,t,0))),
191:('Tantalum','tantalum content',C((289,'mine',2024,t,0),(343,'mine',2025,t,1),(517,'reserves',2025,t,0))),
193:('Tellurium','tellurium content',C((293,'refinery',2024,t,1),(364,'refinery',2025,t,1),(540,'capacity',2025,t,1))),
199:('Tin','tin content',C((293,'mine',2024,t,0),(347,'mine',2025,t,1),(526,'reserves',2025,t,0))),
201:('Titanium','sponge metal; pigment',C((270,'refinery|titanium sponge',2024,t,1),(328,'refinery|titanium sponge',2025,t,1),(418,'capacity|titanium sponge',2025,t,1),(495,'capacity|titanium dioxide pigment',2025,t,1))),
203:('Titanium','',C((319,'mine',2024,'thousand t TiO2',1),(382,'mine',2025,'thousand t TiO2',1),(518,'reserves',2025,'thousand t TiO2',0))),
205:('Tungsten','tungsten content',C((293,'mine',2024,t,1),(347,'mine',2025,t,1),(499,'reserves',2025,t,0))),
207:('Vanadium','vanadium content',C((283,'mine',2024,t,0),(337,'mine',2025,t,1),(468,'reserves',2025,kt,0))),
217:('Zinc','zinc content',C((292,'mine',2024,kt,0),(346,'mine',2025,kt,1),(528,'reserves',2025,kt,0))),
219:('Zirconium','mine: concentrates, gross weight; reserves: ZrO2 content',C((297,'mine',2024,kt,1),(414,'mine',2025,kt,1),(513,'reserves',2025,'thousand t ZrO2',0)))}
cn=pd.read_csv(cty); 
ISO={'United States':'USA','China':'CHN','Russia':'RUS','Burma':'MMR','Congo (Kinshasa)':'COD','Korea, Republic of':'KOR','Korea, North':'PRK','Turkey':'TUR','Vietnam':'VNM','Iran':'IRN','Bolivia':'BOL','Tanzania':'TZA','Laos':'LAO','Syria':'SYR','Côte d’Ivoire':'CIV','United Kingdom':'GBR','New Caledonia':'NCL','United Arab Emirates':'ARE','Kyrgyzstan':'KGZ','Greenland':'GRL','Papua New Guinea':'PNG','Rwanda':'RWA','Slovakia':'SVK','Sierra Leone':'SLE','South Africa':'ZAF','Belgium':'BEL','Sri Lanka':'LKA','Saudi Arabia':'SAU'}
for _,x in cn.iterrows(): ISO.setdefault(x['name'] if 'name' in x else x.iloc[1],x['iso3'] if 'iso3' in x else x.iloc[0])
V=re.compile(r'^[<>]?[\d,.]+$|^—$|^NA$|^W$|^XX$|^Large$|^Small$|^\($|^\)$')
R=[];CH=[]
for p,(m,det,cols) in S.items():
    on=False;sub='';fam=[]
    L=lines(pdf,p)
    rf=re.findall(r'(?m)^\s*(\d+)\n\s*Reported\.',subprocess.run(['pdftotext','-layout','-f',str(p),'-l',str(p),pdfp,'-'],capture_output=True,text=True).stdout)
    for b,w,e in L:
        s=' '.join(x[0] for x in w)
        if re.match(r'World (Resources)|^Substitutes',s): 
            if on: break
        if re.match(r'World .*(Production|Reserves|Capacity)',s): on=True;continue
        if not on: continue
        if s in('Ilmenite:','Rutile:'): sub=s[:-1].lower();continue
        lim=min(c[0] for c in cols)-45
        nm=' '.join(x[0] for x in w if x[1]<lim+0 and x[2]<lim+12 and not V.match(x[0])).strip()
        vals=[x for x in w if V.match(x[0]) and x[2]>lim]
        if not nm or not vals or not re.match(r"[A-Z]",nm) or re.search(r'production|Reserves|Government|based|^Mine',nm,re.I): continue
        got={}
        for x in vals:
            if x[0]==')': continue
            i=min(range(len(cols)),key=lambda i:abs(cols[i][0]-x[2]))
            if x[0]=='(':
                i=min(range(len(cols)),key=lambda i:abs(cols[i][0]-8-x[2]));got.setdefault(i,['()',x]);continue
            if abs(cols[i][0]-x[2])>7: continue
            got[i]=[x[0],x]
        if not got: continue
        es=set()
        for tx,x0 in e:
            if tx!='e': continue
            c=[(v[1][1]-x0,i) for i,v in got.items() if -1<v[1][1]-x0<14]
            if c: es.add(min(c)[1])
        # a value whose own footnote says "Reported." is not an estimate, although its column is headed "estimated"
        T=[]
        for tx,x0 in e:
            if tx.isdigit():
                if T and x0-T[-1][2]<4.5: T[-1][0]+=tx;T[-1][2]=x0
                else: T.append([tx,x0,x0])
        rep={i for i,v in got.items() for tx,a,z in T if tx in rf and -1<v[1][1]-z<9}
        world=nm.startswith('World total');other=nm.startswith('Other')
        base=nm.split(',')[0] if not nm.startswith('Korea') else nm
        base=re.sub(r' \((?!Kin).*','',base)
        iso='' if world or other else ISO.get(base,'??')
        for i,(v,_) in got.items():
            _,ms,yr,u,ce=cols[i]; ms,_,d2=ms.partition('|')
            dd=d2 or ({'refinery':'alumina'}.get(ms,'bauxite') if p==55 else ('ilmenite and rutile' if 'ilmenite and rutile' in nm else sub) or det)
            q=[];num=''
            if v=='—': num=0;q.append('zero')
            elif v=='W': q.append('withheld')
            elif v=='NA': q.append('NA')
            elif v=='XX': q.append('not applicable')
            elif v in('Large','Small'): q.append(v.lower()+', no figure printed')
            elif v=='()': q.append({97:'included in world total',203:'included with ilmenite',101:'less than half a unit'}[p])
            else:
                num=float(re.sub(r'[<>,]','',v)); 
                if v[0]=='>': q.append('more than')
                if v[0]=='<': q.append('less than')
            if i in rep: q.append('reported')
            elif (ce or i in es) and ms not in('reserves','reserves_ore') and num!='' and v!='—': q.append('estimated')
            R.append([m,iso,nm,'world total' if world else 'other countries' if other else 'country',ms,dd,yr,num,u,'; '.join(q),p])
no={ 'Caesium':(69,'No world table. The text says there were no official sources for production and no reliable reserves by country; Australia, Canada, China and Namibia together were estimated at less than 200,000 t.'),
'Rubidium':(163,'No world table. The text says there were no official sources for production and no reliable reserves by country; Australia, Canada, China and Namibia together were estimated at less than 200,000 t.'),
'Germanium':(93,'No world table. The text names China as leading producer and says most producers do not report; reserves data were generally not available.'),
'Hafnium':(219,'No world table for hafnium. Quantitative estimates are given for zirconium only.'),
'Thallium':(195,'No world table. The text gives world production of about 10,000 kg in 2023, estimated, and no reserves.'),
'Coking coal':('','Not covered by the USGS Mineral Commodity Summaries.'),'Uranium':('','Not covered by the USGS Mineral Commodity Summaries.')}
for m,(p,n) in no.items(): R.append([m,'','','no world table','','','','','',n,p])
R.append(['Thallium','','World, from the text','world total','refinery','thallium',2023,10000,'kg','estimated; from the text, not from a table',195])
for m,p in(('Caesium',69),('Rubidium',163)): R.append([m,'','Australia, Canada, China and Namibia together, from the text','group','reserves','',2025,200000,'t','less than; estimated; from the text, not from a table',p])
R.append(['Beryllium','USA','United States, from the text','country','reserves','bertrandite reserves in Utah, beryllium content',2025,19000,'t','about; from the text. World reserves were not available',57])
o=pd.DataFrame(R,columns='material iso3 country_as_printed row_type measure detail year value unit qualifier mcs2026_pdf_page'.split())
o.to_csv(f'{out}/production_reserves.csv',index=False)
o['value']=pd.to_numeric(o.value)
for k,g in o[o.measure!=''].groupby(['material','measure','detail','year','mcs2026_pdf_page'],sort=False):
    w=g[g.row_type=='world total'];x=g[g.row_type!='world total']
    if len(w) and len(x): CH.append([*k,x.value.sum(),w.value.iloc[-1],w.qualifier.iloc[-1],(x.value.sum()/w.value.iloc[-1]-1) if w.value.iloc[-1]>0 else None,len(x),int((x.qualifier.str.contains('withheld|NA|no figure|included')).sum())])
ch=pd.DataFrame(CH,columns='material measure detail year page sum_of_rows printed_world printed_qualifier difference rows rows_without_figure'.split());ch.to_csv(f'{out}/production_reserves_check.csv',index=False)
print(len(o),o.material.nunique());print('no iso:',o[o.iso3=='??'].country_as_printed.unique())
pd.set_option('display.width',250);pd.set_option('display.max_rows',300)
print(ch[(ch.difference.abs()>.03)|ch.difference.isna()].to_string())
print(o.groupby('mcs2026_pdf_page').country_as_printed.nunique().to_dict())
