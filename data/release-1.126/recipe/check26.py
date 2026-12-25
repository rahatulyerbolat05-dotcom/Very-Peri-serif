import sys
from build26 import *
from geo import W,hb
from space26 import NEW
K,part,parts,path=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
P=load(HERE/'spacing26.json')[K][1];a,b=W(MASTERS/f'{K}.ttf'),W(f'{path}/{K}.ttf');MARK={n for n,c in a.f['GDEF'].table.GlyphClassDef.classDefs.items() if c==3};FLIP={TE:LEGS,LEGS:TE} if K=='Regular' else {}
OWN={*NEW[K],'uni018F'};STEP={n:b.f['hmtx'][n][0]-a.f['hmtx'][FLIP.get(n,n)][0] for n in a.o};assert {n for n,d in STEP.items() if d}==OWN;PLACE={**ANCHORS,**({TE:(SIDE,)*4} if FLIP else {})}
def shape(w,t,fe,la):
    q=hb.Buffer();q.add_str(t);q.guess_segment_properties();q.language=la;hb.shape(w.h,q,fe);return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
def fits(u,v):
    if [q[0] for q in u]!=[q[0] for q in v]:return False
    grow=lambda i:STEP[u[i][0]]+next((P.get((u[i][0],q[0]),0) for q in u[i+1:] if q[0] not in MARK),0)
    for i,((n,w,x,y),(_,w2,x2,y2)) in enumerate(zip(u,v)):
        if n in MARK:
            j=next((j for j in range(i-1,-1,-1) if u[j][0] not in MARK),None)
            if (w2,y2)!=(w,y) or j is not None and x2-x+grow(j) not in PLACE.get(u[j][0],(0,)):return False
        elif (w2,x2,y2)!=(w+grow(i),x,y):return False
    return True
C=[chr(c) for c in sorted(a.cm) if c>=32];n=0;bad={};t='т'
def run(kind,x,y,old,new,la,plan=True):
    global n
    n+=1;u,v=[(FLIP.get(q[0],q[0]),*q[1:]) for q in shape(a,x+y,old,la)],shape(b,x+y,new,la)
    if not(fits(u,v) if plan else u==v):bad.setdefault(kind,[]).append((x+y,u,v))
on={'ss08':True}
for i,x in enumerate(C):
    if i%parts!=part:continue
    for y in C:run('план',x,y,on if FLIP and t in(x,y) else {},{},'ru')
    if FLIP:
        rest=b.cm[ord(x)] not in OWN
        for p,q in((t,x),(x,t)):
            if rest or x==t:
                run('ss08 как т в 1.125',p,q,{},on,'ru',False)
                if not p.isalpha() or 0x400<=ord(p)<0x530:run('болгарский как в 1.125',p,q,{},{},'bg',False)
            run('сербский',p,q,on,{},'sr');run('ss11',p,q,{'ss11':True},{'ss11':True},'ru')
print(K,part,'пар',n,'не по плану',{k:len(v) for k,v in bad.items()},[v[:2] for v in bad.values()])
