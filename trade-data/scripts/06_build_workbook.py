"""Step 6. Build outputs/hs_code_comparison.xlsx from the step 4 tables."""
import collections
import csv

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L

from config import DERIVED, INPUTS, OUT

T=list(csv.DictReader(open(DERIVED / 'code_comparison.csv')))
V={(r['k'],int(r['yr'])):float(r['v'])/1e6 for r in csv.DictReader(open(DERIVED / 'baci_hs6_totals.csv'))}
A,B,C,D,X='Confirmed','Keep (OECD only)','Add','Residual, do not use','Keep, with a note'
P=[(r['material'],r['hs2007'],r['in_oecd'],None,r['status']) for r in T]
used=collections.defaultdict(list)
for m,h,o,u,s in P:
    if s in (A,B,C,X): used[h].append(m)
wb=Workbook();F='Arial'
hd=PatternFill('solid',fgColor='1F3864');fills={A:'E2EFDA',B:'EDEDED',C:'DDEBF7',D:'FFF2CC',X:'F8CBAD'}
def sheet(name,title,note,head,data,widths,first=False):
    ws=wb.active if first else wb.create_sheet(); ws.title=name
    ws['A1']=title;ws['A1'].font=Font(name=F,bold=True,size=14); ws['A2']=note;ws['A2'].font=Font(name=F,size=10,italic=True)
    ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(head));ws['A2'].alignment=Alignment(wrap_text=True,vertical='top');ws.row_dimensions[2].height=48
    for j,x in enumerate(head,1):
        c=ws.cell(4,j,x);c.font=Font(name=F,bold=True,color='FFFFFF',size=10);c.fill=hd;c.alignment=Alignment(wrap_text=True,vertical='center')
    for i,r in enumerate(data,5):
        for j,x in enumerate(r,1):
            c=ws.cell(i,j,x);c.font=Font(name=F,size=10);c.alignment=Alignment(wrap_text=True,vertical='top')
    for j,w in enumerate(widths,1): ws.column_dimensions[L(j)].width=w
    ws.freeze_panes='B5' if len(head)>5 else 'A5'
    if data: ws.auto_filter.ref=f'A4:{L(len(head))}{4+len(data)}'
    ws.sheet_view.showGridLines=False
    ws.page_setup.orientation='landscape';ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr.fitToPage=True
    return ws
# lists
OL=list(csv.DictReader(open(INPUTS / 'official_lists.csv')))
CR=[r['material'] for r in OL]
USGS,EU,JP,KR,KR2,CMI,RUS,REU=({r['material'] for r in OL if r[c]} for c in ('usgs_2025','eu_2024','japan_2026','korea_38','korea_51','cmi_2025','previous_r_usgs','previous_r_eu'))
app={r['Material']:r for r in csv.DictReader(open(DERIVED / 'previous_lists.csv'))}
an={'Platinum-group metals':'Platinum group metals (PGMs)','Rare-earth elements':'Rare earths (REE)'}
assert len(USGS)==41 and len(EU)==31 and len(JP)==36 and len(REU)==29 and len(RUS)==35 and all(x<=set(CR) for x in(EU,JP,KR2,CMI))
y=lambda b:'x' if b else ''
nn=collections.Counter(p[0] for p in P)
npair=len(P)
R=f"$5:${4+npair}"
def rng(c): return f"Codes!${c}$5:${c}${4+npair}"
# ---- Summary placeholder first
ws=sheet('Summary','HS code check before building the new dataset','Prepared 27 December 2026. Compares the earlier mapping (GitHub appendix, R scripts, dataset paper) with the USGS trade codes and the official HS nomenclature. Every other sheet holds the evidence.',['Measure','Result','Where'],[],[70,18,60],True)
cnt=lambda s:f'=COUNTIF({rng("F")},"{s}")'
sm=[('Material groups covered (USGS, EU, Japan and Korea lists together)','=COUNTA(Materials!A5:A51)','Materials'),
('Groups on the USGS list (60 minerals, rare earths and platinum metals grouped)','=COUNTIF(Lists!B5:B51,"x")','Lists'),
('Groups on the EU list','=COUNTIF(Lists!C5:C51,"x")','Lists'),
('Material and code pairs checked','=COUNTA('+rng("A")+')','Codes'),
('Confirmed: in the earlier mapping and in USGS sources',cnt(A),'Codes'),
('Keep: in the earlier mapping (OECD), not used by USGS',cnt(B),'Codes'),
('Add: used by USGS or in the HS text, names the material, missing before',cnt(C),'Codes'),
('Residual: USGS uses only part of the code, do not use all of it',cnt(D),'Codes'),
('Keep, with a note: in the OECD annex, but the HS text does not name the material',cnt(X),'Codes'),
('World trade 2022 if every material is summed, USD billion',f'=SUM({rng("K")})','Codes, column K'),
('World trade 2022 with each code counted once, USD billion',f'=SUMPRODUCT({rng("K")}/{rng("I")})','Codes, columns K and I'),
('Overstatement from shared codes','=B14/B15-1','')]
for i,(a,b,c) in enumerate(sm,5):
    for j,x in enumerate((a,b,c),1):
        k=ws.cell(i,j,x);k.font=Font(name=F,size=10);k.alignment=Alignment(wrap_text=True)
    ws.cell(i,2).number_format='0.0%' if a.startswith('Over') else '#,##0.0' if 'billion' in a else '0'
ws['A19']='How to read the statuses';ws['A19'].font=Font(name=F,bold=True,size=11)
for i,(s,t) in enumerate([(A,'Same code found in OECD Annex 2 (your mapping) and in the USGS trade codes.'),(B,'Official OECD code. USGS does not use it for its own statistics, usually because it is a semi-finished product or chemical.'),(C,'The official text of the 6-digit code names the material, and it was missing for this material.'),(D,'The material is only one US tariff line inside a mixed 6-digit code. BACI cannot separate it.'),(X,'In the OECD annex, but the HS text does not support it. Kept because the OECD lists it (decided 28 December 2026).')],20):
    ws.cell(i,1,s).fill=PatternFill('solid',fgColor=fills[s]);ws.cell(i,1).font=Font(name=F,size=10,bold=True);ws.cell(i,2,t).font=Font(name=F,size=10)
# ---- Flags
A07=lambda k,yr:V.get((k,yr),0)
fl=[
('High','Dataset','2023 and 2024 come from a different product classification. 2007 to 2022 are BACI HS2007, release V202401b. 2023 and 2024 are BACI HS2022, release V202601, saved in the V202401b folder.','23.csv and 24.csv contain HS2022 codes such as 810610 and 851713 and lack 810600 and 851712. V202401b ends in 2022. The dataset paper says HS2022 is used for 2023 and 2024, but the Copper Gap text cites HS07 V202401b for 2007 to 2024.','Use BACI HS07 V202601 for every year, 2007 to 2024. It is one classification and one release.'),
('High','BACI source','Cobalt from DR Congo changes code from year to year, so neither version of 2023 is clean.',f'DR Congo to China, HS07 V202601, USD billion. As cobalt oxide and hydroxide (282200): 2020 1.11, 2021 2.34, 2022 0.00, 2023 2.66, 2024 0.00. As cobalt intermediates (810520): 2020 2.21, 2021 4.40, 2022 5.74, 2023 2.40, 2024 3.02. The world total of 282200 is ${A07("282200",2023):.2f} bn in 2023 in this file, and $0.72 bn in the 2023 HS2022 file used before, which has no DR Congo to China flow for the code. UN Comtrade shows why. DR Congo declares the cargo as 282200 and China declares it as 810520. BACI keeps both in 2020, 2021 and 2023, so the same cargo is very likely counted twice ($1.11 bn, $2.34 bn and $2.66 bn). The same happens in 2016, 2017 and 2018 ($0.20 bn, $0.68 bn and $1.45 bn). See sheet Comtrade check.','For DR Congo to China, count only 810520, which China reports in every year. Do not read the yearly change in 282200 as a market change.'),
('High','Dataset','Chromium ore is overstated in 2023 relative to the HS2007 series.',f'261000 is $7.58 billion in the 2023 file used, and ${A07("261000",2023):.2f} billion in HS07 V202601. South Africa to China is $4.01 billion against $1.89 billion.','Same fix as the first flag.'),
('High','Dataset','Codes were added only from 2023, which creates false jumps for arsenic, copper and rhenium.',f'Arsenic rises from $0.026 bn (2022) to $0.175 bn (2023), of which $0.156 bn is the added code 281219. Copper gains 741920 and 741980, worth $4.68 bn in 2023. Their HS2007 predecessors were never included: 281210 (${A07("281210",2022):.2f} bn in 2022), 741991 and 741999 (${A07("741991",2022)+A07("741999",2022):.2f} bn in 2022).','Use one HS2007 code list for all years, so the added codes are not needed.'),
('High','Lists','The EU list in the R script and the paper is not the official one.','It has 29 groups. It includes tellurium, which is not in Annex II of Regulation (EU) 2024/1252. It leaves out phosphate rock and phosphorus, hafnium and helium. The appendix table on GitHub has phosphates and tellurium right.','Use the 31 groups in sheet Lists.'),
('High','Lists','The USGS list used is outdated or incomplete.','The GitHub appendix uses the 2022 list. The R list for 2025 has 35 groups and misses boron, metallurgical coal, uranium, caesium, rubidium and hafnium.','Use the final 2025 list (60 minerals, 41 groups). It is also the list printed in Mineral Commodity Summaries 2026.'),
('High','HS codes','Three material and code pairs are not supported by the HS text. They come from the OECD annex, in every edition checked from 2022 to 2026.','280519 under beryllium and under magnesium: the code covers strontium, barium, lithium and similar metals. 252930 under fluorspar: the code is leucite and nepheline syenite.','Kept with a note, decided 28 December 2026. See docs/OECD_PAIRS_NOTE.md in the repository.'),
('High','HS codes','Ferroalloys are missing from the critical materials.','OECD files them under iron and steel, but USGS counts them for each metal. 2022 trade: '+'; '.join(f'{n} {sum(A07(k,2022) for k in ks.split()):.1f} bn' for n,ks in [('ferronickel','720260'),('ferrochrome','720241 720249 720250'),('ferrosilicon','720221 720229'),('ferromanganese','720211 720219 720230'),('ferroniobium','720293'),('ferromolybdenum','720270'),('ferrovanadium','720292'),('ferrotitanium','720291'),('ferrotungsten','720280')])+' (USD). The paper says the USGS check found no systematic omissions, which does not hold.','Add them, marked as a separate layer so results can be shown with and without them.'),
('High','HS codes','Several materials cannot be separated in HS2007 trade data.','Gallium, indium, rhenium and hafnium share only 811292 and 811299, along with germanium, niobium and vanadium, so their series are identical. Caesium and rubidium have only residual codes.','Analyse each shared code as one network, naming every material it covers and its uses. List caesium and rubidium without trade values.'),
('Medium','HS codes','Coking coal is all bituminous coal.',f'270112 was ${A07("270112",2022):.0f} billion in 2022 and includes thermal coal. No 6-digit code isolates coking coal, and USGS publishes none.','Keep it, but show totals with and without it.'),
('Medium','HS codes','Summing materials counts shared codes more than once.','See Summary, rows 14 to 16. Examples: 262091, 280450 (boron and tellurium), 261590, 282560, 284310, 711230, 711299.','Analyse each shared code as one network, and count it once in totals.'),
('Medium','Scripts','Figure values are a thousand times too small in 00_extract_review_table.R.','BACI values are in thousand USD and crm_dataset keeps that unit. The script divides by 1e9 and labels the result billion. Dividing by 1e6 gives billions. The February 2026 code divides by 1e6 but labels it million.','Convert to USD once, when the dataset is built.'),
('Medium','Scripts','The list of USGS 2026 tariff codes in the R script is right but incomplete.','All 231 codes are in Mineral Commodity Summaries 2026. Missing: boron, caesium and rubidium, hafnium, titanium concentrates, chromium 8112.29, zirconium 8109.99 and two rare-earth lines.','Use sheet US to HS2007.'),
('Medium','Lists','The Japan column has errors, and Korea is missing.','METI lists graphite, but the appendix assigns "carbon" to coking coal. Indium and fluorine are missing. METI revised its policy on 30 March 2026 and lists 36 groups. Korea is not in the appendix. It designated 38 minerals on 23 September 2026, and plans 51.','Use sheet Lists.'),
('Medium','Lists','The CMI list is from a private trade body.','It is not a government designation.','Keep it as a reference column only.'),
('Low','Paper','Small errors in the text.','Pair counts are 264 and 273, not 265 and 274. Appendix G lists 760510 instead of 760511. 282520 is lithium oxide and hydroxide, not chloride. 262091 is slag and ash, not ore. 711230 and 711299 are waste and scrap, not jewellery.','Correct in the paper.'),
('Low','Scripts','Joining export restrictions may repeat trade rows.','The February 2026 code joins trade to OECD measures by year, exporter and code. Several measures for one code would repeat the trade value. I did not run this step. The later script counts measures first, which avoids it.','Collapse measures to one row before joining.'),
]
ws=sheet('Flags','Mistakes and risks found','Sorted by importance. "Dataset" values compare crm_dataset.csv with BACI HS07 V202601, downloaded from CEPII on 27 December 2026.',['Importance','Area','What is wrong','Evidence','Proposed fix'],fl,[12,13,45,75,48])
for r in range(5,5+len(fl)): ws.cell(r,1).fill=PatternFill('solid',fgColor={'High':'F8CBAD','Medium':'FFF2CC','Low':'EDEDED'}[ws.cell(r,1).value])
# ---- Lists
d=[]
for m in CR:
    a=app.get(an.get(m,m),{});d.append([m,y(m in USGS),y(m in EU),y(m in JP),y(m in KR),y(m in KR2),y(m in CMI)]+[a.get(c,'-').replace('-','') for c in('USGS','EU','Japan')]+[y(m in RUS),y(m in REU)])
nt={'Coking coal':'USGS calls it metallurgical coal.','Rare-earth elements':'USGS names 16, including scandium and yttrium. Korea names 7 now and 17 once extended.','Platinum-group metals':'USGS names Ir, Pd, Pt, Rh and Ru.','Phosphates':'USGS: phosphate rock. EU: phosphate rock and phosphorus. Japan and Korea (planned): phosphorus.','Barytes':'Japan: barium.','Fluorspar':'Japan: fluorine.','Natural graphite':'EU: natural graphite. The others: graphite.','Silicon':'EU: silicon metal.','Aluminium':'EU: bauxite, alumina and aluminium.','Titanium':'EU: titanium metal.','Nickel':'EU: battery grade.'}
for r in d: r.append(nt.get(r[0],''))
ws=sheet('Lists','Official lists compared with the lists used before','x = on the list. x* = on the list under another name (as written in your appendix). Columns B to G are current official lists. Columns H to L are what the earlier work used; orange cells differ from the current list.',['Material','USGS final 2025 (in MCS 2026)','EU 2024/1252','Japan METI 2026','Korea, 38 now','Korea, 51 planned','CMI 2025 (private)','Appendix: USGS','Appendix: EU','Appendix: Japan','R script: USGS','R script: EU','Note'],d,[24,14,12,12,12,12,12,12,12,12,12,12,60])
for r in range(5,5+len(d)):
    for c,t in((8,2),(9,3),(10,4),(11,2),(12,3)):
        if bool(ws.cell(r,c).value)!=bool(ws.cell(r,t).value): ws.cell(r,c).fill=PatternFill('solid',fgColor='F8CBAD')
    for c in range(2,13): ws.cell(r,c).alignment=Alignment(horizontal='center')
# ---- Codes
d=[]
for r in T:
    ok=r['status'] in (A,B,C,X);v=float(r['value_2022_bn'])
    d.append([r['material'],r['hs2007'],r['description'],r['in_oecd'],r['mcs_codes'],r['status'],r['ofr_codes'],r['us_lines'],int(r['n_sharing']),r['shared_with'],v if ok else 0,v,float(r['value_2024_bn']),r['note']])
ws=sheet('Codes','Every material and HS2007 code pair','US codes are 10-digit and based on HS2022. They were cut to 6 digits and converted to HS2007 with the UN table. "US lines" shows how many US tariff lines inside the 6-digit code USGS assigns to the material, a sign of how mixed the code is.',['Material','HS2007 code','Official description','In your mapping (OECD)','US codes in MCS 2026','Status','US and partner codes in OFR 2025-1047','US lines for this material','Materials using the code','Shared with','Trade 2022 used in totals, USD bn','Trade 2022, USD bn','Trade 2024, USD bn','Note'],d,[22,11,60,11,28,18,28,12,11,30,13,12,12,55])
for r in range(5,5+npair):
    ws.cell(r,6).fill=PatternFill('solid',fgColor=fills[ws.cell(r,6).value])
    ws.cell(r,2).number_format='@'
    for c in(11,12,13): ws.cell(r,c).number_format='#,##0.000'
ws.freeze_panes='C5'
# ---- Materials
tv={'Gallium':'Cannot be separated','Indium':'Cannot be separated','Rhenium':'Cannot be separated','Hafnium':'Cannot be separated','Caesium':'No usable code','Rubidium':'No usable code','Helium':'No usable code'}
d=[]
for i,m in enumerate(CR,5):
    ex=[h for h in used if m in used[h]];un=[h for h in ex if len(used[h])==1]
    f=lambda s:f'=COUNTIFS({rng("A")},A{i},{rng("F")},"{s}")'
    t=sum(A07(h,2022) for h in ex);su=sum(A07(h,2022) for h in un)
    v=tv.get(m) or ('Broad code only' if m=='Coking coal' else 'Good' if su>=.8*t else 'Partly shared')
    d.append([m,f(A),f(B),f(C),f(D),f(X),f'=SUM(B{i}:D{i},F{i})',f'=COUNTIFS({rng("A")},A{i},{rng("I")},1,{rng("K")},">0")',f'=SUMIFS({rng("K")},{rng("A")},A{i})',f'=IF(I{i}=0,0,SUMIFS({rng("K")},{rng("A")},A{i},{rng("I")},1)/I{i})',v])
ws=sheet('Materials','How well each material can be measured','Counts come from sheet Codes. "Good" means at least 80% of 2022 trade is in codes used by that material only.',['Material','Confirmed','Keep (OECD only)','Add','Residual','Keep, with a note','Codes proposed','Codes used by this material only','Trade 2022, USD bn','Share in own codes','Can it be measured?'],d,[24,11,11,9,10,10,11,14,13,12,22])
for r in range(5,5+len(d)):
    ws.cell(r,9).number_format='#,##0.00';ws.cell(r,10).number_format='0%'
    ws.cell(r,11).fill=PatternFill('solid',fgColor={'Good':'E2EFDA','Partly shared':'FFF2CC'}.get(ws.cell(r,11).value,'F8CBAD'))
# ---- US to HS2007
d=[[r['material'],r['source'],int(r['pdf_page']) if r['pdf_page'] else '',r['code'],r['item'],r['hs2022'],r['hs2007'],r['un_correlation']] for r in csv.DictReader(open(DERIVED / 'us_code_conversion.csv'))]
sheet('US to HS2007','How each USGS code was converted','Partner-country codes in OFR 2025-1047 (China, Korea) are included as USGS prints them. 285390 is set to 285300, not the UN default 284800, because gallium arsenide and battery precursors are not phosphides.',['Material','USGS source','PDF page','US or partner code','Item','HS2022 code','HS2007 code used','UN correlation (HS2007 codes and relationship)'],d,[22,16,9,20,45,11,12,60])
CT={(int(r['year']),r['source'],r['hs']):float(r['value_bn']) for r in csv.DictReader(open(OUT / 'comtrade_cobalt_test.csv'))}
rowsct=[[str(t),CT[t,'China imports','810520'],CT[t,'DR Congo exports','282200'],CT[t,'BACI','810520'],CT[t,'BACI','282200'],f'=D{i}+E{i}',f'=F{i}-B{i}'] for i,t in enumerate(range(2020,2025),5)]
ws=sheet('Comtrade check','BACI against UN Comtrade: first test and plan','First test: cobalt from DR Congo to China, USD billion. BACI is HS07 V202601. Comtrade values are what each country reported, read from the UN Comtrade public preview service on 27 December 2026.',['Year','Comtrade: China imports, 810520','Comtrade: DR Congo exports, 282200','BACI 810520','BACI 282200','BACI total','BACI total minus China imports'],rowsct,[34,22,22,16,16,16,22])
for r in range(5,10):
    for c in range(2,8): ws.cell(r,c).number_format='#,##0.00;-#,##0.00;0.00'
plan=['Plan for the full comparison (not run yet)',
'1. Scope: every proposed HS2007 code, every year from 2007 to 2024. Value and quantity.',
'2. World totals: BACI against the sum of reported imports and the sum of reported exports in Comtrade, by code and year.',
'3. Flows: list the exporter and importer pairs that appear in only one of the sources, with their value.',
'4. Largest flows: for the top pairs per code, compare BACI with what the importer and the exporter each reported.',
'5. Different codes for the same cargo: search for pairs where the two countries report related codes, as with cobalt.',
'6. Flag a code and year when the difference is large against that code\'s own usual difference, then review by hand.',
'What to expect: BACI is built from Comtrade, so this checks how BACI processed the data. It is not an independent source.',
'Values will not match exactly. Imports usually include freight and insurance, and BACI removes them. BACI also reconciles the two reports.',
'Later reporting and revisions also differ, because Comtrade is updated and BACI is a fixed release. Record the Comtrade download date.']
for i,x in enumerate(plan,12):
    c=ws.cell(i,1,x);c.font=Font(name=F,size=10,bold=i==12)
src=[('USGS list','Final 2025 List of Critical Minerals, 90 FR 50494, 7 November 2025','https://www.federalregister.gov/citation/90-FR-50494','No separate 2026 list was found. MCS 2026 reprints the 2025 list.'),
('USGS trade codes','Mineral Commodity Summaries 2026, "Tariff" tables','https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf','US tariff codes. None for metallurgical coal or uranium.'),
('USGS trade codes','Open-File Report 2025-1047, version 2.0, Appendix 2, tables 2.1 and 2.3','https://pubs.usgs.gov/of/2025/1047/ofr20251047.pdf','Codes USGS used in the model behind the list.'),
('US tariff text','USITC Harmonized Tariff Schedule','https://hts.usitc.gov/','Checked that codes exist and counted tariff lines.'),
('HS texts','UN Comtrade reference files for HS2007 and HS2022','https://comtradeapi.un.org/files/v1/app/reference/H3.json','All 489 codes in the earlier mapping are valid HS2007 codes.'),
('HS conversion','UN Statistics Division, HS2022 to HS2007 conversion and correlation tables','https://unstats.un.org/unsd/classifications/Econ','Converts US codes to HS2007.'),
('Earlier mapping','OECD Inventory of Export Restrictions, methodological note updated 20 April 2026, Annex 2','Your copy in CRM-US-EU','All 555 pairs in the GitHub appendix match it exactly.'),
('Earlier mapping','GitHub appendix','https://ecofchima.github.io/CriticalRawMaterials/crm_summary_and_uses_table.html','66 groups, 489 distinct codes.'),
('EU list','Regulation (EU) 2024/1252, Annex II','https://eur-lex.europa.eu/eli/reg/2024/1252/oj','34 materials, 31 groups here. The annex text was cut off when I opened it, so I confirmed the list with the EIT RawMaterials copy and the EU Council page.'),
('Japan list','METI policy on securing critical minerals, revised 30 March 2026','https://www.meti.go.jp/','36 groups. No HS codes published.'),
('Korea list','Ministry of Trade, Industry and Resources, announcement of 23 September 2026','https://www.motir.go.kr/kor/article/ATCL03465409b/171730/view','38 now, 51 once the notice is amended. No HS codes published.'),
('Trade data','CEPII BACI HS07, release V202601, 22 January 2026, 2007 to 2024','https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS07_V202601.zip','Values in thousand USD, quantities in metric tons.')]
sheet('Sources','Sources','',['Used for','Source','Link','Comment'],src,[20,60,60,60])
wb['Sources']['A2']='Accessed on 27 December 2026.'
wb.save(OUT / 'hs_code_comparison.xlsx')
print('workbook saved with',npair,'pairs')
