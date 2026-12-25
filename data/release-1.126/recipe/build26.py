import array,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=Path(os.environ.get('VERY_PERI_REPO') or HERE.parents[2]);os.environ['VERY_PERI_REPO']=str(REPO)
sys.path[1:1]=[str(REPO/'data/release-1.125/recipe'),str(REPO/'data/release-1.124/recipe'),str(REPO/'tools')]
from fontTools.ttLib import TTFont
from fontTools.ttLib.reorderGlyphs import reorderGlyphs
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from build24 import real
from build25 import hint,kern
from store import load
MASTERS=REPO/'data/release-1.125/masters'
TE,LEGS=('uni0442','uni0442.ss08')
SIDE,ADVANCE,LABEL=18,326,'Three-legged Cyrillic te'
ANCHORS={'uni0414':(-40,-40,-30,-60),'uni04D8':(-22,-22,-22,-45),'uni018F':(-22,-22,-22,-45),'uni042A':(-15,-15,-30,-30)}
FOLLOW={'uni04D8':'uni018F'}
def swap(f,a,b):
    f.ensureDecompiled();g=f['glyf'].glyphs;h=f['hmtx'].metrics;g[a],g[b]=g[b],g[a];h[a],h[b]=h[b],h[a];other={a:b,b:a};seen=set()
    def rename(v):
        if isinstance(v,str):return other.get(v,v)
        if isinstance(v,(int,float,bool,type(None))) or id(v) in seen:return v
        seen.add(id(v))
        if isinstance(v,list):v[:]=[rename(x) for x in v]
        elif isinstance(v,dict):q={other.get(k,k):rename(x) for k,x in v.items()};v.clear();v.update(q)
        elif isinstance(v,tuple):return tuple(rename(x) for x in v)
        elif hasattr(v,'__dict__'):
            for k,x in list(vars(v).items()):setattr(v,k,rename(x))
        return v
    rename(f['GPOS'].table);reorderGlyphs(f,list(f.getGlyphOrder()))
def bases(f,name):
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in real(l):
            if s.LookupType==4 and name in s.BaseCoverage.glyphs:yield s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index(name)].BaseAnchor
def shift(f,name,by):
    n=0
    for row in bases(f,name):
        for a,d in zip(row,by):
            if a:a.XCoordinate+=d;n+=1
    return n
def draw(f,name,advance,rings):
    p=[q for r in rings for q in r];g=f['glyf'][name];g.coordinates=GlyphCoordinates([(x,y) for x,y,_ in p]);g.flags=array.array('B',[o for _,_,o in p]);g.endPtsOfContours=[sum(map(len,rings[:i+1]))-1 for i in range(len(rings))];g.numberOfContours=len(rings);g.recalcBounds(f['glyf']);f['hmtx'][name]=(advance,g.xMin)
def follow(f,name,base):
    g=f['glyf'][name];assert g.isComposite() and [(c.glyphName,c.x,c.y) for c in g.components]==[(base,0,0)];g.recalcBounds(f['glyf']);f['hmtx'][name]=f['hmtx'][base]
def features(f):
    g=f['GSUB'].table;L=g.LookupList.Lookup;F=g.FeatureList.FeatureRecord;at=lambda t:{i for r in F if r.FeatureTag==t for i in r.Feature.LookupListIndex}
    (upright,),(legs,)=at('ss11'),at('ss08');m=real(L[upright])[0].mapping;assert m.pop(TE)==LEGS and LEGS not in m and real(L[legs])[0].mapping=={TE:LEGS};m[LEGS]=TE
    q=ot.Lookup();q.LookupType,q.LookupFlag=1,L[legs].LookupFlag;t=ot.SingleSubst();t.mapping={TE:LEGS};q.SubTable=[t];q.SubTableCount=1;L.append(q);g.LookupList.LookupCount=len(L)
    for r in F:
        if r.FeatureTag=='ss08':r.Feature.LookupListIndex=[len(L)-1]
    label=[r.Feature.FeatureParams.UINameID for r in F if r.FeatureTag=='ss08'];assert len(label)==1
    for r in f['name'].names:
        if r.nameID==label[0]:r.string=LABEL
    spot=max(i for i,r in enumerate(F) if r.FeatureTag=='locl')+1;r=ot.FeatureRecord();r.FeatureTag='locl';r.Feature=ot.Feature();r.Feature.FeatureParams=None;r.Feature.LookupListIndex=[legs];r.Feature.LookupCount=1;F.insert(spot,r);g.FeatureList.FeatureCount=len(F)
    for s in g.ScriptList.ScriptRecord:
        for q in[s.Script.DefaultLangSys]+[x.LangSys for x in s.Script.LangSysRecord]:
            if q:q.FeatureIndex=[i+(i>=spot) for i in q.FeatureIndex]
    script=next(s.Script for s in g.ScriptList.ScriptRecord if s.ScriptTag=='cyrl');q=ot.LangSys();q.LookupOrder=None;q.ReqFeatureIndex=0xFFFF;q.FeatureIndex=sorted([*script.DefaultLangSys.FeatureIndex,spot]);q.FeatureCount=len(q.FeatureIndex);x=ot.LangSysRecord();x.LangSysTag='BGR ';x.LangSys=q
    script.LangSysRecord=sorted([*script.LangSysRecord,x],key=lambda v:v.LangSysTag);script.LangSysCount=len(script.LangSysRecord)
def make(K,Z,P,out):
    f=TTFont(MASTERS/f'{K}.ttf');f.recalcTimestamp=False;f['GSUB'].table;f['GPOS'].table;f['GDEF'].table;new=set(Z)
    if K=='Regular':
        swap(f,TE,LEGS);features(f);g=f['glyf'][TE];R=[];s=0;c,e,q=g.getCoordinates(f['glyf'])
        for k in e:R.append([(x+SIDE,y,o&1) for (x,y),o in zip(c[s:k+1],q[s:k+1])]);s=k+1
        draw(f,TE,ADVANCE,R);assert shift(f,TE,(SIDE,)*4);new|={TE,LEGS}
    for n,d in Z.items():
        draw(f,n,d['advance'],d['rings'])
        for m in(n,FOLLOW.get(n)):
            if m and m!=n:follow(f,m,n)
            if m:assert shift(f,m,ANCHORS[m])
    kern(f,P);hint(f,K,new);f['OS/2'].recalcAvgCharWidth(f);f.save(out)
if __name__=='__main__':
    Z=json.loads((HERE/'outlines26.json').read_text());sp=load(HERE/'spacing26.json') if (HERE/'spacing26.json').exists() else {}
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for K in sys.argv[2:] or ['Regular','Italic']:
        P=sp.get(K,({},{}))[1];make(K,Z[K],P,out/f'{K}.ttf');print(K,'контуров',len(Z[K]),'пар',len(P))
