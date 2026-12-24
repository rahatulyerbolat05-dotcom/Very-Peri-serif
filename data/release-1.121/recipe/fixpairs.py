import sys;sys.path.insert(0,'trial-12')
from collide import *
from build12 import SIDES,COMP
from build_r import SRC
SRCS={c:(l or c,r or c) for c,(l,r) in SIDES.items()};SRCS.update({chr(u):(b,b) for u,b,_ in COMP})
SRCS.update({'Ј':('І','І'),'ј':('і','і'),'Ѕ':('З','С'),'ѕ':('з','с'),'Ӏ':('І','І'),'ӏ':('І','І')})
LOW=set(lo(UP)+lo(NU));CAP=set(UP+NU+'Ӏӏ')
OLD={K:{n for n in TTFont(SRC%K).getGlyphOrder() if not n.startswith('uni04')} for K in('Regular','Italic')}
def job(a):
    path,K,fe,lang,words,R=a;P=Pairs(path,fe,lang=lang);B=Pairs(SRC%K,{'ss11':True} if lang and K=='Regular' else fe,lang=lang);out={};log=[]
    for w in words:
        g=P.gap(w)
        if not g or g[2]>=R or (g[0] in OLD[K] and g[1] in OLD[K]):continue
        s=SRCS.get(w[0],(w[0],w[0]))[1]+SRCS.get(w[1],(w[1],w[1]))[0];b=B.gap(s)
        need=R;amax=0
        if b and b[2]<R:
            need=b[2];amax=b[3]*1.1+40 if b[3]>0 else 0
        r,x=P.lay(w);A,C=r[0][1],r[1][1]
        def ok(v):
            c=translate(C,v,0)
            return A.intersection(c).area<=amax if amax else A.distance(c)>=need-.5
        if ok(0):continue
        v=1
        while not ok(v) and v<400:v+=1
        if g[2]>=3.9 and v>20:continue
        out[g[0],g[1]]=max(v,out.get((g[0],g[1]),0));log.append((w,v))
    return out,log
def run(path,K,R=10,extra=()):
    import concurrent.futures as cf
    W=[w for w in allpairs() if not(w[0] in LOW and w[1] in CAP and w[1] not in 'ӏ')];sets=[({},None)]
    sets+=[({'ss11':True},None),({'ss01':True},None),({},'sr'),({},'mk')] if K=='Regular' else [({},'sr'),({},'mk'),({'ss04':True,'ss03':True,'ss05':True,'ss06':True},None),({'ss01':True},None)]
    jobs=[(path,K,fe,la,W[i::4],R) for fe,la in sets for i in range(4)];res={};logs=[]
    with cf.ProcessPoolExecutor(4) as ex:
        for o,l in ex.map(job,jobs):
            for k,v in o.items():res[k]=max(v,res.get(k,0))
            logs+=l
    return res,logs
if __name__=='__main__':
    for K in('Regular','Italic'):
        res,log=run(f'raw-{K}.ttf',K);z=sorted({(v,w) for w,v in log},reverse=True);print(K,len(res),'пар',' '.join(f'{w}+{v}' for v,w in z[:220]))
