"""Step 1. Read the trade codes that USGS prints in its two reports.

MCS 2026: the "Tariff" table on each commodity page.
OFR 2025-1047 v2.0: table 2.1 (all commodities) and table 2.3 (US rare-earth codes).
Needs pdftotext (poppler). Line positions matter, so keep the -layout option.
"""
import csv
import re
import subprocess

from config import DERIVED, RAW


def to_text(name):
    out=DERIVED / (name+'.txt')
    subprocess.run(['pdftotext','-layout',str(RAW / (name+'.pdf')),str(out)],check=True)
    return out


def mcs(src,dst):
    L=open(src,encoding='utf8').read().split('\f')
    out=[];cur=None
    for pi,p in enumerate(L):
        ls=p.split('\n')
        head=[l.strip() for l in ls if l.strip()][:6]
        for h in head:
            if re.fullmatch(r"[A-Z][A-Z \-—–,()¹²0-9’']{2,60}",h) and not re.search(r'^(MINERAL|U\.S\.)',h): cur=h;break
        on=False
        for l in ls:
            if re.match(r'\s*Tariff:',l): on=True
            if on and re.search(r'Depletion Allowance|Government Stockpile',l): on=False
            if on:
                for m in re.finditer(r'(\d{4}\.\d{2}(?:\.\d{2,4})?)',l):
                    out.append((cur,pi+1,l[:m.start()].replace('Tariff:','').strip(),m.group(1)))
    csv.writer(open(dst,'w')).writerows([('commodity','pdf_page','item','hts')]+out)


def ofr(src,dst):
    L=open(src,encoding='utf8').read().replace('\u200b','').replace('\f','\n').split('\n')
    s=next(i for i,l in enumerate(L) if l.startswith('Table 2.1.')); e=next(i for i,l in enumerate(L) if l.strip().startswith('Trade Data for Rare') and i>s)
    rows=[];cur=None
    for i in range(s,e):
        l=L[i]
        if re.match(r'(Table|\[Trade|This app|Tariff|\d+ +Methodology)',l) or 'Appendix 2' in l or re.search(r'commodity +HTS|Mineral$|Assumed content|\(percent\)|Imports +Exports',l): 
            continue
        m=re.match(r'^ ([A-Z][A-Za-z]+(?:[ ,-]+[a-z(][A-Za-z()]*)*,?)(?=\s{2,}|$)',l)
        if m: cur=m.group(1).strip()
        else:
            c=re.match(r'^ {2,6}([a-z(][a-z() ]*?)(?=\s{2,}|$)',l)
            if c and cur: 
                new=cur+' '+c.group(1).strip()
                rows=[(new,*r[1:]) if r[0]==cur and r[3]==cur0 else r for r in rows]; cur=new
        if m: cur0=i
        for k in re.finditer(r'(?<![\d.(])\d{6,11}(?![\d.)])',l[:75]):
            side='import' if k.start()<44 else 'export'
            rows.append((cur,side,k.group(0),cur0))
    s=next(i for i,l in enumerate(L) if l.startswith('Table 2.3.'));cur=None
    for l in L[s:s+400]:
        m=re.match(r'^ ?([A-Z][a-z]+)? +(\d{10})\s',l)
        if m:
            cur=m.group(1) or cur; rows.append((cur,'both',m.group(2),0))
        if l.startswith('Appendix 3'):break
    csv.writer(open(dst,'w')).writerows([('commodity','side','code')]+[r[:3] for r in rows])


mcs(to_text('mcs2026'),DERIVED / 'mcs2026_tariff.csv')
ofr(to_text('ofr20251047'),DERIVED / 'ofr_table21.csv')
for f in ('mcs2026_tariff.csv','ofr_table21.csv'):
    print(f,sum(1 for _ in open(DERIVED / f))-1,'rows')
