import sys
from build24 import *
part,parts=int(sys.argv[1]) if len(sys.argv)>1 else 0,int(sys.argv[2]) if len(sys.argv)>2 else 1
a,b=old('Regular'),new('Regular');P=plan(a,{n:b.shp(n) for n in GHES});n=len(a.o);assert b.o==a.o+list(FLAT.values());ix={g:i for i,g in enumerate(b.o)};back={v:k for k,v in FLAT.items()}
if part==0:
    for script in('latn','cyrl'):
        A,C=kerning(a.f,script),kerning(b.f,script);D=C[:n,:n]-A;print('кернинг',script,'по плану',{(a.o[i],a.o[j]):int(D[i,j]) for i,j in zip(*np.nonzero(D))}==P,len(P))
        src=[ix[back.get(g,g)] for g in b.o];E=A[np.ix_(src,src)];rows=[ix[v] for v in back];print('  прямые формы с прежним кернингом',all((C[i,j]==E[i,j]) or (b.o[j] in back)==False and P.get((back[b.o[i]],b.o[j]))is not None for i in rows for j in range(len(b.o))),all(C[j,i]==E[j,i] for i in rows for j in range(len(b.o))))
    g,h=a.f['glyf'],b.f['glyf'];changed=[x for x in a.o if a.f['hmtx'][x]!=b.f['hmtx'][x] or g[x].compile(g)!=h[x].compile(h)]
    print('контур, ширина или хинты изменены у',changed,sorted(changed)==sorted([*PATCH,'uni0453']));print('прямые формы равны рисунку прошлого выпуска',all(list(h[v].getCoordinates(h)[0])==list(g[k].getCoordinates(g)[0]) and a.f['hmtx'][k]==b.f['hmtx'][v] for k,v in FLAT.items()));print('состав знаков прежний',a.cm==b.cm)
def sh(w,t,lang,fe):
    q=hb.Buffer();q.add_str(t);q.direction='ltr';q.script='Cyrl';q.language=lang;hb.shape(w.h,q,fe);return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
MARK={x for x,c in a.f['GDEF'].table.GlyphClassDef.classDefs.items() if c==3}
def want(x,flat):
    o=[list(q) for q in x]
    for i,q in enumerate(x):
        if q[0] in MARK:continue
        if q[0] in FLAT and flat:o[i][0]=FLAT[q[0]]
        elif q[0] in SHIFT:o[i][1]+=SHIFT[q[0]]
        j=next((j for j in range(i+1,len(x)) if x[j][0] not in MARK),None)
        if j is None:continue
        k=0 if flat and x[j][0] in FLAT else P.get((q[0],x[j][0]),0);o[i][1]+=k
        for m in range(i+1,j):o[m][2]-=k
    return [tuple(q) for q in o]
ch=[chr(c) for c in sorted(a.cm) if c>=32];tests=[(x+y,'ru',{}) for x in ch for y in ch]
low='абвгдежзийклмнопрстуфхцчшщъыьэюяғқңөұүһіәґҕѓќҝӑҙӟӯўҷҳ';up='ГҒҐЃҔАОКҚТУҮҰРПН«(“'
for fe,la in(({},'kk'),({},'sr'),({},'mk'),({},'bg'),({'ss11':True},'ru'),({'ss11':True},'kk'),({'ss09':True},'kk'),({'ss10':True},'kk'),({'ss07':True},'ru'),({'ss08':True},'ru'),({'ss01':True},'ru'),({'calt':False},'kk'),({'dlig':True},'kk'),({'ss11':True},'sr')):
    tests+=[(x+y,la,fe) for x in low+up for y in low]
tests+=[(x+m+y,la,{}) for x in low+'ГҒ' for m in '\u0301\u0300\u0308' for y in 'гғкқвзаоу' for la in('ru','kk')]
tests=tests[part::parts];bad=[]
for t,la,fe in tests:
    x,y=sh(a,t,la,fe),sh(b,t,la,fe)
    if y!=want(x,fe.get('ss11',False) or la in('sr','mk')):bad.append((t,la,fe,x,y))
print('строк',len(tests),'не по плану',len(bad),bad[:3])
