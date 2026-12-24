import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import io,sys
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.affinity import translate,rotate,skew,scale
R=REPO_+'/'
import os
P={k:(os.environ['VERY_PERI_DRAW']+f'/{k}.ttf') if os.environ.get('VERY_PERI_DRAW') else R+f'data/release-1.124/masters/{k}.ttf' for k in('Regular','Italic')}
class Fl(BasePen):
    def __init__(s,g,n=14):super().__init__(g);s.c=[];s.n=n
    def _moveTo(s,p):s.c.append([p])
    def _lineTo(s,p):s.c[-1].append(p)
    def _qCurveToOne(s,b,c):
        a=s.c[-1][-1]
        for i in range(1,s.n+1):
            t=i/s.n;s.c[-1].append((a[0]*(1-t)**2+2*b[0]*t*(1-t)+c[0]*t*t,a[1]*(1-t)**2+2*b[1]*t*(1-t)+c[1]*t*t))
    def _closePath(s):pass
def area(c):
    x,y=np.array(c).T;return float((x*np.roll(y,-1)-np.roll(x,-1)*y).sum()/2)
class F:
    def __init__(s,path):
        s.path=path;s.f=TTFont(path);s.gs=s.f.getGlyphSet();s.cm=s.f.getBestCmap();s.sh={};s.ang=-s.f['post'].italicAngle;s.tan=float(np.tan(np.radians(s.ang)))
    def n(s,c):return s.cm[ord(c)] if len(c)==1 else c
    def rings(s,g):
        p=Fl(s.gs);s.gs[g].draw(p);return p.c
    def shp(s,c):
        g=s.n(c)
        if g not in s.sh:
            out=None
            for r in s.rings(g):
                q=Polygon(r).buffer(0)
                if out is None:out=(q,None)
            C=s.rings(g);A=[(Polygon(r).buffer(0),area(r)) for r in C if len(r)>2]
            big=max(A,key=lambda x:abs(x[1]))[1] if A else 1
            pos=unary_union([q for q,a in A if a*big>0]);neg=unary_union([q for q,a in A if a*big<0])
            s.sh[g]=pos.difference(neg) if not neg.is_empty else pos
        return s.sh[g]
    def up(s,c):
        z=s.shp(c);return skew(z,-s.ang,0,origin=(0,0)) if s.ang else z
    def adv(s,c):return s.f['hmtx'][s.n(c)][0]
def geoms(z):return list(z.geoms) if hasattr(z,'geoms') else ([] if z.is_empty else [z])
def hv(z,y,lo=-900,hi=2000):
    q=z.intersection(LineString([(lo,y),(hi,y)]));return sorted((g.bounds[0],g.bounds[2]) for g in geoms(q) if g.length>.3)
def vv(z,x,lo=-500,hi=1200):
    q=z.intersection(LineString([(x,lo),(x,hi)]));return sorted((g.bounds[1],g.bounds[3]) for g in geoms(q) if g.length>.3)
A={k:F(P[k]) for k in P}
