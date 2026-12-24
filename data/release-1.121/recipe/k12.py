import math
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
U,I_,D_=pathops.PathOp.UNION,pathops.PathOp.INTERSECTION,pathops.PathOp.DIFFERENCE
def contours(pen_value):
    out=[];c=[];cur=st=None
    for o,a in pen_value:
        if o=='moveTo':cur=st=tuple(a[0]);c=[]
        elif o=='lineTo':c.append((cur,tuple(a[0])));cur=tuple(a[0])
        elif o=='qCurveTo':
            if a[-1] is None:
                q=list(a[:-1]);m=((q[-1][0]+q[0][0])/2,(q[-1][1]+q[0][1])/2);cur=st=m;c=[];a=tuple(q)+(m,)
            for q,e in decomposeQuadraticSegment(a):c.append((cur,tuple(q),tuple(e)));cur=tuple(e)
        elif o=='curveTo':raise ValueError('cubic')
        elif o in('closePath','endPath'):
            if math.dist(cur,st)>1e-6:c.append((cur,st))
            if c:out.append(c)
            c=[]
    return out
def tdir(s,end):
    p=[q for q in(s if not end else s[::-1])];a=p[0]
    for b in p[1:]:
        d=math.dist(a,b)
        if d>1e-3:return((b[0]-a[0])/d,(b[1]-a[1])/d) if not end else((a[0]-b[0])/d,(a[1]-b[1])/d)
    return None
def ev(s,t):
    if len(s)==2:return tuple(s[0][i]*(1-t)+s[1][i]*t for i in(0,1))
    return tuple(s[0][i]*(1-t)**2+2*s[1][i]*t*(1-t)+s[2][i]*t*t for i in(0,1))
def isect(p,u,q,v):
    d=u[0]*v[1]-u[1]*v[0]
    if abs(d)<1e-9:return None
    t=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/d;return(p[0]+u[0]*t,p[1]+u[1]*t),t
def dist_to(p,s,n=40):return min(math.dist(p,ev(s,i/n)) for i in range(n+1))
def merge(a,b,tol):
    u,v=tdir(a,True),tdir(b,False)
    if not u or not v:return None
    g=abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
    if len(a)==2 and len(b)==2:
        if g<.6 or max(0,*(dist_to(p,(a[0],b[-1])) for p in(a[1],)))<.05:
            return(a[0],b[1]) if dist_to(a[1],(a[0],b[1]))<tol else None
        return None
    if len(a)==3 and len(b)==3 and g<1.5:
        s,e=tdir(a,False),tdir(b,True);r=isect(a[0],s,b[-1],e)
        if not r:return None
        m,t=r
        if t<=0 or (b[-1][0]-m[0])*e[0]+(b[-1][1]-m[1])*e[1]<=0:return None
        c=(a[0],m,b[-1])
        if all(dist_to(ev(x,i/8),c)<tol for x in(a,b) for i in range(9)):return c
    return None
def clean(cs,tol=.18,short=1.2):
    res=[]
    for c in cs:
        c=[s for s in c if math.dist(s[0],s[-1])>1e-4]
        ch=True
        while ch and len(c)>2:
            ch=False
            for i in range(len(c)):
                L=math.dist(c[i][0],c[i][-1])
                if L<short:
                    p,n=c[i-1],c[(i+1)%len(c)];m=((c[i][0][0]+c[i][-1][0])/2,(c[i][0][1]+c[i][-1][1])/2)
                    u,v=tdir(p,True),tdir(n,False)
                    if u and v and len(p)==2 and len(n)==2:
                        r=isect(p[0],u,n[0],v)
                        if r and math.dist(r[0],m)<2.5:m=r[0]
                    elif len(p)==2 and p[0][0]==p[1][0]:m=(p[0][0],m[1])
                    elif len(n)==2 and n[0][0]==n[1][0]:m=(n[0][0],m[1])
                    c[i-1]=p[:-1]+(m,);c[(i+1)%len(c)]=(m,)+n[1:];c.pop(i);ch=True;break
                k=(i+1)%len(c);r=merge(c[i],c[k],tol)
                if r and len(c)>2:
                    c[i]=r;c.pop(k);ch=True;break
        if (len(c)>2 or any(len(s)==3 for s in c)) and max(max(q[i] for s in c for q in s)-min(q[i] for s in c for q in s) for i in(0,1))>5:res.append(c)
    return res
def area(c):
    a=0
    for s in c:
        P=[ev(s,i/8) for i in range(9)] if len(s)==3 else list(s)
        for p,q in zip(P,P[1:]):a+=p[0]*q[1]-q[0]*p[1]
    return a/2
class Kit:
    def __init__(k,font):
        k.f=font;k.gs=font.getGlyphSet();k.cm=font.getBestCmap();k.sl=math.tan(math.radians(-font['post'].italicAngle))
    def n(k,c):return k.cm[ord(c)] if len(c)==1 else c
    def adv(k,c):return k.f['hmtx'][k.n(c)][0]
    def cs(k,c):
        p=DecomposingRecordingPen(k.gs);k.gs[k.n(c)].draw(p);return contours(p.value)
    def p(k,c,dx=0,dy=0,m=None):
        q=pathops.Path();k.gs[k.n(c)].draw(TransformPen(q.getPen(glyphSet=k.gs),m or(1,0,0,1,dx,dy)));q.simplify(fix_winding=True,keep_starting_points=False);return q
    def poly(k,*pts):
        q=pathops.Path();e=q.getPen();e.moveTo(pts[0])
        for a in pts[1:]:e.lineTo(a)
        e.closePath();return q
    def box(k,x0,y0,x1,y1,s=None):
        s=k.sl if s is None else s;return k.poly((x0+s*y0,y0),(x1+s*y0,y0),(x1+s*y1,y1),(x0+s*y1,y1))
    def refresh(k):k.gs=k.f.getGlyphSet();k.cm=k.f.getBestCmap()
def topath(cs):
    q=pathops.Path();e=q.getPen()
    for c in cs:
        e.moveTo(c[0][0])
        for s in c:e.lineTo(s[1]) if len(s)==2 else e.qCurveTo(*s[1:])
        e.closePath()
    q.simplify(fix_winding=True,keep_starting_points=False);return q
def move(p,dx=0,dy=0,m=None):
    q=pathops.Path();p.draw(TransformPen(q.getPen(),m or(1,0,0,1,dx,dy)));q.simplify(fix_winding=True,keep_starting_points=False);return q
def op(a,b,o):return pathops.op(a,b,o,fix_winding=True,keep_starting_points=False)
def cut(a,*b):
    for x in b:a=op(a,x,D_)
    return a
def keep(a,b):return op(a,b,I_)
def add(*p):
    r=p[0]
    for q in p[1:]:r=op(r,q,U)
    return r
def segs(path):
    r=DecomposingRecordingPen(None);path.draw(r);return contours(r.value)
def glyph(path,tol=.18,short=1.2):
    cs=clean(segs(path) if isinstance(path,pathops.Path) else path,tol,short);p=TTGlyphPen(None)
    for c in cs:
        i=min(range(len(c)),key=lambda i:(round(c[i][0][1]),round(c[i][0][0])));c=c[i:]+c[:i]
        p.moveTo(c[0][0])
        for j,s in enumerate(c):
            if len(s)==2:
                if j<len(c)-1:p.lineTo(s[1])
            else:p.qCurveTo(*s[1:])
        p.closePath()
    return p.glyph()
def round_glyph(g):
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    from fontTools.misc.roundTools import otRound
    g.coordinates=GlyphCoordinates([(otRound(x),otRound(y)) for x,y in g.coordinates]);return g
def put(f,name,path,adv,uni=None,tol=.18,short=1.2):
    g=round_glyph(glyph(path,tol,short));o=f.getGlyphOrder()
    if name not in o:f.setGlyphOrder(o+[name])
    f['glyf'].glyphs[name]=g;f['glyf'].glyphOrder=f.getGlyphOrder();g.recalcBounds(f['glyf']);f['hmtx'].metrics[name]=(round(adv),g.xMin)
    if uni:
        for t in f['cmap'].tables:
            if t.isUnicode():t.cmap[uni]=name
    if hasattr(f,'_reverseGlyphOrderDict'):del f._reverseGlyphOrderDict
    return g
def dump(cs):
    for c in cs:
        print('  ['+' '.join((f'{s[0][0]:g},{s[0][1]:g}' if len(s)==2 else f'{s[0][0]:g},{s[0][1]:g}~{s[1][0]:g},{s[1][1]:g}') for s in c)+']')
