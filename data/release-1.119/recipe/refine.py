import copy,json,math,sys
import numpy as np
sys.path.insert(0,'.')
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from scan import segs
from nodes import R
from forms import drop

def bez(s,t):
    t=np.asarray(t)[:,None];p=[np.array(q,float) for q in s]
    if len(s)==2:return p[0]*(1-t)+p[1]*t
    if len(s)==3:return p[0]*(1-t)**2+2*p[1]*t*(1-t)+p[2]*t*t
    return p[0]*(1-t)**3+3*p[1]*t*(1-t)**2+3*p[2]*t*t*(1-t)+p[3]*t**3
def sample(ss,n=24):
    return np.vstack([bez(s,np.linspace(0,1,n)) for s in ss])
def unit(v):
    v=np.array(v,float);return v/np.hypot(*v)
def dist(pts,curve):
    return np.sqrt(((pts[:,None]-curve[None])**2).sum(2)).min(1)
def fit(ss,d0,d1):
    pts=sample(ss,14);a,b=np.array(ss[0][0],float),np.array(ss[-1][-1],float);d0,d1=unit(d0),unit(d1);L=np.hypot(*(b-a));T=np.linspace(0,1,140)
    cost=lambda h:(dist(pts,bez((a,a+d0*h[0],b-d1*h[1],b),T))**2).mean()
    h=[L*.4,L*.4];step=L*.2;best=cost(h)
    while step>.4:
        moved=False
        for i,j in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            q=[h[0]+i*step,h[1]+j*step]
            if min(q)<4:continue
            c=cost(q)
            if c<best:best,h,moved=c,q,True
        if not moved:step/=2
    r=tuple(map(tuple,(a,a+d0*h[0],b-d1*h[1],b)))
    return r,dist(pts,bez(r,T)).max()
def near(p,q):return math.dist(p,q)<.6
def cut(c,a,b):
    i=min(range(len(c)),key=lambda i:math.dist(c[i][0],a));c=c[i:]+c[:i]
    j=min(range(len(c)),key=lambda j:math.dist(c[j][-1],b))
    return c[:j+1],c[j+1:]
def find(cs,a,b):
    for k,c in enumerate(cs):
        if any(near(s[0],a) for s in c) and any(near(s[-1],b) for s in c):return k
    raise KeyError((a,b))
class Edit:
    def __init__(self,font):self.f=font;self.g={};self.log={}
    def cs(self,n):
        return self.g.setdefault(n,segs(self.f,n))
    def put(self,n,a,b,new):
        cs=self.cs(n);k=find(cs,a,b);old,rest=cut(cs[k],a,b)
        new=list(new);assert near(new[0][0],a) or not rest or near(rest[-1][-1],new[0][0]) or len(rest[-1])==2,(n,a)
        if rest and len(rest[-1])==2:rest[-1]=(rest[-1][0],new[0][0])
        if rest and len(rest[0])==2:rest[0]=(new[-1][-1],rest[0][1])
        cs[k]=[s for s in new+rest if s[0]!=s[-1]];return old
    def refit(self,n,knots,shift=0):
        out=[];dev=[]
        ks=[((x+shift,y),d) for (x,y),d in knots]
        old,_=cut(self.cs(n)[find(self.cs(n),ks[0][0],ks[-1][0])],ks[0][0],ks[-1][0])
        for (a,da),(b,db) in zip(ks,ks[1:]):
            part=old
            i=next(i for i,s in enumerate(part) if near(s[0],a));j=next(j for j,s in enumerate(part) if near(s[-1],b))
            r,d=fit(part[i:j+1],da,db);out.append(r);dev.append(round(float(d),2))
        self.put(n,ks[0][0],ks[-1][0],out);self.log.setdefault(n,[]).append(dev)
    def shape(self,n,pen):
        for c in self.g[n]:
            pen.moveTo(c[0][0])
            for i,s in enumerate(c):
                if len(s)==2:
                    if i<len(c)-1 or s[1]!=c[0][0]:pen.lineTo(s[1])
                elif len(s)==3:pen.qCurveTo(*s[1:])
                else:pen.curveTo(*s[1:])
            pen.closePath()
    def apply(self):
        for n in self.g:
            p=TTGlyphPen(None);self.shape(n,Cu2QuPen(p,.25))
            g=p.glyph();g.recalcBounds(self.f['glyf']);adv,_=self.f['hmtx'][n]
            self.f['glyf'][n]=g;self.f['hmtx'][n]=(adv,g.xMin)
def chain(*p):
    out=[];cur=p[0]
    for a in p[1:]:
        if isinstance(a[0],tuple):out.append((cur,)+a);cur=a[-1]
        else:out.append((cur,a));cur=a
    return out
def moved(ss,dx):return [tuple((x+dx,y) for x,y in s) for s in ss]

def kratka(e):
    slant=math.tan(math.radians(-e.f['post'].italicAngle))
    for n,base in(('uni0439','uni0438'),('uni0419','uni0418')):
        cs=e.cs(n);k=max(range(len(cs)),key=lambda i:min(y for s in cs[i] for x,y in s))
        old=cs[k];xs=[x for s in old for x,y in s];ys=[y for s in old for x,y in s]
        cap=n=='uni0419';w=1.17 if cap else 1.07;top=max(ys);low=min(ys)
        body=[p for i,c in enumerate(cs) if i!=k for s in c for p in s]
        mid=(min(xs)+max(xs))/2
        new=drop(slant,mid,low-2,w,False)
        area=lambda c:sum(a[0][0]*a[-1][1]-a[-1][0]*a[0][1] for a in c)
        if area(new)*area(old)<0:new=[tuple(reversed(s)) for s in reversed(new)]
        cs[k]=new;print(n,'breve',round(min(xs)),round(max(xs)),low,top)

def regular(e):
    n='uni049B'
    src,_=cut(e.f and segs(e.f,'uni043A')[0],(78,67),(146,305))
    e.put(n,(78,67),(146,305),src)
    e.refit('uni0431',[((32,254),(0,1)),((111,669),(22,29))])
    kratka(e)
    k=.556
    def lobe(cx,cy,rx,ry,k,x):
        T=np.linspace(0,1,2001);s=((cx-rx,cy),(cx-rx,cy+ry*k),(cx-rx*k,cy+ry),(cx,cy+ry))
        q=bez(s,T);t=float(T[np.argmin(abs(q[:,0]-x))])
        p=[np.array(v,float) for v in s];l=[p]
        while len(l[-1])>1:l.append([a*(1-t)+b*t for a,b in zip(l[-1],l[-1][1:])])
        return tuple(tuple(map(float,v[0])) for v in l)
    n='uni0424';cx=283.5;cy=360
    up=lobe(cx,cy,270.5,270.5,k,248);inn=lobe(cx,cy,191.5,243.5,.60,248)
    m=lambda s,fx,fy:tuple(((2*cx-x if fx else x),(2*cy-y if fy else y)) for x,y in s);rv=lambda s:tuple(reversed(s))
    e.put(n,(248,92),(248,628),[rv(m(up,0,1)),up])
    e.put(n,(319,628),(319,92),[rv(m(up,1,0)),m(up,1,1)])
    e.put(n,(248,601),(248,119),[rv(inn),m(inn,0,1)])
    e.put(n,(319,119),(319,601),[rv(m(inn,1,1)),m(inn,1,0)])
    print('Ф stroke at join',up[-1],inn[-1])

def italic(e):
    en=segs(e.f,'uni043D')[0];src,_=cut(en,(154,516),(122,459))
    e.put('uni043A',(152,516),(120,459),moved(src,-2))
    e.put('uni049B',(150,516),(118,459),moved(src,-4))
    e.put('uni044A',(120,440),(86,0),chain((120,440),(21,13),((20,9),(22.5,4.5)),((25,0),(32,0)),(86,0)))
    e.put('uni044A',(24,479),(111,481),chain((24,479),(14.4,440),((12,430),(21,430)),(38,430),((50.5,430),(53.8,439.8)),((69.6,474),(111,481))))
    e.put('uni0436',(340,316),(359,119),chain((340,316),(271.9,13),((271,9),(273.2,4.5)),((275.5,0),(282,0)),(321,0),((331,0),(333.8,13)),(359,119)))
    kratka(e)
    e.put('uni0444',(316,465),(220,41),chain((316,465),(220,41)))
    e.put('uni04E9',(310,242),(98,243),[((310,243),)+s[1:] if near(s[0],(310,242)) else s for s in cut(segs(e.f,'uni04E9')[1],(310,242),(98,243))[0]])
    e.refit('uni0431',[((219,669),(-34,-34)),((44,254),(-22,-109))])
    for n,a in(('uni042C',0),('uni0411',0)):
        e.refit(n,[((217,412),(1,0)),((452,254),(0,-1)),((189,0),(-1,0))],a)
    e.refit('uni042B',[((217,412),(1,0)),((452,254),(0,-1)),((189,0),(-1,0))])
    e.refit('uni042A',[((328,412),(1,0)),((563,254),(0,-1)),((300,0),(-1,0))])
    for n,a in(('uni044C',0),('uni044A',-21)):
        e.refit(n,[((187,289),(54,-18)),((352,118),(0,-1)),((230,-9),(-1,0))][::-1] and [((230,-9),(1,0)),((352,118),(0,1)),((187,289),(-54,18))],a)
def italic_ef(e):
    n='uni0424'
    e.refit(n,[((233,92),(-34,5)),((55,310),(0,1)),((357,628),(35,3))])
    e.refit(n,[((428,628),(35,-5)),((605,411),(0,-1)),((304,92),(-34,-3))])
if __name__=='__main__':
    for k,fn in(('Regular',(regular,)),('Italic',(italic,italic_ef))):
        f=TTFont(R(k));e=Edit(f)
        for q in fn:q(e)
        e.apply();f.save(f'cand-{k}.ttf');print(k,list(e.g),e.log)
