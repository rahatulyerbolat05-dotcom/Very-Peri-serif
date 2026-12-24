import math,sys
from fontTools.ttLib import TTFont
from scan import segs
from fix import emit,near
from em2 import seam,native,unit,shift
from fair import at,curv
D=dict(F=-13,lean=.02,mid=196.5,w1=63,U=32,tip=11,tl=440,tr=440,top1=163,h1=150,h2=58,h3=25,h4=46,ry=430,sw=.50,h5=110,h6=70,topy=516,top2=441,h7=40,h8=40,h9=26,h10=46,ey=432,st=.40,sb=.50,xb=231,yb=62,tb=26.5,bot=168.5,h11=36,h12=30,h13=25,h14=46,my=77,nt=60)
def parts(f,**kw):
    p=dict(D);p.update(kw);g=type('G',(),p)
    sr=lambda y:g.mid+g.lean*(y-250)
    sl=lambda y:sr(y)-g.w1
    s2=lambda y:296+g.U+.2342*(y-96)
    e2=lambda y:359+g.U+.2338*(y-95)
    up=unit((g.lean,1));u2=unit((.2338,1))
    k=segs(f,'uni043B')[0];i=next(i for i,s in enumerate(k) if near(s[0],(44,-9)));k=k[i:]+k[:i]
    fl=[];j=0
    while k[j][-1][1]<=68:fl.append(tuple((x+g.F,y) for x,y in k[j]));j+=1
    fr=[];j=len(k)-1
    while k[j][0][1]<=121:fr.insert(0,tuple((x+g.F,y) for x,y in k[j]));j-=1
    while fr[0][-1][1]>=68:fr.pop(0)
    A=fl[-1][-1];B=fr[0][0];T1=(g.top1,516.);r=(sr(g.ry),float(g.ry))
    o1=[(A,(A[0],A[1]+g.h1),(T1[0]-g.h2,516.),T1)]
    a1=[(T1,(T1[0]+g.h3,516.),(r[0]+up[0]*g.h4,r[1]+up[1]*g.h4),r)]
    gi=(s2(g.tr)-g.tip,float(g.tr));v=(g.xb,float(g.yb));h=(gi[1]-v[1])/3
    i2=[(gi,(gi[0]-g.st*h,gi[1]-h),(v[0]+g.sb*h,v[1]+h),v)]
    bt=(g.bot,-9.);v1=[(v,(v[0]-g.sb*g.h11,v[1]-g.h11),(bt[0]+g.h12,-9.),bt)]
    m=(sl(g.my),float(g.my));v2=[(bt,(bt[0]-g.h13,-9.),(m[0]-up[0]*g.h14,m[1]-up[1]*g.h14),m)]
    ho=lambda s:g.tb*math.hypot(1,s)
    q0=(v[0]-ho(g.sb),v[1]);J=(gi[0]-ho(g.st),gi[1]);d=q0[1]-g.nt;q=(q0[0]-g.sb*d,float(g.nt));h=(J[1]-q[1])/3
    o2=[(q,(q[0]+g.sb*h,q[1]+h),(J[0]-g.st*h,J[1]-h),J)]
    T2=(g.top2,float(g.topy));e=(e2(g.ey),float(g.ey))
    a2=[(J,(J[0]+g.st*g.h7,J[1]+g.h7),(T2[0]-g.h8,T2[1]),T2)];a3=[(T2,(T2[0]+g.h9,T2[1]),(e[0]+u2[0]*g.h10,e[1]+u2[1]*g.h10),e)]
    w=(sl(g.tl)-g.tip,float(g.tl))
    i1=[(w,(w[0]-g.sw*g.h5,w[1]-g.h5),(B[0],B[1]+g.h6),B)]
    dn=(-up[0],-up[1]);dr=lambda p:unit((p[1][0]-p[0][0],p[1][1]-p[0][1]))
    n1=(sr(g.nt+3),g.nt+3.);u=native(f,'u',(453,497),(296,96),g.U);z=(s2(g.tr),float(g.tr));n=(sl(g.tl),float(g.tl))
    out=fl+o1+a1+[(r,n1)]+seam(n1,q,dn,dr(o2[0]),9)+o2+a2+a3+[(e,u[0][-1])]+u[1:]+[(u[-1][-1],z)]+seam(z,gi,unit((.2342,1)),dr(i2[0]),9)+i2+v1+v2+[(m,n)]+seam(n,w,up,dr(i1[0]),9)+i1+fr
    return out,dict(o1=o1+a1,i1=i1,o2=o2+a2+a3,i2=i2+v1+v2)
def report(q):
    for k,c in q.items():
        K=[x for p in c for x in curv(p)[0]];s=[1 if x>0 else -1 for x in K if abs(x)>2e-4]
        J=[(round(1/abs(curv(a)[0][-1])) if abs(curv(a)[0][-1])>1e-5 else 9999,round(1/abs(curv(b)[0][0])) if abs(curv(b)[0][0])>1e-5 else 9999) for a,b in zip(c,c[1:])]
        print('  ',k,'inflections',sum(a!=b for a,b in zip(s,s[1:])),'radii at joints',J)
def put(f,dx=11,**kw):
    c,q=parts(f,**kw);U=kw.get('U',D['U']);emit(f,'uni043C',[shift(c,dx)],508+U+dx);return q
if __name__=='__main__':
    V=dict(s=dict(),t=dict(st=.42,sb=.47),u=dict(st=.36,sb=.54,xb=232))
    for k,d in V.items():
        f=TTFont('VeryPeriSerifT1130-Italic.ttf');q=put(f,**d);f.save(f'em-{k}.ttf');print(k,f['hmtx']['uni043C']);report(q)
