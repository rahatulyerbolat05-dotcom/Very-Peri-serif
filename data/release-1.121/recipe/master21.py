import copy,json,sys,unicodedata
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools import subset
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'t12'))
from cls12 import table
from dense import matrix
def subs(f,i):return [getattr(s,'ExtSubTable',s) for s in f['GPOS'].table.LookupList.Lookup[i].SubTable]
def restore(f,native,clones):
    order=native.getGlyphOrder();c=len(order);assert f.getGlyphOrder()[:c]==order;own=set(order);log=[]
    a,b=subs(f,0);p,q=subs(native,0);assert (a.Format,b.Format,p.Format,q.Format)==(1,2,1,2) and (b.Class1Count,b.Class2Count)==(q.Class1Count,q.Class2Count)
    was={(g,x.SecondGlyph) for g,ps in zip(p.Coverage.glyphs,p.PairSet) for x in ps.PairValueRecord}
    same={**{g:g for g in own},**clones}
    for g,ps in zip(a.Coverage.glyphs,a.PairSet):
        if g in same:ps.PairValueRecord=[x for x in ps.PairValueRecord if x.SecondGlyph not in same or (same[g],same[x.SecondGlyph]) in was];ps.PairValueCount=len(ps.PairValueRecord)
    for k in('ClassDef1','ClassDef2'):
        u,v=getattr(b,k).classDefs,getattr(q,k).classDefs
        for g in order:
            if u.get(g,0)!=v.get(g,0):
                log.append((k,g,u.get(g,0),v.get(g,0)))
                if g in v:u[g]=v[g]
                else:u.pop(g)
    assert {g for g in b.Coverage.glyphs if g in own}==set(q.Coverage.glyphs)
    assert not (matrix(f,[0])[:c,:c]-matrix(native,[0])).any();return log
def unmap(f,codes):return [t.cmap.pop(c) for t in f['cmap'].tables for c in codes if c in t.cmap]
def reach(f):
    q=subset.Options();q.layout_features=['*'];s=subset.Subsetter(q);s.populate(unicodes=[c for c in f.getBestCmap() if 'LATIN' not in unicodedata.name(chr(c),'')]);s._closure_glyphs(f);return set(s.glyphs_gsubed)
def lookup(X,o,flag):
    l=ot.Lookup();l.LookupType=2;l.LookupFlag=flag;s=ot.PairPos();s.Format=1;s.ValueFormat1=4;s.ValueFormat2=0
    s.Coverage=ot.Coverage();rows=[i for i in range(len(o)) if X[i].any()];s.Coverage.glyphs=[o[i] for i in rows];s.PairSet=[]
    for i in rows:
        q=ot.PairSet();q.PairValueRecord=[]
        for j in np.nonzero(X[i])[0]:
            r=ot.PairValueRecord();r.SecondGlyph=o[j];v=ot.ValueRecord();v.XAdvance=int(X[i,j]);r.Value1=v;q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord);s.PairSet.append(q)
    s.PairSetCount=len(s.PairSet);l.SubTable=[s];l.SubTableCount=1;return l
def florin(f,dx=25,adv=480):
    g=f['glyf']['florin'];assert f['hmtx']['florin'][0]==398;g.coordinates.translate((dx,0));g.recalcBounds(f['glyf']);f['hmtx']['florin']=(adv,g.xMin)
def split(f,native,clones):
    g=f['GPOS'].table;L=g.LookupList.Lookup;assert len(L)==6;o=f.getGlyphOrder()
    T=matrix(f,[0,5]);log=restore(f,native,clones);M=T-matrix(f,[0]);known=set(native.getGlyphOrder())|set(clones);p=np.array([x in known for x in o]);W=np.where(np.outer(p,p),M,0);live=reach(f);r=np.array([x in live for x in o]);X=np.where(np.outer(r,r),W,0)
    L[5].LookupType=2;L[5].SubTable=[table(f,M-W,o)];L[5].SubTableCount=1;L.append(lookup(X,o,L[5].LookupFlag));g.LookupList.LookupCount=7
    F=g.FeatureList.FeatureRecord;assert F[0].FeatureTag=='kern' and sum(r.FeatureTag=='kern' for r in F)==1
    k=copy.deepcopy(F[0]);k.Feature.LookupListIndex=[0,5,6];k.Feature.LookupCount=3;F.insert(1,k);g.FeatureList.FeatureCount=len(F)
    for sr in g.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys]+[r.LangSys for r in sr.Script.LangSysRecord]:
            if ls:ls.FeatureIndex=[(1 if sr.ScriptTag=='cyrl' else 0) if i==0 else i+1 for i in ls.FeatureIndex]
    return log,[(o[i],o[j],int(X[i,j])) for i,j in zip(*np.nonzero(X))]
if __name__=='__main__':
    R=Path('.');C=json.loads((R/'data/release-1.120/manifest.json').read_text())['native_cyrillic_clones']
    for K in('Regular','Italic'):
        f=TTFont(f'trial-12/fonts/VeryPeriSerifT1133-{K}.ttf');n=TTFont(R/f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf')
        florin(f);log,x=split(f,n,C if K=='Italic' else {});u=unmap(f,(0x162,0x163));f.save(f'{K}.ttf');print(K,'классы возвращены',log,'коды убраны',u,'только для кириллицы',len(x),x[:40])
        h=TTFont(f'{K}.ttf');print([(r.FeatureTag,r.Feature.LookupListIndex) for r in h['GPOS'].table.FeatureList.FeatureRecord],[(s.ScriptTag,s.Script.DefaultLangSys.FeatureIndex) for s in h['GPOS'].table.ScriptList.ScriptRecord],Path(f'{K}.ttf').stat().st_size)
