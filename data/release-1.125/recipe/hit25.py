import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import json,sys
sys.path.insert(0,'.')
from space25 import *
from store import load
K=sys.argv[1];path=sys.argv[2];M=REPO_+'/data/release-1.124/masters/';a,b=Rows(K,M+K+'.ttf'),Rows(K,f'{path}/{K}.ttf');sh,P=load(Path(__file__).with_name('spacing25.json'))[K]
P=set(P);sh=set(sh);names=[n for n in b.s.order if b.adv[n]>0 and n!='.notdef' and n!='space' and 'nbspace' not in n]
P|={(x,y) for y in sh for x in names if b.s.edge(x).length>0};n=0;r=[]
for l,q in P:
    if b.s.edge(l).length==0 or b.s.edge(q).length==0:continue
    n+=1;g=b.gap(l,q,b.at(l,q))
    if g<7:
        o=a.gap(l,q,a.at(l,q))
        if g<o-.4:r.append((round(g,1),round(o,1),l,q))
r.sort();print(K,'проверено пар',n,'стало теснее и ближе 7 единиц:',len(r),r[:40])
