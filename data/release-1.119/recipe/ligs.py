import math,sys
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
U,I_,D_=pathops.PathOp.UNION,pathops.PathOp.INTERSECTION,pathops.PathOp.DIFFERENCE
class Kit:
    def __init__(self,font):
        self.f=font;self.gs=font.getGlyphSet();self.cm=font.getBestCmap()
        self.sl=math.tan(math.radians(-font['post'].italicAngle))
    def n(self,c):return self.cm[ord(c)] if len(c)==1 else c
    def adv(self,c):return self.f['hmtx'][self.n(c)][0]
    def g(self,c,dx=0,m=None):
        p=pathops.Path();self.gs[self.n(c)].draw(TransformPen(p.getPen(glyphSet=self.gs),m or(1,0,0,1,dx,0)));p.simplify(fix_winding=True);return p
    def quad(self,*pts):
        p=pathops.Path();q=p.getPen();q.moveTo(pts[0])
        for a in pts[1:]:q.lineTo(a)
        q.closePath();return p
    def box(self,x0,y0,x1,y1):
        s=self.sl;return self.quad((x0+s*y0,y0),(x1+s*y0,y0),(x1+s*y1,y1),(x0+s*y1,y1))
def op(a,b,o):return pathops.op(a,b,o)
def add(*p):
    r=p[0]
    for q in p[1:]:r=op(r,q,U)
    return r
def stems(k,c):
    from shapely.geometry import LineString
    p=op(k.g(c),k.box(-200,170,1500,171),I_);xs=sorted((b.bounds[0],b.bounds[2]) for b in p.contours)
    return [(a-k.sl*170,b-k.sl*170) for a,b in xs]
def shared(k,a,b):
    A,B=stems(k,a),stems(k,b);dx=A[-1][1]-B[0][1]
    return add(k.g(a),k.g(b,dx)),dx+k.adv(b)
def edge(k,c,y0,y1,side):
    p=op(k.g(c),k.box(-400,y0,1600,y1),I_);y=(y0+y1)/2
    xs=[x-k.sl*yy for q in p.contours for x,yy in pts(q)]
    return (min if side=='L' else max)(xs)
def pts(q):
    return [p for _,a in q.segments for p in a if p]
def tplain(k,c,side):
    if c!='Т':return k.g(c)
    s=stems(k,c)[0]
    cut=k.box(s[1]+34,330,s[1]+700,900) if side=='R' else k.box(s[0]-700,330,s[0]-34,900)
    return op(k.g(c),cut,D_)
def bar(k,a,b,gap):
    A=stems(k,a)[-1];tl=edge(k,b,702,712,'L')
    if b in 'УҮҰ':dx=A[1]+gap-tl
    elif b=='Л':dx=edge(k,a,4,16,'R')-45-edge(k,b,4,16,'L')
    else:dx=A[1]+gap-stems(k,b)[0][0]
    pa=tplain(k,a,'R');pb=tplain(k,b,'L')
    m=pathops.Path();pb.draw(TransformPen(m.getPen(),(1,0,0,1,dx,0)))
    x0=A[1]+(24 if a=='Т' else 28)
    x1=dx+(stems(k,b)[0][0]-24 if b=='Т' else tl+30)
    return add(pa,m,k.box(x0,695,x1,720)),dx+k.adv(b)
def ring(k,dx,g):
    o=k.g('О');x0,y0,x1,y1=o.bounds;cx,cy=(x0+x1)/2,(y0+y1)/2;cs=sorted(o.contours,key=lambda c:-(c.bounds[2]-c.bounds[0]))
    def sc(c,d):
        w,h=c.bounds[2]-c.bounds[0],c.bounds[3]-c.bounds[1];a,b=1+2*d/w,1+2*d/h
        ccx,ccy=(c.bounds[0]+c.bounds[2])/2,(c.bounds[1]+c.bounds[3])/2
        p=pathops.Path();c.draw(TransformPen(p.getPen(),(a,0,0,b,ccx*(1-a)+dx,ccy*(1-b))));p.simplify(fix_winding=True);return p
    return op(sc(cs[0],g),sc(cs[1],-g),D_)
def chain(k,over,g=17):
    dx=k.adv('О')-over;A,B=ring(k,0,0),ring(k,dx,0)
    up,dn=k.box(-300,360,2000,900),k.box(-300,-200,2000,360)
    B=op(B,op(ring(k,0,g),up,I_),D_);A=op(A,op(ring(k,dx,g),dn,I_),D_)
    p=pathops.Path()
    for q in(A,B):q.draw(p.getPen())
    return p,dx+k.adv('О')
def feet(k,a,b,over):
    dx=edge(k,a,4,16,'R')-over-edge(k,b,4,16,'L');return add(k.g(a),k.g(b,dx)),dx+k.adv(b)
def ct(k):
    t=tplain(k,'Т','L');s=stems(k,'Т')[0];r=edge(k,'С',560,600,'R');dx=r+112-s[0];m=pathops.Path();t.draw(TransformPen(m.getPen(),(1,0,0,1,dx,0)))
    return add(k.g('С'),m,k.box(r-26,695,dx+s[0]-24,720)),dx+k.adv('Т')
def build(k):
    L={}
    for a in'НИМПЧ':
        for b in'ЕКҚРБВ':
            if a+b not in('ЧР','ЧБ','ЧВ','МБ','МВ','НК','НҚ','ИК','ИҚ','ЧК','ЧҚ','МҚ','МК'):L[a+b]=shared(k,a,b)
    for b in'ЕИНРКҚҢ':L['Т'+b]=bar(k,'Т',b,205)
    for b in'УҰҮ':L['Т'+b]=bar(k,'Т',b,120)
    L['ТЛ']=bar(k,'Т','Л',0)
    L['ТТ']=bar(k,'Т','Т',235)
    L['ОО']=chain(k,300)
    for a,b in('АЛ','ЛА','АА','АН','НА','АК','КА','АМ','МА','АХ','ХА'):L[a+b]=feet(k,a,b,50)
    return L
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.path import Path as P;from matplotlib.patches import PathPatch
    from nodes import *
    K=sys.argv[1];k=Kit(TTFont(f'cand-{K}.ttf'));L=build(k);print(len(L))
    from fontTools.pens.recordingPen import RecordingPen
    fig,ax=plt.subplots(7,10,figsize=(21,14),dpi=80)
    for a in ax.flat:a.axis('off');a.set_xlim(-30,1100);a.set_ylim(-160,760);a.set_aspect('equal')
    for a,(n,(p,w)) in zip(ax.flat,L.items()):
        f=TTGlyphPen(None);p.draw(Cu2QuPen(f,.3));g=f.glyph();k.f['glyf'].glyphs['tmp']=g
        r=RecordingPen();g.draw(r,None);v,c=[],[]
        from fontTools.pens.basePen import decomposeQuadraticSegment as dq
        for o,q in r.value:
            if o=='moveTo':v+=q;c+=[1]
            elif o=='lineTo':v+=q;c+=[2]
            elif o=='qCurveTo':
                for s in dq(q):v+=s;c+=[3,3]
            else:v+=[(0,0)];c+=[79]
        a.add_patch(PathPatch(P(v,c),fc='#111',lw=0))
    fig.tight_layout();fig.savefig(f'ligs{K[0]}.png')
