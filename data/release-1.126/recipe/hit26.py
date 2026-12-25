import sys
from build26 import *
from space26 import *
K,path=sys.argv[1:3];O,N=Rows(K,str(MASTERS/f'{K}.ttf')),Rows(K,f'{path}/{K}.ttf');FLIP={TE:LEGS,LEGS:TE} if K=='Regular' else {};marks={n for n,c in N.s.font['GDEF'].table.GlyphClassDef.classDefs.items() if c==3};ink=[n for n in N.s.order if n not in marks and n!='.notdef' and N.adv[n]>0 and N.s.edge(n).length>0];own=[*NEW[K],'uni018F'];r=[];n=0
for a,b in sorted({(x,y) for x in own for y in ink}|{(x,y) for x in ink for y in own}):
    n+=1;g=N.gap(a,b,N.at(a,b))
    if g<7:
        p,q=FLIP.get(a,a),FLIP.get(b,b);o=O.gap(p,q,O.at(p,q))
        if g<o-.4:r.append((round(g,1),round(o,1),a,b))
print(K,'проверено пар',n,'ближе 7 единиц и теснее, чем в 1.125:',len(r),r[:20])
