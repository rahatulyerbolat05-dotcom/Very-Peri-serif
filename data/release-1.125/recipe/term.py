from d import *
from scipy.ndimage import distance_transform_edt,maximum_filter
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
Q=2
def ras(z):
    x0,y0,x1,y1=[int(v) for v in z.bounds];x0-=20;y0-=20;x1+=20;y1+=20
    im=Image.new('1',((x1-x0)*Q,(y1-y0)*Q));dr=ImageDraw.Draw(im)
    for g in geoms(z):
        dr.polygon([((x-x0)*Q,(y1-y)*Q) for x,y in g.exterior.coords],fill=1)
        for h in g.interiors:dr.polygon([((x-x0)*Q,(y1-y)*Q) for x,y in h.coords],fill=0)
    return np.array(im),x0,y1
def terms(z):
    a,x0,y1=ras(z);D=distance_transform_edt(a);M=(D==maximum_filter(D,size=9))&(D>9*Q)
    out=[]
    for i,j in zip(*np.where(M)):
        r=D[i,j]
        n=0;arcs=[]
        t=np.linspace(0,2*np.pi,240,endpoint=False)
        R1=1.45*r
        yy=np.round(i+R1*np.sin(t)).astype(int);xx=np.round(j+R1*np.cos(t)).astype(int)
        ok=(yy>=0)&(yy<a.shape[0])&(xx>=0)&(xx<a.shape[1]);v=np.zeros(240,bool);v[ok]=a[yy[ok],xx[ok]]
        ch=np.sum(v!=np.roll(v,1))//2
        if ch==1 and v.sum()<110:
            k=np.where(v)[0];ang=np.angle(np.exp(1j*t[k]).mean())
            out.append((r/Q,x0+j/Q,y1-i/Q,-np.degrees(ang),v.sum()/240*2*np.pi*R1/Q))
    out.sort(reverse=True);res=[]
    for o in out:
        if all((o[1]-p[1])**2+(o[2]-p[2])**2>30**2 for p in res):res.append(o)
    return sorted(res,key=lambda o:(o[1]))
def job(a):
    k,c=a;f=A[k];return k,c,terms(f.shp(c))
if __name__=='__main__':
    L='acfgjryszk';C='абвгдежзклсуфхцчшщъыьэюяәғқңөұүћђҕҙҫєґљњҷҳҡҥӡѕ'
    J=[(k,c) for k in A for c in L+C if ord(c) in A[k].cm]
    with ProcessPoolExecutor(4) as ex:R_=list(ex.map(job,J,chunksize=4))
    import json;json.dump(R_,open('term.json','w'))
    for k in A:
        print(k)
        for kk,c,t in R_:
            if kk==k and t:print('  ',c,' '.join(f'({x:.0f},{y:.0f}) ⌀{2*r:.0f} нить{w:.0f} напр{an:.0f}' for r,x,y,an,w in t))
