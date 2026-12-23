import sys,itertools,statistics as st
import final
import numpy as np
from fontTools.ttLib import TTFont
import uharfbuzz as hb
U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';L=U.lower()
from shapely.geometry import LineString
def prof(g,ys):
    a=[]
    for y in ys:
        i=g.intersection(LineString([(-900,y),(2500,y)]))
        a.append((i.bounds[0],i.bounds[2]) if not i.is_empty else (np.nan,np.nan))
    return np.array(a)
def go(p,band):
    f=TTFont(p);gs=f.getGlyphSet();h=hb.Font(hb.Face(hb.Blob.from_file_path(p)));o=f.getGlyphOrder();S={}
    ys=np.arange(band[0],band[1],20)
    def shp(n):
        if n not in S:
            q=final.FlattenPen(gs,6);gs[n].draw(q);g=final.winding_union(q.contours,1);S[n]=(g,prof(g,ys))
        return S[n]
    r={}
    def pair(w):
        u=hb.Buffer();u.add_str(w);u.guess_segment_properties();hb.shape(h,u);i,q=u.glyph_infos,u.glyph_positions
        A,pa=shp(o[i[0].codepoint]);B,pb=shp(o[i[1].codepoint]);dx=q[0].x_advance
        R=pa[:,1];Q=pb[:,0]+dx;m=np.nanmax(R);n=np.nanmin(Q)
        cap=75;R2=np.where(np.isnan(R),m-cap,np.maximum(R,m-cap));Q2=np.where(np.isnan(Q),n+cap,np.minimum(Q,n+cap))
        gap=np.clip(Q2-R2,0,170);return float(gap.mean()),A.distance(final.translate(B,dx,0))
    return pair
if __name__=='__main__':
    import re
    T=open('real.txt').read();from collections import Counter
    c=Counter(m for w in re.findall('[а-яёәғқңөұүһі]+',T.lower()) for m in(w[i:i+2] for i in range(len(w)-1)))
    for K in('Regular','Italic'):
        P=go(f'VeryPeriSerifT1129-{K}.ttf',(20,500));d={k:P(k) for k in c};lat=[P(a+b)[0] for a,b in itertools.product('nohuaei',repeat=2)]
        v=[x[0] for k,x in d.items() for _ in range(c[k])];m=st.median(v);s=st.pstdev(v);print(K,'latin',round(st.median(lat),1),'cyr',round(m,1),'sd',round(s,1))
        z=sorted((round(x[0]-m),k,round(x[1]),c[k]) for k,x in d.items());print(' tight',z[:22]);print(' loose',z[-26:])
        PC=go(f'VeryPeriSerifT1129-{K}.ttf',(20,700));w=[(a+b,PC(a+b)) for a,b in itertools.product(U,repeat=2)];mm=st.median(x[0] for _,x in w)
        z=sorted((round(x[0]-mm),k,round(x[1])) for k,x in w);print(' CAPS tight',z[:16]);print(' CAPS loose',z[-16:])
