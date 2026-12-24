import os
from pathlib import Path
REPO_=os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3])
import json,sys
sys.path.insert(0,'.')
from punct import *
from clones import clones
QUOTES='“”‘’"\''
ACCENT='ёйЁЙ'
SAME={'hyphen':['uni2010','uni2011'],'emdash':['uni2015'],'quotedblbase':['quotesinglbase']}
KIN={'uni0437':['uni0499','uni04DF'],'uni0417':['uni0498','uni04DE'],'uni0415':[],'uni0435':[]}
def fix(K,path,shifted):
    R=Rows(K,path);cm=R.s.font.getBestCmap();names=set(R.s.order);own=set(clones(K,REPO_+f'/data/release-1.124/masters/{K}.ttf'));P={};log=[]
    for kind in('A','a'):
        let=[c for c in MAIN if c.isupper()==(kind=='A')];gl=[cm[ord(c)] for c in let];nat=U if kind=='A' else LO
        for w in('b','a'):
            for p in(BEFORE if w=='b' else AFTER):
                if ord(p) not in cm or ord(p) not in NAT[K].font.getBestCmap():continue
                o=One(K,p,w,nat);want,sd=o.want(R.s,gl);rms=float(np.sqrt((o.loo**2).mean()));low=max(10.,float(np.quantile([o.S.gap(p+x if w=='b' else x+p) for x in nat],.12)))
                for c,g,t,e in zip(let,gl,want,sd):
                    if g in own or g in NAT[K].order or (c in ACCENT and p in QUOTES):continue
                    x=R.s.placed(p+c if w=='b' else c+p)
                    if x[0]!=(o.p if w=='b' else g) or x[1]!=(g if w=='b' else o.p):continue
                    d=float(x[2]-t);z=float(np.clip(.55*e+.3*rms,5.,16.));lim=45. if rms<=22 else 22.;k=-np.sign(d)*min(max(0.,abs(d)-z),lim);gap=R.s.gap(p+c if w=='b' else c+p)
                    if k<0:
                        f=min(gap,low);a,b=(o.p,g) if w=='b' else (g,o.p)
                        while k<0 and R.gap(a,b,x[2]+k)<f-.5:k+=1.
                    k=int(round(min(k,0) if d>0 else k))
                    if abs(k)<4:continue
                    log.append((K,kind,w,p,c,round(d),round(gap),k));A=[o.p,*SAME.get(o.p,[])];A+=[a+'.case' for a in A if a+'.case' in names]
                    for a in A:
                        if a not in names:continue
                        for q in[g,*KIN.get(g,[])]:P[(a,q) if w=='b' else (q,a)]=k
    return P,log
if __name__=='__main__':
    K=sys.argv[1];P,log=fix(K,sys.argv[2],None);json.dump({'kern':{f'{a} {b}':k for (a,b),k in P.items()},'log':log},open(f'pk-{K}.json','w'));print(K,'пар',len(P),'видимых',len(log))
    for kind in('A','a'):
        for w in('b','a'):
            r={}
            for _,kk,ww,p,c,d,g,k in log:
                if kk==kind and ww==w:r.setdefault(p,[]).append(f'{c}{k:+d}({g}→{g+k})')
            for p,v in r.items():print('  ','перед' if w=='b' else 'после',p,' '.join(v))
