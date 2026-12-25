import json,os,sys
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont
REPO=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3])
MASTERS=REPO/'data/release-1.125/masters'
WIDTHS={'uni0414':dict(low=60,top=40),'uni04D8':dict(w=45),'uni042A':dict(a=30)}
def points(f,g):
    c,e,q=f['glyf'][g].getCoordinates(f['glyf']);return np.array(c,float),list(e),[int(v&1) for v in q]
def lean(P,t):Q=P.copy();Q[:,0]-=t*P[:,1];return Q
def back(P,t):Q=P.copy();Q[:,0]+=t*P[:,1];return Q
def de(f,K,t,low,top):
    P,e,_=points(f,'uni0414');left=set(range(0,21))|set(range(46,53))|set(range(59,67)) if K=='Regular' else set(range(16,42))|set(range(50,57))|{69,70}
    D=np.interp(P[:,1],[40,695],[low,top]);q=P.copy()
    for k in range(len(P)):q[k,0]+=(D[k] if k in left else 0)-low
    return q,low
def schwa(f,K,t,w):
    P,e,_=points(f,'uni04D8');Q=lean(P,t);x=Q[:,0];Y=x.copy();n=e[0]+1
    low,rim,hole,lip=((range(21,40),(40,41),(*range(49,63),71),range(66,71)) if K=='Regular' else (range(20,33),(33,34,35),(*range(41,54),60),(57,58,59)))
    for part,r in((low,x[:n]),(hole,x[n:])):
        for k in part:Y[k]=x[k]+w*max(0.,r.max()-x[k])/(r.max()-r.min())
    for k in(*rim,*lip):Y[k]=x[k]+w
    Q[:,0]=Y-w;return back(Q,t),w
def hard(f,K,t,a):
    P,e,_=points(f,'uni042A');Q=lean(P,t);x=Q[:,0];Y=x.copy()
    tip,corner,handles,end=(range(14,29),12,(13,),15) if K=='Regular' else (range(29,46),26,(27,28,29),30)
    Y[list(tip)]+=a;x0,x1=x[corner],x[end];n0=x0+min(a*.32,13);k=(n0-(x1+a))/(x0-x1);Y[corner]=n0
    for i in handles:Y[i]=n0+(x[i]-x0)*k
    Q[:,0]=Y-a;return back(Q,t),a
MAKE={'uni0414':de,'uni04D8':schwa,'uni042A':hard}
def outlines(K):
    f=TTFont(MASTERS/f'{K}.ttf');t=float(np.tan(np.radians(-f['post'].italicAngle)));D={}
    for g,size in WIDTHS.items():
        q,narrower=MAKE[g](f,K,t,**size);_,e,on=points(f,g);R=[];s=0
        for k in e:R.append([[int(round(x)),int(round(y)),o] for (x,y),o in zip(q[s:k+1],on[s:k+1])]);s=k+1
        D[g]={'advance':f['hmtx'][g][0]-narrower,'rings':R}
    return D
if __name__=='__main__':
    line=lambda v:json.dumps(v,separators=(',',':'))
    Path(sys.argv[1]).write_text('{\n'+',\n'.join(f'"{K}":{{\n'+',\n'.join(f'"{g}":{line(d)}' for g,d in outlines(K).items())+'\n}' for K in('Regular','Italic'))+'\n}\n')
