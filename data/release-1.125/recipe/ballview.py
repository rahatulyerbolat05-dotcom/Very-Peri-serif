from term import *
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch
def add(ax,z,fc='#1b1826',**k):
    for g in geoms(z):
        v=[];c=[]
        for r in [g.exterior,*g.interiors]:
            q=list(r.coords);v+=q;c+=[MP.MOVETO]+[MP.LINETO]*(len(q)-2)+[MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v,c),fc=fc,ec='none',**k))
def terms2(z,lo=24):
    a,x0,y1=ras(z);D=distance_transform_edt(a);M=(D==maximum_filter(D,size=11))&(D>lo*Q);out=[]
    for i,j in zip(*np.where(M)):
        r=D[i,j];t=np.linspace(0,2*np.pi,240,endpoint=False);R1=1.6*r
        yy=np.round(i+R1*np.sin(t)).astype(int);xx=np.round(j+R1*np.cos(t)).astype(int);ok=(yy>=0)&(yy<a.shape[0])&(xx>=0)&(xx<a.shape[1]);v=np.zeros(240,bool);v[ok]=a[yy[ok],xx[ok]]
        if np.sum(v!=np.roll(v,1))//2==1 and v.sum()<125:out.append((r/Q,x0+j/Q,y1-i/Q,v.sum()/240*2*np.pi*R1/Q))
    out.sort(reverse=True);res=[]
    for o in out:
        if all((o[1]-p[1])**2+(o[2]-p[2])**2>40**2 for p in res):res.append(o)
    return res
if __name__=='__main__':
    sets={'Regular':'acfgjrysбгдзуэяәцщқңѕҙҫћ','Italic':'acfgjryvwxkбвгджзуэяәчхцщқңфъ'}
    for K in A:
        f=A[K];cs=sets[K];n=len(cs);c=10;r=(n+c-1)//c
        fig=plt.figure(figsize=(17,r*2.75));ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,c*620);ax.set_ylim(-r*1000,0);ax.axis('off')
        for i,ch in enumerate(cs):
            z=f.shp(ch);ox=(i%c)*620+60;oy=-(i//c)*1000-740;add(ax,translate(z,ox,oy))
            T=terms2(z)
            for r_,x,y,w in T:
                ax.add_patch(plt.Circle((ox+x,oy+y),r_,fc='none',ec='#ff3b30',lw=1.2));ax.text(ox+x,oy+y-r_-52,f'{2*r_:.0f}',color='#ff3b30',fontsize=10,ha='center')
            print(K,ch,[(round(2*r_),round(x),round(y),round(w)) for r_,x,y,w in T])
        fig.savefig(f'v/balls-{K}.png',dpi=95);plt.close(fig)
