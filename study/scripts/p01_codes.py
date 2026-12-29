"""Set 1. Product codes with material and stage.
Input : the replication folder (data/final/codes.csv, study_codes.csv).  Output: codes.csv
Stage rule, applied in this order to the HS 2007 code:
 scrap      heading 2620 (slag, ash, residues) and every subheading named "waste and scrap" as its only content
 raw        ores, concentrates and natural minerals: chapter 25 except 2519.90, headings 2602 to 2617 except 2613.10, 2701.12
 component  the codes this study added for parts made with a material (magnets, printed circuits)
 processed  everything else (chemicals, fertilisers, unwrought metal, powders, ferro-alloys, plates, wire, foil)
"""
import sys,re,pandas as pd
repo,out=sys.argv[1:3]
c=pd.read_csv(f'{repo}/data/final/codes.csv',dtype=str)
SCRAP=set('711230 711292 711299 740400 750300 760200 780200 790200 800200 810197 810297 810330 810420 810530 810830 810930 811020 811213 811222 811252'.split())
MIXED={'810600','811100','811292','811299'}
def stage(h):
    if h[:4]=='2620' or h in SCRAP: return 'scrap'
    if h=='253020' or h=='270112' or (h[:2]=='25' and h!='251990') or ('2602'<=h[:4]<='2617' and h!='261310'): return 'raw'
    return 'processed'
def position(h,s):
    if s=='raw': return 'ore, concentrate or natural mineral'
    if s=='scrap': return 'slag, ash or residue' if h[:4]=='2620' else 'waste and scrap'
    if h=='251990': return 'chemical or compound'
    if h=='261310': return 'roasted concentrate'
    if h[:2]=='31': return 'fertiliser'
    if h[:4] in('3206','3801') or h[:2] in('28',): 
        if h in('280450','280461','280469','280470','280480','280490','280519','280530'): return 'element or metal'
        return 'pigment' if h[:4]=='3206' else 'graphite product' if h[:4]=='3801' else 'chemical or compound'
    if h[:4]=='7202': return 'ferro-alloy'
    if h[:4] in('7401','7402','7501'): return 'intermediate metal product'
    if h[:4]=='8105' and h=='810520': return 'intermediate, unwrought metal and powder'
    if h in MIXED: return 'metal in several forms'
    if h[:2]=='71': return 'unwrought metal or powder' if h in('710610','710691') or h[4:]in('11','21','31','41') else 'semi-finished metal'
    if h[:4] in('7403','7405','7502','7601','7801','7901','8001'): return 'unwrought metal'
    if h[:4] in('7406','7504','7603','7903') or h=='780420': return 'powder or flakes'
    if h in('741011','741012','741021','741022','760711','760719','760720'): return 'foil'
    if h in('810110','810210'): return 'powder or flakes'
    if h in('810194','810294','810320','810411','810419','810430','810820','810920','811010','811212','811221','811251'): return 'unwrought metal or powder'
    return 'semi-finished metal or article'
N={'810600':'Metal, articles and scrap are in one code and cannot be separated.','811100':'Metal, articles and scrap are in one code and cannot be separated.',
 '811292':'Unwrought metal, powder and scrap of seven metals are in one code.','811299':'Articles of seven metals are in one code.',
 '252930':'Leucite and nepheline: the OECD list places this code under fluorspar, although the mineral is closer to feldspar.',
 '260600':'Bauxite.','261590':'Ores of three metals in one code.','261690':'Also holds gold ores, because the code covers all precious metals except silver.',
 '270112':'All bituminous coal. Coking coal and power-station coal are not separated in HS 2007.',
 '320611':'Kept apart from main results in the dataset.','284430':'Kept apart from main results in the dataset.',
 '280450':'Boron and tellurium in one code.','282560':'Germanium oxide and zirconium dioxide in one code. Most of the weight is zirconium dioxide.'}
r=[]
for x in c.itertuples():
    ms=[m.strip() for m in x.materials_all.split(';')]
    s=stage(x.hs2007); note=[N.get(x.hs2007,'')]
    if str(x.network_all).endswith('kept apart') and 'Kept apart' not in note[0]: note.append('Kept apart from main results in the dataset.')
    for m in ms:
        if x.hs2007[:4]=='3801': m='Artificial graphite'if x.hs2007=='380110' else m
        r.append([x.hs2007,m,s,position(x.hs2007,s),x.description,int(str(x.network_all).startswith('Shared')),'OECD list' if m in str(x.materials_oecd) else 'other published list',' '.join(n for n in note if n)])
A='Added by this study. '
st=[('850511','Rare-earth elements','component','magnet',1,A+'Mixes rare-earth, alnico and other metal magnets. Use 2007 to 2023 only.'),
 ('853400','Copper','component','printed circuit',1,A+'Names no material; made with copper foil. Use 2007 to 2023 only.')]
d=dict(pd.read_csv(f'{repo}/data/final/study_codes.csv',dtype=str)[['hs2007','description']].values)
for h,m,s,p,sh,n in st: r.append([h,m,s,p,d[h],sh,'added by this study',n])
o=pd.DataFrame(r,columns='hs2007 material stage position description shared_code source note'.split())
o.to_csv(f'{out}/codes.csv',index=False)
print(len(o),o.hs2007.nunique(),'codes');print(o.groupby('stage').hs2007.nunique());print(o.material.nunique());print(o.groupby(['stage','position']).hs2007.nunique())
print('no code:',set(pd.read_csv(f'{repo}/data/inputs/official_lists.csv').iloc[:,0])-set(o.material))
