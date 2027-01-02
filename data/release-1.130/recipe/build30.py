import json,os,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from math import atan2,degrees,hypot
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=Path(os.environ.get('VERY_PERI_REPO') or HERE.parents[2]);os.environ['VERY_PERI_REPO']=str(REPO);sys.path[:0]=[str(REPO/'data/release-1.127/recipe'),str(REPO/'tools')]
from fontTools.cu2qu import curves_to_quadratic
from build27 import NATIVE,PLACE,classed,groups,matrix,maxCtxFont,ordered,outline,settle,TTFont
import hint27,text_rules
from store27 import pairs,read,write
DATA=HERE.parent;MASTERS=REPO/'data/release-1.128/masters';STYLES=('Regular','Italic');ERROR=.5;SPLIT=24
def one(f,i):
    keep=text_rules.scripts;text_rules.scripts=lambda _:{'x':[i]}
    try:return text_rules.kerning(f,'x')
    finally:text_rules.scripts=keep
def dots(line):return [(*map(int,p.rstrip('~').split(',')),p[-1]!='~') for p in line.split(' ')]
def off(u,v):return abs(degrees(atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
def aim(point,ends):
    x,y=round(point[0]),round(point[1]);ends=[(n,u) for n,u in ends if hypot(point[0]-n[0],point[1]-n[1])>=4]
    cost=lambda q:sum(off(u,(q[0]-n[0],q[1]-n[1])) for n,u in ends if q!=n)+.6*hypot(q[0]-point[0],q[1]-point[1])
    return min(((x+i,y+j) for i in(0,-1,1) for j in(0,-1,1)),key=cost)
def whole(curve,line):
    m=len(line)-1;out=[(round(x),round(y)) for x,y in line]
    if m>1:
        way=lambda a,b,c:(b[0]-a[0],b[1]-a[1]) if b!=a else (c[0]-a[0],c[1]-a[1]);first,last=(out[0],way(*curve[:3])),(out[-1],way(*curve[:0:-1]))
        if m==2:out[1]=aim(line[1],(first,last))
        else:out[1],out[-2]=aim(line[1],(first,)),aim(line[-2],(last,))
    return out
def quadratic(base,thin):
    out=[]
    for a,b in zip(base,thin):
        a,b=dots(a),dots(b);assert [p[2] for p in a]==[p[2] for p in b] and a[0][2];n=len(a);i=0;P,Q=[(*a[0][:2],1)],[b[0][:2]]
        while i<n:
            j=i+1
            while not a[j%n][2]:j+=1
            c,d=([r[k%n][:2] for k in range(i,j+1)] for r in(a,b))
            p,q=c,d
            if j-i>1:c,d=curves_to_quadratic([c,d],[ERROR,ERROR],all_quadratic=True)
            c,d=whole(p,c),whole(q,d);m=len(c)-1;P+=[(x,y,int(k==m)) for k,(x,y) in enumerate(c) if k];Q+=d[1:];i=j
        assert P[0]==P[-1] and Q[0]==Q[-1];P.pop();Q.pop();twins=[i for i in range(len(P)) if P[i][:2]==P[i-1][:2] and Q[i]==Q[i-1]];spare={i if not P[i][2] or P[i-1][2] else (i-1)%len(P) for i in twins};k=[i for i in range(len(P)) if i not in spare];P,Q=[P[i] for i in k],[Q[i] for i in k];s=next(i for i,p in enumerate(P) if p[2]);P,Q=P[s:]+P[:s],Q[s:]+Q[:s];out.append((P[:1]+P[:0:-1],Q[:1]+Q[:0:-1]))
    return [p for p,_ in out],[q for _,r in out for q in r]
def split(c,a,b):
    p=lambda u,v,w:tuple(sum(k*z for k,z in zip(((1-u)*(1-v)*(1-w),(1-u)*(1-v)*w+(1-u)*v*(1-w)+u*(1-v)*(1-w),u*v*(1-w)+u*(1-v)*w+(1-u)*v*w,u*v*w),q)) for q in zip(*c))
    return p(a,a,a),p(a,a,b),p(a,b,b),p(b,b,b)
def spline(c,n,safe=True):
    if n==1:
        a,b=c[0],c[3];u,v=((q[0]-p[0],q[1]-p[1]) for p,q in((a,c[1] if c[1]!=a else c[2]),(b,c[2] if c[2]!=b else c[1])));w=u[0]*v[1]-u[1]*v[0];x,y=b[0]-a[0],b[1]-a[1];k,l=((x*v[1]-y*v[0])/w,(x*u[1]-y*u[0])/w) if w else (-1,-1);far=1.2*hypot(x,y)
        return [a,(a[0]+u[0]*k,a[1]+u[1]*k) if not safe or k>0<l and k*hypot(*u)<far>l*hypot(*v) else tuple((3*(c[1][j]+c[2][j])-a[j]-b[j])/4 for j in(0,1)),b]
    out=[c[0]]
    for i in range(n):a,p,q,b=split(c,i/n,(i+1)/n);k=i/(n-1);out.append(tuple((a[j]+(p[j]-a[j])*1.5)*(1-k)+(b[j]+(q[j]-b[j])*1.5)*k for j in(0,1)))
    return [*out,c[3]]
def fit(c,q):
    n=len(q)-2
    if n<2 or hypot(c[3][0]-c[0][0],c[3][1]-c[0][1])<25:return q
    c,q=np.array(c,float),np.array(q,float);s=np.linspace(0,1,161)[:,None];T=(1-s)**3*c[0]+3*(1-s)**2*s*c[1]+3*(1-s)*s*s*c[2]+s**3*c[3];A,D=T[:-1],np.diff(T,axis=0);L=np.maximum((D**2).sum(1),1e-9)
    way=lambda a,b,d:(b-a if np.hypot(*(b-a))>.5 else d-a);u,v=(w/np.hypot(*w) for w in(way(c[0],c[1],c[2]),way(c[3],c[2],c[1])));w=np.linspace(0,1,13)[1:,None]
    build=lambda x:np.vstack([q[0],q[0]+u*x[0],x[2:].reshape(-1,2),q[-1]+v*x[1],q[-1]])
    def miss(x):
        z=build(x);on=[z[0],*((z[i]+z[i+1])/2 for i in range(1,n)),z[-1]];P=np.vstack([(1-w)**2*on[i]+2*(1-w)*w*z[i+1]+w*w*on[i+1] for i in range(n)]);k=np.clip(((P[:,None]-A[None])*D[None]).sum(2)/L,0,1);N=A[None]+D[None]*k[:,:,None];d=((P[:,None]-N)**2).sum(2);i=d.argmin(1);return (P-N[np.arange(len(P)),i]).ravel()
    x=np.r_[max((q[1]-q[0])@u,1),max((q[-2]-q[-1])@v,1),q[2:-2].ravel()];r=miss(x)
    for _ in range(14):
        J=np.stack([(miss(x+e)-r)/.05 for e in np.eye(len(x))*.05],1);h=np.linalg.solve(J.T@J+np.eye(len(x))*.05,-J.T@r);y=x+h;y[:2]=np.maximum(y[:2],1);k=miss(y)
        if k@k>=r@r*.9999:break
        x,r=y,k
    return [tuple(z) for z in build(x)]
def follow(ring,base,light):
    b,l=dots(base),dots(light);ring=ring[::-1];n=len(b)
    if not all((x,y,1) in ring for x,y,o in b if o):return None
    s=ring.index((*b[0][:2],1));r=ring[s:]+ring[:s]+ring[s:s+1];out=[None]*len(r);at=i=0
    while i<n:
        j=i+1
        while not b[j%n][2]:j+=1
        c,d=([q[k%n][:2] for k in range(i,j+1)] for q in(b,l))
        if (*c[-1],1) not in r[at+1:]:return None
        to=r.index((*c[-1],1),at+1);curved=[k for k in range(at+1,to) if not r[k][2]];out[at]=d[0]
        if (j-i>1)!=bool(curved) or (j-i==1 and to!=at+1):return None
        if curved:
            if max(hypot(p[0]-r[k][0],p[1]-r[k][1]) for p,k in zip(spline(c,len(curved),False)[1:-1],curved))>1:return None
            q=whole(d,fit(d,spline(d,len(curved))))[1:-1]
            for k,p in zip(curved,q):out[k]=p
            for k in range(at+1,to):
                if r[k][2]:out[k]=tuple(round((out[k-1][a]+out[k+1][a])/2) for a in(0,1)) if out[k+1] else None
        at=to;i=j
    if None in out[:-1]:return None
    out=out[:-1];return (out[-s:]+out[:-s] if s else out)[::-1]
def latin(f,drawn,old):
    done,kept=0,[]
    for n,g in drawn.items():
        t=f['glyf'][n];P=list(old[n]);R=[(x,y,b&1) for (x,y),b in zip(t.coordinates,t.flags)];s=0;left=0
        for e in t.endPtsOfContours:
            new=next((q for a,b in zip(g['base'],g['thin']) if (q:=follow(R[s:e+1],a,b))),None)
            if new:P[s:e+1]=new
            else:left+=1
            s=e+1
        if left:kept.append(n)
        else:old[n]=P;done+=1
    return done,kept
def drawings():return {k:{n:quadratic(g['base'],g['thin']) for n,g in G.items()} for k,G in read(DATA/'curves.json').items()}
def hint(f,k,names):
    look=hint27.hint24.targets;hint27.hint24.targets=lambda g,native:(L:=look(g,native))+[n for n in names if n not in L]
    try:hint27.hint(f,NATIVE/f'InstrumentSerif-{k}.ttf',k,names)
    finally:hint27.hint24.targets=look
def make(k,drawn,spacing=None,out=None):
    f=TTFont(MASTERS/f'{k}.ttf');f.recalcTimestamp=False;f.ensureDecompiled()
    for n,(r,_) in drawn.items():outline(f,n,f['hmtx'][n][0],r)
    o=f.getGlyphOrder();settle(f,[*drawn,*(n for n in o if f['glyf'][n].isComposite())])
    if spacing:last=PLACE[k]['last'];L=f['GPOS'].table.LookupList.Lookup;A=one(f,last)+matrix(pairs(spacing),o);L[last]=classed(A,o,L[last].LookupFlag,groups(A,SPLIT))
    ordered(f);f['OS/2'].recalcAvgCharWidth(f);f['OS/2'].usMaxContext=maxCtxFont(f)
    if out:hint(f,k,list(drawn));f.save(out)
    return f
def job(a):return a[0],len(make(*a).getGlyphOrder())
def light(a):
    from light27 import joined
    k,out,drawn=a;Z=read(REPO/'data/release-1.128/thin.json')[k];P={n:[tuple(map(int,p.split(','))) for p in v.split(' ')] for n,v in Z['points'].items()};assert set(drawn)<=set(P),set(drawn)-set(P)
    P|={n:q for n,(_,q) in drawn.items()};done,kept=latin(TTFont(out/f'{k}.ttf'),read(HERE/'latin30.json')[k],P);J=joined(out/f'{k}.ttf',{n:(p,0) for n,p in P.items()})
    return f'{k} тонких {len(P)} новых {len(drawn)} латиница по кривым {done} прежняя {len(kept)}: '+' '.join(kept)+f' составные подвинуты {J}',f'"{k}":{{"moves":{json.dumps(J)},"points":{{\n'+',\n'.join(json.dumps(n)+':"'+' '.join(f'{x},{y}' for x,y in p)+'"' for n,p in P.items())+'\n}}'
def thin(out,drawn):
    with ProcessPoolExecutor(2) as ex:rows=list(ex.map(light,[(k,out,drawn[k]) for k in STYLES]))
    for note,_ in rows:print(note)
    (out/'thin.json').write_text('{\n'+',\n'.join(t for _,t in rows)+'\n}\n')
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);D=drawings();S=read(HERE/'spacing30.json')
    with ProcessPoolExecutor(2) as ex:
        for k,n in ex.map(job,[(k,D[k],S[k],out/f'{k}.ttf') for k in STYLES]):print(k,'знаков',n,'перерисовано',len(D[k]))
    thin(out,D)
