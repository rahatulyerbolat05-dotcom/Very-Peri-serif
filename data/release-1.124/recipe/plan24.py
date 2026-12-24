from geo import *
from text_rules import kerning
FOOT=(78,67,1)
SLOPE=[(78,403,1),(78,421,0),(67,434,0),(53,436,1),(32,439,1)]
TIP=[(19,450,1),(19,458,0),(35,461,1)]
RISE=[(66,466,0),(99,488,0)]
KA=SLOPE+[(19,441,0)]+TIP+[(66,467,0),(85,478,1),(104,489,0),(122,505,1),(131,513,0)]
GHE=SLOPE+[(19,440,0)]+TIP+RISE+[(117,504,1),(124,510,0),(133,510,1)]
VE=SLOPE+[(19,440,0)]+TIP+RISE+[(117,504,1),(126,513,0),(132,513,1),(141,513,0),(141,501,1),(141,489,1),(141,481,0),(152,476,0),(161,484,1),(179,501,0),(214,516,0),(237,516,1),(280,516,0),(343,493,0),(378,452,0)]
COUNTER=[(304,432,0),(284,469,0),(251,491,0),(233,491,1),(200,491,0),(146,430,0),(146,389,1)]
move=lambda nodes,dx:[(x+dx,y,on) for x,y,on in nodes]
def head(right):return KA+[(right-9,513,1),(right,513,0),(right,501,1)]
STEMS={'uni043A':146,'uni043A.flag':146,'uni043A.short':146,'uni043A.short.flag':146,'uni049B':146,'uni049B.tail_old':146,'uni049D':146,'uni049B.context':145,'uni049B.context.tail_old':145}
PATCH={n:[(FOOT,(r,305 if r==146 else 303,1),head(r))] for n,r in STEMS.items()}
PATCH['uni0432']=[(FOOT,(378,424,1),VE),((304,411,1),(146,353,1),COUNTER)]
PATCH|={n:[((66,67,1),(x,510,1),move(GHE,-12))] for n,x in(('uni0433',144),('uni0491',204),('uni0495',249))}
PATCH['uni0493']=[((70,285,1),(148,510,1),move(GHE,-8))]
SHIFT={'uni0433':8,'uni0491':8,'uni0495':8,'uni0453':8,'uni0493':4}
KEPT=list(SHIFT)
FLAT={n:n+'.ss11' for n in('uni0433','uni0493','uni0491','uni0495','uni0453')}
TAILS=[(l,r) for l in('uni0430','uni04D1','uni044F','uni0442') for r in('uni0437','uni04DF','uni0499')]
ROOM=7
NUMERO=[('uni2116',r) for r in('uni043A','uni045C','uni049D','uni043A.flag')]
def reshape(rings,name):
    for a,b,new in PATCH.get(name,[]):
        hit=0
        for k,ring in enumerate(rings):
            if a in ring and b in ring:
                assert ring.count(a)==ring.count(b)==1,(name,a,b)
                i,j=ring.index(a),ring.index(b);first=ring[0];keep=[ring[(j+t)%len(ring)] for t in range((i-j)%len(ring)+1)];out=keep+new
                if first in keep:out=out[out.index(first):]+out[:out.index(first)]
                rings[k]=out;hit+=1
        assert hit==1,(name,a,b,hit)
    return [move(r,SHIFT.get(name,0)) for r in rings]
GHES=('uni0433','uni0493','uni0491','uni0495','uni0453')
OLD_TIP={'uni0433':7,'uni0493':11,'uni0491':7,'uni0495':7,'uni0453':7}
TIP_X=15
LIKE={'uni0432':19,'uni043D':15,'uni043A':19}
def cyrillic(c):return 0x400<=c<0x530
def middle(s):return s.intersection(box(-5000,236,9000,293))
def above(s):return s.intersection(box(-5000,560,9000,1300))
def left_of_ghe(w,shapes):
    o=w.o;ix={n:i for i,n in enumerate(o)};K=kerning(w.f,'cyrl').astype(int);rev={};adv={n:w.f['hmtx'][n][0] for n in o}
    for c,n in w.cm.items():rev.setdefault(n,[]).append(c)
    mark=w.f['GDEF'].table.GlyphClassDef.classDefs;at=lambda x,r,t:int(K[ix[x],ix[r]])+t;pos={};native_side={x for x in o if x.startswith('uni04') or any(map(cyrillic,rev.get(x,[])))}
    for x in o:
        if mark.get(x)==3 or x.endswith('.ss11') or(w.shp(x).is_empty and x!='space') or('_' in x and x.startswith('uni')):continue
        v=sorted(at(x,r,t) for r,t in LIKE.items());p=at(x,'uni043F',15);own=x in native_side
        g=at(x,'uni0433',7);pos[x]=v[1] if own and x!='uni0490' or v[2]-v[0]<=6 and(abs(v[1]-p)<=16 or abs(v[1]-g)<=2) else p
    for x in o:
        if '_' in x and x.startswith('uni') and '.' not in x:
            q=x.split('_')[-1];pos[x]=at(x,'uni0433',7)+pos[q]-at(q,'uni0433',7)
    P={}
    for x,t in pos.items():
        g=at(x,'uni0433',7)
        for r in GHES:
            was=at(x,r,OLD_TIP[r]);now=t
            if r=='uni0493' and was-g>=6 or r=='uni0453' and was-g>=3:
                zone=middle if r=='uni0493' else above;a,b=zone(w.shp(x)),zone(shapes[r])
                if not a.is_empty and not b.is_empty:
                    room=lambda z:a.distance(translate(b,adv[x]+z-TIP_X,0));aim=min(room(was),56 if r=='uni0493' else 1e9)
                    while room(now)<aim-.3:now+=1
            k=now-TIP_X-int(K[ix[x],ix[r]])
            if abs(k)>=(2 if x in native_side else 7):P[x,r]=k
    return P,pos
def plan(w,shapes):
    P,_=left_of_ghe(w,shapes);T={q:ROOM for q in TAILS+NUMERO};assert not set(P)&set(T);return P|T
