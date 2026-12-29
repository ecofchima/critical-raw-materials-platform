"""Centralities of De Benedictis, Nenci, Santoni, Tajoli and Vicarelli (2014), equations 3 to 12 (CEPII working paper 2013-24).
W is a square array: W[i,j] is the value that i exports to j."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
def eigen(W):
    """Principal eigenvector with unit length. Empty when no group of countries trades in both directions (largest eigenvalue 0)."""
    n=len(W); m=W.max()
    if m<=0: return np.full(n,np.nan)
    v,V=np.linalg.eig(W/m); k=np.argmax(v.real)
    if v[k].real<1e-9: return np.full(n,np.nan)
    if (np.abs(v-v[k])<1e-9).sum()>1: return np.full(n,np.nan)
    x=np.abs(V[:,k].real); return x/np.linalg.norm(x)
def closeness(W,weighted=True):
    """Eq. 8 and 10. Length of a link = mean link value / its value (weighted) or 1. Unreachable pairs take the mean length of the
    reachable ones, as in footnote 21 of the paper."""
    n=len(W); L=np.zeros_like(W,float); on=W>0
    L[on]=(W[on].mean()/W[on]) if weighted else 1.0
    D=dijkstra(csr_matrix(L),directed=True); np.fill_diagonal(D,np.nan)
    def side(D):
        out=np.full(n,np.nan)
        for i in range(n):
            r=D[i][~np.isnan(D[i])]; f=np.isfinite(r)
            if f.any(): out[i]=len(r)/(r[f].sum()+(~f).sum()*r[f].mean())
        return out
    return side(D),side(D.T),np.isfinite(D).sum(1),np.isfinite(D).sum(0)
def centralities(W):
    n=len(W); t=W.sum(); co,ci,ro,ri=closeness(W); uo,ui,_,_=closeness(W,False); b=(W>0).astype(float)
    return dict(out_degree=b.sum(1)/(n-1),in_degree=b.sum(0)/(n-1),out_strength_musd=W.sum(1)/(n-1),in_strength_musd=W.sum(0)/(n-1),
      out_strength_share=W.sum(1)/t,in_strength_share=W.sum(0)/t,out_closeness=co,in_closeness=ci,out_closeness_unweighted=uo,in_closeness_unweighted=ui,
      countries_reached=ro,countries_reached_by=ri,out_eigenvector=eigen(W),in_eigenvector=eigen(W.T))
