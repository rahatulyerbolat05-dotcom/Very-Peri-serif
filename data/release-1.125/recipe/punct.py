import sys
sys.path.insert(0,'.')
from gp import *
from space25 import Rows
from fit25 import MAIN
BEFORE='«‹(„“”‘’"\'-–—/.,…:;[№0123456789';AFTER='»›)“”’‘"\'-–—/.,…:;!?]*0123456789'
class One:
    def __init__(s,K,p,where,letters,ell=30.,noise=4.,amp=20.):
        s.S=NAT[K];cm=s.S.font.getBestCmap();s.w=where;s.M=Model(s.S,2.2,-240,760);s.p=cm[ord(p)];s.side='L' if where=='b' else 'R';s.ell,s.noise,s.amp=ell,noise,amp;P=[]
        for x in letters:
            q=s.S.set(p+x if where=='b' else x+p)
            if len(q)==2:P.append((x,q[0][0],q[1][0],q[0][1]+q[1][2]))
        s.t=float(np.exp(np.median(np.log([s.M.energy(a,b,d) for _,a,b,d in P]))));s.N=[x for x,*_ in P]
        s.F=np.array([feats(s.M,b if where=='b' else a,s.side) for _,a,b,_ in P]);s.Y=np.array([d-s.M.solve(a,b,s.t) for _,a,b,d in P]);s.mu=float(np.median(s.Y))
        s.Ci=np.linalg.inv(s.k(s.F,s.F)+np.eye(len(P))*noise**2);s.al=s.Ci@(s.Y-s.mu);s.loo=s.al/np.diag(s.Ci)
    def k(s,A,B):return s.amp**2*np.exp(-.5*((A[:,None]-B[None])**2).mean(2)/s.ell**2)
    def want(s,setter,glyphs):
        M=Model(setter,2.2,-240,760);G=np.array([feats(M,g,s.side) for g in glyphs]);q=s.k(G,s.F);sd=np.sqrt(np.maximum(s.amp**2-((q@s.Ci)*q).sum(1),0));base=np.array([M.solve(s.p,g,s.t) if s.w=='b' else M.solve(g,s.p,s.t) for g in glyphs]);return base+q@s.al+s.mu,sd
def audit(K,path,kinds=('A','a'),where=('b','a')):
    R=Rows(K,path);cm=R.s.font.getBestCmap();out={}
    for kind in kinds:
        let=[c for c in MAIN if c.isupper()==(kind=='A')];gl=[cm[ord(c)] for c in let];nat=U if kind=='A' else LO
        for w in where:
            for p in(BEFORE if w=='b' else AFTER):
                if ord(p) not in cm or ord(p) not in NAT[K].font.getBestCmap():continue
                o=One(K,p,w,nat);want,sd=o.want(R.s,gl);r=[]
                for c,g,t,e in zip(let,gl,want,sd):
                    x=R.s.placed(p+c if w=='b' else c+p)
                    if x[0]!=(o.p if w=='b' else g) or x[1]!=(g if w=='b' else o.p):r.append((c,None,round(float(e),1),None));continue
                    r.append((c,round(float(x[2]-t),1),round(float(e),1),round(R.s.gap(p+c if w=='b' else c+p),1)))
                out[kind,w,p]=(r,float(np.sqrt((o.loo**2).mean())),float(np.median(abs(o.loo))))
    return out
if __name__=='__main__':
    K=sys.argv[1];lim=float(sys.argv[3]) if len(sys.argv)>3 else 18
    for (kind,w,p),(r,rms,med) in audit(K,sys.argv[2]).items():
        big=[(d,c,e,g) for c,d,e,g in r if d is not None and abs(d)>lim];big.sort();miss=''.join(c for c,d,e,g in r if d is None)
        print(K,('перед ' if w=='b' else 'после ')+('прописной' if kind=='A' else 'строчной'),p,f'(ошибка правила {rms:.0f}/{med:.0f})',' '.join(f'{p+c if w=="b" else c+p}{d:+.0f}±{e:.0f}({g:.0f})' for d,c,e,g in big),('замены: '+miss) if miss else '')
