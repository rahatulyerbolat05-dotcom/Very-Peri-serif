import sys
from build26 import *
from geo import W,hb,nat
K,path=sys.argv[1:3];a,b=nat(K),W(f'{path}/{K}.ttf');C=[chr(c) for c in sorted(a.cm) if c>=32 and c in b.cm];n=bad=0
def shape(w,t):
    q=hb.Buffer();q.add_str(t);q.direction='ltr';q.script='Latn';q.language='en';hb.shape(w.h,q,{});return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
for x in C:
    for y in C:n+=1;bad+=shape(a,x+y)!=shape(b,x+y)
g,h=a.f['glyf'],b.f['glyf'];same=sum(list(g[p].getCoordinates(g)[0])==list(h[p].getCoordinates(h)[0]) and a.f['hmtx'][p]==b.f['hmtx'][p] for p in a.o)
print(K,'пар Instrument Serif',n,'расхождений',bad,'| контур и ширина совпали у',same,'из',len(a.o))
