import math,itertools
from scipy.optimize import minimize
import numpy as np
from em7 import parts
from gapm import var,SRC
from fontTools.ttLib import TTFont
def bez(s,t):
    a,b,c,d=[np.array(p,float) for p in s];p=a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
    v=3*((b-a)*(1-t)**2+2*(c-b)*t*(1-t)+(d-c)*t*t);w=6*((c-2*b+a)*(1-t)+(d-2*c+b)*t)
    return p,v,w
def kap(s,n=40):
    o=[]
    for t in np.linspace(.0,1,n):
        p,v,w=bez(s,t);o.append((v[0]*w[1]-v[1]*w[0])/max(1e-9,math.hypot(*v))**3)
    return o
def cost(f,d,keys,x,ref):
    q=dict(d);q.update(dict(zip(keys,x)))
    try:c,z=parts(f,**q)
    except Exception:return 1e9
    a,b=z['o1'][0],z['o1'][1];k=kap(a)+kap(b);k=[-v*1000 for v in k];n=len(k)
    j=abs(k[39]-k[40]);neg=sum(max(0,.35-v)**2 for v in k);dk=sum((k[i+1]-k[i])**2 for i in range(n-1) if i!=39)
    dec=sum(max(0,k[i]-k[i+1])**2 for i in range(4,n-6));top=max(0,max(k)-26)**2
    th=0
    P=[bez(a,t)[0] for t in np.linspace(0,1,40)]+[bez(b,t)[0] for t in np.linspace(0,1,40)]
    I=[bez(z['i1'][0],t)[0] for t in np.linspace(0,1,60)]
    W=[(y,max(p[0]*1. for p in [min(P,key=lambda p:abs(p[1]-y))]),min(I,key=lambda p:abs(p[1]-y))[0]) for y in(170,240,310,380,430)]
    for (y,o,i),w in zip(W,ref):th+=((i-o)-w)**2
    return j*j*6+neg*400+dk*.25+dec*14+top*2+th*.35
def solve(d,ref=(43,39.5,35,31,28),keys=('sk','yk','tk','h0','h1','h2b','hk','h5','h6','sw')):
    f=TTFont(SRC);x0=[d.get(k,dict(sk=.5,yk=415,tk=25,h0=100,h1=115,h2b=28,hk=30,h5=105,h6=95,sw=.46)[k]) or 30 for k in keys];best=None
    B=dict(sk=(.35,.95),yk=(385,455),tk=(21,28),h0=(50,150),h1=(60,150),h2b=(12,45),hk=(14,60),h5=(60,160),h6=(50,150),sw=(.35,.7))
    for s in((1,1),(1.12,.98)):
        y=[min(max(v*(s[0] if i%2==0 else s[1]),B[k][0]+1e-6),B[k][1]-1e-6) for i,(k,v) in enumerate(zip(keys,x0))]
        r=minimize(lambda x:cost(f,d,keys,x,ref),y,method='L-BFGS-B',bounds=[B[k] for k in keys],options=dict(maxiter=120))
        r=minimize(lambda x:cost(f,d,keys,[min(max(v,B[k][0]),B[k][1]) for k,v in zip(keys,x)],ref),r.x,method='Nelder-Mead',options=dict(maxiter=900,xatol=.01,fatol=.01))
        if best is None or r.fun<best.fun:best=r
    q=dict(d);q.update({k:float(min(max(v,B[k][0]),B[k][1])) for k,v in zip(keys,best.x)});return q,best.fun
