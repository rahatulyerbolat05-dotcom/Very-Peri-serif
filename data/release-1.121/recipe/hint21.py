import os,sys
sys.path.insert(0,'trial-12')
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from ttfautohint import ttfautohint
from hint12 import strip
R='reference/instrument-serif/fonts/ttf/InstrumentSerif-%s.ttf'
LET=[(0x400,0x4ff),(0x18f,0x18f),(0x259,0x259),(0x20a0,0x20bf),(0x2116,0x2116),(0x2010,0x2015)]
EDGE={'Regular':(('uni043B',246,516,24),('uni0459',246,516,24)),'Italic':()}
def control(f,K):
    r=[]
    for n,x,y,w in EDGE[K]:
        co,e,fl=f['glyf'][n].getCoordinates(f['glyf']);i=[i for i,p in enumerate(co) if tuple(p)==(x,y) and fl[i]&1];assert len(i)==1,(n,i);r.append(f'{n} right {i[0]} (-{w},{w})')
    return '\n'.join(r)+'\n' if r else ''
def simple(f,n):return not f['glyf'][n].isComposite() and f['glyf'][n].numberOfContours>0
def targets(f,native):
    own=set(native.getGlyphOrder());cm=f.getBestCmap();inv={}
    for c,n in cm.items():inv.setdefault(n,[]).append(c)
    out=[]
    for n in f.getGlyphOrder():
        if n in own or not simple(f,n):continue
        c=inv.get(n) or inv.get(n.split('.')[0]) or []
        lig='_' in n
        if lig or any(a<=x<=b for x in c for a,b in LET):out.append(n)
    return out
def pseudo(k):
    pool=[c for a,b in((0x1e00,0x1eff),(0x2c60,0x2c7b),(0xa722,0xa76f),(0xa771,0xa787),(0x250,0x2af),(0x180,0x18e),(0x190,0x24f)) for c in range(a,b+1)]
    return pool[:k]
def run(src,dst,K,control=''):
    f=TTFont(src);native=TTFont(R%K);L=targets(f,native);own=set(native.getGlyphOrder());strip(f);ncm=native.getBestCmap()
    used=set(ncm);P=[c for c in pseudo(10**6) if c not in used];assert len(P)>=len(L),(len(P),len(L))
    m={**ncm,**{P[i]:n for i,n in enumerate(L)}};t=CmapSubtable.newSubtable(4);t.platformID,t.platEncID,t.language=3,1,0;t.cmap=m;f['cmap'].tables=[t]
    for x in('GSUB','GPOS','GDEF'):
        if x in native:f[x]=native[x]
        elif x in f:del f[x]
    a,b=f'hint/{K}-a.ttf',f'hint/{K}-b.ttf';f.save(a);ttfautohint(in_file=a,out_file=b,no_info=True,**({'control_buffer':control.encode()} if control else {}))
    h=TTFont(b);same={t:h.getTableData(t)==native.getTableData(t) for t in('fpgm','prep','cvt ','gasp')};bad=[g for g in native.getGlyphOrder() if h['glyf'][g].compile(h['glyf'])!=native['glyf'][g].compile(native['glyf'])]
    g=TTFont(src)
    for n in g.getGlyphOrder():
        x=g['glyf'][n]
        if n in own:g['glyf'][n]=native['glyf'][n];continue
        if x.isComposite():
            if hasattr(x,'program'):del x.program
        elif x.numberOfContours>0:
            x.program=ttProgram.Program();x.program.fromBytecode(h['glyf'][n].program.getBytecode() if n in L else b'')
    for t in('fpgm','prep','cvt ','gasp'):g[t]=native[t]
    for t in('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements'):setattr(g['maxp'],t,max(getattr(h['maxp'],t),getattr(native['maxp'],t)))
    g['maxp'].maxSizeOfInstructions=max([native['maxp'].maxSizeOfInstructions]+[len(g['glyf'][n].program.getBytecode()) for n in g.getGlyphOrder() if hasattr(g['glyf'][n],'program')])
    side=[]
    for n in g.getGlyphOrder():
        x=g['glyf'][n]
        if x.numberOfContours:
            x.recalcBounds(g['glyf'])
            if g['hmtx'][n][1]!=x.xMin:side.append((n,g['hmtx'][n][1],x.xMin));g['hmtx'][n]=(g['hmtx'][n][0],x.xMin)
    g['head'].flags=native['head'].flags;g.save(dst);print(K,'левое поле исправлено',side,'с подгонкой',len(L),'родные таблицы совпали',same,'родных глифов отличается',len(bad),bad[:6],{t:(getattr(native['maxp'],t),getattr(g['maxp'],t)) for t in('maxTwilightPoints','maxStorage','maxStackElements','maxSizeOfInstructions')},'без подгонки',[n for n in g.getGlyphOrder() if n not in own and simple(g,n) and n not in L])
if __name__=='__main__':
    K=sys.argv[1];run(f'x-{K}.ttf',f'n-{K}.ttf',K,control(TTFont(f'x-{K}.ttf'),K))
