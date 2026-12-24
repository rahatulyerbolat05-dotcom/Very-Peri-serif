from fontTools.ttLib import TTFont
from relax2 import contours,write
from level import tilt
B={'Regular':(((160,655),[(160,675,False),(171,690,False),(184,690,True)]),((386,655),[(386,675,False),(375,690,False),(362,690,True)])),
'Italic':(((259,653),[(264,675,False),(279,690,False),(293,690,True)]),((488,672),[(488,690,False),(471,690,True)]))}
def bars(f,k):
    done=[]
    for n in f.getGlyphOrder():
        if 'uni041F' not in n:continue
        CC=contours(f,n)
        for ci,c in enumerate(CC):
            m=len(c);h=[i for i in range(m) if c[i][2] and c[(i+1)%m][2] and abs(c[i][0]-c[(i+1)%m][0])>150 and abs(c[i][1]-c[(i+1)%m][1])<4 and 684<c[i][1]<694]
            if len(h)!=1:continue
            c=c[h[0]:]+c[:h[0]]
            def walk(seq,left):
                (x,y),pts=B[k][0 if left else 1]
                for j,p in enumerate(seq):
                    if p[2] and abs(p[0]-x)<=2 and p[1]<=y:return j,pts
                raise ValueError((n,seq[:6]))
            first,second=c[0],c[1];lf=first[0]<second[0];rest=c[2:]
            j2,p2=walk(rest,not lf);j1,p1=walk(rest[::-1],lf)
            CC[ci]=p2[::-1]+rest[j2:len(rest)-j1]+p1;write(f,n,CC);done.append(n)
    return done
def straighten(f,k):
    T=TTFont(f'VeryPeriSerifT1129-{k}.ttf');out=[]
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if g.isComposite() or g.numberOfContours<1 or n not in T['glyf'].glyphs or T['glyf'][n].isComposite():continue
        t=[q for q in tilt(f,n) if abs(q[3])<=2]
        if not t:continue
        ex=[]
        for c in contours(T,n):
            for i in range(len(c)):
                a,b=c[i],c[(i+1)%len(c)]
                if a[2] and b[2]:
                    if a[1]==b[1] and abs(a[0]-b[0])>=30:ex.append(('гор',a[1],min(a[0],b[0]),max(a[0],b[0])))
                    if a[0]==b[0] and abs(a[1]-b[1])>=30:ex.append(('верт',a[0],min(a[1],b[1]),max(a[1],b[1])))
        CC=contours(f,n);hit=0
        for kind,a,b,d in t:
            ax=1 if kind=='гор' else 0;lo,hi=sorted((a[1-ax],b[1-ax]))
            m=[e for e in ex if e[0]==kind and abs(e[1]-a[ax])<=2 and abs(e[1]-b[ax])<=2 and min(hi,e[3])-max(lo,e[2])>.6*(hi-lo)]
            if not m:continue
            v=m[0][1]
            for c in CC:
                for i,p in enumerate(c):
                    if p[2] and tuple(p[:2]) in(tuple(a),tuple(b)):
                        q=list(p);q[ax]=v;c[i]=tuple(q);hit+=1
        if hit:write(f,n,CC);out.append((n,hit))
    return out
