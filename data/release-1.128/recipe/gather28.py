import sys
from build28 import *
from build27 import real
from gather27 import shape
from store27 import dots,table,write
import numpy as np
from text_rules import kerning
def anchors(f):
    v=lambda r:[None if q is None else [q.XCoordinate,q.YCoordinate] for q in r.BaseAnchor];return {str(i):{n:v(r) for n,r in zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord)} for i,l in enumerate(f['GPOS'].table.LookupList.Lookup) for s in real(l) if s.LookupType==4}
if __name__=='__main__':
    a,b=TTFont(MASTERS/'Regular.ttf'),TTFont(sys.argv[1]);o=a.getGlyphOrder();assert o==b.getGlyphOrder() and a.getBestCmap()==b.getBestCmap();G={}
    for n in o:
        (k,v),adv=shape(b,n),b['hmtx'][n][0]
        if (k,v)!=shape(a,n) or adv!=a['hmtx'][n][0]:G[n]={'advance':adv,k:dots(v) if k=='rings' else v}
    p,q=anchors(a),anchors(b);assert set(p)==set(q);D=[kerning(b,s)-kerning(a,s) for s in('latn','cyrl')];assert (D[0]==D[1]).all()
    write(HERE/'glyphs28.json',G,1);write(HERE/'spacing28.json',{'anchors':{i:{n:v for n,v in q[i].items() if p[i][n]!=v} for i in q},'pairs':table({(o[i],o[j]):int(D[0][i,j]) for i,j in zip(*np.nonzero(D[0]))})},2);print('знаков',len(G),'пар',int(np.count_nonzero(D[0])))
