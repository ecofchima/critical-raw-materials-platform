"""Opens every reference link once and writes references.csv. DOIs are compared with Crossref or DataCite separately.
Usage: python3 refs_check.py references.txt references.csv"""
import sys,csv,subprocess,concurrent.futures as cf
src,out=sys.argv[1:3]
NEW={'eutech':'https://doi.org/10.2760/386650','eu23':'https://doi.org/10.2873/725585'}
def code(u):
    r=subprocess.run(['curl','-s','-m','25','-o','/dev/null','-w','%{http_code}']+([] if 'doi.org' in u else ['-L'])+[u],capture_output=True,text=True).stdout
    return r
rows=[l.rstrip('\n').split('|') for l in open(src) if l.count('|')==3]
for r in rows: r[3]=NEW.get(r[0],r[3])
with cf.ThreadPoolExecutor(6) as ex: st=list(ex.map(lambda r:code(r[3]),rows))
w=csv.writer(open(out,'w')); w.writerow(['key','short','full','url','status'])
for r,s in zip(rows,st): w.writerow(r+[s]); print(r[0],s,r[3])
