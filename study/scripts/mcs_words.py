"""Lines of a world table in the USGS Mineral Commodity Summaries, with footnote numbers removed by font size."""
import re,pdfplumber
def lines(pdf,p):
    pg=pdf.pages[p-1]; ch=[c for c in pg.chars if c['text'].strip()]; from collections import Counter
    base=Counter(round(c['size'],1) for c in ch).most_common(1)[0][0]
    big=[c for c in ch if c['size']>base*.8]; small=[c for c in ch if c['size']<=base*.8]
    L={}
    for c in big: L.setdefault(round(c['bottom']/2.5),[]).append(c)
    ks=sorted(L); M=[]
    for k in ks:
        if M and k-M[-1][0]<=1: M[-1][1].extend(L[k])
        else: M.append([k,list(L[k])])
    out=[]
    for k,cs in M:
        cs.sort(key=lambda c:c['x0']); w=[]; b=sum(c['bottom'] for c in cs)/len(cs)
        for c in cs:
            if w and c['x0']-w[-1][2]<1.6: w[-1][0]+=c['text']; w[-1][2]=c['x1']
            else: w.append([c['text'],c['x0'],c['x1']])
        e=[(c['text'],c['x0']) for c in small if abs((c['top']+c['bottom'])/2-b+7)<6]
        out.append((b,w,e))
    return out
