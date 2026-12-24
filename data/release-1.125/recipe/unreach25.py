import json
from fontTools import subset
from fontTools.ttLib import TTFont
for K in('Regular','Italic'):
    f=TTFont(f't25/{K}.ttf');o=subset.Options();o.layout_features=['*'];s=subset.Subsetter(o);s.populate(unicodes=list(f.getBestCmap()));s._closure_glyphs(f);json.dump(sorted(set(f.getGlyphOrder())-s.glyphs_gsubed),open(f'unreach-{K}.json','w'))
