import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import sys;sys.path.insert(0,'.')
from model import *
from fontTools.pens.recordingPen import DecomposingRecordingPen
def norm(s,n):
    p=DecomposingRecordingPen(s.glyphs);s.glyphs[n].draw(p);P=[q for o,a in p.value for q in a if q is not None]
    if not P:return None,0
    x0=min(q[0] for q in P);return tuple((o,tuple((round(q[0]-x0),round(q[1])) if q is not None else None for q in a)) for o,a in p.value),x0
def clones(K,path):
    a=NAT[K];b=Setter(open(path,'rb').read());own=set(a.order);D={}
    for n in a.order:
        k,x=norm(a,n)
        if k is not None:D.setdefault(k,[]).append((n,x,a.font['hmtx'][n][0]))
    C={}
    for n in b.order:
        if n in own:continue
        k,x=norm(b,n)
        if k in D:C[n]=[(m,round(x-y),b.font['hmtx'][n][0]-w) for m,y,w in D[k]]
    return C
if __name__=='__main__':
    for K in NAT:
        C=clones(K,REPO_+f'/data/release-1.124/masters/{K}.ttf');cy={n:v for n,v in C.items() if n.startswith('uni04')};print(K,len(C),'кириллических',len(cy));print('  совпадают полностью',' '.join(f'{n}={v[0][0]}' for n,v in cy.items() if any(q[1]==0 and q[2]==0 for q in v)));print('  рисунок тот же, поля другие',{n:v for n,v in cy.items() if not any(q[1]==0 and q[2]==0 for q in v)})
