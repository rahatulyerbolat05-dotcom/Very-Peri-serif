import unicodedata,sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
R=''
for K in('Regular','Italic'):
    p=f'n-{K}.ttf';f=TTFont(p);h=hb.Font(hb.Face(hb.Blob.from_file_path(p)));o=f.getGlyphOrder();old=set(TTFont(R+f'fonts/ttf/VeryPeriSerif-{K}.ttf').getBestCmap())
    def sh(t,fe={}):
        b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(h,b,fe);return [(o[i.codepoint],q.x_advance,q.x_offset,q.y_offset) for i,q in zip(b.glyph_infos,b.glyph_positions)]
    bad={}
    for m in'\u0301\u0300\u0308\u0304\u0306':
        for c in f.getBestCmap():
            if 0x400<=c<0x530:
                t=chr(c)+m
                if len(unicodedata.normalize('NFC',t))==1:continue
                a,b=sh(t),sh(t,{'mark':False,'mkmk':False})
                if a==b:bad.setdefault(m,[]).append(chr(c)+('*' if c not in old else ''))
    print(K,{f'{ord(k):04X}':''.join(v) for k,v in bad.items()});L=f['GPOS'].table.LookupList.Lookup
    for i,l in enumerate(L):
        for s in l.SubTable:
            s=getattr(s,'ExtSubTable',s)
            if hasattr(s,'BaseCoverage'):print('  mark',i,'баз',len(s.BaseCoverage.glyphs),'знаков',len(s.MarkCoverage.glyphs),'классов',s.ClassCount,[g for g in('AE','ae','S','s','A','a','uni04D4','uni04D5','uni0405','uni0455') if g in s.BaseCoverage.glyphs])
    n=TTFont(R+f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf')
    for i,l in enumerate(n['GPOS'].table.LookupList.Lookup):
        for s in l.SubTable:
            s=getattr(s,'ExtSubTable',s)
            if hasattr(s,'BaseCoverage'):print('  родной mark',i,'баз',len(s.BaseCoverage.glyphs),'знаков',len(s.MarkCoverage.glyphs),'без якоря',[g for g in n.getGlyphOrder() if g in n.getBestCmap().values() and len(g)<9 and g[0].isalpha() and unicodedata.category(chr({v:k for k,v in n.getBestCmap().items()}[g]))[0]=='L' and g not in s.BaseCoverage.glyphs][:60])
    print('  Ѕ Ӕ:',{chr(c):f.getBestCmap().get(c) for c in(0x405,0x455,0x4d4,0x4d5,0x1fc,0x1fd)})
