import re,sys,math
from smooth12 import *
from polish_audit import segments
from outline_rules import corners
def parse(s):return [(int(b),int(c),a=='*') for a,b,c in re.findall(r'([*.])(-?\d+),(-?\d+)',s)]
def rep(f,n,old,new):
    CC=contours(f,n);o,w=parse(old),parse(new);h=0
    for k,c in enumerate(CC):
        m=len(c)
        for i in range(m):
            if m>=len(o) and all((c[(i+j)%m][0],c[(i+j)%m][1],bool(c[(i+j)%m][2]))==o[j] for j in range(len(o))):CC[k]=w+[c[(i+len(o)+j)%m] for j in range(m-len(o))];h+=1;break
    assert h==1,(n,old,h);write(f,n,CC)
def cut(s,d,end):
    s=s if end else (s[0],)+tuple(s[1:][::-1]);P=s[-1];g=lambda t:tuple(s[1][k]*(1-t)+s[2][k]*t if s[0]=='L' else s[1][k]*(1-t)**2+2*s[2][k]*t*(1-t)+s[3][k]*t*t for k in(0,1))
    a,b=0,1
    for _ in range(40):
        m=(a+b)/2
        if math.dist(g(m),P)>d:a=m
        else:b=m
    q=g(a);r=('L',s[1],q) if s[0]=='L' else('Q',s[1],tuple(s[1][k]*(1-a)+s[2][k]*a for k in(0,1)),q)
    return r if end else(r[0],)+tuple(r[1:][::-1])
def fillet(f,n,x,y,d):
    CC=contours(f,n)
    for k,c in enumerate(CC):
        S=[(q[0],)+tuple(tuple(map(float,p)) for p in q[1:] if isinstance(p,tuple)) for q in segments(c)]
        for i,s in enumerate(S):
            if abs(s[1][0]-x)<.6 and abs(s[1][1]-y)<.6:
                p=S[i-1];L=lambda q:math.dist(q[1],q[-1]);e=min(d,.45*L(p) if p[0]=='L' else .8*L(p),.45*L(s) if s[0]=='L' else .8*L(s));A,B=cut(p,e,True),cut(s,e,False);S[i-1]=A;S[i]=B;S.insert(i,('Q',A[-1],s[1],B[1]));out=[]
                for q in S:
                    out.append((round(q[1][0]),round(q[1][1]),True))
                    if q[0]=='Q':out.append((round(q[2][0]),round(q[2][1]),False))
                z=[]
                for j,q in enumerate(out):
                    a,b=out[j-1],out[(j+1)%len(out)]
                    if q[2] and not a[2] and not b[2] and abs(a[0]+b[0]-2*q[0])<=1 and abs(a[1]+b[1]-2*q[1])<=1 and (q[0],q[1]) not in {(round(A[-1][0]),round(A[-1][1])),(round(B[1][0]),round(B[1][1]))}:continue
                    z.append(q)
                CC[k]=z;write(f,n,CC);return e
    raise ValueError((n,x,y))
TIP=[('uni2197','*445,562 .449,562 *451,559 .454,557 *454,553','*445,562 .450,562 .454,558 *454,553'),('uni2198','*454,188 .454,185 *451,183 .449,180 *445,180','*454,188 .454,184 .450,180 *445,180')]
FIX={'Regular':TIP+[('uni0402','.10,653 *3,610','.10,653 .3,610'),('uni040B','.10,653 *3,610','.10,653 .3,610'),('uni0497','*295,303 .295,295 *298,294 .300,292 .307,297','*295,303 .295,293 .303,293 .309,299'),('uni0459.ss11','.215,480 *215,482 .214,483','.215,480 .214,483'),
('uni049D','*146,305 .146,295 .162,290 *171,299 *175,303','*146,305 .146,292 .175,292 *175,305'),('uni049D.ss11','*146,305 .146,295 *154,292 .162,289 *171,298 *175,302','*146,305 .146,292 .175,292 *175,305')]+
[(n,a,b) for n in('uni049D','uni049D.ss11') for a,b in(('*204,259 .202,263 *201,264','*201,265'),('*175,266 .173,264 *172,263','*175,266'))],
'Italic':TIP+[('uni2020','.94,512 *97,513 .100,516 *106,515','.94,513 .99,516 *106,515'),('uni2020','.331,515 *332,513 .334,512','.331,515 .334,512'),('uni2021','.336,537 *337,535 .339,534','.336,537 .339,534'),('uni0402','.106,659 *85,612','.106,659 .85,612'),('uni040B','.106,659 *85,612','.106,659 .85,612'),
('uni045A','*177,301 *175,296 .172,288 *181,288','*177,301 .174,288 *183,288'),('uni049D','.263,401 *240,353 *221,274','.263,401 .240,353 *234,329 *221,274'),('uni00A4','*396,474 .398,471 *397,469 .397,467 *392,463','*396,474 .399,470 .397,467 *392,463'),
('uni0495','*218,476 *157,192 .161,191 *164,196','*218,476 *158,198 .155,181 *164,196'),('uni049D','*435,173 .436,181 .444,186 *449,186','*435,173 .437,187 *449,186'),('uni2077','*281,673 .283,676 *282,677','*281,673 .283,677 *277,677'),
('uni2074','.93,454 *93,454','.93,454 *99,454'),('uni2074','.244,454 *244,454','.244,454 *249,454'),('uni2078','*210,539 .213,536 *213,536 .214,536 *218,538','*210,539 .213,535 *218,538')]}
NOTCH=('uni00B2','uni00B3','uni2070','uni00B9','uni2074','uni2075','uni2076','uni2077','uni2078','uni2079','uni221E')
POST={'Regular':[('uni0409','*264,659 .264,662 *260,663','*265,659 .265,663 *261,663'),('uni0459.ss11','*248,449 .248,452 *244,453','*249,449 .249,453 *245,453'),('uni0495','.133,483 *133,476','.134,483 *134,476'),('uni00B3','*109,561 *104,558 .99,555 *104,556 .110,556 *115,556','*108,561 .100,556 *115,556')],
'Italic':[('uni00B3','*179,561 *173,558 .170,557 *173,557 .174,557 *174,557','*179,561 .170,557 *183,557')]}
def patch(f,K):
    for n,a,b in FIX[K]:rep(f,n,a,b)
    r=[]
    for n in NOTCH:
        for x,y,a in corners(f,n):r.append((n,x,y,a,round(fillet(f,n,x,y,9 if a>125 or n=='uni221E' else 6),1)))
    for n,a,b in POST[K]:rep(f,n,a,b)
    return r
KEEP={('uni0459',246,516),('uni2076',208,725),('uni2079',60,287),('uni2076',315,725),('uni2079',56,287)}
def imply(f,T):
    k=0
    for n in T:
        CC=contours(f,n);new=[]
        for c in CC:
            c=list(c);i=0
            while i<len(c):
                a,p,b=c[i-1],c[i],c[(i+1)%len(c)]
                if p[2] and (n,p[0],p[1]) not in KEEP and not a[2] and not b[2] and abs(a[0]+b[0]-2*p[0])<=1 and abs(a[1]+b[1]-2*p[1])<=1 and sum(q[2] for q in c)>2:c.pop(i);k+=1
                else:i+=1
            new.append(c)
        if new!=CC:write(f,n,new)
    return k
if __name__=='__main__':
    K=sys.argv[1];f=TTFont(f'raw-{K}.ttf');T,log=smooth(f,K);r=patch(f,K);k=imply(f,T);print(K,'лишних узлов',k,'сглажено',len(log),'сдвиг макс',max(l[2] for l in log),'скруглено',r);f.save(f'sm-{K}.ttf');rv={}
    for c,g in f.getBestCmap().items():rv.setdefault(g,chr(c))
    for n in T:
        r=[(x.__name__,x(f,n)) for x in(dents,breaks,tilted,doubles) if x(f,n)]
        if r:print('  ',n,rv.get(n,''),r)
