import sys
from fontTools.ttLib import TTFont
from em9 import put,P
from base32 import base
from patch31 import apply,R,I
from tidy import bars,straighten
V='T1131'
M=dict(P,lean=.06,top1=179,bot=151,xb=216.5)
def tips(f):
    g=f['glyf']['uni043C'];c=g.coordinates;h=0
    for a,b in(((160,446),(158,450)),((157,441),(157,437)),((197,75),(199,71)),((200,80),(200,84))):
        for i,p in enumerate(c):
            if tuple(p)==a:c[i]=b;h+=1
    g.recalcBounds(f['glyf']);return h
def anchors(f,d=18):
    h=0
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in l.SubTable:
            s=getattr(s,'ExtSubTable',s)
            if getattr(s,'BaseCoverage',None) and 'uni043C' in s.BaseCoverage.glyphs:
                for a in s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index('uni043C')].BaseAnchor:
                    if a:a.XCoordinate+=d;h+=1
    return h
def rename(f,K):
    fam=f'Very Peri Serif {V}';ps=f'VeryPeriSerif{V}-{K}'
    for n in f['name'].names:
        t={1:fam,2:K,3:f'1.131;VPER;{ps}',4:f'{fam} {K}',5:'Version 1.131',6:ps,16:fam,17:K}.get(n.nameID)
        if t:n.string=t
    f['head'].fontRevision=1.131
if __name__=='__main__':
    F,_=base()
    for K,f in F.items():
        log=apply(f,R if K=='Regular' else I,set());print(K,'П',bars(f,K));print(K,'линии',straighten(f,K))
        if K=='Italic':
            pts,_=put(f,.35,True,P=M);assert tips(f)==4 and anchors(f)==2
            a=[f['hmtx'][g][0] for g in f.getGlyphOrder() if f['hmtx'][g][0]>0];f['OS/2'].xAvgCharWidth=round(sum(a)/len(a))
        rename(f,K);f.save(f'VeryPeriSerif{V}-{K}.ttf');w=TTFont(f'VeryPeriSerif{V}-{K}.ttf');w.flavor='woff2';w.save(f'VeryPeriSerif{V}-{K}.woff2');print(K,'patched',len(log))
