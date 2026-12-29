"""Checks our centralities against tables 1 and 2 of De Benedictis et al. (2014), all products, 2007. Usage: python3 check_debenedictis.py BACI.zip [COUNTRIES]
The paper has 178 countries and an older BACI, so we keep the 178 largest traders. Levels cannot match exactly; ranks should."""
import sys,zipfile,pandas as pd,numpy as np
from network import centralities
z=zipfile.ZipFile(sys.argv[1]); f=[n for n in z.namelist() if 'Y2007' in n][0]
d=pd.concat(x.groupby(['i','j']).v.sum() for x in pd.read_csv(z.open(f),usecols=['i','j','v'],chunksize=3_000_000)).groupby(level=[0,1]).sum()
c=sorted(set(d.index.get_level_values(0))|set(d.index.get_level_values(1))); keep=int(sys.argv[2]) if len(sys.argv)>2 else 178
c=sorted((d.groupby(level=0).sum().reindex(c,fill_value=0)+d.groupby(level=1).sum().reindex(c,fill_value=0)).nlargest(keep).index); W=d.unstack(fill_value=0).reindex(index=c,columns=c,fill_value=0).values.astype(float)
r=pd.DataFrame(centralities(W),index=c); print(len(c),'countries')
P={4:(1880.917,20843.3,.11901,.31131,.00003,.00108),784:(788635,694503.6,.84608,.41277,.04276,.04072),32:(323668.9,244444.3,.80289,.40881,.01575,.01512),36:(823285.5,869600,.84254,.41627,.06398,.06164),704:(307967.3,361909.4,.82077,.41135,.02439,.0185),710:(502145.9,460072.9,.81734,.40969,.03207,.02632),894:(34256.3,22570.01,.67041,.36212,.00138,.00061),716:(21609.34,18506.23,.6039,.35782,.00074,.00051),24:(187955,68658.4,.82343,.37339,.02293,.00396),8:(6845.41,24469.3,.48718,.34375,.00032,.00093)}
k=['out_strength','in_strength','out_closeness','in_closeness','out_eigenvector','in_eigenvector']; p=pd.DataFrame(P,index=k).T; q=r.loc[p.index,['out_strength_musd','in_strength_musd','out_closeness','in_closeness','out_eigenvector','in_eigenvector']]; q.columns=k
q.iloc[:,:2]*=(len(c)-1)/177
o=p.join(q,lsuffix='_paper',rsuffix='_ours').sort_index(axis=1); print(o.round(5).to_string()); print('correlation',{x:round(p[x].corr(q[x],method='pearson'),4) for x in k}); print('rank',{x:round(p[x].corr(q[x],method='spearman'),3) for x in k})
