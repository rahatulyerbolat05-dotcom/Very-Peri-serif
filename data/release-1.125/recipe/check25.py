import sys,json
sys.path.insert(0,'.')
from geo import *
from store import load
K=sys.argv[1];part=int(sys.argv[2]);parts=int(sys.argv[3]);path=sys.argv[4]
SH,P=load(Path(__file__).with_name('spacing25.json'))[K]
a=old(K);b=W(f'{path}/{K}.ttf');MARK={x for x,c in a.f['GDEF'].table.GlyphClassDef.classDefs.items() if c==3}
def sh(w,t,fe={},la=None):
    q=hb.Buffer();q.add_str(t);q.guess_segment_properties()
    if la:q.language=la
    hb.shape(w.h,q,fe);return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
def want(x):
    o=[list(q) for q in x]
    for i,q in enumerate(x):
        if q[0] in MARK:continue
        d=SH.get(q[0],0);j=next((j for j in range(i+1,len(x)) if x[j][0] not in MARK),None);k=P.get((q[0],x[j][0]),0) if j is not None else 0;o[i][1]+=d+k
        for m in range(i+1,j if j is not None else len(x)):o[m][2]-=k
    return [tuple(q) for q in o]
ch=[chr(c) for c in sorted(a.cm) if c>=32];n=bad=0;ex=[]
for i,x in enumerate(ch):
    if i%parts!=part:continue
    for y in ch:
        n+=1;u,v=sh(a,x+y),sh(b,x+y)
        if v!=want(u):
            bad+=1
            if len(ex)<6:ex.append((x+y,u,v,want(u)))
print(K,part,'пар',n,'не по плану',bad,ex[:4])
