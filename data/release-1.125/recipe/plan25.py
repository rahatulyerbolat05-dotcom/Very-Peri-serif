import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
from draw25 import *
from needles import fix
def near(C,x,y):return int(np.argmin([find(segs(r),x,y)[2] for r in C]))
def blunted(C,pts,w,h=.72):
    C=[list(r) for r in C]
    for x,y in pts:
        i=near(C,x,y);S=segs(C[i]);S,_=blunt(S,x,y,w,h=h);C[i]=back(S)
    return C
def corner(F_,n):
    r=raw(F_,n);r[0]=put(r[0],(412,510),(433,483),[(425,510,1),(439,510,0),(436,497,1)]);return r
def crisped(C):
    out=[];k=0
    for r in C:
        q,c=crisp(r);out.append(q if c else r);k+=c
    assert k,'нет круглых вершин';return out
def swapped(C,old,new):
    out=[];k=0
    for r in C:
        n=len(r);m=len(old);r=[(round(x),round(y),int(o)) for x,y,o in r]
        for i in range(n):
            if [r[(i+j)%n] for j in range(m)]==old:r=[r[(i+m+j)%n] for j in range(n-m)]+new;k+=1;break
        out.append(r)
    assert k==1,(k,old);return out
ROUND={'uni0436':(([(122,-9,0),(96,-9,1),(66,-10,1),(38,-11,0)],[(120,-10,0),(66,-10,1),(38,-10,0)]),([(600,516,0),(620,516,1),(642,516,1),(670,516,0)],[(600,516,0),(642,516,1),(670,516,0)])),'uni0448':(([(385,-9,0),(344,-9,1),(332,-9,1),(309,-9,0)],[(385,-9,0),(340,-9,1),(309,-9,0)]),)}
ROUND['uni0497']=(([(122,-8,0),(96,-9,1),(66,-10,1),(38,-11,0)],[(120,-10,0),(66,-10,1),(38,-10,0)]),ROUND['uni0436'][1]);ROUND['uni0449']=ROUND['uni0448']
def left_ze(F_,n):return ze(F_,'Regular')
def zhe_any(F_,n):
    q=raw(F_,'uni0497')[0];r=put(raw(F_,n)[0],(295,303),(322,315),span(q,idx(q,295,303),idx(q,322,315)));right=span(r,idx(r,410,428),idx(r,384,309));left=[(530-x,y,o) for x,y,o in right][::-1];i=idx(r,322,315)
    notch=[(530-x,y,o) for x,y,o in span(r,idx(r,295,303),i)][::-1];return [put(r,(145,309),(235,305),left+notch)]
def entered(F_,D):
    import entries
    from fontTools.ttLib import TTFont
    native=set(TTFont(REPO_+'/reference/instrument-serif/fonts/ttf/InstrumentSerif-Italic.ttf').getGlyphOrder());T=entries.forms(F_.f)
    for n,base,d,q,same in entries.scan(F_.f):
        if same or n in native:continue
        a,b,s=T[base];C=[[(round(x),round(y),int(o)) for x,y,o in r] for r in D.get(n) or raw(F_,n)];k=0
        for i,r in enumerate(C):
            p={(x,y) for x,y,_ in r}
            if (a[0]+d,a[1]) in p and (b[0]+d,b[1]) in p:C[i]=put(r,(a[0]+d,a[1]),(b[0]+d,b[1]),[(x+d,y,o) for x,y,o in s]);k+=1
        assert k==1,(n,k);D[n]=C
    return D
TOP_U=[(369,434,0),(384,499,1),(387,510,0),(398,510,1),(438,510,1),(452,510,0),(449,497,1)]
TOP_SH=[(376,460,0),(383,489,1),(385,499,1),(388,510,0),(399,510,1),(437,510,1),(451,510,0),(448,497,1)]
def tops(C):
    out=[];k=0
    for r in C:
        r=[(round(x),round(y),int(o)) for x,y,o in r];m=len(TOP_SH);i=0
        while i<len(r):
            n=len(r);w=[r[(i+j)%n] for j in range(m)];s=w[0][0]-TOP_SH[0][0]
            if w==[(x+s,y,o) for x,y,o in TOP_SH]:
                t=[r[(i+m+j)%n] for j in range(n-m)];r=[(x+s,y,o) for x,y,o in TOP_U]+(t[1:] if t[0]==(445+s,483,1) and t[1][2] else t);k+=1;i=0
            i+=1
        out.append(r)
    assert k,'нет вершин';return out
def tidy(C,lim=.75,turn=3.):
    out=[]
    for r in C:
        r=[tuple(p) for p in r];i=0
        while i<len(r):
            n=len(r);a,p,b=r[i-1],r[i],r[(i+1)%n]
            if a[2] and p[2] and b[2] and p[1]>30 and p[1]<509:
                u,v=np.subtract(p[:2],a[:2]),np.subtract(b[:2],p[:2]);c=np.subtract(b[:2],a[:2]);L=np.hypot(*c)
                if L>0 and np.dot(u,v)>0 and abs(c[0]*u[1]-c[1]*u[0])/L<=lim and abs(np.degrees(np.arctan2(u[0]*v[1]-u[1]*v[0],np.dot(u,v))))<=turn:del r[i];i=max(0,i-2);continue
            i+=1
        out.append(r)
    return out
def short_i(F_,C):
    u=[(x-4,y,o) for x,y,o in raw(F_,'u')[0]];area_=lambda r:abs(area([p[:2] for p in r]));i=max(range(len(C)),key=lambda j:area_(C[j]));C=[list(r) for r in C];C[i]=u;return C
def bend(a,p,b):
    u,v=(p[0]-a[0],p[1]-a[1]),(b[0]-p[0],b[1]-p[1]);return abs(float(np.degrees(np.arctan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))))
def softened(C,before,limit=4.,reach=2,arm=12.):
    out=[];spots={tuple(tuple(q) for q in(r[i-1],r[i],r[(i+1)%len(r)])) for r in before for i in range(len(r))}
    for r in C:
        r=[tuple(p) for p in r];n=len(r)
        for i in range(n):
            if not r[i][2] or r[i-1][2] or r[(i+1)%n][2]:continue
            angle=lambda j:bend(r[(j-1)%n],r[j%n],r[(j+1)%n]) if r[j%n][2] else 0.
            if not limit<angle(i)<12 or (r[i-1],r[i],r[(i+1)%n]) in spots:continue
            best=None
            for side in(-1,1):
                j=(i+side)%n;keep=r[j]
                if np.hypot(keep[0]-r[i][0],keep[1]-r[i][1])>arm:continue
                for dx in range(-reach,reach+1):
                    for dy in range(-reach,reach+1):
                        r[j]=(keep[0]+dx,keep[1]+dy,0);worst=max(angle(i),angle(j+side));cost=worst+.6*np.hypot(dx,dy)
                        if worst<3 and (best is None or cost<best[0]):best=(cost,j,r[j])
                r[j]=keep
            if best:r[best[1]]=best[2]
        out.append(r)
    return out
def regular():
    f=A['Regular'];R=lambda n:raw(f,n);D={}
    D['uni042D']=e_regular(f);D['uni04D8']=schwa_regular(f);D['uni043C']=em_regular(f);D['uni0437']=ze(f,'Regular')
    b=be_regular(f)[0];D['uni0431']=blunted(b,[(109,473)],12.)
    for n in('uni0436','uni0497'):D[n]=zhe_any(f,n)
    for n in('uni0433','uni0493'):D[n]=ghe_top(f,n)
    for n in('uni0427','uni04B6','uni04B8','uni0427_uni0415'):D[n]=blunted(R(n),[(343,433)],13.5)
    D['uni0434']=blunted(R('uni0434'),[(304,94)],13.5)
    D['uni049C']=blunted(R('uni049C'),[(191,346),(219,335),(219,444)],12.)
    for n in('uni049D','uni049D.ss11'):D[n]=blunted(R(n),[(201,265),(201,331),(175,266)],12.)
    return D
def italic():
    g=A['Italic'];R=lambda n:raw(g,n);D={}
    D['uni042D']=e_italic(g);D['uni04D8']=schwa_italic(g);D['uni0437']=ze(g,'Italic')
    for n in('uni0448','uni0446','uni0449','uni043D','uni0436','uni0439','uni04A3','uni04AF','uni04B1','uni045A','uni0497'):D[n]=crisped(R(n))
    for n in('uni0447','uni04B7','uni04B9'):D[n]=corner(g,n)
    for n in('uni0436','uni0497'):D[n]=blunted(D[n],[(411,207),(372,173),(296,264),(335,302)],9.5)
    for n in('uni0427','uni04B6','uni04B8','uni0427_E'):D[n]=blunted(R(n),[(373,433)],9.5)
    for n,q in ROUND.items():
        for old,new in q:D[n]=swapped(D[n],old,new)
    D['uni0431']=blunted(R('uni0431'),[(171,473)],9.5)
    D['uni0495']=blunted(R('uni0495'),[(158,189)],9.5)
    D['uni049C']=blunted(R('uni049C'),[(212,342),(242,357),(262,442)],9.5)
    D['uni049D']=blunted(R('uni049D'),[(186,241),(211,231),(221,274)],9.5)
    D=entered(g,D)
    for n in('uni0448','uni0446','uni0449','uni0439','uni04AF','uni04B1'):D[n]=tidy(tops(D[n]))
    for n in('uni043D','uni04A3','uni045A','uni0436','uni0497','uni0447','uni04B7','uni04B9'):D[n]=tidy(D[n])
    D['uni0439']=short_i(g,D['uni0439']);return D
if __name__=='__main__':
    import json
    from rend import shape
    Z={'Regular':regular(),'Italic':italic()}
    for K,D in Z.items():
        F_=A[K]
        for n in D:
            was=D[n];C=D[n]=softened(D[n],raw(F_,n));print(K,n,'мягче',[(p[:2],q[:2]) for r,s in zip(was,C) for p,q in zip(r,s) if tuple(p[:2])!=tuple(q[:2])]) if any(tuple(p[:2])!=tuple(q[:2]) for r,s in zip(was,C) for p,q in zip(r,s)) else None
            o=raw(F_,n);a=shape([segs(r) for r in o]);b=shape([segs(r) for r in C]);assert len(o)==len(C),(n,len(o),len(C));assert a.is_valid and b.is_valid and a.geom_type==b.geom_type,(n,a.geom_type,b.geom_type)
            s=[np.sign(area([p[:2] for p in r])) for r in C];t=[np.sign(area([p[:2] for p in r])) for r in o];assert s==t,(n,s,t)
            d=[round(x-y) for x,y in zip(b.bounds,a.bounds)];print(K,n,'точек',sum(map(len,o)),'→',sum(map(len,C)),'границы',d,'площадь %+.1f%%'%((b.area/a.area-1)*100))
    json.dump(Z,open('outlines25.json','w'),default=lambda v:int(v))
