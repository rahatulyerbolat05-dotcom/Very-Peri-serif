from lowr import *
class KU(Kit):
    def cs(k,c):return [[tuple((x-k.sl*y,y) for x,y in s) for s in q] for q in Kit.cs(k,c)]
def slant(k,cs):return [[tuple((x+k.sl*y,y) for x,y in s) for s in q] for q in cs]
def C(k,ch,i=0):
    c=cont(k,ch,i);a=area(c);return c if (a<0)==(i==0) else rev(c)
def ears(c,p0,p1,p2,o,top,base,s=1,dx=0,sq=None):
    v=(top-base)/181;b=1415
    f=flipy(run(c,p0,p1),b)
    def m(x,y):
        y=720+(y-720)*v if y>720 else y
        if sq is not None:x=p1[0]+(x-p1[0])*sq if p1[0]<x<=p1[0]+146 else x-146+146*sq if x>p1[0]+146 else x
        return x+dx,y-(720-base)
    return fmap(f,m)
def armsT(k,x0,w,l,r,dl,dr=None):
    c=C(k,'T');dr=dl if dr is None else dr
    A=run(c,(138,669),(60,720));B=run(c,(283,720),(207,669))
    def half(R,edge,s,ln,dp):
        d=185-ln;v=(dp-25)/181
        def m(x,y):
            u=(x-edge)*s
            if y>=719.5:u=u-d if u>=60 else u
            else:
                u=u if u<=31 else 31+(u-31)*(120-d)/120 if u<151 else u-d
                if y<695:y=695-(695-y)*v
            return edge+s*u,y
        return fmap(R,m)
    return sh(half(A,138,-1,l,dl),x0-138),sh(half(B,207,1,r,dr),x0+w-207)
def iIE(k,tip=322):
    c=C(k,'C');c,p=breakat(c,segat(c,(66,470.5),(59,343)),397);c,q=breakat(c,segat(c,p,(59,343)),349)
    b=flipx(run(C(k,'Э'),(283,348),(281,397)),341);d=tip-319
    b=[tuple((x+(d if x>200 else 0),y) for x,y in s) for s in b];b[0]=(p,)+b[0][1:];b[-1]=b[-1][:-1]+(q,)
    return [loop(b,run(c,q,p))],475
def iGHEUP(k,top=866):
    c=C(k,'Г');f=ears(c,(318,720),(179,695),None,0,top,720)
    return [loop(run(c,(179,695),(-18,720)),f)],480
def iTSHE(k,l=116,r=196,drop=140,low=50,hook=False):
    c=C(k,'Һ');c=fmap(c,lambda x,y:(x,y-low) if 340<=y<600 else (x,y));a,b=armsT(k,27,71,l,r,drop);t=loop_open(a,b)
    o=run(c,(100,458-low),(345,392-low));inn=run(c,(277,381-low),(98,349-low));foot=run(c,(98,84),(27,66));right=run(c,(345,85),(278,67))
    if hook:right=sh(run(C(k,'ŋ'),(347,-37),(280,-114)),-2)
    return [loop(o,right,inn,foot,t)],485 if not hook else 452
def ibowl(k,x,d,edge=108):
    o=run(C(k,'Ь'),(108,426),(189,0));i=C(k,'Ь',1);so=(291-d)/291;si=(213-d)/213
    return fmap(o,lambda a,b:(x+(a-edge)*so if a>123 else x+a-edge,b)),fmap(i,lambda a,b:(x+(a-edge)*si if a>edge else x+a-edge,b))
def iLJE(k,d=28):
    c=C(k,'Л');o,i=ibowl(k,336,d);return [loop(o,run(c,(210,0),(336,708))),i],502+336-108-d
def iNJE(k,c0=31,d=28,y=26):
    c=C(k,'Н');c=fmap(c,lambda a,b:(a-c0 if a>240 else a,b+y if 340<b<405 else b));o,i=ibowl(k,396-c0,d)
    return [loop(run(c,(271-c0,0),(396-c0,654)),o),i],502+396-108-c0-d
def iDZHE(k,x=221,w=(12,22)):
    c=C(k,'Ц');q=C(k,'П');h=run(c,(-9,0),(128,30));b=loop_open(h,flipx(run(c,(108.5,67),(128,30)),442),run(c,(334.2,653),(405,654)),run(q,(404.8,66),(460,0)));t=sh(run(c,(383,-19),(329,-9)),x-356);s,e=t[0][0],t[-1][-1]
    t=[((s[0]+w[0]+8,0),(s[0]+7,0),s)]+t+[(e,(e[0]+1,0),(e[0]-w[1],0))]
    return [loop(b,L(b[-1][-1],t[0][0]),t)],545
def itail(k,P1,P2,kap,lim=60):
    t=run(C(k,'Қ'),(341,140),(263,140));d1=P1[0]-341;d2=P2[0]-263
    def m(x,y):
        w=max(0,min(1,(341-x)/78));w=w if y>100 else .5;return x+d1+(d2-d1)*w+kap*(max(y,lim)-140),y
    t=fmap(t,m);t[0]=(P1,)+t[0][1:];t[-1]=t[-1][:-1]+(P2,);return t
def iZHED(k):
    c=C(k,'Ж');P1=onleg((469,413),(630,59),140);P2=onleg((544,74),(421,348),140)
    return [loop(run(c,(421,348),(469,413)),itail(k,P1,P2,.073))],824
def iHAD(k):
    c=C(k,'Х');P1=onleg((262,344),(386,67),140);P2=onleg((316,67),(211,301),140)
    return [loop(run(c,(211,301),(262,344)),itail(k,P1,P2,.077))],545
def iCHED(k):
    c=C(k,'Ч');t=sh(run(C(k,'Ң'),(399,170),(328,170)),-54);return [loop(run(c,(273,431),(345,654)),t)],504
def iKABASH(k,l=158,drop=140,d=78):
    a,b=armsT(k,32,69,l,183,drop);c=C(k,'К');return [sh(loop(run(c,(156,720),(32,654)),a),d)],492+d
def iENGHE(k,c0=20,ln=212):
    c=C(k,'Н');c=fmap(c,lambda a,b:(a-c0 if a>240 else a,b));g=run(C(k,'Г'),(-18,720),(109,643));d=243-ln
    def m(x,y):
        if y>=715:return (x-d if x>250 else x),y
        return (179+(x-179)*(140-d)/140 if 179<x<=319 else x-d if x>319 else x),y
    g=sh(fmap(g,m)[1:],287-c0)
    return [loop(run(c,(396-c0,66),(270-c0,720)),g)],480+287-c0-d
def iGHEHOOK(k,r=205,drop=150,low=50):
    c=C(k,'Һ');c=fmap(c,lambda x,y:(x,y-low) if 340<=y<600 else (x,y));g=run(C(k,'Г'),(37,654),(109,643));d=243-r;v=(drop-25)/181
    def n(x,y):
        if y<695 and x>179:y=695-(695-y)*v
        if y>=715:return (x-d if x>250 else x),y
        return (179+(x-179)*(140-d)/140 if 179<x<=319 else x-d if x>319 else x),y
    g=sh(fmap(g,n),-11);e=sh(run(C(k,'ŋ'),(347,-37),(280,-114)),-2)
    return [loop(run(c,(100,458-low),(345,392-low)),e,run(c,(277,381-low),(98,349-low)),run(c,(98,84),(27,66)),g)],452
def iKASTROKE(k):return [C(k,'К'),rod(146,275,499)],499
def iCHESTROKE(k):return [C(k,'Ч'),rod(162,270,492)],504
def iIEl(k,tip=208):
    c=C(k,'c');c,p=breakat(c,segat(c,(49,386.5),(34,283.5)),322);c,q=breakat(c,segat(c,(34,283.5),(46,169)),262)
    b=flipx(run(C(k,'э'),(199,270),(195,308)),238);d=tip-239
    b=[tuple((x+(d if x>150 else 0),y) for x,y in s) for s in b]
    b=[(p,((p[0]+b[0][0][0])/2-1.5,(p[1]+b[0][0][1])/2-1),b[0][0])]+b+[(b[-1][-1],((q[0]+b[-1][-1][0])/2-1.5,(q[1]+b[-1][-1][1])/2+1),q)]
    return [loop(b,run(c,q,p))],351
def iGHEUPl(k,top=650,arm=165,adv=330):
    c=C(k,'uni0433.ss04');g=C(k,'Г');f=ears(g,(318,720),(179,695),None,0,top,510,1,64-109,(arm-242+146)/146)
    return [loop(run(c,(72,485),(10,510)),f)],adv
def iDJEl(k):
    c=C(k,'ħ');return [loop(run(c,(250,404),(315,394)),sh(run(C(k,'ŋ'),(360,394),(295,404)),-45))],440
def isoft(k,dx,d,foot=0):
    s=(327-108-d)/(327-108);m=lambda a,b:(dx+(108+(a-108)*s if a>122 else a+(foot if a<60 else 0)),b)
    return fmap(run(C(k,'ь'),(107,308),(41,13)),m),fmap(C(k,'ь',1),m)
def iNJEl(k,c0=19,d=14,y=6):
    c=C(k,'н');c=fmap(c,lambda a,b:(a-c0 if a>180 else a,b+y if 235<b<295 else b));o,i=isoft(k,208-c0,d,4)
    return [loop(o,run(c,(253-c0,244+y),(316-c0,462))),i],364+208-c0-d
def iLJEl(k,d=14):
    c=C(k,'л');o,i=isoft(k,125,d);r=run(c,(167,305),(233,305));r[-1]=r[-1][:-1]+(o[0][0],);return [loop(o,r),i],364+125-d
def commai(k,x,t1=15,t2=45):
    t=sh(run(C(k,'ц'),(425,0),(368,-17)),x-398);s,e=t[0][0],t[-1][-1];return loop(t,L(e,(e[0]+2,t1),(s[0],t2),s))
def iDZHEl(k,x=158):return [C(k,'и'),commai(k,x)],508
def commatail(k,P1,P2):
    t=run(C(k,'ц'),(361,48),(342,-9));d=(P1[0]-361+P2[0]-342)/2;t=sh(t,d);t[0]=(P1,)+t[0][1:];t[-1]=t[-1][:-1]+(P2,);return t
def iZHEDl(k):c=C(k,'ж');return [loop(run(c,(500,-9),(508,43)),commatail(k,(508,43),(500,-9)))],690
def iHADl(k):c=C(k,'х');return [loop(run(c,(289,-9),(296,43)),commatail(k,(296,43),(289,-9)))],440
def iCHEDl(k):c=C(k,'ч');return [loop(run(c,(330,-9),(349,48)),commatail(k,(349,48),(330,-9)))],452
def iKABASHl(k,e=40,d=20):
    h=fmap(longbar(run(C(k,'ъ'),(18,440),(86,430)),-46,0,e),lambda x,y:(x+19+(5*max(0,min(1,(481-y)/31)) if 5<x<30 else 0),y));cs=k.cs('к');c=C(k,'к')
    return [sh(loop(run(c,(105,411),(42,412)),h),d),sh(C(k,'к',1),d)],488+d
def iENGHEl(k,c0=8):
    c=C(k,'н');c=fmap(c,lambda a,b:(a-c0 if a>180 else a,b));g=sh(run(C(k,'uni0442.ss03'),(142,510),(95,477)),221-c0)
    return [loop(run(c,(316-c0,100),(273-c0,510)),g)],478+60-c0
def iGHEHOOKl(k,top=336,inn=297):
    e=C(k,'ŋ');g=sh(C(k,'uni0433.ss04'),44);a=fmap(run(e,(117,296) if False else (121,295),(360,394)),lambda x,y:(x-8,y*top/516))
    b=fmap(run(e,(295,404),(116,11)),lambda x,y:(x-8,y*inn/473 if y>20 else y));hk=sh(run(e,(347,-37),(280,-114)),-8)
    st=run(g,(42,485),(108,477))
    return [loop(a,hk,b,sh(run(e,(116.5,11),(50,13)),-8),st)],480
def iKASTROKEl(k):return [C(k,'к'),C(k,'к',1),rod(143,160,372,26,10)],488
def iCHESTROKEl(k):return [C(k,'ч'),rod(168,150,340,26,10)],483
