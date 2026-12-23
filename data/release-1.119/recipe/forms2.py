import pathops,math
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from ligs import Kit,op,add,U,I_,D_
from scan import segs
import forms
def topath(cs,dx=0):
    p=pathops.Path();q=p.getPen()
    for c in cs:
        q.moveTo((c[0][0][0]+dx,c[0][0][1]))
        for i,s in enumerate(c):
            t=[(x+dx,y) for x,y in s[1:]]
            if len(s)==2:
                if i<len(c)-1:q.lineTo(*t)
            elif len(s)in(3,5):q.qCurveTo(*t)
            else:q.curveTo(*t)
        q.closePath()
    p.simplify(fix_winding=True);return p
def put(font,name,path,adv):
    p=TTGlyphPen(None);path.draw(Cu2QuPen(p,.25));g=p.glyph();font['glyf'].glyphs[name]=g;g.recalcBounds(font['glyf']);font['hmtx'].metrics[name]=(round(adv),g.xMin)
def make(font):
    k=Kit(font);w=lambda n:font['hmtx'][n][0]
    ic=forms.remap(segs(font,'uni0406'),[(120,3)],[(300,210)],0)
    stem=lambda x:topath(ic,x-89)
    cut=lambda p,a,b,c,d:op(p,k.box(a,b,c,d),D_)
    keep=lambda p,a,b,c,d:op(p,k.box(a,b,c,d),I_)
    def top2(x0,x1,y=398):
        c=(x0+x1)/2;return add(keep(stem(x0),-200,y,c+.5,700),keep(stem(x1-68),c-.5,y,900,700))
    from ligs import stems
    st0=lambda c:[v for v in stems(k,c)][0]
    def bowl(x,nar):
        o=x-146;r=399+o-nar;ri=326+o-nar;m=204+o-nar
        c=[[((x-20,0),(m+13,0)),((m+13,0),(m+52,0),(m+85.5,11)),((m+85.5,11),(m+119,22),(m+143.5,42)),((m+143.5,42),(r-27,62),(r-13.5,90.5)),((r-13.5,90.5),(r,119),(r,153)),((r,153),(r,247),(m+104,325),(m+10,325)),((m+10,325),(x+13,325)),((x+13,325),(x,325),(x,340)),((x,340),(x-20,340)),((x-20,340),(x-20,0))],
           [((m+10,25),(x+16,25),(x,42),(x,80)),((x,80),(x,267)),((x,267),(x,288),(x+12,299),(m,299)),((m,299),(m+37,299),(ri-31,266),(ri,201),(ri,153)),((ri,153),(ri,113),(ri-30,56),(m+41,25),(m+10,25))]]
        a=topath([c[0]]);b=topath([c[1]]);return op(a,b,D_),r
    out={}
    def soft(x,nar):
        b,r=bowl(x,nar);s=stem(x-68);s=op(s,k.box(x-.01,-10,x+200,200),D_);return add(s,b),r
    p,r=soft(151,38);out['uni044C.ss11']=(p,r+24)
    p,r=soft(151,42);out['uni044B.ss11']=(add(p,stem(r+38)),r+38+68+70+13)
    b,r=bowl(164,38);head=cut(k.g('ъ'),164,-50,600,320);head=cut(head,96.5,-50,600,320);sh=op(stem(96),k.box(163.99,-10,400,900),D_);head=add(keep(k.g('ъ'),-100,330,164,600),keep(sh,-100,-10,164,400));out['uni044A.ss11']=(add(head,b),r+24)
    che=cut(k.g('ч'),205,424,600,600);che=cut(che,315,-50,600,600);che=cut(che,270,-50,600,200)
    out['uni0447.ss11']=(add(che,stem(281),keep(stem(39),73,420,300,600)),281+68+70+13)
    ya=keep(k.g('я'),-50,246.5,251,600);ya=op(ya,k.quad((213,516),(290,510),(400,510),(400,560),(213,560)),D_)
    leg=keep(k.g('Я'),-50,-10,200,120)
    pen=k.quad((41+(89-41)*158/291,89),(97.5,89),(97+(252-88)*131/239,252),(41+(252-41)*158/291,252))
    top=k.quad((213,505),(213,516),(290,510),(318,510),(318,480),(245,480))
    st=stem(250);st=cut(st,-50,400,250,600)
    out['uni044F.ss11']=(add(ya,leg,pen,top,st),318+70+13)
    ve=cut(k.g('в'),-50,400,146,600);out['uni0432.ss11']=(add(ve,keep(top2(*st0('в')),-50,398,146,600),k.quad((112,480),(112,510),(146,510),(208,514.6),(208,498),(165,495),(150,480))),w('uni0432'))
    for n in[g for g in font.getGlyphOrder() if g.split('.')[0]in('uni043A','uni049B') and not g.endswith('ss11')]:
        c=n;
        ka=cut(k.g(c),-50,400,170,600);out[n+'.ss11']=(add(ka,top2(*st0(c))),w(n))
    yu=k.g('ю');out['uni044E.ss11']=(yu,w('uni044E'))
    x,x1=st0('ю');yu=cut(yu,-100,400,x1+4,600);out['uni044E.ss11']=(add(yu,top2(x,x1)),w('uni044E'))
    for n,(p,a) in out.items():put(font,n,p,a)
    return dict.fromkeys(out,1)
def ef(font,reg):
    k=Kit(font);t=k.sl;E=lambda rx,ry,kk:[[((-rx,0),(-rx,ry*kk),(-rx*kk,ry),(0,ry)),((0,ry),(rx*kk,ry),(rx,ry*kk),(rx,0)),((rx,0),(rx,-ry*kk),(rx*kk,-ry),(0,-ry)),((0,-ry),(-rx*kk,-ry),(-rx,-ry*kk),(-rx,0))]]
    old=k.g('Ф');s=ligs_stem(k,old);cx=(s[0]+s[1])/2
    def ring(rx,ry,kk):
        p=pathops.Path();topath(E(rx,ry,kk)).draw(TransformPen(p.getPen(),(1,0,t,1,cx+t*360,360)));return p
    r=op(ring(268,270.5,.556),ring(190,243.5,.60),D_)
    ends=add(op(old,k.box(-500,640,1500,900),I_),op(old,k.box(-500,-200,1500,80),I_))
    put(font,'uni0424',add(r,ends,k.box(s[0],79,s[1],641)),font['hmtx']['uni0424'][0]);print('italic ef stem',s)
def ligs_stem(k,g):
    p=op(g,k.box(-500,359,1500,361),I_);xs=sorted((c.bounds[0],c.bounds[2]) for c in p.contours);a=xs[1];return a[0]-k.sl*359,a[1]-k.sl*361
def kinks(font,n,lo=4,hi=40):
    r=[]
    for c in segs(font,n):
        for a,b in zip(c,c[1:]+c[:1]):
            u=(a[-1][0]-a[-2][0],a[-1][1]-a[-2][1]);v=(b[1][0]-b[0][0],b[1][1]-b[0][1])
            d=abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
            L=[math.dist(s[0],s[-1]) for s in(a,b)]
            if min(L)<2.5 or lo<d<hi and min(L)>4:r.append((tuple(map(round,b[0])),round(d),round(min(L),1)))
    return r
if __name__=='__main__':
    from fontTools.ttLib import TTFont
    from nodes import sheet
    f=TTFont('cand-Regular.ttf');new=make(f);o=f.getGlyphOrder()[:]+list(new);f.setGlyphOrder(o);f['glyf'].glyphOrder=o
    i=TTFont('cand-Italic.ttf');j=TTFont('cand-Italic.ttf');ef(j,f)
    sheet(f,list(new)+[(i,'Ф'),(j,'Ф'),(i,'O')],'q2.png',cols=7,nodes=False,dpi=62)
    for n in new:print(n,f['hmtx'][n],kinks(f,n))
