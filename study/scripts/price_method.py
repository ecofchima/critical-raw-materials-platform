"""Price equations of the U.S. Geological Survey, Open-File Report 2025-1047, equations 1 to 3 and 5.
n  : share of supply that is lost,  NI / (NI + S)
es : short-run price elasticity of supply (positive), ed : of demand (negative), table 3.2 of the same report
low  price ratio p solves  p**es - p**ed = n   (other producers can respond)
high price ratio         = (1 - n)**(1/ed)     (no producer can respond)"""
import math
def low(n,es,ed):
    if n<=0: return 1.0
    a,b=0.0,1.0
    f=lambda x: math.exp(es*x)-math.exp(ed*x)-n
    while f(b)<0: b*=2
    for _ in range(200):
        m=(a+b)/2
        if f(m)<0: a=m
        else: b=m
    return math.exp(b)
def high(n,ed): return math.inf if n>=1 else (1-n)**(1/ed)
if __name__=='__main__':
    # published example in the report: Russian palladium, elasticities 0.28 and -0.25, price +24%
    n=1.24**.28-1.24**-.25; print('n',round(n,3),'low',round(low(n,.28,-.25),3))
