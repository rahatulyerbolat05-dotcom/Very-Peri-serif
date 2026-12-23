import math,sys,statistics as st
import pathops
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from scan import segs
from fix import emit
BAR={'uni0492','uni0493','uni04B0','uni04B1'}
LAT='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
D=math.dist
def tan(s,end):
    o=s[-1] if end else s[0];r=s[:-1][::-1] if end else s[1:]
    p=next((q for q in r if D(q,o)>.3),max(r,key=lambda q:D(q,o)))
    return(o[0]-p[0],o[1]-p[1]) if end else(p[0]-o[0],p[1]-o[1])
def turn(u,v):return math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))
def radii(font):
    cm=font.getBestCmap();o={'convex':[],'concave':[]}
    for ch in LAT:
        for c in segs(font,cm[ord(ch)]):
            c=[s for s in c if D(s[0],s[-1])>.4]
            for i,s in enumerate(c):
                if len(s)!=3:continue
                a,b=c[i-1],c[(i+1)%len(c)];t=turn(tan(s,0),tan(s,1));e=(D(s[0],s[1])+D(s[1],s[2]))/2
                if 60<abs(t)<125 and e<30 and min(D(a[0],a[-1]),D(b[0],b[-1]))>e*1.5:o['convex' if t<0 else 'concave'].append(e)
    return o
def split(s,t):
    if len(s)==2:
        m=(s[0][0]+(s[1][0]-s[0][0])*t,s[0][1]+(s[1][1]-s[0][1])*t);return(s[0],m),(m,s[1])
    L=lambda p,q:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    a,b=L(s[0],s[1]),L(s[1],s[2]);m=L(a,b);return(s[0],a,m),(m,b,s[2])
def length(s,n=24):
    if len(s)==2:return D(*s)
    p=[split(s,i/n)[0][-1] if i else s[0] for i in range(n+1)];return sum(D(a,b) for a,b in zip(p,p[1:]))
def cut(s,d):
    lo,hi=0,1
    for _ in range(22):
        m=(lo+hi)/2
        if length(split(s,m)[0])<d:lo=m
        else:hi=m
    return split(s,lo)
def cross(p,u,q,v):
    d=u[0]*v[1]-u[1]*v[0]
    if abs(d)<1e-6:return None
    k=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/d;return(p[0]+u[0]*k,p[1]+u[1]*k)
class Flat(BasePen):
    def __init__(self):super().__init__(None);self.cs=[]
    def _moveTo(self,p):self.cs.append([]);self.a=p
    def _lineTo(self,p):self.cs[-1].append((self._getCurrentPoint(),p))
    def _qCurveToOne(self,q,p):self.cs[-1].append((self._getCurrentPoint(),q,p))
    def _closePath(self):
        if D(self._getCurrentPoint(),self.a)>.01:self.cs[-1].append((self._getCurrentPoint(),self.a))
def union(font,n):
    p=pathops.Path();font.getGlyphSet()[n].draw(p.getPen(glyphSet=font.getGlyphSet()));p.simplify(fix_winding=True,keep_starting_points=True,clockwise=True)
    q=Flat();p.draw(q);out=[[s for s in r if D(s[0],s[-1])>.4] for r in q.cs]
    for c in out:
        for i,s in enumerate(c):
            if s[-1]!=c[(i+1)%len(c)][0]:c[i]=s[:-1]+(c[(i+1)%len(c)][0],)
    return [c for c in out if len(c)>1]
def soften(cs,rv,rc,least=30):
    done=0;out=[]
    for c in cs:
        m=len(c);L=[length(s) for s in c];r=[0]*m
        for i in range(m):
            t=turn(tan(c[i],1),tan(c[(i+1)%m],0))
            if abs(t)>least:
                a=abs(t);base=rv if t<0 else rc
                if a>130:base*=.6
                r[i]=min(base,L[i]*.46,L[(i+1)%m]*.46)
                if r[i]<1:r[i]=0
        body=[]
        for i,s in enumerate(c):
            tail=r[i];lead=r[i-1]
            if tail:s=cut(s,L[i]-tail)[0]
            if lead:s=cut(s,lead)[1]
            body.append(s)
        n=[]
        for i,s in enumerate(body):
            n.append(s)
            if r[i]:
                z=body[(i+1)%m];p=c[i][-1];u,v=tan(s,1),tan(z,0);x=cross(s[-1],u,z[0],v)
                if x is None or D(x,p)>r[i]:x=p
                n.append((s[-1],x,z[0]));done+=1
        out.append(n)
    return out,done
def square(cs,most=6):
    out=[]
    for c in cs:
        c=list(c);k=0
        while k<len(c):
            a,b=c[k],c[(k+1)%len(c)]
            if len(a)==3 and len(b)==3 and D(a[0],a[2])<4 and D(b[0],b[2])<4 and k+1<len(c):
                x=cross(a[0],tan(a,0),b[2],tan(b,1))
                if x:c[k:k+2]=[(a[0],x,b[2])]
            k+=1
        m=len(c)
        for i in range(m):
            s=c[i]
            if len(s)==3 and max(D(s[0],s[1]),D(s[1],s[2]))<most and abs(turn(tan(s,0),tan(s,1)))>60:
                a,b=c[i-1],c[(i+1)%m]
                if len(a)==2 and len(b)==2:c[i-1]=(a[0],s[1]);c[(i+1)%m]=(s[1],b[1]);c[i]=None
        out.append([s for s in c if s])
    return out
def cyr(font):
    cm=font.getBestCmap();names={n for c,n in cm.items() if 0x400<=c<0x530}
    lig=set()
    g=font['GSUB'].table
    for fr in g.FeatureList.FeatureRecord:
        if fr.FeatureTag in('dlig','calt','ss11','ss07','ss08','ss09'):
            for i in fr.Feature.LookupListIndex:
                for s in g.LookupList.Lookup[i].SubTable:
                    s=getattr(s,'ExtSubTable',s)
                    if hasattr(s,'ligatures'):lig|={l.LigGlyph for v in s.ligatures.values() for l in v}
    names|=lig|{n for n in font.getGlyphOrder() if n.startswith('uni04') and '.' in n}
    lat={cm[ord(c)] for c in LAT}
    return [n for n in font.getGlyphOrder() if n in names-lat and font['glyf'][n].numberOfContours>0]
if __name__=='__main__':
    for K in('Regular','Italic'):
        f=TTFont(f'VeryPeriSerifT1123-{K}.ttf');o=radii(f);q={k:(len(v),round(st.median(v),1)) for k,v in o.items()};print(K,q)
        rv,rc=q['convex'][1],q['concave'][1];tot={}
        for n in cyr(f):
            cs=union(f,n);cs=square(cs) if n in BAR else cs;new,k=soften(cs,rv,rc)
            if k:emit(f,n,new,f['hmtx'][n][0]);tot[n]=k
        print(len(tot),sum(tot.values()),tot)
        for r in f['name'].names:
            s=r.toUnicode()
            if '1123' in s or '1.123' in s:r.string=s.replace('1123','1124').replace('1.123','1.124')
        f['head'].fontRevision=1.124
        f.save(f'VeryPeriSerifT1124-{K}.ttf')
