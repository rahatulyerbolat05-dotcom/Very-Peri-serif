import sys,glob
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as P
from matplotlib.patches import PathPatch
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
def rec(font,ch):
    gs=font.getGlyphSet();n=font.getBestCmap().get(ord(ch)) if len(ch)==1 else ch
    p=DecomposingRecordingPen(gs);gs[n].draw(p);v,c,on,off=[],[],[],[]
    for o,a in p.value:
        if o=='moveTo':v+=a;c+=[1];on+=a
        elif o=='lineTo':v+=a;c+=[2];on+=a
        elif o=='qCurveTo':
            if a[-1] is None:
                pts=list(a[:-1]);s=((pts[-1][0]+pts[0][0])/2,(pts[-1][1]+pts[0][1])/2);v+=[s];c+=[1];a=tuple(pts)+(s,)
            for q,e in decomposeQuadraticSegment(a):v+=[q,e];c+=[3,3]
            off+=a[:-1];on+=[a[-1]]
        elif o=='curveTo':v+=a;c+=[4]*3;on+=[a[-1]];off+=a[:-1]
        elif o=='closePath':v+=[(0,0)];c+=[79]
    return P(v,c),on,off
def sheet(fp,chars,out,cols=4,nodes=True,dpi=100):
    f=TTFont(fp) if isinstance(fp,str) else fp
    rows=-(-len(chars)//cols);fig,ax=plt.subplots(rows,cols,figsize=(cols*4.1,rows*5),dpi=dpi)
    for a in ax.flat:a.axis('off')
    for a,ch in zip(ax.flat,chars):
        g=f
        if isinstance(ch,tuple):g,ch=ch
        p,on,off=rec(g,ch);a.add_patch(PathPatch(p,fc='#222' if not nodes else '#bbb',ec='k',lw=.6 if nodes else 0))
        if nodes:
            a.plot(*zip(*on),'r.',ms=4)
            if off:a.plot(*zip(*off),'b.',ms=2)
        b=p.get_extents();a.set_xlim(b.x0-15,b.x1+15);a.set_ylim(b.y0-15,b.y1+15);a.set_aspect('equal')
    fig.tight_layout();fig.savefig(out);plt.close(fig)
R=lambda k:glob.glob(f'/home/user/Very-Peri-serif/fonts/ttf/*{k}.ttf')[0]
if __name__=='__main__':
    sheet(R('Regular'),'ФбщшЛДOo','nR.png'); sheet(R('Italic'),'ФбБЯжқфO','nI.png')
