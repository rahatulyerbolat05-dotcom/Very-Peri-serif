import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import json,sys
sys.path.insert(0,'.')
from space25 import *
NEAR=9.5
def safe(K,Z):
    off=set(json.load(open(f'unreach-{K}.json')))
    M=REPO_+'/data/release-1.124/masters/';o=Rows(K,M+K+'.ttf');t=Rows(K,f't25/{K}.ttf');sh=Z['shift'];P={tuple(k.split(' ')):v for k,v in Z['kern'].items()};marks={g for g,c in t.s.font['GDEF'].table.GlyphClassDef.classDefs.items() if c==3};ink=[n for n in t.s.order if n not in marks and n!='.notdef' and t.s.edge(n).length>0]
    seen=set(P)|{(x,y) for y in sh for x in ink};n=0;log=[]
    for a,b in seen:
        if a in off or b in off or t.s.edge(a).length==0 or t.s.edge(b).length==0:continue
        x=t.at(a,b)+sh.get(b,0)+P.get((a,b),0);g=t.gap(a,b,x)
        if g>=NEAR-.4:continue
        w=o.gap(a,b,o.at(a,b));need=min(NEAR,w)
        if (a,b) not in P and b in sh:need=NEAR
        if g>=need-.4:continue
        lo,hi=x,x+20.
        while t.gap(a,b,hi)<need:hi+=20.
        for _ in range(8):
            m=(lo+hi)/2
            if t.gap(a,b,m)>=need:hi=m
            else:lo=m
        P[a,b]=P.get((a,b),0)+int(np.ceil(hi-x));n+=1;log.append((a,b,round(w),round(g),P[a,b]))
    Z['kern']={f'{a} {b}':k for (a,b),k in P.items() if k and a not in off and b not in off};return n,log
if __name__=='__main__':
    K=sys.argv[1];Z=json.load(open('letters25.json'))[K]
    for k,v in json.load(open(f'pk-{K}.json'))['kern'].items():assert k not in Z['kern'],k;Z['kern'][k]=v
    from slim import slim
    P=slim(K,{tuple(k.split(' ')):v for k,v in Z['kern'].items()},9,4,2);Z['kern']={f'{a} {b}':v for (a,b),v in P.items()}
    n,log=safe(K,Z);json.dump(Z,open(f'space-{K}.json','w'));print(K,'пар',len(Z['kern']),'раздвинуто предохранителем',n,log[:12])
