from k12 import *
near=lambda p,q,e=1.3:math.dist(p,q)<e
def rev(r):return [s[::-1] for s in r[::-1]]
def fmap(r,fn):return [tuple(fn(x,y) for x,y in s) for s in r]
def sh(r,dx,dy=0):return fmap(r,lambda x,y:(x+dx,y+dy))
def flipx(r,a):return rev(fmap(r,lambda x,y:(a-x,y)))
def flipy(r,a):return rev(fmap(r,lambda x,y:(x,a-y)))
def L(*p):return [(tuple(a),tuple(b)) for a,b in zip(p,p[1:]) if math.dist(a,b)>1e-6]
def Q(a,*b):
    r=[];cur=a
    for q,e in zip(b[::2],b[1::2]):r.append((tuple(cur),tuple(q),tuple(e)));cur=e
    return r
def idx(c,p,end):
    h=[i for i,s in enumerate(c) if near(s[-1] if end else s[0],p)]
    assert len(h)==1,(p,end,h,[s[0] for s in c]);return h[0]
def run(c,a,b):
    i=idx(c,a,False);c=c[i:]+c[:i];j=idx(c,b,True);return c[:j+1]
def cont(k,ch,i=0):
    cs=k.cs(ch);cs.sort(key=lambda c:-abs(area(c)));return cs[i]
def loop(*parts):
    c=[]
    for p in parts:
        if c and math.dist(c[-1][-1],p[0][0])>1e-6:c.append((c[-1][-1],p[0][0]))
        c+=p
    if math.dist(c[-1][-1],c[0][0])>1e-6:c.append((c[-1][-1],c[0][0]))
    return c
def tee(k,x0,l,r,dl,dr=None,w=71):
    c=cont(k,'T');dr=dl if dr is None else dr
    A=run(c,(195,669),(119,720));B=run(c,(342,720),(266,669))
    def half(R,edge,s,ln,dp):
        d=185-ln;v=(dp-25)/181
        def m(x,y):
            u=(x-edge)*s
            if y>=719.5:u=u-d if u>=60 else u
            else:
                u=u if u<=31 else 31+(u-31)*(120-d)/120 if u<151 else u-d
                if y<695:y=695-(695-y)*v
            return edge+s*u,y
        return fmap(R,m)
    a=sh(half(A,195,-1,l,dl),x0-195);b=sh(half(B,266,1,r,dr),x0+w-266);return loop_open(a,b)
def loop_open(*parts):
    c=[]
    for p in parts:
        if c and math.dist(c[-1][-1],p[0][0])>1e-6:c.append((c[-1][-1],p[0][0]))
        c+=p
    return c
def split(s,t):
    if len(s)==2:
        m=ev(s,t);return (s[0],m),(m,s[1])
    a,b,c=s;p=tuple(a[i]*(1-t)+b[i]*t for i in(0,1));q=tuple(b[i]*(1-t)+c[i]*t for i in(0,1));m=tuple(p[i]*(1-t)+q[i]*t for i in(0,1));return (a,p,m),(m,q,c)
def at(s,v,ax=1):
    lo,hi=0.,1.;f=lambda t:ev(s,t)[ax]-v;a=f(0)
    for _ in range(60):
        m=(lo+hi)/2
        if f(m)*a>0:lo=m
        else:hi=m
    return lo
def breakat(c,i,v,ax=1):
    a,b=split(c[i],at(c[i],v,ax));return c[:i]+[a,b]+c[i+1:],a[-1]
def gang(u,v):return abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
def cutdist(s,r,end):
    p=s[-1] if end else s[0];lo,hi=0.,1.
    for _ in range(50):
        m=(lo+hi)/2;d=math.dist(ev(s,1-m if end else m),p)
        if d<r:lo=m
        else:hi=m
    return 1-hi if end else hi
def fillet(cs,p,r,tol=2.5):
    out=[];n=0
    for c in cs:
        h=[i for i in range(len(c)) if near(c[i][0],p,tol)]
        for i in sorted(h,reverse=True):
            c=c[i:]+c[:i];a,b=c[-1],c[0];q=b[0];n+=1;fa=math.dist(a[0],a[-1])<=1.35*r;fb=math.dist(b[0],b[-1])<=1.35*r
            x=a[0] if fa else split(a,cutdist(a,r,True))[0];y=b[-1] if fb else split(b,cutdist(b,r,False))[1]
            e=[(x if fa else x[-1],q,y if fb else y[0])];c=([] if fb else [y])+c[1:-1]+([] if fa else [x])+e
        out.append(c)
    assert n==1,(p,n);return out
def tidy(cs,short=4.2,lim=35):
    out=[]
    for c in cs:
        c=[s for s in c if math.dist(s[0],s[-1])>.2];ch=True
        while ch and len(c)>3:
            ch=False
            for i in range(len(c)):
                s=c[i]
                if math.dist(s[0],s[-1])>=short:continue
                p,n=c[i-1],c[(i+1)%len(c)];u,v=tdir(p,True),tdir(n,False)
                if not u or not v or gang(u,v)<lim:continue
                r=isect(p[-1],u,n[0],v);m=r[0] if r and math.dist(r[0],s[0])<short and math.dist(r[0],s[-1])<short else ((s[0][0]+s[-1][0])/2,(s[0][1]+s[-1][1])/2)
                c[i-1]=p[:-1]+(m,);j=(i+1)%len(c);c[j]=(m,)+n[1:];c.pop(i);ch=True;break
        out.append(c)
    return out
def segat(c,a,b):
    h=[i for i,s in enumerate(c) if near(s[0],a) and near(s[-1],b)];assert len(h)==1,(a,b,h);return h[0]
def IE(k,tip=378.5):
    c=cont(k,'C');c,p=breakat(c,segat(c,(164.5,614.5),(118,364)),397);c,q=breakat(c,segat(c,(118,364),(141.5,175)),347)
    b=flipx(run(cont(k,'Э'),(311,347),(310,397)),428.5);d=tip-378.5
    b=[tuple((x+(d if x>250 else 0),y) for x,y in s) for s in b]
    b[0]=(p,)+b[0][1:];b[-1]=b[-1][:-1]+(q,)
    return [loop(b,run(c,q,p))],480
def GHEUP(k,top=866,ear=0):
    c=cont(k,'Г');v=(top-720)/181
    f=flipy(run(c,(370,720),(230,695)),1415);f=fmap(f,lambda x,y:(x,720+(y-720)*v if y>720 else y))
    return [loop(run(c,(230,695),(34,720)),f)],384
def TSHE(k,l=118,r=150,drop=140,low=50,hook=False):
    c=cont(k,'Һ');m=lambda x,y:(x,y-low) if (y>=340 and not(y>600)) else (x,y)
    c=fmap(c,m)
    t=tee(k,85,l,r,drop)
    a=run(c,(156,459-low),(403,392-low));right=run(c,(403,67),(335,67));inn=run(c,(335,381-low),(156,349-low));foot=run(c,(156,66),(85,66))
    if hook:
        e=cont(k,'ŋ');right=sh(run(e,(392,44),(324,-91)),11)
    adv=485 if not hook else 440
    return [loop(a,right,inn,foot,t)],adv
def bowl(k,x,d,edge=160):
    o=run(cont(k,'Ь'),(160,426),(241,0));i=cont(k,'Ь',1);so=(290-d)/290;si=(215-d)/215
    return fmap(o,lambda a,b:(x+(a-edge)*so if a>174 else x+a-edge,b)),fmap(i,lambda a,b:(x+(a-edge)*si,b))
def LJE(k,d=28):
    c=cont(k,'Л');o,i=bowl(k,336,d)
    return [loop(o,run(c,(210,0),(336,708))),i],460+176-d
def NJE(k,c0=31,d=28,y=26):
    c=cont(k,'Н');lift=lambda r:fmap(r,lambda a,b:(a,b+y) if 340<b<405 else (a,b));mv=lambda r:fmap(r,lambda a,b:(a-c0 if a>250 else a,b))
    c=mv(lift(c));o,i=bowl(k,457-c0,d)
    return [loop(run(c,(329-c0,0),(457-c0,654)),o),i],460+457-160-c0-d
def body(k):
    c=cont(k,'Ц');h=run(c,(43,0),(160,67))
    h=h+run(c,(160,67),(180,30));return loop_open(h,flipx(h,546))
def tailpiece(k,y0=160,y1=107):return run(cont(k,'Ң'),(457,160),(386,107))
def CHED(k):
    c=cont(k,'Ч');t=sh(tailpiece(k),-42);return [loop(run(c,(344,430),(415,654)),t)],500
def cmp_(k,base,mark,dx,dy=0):
    return k.cs(base)+[sh(c,dx,dy) for c in k.cs(mark)]
def legtail(k,P1,P2,kap):
    t=run(cont(k,'Қ'),(419,101),(345,93));d1=P1[0]-419;d2=P2[0]-(345+kap*(93-101))
    def m(x,y):
        w=max(0,min(1,(419-x)/74));w=w if y>40 else .5;return x+d1+(d2-d1)*w+kap*(max(y,45)-101),y
    t=fmap(t,m);t[0]=(P1,)+t[0][1:];t[-1]=t[-1][:-1]+(P2,);return t
def onleg(a,b,y):return (a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),y)
def ZHED(k):
    c=cont(k,'Ж');P1=onleg((528,380),(674,59),101);P2=onleg((588,74),(465,348),93)
    r=run(c,(465,348),(528,380));return [loop(r,legtail(k,P1,P2,.0716))],723
def HAD(k):
    c=cont(k,'Х');P1=onleg((316,356),(445,67),101);P2=onleg((373,67),(270,296),93)
    r=run(c,(270,296),(316,356));return [loop(r,legtail(k,P1,P2,.0757))],546
def KABASH(k,l=158,drop=140,d=78):
    c=cont(k,'К');t=tee(k,89,l,185,drop);a=[];
    for s in t:
        a.append(s)
        if near(s[-1],(119-195+89+185-l,720),2.5):break
    a=loop_open([((89,654),a[0][0])],a,L(a[-1][-1],(217,720)));return [sh(loop(run(c,(217,720),(89,654)),a),d)],488+d
def ENGHE(k,c0=20,ln=212):
    c=cont(k,'Н');g=run(cont(k,'Г'),(34,720),(160,643));d=243-ln
    def m(x,y):
        if y>=715:return (x-d if x>300 else x),y
        return (230+(x-230)*(370-d-230)/140 if 230<x<=370 else x-d if x>370 else x),y
    g=fmap(g,m);g=sh(g,297-c0);mv=lambda r:fmap(r,lambda a,b:(a-c0 if a>250 else a,b));h=mv(c)
    g=g[1:];s=g[0][0]
    return [loop(run(h,(457-c0,66),(329-c0,720)),[((329-c0,720),g[0][0])],g,[(g[-1][-1],(457-c0,66))])],700-c0-d-(395-384)+8
def GHEHOOK(k,r=205,drop=150,low=50):
    c=cont(k,'Һ');m=lambda x,y:(x,y-low) if 340<=y<=600 else (x,y);c=fmap(c,m)
    g=run(cont(k,'Г'),(89,654),(160,643));d=243-r;v=(drop-25)/181
    def n(x,y):
        if y<695 and x>230:y=695-(695-y)*v
        if y>=715:return (x-d if x>300 else x),y
        return (230+(x-230)*(370-d-230)/140 if 230<x<=370 else x-d if x>370 else x),y
    g=sh(fmap(g,n),-4);e=sh(run(cont(k,'ŋ'),(392,44),(324,-91)),11)
    return [loop(run(c,(156,459-low),(403,392-low)),e,run(c,(335,381-low),(156,349-low)),run(c,(156,66),(85,66)),g)],440
def DZHE(k,kind='wedge',h=165,w=54,tip=26,rt=11):
    b=body(k)
    if kind=='wedge':
        x=273;a,z=w/2,tip/2;f=10
        t=Q((x+a+f,0),(x+a,0),(x+a-1,-f))+L((x+a-1,-f),(x+z+.5,-h+rt))+Q((x+z+.5,-h+rt),(x+z,-h),(x,-h),(x-z,-h),(x-z-.5,-h+rt))+L((x-z-.5,-h+rt),(x-a+1,-f))+Q((x-a+1,-f),(x-a,0),(x-a-f,0))
    else:
        t=run(cont(k,'Ц'),(436,-4),(389,-25));t=sh(t,273-412);s,e=t[0][0],t[-1][-1];t=[((s[0]+24,0),(s[0]+2,0),s)]+t+[(e,(e[0]-1,0),(e[0]-24,0))]
    return [loop(b,L(b[-1][-1],t[0][0]),t)],546
def ACC(k,base,mark,cx=None,dy=0,y0=None):
    m=[c for c in k.cs(mark)];xs=[p[0] for c in m for s in c for p in(s[0],s[-1])];ce=(min(xs)+max(xs))/2;return k.cs(base)+[sh(c,cx-ce,dy) for c in m],k.adv(base)
