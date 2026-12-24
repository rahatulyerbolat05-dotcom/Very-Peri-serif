import array,copy,json,sys
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import otTables as ot,ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from hint24 import programs
from plan24 import *
MASTERS=REPO/'data/release-1.123/masters'
NATIVE=REPO/'reference/instrument-serif/fonts/ttf'
def real(l):return [getattr(s,'ExtSubTable',s) for s in l.SubTable]
def matrix(l,ix,size):
    A=np.zeros((size,size),np.int32)
    for s in real(l):
        assert s.LookupType==2 and s.Format==1
        for a,p in zip(s.Coverage.glyphs,s.PairSet):
            for r in p.PairValueRecord:A[ix[a],ix[r.SecondGlyph]]=r.Value1.XAdvance
    return A
def lookup(X,o,flag):
    l=ot.Lookup();l.LookupType=2;l.LookupFlag=flag;s=ot.PairPos();s.Format=1;s.ValueFormat1=4;s.ValueFormat2=0
    s.Coverage=ot.Coverage();rows=[i for i in range(len(o)) if X[i].any()];s.Coverage.glyphs=[o[i] for i in rows];s.PairSet=[]
    for i in rows:
        q=ot.PairSet();q.PairValueRecord=[]
        for j in np.nonzero(X[i])[0]:
            r=ot.PairValueRecord();r.SecondGlyph=o[j];v=ot.ValueRecord();v.XAdvance=int(X[i,j]);r.Value1=v;q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord);s.PairSet.append(q)
    s.PairSetCount=len(s.PairSet);l.SubTable=[s];l.SubTableCount=1;return l
def kern(f,P):
    o=f.getGlyphOrder();ix={n:i for i,n in enumerate(o)};g=f['GPOS'].table;L=g.LookupList.Lookup;ks={tuple(r.Feature.LookupListIndex) for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'};last={k[-1] for k in ks};assert last=={len(L)-1}
    i=len(L)-1;M=matrix(L[i],ix,len(o))
    for (a,b),k in P.items():M[ix[a],ix[b]]+=k
    L[i]=lookup(M,o,L[i].LookupFlag)
def twin(f,a,b):
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in real(l):
            if s.LookupType==2 and s.Format==1:
                if a in s.Coverage.glyphs:s.PairSet.append(copy.deepcopy(s.PairSet[s.Coverage.glyphs.index(a)]));s.Coverage.glyphs.append(b);s.PairSetCount=len(s.PairSet)
                for p in s.PairSet:
                    for r in list(p.PairValueRecord):
                        if r.SecondGlyph==a:q=copy.deepcopy(r);q.SecondGlyph=b;p.PairValueRecord.append(q);p.PairValueCount=len(p.PairValueRecord)
            elif s.LookupType==2:
                if a in s.Coverage.glyphs:
                    s.Coverage.glyphs.append(b)
                    if a in s.ClassDef1.classDefs:s.ClassDef1.classDefs[b]=s.ClassDef1.classDefs[a]
                if a in s.ClassDef2.classDefs:s.ClassDef2.classDefs[b]=s.ClassDef2.classDefs[a]
            elif s.LookupType==4 and a in s.BaseCoverage.glyphs:s.BaseArray.BaseRecord.append(copy.deepcopy(s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index(a)]));s.BaseCoverage.glyphs.append(b);s.BaseArray.BaseCount=len(s.BaseArray.BaseRecord)
    c=f['GDEF'].table.GlyphClassDef.classDefs
    if a in c:c[b]=c[a]
def anchors(f):
    seen={}
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in real(l):
            if s.LookupType==4:
                for n,r in zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord):
                    if n in SHIFT:
                        for a in r.BaseAnchor:
                            if a is not None and id(a) not in seen:a.XCoordinate+=SHIFT[n];seen[id(a)]=a
    return len(seen)
def substitutions(f):
    o=f.getGlyphOrder();g=f['GSUB'].table;L=g.LookupList.Lookup;rule=[r.Feature.LookupListIndex for r in g.FeatureList.FeatureRecord if r.FeatureTag=='ss11'];assert len(rule)==1 and len(rule[0])==1
    t=real(L[rule[0][0]]);assert len(t)==1 and t[0].LookupType==1 and not set(FLAT)&set(t[0].mapping);t[0].mapping.update(FLAT);n=0
    for l in L:
        for s in real(l):
            if s.LookupType==6 and s.Format==3:
                for c in s.BacktrackCoverage+s.InputCoverage+s.LookAheadCoverage:
                    new=[FLAT[x] for x in c.glyphs if x in FLAT]
                    if new:c.glyphs=sorted(set(c.glyphs)|set(new),key=o.index);n+=1
    return n
def rings_of(g,gl):
    c,e,fl=g.getCoordinates(gl);o=[];s=0
    for k in e:o.append([(x,y,q&1) for (x,y),q in zip(c[s:k+1],fl[s:k+1])]);s=k+1
    return o
def redraw(f):
    gl=f['glyf'];hm=f['hmtx']
    for n in [*PATCH]:
        g=gl[n];R=reshape(rings_of(g,gl),n);p=[q for r in R for q in r];g.coordinates=GlyphCoordinates([(x,y) for x,y,_ in p]);g.flags=array.array('B',[on for _,_,on in p]);g.endPtsOfContours=[sum(map(len,R[:i+1]))-1 for i in range(len(R))];g.numberOfContours=len(R);g.recalcBounds(gl);hm[n]=(hm[n][0]+SHIFT.get(n,0),g.xMin)
    g=gl['uni0453'];assert [c.glyphName for c in g.components]==['uni0433','acutecomb'];g.components[1].x+=SHIFT['uni0453'];g.recalcBounds(gl);hm['uni0453']=(hm['uni0453'][0]+SHIFT['uni0453'],g.xMin)
def flat(f):
    gl=f['glyf'];hm=f['hmtx'];o=list(f.getGlyphOrder())
    for a,b in FLAT.items():
        g=copy.deepcopy(gl[a])
        if g.isComposite():
            for q in g.components:q.glyphName=FLAT.get(q.glyphName,q.glyphName)
        o.append(b);f.setGlyphOrder(o);gl.glyphs[b]=g;gl.glyphOrder=o;hm[b]=hm[a]
    f['maxp'].numGlyphs=len(o)
    for a,b in FLAT.items():twin(f,a,b)
def hint(f,K):
    s=io.BytesIO();f.save(s);code,_,own,top=programs(s.getvalue(),NATIVE/f'InstrumentSerif-{K}.ttf',K);assert not own;done=[]
    for n,c in code.items():
        p=f['glyf'][n].program
        if n in PATCH:p.fromBytecode(c);done.append(n)
        else:assert p.getBytecode()==c,n
    assert set(done)==set(PATCH)
    for t,v in top.items():setattr(f['maxp'],t,max(v,getattr(f['maxp'],t)))
    f['maxp'].maxSizeOfInstructions=max(f['maxp'].maxSizeOfInstructions,*(len(f['glyf'][n].program.getBytecode()) for n in done))
def make(out):
    raw=(MASTERS/'Regular.ttf').read_bytes();f=TTFont(io.BytesIO(raw));f.recalcTimestamp=False;f['GSUB'].table;f['GPOS'].table;f['GDEF'].table;w=W(raw)
    flat(f);redraw(f);moved=anchors(f);sets=substitutions(f);s=io.BytesIO();f.save(s);v=W(s.getvalue());P=plan(w,{n:v.shp(n) for n in GHES});kern(f,P);hint(f,'Regular');f.save(out)
    return P,moved,sets
if __name__=='__main__':
    target=Path(sys.argv[1] if len(sys.argv)>1 else '.');target.mkdir(parents=True,exist_ok=True);P,a,s=make(target/'Regular.ttf');(target/'Italic.ttf').write_bytes((MASTERS/'Italic.ttf').read_bytes())
    print('пар',len(P),'якорей сдвинуто',a,'наборов соседей дополнено',s,'размер',(target/'Regular.ttf').stat().st_size)
