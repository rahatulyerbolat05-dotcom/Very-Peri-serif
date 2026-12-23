import sys
sys.path.insert(0,'/home/user/type-design-cyrillic/scripts')
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.otlLib import builder
from cyr_geometry import FlattenPen,winding_union
from shapely.affinity import translate
from stroke import zhe,em,tidy
from assemble import append
U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';C=U+U.lower()+'.,:;!?-–—«»()“”„…'
def gaps(path,feats=None):
    f=TTFont(path);gs=f.getGlyphSet();h=hb.Font(hb.Face(hb.Blob.from_file_path(path)));S={};o=f.getGlyphOrder();r={}
    def shp(n):
        if n not in S:
            q=FlattenPen(gs,6);gs[n].draw(q);S[n]=winding_union(q.contours,1)
        return S[n]
    for w in sorted({a+b for a in C for b in'жм'}|{a+b for a in'жм' for b in C}):
        b=hb.Buffer();b.add_str(w);b.guess_segment_properties();hb.shape(h,b,feats or {});i,p=b.glyph_infos,b.glyph_positions
        if len(i)!=2:continue
        A,B=shp(o[i[0].codepoint]),translate(shp(o[i[1].codepoint]),p[0].x_advance+p[1].x_offset,0);r[w]=(A.distance(B),o[i[0].codepoint],o[i[1].codepoint],A,B)
    return r
def bump(f):
    for r in f['name'].names:
        s=r.toUnicode()
        if '1124' in s or '1.124' in s:r.string=s.replace('1124','1125').replace('1.124','1.125')
    f['head'].fontRevision=1.125
if __name__=='__main__':
    f=TTFont('VeryPeriSerifT1124-Regular.ttf');bump(f);f.save('VeryPeriSerifT1125-Regular.ttf')
    f=TTFont('VeryPeriSerifT1124-Italic.ttf');zhe(f,True);em(f,True);tidy(f);bump(f);out='VeryPeriSerifT1125-Italic.ttf';f.save(out)
    old=gaps('VeryPeriSerifT1124-Italic.ttf');new=gaps(out);P={}
    for w,(d,a,b,A,B) in new.items():
        need=min(17,old[w][0])
        if d<need-.5:
            v=1
            while A.distance(translate(B,v,0))<need and v<40:v+=1
            P[a,b]=max(v,P.get((a,b),0));print(w,round(old[w][0],1),round(d,1),'+',v)
    append(f,{k:(builder.buildValue({'XAdvance':v}),None) for k,v in P.items()});f.save(out)
    end=gaps(out);print('min',sorted((round(v[0],1),k) for k,v in end.items())[:8],'worse',[(k,round(old[k][0],1),round(v[0],1)) for k,v in end.items() if v[0]<min(16,old[k][0]-1)])
