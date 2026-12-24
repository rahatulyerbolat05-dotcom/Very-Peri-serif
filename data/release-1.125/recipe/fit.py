import numpy as np
from scipy.optimize import least_squares
from fontTools.cu2qu import curve_to_quadratic
T=np.linspace(0,1,80)[:,None]
def bez(c):P=[np.asarray(p,float) for p in c];return (1-T)**3*P[0]+3*T*(1-T)**2*P[1]+3*T*T*(1-T)*P[2]+T**3*P[3]
def curv(c,e):
    P=[np.asarray(p,float) for p in c]
    d,s=((P[1]-P[0])*3,(P[0]-2*P[1]+P[2])*6) if e==0 else ((P[3]-P[2])*3,(P[1]-2*P[2]+P[3])*6)
    return (d[0]*s[1]-d[1]*s[0])/np.hypot(*d)**3
def chain(knots,tang,old,wk=60.,fixed=()):
    K=[np.asarray(k,float) for k in knots];D=[np.asarray(t,float)/np.hypot(*t) for t in tang];n=len(K)-1;L=[np.hypot(*(K[i+1]-K[i])) for i in range(n)]
    def cs(h):return [(K[i],K[i]+D[i]*h[2*i],K[i+1]-D[i+1]*h[2*i+1],K[i+1]) for i in range(n)]
    def res(h):
        C=cs(h);q=np.vstack([bez(c) for c in C]);d=np.sqrt(((old[:,None]-q[None])**2).sum(2)).min(1)
        j=[wk*20*(curv(C[i],1)-curv(C[i+1],0)) for i in range(n-1)];return np.r_[d/np.sqrt(len(d))*3,j]
    x0=np.repeat(L,2)*.4;r=least_squares(res,x0,bounds=(np.repeat(L,2)*.15,np.repeat(L,2)*.75));C=cs(r.x);q=np.vstack([bez(c) for c in C]);d=np.sqrt(((old[:,None]-q[None])**2).sum(2)).min(1)
    return C,float(d.max()),float(np.sqrt((d**2).mean()))
def quads(C,tol=.35):
    out=[]
    for c in C:
        q=curve_to_quadratic([tuple(p) for p in c],tol);out+=[(*q[0],1)]+[(*p,0) for p in q[1:-1]]
    return out+[(*C[-1][3],1)]
