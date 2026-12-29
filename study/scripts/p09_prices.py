"""Set 7. Prices and where each material is traded.
prices.csv      : yearly prices. 2021 to 2025 from USGS Mineral Commodity Summaries 2026 (page given; 2025 is a USGS estimate); 2007 to 2025 from the World Bank Pink Sheet for the materials it covers.
where_traded.csv: exchange contracts, each with its source. A material without a contract is priced in contracts between firms, and prices come from price reports.
The script checks that every figure typed from the USGS report is in the text of the page named."""
import sys,re,pandas as pd,openpyxl
inp,txt,pink,data=sys.argv[1:5]
m=pd.read_csv(f'{inp}/prices_mcs2026.csv',sep='|',dtype=str); P=open(txt).read().split('\f'); bad=[]
for r in m.itertuples(index=False):
    page=P[int(r[10])-1]; n=[[*re.findall(r'(?<![\d.])[\d,]*\.?\d+',l)] for l in page.split('\n')]
    want=[float(x) for x in r[3:8]]
    ok=any([float(x.replace(',','')) for x in l if x not in(',','.')][-5:]==want for l in n)
    if not ok: bad.append((r[1],want))
print('rows not found as one line in the source:',bad)
a=m.melt(['material','item','unit','kind','published_by','page'],['2021','2022','2023','2024','2025'],'year','price'); a['qualifier']=['estimated' if y=='2025' else '' for y in a.year]; a['source']='USGS Mineral Commodity Summaries 2026, page '+a.page+' of the PDF'; a['year']=a.year.astype(int); a['price']=a.price.astype(float)
ws=openpyxl.load_workbook(pink,read_only=True,data_only=True)['Annual Prices (Nominal)']; rows=list(ws.iter_rows(values_only=True)); h=rows[6]; u=rows[7]
W={'Aluminum':('Aluminium','Aluminium, LME'),'Copper':('Copper','Copper, LME'),'Lead':('Lead','Lead, LME'),'Tin':('Tin','Tin, LME'),'Nickel':('Nickel','Nickel, LME'),'Zinc':('Zinc','Zinc, LME'),'Platinum':('Platinum-group metals','Platinum'),'Silver':('Silver','Silver'),'Phosphate rock':('Phosphates','Phosphate rock'),'DAP':('Phosphates','Diammonium phosphate (DAP)'),'Potassium chloride':('Potash','Potassium chloride')}
b=[]
for j,x in enumerate(h):
    k=W.get(str(x).strip())
    if not k: continue
    for r in rows[8:]:
        if str(r[0]).isdigit() and 2007<=int(r[0])<=2025 and isinstance(r[j],(int,float)): b.append([k[0],k[1],{'($/mt)':'USD per t','($/troy oz)':'USD per troy ounce'}[u[j].strip()],'exchange price or benchmark','World Bank','',int(r[0]),r[j],'','World Bank Commodity Price Data (Pink Sheet), annual prices, nominal'])
o=pd.concat([a,pd.DataFrame(b,columns=a.columns)]).sort_values(['material','item','year']); o.to_csv(f'{data}/prices.csv',index=False); print(len(o),o.material.nunique(),pd.DataFrame(b).groupby(1).size().to_dict())
lme='https://www.lme.com/en/Metals';cme='https://www.cmegroup.com/markets/metals/metals-product-guide';sh='https://www.orientfutures.com.sg/china-market-access/shanghai-futures-exchange-shfe/';al='https://www.yieh.com/en/alumina-futures-listed-for-trading-on-shfe/141862';gf='https://www.argusmedia.com/en/news-and-insights/latest-market-news/2642077-china-s-gfex-launches-polysilicon-futures-contracts';pt='https://platinuminvestment.com/investment-research/perspectives/launch-of-gfex-platinum-and-palladium-futures-and-options-supports-china-demand-growth'
T=[]
def add(ex,src,items):
    for mm,c in items: T.append([mm,ex,c,src])
add('London Metal Exchange',lme,[('Aluminium','Aluminium'),('Aluminium','Alumina (Platts)'),('Copper','Copper'),('Zinc','Zinc'),('Nickel','Nickel'),('Lead','Lead'),('Tin','Tin'),('Cobalt','Cobalt; Cobalt (Fastmarkets)'),('Molybdenum','Molybdenum (Platts)'),('Lithium','Lithium hydroxide CIF (Fastmarkets)')])
add('CME Group (COMEX and NYMEX)',cme,[('Copper','Copper'),('Silver','Silver'),('Platinum-group metals','Platinum; Palladium'),('Aluminium','Aluminium; Alumina FOB Australia'),('Zinc','Zinc'),('Lead','Lead'),('Cobalt','Cobalt metal; Cobalt hydroxide CIF China'),('Lithium','Lithium hydroxide; Lithium carbonate; Spodumene CIF China'),('Molybdenum','Molybdenum oxide (Platts)'),('Uranium','Uranium U3O8 (UxC)')])
add('Shanghai Futures Exchange',sh,[(x,x) for x in('Copper','Aluminium','Zinc','Silver','Lead','Tin','Nickel')]); add('Shanghai Futures Exchange',al,[('Aluminium','Alumina')])
add('Guangzhou Futures Exchange',gf,[('Silicon','Industrial silicon; Polysilicon'),('Lithium','Lithium carbonate')]); add('Guangzhou Futures Exchange',pt,[('Platinum-group metals','Platinum; Palladium')])
w=pd.DataFrame(T,columns='material exchange contracts source'.split())
NOP={'Caesium':'No market price: caesium metal is not traded in commercial quantities (USGS 2026, page 68)','Rubidium':'No market price; only small laboratory lots (USGS 2026, page 162)','Helium':'No yearly price series. USGS gives an estimated base price of about USD 12 per cubic metre in 2025 (page 100)','Coking coal':'Not covered by the sources used','Uranium':'Not covered by USGS; the futures contract is listed by CME'}
ms=pd.read_csv(sys.argv[5]).material
for x in ms:
    if x not in set(w.material): w.loc[len(w)]=[x,'No exchange contract found',NOP.get(x,'Sold in contracts between firms; the yearly price comes from a price report or from customs values'),'See prices.csv' if x not in NOP else '']
w.sort_values('material').to_csv(f'{data}/where_traded.csv',index=False); print((w.exchange!='No exchange contract found').sum(),w[w.exchange=='No exchange contract found'].material.nunique(),set(ms)-set(o.material))
