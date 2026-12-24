import sys,hashlib
import freetype as ft
from fontTools.ttLib import TTFont
K,new=sys.argv[1:3];R='';OLD=R+f'fonts/ttf/VeryPeriSerif-{K}.ttf';NAT=R+f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf'
n=TTFont(NAT);a=TTFont(OLD);b=TTFont(new);no=n.getGlyphOrder();ng=n['glyf'];ag=a['glyf'];bg=b['glyf']
def sig(face,gid,px):
    face.set_pixel_sizes(0,px);face.load_glyph(gid,ft.FT_LOAD_RENDER);g=face.glyph;m=g.bitmap;return m.width,m.rows,g.bitmap_left,g.bitmap_top,g.advance.x,bytes(m.buffer)
fa,fb,fn=ft.Face(OLD),ft.Face(new),ft.Face(NAT)
for l,x,y in(('исходный/1.120',fn,fa),('1.120/новый',fa,fb),('исходный/новый',fn,fb)):
    d={}
    for px in range(9,33):
        for i,g in enumerate(no):
            if sig(x,i,px)!=sig(y,i,px):d.setdefault(px,[]).append(g)
    print(K,l,'родные глифы, растр 9–32 px, отличий',{p:len(v) for p,v in d.items()},[v[:6] for v in d.values()][:2])
prints={ng[g].compile(ng):g for g in no if ng[g].numberOfContours>0}
clones=[(g,prints[ag[g].compile(ag)]) for g in a.getGlyphOrder() if g not in set(no) and ag[g].numberOfContours>0 and ag[g].compile(ag) in prints]
print(K,'копий родных в 1.120',len(clones),'программа изменилась',[(g,o) for g,o in clones if bg[g].compile(bg)!=ng[o].compile(ng)])
print({t:(len(a.getTableData(t)),len(b.getTableData(t)),a.getTableData(t)==b.getTableData(t)) for t in('fpgm','prep','cvt ','gasp')})
