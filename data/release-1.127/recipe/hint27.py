import copy,io,os,sys,tempfile
from pathlib import Path
from ttfautohint import ttfautohint
sys.path.insert(0,str(Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3])/'data/release-1.124/recipe'))
import hint24
hint24.LET=[*hint24.LET,(0x500,0x52f),*((c,c) for c in(0x394,0x3a9,0x3c0,0x2034,0x2202,0x220f,0x2211,0x221a,0x222b))]
SIGNS=((0xa4,0xac),(0xb1,0xb9),(0x192,0x192),(0x2bc,0x2bc),(0x308,0x308),(0x2020,0x2021),(0x2032,0x2033),(0x2044,0x2044),(0x2070,0x2079),(0x2190,0x2199),(0x2248,0x2248),(0x2260,0x2265),(0xfffd,0xfffd))
hint24.LET+=SIGNS
def arches(f):
    r=[];G=f['glyf']
    for n in f.getGlyphOrder():
        if G[n].isComposite() or G[n].numberOfContours<1:continue
        c,e,t=G[n].getCoordinates(G);s=0
        for k in e:
            q=list(range(s,k+1));s=k+1
            for i,p in enumerate(q):
                a,b=q[i-1],q[(i+1)%len(q)]
                if t[p]&1 and not t[a]&1 and not t[b]&1 and c[p][1]==516 and {c[a][1],c[b][1]}=={518,514}:r.append((n,c[p][0],516,24))
    return tuple(r)
PLAIN={'uni221E','uni25CC'}
BROKEN=('.notdef','minus','ordfeminine','ordmasculine','trademark')
def mend(f,native_path):
    s=io.BytesIO();f.save(s);w=hint24.TTFont(io.BytesIO(s.getvalue()));native=hint24.TTFont(native_path);G=w['glyf'];hint24.bare(w);own=set(native.getGlyphOrder())
    spare=next(n for n in w.getGlyphOrder() if n not in own and hint24.simple(w,n));G.glyphs[spare]=copy.deepcopy(G['.notdef']);w['hmtx'].metrics[spare]=w['hmtx'].metrics['.notdef'];hold=[spare if n=='.notdef' else n for n in BROKEN]
    ncm={c:n for c,n in native.getBestCmap().items() if n not in BROKEN};free=[c for c in hint24.POOL if c not in ncm];t=hint24.CmapSubtable.newSubtable(4);t.platformID,t.platEncID,t.language=3,1,0;t.cmap={**ncm,**dict(zip(free,hold))};w['cmap'].tables=[t]
    for x in('GSUB','GPOS','GDEF'):w[x]=native[x]
    with tempfile.TemporaryDirectory() as d:
        a,b=Path(d)/'a.ttf',Path(d)/'b.ttf';w.save(a);ttfautohint(in_file=str(a),out_file=str(b),no_info=True);h=hint24.TTFont(b);h['glyf'].glyphs
        assert all(h.getTableData(x)==native.getTableData(x) for x in('fpgm','prep','cvt '))
        assert all(h['glyf'][n].program.getBytecode()==native['glyf'][n].program.getBytecode() for n in native.getGlyphOrder() if n not in BROKEN and hint24.simple(native,n))
        for n,m in zip(BROKEN,hold):f['glyf'][n].program.fromBytecode(h['glyf'][m].program.getBytecode())
        for x in('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxStackElements'):setattr(f['maxp'],x,max(getattr(h['maxp'],x),getattr(f['maxp'],x)))
def hint(f,native,K,names):
    G=f['glyf'];names=set(names)|{n for n in f.getGlyphOrder() if hint24.simple(f,n) and not G[n].program.getBytecode()}-PLAIN
    hint24.EDGE[K]=arches(f) if K=='Regular' else ()
    s=io.BytesIO();f.save(s);code,_,own,top=hint24.programs(s.getvalue(),native,K);assert not own,own;moved=[]
    for n,c in code.items():
        p=f['glyf'][n].program
        if n in names:p.fromBytecode(c)
        elif p.getBytecode()!=c:moved.append(n)
    assert not moved,moved;assert set(names)<=set(code),set(names)-set(code)
    for t,v in top.items():setattr(f['maxp'],t,max(v,getattr(f['maxp'],t)))
    f['maxp'].maxSizeOfInstructions=max(f['maxp'].maxSizeOfInstructions,*(len(f['glyf'][n].program.getBytecode()) for n in names))
    mend(f,native)
