import sys,math
sys.path.insert(0,'tools');sys.path.insert(1,'work/vp')
from fontTools.ttLib import TTFont
from outline_rules import dents,breaks,tilted,doubles,drawn
from relax2 import contours,write,relax
R=''
def targets(f,K):
    N=TTFont(R+f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf');O=TTFont(R+f'fonts/ttf/VeryPeriSerif-{K}.ttf');G,H=O['glyf'],f['glyf'];old=set(O.getGlyphOrder())
    same=lambda n:n in old and not G[n].isComposite() and G[n].numberOfContours==H[n].numberOfContours and sorted(G[n].coordinates)==sorted(H[n].coordinates)
    return [n for n in drawn(f,N) if not H[n].isComposite() and not same(n)]
def dist(a,b):
    A=[p for i in range(len(b)) for p in(((b[i][0]*(1-t)+b[(i+1)%len(b)][0]*t),(b[i][1]*(1-t)+b[(i+1)%len(b)][1]*t)) for t in(0,.25,.5,.75))]
    return max(min(math.dist(p[:2],q) for q in A) for p in a)
def smooth(f,K):
    T=targets(f,K);log=[]
    for n in T:
        CC=contours(f,n);new=[];m=0;w=0
        for c in CC:
            c=[p for i,p in enumerate(c) if not(p[:2]==c[i-1][:2] and p[2]==c[i-1][2])]
            d,k=relax(c,set());m+=k
            if k:w=max(w,dist([p for p in d if p[2]],c))
            new.append(d if k else c)
        if new!=CC:write(f,n,new);log.append((n,m,round(w,1)))
    return T,log
if __name__=='__main__':
    K=sys.argv[1];f=TTFont(f'raw-{K}.ttf');cnt=lambda T:{r.__name__:sum(len(r(f,n)) for n in T) for r in(dents,breaks,tilted,doubles)}
    T=targets(f,K);print(K,'до',cnt(T));T,log=smooth(f,K);print(K,'после',cnt(T),'изменено',len(log),'сдвиг макс',max(l[2] for l in log));f.save(f'sm-{K}.ttf')
    rv={}
    for c,g in f.getBestCmap().items():rv.setdefault(g,chr(c))
    for n in T:
        r=[(x.__name__,x(f,n)) for x in(dents,breaks,tilted,doubles) if x(f,n)]
        if r:print('  ',n,rv.get(n,''),r)
