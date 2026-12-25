import json,sys
from space26 import *
import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from fit25 import MAIN,SLACK,TAIL
from store import save
from text_rules import LEVELS
TE='uni0442';NEAR=2;FORMS=('flag','short','short.flag','flat','context','alternate','tuck')
def loose(sd):return float(np.clip(.55*sd,2.5,8.))
def unreachable(path):
    f=TTFont(path);o=subset.Options();o.layout_features=['*'];s=subset.Subsetter(o);s.populate(unicodes=list(f.getBestCmap()));s._closure_glyphs(f);return set(f.getGlyphOrder())-s.glyphs_gsubed
def fit(K,path,found):
    R=Rows(K,path);cm=R.s.font.getBestCmap();G={(a,b):(g,e,f) for a,b,g,e,f in found};off=unreachable(path);up=set(R.up);main={cm[ord(c)] for c in MAIN};plain=lambda n:n in main or n.split('.')[0] in main and n.split('.',1)[-1] in FORMS;J=int(np.argmin(abs(LEVELS-300)));stem=lambda n:float(R.s.side(n)[1][J]);bare={};P={}
    for n in R.s.order:
        b=TAIL.get(n.split('.')[0])
        if b:
            q=b+'.ss11' if n.endswith('.ss11') and b+'.ss11' in R.adv else b;q=q if q in R.adv else cm[int(q[3:7],16)];bare[n]=(q,stem(n)-stem(q))
    for (a,b),(goal,sd,floor) in G.items():
        if a in off or b in off or a not in up and b in up and not(plain(a) and plain(b)):continue
        if TE in(a,b) and a not in up and b not in up:floor=FLOOR[K]['aa']
        x=R.at(a,b)
        if a in bare and (bare[a][0],b) in G:
            q,s=bare[a];low=G[q,b][0]+s-SLACK[K]
            if goal<low:goal=min(low,max(x,goal))
        d=x-goal;t=NEAR if TE in(a,b) else loose(sd)
        if TE in(a,b):k=-d if abs(d)>t else 0.
        else:k=-float(np.sign(d))*max(0.,abs(d)-t)
        if (k or R.gap(a,b,x)<floor-1.5) and R.gap(a,b,x+k)<floor-1.5:k=reach(R,a,b,min(x+k,goal),floor)-x
        k=int(round(k))
        if k:P[a,b]=k
    joined=[(first,rest.Component[-1],rest.LigGlyph) for l in R.s.font['GSUB'].table.LookupList.Lookup for t in l.SubTable for t in[getattr(t,'ExtSubTable',t)] if t.LookupType==4 for first,row in t.ligatures.items() for rest in row]
    for first,last,l in joined:
        if first in up and last in up and l not in off:
            for (a,b),k in list(P.items()):
                if a==last:P[l,b]=k
                if b==first:P[a,l]=k
    return P
if __name__=='__main__':
    K,path,out=sys.argv[1:4];found=[q for kind in('AA','aa','Aa','aA') for q in json.load(open(f'sp-{K}-{kind}.json'))];P=fit(K,path,found);save(out,{K:({},P)});v=np.array(list(P.values()));print(K,'пар',len(P),'медиана |k|',float(np.median(abs(v))),'крайние',v.min(),v.max())
