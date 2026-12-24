import sys,math
from fontTools.ttLib import TTFont
from relax2 import contours,quads
def tilt(f,n,lo=36):
    r=[]
    for c in contours(f,n):
        k=len(c)
        for i in range(k):
            a,b=c[i],c[(i+1)%k]
            if not(a[2] and b[2]):continue
            dx,dy=b[0]-a[0],b[1]-a[1]
            if abs(dx)>=lo and 0<abs(dy)<=abs(dx)*.022+.01:r.append(('гор',a[:2],b[:2],dy))
            if abs(dy)>=lo and 0<abs(dx)<=abs(dy)*.022+.01:r.append(('верт',a[:2],b[:2],dx))
    return r
if __name__=='__main__':
    from hookfull import rel
    for k in('Regular','Italic'):
        n=TTFont(f'VeryPeriSerifT1131-{k}.ttf');o=rel('1.118',k);rev={g:chr(c) for c,g in n.getBestCmap().items()};L=[]
        for g in n.getGlyphOrder():
            G=n['glyf'][g]
            if G.isComposite() or G.numberOfContours<1:continue
            same=g in o['glyf'].glyphs and not o['glyf'][g].isComposite() and o['glyf'][g].compile(o['glyf'])==G.compile(n['glyf'])
            t=tilt(n,g)
            if t:L.append((rev.get(g,g),same,t))
        print('##',k);[print('  ',a,'как в 1.118' if s else 'изменена',t) for a,s,t in L if not s];print('   без изменений с 1.118:',[(a,len(t)) for a,s,t in L if s])
