import sys,os,array
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from ttfautohint import ttfautohint
def strip(f):
    for t in('fpgm','prep','cvt ','hdmx','VDMX','LTSH','TTFA'):
        if t in f:del f[t]
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if hasattr(g,'program'):
            if g.isComposite():del g.program
            else:g.program=ttProgram.Program();g.program.fromBytecode(b'')
PT={'Regular':[('uni043B','right',246,516,24),('uni0459','right',246,516,24),('six','right',342,729,14),('nine','left',90,-8,14),('uni2076','right',208,725,10),('uni2079','left',60,287,10),('V','left',229,-10,10),('W','left',432,-10,10),('W','left',228,-10,10)],
'Italic':[('six','right',450,730,14),('nine','left',13,-8,14),('uni2076','right',315,725,10),('uni2079','left',56,287,10),('V','left',168,-10,10),('W','left',372,-10,10),('W','left',168,-10,10)]}
def control(f,K):
    r=[]
    for n,d,x,y,w in PT[K]:
        co,e,fl=f['glyf'][n].getCoordinates(f['glyf']);i=[i for i,p in enumerate(co) if tuple(p)==(x,y) and fl[i]&1];assert len(i)==1,(n,x,y,i);r.append(f'{n} {d} {i[0]} (-{w},{w})')
    return '\n'.join(r)+'\n'
def hint(src,dst,**k):
    f=TTFont(src);strip(f);a,b=dst+'.a.ttf',dst+'.b.ttf';f.save(a);ttfautohint(in_file=a,out_file=b,no_info=True,**k)
    f=TTFont(src);strip(f);h=TTFont(b);o=f.getGlyphOrder();q=h.getGlyphOrder();extra=[n for n in q if n not in o];bad=[]
    assert q[:len(o)]==o,(len(o),len(q))
    for n in o:
        x,y=f['glyf'][n],h['glyf'][n]
        if x.isComposite()!=y.isComposite():bad.append(n);continue
        if x.isComposite():
            if [(c.glyphName,c.x,c.y) for c in x.components]!=[(c.glyphName,c.x,c.y) for c in y.components]:bad.append(n)
            if hasattr(y,'program'):x.program=y.program
        elif x.numberOfContours:
            if list(x.coordinates)!=list(y.coordinates) or list(x.endPtsOfContours)!=list(y.endPtsOfContours) or [v&1 for v in x.flags]!=[v&1 for v in y.flags]:bad.append(n)
            x.program=y.program
    assert not bad,bad[:10];assert f['hmtx'].metrics=={n:v for n,v in h['hmtx'].metrics.items() if n in o}
    for t in('fpgm','prep','cvt ','gasp'):f[t]=h[t]
    for a_ in('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions'):setattr(f['maxp'],a_,getattr(h['maxp'],a_))
    f['head'].flags|=8;f.save(dst);os.remove(a);os.remove(b)
    f=TTFont(dst);w=sum(1 for n in f.getGlyphOrder() if hasattr(f['glyf'][n],'program') and f['glyf'][n].program.getBytecode());no=[n for n in f.getGlyphOrder() if not f['glyf'][n].isComposite() and f['glyf'][n].numberOfContours and not f['glyf'][n].program.getBytecode()]
    print(os.path.basename(dst),'с инструкциями',w,'простых без инструкций',len(no),' '.join(no[:40]),'лишние',extra,'размер',os.path.getsize(dst),'flags',f['head'].flags);return f
if __name__=='__main__':
    K=sys.argv[1];hint(f'k-{K}.ttf',f'h-{K}.ttf',control_buffer=control(TTFont(f'k-{K}.ttf'),K).encode())
