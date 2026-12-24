import io,os,sys
from pathlib import Path
REPO=Path(os.environ.get('VERY_PERI_REPO',Path(__file__).resolve().parents[3]))
sys.path.insert(0,str(REPO/'tools'))
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon,box
from shapely.affinity import translate
from shapely.ops import unary_union
class Fl(BasePen):
    def __init__(s,g):super().__init__(g);s.c=[];s.p=[]
    def _moveTo(s,p):s.p=[p]
    def _lineTo(s,p):s.p.append(p)
    def _qCurveToOne(s,a,b):
        o=s.p[-1]
        for t in np.linspace(0,1,13)[1:]:s.p.append(((1-t)**2*o[0]+2*t*(1-t)*a[0]+t*t*b[0],(1-t)**2*o[1]+2*t*(1-t)*a[1]+t*t*b[1]))
    def _curveToOne(s,a,b,c):
        o=s.p[-1]
        for t in np.linspace(0,1,13)[1:]:s.p.append(tuple((1-t)**3*o[i]+3*t*(1-t)**2*a[i]+3*t*t*(1-t)*b[i]+t**3*c[i] for i in(0,1)))
    def _closePath(s):s.c.append(s.p);s.p=[]
def area(p):
    return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
class W:
    def __init__(s,p):
        raw=p if isinstance(p,bytes) else open(p,'rb').read();s.raw=raw;s.f=TTFont(io.BytesIO(raw));s.h=hb.Font(hb.Face(raw));s.o=s.f.getGlyphOrder();s.g=s.f.getGlyphSet();s.cm=s.f.getBestCmap();s.z={}
    def shp(s,n):
        if n not in s.z:
            p=Fl(s.g);s.g[n].draw(p);P=[(area(c),Polygon(c).buffer(0)) for c in p.c if len(c)>2]
            big=unary_union([q for a,q in P if a<0]) if any(a<0 for a,q in P) else Polygon();hole=unary_union([q for a,q in P if a>0]) if any(a>0 for a,q in P) else Polygon()
            s.z[n]=big.difference(hole)
        return s.z[n]
    def run(s,t,fe={},la=None):
        b=hb.Buffer();b.add_str(t);b.guess_segment_properties()
        if la:b.language=la
        hb.shape(s.h,b,fe);return [(s.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(b.glyph_infos,b.glyph_positions)]
    def pair(s,t,la=None):
        r=s.run(t,la=la);a,b=s.shp(r[0][0]),s.shp(r[1][0]);x=r[0][1];q=translate(b,x,0)
        return dict(l=r[0][0],r=r[1][0],kern=x-s.f['hmtx'][r[0][0]][0],over=round(x+b.bounds[0]-a.bounds[2]),dist=a.distance(q),adv=x)
    def band(s,t,lo,hi,la=None):
        r=s.run(t,la=la);z=box(-5000,lo,9000,hi);a,b=s.shp(r[0][0]).intersection(z),translate(s.shp(r[1][0]),r[0][1],0).intersection(z)
        return None if a.is_empty or b.is_empty else round(b.bounds[0]-a.bounds[2])
def old(K):return W(REPO/f'data/release-1.124/masters/{K}.ttf')
def new(K):return W(Path(os.environ.get('VERY_PERI_MASTERS',REPO/'data/release-1.124/masters'))/f'{K}.ttf')
def nat(K):return W(REPO/f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf')
