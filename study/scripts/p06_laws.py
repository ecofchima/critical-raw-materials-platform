"""Set 5. Laws and plans, one kind in each row. Input: laws_and_lists.csv of the report (each row with its source) and official_lists.csv.
Outputs: laws.csv, list_counts.csv, list_materials.csv
kind: law, regulation, list, export measure, import measure (binding or official lists) and strategy, plan, agreement (not laws)."""
import sys,pandas as pd
repo,out=sys.argv[1:3]
L=pd.read_csv(f'{repo}/report/inputs/laws_and_lists.csv')
K={('European Union',2024):[('law','Critical Raw Materials Act, Regulation (EU) 2024/1252','Sets goals for the whole EU for 2030. At least 10% of what the EU uses in a year should be extracted in the EU, 40% processed in the EU and 25% recycled in the EU. No more than 65% of any strategic material should come from one country outside the EU'),('list','Lists of strategic and critical raw materials, annexes I and II of Regulation (EU) 2024/1252','34 critical materials, 17 of them strategic')],
('European Union',2025):[('plan','RESourceEU action plan','Magnet recycling, joint purchases and faster projects'),('plan','Proposed changes to the Critical Raw Materials Act','Draft law. It has no legal effect until it is adopted')],
('United States',2025):[('law','Energy Act of 2020, section 7002','Orders the government to publish and update a list of critical minerals'),('list','Final 2025 List of Critical Minerals','60 minerals. Copper, silver, lead, potash, silicon and rhenium are among the additions')],
('United States',2026):[('import measure',None,None)],('United States and Mexico',2026):[('agreement',None,None)],
('Canada',2022):[('strategy','Canadian Critical Minerals Strategy','Government strategy for critical minerals'),('list','Canadian list of critical minerals','34 minerals, including copper, cobalt, gallium, graphite and rare earths')],
('Mexico',2023):[('law',None,None)],('Mexico',2022):[('regulation',None,None)],('China','Mineral Resources Law, revised'):[('law',None,None)],('China','Regulations on the implementation of the Mineral Resources Law'):[('regulation',None,None)],
('China','Regulations on Rare Earth Management, State Council Decree 785'):[('regulation',None,None)],('China','Export controls on gallium, germanium, antimony, graphite, rare earths and other metals'):[('export measure',None,None)],
('Japan',2022):[('law','Economic Security Promotion Act','Allows the government to support the stable supply of critical goods, including minerals'),('list','Minerals named in the policy on stable supply of critical minerals',"35 minerals, including cobalt, gallium, graphite and rare earths. Copper is not listed"),('strategy','Policy on stable supply of critical minerals','Government policy, revised 30 March 2026')],
('Korea',2024):[('law',None,None)],('Korea',2026):[('strategy','Resource security roadmap','Announced 23 September 2026'),('list','List of core minerals','38 minerals in force. The roadmap announces 51, which still needs a change of the official notice')],
('India',2023):[('law','Mines and Minerals Act, changed in 2023','24 critical minerals were added to the Act'),('list','Indian list of critical minerals','30 critical minerals')],('India',2025):[('strategy',None,None)],
('Australia',2023):[('list',None,None)],('Australia',2026):[('strategy',None,None)],('New Zealand',2025):[('list',None,None)],
('United Kingdom',2025):[('strategy',None,None)],('Norway',2023):[('strategy',None,None)],('Türkiye',2025):[('list',None,None)],('Ukraine',2023):[('list',None,None)],('Kazakhstan',2023):[('plan',None,None)],('Indonesia',2026):[('list',None,None)],
('Philippines',2026):[('regulation',None,None)],('Viet Nam',2025):[('law','Law on Geology and Minerals, changed in December 2025','Rare earths only through companies chosen by the State'),('export measure','Ban on exports of raw rare earths, in the Law on Geology and Minerals','Raw rare earths may not be exported')],
('Malaysia',2024):[('export measure',None,None)],('Brazil',2026):[('law',None,None)],('Chile',2026):[('strategy',None,None)],('Colombia',2023):[('list',None,None)],('Argentina',2024):[('law',None,None)],
('DR Congo',2018):[('list',None,None)],('DR Congo',2025):[('export measure',None,None)],('South Africa',2025):[('strategy','Critical Minerals and Metals Strategy','Government strategy for critical minerals'),('list','List in the Critical Minerals and Metals Strategy','21 minerals and metals, 5 of them of high criticality. Manganese, chrome, platinum, iron ore and coal rank highest')],
('Zambia',2024):[('strategy',None,None)],('Namibia',2023):[('export measure',None,None)],('Zimbabwe',2022):[('export measure',None,None)],('Taiwan*',2026):[('strategy',None,None)]}
R=[];n=0
for x in L.itertuples():
    k=K.get((x.economy,x.instrument)) or K[(x.economy,x.year if isinstance(x.year,int) else int(x.year) if str(x.year).isdigit() else x.year)]
    src='Official text or page' if ('fficial' in x.how_read and 'no official' not in x.how_read and 'date read' not in x.how_read and 'second official' not in x.how_read) else 'Official page' if 'fficial page' in x.how_read else 'Other source: '+x.how_read
    if x.economy=='China' and 'Export controls' in x.instrument: src='Official text for the announcement linked; other measures from press reports'
    for kind,name,scope in k:
        n+=1; R.append([n,x.economy,name or x.instrument,kind,'Laws, rules and lists' if kind in('law','regulation','list','export measure','import measure') else 'Strategies, plans and agreements',x.year,x.status,scope or x.scope,x.link,src])
o=pd.DataFrame(R,columns='id economy instrument kind group year status what_it_does link source_read'.split())
o.loc[o.economy=='Korea','economy']='Korea, Republic of'; o.to_csv(f'{out}/laws.csv',index=False)
print(o.groupby(['group','kind']).size()); print(o[['economy','instrument','kind','source_read']].to_string())
A=pd.read_csv(f'{repo}/data/inputs/official_lists.csv').set_index('material')
N=[('usgs_2025','United States','Final 2025 List of Critical Minerals',60,'Names every rare earth and every platinum metal on its own line'),
('eu_2024','European Union','Critical raw materials, Regulation (EU) 2024/1252, annex II',34,'Names light and heavy rare earths separately, and platinum metals as one group'),
('japan_2026','Japan','Minerals named in the 2026 policy',35,'Names rare earths and platinum metals as groups. Some lines hold two materials'),
('korea_38','Korea, Republic of','Core minerals, list in force',38,'Names 7 rare earths and the platinum metals one by one'),
('korea_51','Korea, Republic of','Core minerals, list announced in September 2026',51,'Names 17 rare earths and the platinum metals one by one')]
C=[];M=[]
for c,e,t,n,h in N:
    m=A.index[A[c]=='x']; C.append([e,t,n,len(m),h]); M+= [[e,t,x] for x in m]
pd.DataFrame(C,columns='economy list printed_count comparable_count how_groups_are_named'.split()).to_csv(f'{out}/list_counts.csv',index=False)
pd.DataFrame(M,columns='economy list material'.split()).to_csv(f'{out}/list_materials.csv',index=False)
print(pd.DataFrame(C).to_string())
