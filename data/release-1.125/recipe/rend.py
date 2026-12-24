from ballview import *
from seg import *
def shape(C):
    A_=[(Polygon(flat(s)).buffer(0),area(flat(s))) for s in C];big=max(A_,key=lambda q:abs(q[1]))[1]
    p=unary_union([q for q,a in A_ if a*big>0]);n=[q for q,a in A_ if a*big<0];return p.difference(unary_union(n)) if n else p
def row(name,items,w=17,gap=70,cols=None,nodes=None):
    cols=cols or len(items);R_=[items[i:i+cols] for i in range(0,len(items),cols)]
    W=max(sum(z.bounds[2]-z.bounds[0]+gap for z,_ in r) for r in R_)+gap;Y0=min(z.bounds[1] for z,_ in items)-30;Y1=max(z.bounds[3] for z,_ in items)+70;H=(Y1-Y0)*len(R_)
    fig=plt.figure(figsize=(w,w*H/W));ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,W);ax.set_ylim(-H,0);ax.axis('off')
    for i,r in enumerate(R_):
        x=gap;oy=-i*(Y1-Y0)-Y1
        for z,l in r:
            add(ax,translate(z,x-z.bounds[0],oy));ax.text(x,oy+Y1-45,l,fontsize=12,color='#c0392b');x+=z.bounds[2]-z.bounds[0]+gap
    fig.savefig(f'v/{name}.png',dpi=95);plt.close(fig)
