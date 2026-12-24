import sys
import uharfbuzz as hb
from geo import *
K=sys.argv[1];a,b=nat(K),new(K)
ch=[chr(c) for c in sorted(a.cm) if c>=32 and c in b.cm]
def sh(w,t):
    q=hb.Buffer();q.add_str(t);q.direction='ltr';q.script='Latn';q.language='en';hb.shape(w.h,q,{});return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
n=bad=0;ex=[]
for l in ch:
    for r in ch:
        n+=1;x,y=sh(a,l+r),sh(b,l+r)
        if x!=y:
            bad+=1
            if len(ex)<4:ex.append((l+r,x,y))
g,h=a.f['glyf'],b.f['glyf'];same=0;dif=[]
for c in ch:
    p,q=a.cm[ord(c)],b.cm[ord(c)];u,v=g[p].getCoordinates(g),h[q].getCoordinates(h)
    if list(u[0])==list(v[0]) and a.f['hmtx'][p]==b.f['hmtx'][q]:same+=1
    else:dif.append(c)
print(K,'пар родных знаков сверено с Instrument Serif',n,'расхождений',bad,ex,'| контур и ширина совпали у',same,'из',len(ch),'не совпали',''.join(dif))
