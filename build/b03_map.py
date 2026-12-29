"""Step 3. Two small tables that join the world map to the trade data.

Usage: python3 b03_map.py DATASET_DIR
Writes site/data/iso_numeric.csv (country number of the map, iso3) and map_centres.csv (a point for places too small for the map)
"""
import sys,json
from pathlib import Path
import pandas as pd
DS=Path(sys.argv[1]); O=Path(__file__).resolve().parents[1]/'site/data'
c=pd.read_csv(DS/'data/final/countries.csv',keep_default_na=False,dtype={'code':str})
FIX={'840':'USA','842':'USA','356':'IND','699':'IND','578':'NOR','579':'NOR','756':'CHE','757':'CHE','250':'FRA','251':'FRA','158':'S19','732':'ESH','304':'GRL','729':'SDN','736':'SDN','728':'SSD','260':'ATF','238':'FLK','010':'ATA'}
r={str(k).zfill(3):v for k,v in zip(c.code,c.iso3)}; r.update(FIX)
t=json.load(open(Path(__file__).resolve().parents[1]/'site/assets/countries-110m.json'))
print('on the map without a trade code:',[g['properties']['name'] for g in t['objects']['countries']['geometries'] if g.get('id') not in r])
pd.DataFrame(sorted(r.items()),columns=['num','iso3']).to_csv(O/'iso_numeric.csv',index=False)
m=pd.read_csv(DS/'report/inputs/map_centres.csv',dtype=str); m['iso']=m.num.str.zfill(3).map(r); m=m.dropna().drop_duplicates('iso'); m[['iso','lon','lat']].to_csv(O/'map_centres.csv',index=False); print(len(m),'points')
