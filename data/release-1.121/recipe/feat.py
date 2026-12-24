from signs import *
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder
from fontTools.misc.roundTools import otRound
DIG=['zero','one','two','three','four','five','six','seven','eight','nine']
SUP=['uni2070','uni00B9','uni00B2','uni00B3']+[f'uni{0x2070+i:04X}' for i in range(4,10)]
def ext(st):return getattr(st,'ExtSubTable',st)
def figures(f,it):
    sl=.230868 if it else 0;adv=lambda n:f['hmtx'][n][0]
    for i,n in enumerate(DIG):
        compo(f,n+'.dnom',[(SUP[i],-291*sl,-291)],adv(SUP[i]));compo(f,f'uni{0x2080+i:04X}',[(SUP[i],-431*sl,-431)],adv(SUP[i]),0x2080+i)
    for u,a,b in((0xBC,1,4),(0xBD,1,2),(0xBE,3,4),(0x2153,1,3),(0x2154,2,3)):
        w=adv(SUP[a]);z=w+adv('fraction');compo(f,f'uni{u:04X}',[(SUP[a],0,0),('fraction',w,0),(SUP[b],z-291*sl,-291)],z+adv(SUP[b]),u)
CASE={'hyphen':95,'endash':95,'emdash':95,'figuredash':95,'uni2015':95,'guillemotleft':110,'guillemotright':110,'guilsinglleft':110,'guilsinglright':110,'exclamdown':206,'questiondown':206,'at':110}
def caseforms(f,it):
    sl=.230868 if it else 0;cm=f.getBestCmap();m={};g=f['glyf']
    L=dict(CASE)
    for a in'()[]{}':
        n=cm[ord(a)];q=g[n];L[n]=round(360-(q.yMin+q.yMax)/2)
    for c in(0x2010,0x2011,0x2015):
        if c in cm and cm[c] not in L:L[cm[c]]=95
    for n,dy in L.items():
        if n not in g.glyphs:continue
        if n in('exclamdown','questiondown'):dy=-9-g[n].yMin
        compo(f,n+'.case',[(n,dy*sl,dy)],f['hmtx'][n][0]);m[n]=n+'.case'
    return m
class Gsub:
    def __init__(s,f,tag='GSUB'):
        s.f=f;s.t=f[tag].table;R=s.t.FeatureList.FeatureRecord;s.recs=[(r.FeatureTag,r.Feature) for r in R];s.lang={}
        for sc in s.t.ScriptList.ScriptRecord:
            for tg,ls in [('dflt',sc.Script.DefaultLangSys)]+[(l.LangSysTag,l.LangSys) for l in sc.Script.LangSysRecord]:s.lang[sc.ScriptTag,tg]=[s.recs[i][1] for i in ls.FeatureIndex]
    def lookup(s,lk):
        s.t.LookupList.Lookup.append(lk);s.t.LookupList.LookupCount=len(s.t.LookupList.Lookup);return s.t.LookupList.LookupCount-1
    def single(s,m):return s.lookup(builder.buildLookup([builder.buildSingleSubstSubtable(m)]))
    def feat(s,tag,ix,where=None):
        ft=ot.Feature();ft.LookupListIndex=sorted(ix);ft.LookupCount=len(ix);ft.FeatureParams=None;s.recs.append((tag,ft))
        for k in s.lang:
            if where is None or k in where:s.lang[k].append(ft)
        return ft
    def system(s,script,lang):s.lang[script,lang]=list(s.lang[script,'dflt'])
    def commit(s):
        o=sorted(range(len(s.recs)),key=lambda i:(s.recs[i][0],i));fl=s.t.FeatureList;fl.FeatureRecord=[];pos={}
        for j,i in enumerate(o):
            r=ot.FeatureRecord();r.FeatureTag,r.Feature=s.recs[i];fl.FeatureRecord.append(r);pos[id(r.Feature)]=j
        fl.FeatureCount=len(o)
        for sc in s.t.ScriptList.ScriptRecord:
            have={l.LangSysTag:l for l in sc.Script.LangSysRecord}
            for (st,tg),fs in s.lang.items():
                if st!=sc.ScriptTag:continue
                if tg=='dflt':ls=sc.Script.DefaultLangSys
                elif tg in have:ls=have[tg].LangSys
                else:
                    ls=ot.LangSys();ls.LookupOrder=None;ls.ReqFeatureIndex=0xFFFF;r=ot.LangSysRecord();r.LangSysTag,r.LangSys=tg,ls;sc.Script.LangSysRecord.append(r)
                ls.FeatureIndex=sorted(pos[id(x)] for x in fs);ls.FeatureCount=len(fs)
            sc.Script.LangSysRecord.sort(key=lambda r:r.LangSysTag);sc.Script.LangSysCount=len(sc.Script.LangSysRecord)
def chain(f,rows):
    order=f.getReverseGlyphMap();sts=[]
    for back,inp,look,k in rows:
        st=ot.ChainContextSubst();st.Format=3;C=lambda gl:builder.buildCoverage(sorted(gl,key=order.get),order)
        st.BacktrackCoverage=[C(x) for x in back[::-1]];st.BacktrackGlyphCount=len(back);st.InputCoverage=[C(inp)];st.InputGlyphCount=1;st.LookAheadCoverage=[C(x) for x in look];st.LookAheadGlyphCount=len(look)
        r=ot.SubstLookupRecord();r.SequenceIndex=0;r.LookupListIndex=k;st.SubstLookupRecord=[r];st.SubstCount=1;sts.append(st)
    lk=builder.buildLookup(sts);return lk
def features(f,it,case):
    g=Gsub(f);cm=f.getBestCmap();T=[d+'.tnum' for d in DIG];sup={**dict(zip(DIG,SUP)),**dict(zip(T,SUP))};dn={**{d:d+'.dnom' for d in DIG},**{d+'.tnum':d+'.dnom' for d in DIG}};sub={**{d:f'uni{0x2080+i:04X}' for i,d in enumerate(DIG)},**{d+'.tnum':f'uni{0x2080+i:04X}' for i,d in enumerate(DIG)}}
    a,b,c,s=g.single(sup),g.single(dn),g.single(sub),g.single({'slash':'fraction'})
    g.feat('sups',[a]);g.feat('numr',[a]);g.feat('dnom',[b]);g.feat('subs',[c]);g.feat('sinf',[c])
    D=DIG+T;x=g.lookup(chain(f,[([],D,[D]*k+[['slash','fraction']],a) for k in range(6)]));y=g.lookup(chain(f,[([SUP],['slash'],[D],s)]));z=g.lookup(chain(f,[([['fraction']+[d+'.dnom' for d in DIG]],D,[],b)]));g.feat('frac',[x,y,z])
    L=g.t.LookupList.Lookup;ix={}
    for t,ft in g.recs:ix.setdefault(t,[]).append(ft.LookupListIndex)
    ext(L[ix['case'][0][0]].SubTable[0]).mapping.update(case)
    names=set(f.getGlyphOrder())
    def grow(i,m):
        q=ext(L[i].SubTable[0]).mapping
        for k,v in m.items():
            assert k in names and v in names,(k,v);q[k]=v
    if not it:
        up=ix['ss11'][0][0];grow(up,{n[:-5]:n for n in names if n.endswith('.ss11') and n[:-5] in names})
        grow(ix['ss01'][0][1],{n[:-5]:n for n in('uni0450.ss01','uni04D1.ss01','uni04D7.ss01','uni04AB.ss01')})
        be=g.single({'uni0431':'uni0431.srb'})
        for lg in('MKD ','SRB '):
            g.system('cyrl',lg);g.feat('locl',[up]+([be] if lg=='SRB ' else []),[('cyrl',lg)])
    else:
        grow(ix['ss01'][0][0],{'uni04D7':'uni04D7.ss01'})
        for t,ft in g.recs:
            if t=='locl' and any(ft in g.lang.get(('cyrl',l),[]) for l in('MKD ','SRB ')):grow(ft.LookupListIndex[0],{'uni0453':'uni0453.locl',**({'uni0431':'uni0431.srb'} if ft in g.lang.get(('cyrl','SRB '),[]) else {})})
    g.commit()
def sortcov(gl,rec,order):
    z=sorted(zip(gl,rec),key=lambda p:order[p[0]]);return [p[0] for p in z],[p[1] for p in z]
def clone(f,first,second):
    order=f.getReverseGlyphMap();G=f['GPOS'].table;K=sorted({i for r in G.FeatureList.FeatureRecord if r.FeatureTag=='kern' for i in r.Feature.LookupListIndex});n=0
    for i in K:
        for st in G.LookupList.Lookup[i].SubTable:
            st=ext(st)
            if st.Format==1:
                P={g:{r.SecondGlyph:(r.Value1,r.Value2) for r in q.PairValueRecord} for g,q in zip(st.Coverage.glyphs,st.PairSet)}
                for d,s in first.items():
                    if s in P:P[d]=dict(P[s])
                for g,q in P.items():
                    for d,s in second.items():
                        if s in q:q[d]=q[s];n+=1
                    if g in second and False:pass
                st.Coverage.glyphs=sorted(P,key=order.get);st.PairSet=[]
                for g in st.Coverage.glyphs:
                    ps=ot.PairSet();ps.PairValueRecord=[]
                    for h in sorted(P[g],key=order.get):
                        r=ot.PairValueRecord();r.SecondGlyph=h;r.Value1,r.Value2=P[g][h];ps.PairValueRecord.append(r)
                    ps.PairValueCount=len(ps.PairValueRecord);st.PairSet.append(ps)
                st.PairSetCount=len(st.PairSet)
            else:
                c1,c2=st.ClassDef1.classDefs,st.ClassDef2.classDefs;cov=set(st.Coverage.glyphs)
                for d,s in first.items():
                    if s in cov:
                        cov.add(d)
                        if s in c1:c1[d]=c1[s]
                for d,s in second.items():
                    if s in c2:c2[d]=c2[s]
                st.Coverage.glyphs=sorted(cov,key=order.get)
    return n
def marksup(f):
    x=ext(f['GPOS'].table.LookupList.Lookup[1].SubTable[0]);M={g:(m.MarkAnchor.XCoordinate,m.MarkAnchor.YCoordinate) for g,m in zip(x.MarkCoverage.glyphs,x.MarkArray.MarkRecord)};U={}
    for i in(3,4):
        for st in f['GPOS'].table.LookupList.Lookup[i].SubTable:
            st=ext(st)
            for g,r in zip(st.Mark2Coverage.glyphs,st.Mark2Array.Mark2Record):
                for a in r.Mark2Anchor:
                    if a and g in M and a.YCoordinate>400:U[g]=(a.XCoordinate-M[g][0],a.YCoordinate-M[g][1])
    return U
def setbases(f,new,fix=None):
    x=ext(f['GPOS'].table.LookupList.Lookup[1].SubTable[0]);order=f.getReverseGlyphMap();gl=list(x.BaseCoverage.glyphs);rec=list(x.BaseArray.BaseRecord)
    for n,a in new.items():
        r=ot.BaseRecord();r.BaseAnchor=[builder.buildAnchor(round(p[0]),round(p[1])) if p else None for p in a]
        if n in gl:rec[gl.index(n)]=r
        else:gl.append(n);rec.append(r)
        f['GDEF'].table.GlyphClassDef.classDefs[n]=1
    x.BaseCoverage.glyphs,x.BaseArray.BaseRecord=sortcov(gl,rec,order);x.BaseArray.BaseCount=len(gl)
