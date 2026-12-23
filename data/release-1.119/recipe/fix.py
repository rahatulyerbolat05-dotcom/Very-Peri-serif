import math
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from scan import segs
def emit(font,name,contours,adv):
    p=TTGlyphPen(None);q=Cu2QuPen(p,.2)
    for c in contours:
        q.moveTo(c[0][0])
        for i,s in enumerate(c):
            if len(s)==2:
                if i<len(c)-1:q.lineTo(s[1])
            elif len(s)==3:q.qCurveTo(*s[1:])
            else:q.curveTo(*s[1:])
        q.closePath()
    g=p.glyph();font['glyf'].glyphs[name]=g;g.recalcBounds(font['glyf']);font['hmtx'].metrics[name]=(round(adv),g.xMin)
near=lambda p,q:math.dist(p,q)<1.2
def run(c,a,b):
    i=next(i for i,s in enumerate(c) if near(s[0],a));c=c[i:]+c[:i];j=next(j for j,s in enumerate(c) if near(s[-1],b));return c[:j+1]
sh=lambda ss,d:[tuple((x+d,y) for x,y in s) for s in ss]
def rot(font,it=False):
    if it:
        r=TTFont('cand-Regular.ttf');w=r['hmtx']['e'][0];t=math.tan(math.radians(-font['post'].italicAngle))
        c=[[tuple(((w-x-w/2)*.95+w/2+t*(507-y)-54,507-y) for x,y in s) for s in c] for c in segs(r,'e')];emit(font,'uni04D9',c,w-8);return
    w=font['hmtx']['e'][0];emit(font,'uni04D9',[[tuple((w-x,507-y) for x,y in s) for s in c] for c in segs(font,'e')],w)
def big(font,it):
    S=segs(font,'uni04D8');E=segs(font,'uni042D')
    top=next(c for c in E if len(c)>8)
    if it:
        t=sh(run(top,(373,397),(460,484)),78);o=run(S[0],(538,478),(52,232));A=(95,374);B=(449,374);end=[((52,232),(50,294),(62,349)),((62,349),(68,374),(95,374))]
        i=S[1];inn=run(i,(128,220.5),(443,347));inn=[inn[0]]+inn[1:]+[((443,347),(160,347)),((160,347),(141,347),(137.6,330)),((137.6,330),(128.5,281),(128,220.5))]
    else:
        t=sh(run(top,(310,397),(390,364)),110);o=run(S[0],(500,360),(54.5,232));A=(66,374);B=(421,374);end=[((54.5,232),(40,294),(40,348)),((40,348),(40,374),(66,374))]
        i=S[1];inn=run(i,(132,220.5),(421,347))+[((421,347),(137,347)),((137,347),(119,347),(119.6,329)),((119.6,329),(120.5,281),(132,220.5))]
    c=[(A,B),(B,t[0][0])]+t+[(t[-1][-1],o[0][0])]+o+end
    emit(font,'uni04D8',[c,inn],font['hmtx']['uni04D8'][0])
def swap(font,name,rules):
    cs=segs(font,name)
    for a,b,new in rules:
        hit=0
        for c in cs:
            for k,s in enumerate(c):
                if near(s[0],a) and near(s[-1],b):c[k]=(s[0],new,s[-1]);hit=1
        assert hit,(name,a,b)
    emit(font,name,cs,font['hmtx'][name][0])
def rounded(cs,r=9):
    out=[]
    for c in cs:
        c=[s for s in c if math.dist(s[0],s[-1])>.4];n=[];m=len(c);cutb=[0]*m;cutf=[0]*m;cor=[]
        for i in range(m):
            a,b=c[i],c[(i+1)%m];la,lb=(math.dist(s[0],s[-1]) for s in(a,b))
            if len(a)==2 and len(b)==2:
                u=((a[1][0]-a[0][0])/la,(a[1][1]-a[0][1])/la);v=((b[1][0]-b[0][0])/lb,(b[1][1]-b[0][1])/lb);d=abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
                if d>50 and min(la,lb)>8:
                    q=min(r,la*.46,lb*.46);cutb[i]=q;cutf[(i+1)%m]=q
        for i in range(m):
            s=c[i]
            if len(s)>2:n.append(s);continue
            L=math.dist(*s);u=((s[1][0]-s[0][0])/L,(s[1][1]-s[0][1])/L)
            p=(s[0][0]+u[0]*cutf[i],s[0][1]+u[1]*cutf[i]);q=(s[1][0]-u[0]*cutb[i],s[1][1]-u[1]*cutb[i]);n.append((p,q))
            if cutb[i]:
                t=c[(i+1)%m];M=math.dist(*t);v=((t[1][0]-t[0][0])/M,(t[1][1]-t[0][1])/M);n.append((q,s[1],(s[1][0]+v[0]*cutb[i],s[1][1]+v[1]*cutb[i])))
        out.append(n)
    return out
def fix(font,it):
    rot(font,it);big(font,it)
    if it:
        cs=segs(font,'uni041B')
        for c in cs:
            for k,s in enumerate(c):
                if near(s[0],(95,60)):c[k]=((95,60),(92,54.2),(92,48));z=c[(k+1)%len(c)];c[(k+1)%len(c)]=((92,48),(92,31),z[-1])
        emit(font,'uni041B',cs,font['hmtx']['uni041B'][0])
    else:
        swap(font,'uni041B',[((81,60),(89.5,36),(77,46)),((41.5,36),(50,60),(43.6,37.7))])
        swap(font,'uni043B',[((73,60),(79.5,36),(70.3,49.4))])
if __name__=='__main__':
    for K in('Regular','Italic'):
        f=TTFont(f'cand-{K}.ttf');fix(f,K=='Italic');f.save(f'cand-{K}.ttf')
