import sys;sys.path.insert(0,'trial-12')
from ital import *
from build_r import SRC,anchors,compo,marked
from fontTools.pens.cu2quPen import Cu2QuPen
import numpy as np
def rpoly(pts,r=8):
    n=len(pts);r=r if isinstance(r,(list,tuple)) else [r]*n;c=[];ends=[]
    for i in range(n):
        p,a,b=pts[i],pts[i-1],pts[(i+1)%n];la=math.dist(p,a);lb=math.dist(p,b);q=min(r[i],la/2,lb/2)
        ends.append(((p[0]+(a[0]-p[0])*q/la,p[1]+(a[1]-p[1])*q/la),p,(p[0]+(b[0]-p[0])*q/lb,p[1]+(b[1]-p[1])*q/lb)))
    for i in range(n):
        e=ends[i];f=ends[(i+1)%n]
        if math.dist(e[0],e[2])>1e-6:c.append(e)
        if math.dist(e[2],f[0])>1e-6:c.append((e[2],f[0]))
    return c if area(c)<0 else rev(c)
def bar(x0,y0,x1,y1,r=10):return rpoly([(x0,y0),(x0,y1),(x1,y1),(x1,y0)],r)
def fitc(P,t0,t1,it=8):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=d/d[-1];a,b=P[0],P[-1];t0,t1=np.array(t0),np.array(t1)
    for _ in range(it):
        B=np.c_[(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3];A1=B[:,1:2]*t0;A2=B[:,2:3]*t1;R=P-(B[:,0:1]+B[:,1:2])*a-(B[:,2:3]+B[:,3:4])*b
        M=np.array([[(A1*A1).sum(),(A1*A2).sum()],[(A1*A2).sum(),(A2*A2).sum()]]);v=np.array([(A1*R).sum(),(A2*R).sum()]);al,be=np.linalg.solve(M,v)
        C=np.array([a,a+al*t0,b+be*t1,b]);Q=B@C;D=3*((1-u)**2)[:,None]*(C[1]-C[0])+6*(u*(1-u))[:,None]*(C[2]-C[1])+3*(u*u)[:,None]*(C[3]-C[2])
        u=np.clip(u-((Q-P)*D).sum(1)/((D*D).sum(1)+1e-9),0,1);u[0]=0;u[-1]=1
    return [tuple(map(float,x)) for x in C]
def bez(C,t):
    C=np.array(C,float);t=np.asarray(t)[:,None];return (1-t)**3*C[0]+3*t*(1-t)**2*C[1]+3*t*t*(1-t)*C[2]+t**3*C[3]
def dbez(C,t):
    C=np.array(C,float);t=np.asarray(t)[:,None];return 3*(1-t)**2*(C[1]-C[0])+6*t*(1-t)*(C[2]-C[1])+3*t*t*(C[3]-C[2])
def stroke(C,w,n=40):
    t=np.linspace(0,1,n+1);P=bez(C,t);D=dbez(C,t);D/=np.hypot(*D.T)[:,None];N=np.c_[-D[:,1],D[:,0]];W=np.interp(t,np.linspace(0,1,len(w)),w)[:,None]/2 if not callable(w) else np.array([w(x) for x in t])[:,None]/2
    out=[]
    for s in(1,-1):
        Q=P+s*N*W;t0=Q[1]-Q[0];t1=Q[-2]-Q[-1];out.append(fitc(Q,t0/np.hypot(*t0),t1/np.hypot(*t1)))
    return out
def cubpath(parts):
    q=pathops.Path();e=Cu2QuPen(q.getPen(),.4)
    e.moveTo(parts[0][0])
    for p in parts:
        if len(p)==2:e.lineTo(p[1])
        else:e.curveTo(*p[1:])
    e.closePath();q.simplify(fix_winding=True,keep_starting_points=False);return q
def strokepath(C,w):
    a,b=stroke(C,w);return cubpath([a,[a[-1],b[-1]],b[::-1],[b[0],a[0]]])
def infinity(x0=40,x1=491,cy=371,h=112,thin=30,thick=48,side=42):
    cx=(x0+x1)/2;a=(x1-x0)/2-side/2;H=h-18
    R1=[(cx,cy),(cx+a*.58,cy+H*1.38),(cx+a,cy+H*1.22),(cx+a,cy)];R2=[(cx+a,cy),(cx+a,cy-H*1.22),(cx+a*.58,cy-H*1.38),(cx,cy)]
    s=lambda P:[(2*cx-x,2*cy-y) for x,y in P]
    A=[thin,thin+1,thin+6,side-2,side];B=[side,side+4,thick,thick+1,thick]
    ps=[strokepath(R1,A),strokepath(R2,B),strokepath(s(R1),A),strokepath(s(R2),B)]
    return segs(add(*ps))
def ring(cx,cy,rx,ry,wx,wy):
    q=pathops.Path();e=Cu2QuPen(q.getPen(),.4);k=.5523
    def ell(rx,ry,d):
        P=[(cx,cy+ry),(cx+k*rx*d,cy+ry),(cx+rx*d,cy+k*ry),(cx+rx*d,cy),(cx+rx*d,cy-k*ry),(cx+k*rx*d,cy-ry),(cx,cy-ry),(cx-k*rx*d,cy-ry),(cx-rx*d,cy-k*ry),(cx-rx*d,cy),(cx-rx*d,cy+k*ry),(cx-k*rx*d,cy+ry),(cx,cy+ry)]
        e.moveTo(P[0])
        for i in(1,4,7,10):e.curveTo(*P[i:i+3])
        e.closePath()
    ell(rx,ry,1);ell(rx-wx,ry-wy,-1);return q
def rot(c,cx,cy,deg):
    s,o=math.sin(math.radians(deg)),math.cos(math.radians(deg));return [tuple((cx+(x-cx)*o-(y-cy)*s,cy+(x-cx)*s+(y-cy)*o) for x,y in q) for q in c]
def currency(cx=210,cy=352):
    p=ring(cx,cy,118,122,38,32)
    for a in(45,135,225,315):p=add(p,topath([rot(bar(cx+96,cy-17,cx+182,cy+17,7),cx,cy,a)]))
    return segs(p),420
def bold(cs,sx,sy,wx,wy,dx=0,dy=0):
    out=[]
    for c in cs:
        V=[];
        for s in c:
            V.append((s[0][0]*sx,s[0][1]*sy,1))
            if len(s)==3:V.append((s[1][0]*sx,s[1][1]*sy,0))
        n=len(V);E=[]
        for i in range(n):
            a,b=V[i],V[(i+1)%n];d=math.dist(a[:2],b[:2]);u=((b[0]-a[0])/d,(b[1]-a[1])/d);E.append((u,(-u[1]*wx,u[0]*wy)))
        W=[]
        for i in range(n):
            (u,o),(v,q)=E[i-1],E[i];p=V[i];cr=u[0]*v[1]-u[1]*v[0]
            if abs(cr)<.06:W.append((p[0]+(o[0]+q[0])/2,p[1]+(o[1]+q[1])/2))
            else:
                a=(p[0]+o[0],p[1]+o[1]);b=(p[0]+q[0],p[1]+q[1]);t=((b[0]-a[0])*v[1]-(b[1]-a[1])*v[0])/cr;W.append((a[0]+u[0]*t,a[1]+u[1]*t))
        r=[];i=0
        for s in c:
            m=len(s)-1;r.append(tuple((W[(i+j)%n][0]+dx,W[(i+j)%n][1]+dy) for j in range(m+1)));i+=m
        out.append(r)
    return tidy(segs(topath(out)))


def hryvnia(k,it):
    if not it:
        c=cont(k,'2');top=run(c,(289,562),(361,573));p=(361,573);q=(289,562);X=384;Y=720;I=(212.6,331.7);d=(.807,.59);a=85;u=(361,500);v=(95,220);dx=13;x0,x1=20,390
    else:
        c=C(k,'2');top=run(c,(228.5,600),(301.9,594));p=(301.9,594);q=(228.5,600);X=292;Y=720;I=(168,331);d=(.79,.613);a=84;u=(314,541);v=(48,197);dx=7;x0,x1=-32,331
    e=(X-q[0],Y-q[1]);A1=(I[0]+a*d[0],I[1]+a*d[1]);A2=(I[0]-a*d[0],I[1]-a*d[1]);m=lambda s,t:((s[0]+t[0])/2,(s[1]+t[1])/2)
    A=Q(p,u,m(u,A1),A1,I,A2,m(A2,v),v,e);R=lambda r:fmap(r,lambda x,y:(X-x,Y-y))
    S_=sh(loop(top,A,R(top),R(A)),dx);w=[topath([S_])]+[topath([b]) for b in bars2(x0,x1,(300,390))]
    return tidy(segs(add(*w))),407
def bars2(x0,x1,ys,h=30,r=4):return [rpoly([(x0,y),(x0,y+h),(x1,y+h),(x1,y)],r) for y in ys]
def rouble(k,it):
    x0,x1=(-3.5,31) if it else (55,90)
    return segs(add(topath(k.cs('₽')),topath([rpoly([(x0,326),(x0,351),(x1+20,351),(x1+20,326)],4)]))),k.adv('₽')
def T_(it):return -59 if it else 0
def plusminus(it):
    d=T_(it);y=411;return segs(add(topath([bar(60+d,y-17,471+d,y+17)]),topath([bar(248+d,y-201,284+d,y+201)])))+[bar(60+d,83,471+d,117)],531
def notequal(it):
    d=T_(it);a=[topath([bar(60+d,y,471+d,y+34)]) for y in(254,454)];cx=265.5+d;s=.42;h=19
    sl=rpoly([(cx-218*s-h,153),(cx+218*s-h,590),(cx+218*s+h,590),(cx-218*s+h,153)],9);return segs(add(*a,topath([sl]))),531
def lesseq(k,it,gr=False):
    c=C(k,'<') if it else cont(k,'<');d=T_(it);c=sh(c,0,57)
    r=[c,bar(60+d,118,471+d,152)]
    if gr:r=[flipx(c,531+2*d),r[1]]
    return r,531
def lognot(it):
    d=T_(it);return [rpoly([(60+d,354),(60+d,388),(471+d,388),(471+d,214),(437+d,214),(437+d,354)],[10,10,10,10,10,3])],531
def brokenbar(it):
    d=T_(it);return [rpoly([(110+d,a),(110+d,b),(142+d,b),(142+d,a)],8) for a,b in((-130,238),(422,790))],252
def fraction(it):
    d=T_(it);cx=60+d;h=15;s=.38;return [rpoly([(cx-365*s-h,-5),(cx+365*s-h,725),(cx+365*s+h,725),(cx-365*s+h,-5)],7)],120
def taper(cx,cy,ang,L_,w0,w1,r=9,bow=.35):
    a,b=w0/2,w1/2;m=lambda t:(a+(b-a)*t)-bow*(b-a)*t*(1-t)*2
    e=rpoly([(L_,-b),(L_,b),(L_*.5,m(.5)),(L_*.5,-m(.5))],[r,r,0,0])
    e=[s for s in e if not(len(s)==2 and abs(s[0][0]-L_*.5)<1e-6 and abs(s[1][0]-L_*.5)<1e-6)]
    i=next(i for i,s in enumerate(e) if near(s[0],(L_*.5,m(.5)),.01));e=e[i:]+e[:i]
    P=e[0][0];Z=e[-1][-1];t=lambda s:((m(.5)+s*0),)
    g=(2*(b-m(.5))/L_)
    c=e+Q(Z,(L_*.25,-(m(.5)-L_*.25*g)),(0,-a))+[((0,-a),(0,a))]+Q((0,a),(L_*.25,m(.5)-L_*.25*g),P)
    c=[tuple((x+cx,y+cy) for x,y in s) for s in c];return rot(c,cx,cy,ang)
def blade(cx,cy,L_,w0,wm,w1,at=.24,r=7):
    y=lambda t:cy-L_*t
    P=[(cx-w0/2,cy),(cx-wm/2,y(at)),(cx-w1/2,cy-L_)];q=[(cx+w0/2,cy),(cx+wm/2,y(at)),(cx+w1/2,cy-L_)]
    return rpoly([P[0],q[0],q[1],q[2],P[2],P[1]],[1,1,22,r,r,22])
def dagger(it,dbl=False):
    d=T_(it);cx=155+d;p=[]
    if not dbl:
        cy=498;p=[taper(cx,cy,90,222,13,40),taper(cx,cy,0,120,13,36),taper(cx,cy,180,120,13,36),blade(cx,cy,498,13,44,18)]
    else:
        for cy,s in((520,1),(200,-1)):p+=[taper(cx,cy,90*s,200,13,40),taper(cx,cy,0,120,13,36),taper(cx,cy,180,120,13,36)]
        p.append(rpoly([(cx-6.5,520),(cx+6.5,520),(cx+22,360),(cx+6.5,200),(cx-6.5,200),(cx-22,360)],[1,1,22,1,1,22]))
    return segs(add(*[topath([x]) for x in p])),310
def arrow(ang=0,L_=540,both=False,adv=None,cy=371):
    c=300;h=17;A=[bar(c-L_/2+(20 if both else 0),cy-h,c+L_/2-22,cy+h,8)]
    def head(x,s):
        q=[(x,cy),(x-150*s,cy+128),(x-165*s,cy+100),(x-51*s,cy),(x-165*s,cy-100),(x-150*s,cy-128)];return rpoly(q,[9,7,7,0.5,7,7])
    A.append(head(c+L_/2,1))
    if both:A.append(head(c-L_/2,-1))
    r=segs(add(*[topath([x]) for x in A]));return [rot(x,c,cy,ang) for x in r]
def micro(k,it):
    if not it:
        u=k.p('u');t=[(70,150),(70,10),(64,-205),(108,-205),(116,10),(116,60)];r=[0.1,30,9,9,30,.1];adv=454
    else:
        u=topath(k.cs('u'));t=[(41,150),(38,60),(20,-205),(62,-205),(80,20),(84,80)];r=[.1,30,9,9,30,.1];adv=508
    return fillet(segs(add(u,topath([rpoly(t,r)]))),(116,6) if not it else (78.3,3),9),adv
def signs(f,it):
    k=KU(f) if it else Kit(f)
    def P(name,r,uni=None,sl=True):put(f,name,slant(k,r[0]) if it and sl else r[0],r[1],uni)
    P('uni20B4',hryvnia(k,it),0x20B4);P('uni20BD',rouble(k,it),0x20BD)
    P('uni00B1',plusminus(it),0xB1);P('uni2260',notequal(it),0x2260);P('uni2264',lesseq(k,it),0x2264);P('uni2265',lesseq(k,it,True),0x2265)
    P('uni00AC',lognot(it),0xAC);P('uni00A6',brokenbar(it),0xA6);P('uni2020',dagger(it),0x2020);P('uni2021',dagger(it,True),0x2021)
    d=T_(it);sx=lambda cs:[sh(c,d) for c in cs]
    P('uni221E',(sx(infinity()),531),0x221E);c,a=currency();P('uni00A4',(sx(c),a),0xA4);P('uni00B5',micro(k,it),0xB5)
    if it:
        R=Kit(TTFont(SRC%'Regular'));P('uni2248',(sx(R.cs('≈')),531),0x2248)
    P('fraction',fraction(it),0x2044)
    for i,ch in enumerate('0123456789'):
        u=0x2070 if i==0 else {1:0xB9,2:0xB2,3:0xB3}.get(i,0x2070+i);w=k.adv(ch)*.6+8
        P(f'uni{u:04X}',(bold(k.cs(ch),.6,.585,7,3.5,4+(SH if it else 0),294.7),w),u)
    for u,a,b in((0x2190,180,0),(0x2192,0,0),(0x2194,0,1),(0x2191,90,0),(0x2193,270,0),(0x2195,90,1),(0x2197,45,0),(0x2198,315,0),(0x2199,225,0),(0x2196,135,0)):
        v=a in(90,270);cs=arrow(a,640 if v and not b else 700 if v else 540 if not b else 600,bool(b),cy=360 if v else 371);x=[p[0] for c in cs for s in c for p in s];w=max(x)-min(x);sb=60 if not v else 50
        P(f'uni{u:04X}',([sh(c,sb-min(x)) for c in cs],w+2*sb),u,False)
    return f
SH=-24
