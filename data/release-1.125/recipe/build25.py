import array,io,json,os,sys
from pathlib import Path
REPO=Path(os.environ.get('VERY_PERI_REPO') or str(Path(__file__).resolve().parents[3]));HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(REPO/'data/release-1.124/recipe'));sys.path.insert(0,str(REPO/'tools'))
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from store import load
from hint24 import programs
from build24 import real,matrix,lookup
MASTERS=REPO/'data/release-1.124/masters';NATIVE=REPO/'reference/instrument-serif/fonts/ttf'
def kern(f,P):
    if not P:return
    o=f.getGlyphOrder();ix={n:i for i,n in enumerate(o)};g=f['GPOS'].table;L=g.LookupList.Lookup;last={tuple(r.Feature.LookupListIndex)[-1] for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'};assert last=={len(L)-1}
    i=len(L)-1;M=matrix(L[i],ix,len(o))
    for (a,b),k in P.items():M[ix[a],ix[b]]+=k
    L[i]=lookup(M,o,L[i].LookupFlag)
def rings_of(g,gl):
    c,e,fl=g.getCoordinates(gl);o=[];s=0
    for k in e:o.append([(x,y,q&1) for (x,y),q in zip(c[s:k+1],fl[s:k+1])]);s=k+1
    return o
def draw(f,D,SH):
    gl=f['glyf'];hm=f['hmtx'];move={n for n in SH if not gl[n].isComposite()}
    for n in [*D,*sorted(move-set(D))]:
        dx=SH.get(n,0);g=gl[n];R=D[n] if n in D else rings_of(g,gl);p=[(x+dx,y,o) for r in R for x,y,o in r];g.coordinates=GlyphCoordinates([(x,y) for x,y,_ in p]);g.flags=array.array('B',[o for _,_,o in p]);g.endPtsOfContours=[sum(map(len,R[:i+1]))-1 for i in range(len(R))];g.numberOfContours=len(R);g.recalcBounds(gl);hm[n]=(hm[n][0]+dx,g.xMin)
    seen=set(D)|move
    for _ in range(3):
        for n in f.getGlyphOrder():
            g=gl[n]
            if g.isComposite() and n not in seen and any(c.glyphName in seen for c in g.components):
                dx=SH.get(n,0)
                if dx:
                    assert g.components[0].glyphName in move and SH[g.components[0].glyphName]==dx,n
                    for c in g.components[1:]:c.x+=dx
                g.recalcBounds(gl);hm[n]=(hm[n][0]+dx,g.xMin);seen.add(n)
    assert set(SH)<=seen
    return sorted(seen-set(D)-move),move
def anchors(f,SH):
    seen={}
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in real(l):
            if s.LookupType==4:
                for n,r in zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord):
                    if n in SH:
                        for a in r.BaseAnchor:
                            if a is not None and id(a) not in seen:a.XCoordinate+=SH[n];seen[id(a)]=a
    return len(seen)
def hint(f,K,D):
    s=io.BytesIO();f.save(s);code,_,own,top=programs(s.getvalue(),NATIVE/f'InstrumentSerif-{K}.ttf',K);assert not own;moved=[]
    for n,c in code.items():
        p=f['glyf'][n].program
        if n in D:p.fromBytecode(c)
        elif p.getBytecode()!=c:moved.append(n)
    assert not moved,moved
    for t,v in top.items():setattr(f['maxp'],t,max(v,getattr(f['maxp'],t)))
    f['maxp'].maxSizeOfInstructions=max(f['maxp'].maxSizeOfInstructions,*(len(f['glyf'][n].program.getBytecode()) for n in D))
def make(K,D,SH,P,out):
    f=TTFont(MASTERS/f'{K}.ttf');f.recalcTimestamp=False;f['GSUB'].table;f['GPOS'].table;f['GDEF'].table
    comp,move=draw(f,D,SH);n=anchors(f,SH);kern(f,P);hint(f,K,set(D)|move);f.save(out);return comp,n
if __name__=='__main__':
    Z=json.loads((HERE/'outlines25.json').read_text());sp=load(HERE/'spacing25.json') if (HERE/'spacing25.json').exists() else {}
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for K in sys.argv[2:] or ['Regular','Italic']:
        SH,P=sp.get(K,({},{}));c=make(K,Z[K],SH,P,out/f'{K}.ttf');print(K,'контуров',len(Z[K]),'пар',len(P),'составные',c[0],'якорей',c[1])
