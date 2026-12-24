import json,sys
import uharfbuzz as hb
from geo import *
K=sys.argv[1];a,b=old(K),new(K);P={(l,r):d for l,r,d in json.load(open('delta22.json'))[K]}
ch=[chr(c) for c in sorted(a.cm) if c>=32];n=0;bad=[];hit=set()
def sh(w,t,s,fe,la=None):
    q=hb.Buffer();q.add_str(t);q.direction='ltr';q.script=s;q.language=la or('kk' if s=='Cyrl' else 'en');hb.shape(w.h,q,fe);return [(w.o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(q.glyph_infos,q.glyph_positions)]
L=sorted({c for c in ch if a.cm[ord(c)] in {l for l,_ in P}});R=sorted({c for c in ch if a.cm[ord(c)].split('.')[0] in {r.split('.')[0] for _,r in P}})
def cmp(t,s,fe,la=None):
    global n
    n+=1;x,y=sh(a,t,s,fe,la),sh(b,t,s,fe,la);want=[(g[0],g[1]+(P.get((g[0],x[i+1][0]),0) if i+1<len(x) else 0),g[2],g[3]) for i,g in enumerate(x)]
    if y!=want:bad.append((t,s,fe,x,y))
    for i in range(len(x)-1):
        if (x[i][0],x[i+1][0]) in P:hit.add((x[i][0],x[i+1][0]))
for s in('Cyrl','Latn'):
    for l in L:
        for c in ch:cmp(l+c,s,{})
    for r in R:
        for c in ch:cmp(c+r,s,{})
tags=sorted({r.FeatureTag for r in a.f['GSUB'].table.FeatureList.FeatureRecord}-{'ccmp','locl','aalt','calt','liga','rlig'})
for fe,la in[({x:True},None) for x in tags]+[({},'sr'),({},'mk'),({'ss01':True},'sr'),({'ss07':True,'ss08':True,'ss11':True},None)]:
    for l in L:
        for c in ch:cmp(l+c,'Cyrl',fe,la)
low3='абвгдежзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі'
for l in 'УГҒ':
    for c in 'кқлт':
        for d in low3:
            for fe in({},{'ss11':True},{'ss09':True}):cmp(l+c+d,'Cyrl',fe)
low=min((b.pair(x)['dist'],x) for x in [u+v for u in L for v in ch if v.isprintable() and not v.isspace()] if len(b.run(x))==2 and not b.shp(b.run(x)[0][0]).is_empty and not b.shp(b.run(x)[1][0]).is_empty and (b.run(x)[0][0],b.run(x)[1][0]) in P)
print(K,'сверено строк',n,'не по плану',len(bad),bad[:2],'задействовано пар',len(hit),'из',len(P),'наименьшее расстояние в изменённых',low)
