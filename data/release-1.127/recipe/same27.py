import io,sys
from build27 import *
from text_rules import kerning
from gather27 import shape,xml
def flat(f,t):
    return [(l.LookupFlag,xml(f,l)) for l in f[t].table.LookupList.Lookup]
def anchors(f):
    z={}
    for i,l in enumerate(f['GPOS'].table.LookupList.Lookup):
        for s in real(l):
            if s.LookupType==4:z[i]={n:[None if a is None else (a.XCoordinate,a.YCoordinate) for a in r.BaseAnchor] for n,r in zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord)}
    return z
for K,p,q in zip(('Regular','Italic'),sys.argv[1::2],sys.argv[2::2]):
    a,b=TTFont(p),TTFont(q);o=a.getGlyphOrder();r={'порядок':o==b.getGlyphOrder(),'символы':a.getBestCmap()==b.getBestCmap(),'контуры':all(shape(a,n)==shape(b,n) for n in o),'поля и ширины':all(a['hmtx'][n]==b['hmtx'][n] for n in o),'кернинг latn':(kerning(a,'latn')==kerning(b,'latn')).all(),'кернинг cyrl':(kerning(a,'cyrl')==kerning(b,'cyrl')).all(),'замены':flat(a,'GSUB')==flat(b,'GSUB'),'якоря':anchors(a)==anchors(b),'классы':a['GDEF'].table.GlyphClassDef.classDefs=={n:k for n,k in b['GDEF'].table.GlyphClassDef.classDefs.items()},'имена':[(x.nameID,x.toUnicode()) for x in a['name'].names]==[(x.nameID,x.toUnicode()) for x in b['name'].names]}
    sc=lambda f:[(s.ScriptTag,t,[(f['GSUB'].table.FeatureList.FeatureRecord[i].FeatureTag,f['GSUB'].table.FeatureList.FeatureRecord[i].Feature.LookupListIndex) for i in v.FeatureIndex]) for s in f['GSUB'].table.ScriptList.ScriptRecord for t,v in[('dflt',s.Script.DefaultLangSys)]+[(x.LangSysTag,x.LangSys) for x in s.Script.LangSysRecord]];r['функции по языкам']=sc(a)==sc(b)
    print(K,{k:bool(v) for k,v in r.items()})
