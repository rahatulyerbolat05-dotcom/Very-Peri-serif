from match import *
def width_at(z,x,y,black,dirv,t):
    px,py=x+dirv[0]*t,y+dirv[1]*t;nx,ny=-dirv[1],dirv[0]
    L=LineString([(px-nx*80,py-ny*80),(px+nx*80,py+ny*80)])
    q=L.intersection(z) if black else L.difference(z)
    p=Point(px,py)
    for g in geoms(q):
        if g.distance(p)<.6:return g.length
    return None
def tips(F_,c,win=22,lim=115):
    z=F_.shp(c);out=[]
    for g in geoms(z):
        for hole,r in [(False,g.exterior)]+[(True,h) for h in g.interiors]:
            co=list(r.coords)[:-1]
            if area(co)<0:co=co[::-1]
            if hole:co=co[::-1]
            p,st=resample(co);n=len(p)
            if n<60:continue
            d=np.roll(p,-1,0)-p;a=np.arctan2(d[:,1],d[:,0]);t=(np.roll(a,-1)-a+np.pi)%(2*np.pi)-np.pi
            w=int(win/st);ext=np.r_[t[-w:],t,t[:w]];sm=np.convolve(ext,np.ones(w),'same')[w:-w]
            A_=np.abs(sm);A2=gaussian_filter1d(A_,2,mode='wrap')
            loc=(A2>=np.roll(A2,1))&(A2>np.roll(A2,-1))&(A_>np.radians(lim));last=[]
            for i in np.where(loc)[0]:
                if any(min(abs(i-j),n-abs(i-j))*st<16 for j in last):continue
                last.append(i)
                k=int(26/st);u=p[(i-k)%n]-p[i];v=p[(i+k)%n]-p[i];u/=np.hypot(*u);v/=np.hypot(*v);b=u+v
                if np.hypot(*b)<.3:continue
                b/=np.hypot(*b);blk=sm[i]>0
                seg=p[[(i+j)%n for j in range(-w,w+1)]];q=seg[(seg@b).argmin()]
                W=[width_at(z,q[0],q[1],blk,b,s) for s in(3,6,20)]
                if all(W):out.append((c,'остриё' if blk else 'щель',round(float(q[0])),round(float(q[1])),*[round(x,1) for x in W]))
    return out
def J(a):
    K,c=a;F_=A[K];return tips(F_,c) if ord(c) in F_.cm else []
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    L='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    CYR=[c for c in map(chr,range(0x400,0x530)) if ord(c) in A['Regular'].cm]
    with ProcessPoolExecutor(4) as ex:
        for K in A:
            l=[x for v in ex.map(J,[(K,c) for c in L],chunksize=4) for x in v];c=[x for v in ex.map(J,[(K,c) for c in CYR],chunksize=4) for x in v]
            for kind in('щель','остриё'):
                a=sorted((x for x in l if x[1]==kind and x[6]<34),key=lambda x:x[4]);b=sorted((x for x in c if x[1]==kind and x[6]<34),key=lambda x:x[4])
                if not a:continue
                q=[x[4] for x in a];print(K,kind,'латиница n',len(a),'ширина на 3 ед: мин',q[0],'5%',round(float(np.quantile(q,.05)),1),'медиана',round(float(np.median(q)),1))
                print('   лат. самые острые:',' '.join(f'{x[0]}({x[2]},{x[3]}){x[4]}' for x in a[:14]))
                lo=float(np.quantile(q,.08))
                by={}
                for x in b:
                    if x[4]<lo:by.setdefault(f'({x[2]},{x[3]}) {x[4]}/{x[5]}',[]).append(x[0])
                print('   кир. острее 8% латиницы:',len([x for x in b if x[4]<lo]),'из',len(b))
                for k,v in by.items():print('      ',''.join(v),k)
