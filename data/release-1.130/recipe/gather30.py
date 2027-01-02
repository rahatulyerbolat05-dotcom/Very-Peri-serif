import sys,ufoLib2
from build30 import *
def line(c):
    p=list(c);k=next(i for i,q in enumerate(p) if q.type);return ' '.join(f'{int(q.x)},{int(q.y)}'+('' if q.type else '~') for q in p[k:]+p[:k])
def latin(now):
    Z={}
    for k in STYLES:
        u=ufoLib2.Font.open(Path(now)/f'AspapSerif-{k}.ufo');ps=u.lib['public.postscriptNames'];D=u.layers['Display'];Z[k]={ps.get(g.name,g.name):{'base':[line(c) for c in g.contours],'thin':[line(c) for c in D[g.name].contours]} for g in u if g.contours and g.markColor is None};print(k,'родных',len(Z[k]))
    return Z
def curves(was,now):
    Z={}
    for k in STYLES:
        a,b=(ufoLib2.Font.open(Path(r)/f'AspapSerif-{k}.ufo') for r in(was,now));ps=b.lib['public.postscriptNames'];D=b.layers['Display'];G={}
        for n in b.lib['public.glyphOrder']:
            if not b[n].contours or b[n].markColor is None:continue
            assert a[n].width==b[n].width and a[n].anchors==b[n].anchors and not b[n].components;G[ps.get(n,n)]={'base':[line(c) for c in b[n].contours],'thin':[line(c) for c in D[n].contours]}
        Z[k]=G;print(k,'кривых',len(G))
    return Z
if __name__=='__main__':write(DATA/'curves.json',curves(*sys.argv[1:3]),2);write(HERE/'latin30.json',latin(sys.argv[2]),2)
