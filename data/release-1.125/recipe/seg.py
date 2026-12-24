import math
import numpy as np
def expand(r):
    out=[];n=len(r)
    for i,(x,y,o) in enumerate(r):
        a,b,q=r[(i+1)%n];out.append((float(x),float(y),o))
        if not o and not q:out.append(((x+a)/2,(y+b)/2,1))
    return out
def segs(r):
    e=expand(r);k=next(i for i,p in enumerate(e) if p[2]);e=e[k:]+e[:k];e.append(e[0]);S=[];i=0
    while i<len(e)-1:
        if e[i+1][2]:S.append((e[i][:2],e[i+1][:2]));i+=1
        else:S.append((e[i][:2],e[i+1][:2],e[i+2][:2]));i+=2
    return [s for s in S if s[0]!=s[-1]]
def at(s,t):
    if len(s)==2:return tuple(s[0][i]+(s[1][i]-s[0][i])*t for i in(0,1))
    return tuple((1-t)**2*s[0][i]+2*t*(1-t)*s[1][i]+t*t*s[2][i] for i in(0,1))
def der(s,t):
    if len(s)==2:v=(s[1][0]-s[0][0],s[1][1]-s[0][1])
    else:v=tuple(2*(1-t)*(s[1][i]-s[0][i])+2*t*(s[2][i]-s[1][i]) for i in(0,1))
    l=math.hypot(*v) or 1;return v[0]/l,v[1]/l
def cut(s,t):
    if len(s)==2:m=at(s,t);return (s[0],m),(m,s[1])
    a=tuple(s[0][i]+(s[1][i]-s[0][i])*t for i in(0,1));b=tuple(s[1][i]+(s[2][i]-s[1][i])*t for i in(0,1));m=tuple(a[i]+(b[i]-a[i])*t for i in(0,1));return (s[0],a,m),(m,b,s[2])
def back(S,tol=.35):
    out=[]
    n=len(S)
    for i,s in enumerate(S):
        out.append((*s[0],1))
        if len(s)==3:out.append((*s[1],0))
    f=[p for i,p in enumerate(out) if not(p[2] and not out[i-1][2] and not out[(i+1)%len(out)][2] and abs((out[i-1][0]+out[(i+1)%len(out)][0])/2-p[0])+abs((out[i-1][1]+out[(i+1)%len(out)][1])/2-p[1])<.02)]
    keep=[]
    for x,y,o in f:
        p=(int(math.floor(x+.5)),int(math.floor(y+.5)),o)
        if not keep or p!=keep[-1]:keep.append(p)
    while len(keep)>1 and keep[0]==keep[-1]:keep.pop()
    w=[];m=len(keep)
    for i,(x,y,o) in enumerate(keep):
        a,b=keep[i-1],keep[(i+1)%m]
        if o and a[2] and b[2]:
            v=(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
            if v==0 and min(a[0],b[0])<=x<=max(a[0],b[0]) and min(a[1],b[1])<=y<=max(a[1],b[1]):continue
        w.append((x,y,o))
    return w
def flat(S,n=14):
    p=[]
    for s in S:p+= [s[0]] if len(s)==2 else [at(s,t) for t in np.linspace(0,1,n,endpoint=False)]
    return p
def find(S,x,y):
    b=(1e9,0,0)
    for i,s in enumerate(S):
        for t in np.linspace(0,1,41):
            p=at(s,t);d=(p[0]-x)**2+(p[1]-y)**2
            if d<b[0]:b=(d,i,t)
    return b[1],b[2],math.sqrt(b[0])
def swap(S,a,b,new):
    ia,ta,da=find(S,*a);ib,tb,db=find(S,*b);assert da<1.5 and db<1.5,(a,da,b,db)
    n=len(S)
    head=cut(S[ia],ta)[0] if ta>.001 else None;tail=cut(S[ib],tb)[1] if tb<.999 else None
    rest=[];j=(ib+1)%n
    while j!=ia:rest.append(S[j]);j=(j+1)%n
    if ta<=.001:head=None
    mid=segs_open(new)
    out=([tail] if tail else [])+rest+([head] if head else [])+mid
    k=[]
    for s in out:k.append(tuple((float(p[0]),float(p[1])) for p in s))
    for i in range(len(k)):
        p=k[i-1][-1];s=k[i]
        if math.hypot(p[0]-s[0][0],p[1]-s[0][1])>0:k[i]=(p,)+s[1:]
    return k
def segs_open(r):
    e=[]
    for i,p in enumerate(r):
        q=(float(p[0]),float(p[1]),p[2] if len(p)>2 else 1);
        if e and not e[-1][2] and not q[2]:e.append(((e[-1][0]+q[0])/2,(e[-1][1]+q[1])/2,1))
        e.append(q)
    S=[];i=0
    while i<len(e)-1:
        if e[i+1][2]:S.append((e[i][:2],e[i+1][:2]));i+=1
        else:S.append((e[i][:2],e[i+1][:2],e[i+2][:2]));i+=2
    return S
def leng(s,n=24):
    p=np.array([at(s,t) for t in np.linspace(0,1,n+1)]);return float(np.hypot(*np.diff(p,axis=0).T).sum())
def blunt(S,x,y,w=11.,reach=60.,h=.72):
    i,t,d=find(S,x,y);assert d<3,(x,y,d)
    n=len(S)
    def walk(dir_):
        P=[];L=0;j=i;u=t;last=at(S[i],t);k=0
        while L<reach and k<40:
            m=max(8,int(leng(S[j])*4));ts=np.linspace(u,1 if dir_>0 else 0,m)
            for v in ts:
                p=at(S[j],v);L+=math.hypot(p[0]-last[0],p[1]-last[1]);last=p;P.append((L,j,float(v),p))
                if L>=reach:break
            j=(j+dir_)%n;u=0 if dir_>0 else 1;k+=1
        return P
    A,B=walk(-1),walk(1)
    a=np.array([p[3] for p in A]);b=np.array([p[3] for p in B]);o=np.array(at(S[i],t))
    u=(a[-1]-o)/np.hypot(*(a[-1]-o))+(b[-1]-o)/np.hypot(*(b[-1]-o));u/=np.hypot(*u);v=np.array([-u[1],u[0]])
    da,db=(a-o)@u,(b-o)@u;na,nb=(a-o)@v,(b-o)@v
    for z in np.arange(1,reach*.9,.1):
        ka,kb=np.argmax(da>=z),np.argmax(db>=z)
        if da[ka]>=z and db[kb]>=z and abs(na[ka]-nb[kb])>=w:break
    else:raise ValueError((x,y))
    (_,ja,ta,pa),(_,jb,tb,pb)=A[ka],B[kb]
    ea=np.array(der(S[ja],ta));eb=-np.array(der(S[jb],tb));L=w*h
    new=[(*pa,1),(*(np.array(pa)+ea*L),0),(*(np.array(pb)+eb*L),0),(*pb,1)]
    return swap2(S,ja,ta,jb,tb,new),z
def swap2(S,ia,ta,ib,tb,new):
    n=len(S);head=cut(S[ia],ta)[0] if ta>.001 else None;tail=cut(S[ib],tb)[1] if tb<.999 else None
    rest=[];j=(ib+1)%n
    while j!=ia:rest.append(S[j]);j=(j+1)%n
    out=([tail] if tail else [])+rest+([head] if head else [])+segs_open(new)
    for i in range(len(out)):
        p=out[i-1][-1];s=out[i]
        if p!=s[0]:out[i]=(p,)+tuple(s[1:])
    return out
