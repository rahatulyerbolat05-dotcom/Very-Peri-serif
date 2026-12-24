import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import sys;sys.path.insert(0,REPO_+'/tools')
import numpy as np
from pathlib import Path
from text_rules import Setter
REPO=Path(REPO_)
NAT={K:Setter((REPO/f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').read_bytes()) for K in('Regular','Italic')}
STEP=10
def profile(s,name,lo=-240,hi=760):
    Y=np.arange(lo,hi+1,STEP)+.5;a=np.full(len(Y),np.inf);b=np.full(len(Y),-np.inf)
    for line in s.edge(name).geoms:
        p=np.array(line.coords)
        for (x0,y0),(x1,y1) in zip(p,p[1:]):
            if y0==y1:
                continue
            h=(Y>=min(y0,y1))&(Y<=max(y0,y1))
            if h.any():
                x=x0+(Y[h]-y0)*(x1-x0)/(y1-y0)-(Y[h]-250)*s.slant;a[h]=np.minimum(a[h],x);b[h]=np.maximum(b[h],x)
        X=p[:,0]-(p[:,1]-250)*s.slant;k=np.round((p[:,1]-Y[0])/STEP).astype(int);ok=(k>=0)&(k<len(Y))
        np.minimum.at(a,k[ok],X[ok]);np.maximum.at(b,k[ok],X[ok])
    return a,b
class Model:
    def __init__(s,setter,p,lo=-240,hi=760,near=1.):
        s.s=setter;s.p=p;s.lo,s.hi=lo,hi;s.c={};s.adv={g:setter.font['hmtx'][g][0] for g in setter.order};n=len(np.arange(lo,hi+1,STEP));y=np.arange(n)*STEP;s.dy2=(y[:,None]-y[None])**2.
        s.n=n
    def prof(s,g):
        if g not in s.c:s.c[g]=profile(s.s,g,s.lo,s.hi)
        return s.c[g]
    def energy(s,l,r,dx):
        R=s.prof(l)[1];L=s.prof(r)[0]+dx
        a=np.where(np.isfinite(R),R,-1e6);b=np.where(np.isfinite(L),L,1e6)
        d=np.maximum(b[None,:]-a[:,None],1.);q=d*d+s.dy2
        return float((q**(-s.p/2)).sum())
    def solve(s,l,r,target):
        q=-1/s.p;h=lambda x:s.energy(l,r,x)**q;T=target**q;x0=s.adv[l]-60.;x1=s.adv[l]+20.;f0,f1=h(x0)-T,h(x1)-T
        lo,hi=s.adv[l]-300.,s.adv[l]+400.
        for _ in range(12):
            if abs(f1)<1e-9 or abs(x1-x0)<.02:break
            x=x1-f1*(x1-x0)/(f1-f0) if f1!=f0 else (lo+hi)/2
            if f1>0:hi=min(hi,x1)
            else:lo=max(lo,x1)
            if not lo<=x<=hi:x=(lo+hi)/2
            x0,f0,x1=x1,f1,x;f1=h(x1)-T
        return x1
if __name__=='__main__':
    U='ABCDEFGHIJKLMNOPQRSTUVWXYZ';l='abcdefghijklmnopqrstuvwxyz'
    from concurrent.futures import ProcessPoolExecutor
    import itertools
    def job(a):
        K,p,name,A,B,lo,hi=a
        s=NAT[K];M=Model(s,p,lo,hi);cm=s.font.getBestCmap();E=[]
        for x in A:
            for y in B:
                q=s.set(x+y)
                if len(q)==2:E.append((x+y,q[0][0],q[1][0],q[0][1]+q[1][2],M.energy(q[0][0],q[1][0],q[0][1]+q[1][2])))
        t=float(np.exp(np.median(np.log([e[4] for e in E]))))
        r=[(M.solve(a_,b_,t)-dx,w) for w,a_,b_,dx,_ in E];v=np.array([q[0] for q in r]);m=np.median(v)
        return K,name,p,round(float(np.sqrt(np.mean(v**2))),1),round(float(np.median(np.abs(v))),1),round(float(np.quantile(np.abs(v),.9)),1),sorted(r)[:8],sorted(r)[-8:]
    import __main__;__main__.job=job
    J=[(K,p,n,A,B,lo,hi) for K in NAT for n,A,B,lo,hi in(('AA',U,U,-20,740),('aa',l,l,-20,520),('Aa',U,l,-20,740)) for p in(1.5,2.,2.5,3.,4.,6.)]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job,J):print(r[0],r[1],'p',r[2],'ошибка: ср.кв.',r[3],'медиана',r[4],'90%',r[5],[(w,round(d)) for d,w in r[6]][:5],[(w,round(d)) for d,w in r[7]][-5:])
