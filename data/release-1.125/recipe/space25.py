import json,os,pickle,sys,unicodedata
from gp import *
from text_rules import kerning
from shapely.affinity import translate
FLOOR={'Regular':{'AA':9.5,'aa':11.,'Aa':11.,'aA':11.},'Italic':{'AA':10.,'aa':11.,'Aa':11.,'aA':11.}}
def groups(s):
    f=s.font;cm=f.getBestCmap();inv={}
    for c,n in cm.items():inv.setdefault(n,[]).append(c)
    up,lo=[],[]
    for n in f.getGlyphOrder():
        b=n.split('.')[0]
        if '_' in b:continue
        c=[x for x in inv.get(b,[]) if 0x400<=x<0x530]
        if not c or unicodedata.category(chr(c[0]))[0]=='M':continue
        (up if unicodedata.category(chr(c[0]))=='Lu' else lo).append(n)
    return up,lo
def rule(K,kind):
    p=f'rule-{K}-{kind}.pkl'
    if not os.path.exists(p):
        r=Rule(K,kind,ell=(35.,35.),noise=4.,amp=18.);r.S=None;r.M=(r.M.p,r.M.lo,r.M.hi);own=f'{p}.{os.getpid()}';pickle.dump(r,open(own,'wb'));os.replace(own,p)
    r=pickle.load(open(p,'rb'));r.M=Model(NAT[K],*r.M);return r
class Rows:
    def __init__(s,K,path):
        s.K=K;s.s=Setter(open(path,'rb').read());s.up,s.lo=groups(s.s);s.ix=s.s.font.getReverseGlyphMap();s.kern=kerning(s.s.font,'cyrl');s.adv={n:s.s.font['hmtx'][n][0] for n in s.s.order}
    def at(s,a,b):return s.adv[a]+int(s.kern[s.ix[a],s.ix[b]])
    def gap(s,a,b,dx):return s.s.edge(a).distance(translate(s.s.edge(b),dx,0))
    def measure(s,kind,part=0,parts=1):
        r=rule(s.K,kind);A=s.up if kind[0]=='A' else s.lo;B=s.up if kind[1]=='A' else s.lo;P=[(a,b) for a in A[part::parts] for b in B];want,sd=r.predict(s.s,P);out=[]
        for (a,b),t,e in zip(P,want,sd):
            d=s.at(a,b);fl=FLOOR[s.K][kind];g=s.gap(a,b,d);goal=t;w=s.gap(a,b,t)
            if kind[1]=='a' and w>=3:fl=min(fl,max(w-.1,4.))
            if w<fl:
                if t<d and g<=fl:goal=d
                else:
                    lo,hi=t,max(t,d)+140
                    for _ in range(13):
                        m=(lo+hi)/2
                        if s.gap(a,b,m)>=fl:hi=m
                        else:lo=m
                    goal=hi
            out.append((a,b,round(float(d-goal),1),round(float(e),1),round(g,1),round(float(fl),1)))
        return out
if __name__=='__main__':
    K,kind,part,parts,path,tag=sys.argv[1:7];json.dump(Rows(K,path).measure(kind,int(part),int(parts)),open(f'sp-{tag}-{K}-{kind}-{part}.json','w'))
