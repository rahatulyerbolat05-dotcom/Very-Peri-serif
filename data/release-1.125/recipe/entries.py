import sys;sys.path.insert(0,'.')
from d import *
from flat2 import rings
def span(r,a,b):
    n=len(r);o=[r[a]];i=a
    while i!=b:i=(i+1)%n;o.append(r[i])
    return o
def forms(f):
    T={}
    for base,a,b in(('u',(145,403),(209,393)),('n',(148,412),(211,411))):
        r=list(rings(f,base))[0];i=[k for k,p in enumerate(r) if p[:2]==a][0];j=[k for k,p in enumerate(r) if p[:2]==b][0];T[base]=(a,b,span(r,i,j))
    return T
def scan(f):
    T=forms(f);out=[]
    for n in f.getGlyphOrder():
        if f['glyf'][n].isComposite():continue
        for q,r in enumerate(rings(f,n)):
            P={p[:2]:k for k,p in enumerate(r) if p[2]}
            for base,(a,b,s) in T.items():
                for (x,y),k in P.items():
                    if y!=a[1]:continue
                    d=x-a[0]
                    if (b[0]+d,b[1]) not in P:continue
                    t=span(r,k,P[b[0]+d,b[1]])
                    if len(t)>30 or max(p[1] for p in t)!=516:continue
                    out.append((n,base,d,q,[(x+d,y,o) for x,y,o in s]==t))
    return out
if __name__=='__main__':
    f=A['Italic'].f;R=scan(f);cm={}
    for c,n in f.getBestCmap().items():cm.setdefault(n,chr(c))
    for same in(True,False):print('точно как у автора' if same else 'своя версия',[(cm.get(n,n),b,d) for n,b,d,q,e in R if e==same])
