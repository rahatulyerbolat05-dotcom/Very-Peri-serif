import io,os,subprocess,sys,tempfile
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from ttfautohint import ttfautohint
LET=[(0x400,0x4ff),(0x18f,0x18f),(0x259,0x259),(0x20a0,0x20bf),(0x2116,0x2116),(0x2010,0x2015)]
POOL=[c for a,b in((0x1e00,0x1eff),(0x2c60,0x2c7b),(0xa722,0xa76f),(0xa771,0xa787),(0x250,0x2af),(0x180,0x18e),(0x190,0x24f)) for c in range(a,b+1)]
EDGE={'Regular':(('uni043B',246,516,24),('uni0459',246,516,24)),'Italic':()}
def bare(f):
    for t in('fpgm','prep','cvt ','hdmx','VDMX','LTSH','TTFA'):
        if t in f:del f[t]
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if hasattr(g,'program'):
            if g.isComposite():del g.program
            else:g.program=ttProgram.Program();g.program.fromBytecode(b'')
def simple(f,n):return not f['glyf'][n].isComposite() and f['glyf'][n].numberOfContours>0
def targets(f,native):
    own=set(native.getGlyphOrder());inv={};out=[]
    for c,n in f.getBestCmap().items():inv.setdefault(n,[]).append(c)
    for n in f.getGlyphOrder():
        if n in own or not simple(f,n):continue
        c=inv.get(n) or inv.get(n.split('.')[0]) or []
        if '_' in n or any(a<=x<=b for x in c for a,b in LET):out.append(n)
    return out
def control(f,K):
    r=[]
    for n,x,y,w in EDGE[K]:
        co,_,fl=f['glyf'][n].getCoordinates(f['glyf']);i=[i for i,p in enumerate(co) if tuple(p)==(x,y) and fl[i]&1];assert len(i)==1;r.append(f'{n} right {i[0]} (-{w},{w})')
    return '\n'.join(r)+'\n' if r else ''
def programs(raw,native_path,K):
    f=TTFont(io.BytesIO(raw));native=TTFont(native_path);L=targets(f,native);lines=control(f,K);bare(f);ncm=native.getBestCmap();free=[c for c in POOL if c not in ncm];assert len(free)>=len(L)
    t=CmapSubtable.newSubtable(4);t.platformID,t.platEncID,t.language=3,1,0;t.cmap={**ncm,**{free[i]:n for i,n in enumerate(L)}};f['cmap'].tables=[t]
    for x in('GSUB','GPOS','GDEF'):
        if x in native:f[x]=native[x]
        elif x in f:del f[x]
    with tempfile.TemporaryDirectory() as d:
        a,b=Path(d)/'a.ttf',Path(d)/'b.ttf';f.save(a);ttfautohint(in_file=str(a),out_file=str(b),no_info=True,**({'control_buffer':lines.encode()} if lines else {}));h=TTFont(b);h['glyf'].glyphs
        same={t.strip():h.getTableData(t)==native.getTableData(t) for t in('fpgm','prep','cvt ')};code={n:h['glyf'][n].program.getBytecode() for n in L};own=[n for n in native.getGlyphOrder() if simple(native,n) and h['glyf'][n].program.getBytecode()!=native['glyf'][n].program.getBytecode()]
    return code,same,own,{t:getattr(h['maxp'],t) for t in('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements')}
