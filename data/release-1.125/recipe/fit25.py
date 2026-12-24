import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import glob,json,sys,unicodedata
import numpy as np
from fontTools.ttLib import TTFont
from clones import clones
from space25 import Rows,groups
from text_rules import LEVELS
MAIN='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';MAIN+=MAIN.lower()
SHIFT={'Regular':{'uni042D':46,'uni0417':10,'uni0437':15},'Italic':{'uni042D':47,'uni0437':24}}
KIN={'uni0437':['uni0499','uni04DF'],'uni0417':['uni0498','uni04DE'],'uni042D':[]}
TAIL={'uni0446':'uni0438','uni0449':'uni0448','uni04A3':'uni043D','uni049B':'uni043A','uni04B3':'uni0445','uni04B7':'uni0447','uni0497':'uni0436','uni0426':'uni0418','uni0429':'uni0428','uni04A2':'uni041D','uni049A':'uni041A','uni04B2':'uni0425','uni04B6':'uni0427','uni0496':'uni0416'}
SLACK={'Regular':30,'Italic':40}
ROOT={'Ҹ':'Ч','ҹ':'ч'}
ENDS={'uni04A4':'uni0413','uni04A5':'uni0433'}
def load(tag,K):
    D={}
    for p in glob.glob(f'sp-{tag}-{K}-*.json'):
        for a,b,d,e,g,fl in json.load(open(p)):D[a,b]=(d,e,g,fl)
    return D
def limit(sd):return float(np.clip(.55*sd,2.5,8.))
def plan(tag,K,src,clone,own,least=3,rare=30,near=12):
    D=load(tag,K);R=Rows(K,src);order=R.s.order;cm=R.s.font.getBestCmap();sh={}
    for g,v in SHIFT[K].items():
        for n in[g,*KIN[g]]:sh[n]=v
    main={cm[ord(c)] for c in MAIN};ismain=lambda n:n in main or n.split('.')[0] in main and n.split('.',1)[-1] in('flag','short','short.flag','flat','context','alternate','tuck')
    J=int(np.argmin(abs(LEVELS-300)));stem=lambda n:float(R.s.side(n)[1][J]);mid=lambda a,b:R.at(a,b)+float(R.s.side(b)[0][J])-stem(a)
    base={}
    for n in order:
        b=TAIL.get(n.split('.')[0])
        if b:
            q=b+'.ss11' if n.endswith('.ss11') and b+'.ss11' in R.adv else b;q=cm.get(int(q[3:7],16),q) if q not in R.adv else q;base[n]=(q,stem(n)-stem(q))
    P={};T={};held=lifted=0;up=set(R.up)
    def root(n):
        q=n.split('.')[0]
        if q in main:return q
        if q in TAIL:g=cm.get(int(TAIL[q][3:7],16))
        elif q.startswith('uni') and len(q)==7:c=chr(int(q[3:],16));g=cm.get(ord(ROOT.get(c,unicodedata.normalize('NFD',c)[0])))
        else:g=None
        return g if g in main else None
    rootl={n:cm.get(int(ENDS[n][3:7],16)) if n in ENDS else root(n) for n in order};rootr={n:root(n) for n in order}
    def lift(a,b,x,fl):
        lo,hi=x,x+60.
        while R.gap(a,b,hi)<fl:hi+=40.
        for _ in range(9):
            m=(lo+hi)/2
            if R.gap(a,b,m)>=fl:hi=m
            else:lo=m
        return hi
    for (a,b),(d,e,g,fl) in sorted(D.items(),key=lambda w:not(w[0][0] in main and w[0][1] in main)):
        if (a in clone or a in own) and (b in clone or b in own):continue
        if a not in up and b in up and not(ismain(a) and ismain(b)):continue
        dx=R.at(a,b);goal=dx-d
        if a in base and (base[a][0],b) in D:
            q,off=base[a];lim=R.at(q,b)-D[q,b][0]+off-SLACK[K]
            if goal<lim:goal=min(max(goal,lim),max(dx,goal));held+=1
        d=dx+sh.get(b,0)-goal;t=limit(e);k=-np.sign(d)*max(0.,abs(d)-t)
        if not(ismain(a) and ismain(b)):s0=sh.get(b,0);u,v=rootl[a],rootr[b];c,w=(T.get((u,v),0.),near) if u and v and abs(mid(a,b)-mid(u,v))<=6 else (0.,rare);k=float(np.clip(k+s0,c-w,c+w)-s0)
        x=dx+sh.get(b,0)+k
        if k!=0 or g<fl-1.5:
            if R.gap(a,b,x)<fl-1.5:k+=lift(a,b,x,fl)-x;lifted+=1
        k=int(round(k))
        if a in main and b in main:T[a,b]=k+sh.get(b,0)
        if abs(k)>=least:P[a,b]=k
    lig=[n for n in order if '_' in n.split('.')[0] and n.startswith('uni')];A={'A':'uni0410','E':'uni0415','K':'uni041A'};first,last={},{}
    for l in lig:q=l.split('_');first.setdefault(cm.get(int(A.get(q[0],q[0])[3:7],16)),[]).append(l);last.setdefault(cm.get(int(A.get(q[-1],q[-1])[3:7],16)),[]).append(l)
    for (a,b),k in list(P.items()):
        for l in last.get(a,[]):P[l,b]=k
        for l in first.get(b,[]):P[a,l]=k
    return P,sh,(held,lifted)
if __name__=='__main__':
    tag=sys.argv[1];out={}
    for K in('Regular','Italic'):
        p=REPO_+f'/data/release-1.124/masters/{K}.ttf';own=set(TTFont(REPO_+f'/reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').getGlyphOrder());P,sh,held=plan(tag,K,f't25/{K}.ttf',set(clones(K,p)),own);v=np.array(list(P.values()));print(K,'пар',len(P),'придержано у букв с хвостом и раздвинуто до просвета',held,'медиана |k|',float(np.median(abs(v))),'крайние',int(v.min()),int(v.max()))
        out[K]={'shift':sh,'kern':{f'{a} {b}':k for (a,b),k in P.items()}}
    json.dump(out,open('spacing25.json','w'))
