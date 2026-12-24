import sys,itertools,json
sys.path.insert(0,'work/type-design-cyrillic/scripts')
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from cyr_geometry import FlattenPen,winding_union
from shapely.affinity import translate
class Pairs:
    def __init__(s,path,feats=None,script='cyrl',lang=None):
        s.f=TTFont(path);s.gs=s.f.getGlyphSet();s.h=hb.Font(hb.Face(hb.Blob.from_file_path(path)));s.o=s.f.getGlyphOrder();s.S={};s.fe=feats or {};s.sc=script;s.la=lang
    def shp(s,n):
        if n not in s.S:
            q=FlattenPen(s.gs,6);s.gs[n].draw(q);s.S[n]=winding_union(q.contours,1)
        return s.S[n]
    def lay(s,w):
        b=hb.Buffer();b.add_str(w);b.guess_segment_properties();b.script=s.sc
        if s.la:b.language=s.la
        hb.shape(s.h,b,s.fe);x=0;r=[]
        for i,p in zip(b.glyph_infos,b.glyph_positions):
            n=s.o[i.codepoint];r.append((n,translate(s.shp(n),x+p.x_offset,p.y_offset)));x+=p.x_advance
        return r,x
    def gap(s,w):
        r,x=s.lay(w)
        if len(r)!=2:return None
        return r[0][0],r[1][0],r[0][1].distance(r[1][1]),r[0][1].intersection(r[1][1]).area
UP='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';NU='ЂЃЄЅЇЈЉЊЋЌЎЏЀҐҖҘҜҠҤҪҲҶҸҔӀӐӔӖӜӞӢӤӦӮӰӲӴ';lo=lambda t:t.lower().replace('ӏ','ӏ')
PU='.,:;!?-–—«»()“”„…\'"’'
def allpairs():
    N=NU+lo(NU);A=UP+lo(UP)+N+PU+'0123456789'
    return sorted({a+b for a in N for b in A}|{a+b for a in A for b in N})
if __name__=='__main__':
    p=sys.argv[1];fe=json.loads(sys.argv[2]) if len(sys.argv)>2 else {};P=Pairs(p,fe,lang=sys.argv[3] if len(sys.argv)>3 else None);R=[]
    for w in allpairs():
        if w[0] in(lo(UP)+lo(NU)) and w[0]!='Ӏ' and w[1] in UP+NU:continue
        g=P.gap(w)
        if g and g[2]<8:R.append((w,round(g[2],1),round(g[3])))
    print(len(R),'пар ближе 8;','пересечений',sum(1 for r in R if r[2]>0));print(' '.join(f'{w}:{d}' + (f'({a})' if a else '') for w,d,a in sorted(R,key=lambda r:-r[2])[:260]))
