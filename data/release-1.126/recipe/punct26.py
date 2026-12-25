import json,sys,unicodedata
from space26 import *
import numpy as np
from both import Both,twin
from punct import AFTER,BEFORE,LO,NAT,One,U
from punct25 import SAME
from store import save
NARROW,LETTER='ДӘЪ','т'
SAME={**SAME,'endash':['uni2012'],'periodcentered':['periodcentered.loca']}
def signs(K,s):
    a,b=NAT[K].font.getBestCmap(),s.font.getBestCmap();return ''.join(chr(c) for c in sorted(set(a)&set(b)) if c>32 and unicodedata.category(chr(c))[0] in 'PSN' and unicodedata.category(chr(c))!='Sk' and a[c]==b[c])
class Marks:
    def __init__(s,K):s.K,s.c,s.cm=K,{},NAT[K].font.getBestCmap()
    def want(s,p,w,letters,setter,glyphs):
        q=p if w=='b' else twin(p);both=q and twin(q) and ord(q) in s.cm and ord(twin(q)) in s.cm;k=(q,'both',letters) if both else (p,w,letters)
        if k not in s.c:s.c[k]=Both(s.K,q,letters) if both else One(s.K,p,w,letters)
        o=s.c[k];t,e=o.wants(setter,glyphs,w) if both else o.want(setter,glyphs);near=[o.S.gap(p+x if w=='b' else x+p) for x in letters];return t,e,float(np.sqrt((o.loo**2).mean())),max(10.,float(np.quantile([v for v in near if v==v],.12)))
def fix(K,path,sides='ba'):
    R,O=Rows(K,path),Rows(K,str(REPO/f'data/release-1.125/masters/{K}.ttf'));cm=R.s.font.getBestCmap();names=set(R.s.order);P={};log=[];every=signs(K,R.s);M=Marks(K)
    for kind,letters in(('a',LETTER if K=='Regular' else ''),('A',NARROW)):
        if not letters:continue
        glyphs=[cm[ord(c)] for c in letters];nat=U if kind=='A' else LO;own=kind=='a'
        for w in sides:
            for p in(every if own else BEFORE if w=='b' else AFTER):
                if ord(p) not in cm or ord(p) not in M.cm:continue
                m=cm[ord(p)];want,sd,rms,low=M.want(p,w,nat,R.s,glyphs);past=None if own else M.want(p,w,nat,O.s,glyphs)[0]
                for i,(c,g,t,e) in enumerate(zip(letters,glyphs,want,sd)):
                    q=p+c if w=='b' else c+p;x=R.s.placed(q)
                    if not x or x[0]!=(m if w=='b' else g) or x[1]!=(g if w=='b' else m):continue
                    d=float(x[2]-t);z=float(np.clip(.55*e+.3*rms,5.,16.));gap=R.s.gap(q);u=0.
                    if past is not None:u=float(O.s.placed(q)[2]-past[i]);z=max(z,abs(u)+1. if u*d>0 else 0.)
                    k=-np.sign(d)*max(0.,abs(d)-z)
                    if k<0:
                        f=min(gap,low);a,b=(m,g) if w=='b' else (g,m)
                        while k<0 and R.gap(a,b,x[2]+k)<f-.5:k+=1.
                    k=int(round(min(k,0) if d>0 else k))
                    if abs(k)<4:continue
                    log.append((q,round(d),round(u),round(e),round(rms),round(gap),k));A=[m,*SAME.get(m,[])];A+=[a+'.case' for a in A]
                    for a in A:
                        if a in names:P[(a,g) if w=='b' else (g,a)]=k
    return P,log
if __name__=='__main__':
    K,path,out,sides=sys.argv[1:5];P,log=fix(K,path,sides);save(out,{K:({},P)});print(K,'пар',len(P),'видимых',len(log))
    for q,d,u,e,r,g,k in log:print(f'  {q} отклонение {d:+d}±{e}, в 1.125 {u:+d} (ошибка правила {r}) зазор {g}→{g+k} кернинг {k:+d}')
