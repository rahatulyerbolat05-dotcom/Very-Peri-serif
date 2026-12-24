import sys,os,shutil
import numpy as np
from fontTools.ttLib import TTFont
from cls12 import table
from dense import matrix
def pack(f):
    g=f['GPOS'].table;L=g.LookupList.Lookup;k=sorted({x for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern' for x in r.Feature.LookupListIndex})
    assert k[0]==0 and k[1:]==list(range(5,len(L))) and all(L[i].LookupFlag==L[0].LookupFlag for i in k)
    for r in g.FeatureList.FeatureRecord:
        if r.FeatureTag!='kern':assert not set(r.Feature.LookupListIndex)&set(k)
    M=matrix(f,[i for i in k[1:] if L[i].SubTable]);L[5].LookupType=2;L[5].SubTable=[table(f,M,f.getGlyphOrder())];L[5].SubTableCount=1
    g.LookupList.Lookup=L[:6];g.LookupList.LookupCount=6
    for r in g.FeatureList.FeatureRecord:
        if r.FeatureTag=='kern':r.Feature.LookupListIndex=[0,5];r.Feature.LookupCount=2
    return f
def total(p):
    f=TTFont(p);g=f['GPOS'].table;k=sorted({x for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern' for x in r.Feature.LookupListIndex})
    return f.getGlyphOrder(),matrix(f,[i for i in k if g.LookupList.Lookup[i].SubTable])
if __name__=='__main__':
    K=sys.argv[1];h,u=f'h-{K}.ttf',f'u-{K}.ttf';f=TTFont(h)
    if len(f['GPOS'].table.LookupList.Lookup)>6:
        shutil.copy(h,u);pack(f).save(h)
    a,A=total(u);b,B=total(h);assert a==b and np.array_equal(A,B)
    x,y=TTFont(u),TTFont(h);d=[t for t in x.reader.tables if t not in('GPOS','head') and x.reader[t]!=y.reader[t]]
    print(K,'пар глифов сверено',A.size,'ненулевых',int(np.count_nonzero(A)),'различий 0; другие таблицы изменились:',d,'размер',os.path.getsize(u),'->',os.path.getsize(h),'подтаблиц',[len(l.SubTable) for l in y['GPOS'].table.LookupList.Lookup])
