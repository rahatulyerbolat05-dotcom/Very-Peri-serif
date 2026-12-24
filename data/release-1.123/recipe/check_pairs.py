import sys
from itertools import product
from build23 import *
K,part,parts=sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0,int(sys.argv[3]) if len(sys.argv)>3 else 1
a,b=old(K),new(K);PP,BB=plans();P,B=PP[K],set(BB[K]);shared=common(a)|(set(CLONES) if K=='Italic' else set());n=len(a.o);assert b.o[:n]==a.o
twins={b.o[n+i]:s for i,s in enumerate([a.cm[ord(c)] for c in TUCK])};T={v:k for k,v in twins.items()};ix={g:i for i,g in enumerate(b.o)}
if part==0:
    A,C=kerning(a.f,'cyrl'),kerning(b.f,'cyrl');AL,CL=kerning(a.f,'latn'),kerning(b.f,'latn')
    D,E=C[:n,:n]-A,CL[:n,:n]-AL;pick=lambda M:{(a.o[i],a.o[j]):int(M[i,j]) for i,j in zip(*np.nonzero(M))}
    print(K,'кернинг кириллицы по плану',pick(D)==P,len(P),'| латиница',pick(E)=={k:v for k,v in P.items() if not(k[0] in shared and k[1] in shared)})
    print('  короткие формы с кернингом исходных',all((C[ix[t]]==C[ix[s]]).all() and (C[:,ix[t]]==C[:,ix[s]]).all() for t,s in twins.items()))
    g,h=a.f['glyf'],b.f['glyf'];print('  контур, ширина или хинты изменены у',[x for x in a.o if a.f['hmtx'][x]!=b.f['hmtx'][x] or g[x].compile(g)!=h[x].compile(h)])
    print('  таблицы изменены',[t for t in a.f.keys() if t not in('GlyphOrder','head') and a.f.getTableData(t)!=b.f.getTableData(t)],'состав знаков прежний',a.cm==b.cm)
def sh(w,t,lang,fe):
    q=hb.Buffer();q.add_str(t);q.direction='ltr';q.script='Cyrl';q.language=lang;hb.shape(w.h,q,fe);return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
MARK={x for x,c in a.f['GDEF'].table.GlyphClassDef.classDefs.items() if c==3}
def want(x):
    o=[list(q) for q in x]
    for i,q in enumerate(x):
        if q[0] in MARK:continue
        p=next((x[j][0] for j in range(i-1,-1,-1) if x[j][0] not in MARK),None)
        if p in B and q[0] in T:o[i][0]=T[q[0]]
        j=next((j for j in range(i+1,len(x)) if x[j][0] not in MARK),None)
        if j is None:continue
        k=P.get((q[0],x[j][0]),0);o[i][1]+=k
        for m in range(i+1,j):o[m][2]-=k
    return [tuple(q) for q in o]
ch=[chr(c) for c in sorted(a.cm) if c>=32]
L=[c for c in ch if a.cm[ord(c)] in {x for x,_ in P} or a.cm[ord(c)] in B or c in 'ДжЖдкңқщцҷҳҗ'];R=[c for c in ch if a.cm[ord(c)] in {y for _,y in P} or c in TUCK]
tests=[(x+y,'kk',{}) for x in L for y in ch]+[(x+y,'ru',{}) for x in ch for y in R]
for fe,la in[({'ss07':True},'ru'),({'ss08':True},'ru'),({'ss09':True},'kk'),({'ss11':True},'kk'),({'ss09':True,'ss11':True},'kk'),({'ss01':True},'ru'),({},'sr'),({},'mk'),({'ss01':True},'sr')]:
    tests+=[(x+y,la,fe) for x in 'қңщцҷҳҗҚҢЩЦҶҲҖДдкзәоТ' if ord(x) in a.cm for y in 'уўӯӱӳүұаоднҚ' if ord(y) in a.cm]
tests+=[(x+m+y,la,{}) for x in 'қңщцҚДәоан' for m in '\u0301\u0300' for y in 'уўоа' for la in('ru','kk')]
bad=[];tests=tests[part::parts]
for t,la,fe in tests:
    x,y=sh(a,t,la,fe),sh(b,t,la,fe)
    if y!=want(x):bad.append((t,la,fe,x,y))
print(K,'строк',len(tests),'не по плану',len(bad),bad[:3])
