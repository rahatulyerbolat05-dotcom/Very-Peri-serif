import math,itertools,array,sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
def turn(a,p,b):
    v=math.atan2(p[1]-a[1],p[0]-a[0]);w=math.atan2(b[1]-p[1],b[0]-p[0]);return math.degrees((w-v+math.pi)%(2*math.pi)-math.pi)
def quads(P):
    n=len(P);i=next((k for k in range(n) if P[k][2]),None);Q=[]
    if i is None:
        m=((P[0][0]+P[-1][0])/2,(P[0][1]+P[-1][1])/2,1);P=[m]+list(P);n+=1;i=0
    R=[P[(i+k)%n] for k in range(n+1)];a=R[0];k=1
    while k<=n:
        p=R[k]
        if p[2]:Q.append((a[:2],p[:2]));a=p;k+=1
        else:
            q=R[k+1] if k+1<=n else R[0]
            if q[2]:e=q;k+=2
            else:e=((p[0]+q[0])/2,(p[1]+q[1])/2,1);k+=1
            Q.append((a[:2],p[:2],e[:2]));a=e
    return Q
def noses(P,span=16,lim=6):
    q=[]
    for s in quads(P):
        m=1 if len(s)==2 else 6
        for i in range(m):
            t=i/m;p=tuple(s[0][j]*(1-t)+s[1][j]*t if len(s)==2 else s[0][j]*(1-t)**2+2*s[1][j]*t*(1-t)+s[2][j]*t*t for j in(0,1))
            if not q or math.dist(p,q[-1])>.2:q.append(p)
    N=len(q);A=[(turn(q[i-1],q[i],q[(i+1)%N]),q[i],math.dist(q[i-1],q[i])) for i in range(N)];r=[]
    for i in range(N):
        if abs(A[i][0])<lim:continue
        d=0;j=i
        while True:
            j=(j+1)%N;d+=A[j][2]
            if d>span or j==i:break
            if A[j][0]*A[i][0]<0 and abs(A[j][0])>lim:r.append(((A[i][1][0]+A[j][1][0])/2,(A[i][1][1]+A[j][1][1])/2,min(abs(A[i][0]),abs(A[j][0]))));break
    o=[]
    for c in r:
        k=next((i for i,z in enumerate(o) if abs(c[0]-z[0])+abs(c[1]-z[1])<=24),None)
        if k is None:o.append(c)
        elif c[2]>o[k][2]:o[k]=c
    return o
def relax(C,keep):
    O=[tuple(p) for p in C];n0=len(O);base=noses(O);fixed=set()
    ang0=[turn(O[i-1],O[i],O[(i+1)%n0]) for i in range(n0)]
    corner=[abs(ang0[i])>=26 or (abs(ang0[i])>20 and max(math.dist(O[i-1][:2],O[i][:2]),math.dist(O[i][:2],O[(i+1)%n0][:2]))<8) for i in range(n0)]
    for _ in range(9):
        P,moved=attempt(O,ang0,corner,keep,fixed)
        new=[q for q in noses(P) if not any(abs(q[0]-z[0])+abs(q[1]-z[1])<14 and q[2]<=z[2]+2 for z in base)]
        if not new:return P,moved
        add={i for i,p in enumerate(O) for q in new if abs(p[0]-q[0])+abs(p[1]-q[1])<=26}
        if add<=fixed:fixed|={i for i,p in enumerate(O) for q in new if abs(p[0]-q[0])+abs(p[1]-q[1])<=60}
        else:fixed|=add
    return O,0
def attempt(O,ang0,corner,keep,fixed):
    P=[p+(i,) for i,p in enumerate(O)];log=0
    def cost1(i):
        n=len(P);p=P[i]
        if not p[2] or(P[i-1][2] and P[(i+1)%n][2]):return 0
        s=turn(P[i-1],p,P[(i+1)%n]);k=p[3]
        if corner[k]:return max(0,abs(s-ang0[k])-3)**2
        return s*s if abs(s)>1.2 else 0
    i=0
    while i<len(P) and len(P)>4:
        a,p,b=P[i-1],P[i],P[(i+1)%len(P)]
        if p[2] and not a[2] and not b[2] and not corner[p[3]] and p[3] not in fixed and p[:2] not in keep and cost1(i):
            m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if math.dist(m,p[:2])<=1.6:P.pop(i);log+=1;continue
        i+=1
    def line(j):
        a,b=P[j-1],P[j]
        if not(a[2] and b[2]):return 0
        d=math.dist(a[:2],b[:2])
        if d<3:return 0
        o,q=O[a[3]],O[b[3]];t=abs(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])-math.atan2(q[1]-o[1],q[0]-o[0])))%360
        return (min(t,360-t)*min(6,d*.43))**2
    for _ in range(3):
        for i in range(len(P)):
            if not cost1(i) or P[i][:2] in keep or P[i][3] in fixed:continue
            n=len(P);ix=[(i-1)%n,i,(i+1)%n];near=[(i-2)%n,(i-1)%n,i,(i+1)%n,(i+2)%n]
            cost=lambda:sum(cost1(j)+line(j) for j in near)+sum(.35*math.dist(P[j][:2],O[P[j][3]][:2])**2 for j in ix)
            best=cost();sv=[P[j] for j in ix];top=sv
            opts=[[(q[0]+dx,q[1]+dy)+q[2:] for dx in(-1,0,1) for dy in(-1,0,1) if math.dist((q[0]+dx,q[1]+dy),O[q[3]][:2])<=2.3 and not((q[:2] in keep or q[3] in fixed) and(dx or dy))] for q in sv]
            for c in itertools.product(*opts):
                for j,q in zip(ix,c):P[j]=q
                v=cost()
                if v<best-1e-6:best,top=v,list(c)
            for j,q in zip(ix,top):P[j]=q
            log+=top!=sv
    return [p[:3] for p in P],log
def contours(f,n):
    c,e,fl=f['glyf'][n].getCoordinates(f['glyf']);s=0;R=[]
    for en in e:R.append([(c[i][0],c[i][1],bool(fl[i]&1)) for i in range(s,en+1)]);s=en+1
    return R
def write(f,n,CC):
    g=f['glyf'][n];lsb=f['hmtx'][n][1]-g.xMin;out=[];ends=[]
    for C in CC:out+=C;ends.append(len(out)-1)
    g.coordinates=GlyphCoordinates([p[:2] for p in out]);g.flags=array.array('B',[int(p[2]) for p in out]);g.endPtsOfContours=ends;g.recalcBounds(f['glyf']);f['hmtx'][n]=(f['hmtx'][n][0],g.xMin+lsb)
