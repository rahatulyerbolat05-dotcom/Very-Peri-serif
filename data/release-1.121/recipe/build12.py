import sys;sys.path.insert(0,'trial-12')
import json,os
from feat import *
from build_r import letters_r
from build_i import letters_i
from beser import BESRB
from yi_try import yi
O='trial-12/'
V='T1133';NUM='1.133'
SIDES={'Є':('С','С'),'Ґ':('Г','Г'),'Ћ':('Һ','Һ'),'Ђ':('Һ','Һ'),'Љ':('Л','Ь'),'Њ':('Н','Ь'),'Џ':('П','П'),'Җ':('Ж','Қ'),'Ҳ':('Х','Х'),'Ҷ':('Ч','Ң'),'Ҡ':('Ъ','К'),'Ҥ':('Н','Г'),'Ҕ':('Г','Һ'),'Ҝ':('К','К'),'Ҹ':('Ч','Ч'),'Ҙ':('З','З'),'Ҫ':('С','С'),
'є':('с','с'),'ґ':('г','г'),'ћ':('һ','һ'),'ђ':('һ','һ'),'љ':('л','ь'),'њ':('н','ь'),'џ':('и','и'),'җ':('ж','қ'),'ҳ':('х','х'),'ҷ':('ч','ч'),'ҡ':('ъ','к'),'ҥ':('н','г'),'ҕ':('г','һ'),'ҝ':('к','к'),'ҹ':('ч','ч'),'ҙ':('з','з'),'ҫ':('с','с'),
'Ј':(None,'І'),'ј':(None,'і'),'Ӏ':('І','І'),'ӏ':('І','І'),'Ӕ':('А','Е'),'ӕ':('а','е')}
COMP=[(0x403,'Г','acutecomb'),(0x453,'г','acutecomb'),(0x40C,'К','acutecomb'),(0x45C,'к','acutecomb'),(0x400,'Е','gravecomb'),(0x450,'е','gravecomb'),(0x407,'І','uni0308'),(0x457,'і','uni0308'),(0x40E,'У','uni0306'),(0x45E,'у','uni0306')]
for a,m in(('ӢИ ӣи ӮУ ӯу','uni0304'),('ӜЖ ӝж ӞЗ ӟз ӤИ ӥи ӦО ӧо ӰУ ӱу ӴЧ ӵч','uni0308'),('ӲУ ӳу','uni030B'),('ӐА ӑа ӖЕ ӗе','uni0306')):
    for p in a.split():COMP.append((ord(p[0]),p[1],m))
CYR=set(range(0x400,0x530))|set(range(0x20,0x41))|set(range(0x5B,0x61))|set(range(0x7B,0x7F))|set(range(0xA0,0xC0))|set(range(0x2010,0x2040))|{0x20B4,0x20B8,0x20BD,0x2116}
def schwa(f):
    cm=f.getBestCmap()
    for a,b in((0x18F,0x4D8),(0x259,0x4D9)):compo(f,cm[a],[(cm[b],0,0)],f['hmtx'][cm[b]][0]);ov=f['glyf'][cm[a]]
def sources(f,it,old,case):
    cm=f.getBestCmap();g=lambda c:cm[ord(c)];F={};Sx={};new=[n for n in f.getGlyphOrder() if n not in old]
    for c,(l,r) in SIDES.items():
        n=g(c)
        if r:F[n]=g(r)
        if l:Sx[n]=g(l)
    for u,b,_ in COMP:F[cm[u]]=Sx[cm[u]]=g(b)
    if not it:
        for n in new:
            if n.endswith('.ss11'):
                b=n[:-5];m={'uni0459':('uni043B','uni044C'),'uni045A':('uni043D','uni044C'),'uni045F':('uni0438','uni0438'),'uni04B7':('uni0447','uni0447'),'uni04A1':('uni044A','uni043A'),'uni04A5':('uni043D',None),'uni049D':('uni043A','uni043A'),'uni04B9':('uni0447','uni0447'),'uni045C':('uni043A','uni043A'),'uni04E3':('uni0438','uni0438'),'uni04E5':('uni0438','uni0438'),'uni04F5':('uni0447','uni0447')}[b]
                Sx[n]=m[0]+'.ss11';F[n]=m[1]+'.ss11' if m[1] else 'uni0433'
            elif n.endswith('.ss01'):F[n]=Sx[n]={'uni0450':'uni0435','uni04D1':'uni0430','uni04D7':'uni0435','uni04AB':'uni0441'}[n[:-5]]+'.ss01'
    else:F['uni04D7.ss01']=Sx['uni04D7.ss01']='uni0435.ss01';F['uni0453.locl']=Sx['uni0453.locl']='imacron'
    for b,n in case.items():F[n]=Sx[n]=b
    F['uni0431.srb']=Sx['uni0431.srb']='uni0431'
    F[cm[0x18F]]=Sx[cm[0x18F]]=g('Ә');F[cm[0x259]]=Sx[cm[0x259]]=g('ә');return F,Sx
def kerning(f,it,old,F,Sx):
    cm=f.getBestCmap();new=[n for n in f.getGlyphOrder() if n not in old]
    order=f.getReverseGlyphMap();ok=set(new)|{n for n in f.getGlyphOrder() if n.startswith('uni04')}
    lat={n for n in F.keys()|Sx.keys() if n in old};names=set(f.getGlyphOrder());bad=[(d,s) for q in(F,Sx) for d,s in q.items() if d not in names or s not in names];assert not bad,bad
    G=f['GPOS'].table;K=sorted({i for r in G.FeatureList.FeatureRecord if r.FeatureTag=='kern' for i in r.Feature.LookupListIndex});n=0
    F={d:s for d,s in F.items() if d!=s};Sx={d:s for d,s in Sx.items() if d!=s}
    for i in K:
        for st in G.LookupList.Lookup[i].SubTable:
            st=ext(st)
            if st.Format==1:
                P={a:{r.SecondGlyph:(r.Value1,r.Value2) for r in q.PairValueRecord} for a,q in zip(st.Coverage.glyphs,st.PairSet)};base={k:dict(v) for k,v in P.items()}
                for d,s in F.items():
                    if s in base:
                        t=P.setdefault(d,{})
                        for h,v in base[s].items():
                            if h not in t and (d not in lat or h in ok):t[h]=v;n+=1
                for a,q in P.items():
                    for d,s in Sx.items():
                        if s in q and d not in q and (d not in lat or a in ok):q[d]=q[s];n+=1
                P={k:v for k,v in P.items() if v};st.Coverage.glyphs=sorted(P,key=order.get);st.PairSet=[]
                for a in st.Coverage.glyphs:
                    ps=ot.PairSet();ps.PairValueRecord=[]
                    for h in sorted(P[a],key=order.get):
                        r=ot.PairValueRecord();r.SecondGlyph=h;r.Value1,r.Value2=P[a][h];ps.PairValueRecord.append(r)
                    ps.PairValueCount=len(ps.PairValueRecord);st.PairSet.append(ps)
                st.PairSetCount=len(st.PairSet)
            else:
                c1,c2=st.ClassDef1.classDefs,st.ClassDef2.classDefs;cov=set(st.Coverage.glyphs)
                for d,s in F.items():
                    if s in cov and d not in cov:
                        cov.add(d)
                        if s in c1:c1[d]=c1[s]
                for d,s in Sx.items():
                    if s in c2 and d not in c2:c2[d]=c2[s]
                st.Coverage.glyphs=sorted(cov,key=order.get)
    return n
def bases(f,it,old):
    cm=f.getBestCmap();g=lambda c:cm[ord(c)];B=anchors(f)[1];U=marksup(f);N={};box=lambda n:f['glyf'][n]
    if not it:
        fix={'uni0423':(None,720),'uni0431':(None,742),'uni04BB':(None,740),'uni0444':(None,740)}
        fix.update({n:(None,510) for n in B if n.startswith(('uni043A','uni049B'))})
        for n,(x,y) in fix.items():N[n]=[(B[n][0][0],y)]+B[n][1:]
    N['uni0431.srb']=[(270,745) if it else (200,745)]+list((N.get('uni0431') or B['uni0431'])[1:])
    B={**B,**N};new={n for n in f.getGlyphOrder() if n not in old};marked_={cm[u]:(g(b),m) for u,b,m in COMP}
    for c,(l,r) in SIDES.items():
        n=g(c)
        if n in new and (l or r) and g(l or r) in B:N[n]=B[g(l or r)]
    for n,(b,m) in marked_.items():
        if n in new:
            b={'uni0456':'uni0456.dotless','i':'dotlessi'}.get(b,b)
            a=B[b];dx,dy=U[m];y=510 if a[0][1]<600 else 720;N[n]=[(a[0][0]+dx,y+dy)]+a[1:]
    for u in(0x498,0x499,0x4AA,0x4AB):
        n=cm[u]
        if n in new:
            c=f['glyf'][n].components[1];N[n]=[N[n][0],N[n][1],(c.x+ext(f['GPOS'].table.LookupList.Lookup[1].SubTable[0]).MarkArray.MarkRecord[ext(f['GPOS'].table.LookupList.Lookup[1].SubTable[0]).MarkCoverage.glyphs.index('uni0327')].MarkAnchor.XCoordinate,-215),None]
    if not it:
        for n in f.getGlyphOrder():
            if n.endswith('.ss11'):
                b=n[:-5];s=N.get(b) or B.get(b)
                if s:d=(box(n).xMin+box(n).xMax-box(b).xMin-box(b).xMax)/2;N[n]=[(p[0]+d,p[1]) if p else None for p in s]
        for n in('uni0450.ss01','uni04D1.ss01','uni04D7.ss01','uni04AB.ss01'):
            b={'uni0450':'uni0435','uni04D1':'uni0430','uni04D7':'uni0435','uni04AB':'uni0441'}[n[:-5]]+'.ss01';a=B[b];m={'uni0450':'gravecomb','uni04D1':'uni0306','uni04D7':'uni0306'}.get(n[:-5]);dy=U[m][1] if m else 0;N[n]=[(a[0][0],a[0][1]+dy)]+a[1:]
    else:
        a=B['uni0435.ss01'];N['uni04D7.ss01']=[(a[0][0]+U['uni0306'][0],730)]+a[1:];a=B['imacron'];N['uni0453.locl']=[(a[0][0]+U['acutecomb'][0],a[0][1]+U['acutecomb'][1])]+a[1:]
    setbases(f,N);return N
def extras(f,it):
    k=KU(f) if it else Kit(f);r=BESRB(k,it);put(f,'uni0431.srb',slant(k,r[0]) if it else r[0],r[1]);cm=f.getBestCmap()
    q=KU(TTFont(SRC%'Italic'));c=C(q,'f');t=run(c,(20,550),(86.2,610));put(f,'florin',slant(q,[sh(loop(run(c,(20.3,445),(86,472)),fmap(t,lambda x,y:(106-x,543-y))),118)]),398,0x192)
    for t in f['cmap'].tables:
        if t.isUnicode():t.cmap[0x162]=cm[0x21A];t.cmap[0x163]=cm[0x21B]
def contexts(f,it,old,Sx):
    if it:return
    L=f['GSUB'].table.LookupList.Lookup;up=ext(L[35].SubTable[0]).mapping;order=f.getReverseGlyphMap();new=[n for n in f.getGlyphOrder() if n not in old and '.' not in n]
    for i in(27,29):
        m=ext(L[i].SubTable[0]).mapping
        for a,b in list(m.items()):
            if up.get(a) and up.get(b) and up[a]!=up[b]:m[up[a]]=up[b]
    for i,j in((26,27),(28,29)):
        m=ext(L[j].SubTable[0]).mapping
        for st in L[i].SubTable:
            st=ext(st)
            for c in st.InputCoverage:c.glyphs=sorted(set(c.glyphs)|{up[n] for n in c.glyphs if up.get(n) in m},key=order.get)
            for c in st.LookAheadCoverage:
                q=set(c.glyphs)|{n for n in new if Sx.get(n) in c.glyphs}|({'uni0408','uni0458'} if 'uni0456' in c.glyphs else set());c.glyphs=sorted(q|{up[n] for n in q if n in up},key=order.get)
def flatten(f,old):
    from fontTools.ttLib.tables._g_l_y_f import GlyphComponent
    g=f['glyf'];n=0
    def parts(name,dx,dy):
        q=g[name]
        if not q.isComposite():return [(name,dx,dy)]
        return [r for c in q.components for r in parts(c.glyphName,dx+c.x,dy+c.y)]
    for name in f.getGlyphOrder():
        q=g[name]
        if name in old or not q.isComposite() or not any(g[c.glyphName].isComposite() for c in q.components):continue
        new=[]
        for i,(m,x,y) in enumerate(parts(name,0,0)):
            c=GlyphComponent();c.glyphName=m;c.x,c.y=x,y;c.flags=(0x204 if i==0 and f['hmtx'][m][0]==f['hmtx'][name][0] and x==0 else 4);new.append(c)
        q.components=new;q.recalcBounds(g);f['hmtx'].metrics[name]=(f['hmtx'][name][0],q.xMin);n+=1
    return n
def orient(f):
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g=f['glyf'];n=[]
    for name in f.getGlyphOrder():
        q=g[name]
        if q.isComposite() or q.numberOfContours<=0:continue
        s=0;P=[]
        for e in q.endPtsOfContours:P.append(list(range(s,e+1)));s=e+1
        A=[sum(q.coordinates[a][0]*q.coordinates[b][1]-q.coordinates[b][0]*q.coordinates[a][1] for a,b in zip(c,c[1:]+c[:1])) for c in P]
        if max(A,key=abs)<=0:continue
        o=[i for c in P for i in [c[0]]+c[:0:-1]];q.coordinates=GlyphCoordinates([q.coordinates[i] for i in o]);fl=[q.flags[i] for i in o];q.flags[:]=type(q.flags)(q.flags.typecode,fl) if hasattr(q.flags,'typecode') else bytearray(fl);n.append(name)
    return n
def meta(f):
    o=f['OS/2'];r1=o.ulCodePageRange1;cm=set(f.getBestCmap())
    for bit,cp in((0,'cp1252'),(1,'cp1250'),(2,'cp1251'),(3,'cp1253'),(4,'cp1254'),(7,'cp1257'),(8,'cp1258')):
        miss=[]
        for b in range(32,256):
            try:u=ord(bytes([b]).decode(cp))
            except Exception:continue
            if u not in cm and u not in(0x7F,0xAD) and u>31:miss.append(chr(u))
        print(cp,'bit',bit,'was',bool(r1>>bit&1),'missing',''.join(miss)[:60])
        if not miss and not r1>>bit&1:o.ulCodePageRange1|=1<<bit
    a=[getattr(o,f'ulUnicodeRange{i}') for i in(1,2,3,4)];o.recalcUnicodeRanges(f)
    for i,v in enumerate(a):
        x=getattr(o,f'ulUnicodeRange{i+1}')|v;setattr(o,f'ulUnicodeRange{i+1}',x)
    print('ranges',[hex(x) for x in a],[hex(getattr(o,f'ulUnicodeRange{i}')) for i in(1,2,3,4)])
def rename(f,K):
    fam=f'Very Peri Serif {V}';ps=f'VeryPeriSerif{V}-{K}'
    for n in f['name'].names:
        t={1:fam,2:K,3:f'{NUM};VPER;{ps}',4:f'{fam} {K}',5:'Version '+NUM,6:ps,16:fam,17:K}.get(n.nameID)
        if t:n.string=t
    f['head'].fontRevision=float(NUM)
def make(K,stage=True):
    it=K=='Italic';f=TTFont(SRC%K);old=set(f.getGlyphOrder())
    if not it:
        x=ext(f['GPOS'].table.LookupList.Lookup[1].SubTable[0])
    (letters_i if it else letters_r)(f);extras(f,it);yi(f,it,140,130);signs(f,it);schwa(f);figures(f,it);print('развёрнуто контуров',len(orient(f)));case=caseforms(f,it)
    f.setGlyphOrder(f.getGlyphOrder());N=bases(f,it,old);F,Sx=sources(f,it,old,case);n=kerning(f,it,old,F,Sx);features(f,it,case);contexts(f,it,old,Sx);print('разложено вложенных',flatten(f,old-{'uni018F','uni0259'}));f['OS/2'].recalcAvgCharWidth(f);meta(f);rename(f,K);print(K,'glyphs',len(old),'->',len(f.getGlyphOrder()),'bases',len(N),'pairs',n);return f
if __name__=='__main__':
    for K in('Regular','Italic'):f=make(K);f.save(O+f'raw-{K}.ttf')
