import sys;sys.path.insert(0,'.')
from draw25 import *
from tips import tips
from rend import shape
class G:
    def __init__(s,C):s.C=C
    def shp(s,c):return shape([segs(r) for r in s.C])
def spots(C,lim=6.):
    return [(x[2],x[3],x[4],x[5]) for x in tips(G(C),'x') if x[1]=='щель' and x[4]<lim and x[6]<34]
def fix(C,w=10.,lim=6.,skip=lambda x,y:False):
    C=[list(r) for r in C];log=[]
    for x,y,a,b in spots(C,lim):
        if skip(x,y):continue
        d=[find(segs(r),x,y)[2] for r in C];i=int(np.argmin(d))
        for ww in (w,w-1.5,w-3):
            try:
                n,z=needle(C[i],[(x,y)],ww);q=[r if j!=i else n for j,r in enumerate(C)]
                s=shape([segs(r) for r in q])
                if s.is_valid and s.geom_type=='Polygon' or s.geom_type=='MultiPolygon':break
            except Exception as e:n=None
        if n is None:log.append((x,y,'не вышло'));continue
        C[i]=n;log.append((x,y,a,z[0]))
    return C,log
if __name__=='__main__':
    for K,L in (('Regular','дЧҶҸбҜҝҹ'),('Italic','жҗЧҶҸбҜҝҹҕцщқңҳҷ')):
        F_=A[K]
        for c in L:
            C=raw(F_,F_.n(c)) if not (K=='Regular' and c=='б') else be_regular(F_)[0]
            N,log=fix(C);print(K,c,log,'осталось',spots(N))
