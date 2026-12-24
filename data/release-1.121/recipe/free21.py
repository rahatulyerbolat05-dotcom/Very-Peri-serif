import copy,json,sys
import numpy as np
from fontTools.otlLib import builder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from master21 import lookup,subs
def add(f,K):
    o=f.getGlyphOrder();ix={n:i for i,n in enumerate(o)};g=f['GPOS'].table;L=g.LookupList.Lookup;assert len(L)==7
    rows=json.load(open(f'clear-{K}.json'));A=np.zeros((len(o),len(o)),np.int32);B=np.zeros_like(A)
    for l,r,d,w,a,own in rows:(A if own else B)[ix[l],ix[r]]=d
    if B.any():
        s=subs(f,6)[0]
        for l,ps in zip(s.Coverage.glyphs,s.PairSet):
            for r in ps.PairValueRecord:B[ix[l],ix[r.SecondGlyph]]+=r.Value1.XAdvance
        L[6]=lookup(B,o,L[6].LookupFlag)
    L.append(lookup(A,o,L[5].LookupFlag));g.LookupList.LookupCount=8
    for r in g.FeatureList.FeatureRecord:
        if r.FeatureTag=='kern':r.Feature.LookupListIndex=r.Feature.LookupListIndex+[7];r.Feature.LookupCount=len(r.Feature.LookupListIndex)
    return int(np.count_nonzero(A)),int(np.count_nonzero(B))
SHARE={'capital':.72,'small':.68}
def middle(f,name,share):
    gs=f.getGlyphSet();b=BoundsPen(gs);gs[name].draw(b);return round(b.bounds[0]+(b.bounds[2]-b.bounds[0])*share)
def top(f,name):
    c,e,_=f['glyf'][name].getCoordinates(f['glyf']);s=0;x=[]
    for k in e:
        z=c[s:k+1];s=k+1
        if min(p[1] for p in z)>520:x+=[p[0] for p in z]
    return (min(x)+max(x))/2
def record(spots):
    r=ot.BaseRecord();r.BaseAnchor=[builder.buildAnchor(*s) if s else None for s in spots];return r
def bases(s,new,order):
    d=dict(zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord))|new
    s.BaseCoverage.glyphs=sorted(d,key=order.get);s.BaseArray.BaseRecord=[d[g] for g in s.BaseCoverage.glyphs];s.BaseArray.BaseCount=len(d)
def stress(f,K):
    g=f['GPOS'].table;order=f.getReverseGlyphMap();s=subs(f,1)[0];known=dict(zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord));cm=f.getBestCmap()
    big,small=cm[0x4d4],cm[0x4d5]
    x,y=middle(f,big,SHARE['capital']),middle(f,small,SHARE['small'])
    new={big:record([(x,720),None,(x,0),None]),small:record([(y,510),None,(y,0),None])}
    if K=='Regular':
        bases(s,new|{cm[a]:copy.deepcopy(known[cm[b]]) for a,b in((0x405,ord('S')),(0x455,ord('s')))},order)
        for n in(cm[0x405],cm[0x455]):f['GDEF'].table.GlyphClassDef.classDefs[n]=1
        return x,y
    b,c=[top(f,n) for n in('abreve','abreve.ss01')];r=copy.deepcopy(known['abreve'])
    for a in r.BaseAnchor:
        if a and a.YCoordinate>600:a.XCoordinate+=round(c-b)
    new['abreve.ss01']=r
    own=copy.deepcopy(g.LookupList.Lookup[1]);t=getattr(own.SubTable[0],'ExtSubTable',own.SubTable[0]);t.BaseCoverage.glyphs=[];t.BaseArray.BaseRecord=[];bases(t,new,order);own.SubTable=own.SubTable[:1];own.SubTableCount=1
    assert all(getattr(q,'ExtSubTable',q).LookupType in(2,4,5,6) for l in g.LookupList.Lookup for q in l.SubTable)
    g.LookupList.Lookup.insert(2,own);g.LookupList.LookupCount=len(g.LookupList.Lookup)
    for r in g.FeatureList.FeatureRecord:r.Feature.LookupListIndex=[i+(i>1) for i in r.Feature.LookupListIndex]
    tags=[r.FeatureTag for r in g.FeatureList.FeatureRecord];assert tags.count('mark')==1;i=tags.index('mark')
    twin=copy.deepcopy(g.FeatureList.FeatureRecord[i]);twin.Feature.LookupListIndex=sorted(twin.Feature.LookupListIndex+[2]);twin.Feature.LookupCount=len(twin.Feature.LookupListIndex)
    g.FeatureList.FeatureRecord.insert(i+1,twin);g.FeatureList.FeatureCount=len(g.FeatureList.FeatureRecord)
    for r in g.ScriptList.ScriptRecord:
        for q in [r.Script.DefaultLangSys]+[l.LangSys for l in r.Script.LangSysRecord]:q.FeatureIndex=[j+(j>i or j==i and r.ScriptTag=='cyrl') for j in q.FeatureIndex]
    return x,y
if __name__=='__main__':
    for K in('Regular','Italic'):
        f=TTFont(f'{K}.ttf');print(K,add(f,K),'ударение Ӕ ӕ',stress(f,K));f.save(f'x-{K}.ttf');h=TTFont(f'x-{K}.ttf');print([(r.FeatureTag,r.Feature.LookupListIndex) for r in h['GPOS'].table.FeatureList.FeatureRecord],[(r.ScriptTag,r.Script.DefaultLangSys.FeatureIndex) for r in h['GPOS'].table.ScriptList.ScriptRecord])
