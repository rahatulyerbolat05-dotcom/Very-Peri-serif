import sys,os,time
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import ClassPairPosSubtableBuilder,buildValue
from fontTools.otlLib.optimize.gpos import compact_class_pairs
from fontTools.ttLib.tables import otTables as ot
from dense import matrix
def groups(M,ax):
    d={}
    for i in range(M.shape[ax]):
        v=M[i] if ax==0 else M[:,i]
        if v.any():d.setdefault(v.tobytes(),[]).append(i)
    return list(d.values())
def table(f,M,order):
    R,C=groups(M,0),groups(M,1)
    s=ot.PairPos();s.Format=2;s.ValueFormat1=4;s.ValueFormat2=0
    rows=[[order[i] for i in g] for g in R];cols=[[order[i] for i in g] for g in C]
    big=max(range(len(rows)),key=lambda i:len(rows[i]));rows[0],rows[big]=rows[big],rows[0];R[0],R[big]=R[big],R[0]
    cov=ot.Coverage();rm=f.getReverseGlyphMap();cov.glyphs=sorted((g for r in rows for g in r),key=rm.get);s.Coverage=cov
    s.ClassDef1=ot.ClassDef1() if hasattr(ot,'ClassDef1') else ot.ClassDef();s.ClassDef1.classDefs={g:i for i,r in enumerate(rows) for g in r if i}
    s.ClassDef2=ot.ClassDef2() if hasattr(ot,'ClassDef2') else ot.ClassDef();s.ClassDef2.classDefs={g:i+1 for i,r in enumerate(cols) for g in r}
    s.Class1Count=len(rows);s.Class2Count=len(cols)+1;s.Class1Record=[]
    for r in R:
        a=ot.Class1Record();a.Class2Record=[]
        for v in [0]+[int(M[r[0],c[0]]) for c in C]:
            b=ot.Class2Record();b.Value1=buildValue({'XAdvance':v} if v else {'XAdvance':0});b.Value2=None;a.Class2Record.append(b)
        s.Class1Record.append(a)
    return s
if __name__=='__main__':
    K,mode=sys.argv[1:3];t=time.time();f=TTFont(f'h-{K}.ttf');o=f.getGlyphOrder();L=f['GPOS'].table.LookupList.Lookup
    ix=[5] if mode[0]=='5' else [i for i in range(5,15) if L[i].SubTable]
    M=matrix(f,ix);s=table(f,M,o);L[5].LookupType=2;L[5].SubTable=[s]
    if mode.endswith('c'):
        L[5].SubTable=compact_class_pairs(f,9,s)
    if mode[0]!='5':
        for i in ix[1:]:L[i].SubTable=[]
    p=f'w/c-{mode}-{K}.ttf';f.save(p);h=TTFont(p);a=h.reader.tables['GPOS'].length;h.flavor='woff2';h.save(p[:-3]+'woff2')
    print(K,mode,'подтаблиц',len(L[5].SubTable),'GPOS',a,'ttf',os.path.getsize(p),'woff2',os.path.getsize(p[:-3]+'woff2'),f'{time.time()-t:.0f} с')
