from capsr import *
def IEl(k,tip=268):
    c=cont(k,'c');c,p=breakat(c,segat(c,(111.5,392.5),(97,257)),325);c,q=breakat(c,segat(c,(97,257),(124.5,96)),254)
    b=flipx(run(cont(k,'э'),(241,254),(238,325)),338);d=tip-299
    b=[tuple((x+(d if x>200 else 0),y) for x,y in s) for s in b]
    b[0]=(p,)+b[0][1:];b[-1]=b[-1][:-1]+(q,)
    return [loop(b,run(c,q,p))],339
def GHEUPl(k,top=650,right=312,adv=296):
    g=cont(k,'Г');v=(top-510)/181
    f=flipy(run(g,(370,720),(230,695)),1415);f=fmap(f,lambda x,y:(x,720+(y-720)*v if y>720 else y))
    a=134-160;s=(right-403-a+146)/146
    def m(x,y):return (230+(x-230)*s if 230<x<=376 else x-146+146*s if x>376 else x)+a,y-210
    f=fmap(f,m);inner=fmap(run(g,(230,695),(160,643)),lambda x,y:(x+a,y-210));c=cont(k,'г')
    return [loop(run(c,(134,67),(22,510)),f,inner)],adv
def SOFTl(k,x,d,edge=None):
    o=run(cont(k,'ь'),(146,306),(134,0));i=cont(k,'ь',1);s=(221-d)/221
    e=edge or (lambda y:0)
    def m(a,b):
        w=max(0,1-max(0,a-146)/150);return (x+(e(b)*w+e(130)*(1-w))+((a-146)*s if a>150 else a-146),b)
    return fmap(o,m),fmap(i,m)
def NJEl(k,c0=24,d=16,y=8):
    c=cont(k,'н');c=fmap(c,lambda a,b:(a-c0 if a>230 else a,b+y if 240<b<290 else b));o,i=SOFTl(k,392-c0,d)
    foot=sh(run(cont(k,'ь'),(29,0),(78,60)),392-c0-146)
    return [loop(o,foot,run(c,(324-c0,242+y),(392-c0,495))),i],367+392-146-c0-d
def LJEl(k,d=16):
    c=cont(k,'л');e=lambda y:(428-min(max(y,20),428))*20/368;o,i=SOFTl(k,337,d,e)
    return [loop(o,run(c,(239,0),(337,428))),i],367+337+15-146-d
def commal(k,x,y=0,top=14):
    t=run(cont(k,'ц'),(351,-4),(305,-26));t=sh(t,x-328,y);s,e=t[0][0],t[-1][-1]
    return loop(t,L(e,(e[0]-1,top),(s[0]+1,top),s))
def DZHEl(k,x=203,y=0):return [cont(k,'и'),commal(k,x,y)],454
def legtaill(k,P1,P2,kap):
    t=run(cont(k,'қ'),(359,100),(277,117));d1=P1[0]-359;d2=P2[0]-(277+kap*17)
    def m(x,y):
        w=max(0,min(1,(359-x)/82));w=w if y>40 else .5;return x+d1+(d2-d1)*w+kap*(max(y,45)-100),y
    t=fmap(t,m);t[0]=(P1,)+t[0][1:];t[-1]=t[-1][:-1]+(P2,);return t
def ZHEDl(k):
    c=cont(k,'ж');P1=onleg((384,309),(475,89),100);P2=onleg((412,101),(348,253),117)
    return [loop(run(c,(348,253),(384,309)),legtaill(k,P1,P2,.108))],536
def HADl(k):
    c=cont(k,'х');P1=onleg((227,260),(325,67),100);P2=onleg((257,59),(186,199),117)
    return [loop(run(c,(186,199),(227,260)),legtaill(k,P1,P2,.0135))],392
def CHEDl(k):
    c=cont(k,'ч');t=sh(run(cont(k,'ң'),(396,160),(328,119)),-47);return [loop(run(c,(281,283),(349,495)),t)],440
def CHEDs(k):
    c=cont(k,'uni0447.ss11');t=sh(run(cont(k,'uni04A3.ss11'),(381,160),(313,107)),-32);return [loop(run(c,(349,444),(281,283)),rev(t))],440
def longbar(h,a,b,e):return fmap(h,lambda x,y:(x-e if x<=a else b-(b-x)*(b-a+e)/(b-a) if x<b else x,y))
def KABASHl(k,e=22):
    c=sh(cont(k,'к'),18);h=longbar(run(cont(k,'ъ'),(96,449),(164,495)),32,78,e);return [sh(loop(run(c,(164,305),(96,410)),h),e)],459+e
def KABASHs(k,e=22):
    c=sh(cont(k,'uni043A.ss11'),18);h=longbar(run(cont(k,'ъ'),(96,449),(164,495)),32,78,e);return [sh(loop(run(c,(96,444),(164,305)),rev(h)),e)],459+e
def ENGHEl(k,c0=12):
    c=cont(k,'н');c=fmap(c,lambda a,b:(a-c0 if a>230 else a,b));g=sh(run(cont(k,'г'),(66,452),(66,67)),258-c0)
    return [loop(run(c,(324-c0,242),(324-c0,286)),g)],301+258-c0
def rod(x,y0,y1,w=28,r=11):
    a,b=x-w/2,x+w/2
    return [((a,y0+r),(a,y1-r))]+Q((a,y1-r),(a,y1),(a+r,y1))+L((a+r,y1),(b-r,y1))+Q((b-r,y1),(b,y1),(b,y1-r))+L((b,y1-r),(b,y0+r))+Q((b,y0+r),(b,y0),(b-r,y0))+L((b-r,y0),(a+r,y0))+Q((a+r,y0),(a,y0),(a,y0+r))
def DJEl(k):
    c=cont(k,'ħ');return [loop(run(c,(324,381),(392,392)),run(cont(k,'ŋ'),(392,44),(324,-91)))],452
def GHEHOOKl(k,low=180):
    e=sh(cont(k,'ŋ'),-8);m=lambda r:sh(r,0,-low);g=cont(k,'г');t=sh(cont(k,'uni0442.ss08'),-41)
    arm=run(t,(249,510),(134,476))
    return [loop(m(run(e,(129,456),(384,392))),run(e,(384,44),(316,-91)),m(run(e,(316,381),(134,335))),run(g,(134,67),(22,510)),arm)],452
def KASTROKE(k):return [cont(k,'К'),rod(205,275,499)],496
def KASTROKEl(k,n='к'):return [cont(k,n),rod(188,188,388,26,10)],441
def CHESTROKE(k):return [cont(k,'Ч'),rod(232,270,492)],500
def CHESTROKEl(k,n='ч'):return [cont(k,n),rod(194,150,340,26,10)],k.adv(n)
def bowls(k,x,d,v=.93):
    o=rev(cont(k,'uni044C.ss11'));o=run(o,(151,340),(184,0));i=cont(k,'uni044C.ss11',1);i=rev(i);s=(366-151-d)/(366-151)
    m=lambda a,b:(x+((a-151)*s if a>164 else a-151),b*v)
    return fmap(o,m),fmap(i,m)
def NJEs(k,c0=20,d=16,y=25):
    c=cont(k,'uni043D.ss11');c=fmap(c,lambda a,b:(a-c0 if a>230 else a,b+y if 230<b<300 else b));o,i=bowls(k,381-c0,d)
    return [loop(o,run(c,(262-c0,0),(381-c0,444))),i],390+381-151-c0-d
def LJEs(k,d=16):
    c=cont(k,'uni043B.ss11');o,i=bowls(k,317,d);return [loop(o,run(c,(194,0),(317,498))),i],390+317-151-d
def hooktail(k,src,p,q,x,w=(24,24)):
    t=run(cont(k,src),p,q);t=sh(t,x-(p[0]+q[0])/2);s,e=t[0][0],t[-1][-1]
    return [((s[0]+w[0],0),(s[0]+2,0),s)]+t+[(e,(e[0]-1,0),(e[0]-w[1],0))]
def DZHEs(k,x=230):
    c=cont(k,'uni0446.ss11');h=run(c,(37,0),(167,30));b=loop_open(h,flipx(h,460));t=hooktail(k,'uni0446.ss11',(360,-4),(316,-25),x)
    return [loop(b,L(b[-1][-1],t[0][0]),t)],460
def ENGHEs(k,c0=12):
    c=cont(k,'uni043D.ss11');c=fmap(c,lambda a,b:(a-c0 if a>230 else a,b));g=sh(run(cont(k,'г'),(66,452),(66,67)),247-c0)
    return [loop(run(c,(313-c0,237),(313-c0,295)),g)],301+247-c0
