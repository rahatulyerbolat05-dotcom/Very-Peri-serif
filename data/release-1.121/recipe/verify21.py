import sys,unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont
K,mode=sys.argv[1:3];T=f'trial-12/fonts/VeryPeriSerifT1133-{K}.ttf';N=f'n-{K}.ttf';I=f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf'
def H(p):
    f=TTFont(p);o=f.getGlyphOrder();h=hb.Font(hb.Face(hb.Blob.from_file_path(p)))
    def w(t,fe={}):
        b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(h,b,fe);return [(o[i.codepoint],p.x_advance,p.x_offset,p.y_offset) for i,p in zip(b.glyph_infos,b.glyph_positions)]
    return w,f
BAN='\u0162\u0163'
t,ft=H(T);n,fn=H(N);i,fi=H(I);d=[];k=0
cyr=[chr(c) for c in ft.getBestCmap() if 0x400<=c<=0x4ff];alls=[chr(c) for c in ft.getBestCmap() if c>=32 and chr(c) not in BAN];nat=[chr(c) for c in fi.getBestCmap() if c>=32]
if mode=='cyr':
    for a in cyr:
        for b in alls:
            for s in (a+b,b+a):
                k+=1
                if t(s)!=n(s):d.append(s)
    for a in 'аёКТ7':
        for s in ('“,','“.','“…','‘,','‘.','“:'):
            k+=1
            if t('д'+a+s)!=n('д'+a+s):d.append('д'+a+s)
else:
    for a in nat:
        for b in nat:
            k+=1
            if i(a+b)!=n(a+b):d.append(a+b)
import json
lat=lambda t:any('LATIN' in unicodedata.name(c,'') for c in t)
clr={x[3] for x in json.load(open(f'clear-{K}.json'))};fl=[x for x in d if 'ƒ' in x];d=[x for x in d if 'ƒ' not in x];hit=[x for x in d if x in clr];d=[x for x in d if x not in clr];print(K,mode,'по списку раздвинутых',len(hit),'с флорином',len(fl))
print(K,mode,'сверено',k,'различий',len(d),'из них с латинской буквой',sum(map(lat,d)),[x for x in d if not lat(x) or mode=='lat'][:12],[x for x in d if lat(x)][:6])
