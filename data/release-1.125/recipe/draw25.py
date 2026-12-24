from pts import *
from seg import *
from fit import *
TAN={'Regular':0.,'Italic':float(np.tan(np.radians(13)))}
def mirror(P,c,tan=0.):return [(c-x+2*tan*y,y,o) for x,y,o in P][::-1]
def span(r,a,b):
    n=len(r);o=[r[a]];i=a
    while i!=b:i=(i+1)%n;o.append(r[i])
    return o
def idx(r,x,y):
    k=[i for i,p in enumerate(r) if p[0]==x and p[1]==y];assert len(k)==1,(x,y,k);return k[0]
def put(r,a,b,new):
    i,j=idx(r,*a),idx(r,*b);n=len(r);rest=[];k=(j+1)%n
    while k!=i:rest.append(r[k]);k=(k+1)%n
    return [(int(math.floor(x+.5)),int(math.floor(y+.5)),o) for x,y,o in new]+rest
def e_regular(F_):
    return [mirror(raw(F_,'uni0404')[0],430)]
def schwa_regular(F_):
    r=raw(F_,'uni04D8');c=raw(F_,'C')[0];t=mirror(span(c,idx(c,289,730),idx(c,281,701)),540);return [put(r[0],(259,701),(251,730),t),r[1]]
def beak_top(F_,c):
    q=raw(F_,'C')[0];return mirror(span(q,idx(q,382,730),idx(q,371,702)),c,TAN['Italic'])
def beak_bottom(F_,c):
    q=raw(F_,'C')[0];return mirror(span(q,idx(q,244,20),idx(q,256,-9)),c,TAN['Italic'])
def e_italic(F_,dx=-75,ct=336.):
    r=raw(F_,'uni042D')[0];o=raw(F_,'O');q=raw(F_,'S')[0];top=beak_top(F_,ct)
    top[0]=(top[0][0],704,1);top[1]=(top[1][0],704,0)
    out=[(x+dx,y,t) for x,y,t in span(o[0],idx(o[0],366,730),idx(o[0],223,-9))]
    low=[(x-25,18 if y==21 else y,t) for x,y,t in span(q,idx(q,173,-9),idx(q,179,21))]
    lo=((341.,246.5),(365.,314.),(378.5,390.));hi=((378.5,390.),(392.,466.),(392.,544.))
    def level(s,y):
        T=np.linspace(0,1,2001);return float(T[np.argmin([abs(at(s,t)[1]-y) for t in T])])
    p=cut(lo,level(lo,349))[0];u=cut(hi,level(hi,397))[1]
    bar=[(*p[2],1),(p[2][0]+1.7,358,0),(p[2][0]-7,358,1),(120,358,1),(105,358,0),(111,388,0),(126,388,1),(u[0][0]-9,388,1),(u[0][0]-2,388,0),(*u[0],1)]
    P=top[:-1]+out[:-1]+low+[(183,18,0),(254,76,0),(317,179,0),(341,246.5,1),(*p[1],0)]+bar+[(*u[1],0),(392,544,1),(392,704,0)]
    return [P]
def schwa_italic(F_,ct=414.,dx=3):
    r=raw(F_,'uni04D8');o=raw(F_,'O');top=beak_top(F_,ct);top[0]=(top[0][0],704,1);top[1]=(top[1][0],704,0)
    n=r[0];new=[(465,530,1),(465,704,0)]+top[:-1]+[(366+dx,730,1),(444+dx,730,0),(535+dx,603,0),(535+dx,478,1)]
    return [put(n,(465,526),(538,478),new),r[1]]

def em_regular(F_):
    P=[(331,462,1),(334,473,0),(329,483,0),(318,485,1),(310,487,1),(297,490,0),(297,500,1),(297,510,0),(311,510,1),(410,510,1),(424,510,0),(424,497,1),
       (440,66,1),(441,45,0),(453,31,0),(474,27,1),(494,23,1),(507,21,0),(507,11,1),(507,0,0),(493,0,1),(324,0,1),(310,0,0),(310,11,1),(310,21,0),(323,23,1),(337,26,1),(358,30,0),(372,45,0),(371,66,1),
       (359,423,1),(359,430,0),(352,430,0),(350,423,1),(246,26,1),(244,16,0),(236,10,0),(232,10,1),(228,10,0),(220,16,0),(218,26,1),(113,423,1),(111,430,0),(104,430,0),(104,423,1),
       (92,86,1),(91,58,0),(108,30,0),(131,25,1),(143,23,1),(154,22,0),(154,11,1),(154,0,0),(140,0,1),(9,0,1),(-5,0,0),(-5,11,1),(-5,21,0),(8,23,1),(20,25,1),(45,29,0),(61,58,0),(62,86,1),
       (74,444,1),(75,465,0),(62,481,0),(45,484,1),(31,487,1),(18,490,0),(18,500,1),(18,510,0),(32,510,1),(142,510,1),(159,510,0),(164,493,1),(247,178,1),(249,171,0),(255,171,0),(257,178,1)]
    return [P]
def ze(F_,K):
    r=raw(F_,'uni0437')[0]
    if K=='Regular':
        new=[(88,-9,1),(40,-9,0),(-20,28,0),(-20,60,1),(-20,78,0),(0,98,0),(17,98,1),(37,98,0),(50,73,0),(56,43,0),(77,16,0),(103,16,1),(135,16,0)]
        return [put(r,(88,-9),(129,16),new)]
    n=[(162,316,1),(157,314,0),(159,307,0),(165,308,1),(182,311,0),(199,311,1),(251,311,0),(315,253,0),(315,203,1),(315,168,0),(276,94,0),(211,30,0),(127,-9,0),
       (81,-9,1),(40,-9,0),(-23,28,0),(-23,64,1),(-23,85,0),(-2,106,0),(13,106,1),(32,106,0),(45,89,0),(48,62,0),(53,33,0),(71,16,0),
       (97,16,1),(131,16,0),(182,51,0),(217,108,0),(235,174,0),(235,205,1),(235,244,0),(202,285,0),(163,285,1),(133,285,0),(84,266,0),(81,266,1)]
    r=put(r,(159,314),(81,266),n)
    r=put(r,(164,335),(230,489),[(164,335,1),(215,367,0),(254,416,0),(254,452,1),(254,472,0),(243,489,0),(228,489,1)])
    return [put(r,(238,516),(184,325),[(238,516,1),(283,516,0),(332,485,0),(332,455,1),(332,419,0),(260,357,0),(184,326,1)])]
def outline_run(r,a,b):
    e=expand(r);i=min(range(len(e)),key=lambda k:(e[k][0]-a[0])**2+(e[k][1]-a[1])**2);j=min(range(len(e)),key=lambda k:(e[k][0]-b[0])**2+(e[k][1]-b[1])**2)
    S=segs(r);p=[]
    ia,ta,_=find(S,*a);ib,tb,_=find(S,*b);n=len(S);k=ia
    while True:
        lo=ta if k==ia else 0;hi=tb if k==ib else 1;p+=[at(S[k],t) for t in np.linspace(lo,hi,9)]
        if k==ib:break
        k=(k+1)%n
    return np.array(p)
def outline(r,box):
    x0,y0,x1,y1=box;p=np.array([at(s,t) for s in segs(r) for t in np.linspace(0,1,11)]);return p[(p[:,0]>=x0)&(p[:,0]<=x1)&(p[:,1]>=y0)&(p[:,1]<=y1)]
def be_regular(F_):
    r=raw(F_,'uni0431');q=r[0]
    goal=np.array([(32,254),(33,300),(35.5,350),(39.5,400),(45.5,450),(53.5,500),(64.5,550),(80,600),(100,645),(127,685),(160,715),(200,734),(250,740)],float)
    from scipy.interpolate import make_interp_spline
    u=np.r_[0,np.cumsum(np.hypot(*np.diff(goal,axis=0).T))];way=make_interp_spline(u,goal)(np.linspace(0,u[-1],160))
    C,m,e=chain([(32,254),(100,645),(250,740)],[(0,1),(23,43),(1,0)],way)
    c=quads(C)[:-1]+[(250,740,1),(296,740,0),(358,697,0),(358,662,1),(358,643,0),(339,624,0),(323,624,1),(303,624,0),(286,650,0),(276,683,0),(261,707,0),(240,707,1),(207,707,0)]
    return [put(q,(32,254),(207,707),c),r[1]],(m,e)
def zhe_regular(F_):
    r=raw(F_,'uni0436')[0]
    right=span(r,idx(r,410,428),idx(r,384,309))
    left=[(530-x,y,o) for x,y,o in right][::-1]
    i=idx(r,322,315);notch=[(530-x,y,o) for x,y,o in span(r,idx(r,295,303),i)][::-1]
    new=left+notch
    return [put(r,(145,309),(235,305),new)]
def ghe_top(F_,n):
    r=raw(F_,n);k=[i for i,q in enumerate(r) if any(p[:2]==(218,516) for p in q)];assert len(k)==1,n;q=r[k[0]]
    r[k[0]]=put(q,(129,510),(247,516),[(129,510,1),(188,516,0),(247,516,1)]);return r

def level(s,y):
    T=np.linspace(0,1,4001);return float(T[np.argmin([abs(at(s,t)[1]-y) for t in T])])
def crisp(r):
    S=segs(r);c=0
    while True:
        n=len(S);k=[i for i,s in enumerate(S) if len(s)==2 and abs(s[0][1]-510)<.6 and abs(s[1][1]-510)<.6 and 8<s[1][0]-s[0][0]<30]
        if not k:break
        i=k[0]
        def base(d,ymax):
            j=i
            for q in range(12):
                j=(j+d)%n;s=S[j];p=s[0] if d<0 else s[-1]
                if p[1]<=ymax:
                    m=S[(j+d)%n];v=der(m,1 if d<0 else 0);v=v if v[1]>0 else (-v[0],-v[1])
                    return j,p,v[0]/v[1]
        jl,pl,sl=base(-1,490);jr,pr,sr=base(1,484);L=lambda y:pl[0]+(y-pl[1])*sl;R=lambda y:pr[0]+(y-pr[1])*sr
        new=[(*pl,1),(L(499),499,1),(L(510),510,0),(L(510)+11,510,1),(R(510)-14,510,1),(R(510),510,0),(R(497),497,1),(*pr,1)]
        S=swap2(S,jl,0,jr,1,new);c+=1
    return back(S),c
def needle(r,spots,w):
    S=segs(r);info=[]
    for x,y in spots:S,z=blunt(S,x,y,w);info.append(round(float(z),1))
    return back(S),info
