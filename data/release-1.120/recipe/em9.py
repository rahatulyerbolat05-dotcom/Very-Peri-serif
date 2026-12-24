import math,sys,array,itertools
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.cu2qu import curve_to_quadratic
from em7 import parts,report
from em2 import shift
P=dict(h9=33,tb0=28.5,tb1=24.,mid=194,tr=432,U=36,top2=443,xb=223.5,bot=158,h12=28,h13=29,nt=78,st=.39,sb=.565,top1=169,h3=30)
DX=15
def points(c,tol):
    S=[]
    for s in c:
        if math.dist(s[0],s[-1])<.3:continue
        if len(s)==4:
            q=curve_to_quadratic(s,tol);S.append([tuple(q[0]),[tuple(p) for p in q[1:-1]],tuple(q[-1])])
        elif len(s)==3:S.append([s[0],[s[1]],s[2]])
        else:S.append([s[0],[],s[1]])
    n=len(S);out=[]
    for i,(a,o,b) in enumerate(S):
        p=S[i-1];drop=False
        if o and p[1]:
            m=((p[1][-1][0]+o[0][0])/2,(p[1][-1][1]+o[0][1])/2);drop=math.dist(m,a)<.8
        if not drop:out.append((round(a[0]),round(a[1]),True))
        out+=[(round(x),round(y),False) for x,y in o]
    return out
def glyph(pts):
    g=Glyph();g.numberOfContours=1;g.coordinates=GlyphCoordinates([p[:2] for p in pts]);g.flags=array.array('B',[int(p[2]) for p in pts]);g.endPtsOfContours=[len(pts)-1]
    from fontTools.ttLib.tables import ttProgram
    g.program=ttProgram.Program();g.program.fromBytecode(b'');return g
def put(f,tol=.6,rel=True,P=P,DX=DX):
    c,q=parts(f,**P);pts=points(shift(c,DX),tol)
    if rel:
        a=sys.argv;sys.argv=['x']
        from seal import relax
        sys.argv=a;pts,k=relax(pts,set())
    g=glyph(pts);f['glyf'].glyphs['uni043C']=g;g.recalcBounds(f['glyf']);f['hmtx'].metrics['uni043C']=(508+P['U']+DX,g.xMin);return pts,q
if __name__=='__main__':
    from joints import joints
    for tol in(.2,.35,.6,1.):
        for rel in(False,True):
            f=TTFont('VeryPeriSerifT1130-Italic.ttf');p,q=put(f,tol,rel);f.save(f'em-n{tol}{"r" if rel else ""}.ttf');j=sorted(joints(f,'uni043C',5),reverse=True)
            print(tol,rel,'points',len(p),'breaks',[x[:2] for x in j][:9])
