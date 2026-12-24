import sys,json
sys.path.insert(0,'tools')
import uharfbuzz as hb,pathops
from fontTools.ttLib import TTFont
from contour_contacts import Auditor
K,p=sys.argv[1:3];f=TTFont(p);A=Auditor(f);h=hb.Font(hb.Face(hb.Blob.from_file_path(p)));o=f.getGlyphOrder()
UP='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';old=set(TTFont(f'fonts/ttf/VeryPeriSerif-{K}.ttf').getBestCmap());cm=f.getBestCmap()
NEW=[chr(c) for c in cm if 0x400<=c<0x530 and c not in old];ALL=[c for c in map(chr,cm) if 0x400<=ord(c)<0x530]+list('0123456789.,:;!?«»„“”()[]–—-№')
up=lambda c:c.isupper() or c=='Ӏ'
bad=[];n=0
for a in ALL:
    for b in ALL:
        if a not in NEW and b not in NEW:continue
        b1=hb.Buffer();b1.add_str(a+b);b1.guess_segment_properties();b1.script='Cyrl';hb.shape(h,b1,{})
        g=[o[i.codepoint] for i in b1.glyph_infos]
        if len(g)!=2:continue
        n+=1
        try:A.check(g[0],g[1],b1.glyph_positions[0].x_advance+b1.glyph_positions[1].x_offset,a+b)
        except AssertionError as e:bad.append((a+b,round(e.args[0][-2]),'строчная+прописная' if not up(a) and up(b) else '',[round(v) for v in e.args[0][-1]]))
print(K,'пар',n,'пересечений вне зоны засечек',len(bad),len([x for x in bad if not x[2]]),[x for x in bad if not x[2]][:60]);print('   строчная+прописная',[x[0] for x in bad if x[2]][:40])
