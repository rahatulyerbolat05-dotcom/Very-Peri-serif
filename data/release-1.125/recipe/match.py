from d import *
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d
import pickle,sys
HALF=30;SS=2;N=HALF*2
def resample(r,step=1.0):
    q=np.array(list(r)+[r[0]],float);d=np.hypot(*np.diff(q,axis=0).T);k=np.r_[True,d>1e-9];q=q[k];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    n=max(8,int(s[-1]/step));t=np.linspace(0,s[-1],n,endpoint=False);return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])],s[-1]/n
def corner_pts(F_,c,win=16,lim=38):
    z=F_.shp(c);out=[]
    for g in geoms(z):
        for hole,r in [(False,g.exterior)]+[(True,h) for h in g.interiors]:
            co=list(r.coords)[:-1]
            if area(co)<0:co=co[::-1]
            if hole:co=co[::-1]
            p,st=resample(co)
            n=len(p)
            if n<40:continue
            d=np.roll(p,-1,0)-p;a=np.arctan2(d[:,1],d[:,0]);t=(np.roll(a,-1)-a+np.pi)%(2*np.pi)-np.pi
            w=int(win/st);k=np.ones(w);ext=np.r_[t[-w:],t,t[:w]];sm=np.convolve(ext,k,'same')[w:-w]
            pk=gaussian_filter1d(sm,3,mode='wrap')
            A_=np.abs(pk);loc=(A_>=np.roll(A_,1))&(A_>np.roll(A_,-1))&(A_>np.radians(lim))
            last=[]
            for i in np.where(loc)[0]:
                if any(min(abs(i-j),n-abs(i-j))*st<12 for j in last):continue
                last.append(i);out.append((c,float(p[i][0]),float(p[i][1]),float(np.degrees(sm[i]))))
    return out
def patch(z,x,y,h=HALF):
    s=SS;im=Image.new('L',(2*h*s,2*h*s));dr=ImageDraw.Draw(im);b=box(x-h,y-h,x+h,y+h)
    for g in geoms(z.intersection(b)):
        if g.geom_type!='Polygon':continue
        dr.polygon([((u-x+h)*s,(y+h-v)*s) for u,v in g.exterior.coords],fill=255)
        for q in g.interiors:dr.polygon([((u-x+h)*s,(y+h-v)*s) for u,v in q.coords],fill=0)
    return np.asarray(im.resize((2*h,2*h),Image.BOX),np.float32)/255
LAT='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&ßæœøþðłđ'
def job(a):
    K,c=a;F_=A[K]
    if ord(c) not in F_.cm:return []
    z=F_.shp(c);return [(q,patch(z,q[1],q[2])) for q in corner_pts(F_,c)]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    CYR=[c for c in map(chr,range(0x400,0x530)) if ord(c) in A['Regular'].cm]
    with ProcessPoolExecutor(4) as ex:
        res={}
        for K in A:
            for lab,cs in (('L',LAT),('C',CYR)):
                res[K,lab]=[x for l in ex.map(job,[(K,c) for c in cs],chunksize=4) for x in l]
                print(K,lab,len(res[K,lab]))
    pickle.dump(res,open('patch.pkl','wb'))
