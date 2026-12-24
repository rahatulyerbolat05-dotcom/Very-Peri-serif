import sys,math
from fontTools.ttLib import TTFont
import em9
from em9 import P
from em7 import D
SRC='VeryPeriSerifT1131-Italic.ttf'
M=dict(P,lean=.06,top1=179,bot=151,xb=216.5)
def var(top,low,**kw):
    d=dict(M);r=lambda y:194+.06*(y-250);a=r(440)+top;b=r(0)+low;l=(a-b)/440
    d.update(lean=l,mid=b+l*250,top1=179+top,bot=151+low,xb=216.5+low);d.update(kw);return d
def make(name,d,DX=15):
    f=TTFont(SRC);p,q=em9.put(f,.35,True,P=d,DX=DX);f.save(name);return f,p,q
if __name__=='__main__':
    import json
    from arch import solve
    q,_=solve(var(38,14));q['nt']=90
    json.dump({k:round(v,4) for k,v in q.items()},open('em-1.120.json','w'),indent=1)
