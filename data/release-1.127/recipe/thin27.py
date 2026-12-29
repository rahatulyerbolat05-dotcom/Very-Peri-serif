import numpy as np
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.ops import unary_union
THIN,STEM=27.,66.
TOP,LOW=np.array([510.,516.,583.,720.,730.,740.,748.]),np.array([0.,-9.,-205.,-215.])
REACH,BLUR,STEP,TURN,STIFF=200.,24.,5.,8.,15.
class Flat(BasePen):
    def __init__(s,g):super().__init__(g);s.c=[]
    def _moveTo(s,p):s.c.append([p])
    def _lineTo(s,p):s.c[-1].append(p)
    def _curveToOne(s,b,c,d):
        a=s.c[-1][-1]
        for t in np.linspace(0,1,13)[1:]:s.c[-1].append(tuple((1-t)**3*a[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*d[i] for i in(0,1)))
    def _qCurveToOne(s,b,c):
        a=s.c[-1][-1]
        for t in np.linspace(0,1,13)[1:]:s.c[-1].append(tuple((1-t)**2*a[i]+2*t*(1-t)*b[i]+t*t*c[i] for i in(0,1)))
    def _closePath(s):pass
def turn(c):return sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)))/2
def shape(gs,n):
    p=Flat(gs);gs[n].draw(p);P=[(Polygon(c).buffer(0),turn(c)) for c in p.c if len(c)>2]
    if not P:return None
    big=max(P,key=lambda q:abs(q[1]))[1];pos=unary_union([q for q,a in P if a*big>0]);neg=[q for q,a in P if a*big<0];return pos.difference(unary_union(neg)) if neg else pos
def edges(z):
    E=[]
    for g in(z.geoms if hasattr(z,'geoms') else [z]):
        if g.geom_type!='Polygon':continue
        for r in[g.exterior,*g.interiors]:c=np.array(r.coords);E.append(np.c_[c[:-1],c[1:]])
    return np.vstack(E)
def across(E,p,n):
    a=p-n*.6;d=-n;q,r=E[:,:2],E[:,2:]-E[:,:2];den=d[:,None,0]*r[None,:,1]-d[:,None,1]*r[None,:,0];w=q[None]-a[:,None]
    with np.errstate(divide='ignore',invalid='ignore'):
        t=(w[...,0]*r[None,:,1]-w[...,1]*r[None,:,0])/den;u=(w[...,0]*d[:,None,1]-w[...,1]*d[:,None,0])/den
    t=np.where((abs(den)>1e-9)&(u>=-1e-6)&(u<=1+1e-6)&(t>1e-6),t,np.inf).min(1);return np.where(np.isfinite(t),t+.6,200.)
def grow(T,h):
    n=np.where(T<=THIN,T*h/THIN,np.where(T<STEM,h+(T-THIN)*(STEM-h)/(STEM-THIN),T));return (n-T)/2
def hold(y,ny):
    d=lambda Z:abs(y[:,None]-Z[None]).min(1);bell=lambda q:.5+.5*np.cos(np.pi*np.clip(q/REACH,0,1));return np.where(ny>0,bell(d(TOP)),bell(d(LOW)))*np.clip(abs(ny)/.6,0,1)
def unit(v):
    d=np.hypot(*v);return v/d if d>1e-9 else np.zeros(2)
def track(P,fl):
    n=len(P);N=[]
    for i in range(n):
        j=(i+1)%n;N.append(({i:1.},bool(fl[i]&1)))
        if not fl[i]&1 and not fl[j]&1:N.append(({i:.5,j:.5},True))
    k=next(i for i,o in enumerate(N) if o[1]);N=N[k:]+N[:k];S=[];i=0;m=len(N)
    while i<m:
        if N[(i+1)%m][1]:S.append((N[i][0],None,N[(i+1)%m][0]));i+=1
        else:S.append((N[i][0],N[i+1][0],N[(i+2)%m][0]));i+=2
    return S
def blur(g,s,ds,breaks,size):
    if breaks:
        k=breaks[0];r=np.roll(np.arange(len(g)),-k);cut=[(b-k)%len(g) for b in breaks]+[len(g)];parts=[r[a:b] for a,b in zip(cut,cut[1:]) if b>a];out=g.copy()
        for q in parts:
            x=np.cumsum(ds[q])-ds[q]/2;K=np.exp(-.5*((x[:,None]-x[None])/BLUR)**2)*ds[q][None];out[q]=(K@g[q])/K.sum(1)
        return out
    x=np.cumsum(ds)-ds/2;d=abs(x[:,None]-x[None]);d=np.minimum(d,size-d);K=np.exp(-.5*(d/BLUR)**2)*ds[None];return (K@g)/K.sum(1)
def solve(font,name,h):
    lean=font['post'].italicAngle!=0;G=font['glyf'];P,ends,fl=G[name].getCoordinates(G);P=np.array(P,float);z=shape(font.getGlyphSet(),name)
    if z is None or z.is_empty:return P
    E=edges(z);rings=[];s=0
    for e in ends:rings.append((s,e+1));s=e+1
    side=np.sign(max((turn(P[a:b]) for a,b in rings),key=abs));F=[]
    for a,b in rings:
        q=P[a:b];n=b-a
        if n<3:continue
        S=track(q,fl[a:b]);at=lambda c:sum(w*q[i] for i,w in c.items());rows=[]
        for k,(A,C,B) in enumerate(S):
            pa,pb=at(A),at(B);pc=at(C) if C else (pa+pb)/2;L=np.hypot(*(pc-pa))+np.hypot(*(pb-pc))
            if L<1e-6:continue
            m=max(3,int(round(L/STEP)));T=(np.arange(m)+.5)/m
            for t in T:
                v=(1-t)*(pc-pa)+t*(pb-pc);v=unit(v if np.hypot(*v)>1e-9 else pb-pa);w={}
                slope={}
                for c,f,e_ in((A,(1-t)**2,2*t-2),(C,2*t*(1-t),2-4*t),(B,t*t,2*t)) if C else ((A,1-t,-1.),(B,t,1.)):
                    for i,x in c.items():w[i]=w.get(i,0.)+f*x;slope[i]=slope.get(i,0.)+e_*x
                rows.append((w,sum(x*q[i] for i,x in w.items()),v,L/m,k,t,slope,max(L*.25,np.hypot(*(2*(1-t)*(pc-pa)+2*t*(pb-pc))) if C else L)))
        p=np.array([r[1] for r in rows]);v=np.array([r[2] for r in rows]);nr=np.c_[v[:,1],-v[:,0]]*side;ds=np.array([r[3] for r in rows]);wide=across(E,p,nr);far=p-nr*wide[:,None];g=grow(wide,h)*(1-hold(p[:,1],nr[:,1])+hold(far[:,1],-nr[:,1]));seg=[r[4] for r in rows];br=[]
        for i in range(len(rows)):
            j=i-1
            if seg[i]!=seg[j]:
                A,C,B=S[seg[i]];a1=at(C) if C else at(B);v1=unit(a1-at(A));A0,C0,B0=S[seg[j]];b0=at(C0) if C0 else at(A0);v0=unit(at(B0)-b0)
                if v0@v1<np.cos(np.radians(30)):br.append(i)
        F.append((a,q,fl[a:b],rows,p,v,nr,ds,blur(g,None,ds,br,ds.sum()),n))
    new=P.copy()
    for a,q,f,rows,p,v,nr,ds,g,n in F:
        M=len(rows);R=np.zeros((3*M+2*n,2*n));y=np.zeros(len(R));sq=np.sqrt(ds)
        for r,o in enumerate(rows):
            for i,x in o[0].items():R[3*r,2*i:2*i+2]=x*nr[r]*sq[r]
            for i,x in o[6].items():R[3*r+1,2*i]=R[3*r+2,2*i+1]=x*sq[r]*STIFF/o[7]
            y[3*r]=g[r]*sq[r]
        R[3*M:]=np.eye(2*n)*.05;C=[]
        for i in range(n):
            j,k=i-1,(i+1)%n;d=q[k]-q[i]
            if np.hypot(*d)>2:
                for ax in(0,1):
                    if abs(d[ax])<=1.01 and abs(d[1-ax])>2 and (ax or not lean or d[0]==0 and f[i]&1 and f[k]&1 and abs(d[1])>20):c=np.zeros(2*n);c[2*i+ax]=1;c[2*k+ax]=-1;C.append(c)
            if f[i]&1:
                u,w=q[i]-q[j],q[k]-q[i];lu,lw=np.hypot(*u),np.hypot(*w)
                if lu>1e-6 and lw>1e-6 and (u@w)/(lu*lw)>np.cos(np.radians(TURN)):
                    r=lu/(lu+lw)
                    for ax in(0,1):c=np.zeros(2*n);c[2*i+ax]=1;c[2*j+ax]-=1-r;c[2*k+ax]-=r;C.append(c)
        A=R.T@R;b=R.T@y
        if C:
            C=np.array(C);W=1e5;A=A+W*C.T@C
        new[a:a+n]=q+np.linalg.solve(A,b).reshape(-1,2)
    return neat(P,new,rings,fl)
def parts(z):
    if z is None:return 0,0
    g=[p for p in(z.geoms if hasattr(z,'geoms') else [z]) if p.area>60];return len(g),sum(1 for p in g for r in p.interiors if r.length>12)
def ring(P,ends,fl):
    P=np.array(P,float);C=[];s=0
    for e in ends:
        q=P[s:e+1];S=track(q,fl[s:e+1]);at=lambda c:sum(w*q[i] for i,w in c.items());o=[]
        for A,c,B in S:
            a,b=at(A),at(B);m=at(c) if c else (a+b)/2
            for t in np.linspace(0,1,13)[:-1]:o.append((1-t)**2*a+2*t*(1-t)*m+t*t*b)
        C.append(np.array(o));s=e+1
    Q=[(Polygon(c).buffer(0),turn(c)) for c in C if len(c)>2];big=max(Q,key=lambda q:abs(q[1]))[1];pos=unary_union([q for q,a in Q if a*big>0]);neg=[q for q,a in Q if a*big<0];return pos.difference(unary_union(neg)) if neg else pos
def careful(font,name,h):
    P,ends,fl=font['glyf'][name].getCoordinates(font['glyf']);was=parts(ring(P,ends,fl))
    for x in(h,h+4,h+7,h+10):
        q=solve(font,name,x)
        if parts(ring(q,ends,fl))==was:return q,x
    return np.array(P,float),27.
def bend(a,p,b):
    u,w=p-a,b-p;lu,lw=np.hypot(*u),np.hypot(*w)
    return np.degrees(np.arctan2(u[0]*w[1]-u[1]*w[0],u@w)) if lu>1e-6 and lw>1e-6 else 0.
def neat(P,new,rings,fl):
    out=np.round(new)
    for a,b in rings:
        n=b-a
        if n<3:continue
        q,t,o=P[a:b],new[a:b],out[a:b];smooth=[i for i in range(n) if fl[a+i]&1 and abs(bend(q[i-1],q[i],q[(i+1)%n]))<TURN];was={i:bend(q[i-1],q[i],q[(i+1)%n]) for i in smooth};near={i:[k for k in((i-1)%n,i,(i+1)%n) if k in was] for i in range(n)};flat={}
        for i in range(n):
            k=(i+1)%n;d=q[k]-q[i]
            for ax in(0,1):
                if d[ax]==0 and abs(d[1-ax])>2:flat.setdefault((i,ax),[]).append(k);flat.setdefault((k,ax),[]).append(i)
        for _ in range(4):
            for i in range(n):
                best=None
                for x in(-1,0,1):
                    for y in(-1,0,1):
                        c=np.round(t[i])+(x,y)
                        if any(c[ax]!=o[k][ax] for ax in(0,1) for k in flat.get((i,ax),())):continue
                        old=o[i].copy();o[i]=c;e=((c-t[i])**2).sum()+.12*sum((bend(o[k-1],o[k],o[(k+1)%n])-was[k])**2 for k in near[i]);o[i]=old
                        if best is None or e<best[0]-1e-9:best=(e,c)
                if best is not None:o[i]=best[1]
        out[a:b]=o
    return out
