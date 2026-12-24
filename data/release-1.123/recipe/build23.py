import copy,json,os,sys
from fontTools.ttLib.tables import otTables as ot
from plan23 import *
MASTERS=REPO/'data/release-1.122/masters'
TUCK='уўӯӱӳ'
CLONES=json.loads((REPO/'data/release-1.122/manifest.json').read_text())['native_cyrillic_clones']
def lookup(X,o,flag):
    l=ot.Lookup();l.LookupType=2;l.LookupFlag=flag;s=ot.PairPos();s.Format=1;s.ValueFormat1=4;s.ValueFormat2=0
    s.Coverage=ot.Coverage();rows=[i for i in range(len(o)) if X[i].any()];s.Coverage.glyphs=[o[i] for i in rows];s.PairSet=[]
    for i in rows:
        q=ot.PairSet();q.PairValueRecord=[]
        for j in np.nonzero(X[i])[0]:
            r=ot.PairValueRecord();r.SecondGlyph=o[j];v=ot.ValueRecord();v.XAdvance=int(X[i,j]);r.Value1=v;q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord);s.PairSet.append(q)
    s.PairSetCount=len(s.PairSet);l.SubTable=[s];l.SubTableCount=1;return l
def common(w):
    rev={}
    for c,n in w.cm.items():rev.setdefault(n,[]).append(c)
    return {n for n in w.o if not any(cyrillic(c) for c in rev.get(n.split('.')[0],[])) or any(not cyrillic(c) for c in rev.get(n,[]))}
def real(l):return [getattr(s,'ExtSubTable',s) for s in l.SubTable]
def matrix(l,ix,size):
    A=np.zeros((size,size),np.int32)
    for s in real(l):
        assert s.LookupType==2 and s.Format==1
        for a,p in zip(s.Coverage.glyphs,s.PairSet):
            for r in p.PairValueRecord:A[ix[a],ix[r.SecondGlyph]]=r.Value1.XAdvance
    return A
def kern(f,P,common):
    o=f.getGlyphOrder();ix={n:i for i,n in enumerate(o)};g=f['GPOS'].table;L=g.LookupList.Lookup;ks={tuple(r.Feature.LookupListIndex) for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'}
    last={k[-1] for k in ks};assert len(last)==1;last=last.pop();own=max(ks,key=len)[-2];assert last==len(L)-1 and all(own not in k for k in ks if len(k)<max(map(len,ks)))
    M={i:matrix(L[i],ix,len(o)) for i in(own,last)}
    for (a,b),k in P.items():M[own if a in common and b in common else last][ix[a],ix[b]]+=k
    for i in M:L[i]=lookup(M[i],o,L[i].LookupFlag)
    return own,last
def twin(f,a,b):
    G=f['GPOS'].table
    for l in G.LookupList.Lookup:
        for s in real(l):
            if s.LookupType==2 and s.Format==1:
                if a in s.Coverage.glyphs:s.PairSet.append(copy.deepcopy(s.PairSet[s.Coverage.glyphs.index(a)]));s.Coverage.glyphs.append(b);s.PairSetCount=len(s.PairSet)
                for p in s.PairSet:
                    for r in list(p.PairValueRecord):
                        if r.SecondGlyph==a:q=copy.deepcopy(r);q.SecondGlyph=b;p.PairValueRecord.append(q);p.PairValueCount=len(p.PairValueRecord)
            elif s.LookupType==2:
                if a in s.Coverage.glyphs:
                    s.Coverage.glyphs.append(b)
                    if a in s.ClassDef1.classDefs:s.ClassDef1.classDefs[b]=s.ClassDef1.classDefs[a]
                if a in s.ClassDef2.classDefs:s.ClassDef2.classDefs[b]=s.ClassDef2.classDefs[a]
            elif s.LookupType==4 and a in s.BaseCoverage.glyphs:s.BaseArray.BaseRecord.append(copy.deepcopy(s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index(a)]));s.BaseCoverage.glyphs.append(b);s.BaseArray.BaseCount=len(s.BaseArray.BaseRecord)
    c=f['GDEF'].table.GlyphClassDef.classDefs
    if a in c:c[b]=c[a]
def cov(o,g):
    c=ot.Coverage();c.glyphs=sorted(g,key=o.index);return c
def feature(f,tag,look,script):
    g=f['GSUB'].table;R=g.FeatureList.FeatureRecord;S=[r for r in g.ScriptList.ScriptRecord if r.ScriptTag==script][0].Script;sys_=[S.DefaultLangSys]+[r.LangSys for r in S.LangSysRecord]
    have=sorted({i for s in sys_ for i in s.FeatureIndex if R[i].FeatureTag==tag})
    if have:
        for i in have:q=R[i].Feature;q.LookupListIndex=sorted(q.LookupListIndex+[look]);q.LookupCount=len(q.LookupListIndex)
        return
    r=ot.FeatureRecord();r.FeatureTag=tag;r.Feature=ot.Feature();r.Feature.FeatureParams=None;r.Feature.LookupListIndex=[look];r.Feature.LookupCount=1
    at=next((i for i,x in enumerate(R) if x.FeatureTag>tag),len(R));R.insert(at,r);g.FeatureList.FeatureCount=len(R)
    for x in g.ScriptList.ScriptRecord:
        for s in [x.Script.DefaultLangSys]+[q.LangSys for q in x.Script.LangSysRecord]:
            if s is None:continue
            s.FeatureIndex=[i+(i>=at) for i in s.FeatureIndex]
            if s.ReqFeatureIndex!=0xFFFF and s.ReqFeatureIndex>=at:s.ReqFeatureIndex+=1
    for s in sys_:s.FeatureIndex=sorted(s.FeatureIndex+[at]);s.FeatureCount=len(s.FeatureIndex)
def tuck(f,K,before):
    cm=f.getBestCmap();gl=f['glyf'];hm=f['hmtx'];o=list(f.getGlyphOrder());new={}
    for c in TUCK:
        a=cm[ord(c)];b=f'uni{ord(c):04X}.tuck';g=copy.deepcopy(gl[a])
        if g.isComposite():
            for q in g.components:q.glyphName=new.get(q.glyphName,q.glyphName)
        else:
            for i,p in enumerate(hook(K,g,SHIFT[K])):g.coordinates[i]=p
        new[a]=b;o.append(b);f.setGlyphOrder(o);gl.glyphs[b]=g;gl.glyphOrder=o;g.recalcBounds(gl);hm[b]=(hm[a][0],g.xMin)
    f['maxp'].numGlyphs=len(o)
    for a,b in new.items():twin(f,a,b)
    g=f['GSUB'].table;L=g.LookupList.Lookup;n=len(L)
    s=ot.ChainContextSubst();s.Format=3;s.BacktrackCoverage=[cov(o,before)];s.InputCoverage=[cov(o,list(new))];s.LookAheadCoverage=[];s.BacktrackGlyphCount=1;s.InputGlyphCount=1;s.LookAheadGlyphCount=0
    r=ot.SubstLookupRecord();r.SequenceIndex=0;r.LookupListIndex=n+1;s.SubstLookupRecord=[r];s.SubstCount=1
    l=ot.Lookup();l.LookupType=6;l.LookupFlag=8;l.SubTable=[s];l.SubTableCount=1
    t=ot.SingleSubst();t.mapping=dict(new);m=ot.Lookup();m.LookupType=1;m.LookupFlag=0;m.SubTable=[t];m.SubTableCount=1;L+=[l,m];g.LookupList.LookupCount=len(L);feature(f,'calt',n,'cyrl');return new
def make(K,P,before,out):
    raw=(MASTERS/f'{K}.ttf').read_bytes();w=W(raw);f=TTFont(io.BytesIO(raw));f.recalcTimestamp=False;f['GSUB'].table;f['GPOS'].table
    shared=common(w)|(set(CLONES) if K=='Italic' else set());kern(f,P,shared);tuck(f,K,before);f.save(out)
    return sum(l in shared and r in shared for l,r in P)
if __name__=='__main__':
    target=Path(sys.argv[1] if len(sys.argv)>1 else '.');target.mkdir(parents=True,exist_ok=True);P,B=plans()
    for K in P:print(K,'пар',len(P[K]),'из них только в кириллице',make(K,P[K],B[K],target/f'{K}.ttf'),'букв перед коротким крючком',len(B[K]))
