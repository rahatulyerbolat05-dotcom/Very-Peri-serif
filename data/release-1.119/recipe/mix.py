import sys,itertools,statistics as st,math
import uharfbuzz as hb,numpy as np
from fontTools.ttLib import TTFont
from rhythm import prof
import final
C='АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';N='ABCDEFGHIJKLMNOPRSTUVWXYZ'
def meas(path,cap=120,feat=None):
    f=TTFont(path);t=math.tan(math.radians(-f['post'].italicAngle));gs=f.getGlyphSet();h=hb.Font(hb.Face(hb.Blob.from_file_path(path)));o=f.getGlyphOrder();S={};ys=np.arange(15,500,20)
    def shp(n):
        if n not in S:
            q=final.FlattenPen(gs,6);gs[n].draw(q);g=final.winding_union(q.contours,1);S[n]=(g,prof(g,ys)-(ys*t)[:,None])
        return S[n]
    def m(w,add=0):
        u=hb.Buffer();u.add_str(w);u.guess_segment_properties();hb.shape(h,u,feat or {});i,q=u.glyph_infos,u.glyph_positions
        if len(i)!=2:return None
        na,nb=(o[x.codepoint] for x in i);A,pa=shp(na);B,pb=shp(nb);dx=q[0].x_advance+add;R=pa[:,1];Q=pb[:,0]+dx;a=np.nanmax(R);b=np.nanmin(Q)
        R=np.where(np.isnan(R),a-cap,np.maximum(R,a-cap));Q=np.where(np.isnan(Q),b+cap,np.minimum(Q,b+cap))
        return float((Q-R).mean()),A.distance(final.translate(B,dx,0)),na,nb
    return m
if __name__=='__main__':
    for K in('Regular','Italic'):
        m=meas(f'VeryPeriSerif{sys.argv[1]}-{K}.ttf');n={a+b:m(a+b) for a,b in itertools.product(N,repeat=2)};n={k:v for k,v in n.items() if v}
        v=sorted(x[0] for x in n.values());p=lambda q:v[int(q*len(v))];print(K,'native p2 p10 p50 p90 p98',[round(p(q)) for q in(.02,.1,.5,.9,.98)])
        print('  LATIN loose',[(k,round(x[0]),round(x[1])) for k,x in sorted(n.items(),key=lambda z:-z[1][0])[:14]])
        c={a+b:m(a+b) for a,b in itertools.product(C,repeat=2)};w=sorted(c.items(),key=lambda z:z[1][0]);print('  cyr p2 p50 p98',[round(w[int(q*len(w))][1][0]) for q in(.02,.5,.98)])
        print('  tight',[(k,round(x[0]),round(x[1])) for k,x in w if x[0]<p(.02)][:40]);print('  loose',[(k,round(x[0]),round(x[1])) for k,x in w[::-1] if x[0]>p(.9)][:90])
