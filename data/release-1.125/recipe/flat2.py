import sys,json
sys.path.insert(0,'.')
import numpy as np
from d import A,R
from fontTools.ttLib import TTFont
def rings(f,g):
    c,e,fl=f['glyf'][g].getCoordinates(f['glyf']);s=0
    for k in e:yield [(x,y,q&1) for (x,y),q in zip(c[s:k+1],fl[s:k+1])];s=k+1
def straight(f,g):
    out=[]
    for r in rings(f,g):
        n=len(r)
        for i in range(n):
            p,q=r[i],r[(i+1)%n]
            if p[2] and q[2]:
                L=np.hypot(q[0]-p[0],q[1]-p[1])
                if L<6:continue
                a=r[i-1];b=r[(i+2)%n]
                if a[2] or b[2]:continue
                u=np.array([q[0]-p[0],q[1]-p[1]])/L;v=np.array([p[0]-a[0],p[1]-a[1]],float);w=np.array([b[0]-q[0],b[1]-q[1]],float)
                if not np.hypot(*v) or not np.hypot(*w):continue
                v/=np.hypot(*v);w/=np.hypot(*w);t1=np.degrees(np.arctan2(v[0]*u[1]-v[1]*u[0],v@u));t2=np.degrees(np.arctan2(u[0]*w[1]-u[1]*w[0],u@w))
                out.append((round(float(L)),p[:2],q[:2],round(float(t1)),round(float(t2))))
    return out
if __name__=='__main__':
    for K in A:
        f=A[K].f;cm=A[K].cm;nat=TTFont(R+f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').getGlyphOrder()
        for lab,cs in(('латиница','abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'),('кириллица',[chr(c) for c in sorted(cm) if 0x400<=c<0x530 and cm[c] not in nat])):
            H=[]
            for c in cs:
                for L,p,q,t1,t2 in straight(f,cm[ord(c)]):
                    y=(p[1]+q[1])/2;hor=abs(q[1]-p[1])<=.12*abs(q[0]-p[0])
                    if hor and not any(abs(y-v)<3 for v in(0,510,720,-205,255)) and abs(t1)<14 and abs(t2)<14 and L<60:H.append(f'{c}{p}-{q}')
            print(K,lab,len(H),' '.join(H)[:1500])
