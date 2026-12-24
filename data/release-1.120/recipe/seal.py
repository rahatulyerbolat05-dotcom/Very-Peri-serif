import io,json,math,sys,itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R=sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).resolve().parents[3])
sys.path.insert(0,R+'/tools')
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.otlLib import builder
import array,zipfile
def old(K):
    with zipfile.ZipFile(R+'/dist/VeryPeriSerif-1.118.zip') as z:return TTFont(io.BytesIO(z.read(f'VeryPeriSerif-1.118/fonts/ttf/VeryPeriSerif-{K}.ttf')))
LIM=2.5
def ang(a,p,b):
    u=(p[0]-a[0],p[1]-a[1]);v=(b[0]-p[0],b[1]-p[1]);n=math.hypot(*u)*math.hypot(*v)
    return math.degrees(math.acos(max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/n)))) if n else 0
def bad(P,i):
    n=len(P);a,p,b=P[i-1],P[i],P[(i+1)%n]
    if not p[2] or (a[2] and b[2]):return 0
    g=ang(a,p,b)
    if g>20 and max(math.dist(a[:2],p[:2]),math.dist(b[:2],p[:2]))<8:return 0
    return g if 1.2<g<26 else 0
def relax(C,keep):
    P=[tuple(p) for p in C];orig={i:p for i,p in enumerate(P)};P=[p+(i,) for i,p in enumerate(P)];log=0
    i=0
    while i<len(P) and len(P)>4:
        a,p,b=P[i-1],P[i],P[(i+1)%len(P)]
        if bad(P,i) and p[:2] not in keep and not a[2] and not b[2]:
            m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if math.dist(m,p[:2])<=1.6:P.pop(i);log+=1;continue
        i+=1
    for _ in range(3):
        for i in range(len(P)):
            g=bad(P,i)
            if not g or P[i][:2] in keep:continue
            n=len(P);ix=[(i-1)%n,i,(i+1)%n];near=[(i-2)%n,(i-1)%n,i,(i+1)%n,(i+2)%n]
            def cost():
                s=0
                for j in near:
                    x=bad(P,j);s+=x*x
                    if P[j][2] and P[j-1][2] and math.dist(P[j][:2],P[j-1][:2])>14:
                        o,q=orig[P[j-1][3]],orig[P[j][3]];t=abs(math.degrees(math.atan2(P[j][1]-P[j-1][1],P[j][0]-P[j-1][0])-math.atan2(q[1]-o[1],q[0]-o[0])))%360;s+=(min(t,360-t)*6)**2
                return s+sum(.35*math.dist(P[j][:2],orig[P[j][3]][:2])**2 for j in ix)
            best=cost();sv=[P[j] for j in ix];top=sv
            opts=[[(q[0]+dx,q[1]+dy)+q[2:] for dx in(-1,0,1) for dy in(-1,0,1) if math.dist((q[0]+dx,q[1]+dy),orig[q[3]][:2])<=2.3 and not(q[:2] in keep and(dx or dy))] for q in sv]
            for c in itertools.product(*opts):
                for j,q in zip(ix,c):P[j]=q
                v=cost()
                if v<best-1e-6:best,top=v,list(c)
            for j,q in zip(ix,top):P[j]=q
            log+=top!=sv
    for i in range(len(P)):
        n=len(P);a,p,b=P[i-1],P[i],P[(i+1)%n];g=bad(P,i)
        if g<=LIM or p[:2] in keep and g<=2.5:continue
        for q,r,j in sorted(((a,b,(i+1)%n),(b,a,i-1)),key=lambda z:-math.dist(z[0][:2],p[:2])):
            if not r[2]:
                d=math.dist(q[:2],p[:2]);u=((p[0]-q[0])/d,(p[1]-q[1])/d);t=(r[0]-p[0])*u[0]+(r[1]-p[1])*u[1]
                w=(round(p[0]+u[0]*t),round(p[1]+u[1]*t))
                near=[(i+k)%n for k in(-3,-2,-1,0,1,2,3)];e=lambda:sum(bad(P,z)**2 for z in near)
                v=e();P[j]=w+r[2:]
                if math.dist(w,r[:2])<=6 and e()<v:log+=1;break
                P[j]=r
    return [p[:3] for p in P],log
def glyphs(f,o):
    O=set(o.getGlyphOrder());G=f['glyf'];n=0
    for name in f.getGlyphOrder():
        g=G[name]
        if g.numberOfContours<=0:continue
        if name in O and g.compile(G)==o['glyf'][name].compile(o['glyf']):continue
        assert not getattr(g,'program',None) or not g.program.getBytecode(),name
        c,e,fl=g.getCoordinates(G);keep=set()
        if name in O and o['glyf'][name].numberOfContours>0:
            oc,_,of=o['glyf'][name].getCoordinates(o['glyf']);keep={tuple(p) for p in oc}&{tuple(p) for p in c}
        out=[];ends=[];s=0
        for en in e:
            C=[(c[i][0],c[i][1],bool(fl[i]&1)) for i in range(s,en+1)];s=en+1
            D,k=relax(C,keep);n+=k;out+=D;ends.append(len(out)-1)
        lsb=f['hmtx'][name][1]-g.xMin
        g.coordinates=GlyphCoordinates([p[:2] for p in out]);g.flags=array.array('B',[int(p[2]) for p in out]);g.endPtsOfContours=ends;g.recalcBounds(G)
        f['hmtx'][name]=(f['hmtx'][name][0],g.xMin+lsb)
    return n
def native(f,o,K):
    r=json.loads(Path(R+'/data/italic-author-em/regular-native-records.json').read_text())['glyph_records'] if K=='Regular' else {}
    b=[]
    for n,v in r.items():
        if 'native_copy' in v and n in o['glyf'].glyphs and f['glyf'][n].compile(f['glyf'])!=o['glyf'][n].compile(o['glyf']):f['glyf'][n]=o['glyf'][n];f['hmtx'][n]=o['hmtx'][n];b.append(n)
    return b
def pairs(lk):
    P={}
    for st in lk.SubTable:
        st=getattr(st,'ExtSubTable',st);assert st.Format==1
        for a,ps in zip(st.Coverage.glyphs,st.PairSet):
            for r in ps.PairValueRecord:P.setdefault((a,r.SecondGlyph),(r.Value1,r.Value2))
    return P
def kerning(f,o,K):
    nat=set(TTFont(f'{R}/reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').getGlyphOrder())
    if K=='Italic':nat|=set(json.loads(Path(R+'/data/release-1.119/manifest.json').read_text())['native_cyrillic_clones'])
    L=f['GPOS'].table.LookupList.Lookup;b0=len(o['GPOS'].table.LookupList.Lookup);cut=0
    for lk in L[b0:]:
        P=pairs(lk);Q={k:v for k,v in P.items() if not(k[0] in nat and k[1] in nat)};cut+=len(P)-len(Q)
        if K=='Regular' and lk is L[-1]:
            k=(f.getBestCmap()[0x2116],f.getBestCmap()[0x4d9]);Q[k]=(builder.buildValue({'XAdvance':45+(Q[k][0].XAdvance if k in Q else 0)}),None)
        i=f.getBestCmap()[0x456]
        for d in('uni0456.dotless','dotlessi'):
            if d in f['glyf'].glyphs:
                for (a,b),v in list(Q.items()):
                    if a==i and b not in nat:Q.setdefault((d,b),v)
        lk.SubTable=builder.buildPairPosGlyphs(Q,f.getReverseGlyphMap());lk.SubTableCount=len(lk.SubTable);lk.LookupFlag=8
    return cut
def job(K):
    f=TTFont(f'VeryPeriSerifT1129-{K}.ttf');o=old(K);r=(K,'native',native(f,o,K),'nodes',glyphs(f,o),'latin pairs restored',kerning(f,o,K))
    f.save(f'VeryPeriSerifT1130-{K}.ttf');return r
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:
        for r in e.map(job,('Regular','Italic')):print(r)
