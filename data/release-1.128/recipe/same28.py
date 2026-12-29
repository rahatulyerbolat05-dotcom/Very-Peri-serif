import sys
from build28 import *
from build27 import real
from gather27 import shape,xml
from gather28 import anchors
from text_rules import kerning
a,b=TTFont(sys.argv[1]),TTFont(sys.argv[2]);o=a.getGlyphOrder()
print({'порядок':o==b.getGlyphOrder(),'символы':a.getBestCmap()==b.getBestCmap(),'контуры':all(shape(a,n)==shape(b,n) for n in o),'поля и ширины':all(a['hmtx'][n]==b['hmtx'][n] for n in o),'кернинг latn':bool((kerning(a,'latn')==kerning(b,'latn')).all()),'кернинг cyrl':bool((kerning(a,'cyrl')==kerning(b,'cyrl')).all()),'замены':[xml(a,l) for l in a['GSUB'].table.LookupList.Lookup]==[xml(b,l) for l in b['GSUB'].table.LookupList.Lookup],'якоря':anchors(a)==anchors(b)})
