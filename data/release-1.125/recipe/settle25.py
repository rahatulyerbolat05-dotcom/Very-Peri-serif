import json,math,os,sys
from pathlib import Path
from fontTools.ttLib import TTFont
from space25 import Rows
from store import load,save
R=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3])
OLD=R/'data/release-1.124/masters'
NEAR=9.5
KEEP={'Regular':[('uni049B','comma'),('uni049A','uni0443'),('uni049A.tail_old','uni0443')],'Italic':[]}
BARE={'Regular':('uni0456','uni0456.dotless'),'Italic':('i','dotlessi')}
def tails(f):
    out=set()
    for l in f['GSUB'].table.LookupList.Lookup:
        for s in [getattr(s,'ExtSubTable',s) for s in l.SubTable]:
            if s.LookupType==6 and s.Format==3 and any('uni045E' in c.glyphs for c in s.InputCoverage):out|={g for c in s.BacktrackCoverage for g in c.glyphs}
    return out
def settle(K,P,trial,short,own):
    was=dict(P);P=dict(P);o,t=Rows(K,str(OLD/f'{K}.ttf')),Rows(K,trial);tail=tails(o.s.font);even=guard=0
    for tuck,plain in short.items():
        for a in sorted({a for a,b in P if b in(tuck,plain)}):
            v=P.get((a,tuck if a in tail else plain),0)
            if a in tail:
                x=t.at(a,plain)-was.get((a,plain),0);need=min(NEAR,o.gap(a,plain,o.at(a,plain)))
                if t.gap(a,plain,x+v)<need-.4:
                    v=next(k for k in range(v,v+60) if t.gap(a,plain,x+k)>=need-.4);guard+=1
            for b in(tuck,plain):even+=P.get((a,b),0)!=v;P[a,b]=v
        for b in sorted({b for a,b in P if a in(tuck,plain)}):
            v=P.get((plain,b),0)
            for a in(tuck,plain):even+=P.get((a,b),0)!=v;P[a,b]=v
    for a,b in KEEP[K]:
        for q in[b]+[t for t,p in short.items() if p==b]:P.pop((a,q),None)
    dotted,bare=BARE[K];i,j=o.ix[dotted],o.ix[bare];alike=0
    small=set(o.lo)-own
    for n in o.s.order:
        k=o.ix[n]
        for off,x,y in((int(o.kern[i,k]-o.kern[j,k]),(dotted,n),(bare,n)),(int(o.kern[k,i]-o.kern[k,j]),(n,dotted),(n,bare))):
            if (n in small or not off) and P.get(x,0)+off!=P.get(y,0):P[y]=P.get(x,0)+off;alike+=1
    return {k:v for k,v in P.items() if v},even,guard,alike
if __name__=='__main__':
    K,src,trial,dst=sys.argv[1:5];shift,was=load(src)[K];cfg=json.loads((R/'data/release-1.124/manifest.json').read_text());own=set(TTFont(R/f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').getGlyphOrder());P,even,guard,alike=settle(K,was,trial,cfg['short_forms'][K],own)
    assert not any(a in own and b in own for a,b in P);save(dst,{K:(shift,P)});print(K,'пар',len(was),'→',len(P),'у с коротким крючком выровнено',even,'придержано',guard,'і под ударением выровнено',alike)
