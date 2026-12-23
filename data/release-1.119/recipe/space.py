import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.otlLib import builder
from rhythm import go,prof
from assemble import append
import final,numpy as np
RULE={'Regular':[('к','еёоөс','ko',0),('к','ә','ko',0),('к','а','ka',4),('гғ','оөеёс','ro',8),('гғ','аәд','ra',4)],
'Italic':[('к','еёс','ke',0),('к','оөә','ko',0),('ж','еёс','xe',10),('ж','оөә','xo',10),('оөеёаә','ж','ox',30),('иі','ж','ux',24),('қ','аә','ka',8)]}
def shape(path,w,feat):
    f=go.__globals__
def meas(path,feat):
    f=TTFont(path);gs=f.getGlyphSet();h=hb.Font(hb.Face(hb.Blob.from_file_path(path)));o=f.getGlyphOrder();S={};ys=np.arange(20,500,20)
    def shp(n):
        if n not in S:
            q=final.FlattenPen(gs,6);gs[n].draw(q);g=final.winding_union(q.contours,1);S[n]=(g,prof(g,ys))
        return S[n]
    def m(w,add=0):
        u=hb.Buffer();u.add_str(w);u.guess_segment_properties();hb.shape(h,u,feat);i,q=u.glyph_infos,u.glyph_positions
        na,nb=(o[x.codepoint] for x in i);A,pa=shp(na);B,pb=shp(nb);dx=q[0].x_advance+add;R=pa[:,1];Q=pb[:,0]+dx;a=np.nanmax(R);b=np.nanmin(Q)
        R=np.where(np.isnan(R),a-75,np.maximum(R,a-75));Q=np.where(np.isnan(Q),b+75,np.minimum(Q,b+75))
        return float(np.clip(Q-R,0,170).mean()),A.distance(final.translate(B,dx,0)),na,nb
    return m
if __name__=='__main__':
    for K in('Regular','Italic'):
        p=f'VeryPeriSerifT1125-{K}.ttf';P={}
        for feat in([{},{'ss11':True}] if K=='Regular' else[{}]):
            m=meas(p,feat);log=[]
            for L,R,n,slack in RULE[K]:
                t=m(n)[0]
                for a in L:
                    for b in R:
                        w=a+b;g,d,x,y=m(w)
                        if (x,y) in P:continue
                        goal=t-slack if g<t else t+slack
                        if abs(g-t)<=slack+2:continue
                        s=1 if g<t else -1;v=0
                        while abs(v)<34:
                            q=m(w,v+s)
                            if s*(goal-q[0])<0 or(s<0 and q[1]<24):break
                            v+=s
                        if v:P[x,y]=v;log.append(f'{w}{v:+d}')
            print(K,feat,' '.join(log))
        f=TTFont(p);append(f,{k:(builder.buildValue({'XAdvance':v}),None) for k,v in P.items()})
        for r in f['name'].names:
            s=r.toUnicode()
            if '1125' in s or '1.125' in s:r.string=s.replace('1125','1126').replace('1.125','1.126')
        f['head'].fontRevision=1.126;f.save(f'VeryPeriSerifT1126-{K}.ttf')
