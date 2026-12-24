import math,numpy as np
from scipy.optimize import least_squares
T=np.linspace(0,1,25)
def bez(p,t=T):
    p=np.asarray(p,float);u=1-t;b=np.stack([u**3,3*u*u*t,3*u*t*t,t**3],1);return b@p
def curv(p,t=T):
    p=np.asarray(p,float);u=1-t
    d=3*(np.outer(u*u,p[1]-p[0])+np.outer(2*u*t,p[2]-p[1])+np.outer(t*t,p[3]-p[2]))
    e=6*(np.outer(u,p[2]-2*p[1]+p[0])+np.outer(t,p[3]-2*p[2]+p[1]))
    v=np.hypot(d[:,0],d[:,1])+1e-9;return(d[:,0]*e[:,1]-d[:,1]*e[:,0])/v**3,v
def at(ps,y):
    for p in ps:
        c=np.asarray(p,float);a,b=c[0,1],c[3,1];lo,hi=min(a,b),max(a,b)
        if lo-1e-6<=y<=hi+1e-6:
            r=np.roots([-c[0,1]+3*c[1,1]-3*c[2,1]+c[3,1],3*c[0,1]-6*c[1,1]+3*c[2,1],-3*c[0,1]+3*c[1,1],c[0,1]-y])
            r=[z.real for z in r if abs(z.imag)<1e-7 and -1e-6<=z.real<=1+1e-6]
            if r:return float(bez(c,np.array([r[0]]))[0,0])
    q=min(ps,key=lambda p:min(abs(p[0][1]-y),abs(p[3][1]-y)));return q[0][0] if abs(q[0][1]-y)<abs(q[3][1]-y) else q[3][0]
def chain(nodes,targets,wt=1.,wj=60.,wf=.9,k0=None,k1=None):
    free=[];x0=[];lo=[];hi=[]
    def var(v,a,b):free.append(1);x0.append(v);lo.append(a);hi.append(b);return len(x0)-1
    idx=[]
    for n in nodes:
        e={}
        for k in('x','y','a'):
            v=n[k]
            if isinstance(v,tuple):e[k]=('v',var(v[0],v[1],v[2]))
            else:e[k]=('c',v)
        idx.append(e)
    H=[]
    for i in range(len(nodes)-1):
        d=math.dist((val(nodes[i]['x']),val(nodes[i]['y'])),(val(nodes[i+1]['x']),val(nodes[i+1]['y'])))
        H.append((var(d*.34,d*.12,d*.75),var(d*.34,d*.12,d*.75)))
    get=lambda e,X:X[e[1]] if e[0]=='v' else e[1]
    def build(X):
        P=[(get(e['x'],X),get(e['y'],X),math.radians(get(e['a'],X))) for e in idx];r=[]
        for i,(h,g) in enumerate(H):
            a,b=P[i],P[i+1];r.append([(a[0],a[1]),(a[0]+X[h]*math.cos(a[2]),a[1]+X[h]*math.sin(a[2])),(b[0]-X[g]*math.cos(b[2]),b[1]-X[g]*math.sin(b[2])),(b[0],b[1])])
        return r
    def res(X):
        ps=build(X);o=[];ks=[curv(p) for p in ps]
        for i in range(len(ps)-1):o.append(wj*(ks[i][0][-1]-ks[i+1][0][0])*100)
        if k0 is not None:o.append(wj*.2*(ks[0][0][0]-k0)*100)
        if k1 is not None:o.append(wj*.2*(ks[-1][0][-1]-k1)*100)
        for (k,v),p in zip(ks,ps):
            L=v.mean();ds=v/24;o+=list(wf*np.diff(k)/((ds[1:]+ds[:-1])/2)*np.sqrt((ds[1:]+ds[:-1])/2)*3000)
        for y,x,w in targets:o.append(wt*w*(at(ps,y)-x))
        return np.array(o)
    s=least_squares(res,x0,bounds=(lo,hi),x_scale='jac',max_nfev=300);return build(s.x),s
def val(v):return v[0] if isinstance(v,tuple) else v
