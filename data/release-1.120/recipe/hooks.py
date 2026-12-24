import sys,math
from fontTools.ttLib import TTFont
from scan import segs
def turns(f,n,span=16):
    r=[]
    for k in segs(f,n):
        P=[]
        for s in k:
            m=1 if len(s)==2 else 6
            for i in range(m):
                t=i/m
                P.append(tuple(s[0][j]*(1-t)+s[1][j]*t if len(s)==2 else s[0][j]*(1-t)**2+2*s[1][j]*t*(1-t)+s[2][j]*t*t for j in(0,1)))
        q=[P[0]]
        for p in P[1:]:
            if math.dist(p,q[-1])>.2:q.append(p)
        N=len(q);a=[]
        for i in range(N):
            x,y,z=q[i-1],q[i],q[(i+1)%N];v=math.atan2(y[1]-x[1],y[0]-x[0]);w=math.atan2(z[1]-y[1],z[0]-y[0]);a.append((math.degrees((w-v+math.pi)%(2*math.pi)-math.pi),y,math.dist(x,y)))
        for i in range(N):
            if abs(a[i][0])<6:continue
            d=0;j=i
            while True:
                j=(j+1)%N;d+=a[j][2]
                if d>span or j==i:break
                if a[j][0]*a[i][0]<0 and abs(a[j][0])>6:r.append(((round(a[i][1][0]),round(a[i][1][1])),round(a[i][0]),(round(a[j][1][0]),round(a[j][1][1])),round(a[j][0])));break
    return r
if __name__=='__main__':
    for a in sys.argv[1:]:
        p,ns=a.split('=');f=TTFont(p)
        for n in ns.split(','):print(p,n,turns(f,n))
