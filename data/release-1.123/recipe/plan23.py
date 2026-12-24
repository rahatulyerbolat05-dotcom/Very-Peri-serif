import json,math,unicodedata as U
from geo import *
from text_rules import kerning
T13=math.tan(math.radians(13))
SHIFT={'Regular':16,'Italic':40}
NEAR={'Regular':48,'Italic':38}
HOOK={'Regular':{**{i:1 for i in range(11)},11:.72,12:.36,-2:.42,-1:.85},'Italic':{**{i:1 for i in range(12)},12:.82,13:.36,-3:.1,-2:.5,-1:.94}}
LOW,HIGH,MIDDLE=box(-5000,-330,9000,45),box(-5000,672,9000,1300),box(-5000,45,9000,672)
BELOW=box(-5000,-330,9000,-12)
NATIVE='АВЕКМНОРСТХІЅЈЁЀЇҪӐӒӖ'
TAIL='ҚҢЦЩҶҲҖҘҪӋӇӉӅӃҔҠ'
BOWL='ОӦӨӪЮФӘЭӬЬЪБВЗӞҘ'
BALL='ЗӞҘЭӬ'
STEMS='ЍИЙЛПЦЧШЩЫҶҸӢӤӴДЯ'
SIGN='.,:;!?…»”’)]}*/'
def cyrillic(c):return 0x400<=c<0x530 or 0x1C80<=c<0x1C90 or 0xA640<=c<0xA6A0
def hook(K,g,D):
    end=g.endPtsOfContours[0]+1;h=HOOK[K];return [(round(x+(h.get(i,h.get(i-end,0)) if i<end else 0)*D),y) for i,(x,y) in enumerate(g.coordinates)]
def edge(w,n,lo,hi,tan,step=5):
    k=('e',n,lo,hi,tan,step)
    if k not in w.z:
        z=w.shp(n);Y=np.arange(lo,hi,step);l=np.full(len(Y),np.nan);r=np.full(len(Y),np.nan)
        for i,y in enumerate(Y):
            q=z.intersection(box(-5000,y-.5,9000,y+.5))
            if not q.is_empty:l[i],r[i]=q.bounds[0]-y*tan,q.bounds[2]-y*tan
        w.z[k]=l,r
    return w.z[k]
def letters(w,up):
    rev={}
    for c,n in w.cm.items():
        if 0x400<=c<0x530 and U.category(chr(c))==('Lu' if up else 'Ll'):rev.setdefault(n,chr(c))
    return rev
class Q:
    def __init__(s,w,tan):s.w=w;s.t=tan;s.ix={n:i for i,n in enumerate(w.o)};s.M=np.array(kerning(w.f,'cyrl'),dtype=float);s.hm=w.f['hmtx'];s.c=w.cm;s.p={}
    def parts(s,n):
        if n not in s.p:s.p[n]=[s.w.shp(n).intersection(z) for z in(LOW,HIGH,MIDDLE)]
        return s.p[n]
    def near(s,a,b,k):
        x=s.hm[a][0]+k;o=[A.distance(translate(B,x,0)) for A,B in zip(s.parts(a),s.parts(b)) if not A.is_empty and not B.is_empty];return min(o) if o else 1e9
    def kern(s,a,b):return int(s.M[s.ix[a],s.ix[b]])
    def gap(s,a,b,k=0):return s.near(a,b,s.kern(a,b)+k)
    def solve(s,a,b,aim,lo=-160,hi=120):
        while hi-lo>1:
            m=(lo+hi)//2
            if s.near(a,b,m)>=aim-.5:hi=m
            else:lo=m
        return hi
    def rows(s,a,b,lo=2,hi=719):x=s.hm[a][0]+s.kern(a,b);return edge(s.w,b,lo,hi,s.t,4)[0]+x-edge(s.w,a,lo,hi,s.t,4)[1]
def capitals_regular(q):
    c=q.c;ok=lambda s:[x for x in s if ord(x) in c];O={}
    def add(A,B,k):
        for a in ok(A):
            for b in ok(B):O[a,b]=k
    add('ОӦӨӪЮФ','ЭӬ',45);add('Ә','ЭӬ',45);add('ОӦӨӪЮФ','ЗӞҘ',22);add('ӘЭӬ','ЗӞҘ',22);add('ВБ','ЗӞҘ',18);add('ЗӞҘ','ЗӞҘ',10);add('ЬЪ','ЗӞҘЭӬ',20)
    add('Я','ТЪ',20);add('Я','М',-15);add('ЭӬ','ТЪ',20);add('ЭӬ','Ф',-23);add('ЭӬ','УЎӮӰӲ',-60);add('ЭӬ','Ч',-25);add('ЭӬ','Я',-25);add('ЭӬ','М',-14)
    add('Р','ЖӜҖ',22);add('Т','Ү',7);add('Ү','Т',7);add('АӐ','ЗӞҘ',4);add('КЌЖӜХ','ЗӞҘ',3);add('УЎӮӰӲ','ЭӬ',4)
    for a in ok('ГЃҒ'):
        for b in ok('ОӦӨӪСЄҪ'):O[a,b]=round(36-q.gap(c[ord(a)],c[ord(b)]))
    A,B=c[0x40D],c[0x418];up,lo=[{n for x,n in c.items() if 0x400<=x<0x530 and U.category(chr(x))==t} for t in('Lu','Ll')]
    D={(c[ord(a)],c[ord(b)]):k for (a,b),k in O.items() if abs(k)>2};val=lambda a,b:q.kern(a,b)+D.get((a,b),0)
    for n in sorted(up|lo):
        k=val(B,n)-val(A,n)
        if n!=A and abs(k)>2:D[A,n]=k
        if n in up and n!=A:
            k=val(n,B)-val(n,A)
            if abs(k)>2:D[n,A]=k
    k=val(B,B)-val(A,A)
    if abs(k)>2:D[A,A]=k
    return D
def carry(R,I,ra,rb,ia,ib,zone=110):
    p,q=R.rows(ra,rb),I.rows(ia,ib);m=~np.isnan(p)&~np.isnan(q)
    if m.sum()<8:return None
    p,q=p[m],q[m];return round(float(np.median((p-q)[p<=p.min()+zone]))+2)
def capitals_italic(I,R,fix,floor=10,ball=40):
    CI,CR=letters(I.w,True),letters(R.w,True);inv={c:n for n,c in CR.items()};out={}
    for (a,b),k in fix.items():R.M[R.ix[a],R.ix[b]]+=k
    L=[(n,c) for n,c in CI.items() if c in inv]
    for a,x in L:
        for b,y in L:
            now=I.kern(a,b);k=0;d=I.near(a,b,now)
            if not(x in NATIVE and y in NATIVE):
                k=carry(R,I,inv[x],inv[y],a,b)
                if k is None:continue
                if k>0 and d>=floor and(x in TAIL or k>30):k=0
            z=min(ball,max(d,floor)) if x in BOWL and y in BALL else floor
            if I.near(a,b,now+k)<z-.5:k=I.solve(a,b,z)-now
            if abs(k)>2:out[a,b]=k
    return out
def capital_lowercase(q):
    w=q.w;C,L=letters(w,True),letters(w,False);c=w.cm;R={};up={n for x,n in c.items() if U.category(chr(x))=='Lu'}
    for ref in 'НОКАҮЬХТУГЕСЖЗР':
        r=c[ord(ref)];b=w.f['hmtx'][r][0]-edge(w,r,5,706,T13)[1]
        for n in C:
            e=edge(w,n,5,706,T13)[1]
            if np.isnan(e).all():continue
            a=w.f['hmtx'][n][0]-e;m=~np.isnan(a)&~np.isnan(b)
            if (np.isnan(a)!=np.isnan(b)).mean()>.06:continue
            d=a[m]-b[m];k=float(np.median(d))
            if float(np.percentile(np.abs(d-k),92))<=(14 if ref=='О' else 7) and abs(round(k,1))<60:R.setdefault(n,(r,round(k,1)))
    R.setdefault(c[ord('Д')],(c[ord('Н')],11.0));out={}
    for a in C:
        if a not in R or R[a][0]==a or C[a] not in STEMS:continue
        t,k=R[a]
        for b in L:
            d=round(q.kern(t,b)-k)-q.kern(a,b)
            if d<-2 and b not in up:out[a,b]=d
    return out
def schwa(q,cap=60,limit=12):
    w=q.w;c=q.c;a,o=c[ord('ә')],c[ord('о')];out={};base={c[x] for x in range(0x430,0x530) if x in c and U.category(chr(x))=='Ll'}
    def white(n,g):
        E=edge(w,g,5,505,T13)[1];l=edge(w,n,5,505,T13)[0]+q.hm[g][0]+q.kern(g,n);t=np.nanmax(E);r=np.where(np.isnan(E),t-250,np.maximum(E,t-250));m=np.nanmin(l);l=np.where(np.isnan(l),m+cap,np.minimum(l,m+cap));return float(np.mean(np.clip(l-r,-40,None)))
    for n in [n for n in w.o if n.split('.')[0] in base]:
        k=min(round(white(n,o)-white(n,a)),limit)
        if k>=4:out[a,n]=k
    for s in SIGN:
        n=c.get(ord(s))
        if n:
            k=min(round(q.gap(o,n)-q.gap(a,n)),limit)
            if k>=4:out[a,n]=k
    return out
def before(q,K):
    w=q.w;y=w.cm[ord('у')];f=TTFont(io.BytesIO(w.raw));g=f['glyf'][y]
    for i,p in enumerate(hook(K,g,SHIFT[K])):g.coordinates[i]=p
    g.recalcBounds(f['glyf']);s=io.BytesIO();f.save(s);v=W(s.getvalue());tail=v.shp(y).intersection(BELOW);rev={};o=[]
    for c,n in w.cm.items():rev.setdefault(n,[]).append(c)
    for n in w.o:
        c=[x for x in rev.get(n.split('.')[0],[]) if U.category(chr(x)) in('Lu','Ll')];a=w.shp(n).intersection(BELOW)
        if not any(cyrillic(x) for x in c) or a.is_empty:continue
        x=q.hm[n][0]+q.kern(n,y);d=a.distance(translate(w.shp(y).intersection(BELOW),x,0))
        if round(d)<=NEAR[K]:o.append((round(d),round(a.distance(translate(tail,x,0))),n))
    return [n for _,_,n in sorted(o)]
def plans():
    R,I=Q(old('Regular'),0),Q(old('Italic'),T13);c,i=R.c,I.c;up={n for x,n in i.items() if U.category(chr(x))=='Lu'}
    B={'Regular':before(R,'Regular'),'Italic':before(I,'Italic')};P={'Regular':capitals_regular(R),'Italic':{}};round_=[c[ord(x)] for x in 'оөӧеёѐӗсєҫ' if ord(x) in c]
    for src in(capitals_italic(I,R,P['Regular']),capital_lowercase(I),schwa(I),{(i[ord(g)],i[ord('р')]):22 for g in 'ГҒЃ'}):
        assert not set(src)&set(P['Italic']);P['Italic']|=src
    for n in R.w.o:
        if n.split('.')[0] in round_:P['Regular'][c[ord('ә')],n]=-22
    return P,B
