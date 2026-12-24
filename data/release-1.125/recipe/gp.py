from model import *
U='ABCDEFGHIJKLMNOPQRSTUVWXYZ';LO='abcdefghijklmnopqrstuvwxyz'
BAND={'AA':(-20,740),'aa':(-20,520),'Aa':(-20,740),'aA':(-20,740)}
def feats(M,g,side,mir=False,D=140.):
    a,b=M.prof(g);v=b if side=='R' else -a
    ok=np.isfinite(v);e=v[ok].max();d=np.where(ok,e-v,D*1.4);d=np.minimum(d,D*1.4);d=np.where(d>D,D,d)
    k=np.exp(-.5*(np.arange(-3,4)/1.5)**2);k/=k.sum();d=np.convolve(np.pad(d,3,'edge'),k,'valid');return d[::3]
def ext(M,g,side):
    a,b=M.prof(g);v=b if side=='R' else a;v=v[np.isfinite(v)];return v.max() if side=='R' else v.min()
class Rule:
    def __init__(s,K,kind,p=2.2,ell=(60.,60.),noise=5.,amp=14.,mirror=True,extra=()):
        s.K=K;s.kind=kind;lo,hi=BAND[kind];s.S=NAT[K];s.M=Model(s.S,p,lo,hi);cm=s.S.font.getBestCmap();A=U if kind[0]=='A' else LO;B=U if kind[1]=='A' else LO;P=[]
        for x in A:
            for y in B:
                q=s.S.set(x+y)
                if len(q)==2:P.append((x+y,q[0][0],q[1][0],q[0][1]+q[1][2]))
        E=np.array([s.M.energy(a,b,d) for _,a,b,d in P]);s.t=float(np.exp(np.median(np.log(E))));s.ell=ell;s.noise=noise;s.amp=amp
        X=[];Y=[];N=[]
        for w,a,b,d in P:
            r=d-s.M.solve(a,b,s.t);X.append((feats(s.M,a,'R'),feats(s.M,b,'L')));Y.append(r);N.append(w)
        if mirror and kind in('AA','aa'):
            for i in range(len(P)):X.append((X[i][1],X[i][0]));Y.append(Y[i]);N.append('~'+N[i])
        s.F=np.array([x[0] for x in X]);s.G=np.array([x[1] for x in X]);s.Y=np.array(Y);s.N=N;s.mu=float(np.median(Y))
        C=s.kern(s.F,s.G,s.F,s.G)+np.eye(len(Y))*noise**2;s.Ci=np.linalg.inv(C);s.al=s.Ci@(s.Y-s.mu)
        s.loo=s.al/np.diag(s.Ci)
    def kern(s,F1,G1,F2,G2):
        d=lambda A,B:((A[:,None]-B[None])**2).mean(2)
        return s.amp**2*np.exp(-.5*d(F1,F2)/s.ell[0]**2-.5*d(G1,G2)/s.ell[1]**2)
    def predict(s,setter,pairs):
        M=Model(setter,s.M.p,s.M.lo,s.M.hi);F_=np.array([feats(M,a,'R') for a,_ in pairs]);G_=np.array([feats(M,b,'L') for _,b in pairs]);k=s.kern(F_,G_,s.F,s.G);m=k@s.al+s.mu
        sd=np.sqrt(np.maximum(s.amp**2-((k@s.Ci)*k).sum(1),0));base=np.array([M.solve(a,b,s.t) for a,b in pairs]);return base+m,sd
if __name__=='__main__':
    for K in NAT:
        for kind in('AA','aa','Aa'):
            best=[]
            for ell in(12.,18.,25.,35.):
                for noise in(3.,6.):
                    r=Rule(K,kind,ell=(ell,ell),noise=noise,amp=18.);n=sum(1 for w in r.N if w[0]!='~');e=r.loo[:n];best.append((float(np.sqrt((e**2).mean())),ell,noise,float(np.median(np.abs(e))),float(np.quantile(np.abs(e),.9))))
            print(K,kind,[tuple(round(x,1) for x in b) for b in sorted(best)[:3]])
