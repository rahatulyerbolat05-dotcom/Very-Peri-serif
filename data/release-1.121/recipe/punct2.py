import sys
sys.path.insert(0,'trial-12')
from collide import Pairs
from fontTools.ttLib import TTFont
from shapely.affinity import translate
DOTS=('comma','period','ellipsis');COL=('colon','semicolon');EX=('exclam','question');HY=('hyphen','endash','emdash')
U=lambda t:['uni%04X'%ord(c) for c in t]
class Kern:
    def __init__(s,f):
        s.f=f;t=f['GPOS'].table;s.L=[]
        ix=set()
        for r in t.FeatureList.FeatureRecord:
            if r.FeatureTag=='kern':ix|=set(r.Feature.LookupListIndex)
        for i in sorted(ix):
            q=[]
            for st in t.LookupList.Lookup[i].SubTable:
                if st.LookupType==9:st=st.ExtSubTable
                if st.LookupType!=2:continue
                q.append((st,{g:k for k,g in enumerate(st.Coverage.glyphs)}))
            s.L.append((i,q))
    def val(s,a,b,only=None):
        v=0
        for i,q in s.L:
            if only and i not in only:continue
            for st,cov in q:
                if a not in cov:continue
                if st.Format==1:
                    hit=[r for r in st.PairSet[cov[a]].PairValueRecord if r.SecondGlyph==b]
                    if not hit:continue
                    v+=getattr(hit[0].Value1,'XAdvance',0) or 0;break
                c1=st.ClassDef1.classDefs.get(a,0);c2=st.ClassDef2.classDefs.get(b,0);w=st.Class1Record[c1].Class2Record[c2].Value1
                v+=(getattr(w,'XAdvance',0) or 0) if w else 0;break
        return v
LOWQ=('quotedblbase','quotesinglbase');GR=('guillemotright','guilsinglright')
REF={
 'Regular':{'after':[('тчяықћђ',DOTS+COL+EX,'н'),('ьъ',DOTS,'о'),('в',DOTS+COL,'р'),('ЦЩҢ',DOTS+COL,'Ш'),('ГҒ',DOTS,'F'),('э',HY,'о'),('Э',HY,'О')],
  'before':[('З',HY,'Е')]},
 'Italic':{'after':[('д',DOTS,112),('д',COL,'g'),('д',GR,'g'),('д',EX,'q'),('д',('parenright',),'d'),('в',DOTS,'р'),('э',HY,'о'),('ж',HY,'x'),('з',HY,'s'),('цщң',HY,'и'),('Э',HY,'О'),('Я',HY,'Н')],
  'before':[('ұү',HY,'у'),('ұү',LOWQ,'у'),('ъ',HY,150),('м',HY,125),('З',HY,'Е')]}}
FLOOR={'Regular':{'before':0,'after':-24},'Italic':{'before':0,'after':-34}}
def run_punct(path,K,ref=None,least=4,log=None):
    from fixpairs import SRCS
    P=Pairs(path);f=P.f;k=Kern(f);cm=f.getBestCmap();G=f.getGlyphOrder();S=set(G);H=f['hmtx'];res={}
    vari=lambda n:[n]+[m for m in G if m.startswith(n+'.')]
    def gap(a,b):return P.shp(a).distance(translate(P.shp(b),H[a][0]+k.val(a,b),0))
    def solve(a,b,t):
        A,B=P.shp(a),P.shp(b);x=H[a][0]+k.val(a,b);v=0
        while v>-160 and A.distance(translate(B,x+v-1,0))>=t:v-=1
        return v
    for side in('after','before'):
        for L,marks,r in (ref or REF[K])[side]:
            for c in L:
                same=[c]+[x for x,(l,q) in SRCS.items() if (q if side=='after' else l)==c and x!=c and ord(x) in cm]
                for x in same:
                    for g in vari(cm[ord(x)]):
                        for m in marks:
                            for mm in ([m] if x.islower() else vari(m)):
                                a,b=(g,mm) if side=='after' else (mm,g)
                                if isinstance(r,str):t=gap(cm[ord(r)],mm) if side=='after' else gap(mm,cm[ord(r)])
                                else:t=r
                                d=gap(a,b)
                                if d<=t+least:continue
                                v=solve(a,b,t)
                                if m in HY:v=min(0,max(v,FLOOR[K][side]-k.val(a,b)))
                                if v<=-least:
                                    res[a,b]=v
                                    if log is not None:log.append((x,g,mm,round(d),round(t),v))
    return res
if __name__=='__main__':
    for K in('Regular','Italic'):
        log=[];r=run_punct(f'h-{K}.ttf',K,log=log);print(K,len(r));d={}
        for x,g,m,a,t,v in log:d.setdefault((x,g),[]).append(f'{m}:{a}>{t}({v})')
        for q,z in d.items():print(' ',q[0],q[1],' '.join(z))
