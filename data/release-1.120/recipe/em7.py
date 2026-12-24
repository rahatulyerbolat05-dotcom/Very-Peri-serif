import math,sys
from fontTools.ttLib import TTFont
from scan import segs
from fix import emit,near
from em2 import seam,native,unit,shift
from fair import at,curv
from em5 import report
D=dict(F=-13,fs=.94,lean=.02,mid=195.5,w1=62,U=34,tip=11,tl=440,tr=440,yk=425,sk=.47,h0=95,h1=105,h2=34,h2b=30,top1=169,h3=32,h4=36,ry=440,hk=None,tk=26,sw=.44,h5=105,h6=95,
 topy=515,top2=444,h7=42,h8=None,h9=35,h10=40,ey=440,st=.41,sb=.49,xb=230,yb=62,tb0=28.,tb1=24.5,bot=165,h11=38,h12=34,h13=32,h14=36,my=68,nt=60)
def parts(f,**kw):
    p=dict(D);p.update(kw);g=type('G',(),p)
    sr=lambda y:g.mid+g.lean*(y-250)
    sl=lambda y:sr(y)-g.w1
    s2=lambda y:296+g.U+.2342*(y-96)
    e2=lambda y:359+g.U+.2338*(y-95)
    up=unit((g.lean,1));u2=unit((.2338,1));ho=lambda t,s:t*math.hypot(1,s)
    k=segs(f,'uni043B')[0];i=next(i for i,s in enumerate(k) if near(s[0],(44,-9)));k=k[i:]+k[:i]
    X=lambda x:g.F+10+(x-10)*g.fs
    fl=[];j=0
    while k[j][-1][1]<=68:fl.append(tuple((X(x),y) for x,y in k[j]));j+=1
    fr=[];j=len(k)-1
    while k[j][0][1]<=121:fr.insert(0,tuple((X(x),y) for x,y in k[j]));j-=1
    while fr[0][-1][1]>=68:fr.pop(0)
    A=fl[-1][-1];B=fr[0][0];T1=(g.top1,516.);r=(sr(g.ry),float(g.ry))
    w=(sl(g.tl)-g.tip,float(g.tl));K=(w[0]-g.sk*(g.tl-g.yk)-ho(g.tk,g.sk),float(g.yk));L=516-g.yk
    if g.hk is None:hk=T1[0]-(K[0]+g.sk*L)-2
    else:hk=g.hk
    o1=[(A,(A[0],A[1]+g.h0),(K[0]-g.sk*g.h1,K[1]-g.h1),K),(K,(K[0]+g.sk*g.h2b,K[1]+g.h2b),(T1[0]-hk,516.),T1)]
    a1=[(T1,(T1[0]+g.h3,516.),(r[0]+up[0]*g.h4,r[1]+up[1]*g.h4),r)]
    gi=(s2(g.tr)-g.tip,float(g.tr));v=(g.xb,float(g.yb));h=(gi[1]-v[1])/3
    i2=[(gi,(gi[0]-g.st*h,gi[1]-h),(v[0]+g.sb*h,v[1]+h),v)]
    bt=(g.bot,-9.);v1=[(v,(v[0]-g.sb*g.h11,v[1]-g.h11),(bt[0]+g.h12,-9.),bt)]
    m=(sl(g.my),float(g.my));v2=[(bt,(bt[0]-g.h13,-9.),(m[0]-up[0]*g.h14,m[1]-up[1]*g.h14),m)]
    q0=(v[0]-ho(g.tb0,g.sb),v[1]);J=(gi[0]-ho(g.tb1,g.st),gi[1]);d=q0[1]-g.nt;q=(q0[0]-g.sb*d,float(g.nt));h=(J[1]-q[1])/3
    o2=[(q,(q[0]+g.sb*h,q[1]+h),(J[0]-g.st*h,J[1]-h),J)]
    T2=(g.top2,float(g.topy));e=(e2(g.ey),float(g.ey));h8=T2[0]-(J[0]+g.st*(T2[1]-J[1]))-2 if g.h8 is None else g.h8
    a2=[(J,(J[0]+g.st*g.h7,J[1]+g.h7),(T2[0]-h8,T2[1]),T2)];a3=[(T2,(T2[0]+g.h9,T2[1]),(e[0]+u2[0]*g.h10,e[1]+u2[1]*g.h10),e)]
    i1=[(w,(w[0]-g.sw*g.h5,w[1]-g.h5),(B[0],B[1]+g.h6),B)]
    dn=(-up[0],-up[1]);dr=lambda p:unit((p[1][0]-p[0][0],p[1][1]-p[0][1]))
    n1=(sr(g.nt+3),g.nt+3.);u=native(f,'u',(453,497),(296,96),g.U);z=(s2(g.tr),float(g.tr));n=(sl(g.tl),float(g.tl))
    out=fl+o1+a1+[(r,n1)]+seam(n1,q,dn,dr(o2[0]),9)+o2+a2+a3+[(e,u[0][-1])]+u[1:]+[(u[-1][-1],z)]+seam(z,gi,unit((.2342,1)),dr(i2[0]),9)+i2+v1+v2+[(m,n)]+seam(n,w,up,dr(i1[0]),9)+i1+fr
    return out,dict(o1=o1+a1,i1=i1,o2=o2+a2+a3,i2=i2+v1+v2)
def put(f,dx=11,**kw):
    c,q=parts(f,**kw);U=kw.get('U',D['U']);emit(f,'uni043C',[shift(c,dx)],508+U+dx);return q
if __name__=='__main__':
    Z=dict(h9=33,tb0=28.5,tb1=24.,mid=194,tr=430,dx=15)
    V=dict(J=dict(Z,U=36,top2=443,xb=223.5,bot=158,h12=28,h13=29,nt=72,st=.39,sb=.565,top1=169,h3=30),J2=dict(Z,U=39,top2=446,xb=226.5,bot=159,h12=26,h13=30,nt=68,st=.385,sb=.57,top1=168,h3=30),J3=dict(Z,U=36,top2=445,xb=223.5,bot=161,h12=24,h13=30,nt=72,st=.39,sb=.565,top1=166,h3=30,h9=32,tr=436))
    for k,d in V.items():
        f=TTFont('VeryPeriSerifT1130-Italic.ttf');q=put(f,**d);f.save(f'em-{k}.ttf');print(k,f['hmtx']['uni043C']);report(q)
