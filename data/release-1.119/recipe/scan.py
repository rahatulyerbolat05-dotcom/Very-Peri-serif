import glob,math,sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen as D
from fontTools.pens.basePen import decomposeQuadraticSegment as dq
def segs(f,n):
    gs=f.getGlyphSet();p=D(gs);gs[n].draw(p);out=[];cur=None
    for o,a in p.value:
        if o=='moveTo':cur=st=a[0];c=[]
        elif o=='lineTo':c.append((cur,a[0]));cur=a[0]
        elif o=='qCurveTo':
            if a[-1] is None:
                q=list(a[:-1]);m=((q[-1][0]+q[0][0])/2,(q[-1][1]+q[0][1])/2);cur=st=m;c=[];a=tuple(q)+(m,)
            for q,e in dq(a):c.append((cur,q,e));cur=e
        elif o=='closePath':
            if cur!=st:c.append((cur,st))
            out.append([s for s in c if s[0]!=s[-1]])
    return out
def ang(a,b):return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def curv(s,end):
    if len(s)==2:return 0
    a,b,c=s
    p,q,r=(a,b,c) if end==0 else (c,b,a)
    d=math.dist(p,q)
    if d<.01:return 0
    cr=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
    return cr/2/d**3
def tilt(f,n):
    r=[]
    for c in segs(f,n):
        for i,s in enumerate(c):
            L=math.dist(s[0],s[-1])
            if len(s)==2 and L>15:
                dx,dy=abs(s[1][0]-s[0][0]),abs(s[1][1]-s[0][1])
                if 0<dy<=3 and dx>15:r.append(('косая гориз',s))
                if 0<dx<=3 and dy>15 and not f['post'].italicAngle:r.append(('косая верт',s))
            t=c[(i+1)%len(c)]
            k=(ang(t[0],t[1])-ang(s[-2],s[-1])+180)%360-180
            if 3<abs(k)<25 and min(L,math.dist(t[0],t[-1]))>12:r.append((f'излом {k:.0f}',s[-1]))
            u=c[(i+2)%len(c)]
            if math.dist(t[0],t[-1])<6:
                k1=(ang(t[0],t[1])-ang(s[-2],s[-1])+180)%360-180;k2=(ang(u[0],u[1])-ang(t[-2],t[-1])+180)%360-180
                if abs(k1)>12 and abs(k2)>12 and k1*k2<0:r.append(('ступенька',t[0]))
            if len(s)==3 and len(t)==3 and L>25 and math.dist(t[0],t[-1])>25 and abs(k)<3:
                pass
    return r
if __name__=='__main__':
    for K in('Regular','Italic'):
        f=TTFont(glob.glob(f'/home/user/Very-Peri-serif/fonts/ttf/*{K}.ttf')[0]);cm=f.getBestCmap();g=f['glyf'];lat=[g[n] for n in f.getGlyphOrder() if not n.startswith('uni04')]
        chars=[chr(c) for c in cm if 0x400<=c<0x500]
        print('=====',K,len(chars))
        for c in chars:
            n=cm[ord(c)]
            if any(g[n]==x for x in lat):continue
            r=tilt(f,n)
            if r:print(c,n,'; '.join(f'{a} {b}' for a,b in r))
