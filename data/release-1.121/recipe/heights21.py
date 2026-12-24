import sys
import freetype as ft
from fontTools.ttLib import TTFont
LO='аеосрухвгджзийклмнптцчшщъыьэюяәғқңөұүһієґљњџјѕҡҙҫҷҳ';UP='АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІЄҐЉЊЏЈЅҠҘҪҶҲ'
def tops(p,s,px):
    f=ft.Face(p);f.set_pixel_sizes(0,px);r={}
    for c in s:
        f.load_char(c,ft.FT_LOAD_DEFAULT);o=f.glyph.outline;r[c]=(max(y for x,y in o.points)/64,min(y for x,y in o.points)/64)
    return r
for K in('Regular','Italic'):
    for l,p in(('1.120',f'fonts/ttf/VeryPeriSerif-{K}.ttf'),('проба',f'trial-12/fonts/VeryPeriSerifT1133-{K}.ttf'),('новый',f'n-{K}.ttf')):
        f0=set(TTFont(p).getBestCmap())
        for px in(12,13,14,15,16,18,20,24):
            out=[]
            for s in(LO,UP):
                s=[c for c in s if ord(c) in f0 and c not in'йіјҐґЈЇ'];t=tops(p,s,px);d={}
                for c,(a,b) in t.items():d.setdefault(round(a,2),[]).append(c)
                out.append(' | '.join(f'{k}:{len(v)}'+('' if len(v)>6 else '('+''.join(v)+')') for k,v in sorted(d.items())))
            print(K,l,px,'  строчные',out[0],'  прописные',out[1])
