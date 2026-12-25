import json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=Path(os.environ.get('VERY_PERI_REPO') or HERE.parents[2]);os.environ['VERY_PERI_REPO']=str(REPO)
sys.path[1:1]=[str(REPO/'data/release-1.125/recipe'),str(REPO/'data/release-1.124/recipe'),str(REPO/'tools')]
from space25 import FLOOR,Rows,rule
NEW={'Regular':('uni0442','uni0414','uni04D8','uni042A'),'Italic':('uni0414','uni04D8','uni042A')}
def reach(R,a,b,x,floor):
    lo,hi=x,x+60.
    while R.gap(a,b,hi)<floor:hi+=40.
    for _ in range(13):
        m=(lo+hi)/2
        if R.gap(a,b,m)>=floor:hi=m
        else:lo=m
    return hi
def measure(K,kind,path):
    R=Rows(K,path);r=rule(K,kind);A,B=(R.up if q=='A' else R.lo for q in kind);P=[(a,b) for a in A for b in B if a in NEW[K] or b in NEW[K]];out=[]
    if not P:return out
    for (a,b),t,e in zip(P,*r.predict(R.s,P)):
        d=R.at(a,b);fl=FLOOR[K][kind];w=R.gap(a,b,t);goal=t
        if kind[1]=='a' and w>=3:fl=min(fl,max(w-.1,4.))
        if w<fl:goal=d if t<d and R.gap(a,b,d)<=fl else reach(R,a,b,t,fl)
        out.append((a,b,round(float(goal),1),round(float(e),1),round(float(fl),1)))
    return out
if __name__=='__main__':
    K,kind,path,out=sys.argv[1:5];json.dump(measure(K,kind,path),open(out,'w'))
