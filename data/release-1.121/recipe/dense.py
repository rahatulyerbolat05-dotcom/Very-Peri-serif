import sys,os
import numpy as np
from fontTools.ttLib import TTFont
def matrix(f,idx):
    o=f.getGlyphOrder();n=len(o);R=f.getReverseGlyphMap();T=np.zeros((n,n),np.int32)
    for i in idx:
        l=f['GPOS'].table.LookupList.Lookup[i];M=np.zeros((n,n),np.int32);D=np.zeros((n,n),bool)
        for s in l.SubTable:
            s=getattr(s,'ExtSubTable',s);assert s.LookupType==2 and s.ValueFormat1==4 and s.ValueFormat2==0
            if s.Format==1:
                for g,ps in zip(s.Coverage.glyphs,s.PairSet):
                    a=R[g]
                    for r in ps.PairValueRecord:
                        b=R[r.SecondGlyph]
                        if not D[a,b]:D[a,b]=True;M[a,b]=r.Value1.XAdvance if r.Value1 else 0
            else:
                c2=np.array([s.ClassDef2.classDefs.get(g,0) for g in o])
                for g in s.Coverage.glyphs:
                    a=R[g];rec=s.Class1Record[s.ClassDef1.classDefs.get(g,0)].Class2Record
                    v=np.array([(x.Value1.XAdvance if x.Value1 and hasattr(x.Value1,'XAdvance') else 0) for x in rec])[c2]
                    M[a]=np.where(D[a],M[a],v);D[a]=True
        T+=M
    return T
if __name__=='__main__':
    K=sys.argv[1]
    for nm,p in(('1.120',f'fonts/ttf/VeryPeriSerif-{K}.ttf'),('T12',f'h-{K}.ttf')):
        f=TTFont(p);g=f['GPOS'].table;idx=[x for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern' for x in r.Feature.LookupListIndex];idx=sorted(set(idx))
        print(nm,K,'флаги',[(i,g.LookupList.Lookup[i].LookupFlag) for i in idx])
        good=[i for i in idx if g.LookupList.Lookup[i].SubTable]
        for name,ix in(('0',[0]),('5',[5]),('5+',[i for i in good if i>=5]),('все',good)):
            M=matrix(f,ix);r=np.unique(M[np.any(M,1)],axis=0).shape[0];c=np.unique(M[:,np.any(M,0)],axis=1).shape[1]
            print('  ',nm,K,name,'ненулевых пар',int(np.count_nonzero(M)),'строк',int(np.any(M,1).sum()),'разных',r,'столбцов',int(np.any(M,0).sum()),'разных',c,'матрица байт',r*c*2)
        f.flavor='woff2';f.save(f'w/a-{nm}-{K}.woff2');a=os.path.getsize(f'w/a-{nm}-{K}.woff2');del f['GPOS'];f.save(f'w/b-{nm}-{K}.woff2');print('  ',nm,K,'woff2',a,'без GPOS',os.path.getsize(f'w/b-{nm}-{K}.woff2'))
