import array,copy,io,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=Path(os.environ.get('VERY_PERI_REPO') or HERE.parents[2]);os.environ['VERY_PERI_REPO']=str(REPO);sys.path[:0]=[str(HERE),str(REPO/'tools')]
import numpy as np
from fontTools.otlLib.maxContextCalc import maxCtxFont
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot,ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphComponent,GlyphCoordinates
from fontTools.ttLib.tables.otBase import ValueRecord
from store27 import pairs,read,rings
import hint27
MASTERS=REPO/'data/release-1.126/masters';NATIVE=REPO/'reference/instrument-serif/fonts/ttf';PLACE={'Regular':{'base':(0,5),'own':6,'sides':7,'last':8},'Italic':{'base':(0,6),'own':7,'sides':None,'last':8}};GROUPS=8
def real(l):return [getattr(s,'ExtSubTable',s) for s in l.SubTable]
def outline(f,n,advance,R=None,parts=None):
    G=f['glyf'];o=list(f.getGlyphOrder());g=Glyph()
    if n not in o:o.append(n);f.setGlyphOrder(o);f['maxp'].numGlyphs=len(o)
    if R is not None:
        p=[q for r in R for q in r];g.numberOfContours=len(R);g.coordinates=GlyphCoordinates([(x,y) for x,y,_ in p]);g.flags=array.array('B',[c for _,_,c in p]);g.endPtsOfContours=[sum(map(len,R[:i+1]))-1 for i in range(len(R))];g.program=ttProgram.Program();g.program.fromBytecode(b'')
    else:
        g.numberOfContours=-1;g.components=[]
        for m,x,y,k in parts:c=GlyphComponent();c.glyphName,c.x,c.y,c.flags=m,x,y,k;g.components.append(c)
    G.glyphs[n]=g;G.glyphOrder=o;f['hmtx'].metrics[n]=(advance,0)
def settle(f,names):
    G=f['glyf'];H=f['hmtx'].metrics
    for _ in range(4):
        for n in names:G.glyphs[n].recalcBounds(G);H[n]=(H[n][0],G.glyphs[n].xMin)
def twin(f,l,n,first,second):
    for s in real(l):
        if s.Format==1:
            if first in s.Coverage.glyphs:s.PairSet.append(copy.deepcopy(s.PairSet[s.Coverage.glyphs.index(first)]));s.Coverage.glyphs.append(n);s.PairSetCount=len(s.PairSet)
            for p in s.PairSet:
                for r in list(p.PairValueRecord):
                    if r.SecondGlyph==second:q=copy.deepcopy(r);q.SecondGlyph=n;p.PairValueRecord.append(q)
                p.PairValueCount=len(p.PairValueRecord)
        else:
            if first in s.Coverage.glyphs:
                s.Coverage.glyphs.append(n)
                if first in s.ClassDef1.classDefs:s.ClassDef1.classDefs[n]=s.ClassDef1.classDefs[first]
            if second in s.ClassDef2.classDefs:s.ClassDef2.classDefs[n]=s.ClassDef2.classDefs[second]
def ordered(f):
    o={n:i for i,n in enumerate(f.getGlyphOrder())}
    for t in('GPOS','GSUB'):
        for l in f[t].table.LookupList.Lookup:
            for s in real(l):
                if t=='GPOS' and s.LookupType==2:
                    if s.Format==1:
                        z=sorted(zip(s.Coverage.glyphs,s.PairSet),key=lambda q:o[q[0]]);s.Coverage.glyphs=[a for a,_ in z];s.PairSet=[b for _,b in z]
                        for p in s.PairSet:p.PairValueRecord.sort(key=lambda r:o[r.SecondGlyph])
                    else:s.Coverage.glyphs.sort(key=o.get)
                elif t=='GPOS' and s.LookupType==4:z=sorted(zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord),key=lambda q:o[q[0]]);s.BaseCoverage.glyphs=[a for a,_ in z];s.BaseArray.BaseRecord=[b for _,b in z];s.BaseArray.BaseCount=len(z)
def value(v):x=ValueRecord();x.XAdvance=int(v);return x
def listed(P,o,flag):
    ix={n:i for i,n in enumerate(o)};l=ot.Lookup();l.LookupType,l.LookupFlag=2,flag;s=ot.PairPos();s.Format,s.ValueFormat1,s.ValueFormat2=1,4,0;s.Coverage=ot.Coverage();s.Coverage.glyphs=sorted({a for a,_ in P},key=ix.get);s.PairSet=[]
    for a in s.Coverage.glyphs:
        q=ot.PairSet();q.PairValueRecord=[]
        for b in sorted((b for x,b in P if x==a),key=ix.get):r=ot.PairValueRecord();r.SecondGlyph,r.Value1,r.Value2=b,value(P[a,b]),None;q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord);s.PairSet.append(q)
    s.PairSetCount=len(s.PairSet);l.SubTable=[s];l.SubTableCount=1;return l
def ranked(M,o):
    cols=np.nonzero(M.any(0))[0];U,a=np.unique(M[:,cols],axis=0,return_inverse=True);V,b=np.unique(U.T,axis=0,return_inverse=True);a,b=np.ravel(a),np.ravel(b);turn=np.argsort(-np.bincount(a),kind='stable');rank=np.empty(len(turn),int);rank[turn]=np.arange(len(turn));return cols,V[:,turn],rank[a],b
def classed(A,o,flag,groups):
    l=ot.Lookup();l.LookupType,l.LookupFlag,l.SubTable=2,flag,[]
    for rows in groups:
        cols,V,a,b=ranked(A[rows],o);s=ot.PairPos();s.Format,s.ValueFormat1,s.ValueFormat2=2,4,0;s.Coverage=ot.Coverage();s.Coverage.glyphs=[o[r] for r in rows];s.ClassDef1,s.ClassDef2=ot.ClassDef(),ot.ClassDef();s.ClassDef1.classDefs={o[r]:int(k) for r,k in zip(rows,a) if k};s.ClassDef2.classDefs={o[c]:int(k)+1 for c,k in zip(cols,b)};s.Class1Record=[]
        for i in range(V.shape[1]):
            r=ot.Class1Record();r.Class2Record=[]
            for v in[0,*V[:,i]]:c=ot.Class2Record();c.Value1,c.Value2=value(v),None;r.Class2Record.append(c)
            s.Class1Record.append(r)
        s.Class1Count,s.Class2Count=len(s.Class1Record),len(V)+1;l.SubTable.append(s)
    l.SubTableCount=len(l.SubTable);return l
def groups(A,k):
    rows=np.nonzero(A.any(1))[0]
    if len(rows)<=k:return [rows]
    Z=(A[rows]!=0).astype(np.int64);C=Z[[i*len(rows)//k for i in range(k)]].astype(float)
    for _ in range(40):
        d=(Z**2).sum(1)[:,None]-2*Z@C.T+(C**2).sum(1)[None];a=np.round(d,6).argmin(1);C=np.array([Z[a==j].mean(0) if (a==j).any() else C[j] for j in range(k)])
    return [rows[a==j] for j in range(k) if (a==j).any()]
def matrix(P,o):
    ix={n:i for i,n in enumerate(o)};A=np.zeros((len(o),len(o)),np.int32)
    for (a,b),v in P.items():A[ix[a],ix[b]]=v
    return A
def coverage(names,o):c=ot.Coverage();c.glyphs=sorted(names,key=o.get);return c
def rule(d,o):
    l=ot.Lookup();l.LookupFlag=d['flag'];l.SubTable=[]
    if 'swap' in d:l.LookupType=1;s=ot.SingleSubst();s.mapping=dict(d['swap']);l.SubTable=[s]
    else:
        l.LookupType=6
        for before,at,after,do in d['chain']:
            s=ot.ChainContextSubst();s.Format=3;s.BacktrackCoverage=[coverage(x.split(' '),o) for x in before];s.InputCoverage=[coverage(x.split(' '),o) for x in at];s.LookAheadCoverage=[coverage(x.split(' '),o) for x in after];s.SubstLookupRecord=[]
            for i,k in do:r=ot.SubstLookupRecord();r.SequenceIndex,r.LookupListIndex=i,k;s.SubstLookupRecord.append(r)
            s.BacktrackGlyphCount,s.InputGlyphCount,s.LookAheadGlyphCount,s.SubstCount=len(before),len(at),len(after),len(do);l.SubTable.append(s)
    l.SubTableCount=len(l.SubTable);return l
def features(f,Z):
    g=f['GSUB'].table;o={n:i for i,n in enumerate(f.getGlyphOrder())};L=g.LookupList.Lookup
    for i,d in sorted((int(i),d) for i,d in Z['lookups'].items()):
        assert i<=len(L)
        if i==len(L):L.append(rule(d,o))
        else:L[i]=rule(d,o)
    g.LookupList.LookupCount=len(L);F=g.FeatureList.FeatureRecord
    for tag,want in Z['features'].items():
        hit=[r for r in F if r.FeatureTag==tag];assert hit
        for r in hit:r.Feature.LookupListIndex=list(want);r.Feature.LookupCount=len(want)
    for d in Z['extra']:
        was=[i for i,r in enumerate(F) if r.FeatureTag==d['tag']];spot=was[-1]+1;r=ot.FeatureRecord();r.FeatureTag=d['tag'];r.Feature=ot.Feature();r.Feature.FeatureParams=None;r.Feature.LookupListIndex=list(d['lookups']);r.Feature.LookupCount=len(d['lookups']);F.insert(spot,r)
        for s in g.ScriptList.ScriptRecord:
            for t,q in[('dflt',s.Script.DefaultLangSys)]+[(x.LangSysTag.strip(),x.LangSys) for x in s.Script.LangSysRecord]:
                if q:q.FeatureIndex=sorted(spot if i in was and [s.ScriptTag,t] in d['systems'] else i+(i>=spot) for i in q.FeatureIndex)
    g.FeatureList.FeatureCount=len(F)
def labels(f,Z):
    for r in f['GSUB'].table.FeatureList.FeatureRecord:
        if r.FeatureTag in Z:f['name'].setName(Z[r.FeatureTag],r.Feature.FeatureParams.UINameID,3,1,0x419)
    f['name'].names.sort()
def anchor(q):
    if q is None:return None
    a=ot.Anchor();a.Format,a.XCoordinate,a.YCoordinate=1,*q;return a
def marks(f,Z):
    L=f['GPOS'].table.LookupList.Lookup
    for i,rows in Z.items():
        s,=real(L[int(i)])
        for n,row in rows.items():
            r=ot.BaseRecord();r.BaseAnchor=[anchor(q) for q in row]
            if n in s.BaseCoverage.glyphs:s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index(n)]=r
            else:s.BaseCoverage.glyphs.append(n);s.BaseArray.BaseRecord.append(r)
        s.BaseArray.BaseCount=len(s.BaseArray.BaseRecord)
def sides(Z,f):
    kinds=f['GDEF'].table.GlyphClassDef.classDefs;o=f.getGlyphOrder();ink=[i for i,n in enumerate(o) if kinds.get(n)!=3 and n!='.notdef'];right,left=(np.array([Z.get(o[i],(0,0))[k] for i in ink]) for k in(1,0));A=np.zeros((len(o),len(o)),np.int32);A[np.ix_(ink,ink)]=-(right[:,None]+left[None]);return A
def make(K,glyphs,rules,spacing,out=None,last=True):
    f=TTFont(MASTERS/f'{K}.ttf');f.recalcTimestamp=False;f.ensureDecompiled();old=set(f.getGlyphOrder());P=PLACE[K];drawn=set();done=[]
    for n,d in glyphs['shapes'].items():
        if 'by' in d:c,e,t=f['glyf'][n].getCoordinates(f['glyf']);p=[(x+d['by'],y,k&1) for (x,y),k in zip(c,t)];s=[0,*[i+1 for i in e]];outline(f,n,d['advance'],[p[a:b] for a,b in zip(s,s[1:])]);drawn.add(n)
        elif 'rings' in d:outline(f,n,d['advance'],rings(d['rings']));drawn|={n} if d['rings'] else set()
        else:outline(f,n,d['advance'],None,d['parts'])
        done.append(n)
    settle(f,done)
    for n,u in glyphs['codes'].items():
        for c in u:
            for t in f['cmap'].tables:
                if t.isUnicode():t.cmap[int(c,16)]=n
    kinds=f['GDEF'].table.GlyphClassDef.classDefs
    for n in f.getGlyphOrder():
        if n not in old:kinds[n]=glyphs['kinds'].get(n,1)
    g=f['GPOS'].table;L=g.LookupList.Lookup;flag=L[P['base'][0]].LookupFlag
    for n,(a,b) in spacing['twins'].items():
        for i in P['base']:twin(f,L[i],n,a,b)
    marks(f,spacing['anchors']);o=f.getGlyphOrder();L[P['own']]=listed(pairs(spacing['cyrillic']),o,flag)
    if P['sides']:
        A=sides(spacing['sides'],f);assert len(L)==P['sides']+1;L[P['sides']]=classed(A,o,flag,[np.nonzero(A.any(1))[0]]);L.append(None);g.LookupList.LookupCount=len(L)
        for r in g.FeatureList.FeatureRecord:
            if r.FeatureTag=='kern':assert r.Feature.LookupListIndex[-1]==P['sides'];r.Feature.LookupListIndex.append(P['last']);r.Feature.LookupCount+=1
    if last:A=matrix(pairs(spacing['pairs']),o);L[P['last']]=classed(A,o,flag,groups(A,GROUPS))
    else:L[P['last']]=listed({(o[0],o[0]):0},o,flag)
    features(f,rules);labels(f,read(HERE/'labels27.json')[K]);ordered(f)
    for t in('hdmx','VDMX','LTSH'):
        if t in f:del f[t]
    f['OS/2'].recalcAvgCharWidth(f);f['OS/2'].recalcUnicodeRanges(f);f['OS/2'].usMaxContext=maxCtxFont(f)
    if out:hint27.hint(f,NATIVE/f'InstrumentSerif-{K}.ttf',K,drawn);f.save(out)
    return f
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);Z=[read(HERE/f'{n}27.json') for n in('glyphs','rules','spacing')]
    for K in sys.argv[2:] or ['Regular','Italic']:f=make(K,*[z[K] for z in Z],out/f'{K}.ttf');print(K,'знаков',len(f.getGlyphOrder()),'символов',len(f.getBestCmap()))
