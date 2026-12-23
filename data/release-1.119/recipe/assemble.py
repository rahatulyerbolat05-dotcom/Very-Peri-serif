import io,sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
import ligs,forms,forms2
VERSION='1.123'
def shaper(font,**extra):
    b=io.BytesIO();font.save(b);f=hb.Font(hb.Face(b.getvalue()))
    def adv(t,kern):
        u=hb.Buffer();u.add_str(t);u.guess_segment_properties();hb.shape(f,u,dict({'kern':kern,'liga':False,'calt':False},**extra));return sum(p.x_advance for p in u.glyph_positions)
    return lambda t:adv(t,True)-adv(t,False)
def assemble(font):
    kern=shaper(font);kit=ligs.Kit(font);L=ligs.build(kit);cm=font.getBestCmap()
    order=font.getGlyphOrder()[:];names={}
    for t,(path,w) in L.items():
        n='_'.join(cm[ord(c)] for c in t);names[t]=n
        p=TTGlyphPen(None);path.draw(Cu2QuPen(p,.3));g=p.glyph();order.append(n)
        font['glyf'].glyphs[n]=g;g.recalcBounds(font['glyf']);font['hmtx'].metrics[n]=(round(w),g.xMin)
    font.setGlyphOrder(order);font['glyf'].glyphOrder=order
    gsub=font['GSUB'].table;feats=[r.Feature for r in gsub.FeatureList.FeatureRecord if r.FeatureTag=='dlig'];idx={i for f in feats for i in f.LookupListIndex};assert len(idx)==1
    look=gsub.LookupList.Lookup[idx.pop()];st=look.SubTable[0];st=getattr(st,'ExtSubTable',st)
    for t,n in names.items():
        l=ot.Ligature();l.Component=[cm[ord(c)] for c in t[1:]];l.CompCount=len(t);l.LigGlyph=n
        st.ligatures.setdefault(cm[ord(t[0])],[]).append(l)
    tags={s.ScriptTag:[gsub.FeatureList.FeatureRecord[i].FeatureTag for i in s.Script.DefaultLangSys.FeatureIndex] for s in gsub.ScriptList.ScriptRecord}
    assert all('dlig' in v for v in tags.values()),tags
    near=[chr(c) for c in cm if chr(c) in 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІабвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі.,:;!?-–—«»()“”"\'„…ABCDEFGHIJKLMNOPQRSTUVWXYZ']
    pairs={};V=lambda v:builder.buildValue({'XAdvance':v})
    for t,n in names.items():
        for x in near:
            v=kern(x+t[0]);w=kern(t[-1]+x)
            if v:pairs[cm[ord(x)],n]=(V(v),None)
            if w:pairs[n,cm[ord(x)]]=(V(w),None)
        for u,m in names.items():
            v=kern(t[-1]+u[0])
            if v:pairs[n,m]=(V(v),None)
    append(font,pairs)
    for n in names.values():font['GDEF'].table.GlyphClassDef.classDefs[n]=2
    return names,len(pairs)
def separate(font,gap=8):
    import itertools
    sys.path.insert(0,'/home/user/type-design-cyrillic/scripts')
    from cyr_geometry import FlattenPen,winding_union
    from shapely import affinity
    kern=shaper(font);cm=font.getBestCmap();gs=font.getGlyphSet();S={}
    U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';C=U+U.lower();fix={}
    for c in C:
        p=FlattenPen(gs,8);gs[cm[ord(c)]].draw(p);S[c]=winding_union(p.contours,1)
    for a,b in itertools.product(C,C):
        if a in U.lower() and b in U:continue
        dx=font['hmtx'][cm[ord(a)]][0]+kern(a+b);m=affinity.translate(S[b],dx,0)
        if S[a].intersection(m).area<=0:continue
        add=1
        while S[a].distance(affinity.translate(m,add,0))<gap:add+=1
        fix[a+b]=add
    if fix:
        append(font,{(cm[ord(t[0])],cm[ord(t[1])]):(builder.buildValue({'XAdvance':v}),None) for t,v in fix.items()})
    return fix
def append(font,pairs):
    lk=builder.buildLookup(builder.buildPairPosGlyphs(pairs,font.getReverseGlyphMap()))
    g=font['GPOS'].table;g.LookupList.Lookup.append(lk);g.LookupList.LookupCount+=1;k=len(g.LookupList.Lookup)-1
    for f in {id(r.Feature):r.Feature for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'}.values():f.LookupListIndex.append(k);f.LookupCount+=1
def upright(font):
    kern=shaper(font,ss07=True,ss08=True);cm=font.getBestCmap();order=font.getGlyphOrder()[:]
    new=forms.make(font);new.update(forms2.make(font));order+=list(new);font.setGlyphOrder(order);font['glyf'].glyphOrder=order
    m={n[:-5]:n for n in new};m.update({'uni0442':'uni0442.ss08'})
    for a in('uni043F.flag','uni043D.flat'):m[a]=m[a.split('.')[0]]
    if 'uni04A3.tail_old' in order:m['uni04A3.tail_old']=m['uni04A3']
    for a in('uni0446','uni0449'):m[a+'.tail_old']=m[a]
    g=font['GSUB'].table;g.LookupList.Lookup.append(builder.buildLookup([builder.buildSingleSubstSubtable(m)]));g.LookupList.LookupCount+=1;k=len(g.LookupList.Lookup)-1
    old=[r for r in g.FeatureList.FeatureRecord if r.FeatureTag=='ss09'][0];i0=g.FeatureList.FeatureRecord.index(old)
    ft=ot.Feature();ft.LookupListIndex=[k];ft.LookupCount=1
    from fontTools.ttLib.tables import otTables
    p=otTables.FeatureParamsStylisticSet();p.Version=0;p.UINameID=font['name'].addMultilingualName({'en':'Upright Cyrillic forms','ru':'Прямые формы'},font,mac=False);ft.FeatureParams=p
    r=ot.FeatureRecord();r.FeatureTag='ss11';r.Feature=ft;at=max(i for i,q in enumerate(g.FeatureList.FeatureRecord) if q.FeatureTag<='ss11')+1
    g.FeatureList.FeatureRecord.insert(at,r);g.FeatureList.FeatureCount+=1
    for s in g.ScriptList.ScriptRecord:
        for l in [s.Script.DefaultLangSys]+[x.LangSys for x in s.Script.LangSysRecord]:
            l.FeatureIndex=sorted([i+(i>=at) for i in l.FeatureIndex]+[at]);l.FeatureCount=len(l.FeatureIndex)
            if l.ReqFeatureIndex!=0xFFFF and l.ReqFeatureIndex>=at:l.ReqFeatureIndex+=1
    inv={c:m[cm[ord(c)]] for c in 'пидтцшщнңйлчъыьвкқюя'}
    U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';C=U+U.lower()+'.,:;!?-–—«»()“”„…';P={};V=lambda v:(builder.buildValue({'XAdvance':v}),None)
    proxy=lambda c:'н' if c in 'пицшщңй' else c
    for c,n in inv.items():
        if c=='т':continue
        for x in C:
            v=kern(x+proxy(c));w=kern(('н' if c in 'чяы' else proxy(c))+x)
            q=[cm[ord(x)]]+([inv[x]] if x in inv else [])
            for y in q:
                if v:P[y,n]=V(v)
                if w:P[n,y]=V(w)
    append(font,P)
    for n in new:font['GDEF'].table.GlyphClassDef.classDefs[n]=1
    clear(font,m)
    return m
def clear(font,m,gap=10):
    sys.path.insert(0,'/home/user/type-design-cyrillic/scripts')
    from cyr_geometry import FlattenPen,winding_union
    from shapely import affinity
    b=io.BytesIO();font.save(b);h=hb.Font(hb.Face(b.getvalue()));gs=font.getGlyphSet();o=font.getGlyphOrder();S={};P={}
    U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';L=U.lower();T=set(m.values())
    def shp(n):
        if n not in S:
            p=FlattenPen(gs,8);gs[n].draw(p);S[n]=winding_union(p.contours,1)
        return S[n]
    for x in U+L:
        for y in L:
            u=hb.Buffer();u.add_str(x+y);u.guess_segment_properties();hb.shape(h,u,{'ss11':True});g=[o[i.codepoint] for i in u.glyph_infos]
            if len(g)!=2 or not T&set(g):continue
            q=affinity.translate(shp(g[1]),u.glyph_positions[0].x_advance,0);a=0;need=3.5 if x in 'ГҒТУҰҮ' else 10 if x in U else gap
            while shp(g[0]).distance(affinity.translate(q,a,0))<need and a<80:a+=1
            if a:P[g[0],g[1]]=(builder.buildValue({'XAdvance':a}),None)
    print('ss11 cleared',len(P),sorted(((v[0].XAdvance,)+k for k,v in P.items()),reverse=True)[:25])
    t='uni0442.ss08'
    for q in((t,'space'),('space',t)):P[q]=(builder.buildValue({'XAdvance':20}),None)
    append(font,P)
def rename(font,family):
    for r in font['name'].names:
        s=r.toUnicode()
        if r.nameID in(1,3,4,16):r.string=s.replace('Very Peri Serif',family).replace('VeryPeriSerif',family.replace(' ',''))
        if r.nameID==6:r.string=s.replace('VeryPeriSerif',family.replace(' ',''))
        if r.nameID==5:r.string='Version '+VERSION
    font['head'].fontRevision=float(VERSION)
if __name__=='__main__':
    for K in('Regular','Italic'):
        f=TTFont(f'cand-{K}.ttf');up=upright(f) if K=='Regular' else forms2.ef(f,None);sep=separate(f);print(K,'separated',sep);names,n=assemble(f);f['OS/2'].recalcAvgCharWidth(f);rename(f,'Very Peri Serif T1123');o=f'VeryPeriSerifT1123-{K}.ttf';f.save(o);print(o,len(names),n)
