import io,json,sys
sys.path.insert(0,'tools')
from fontTools.ttLib import TTFont
from outline_rules import survey,drawn
old=json.load(open('data/release-1.120/manifest.json'))['outline_exceptions']
for K in('Regular','Italic'):
    f=TTFont(f'data/release-1.121/masters/{K}.ttf');n=TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf');b=set(TTFont(f'fonts/ttf/VeryPeriSerif-{K}.ttf').getGlyphOrder())
    own=drawn(f,n);r=survey(f,own);print('##',K,'своих глифов',len(own),{k:sum(len(v) for v in d.values()) for k,d in r.items()},'в 1.120',{k:sum(len(v) for v in d.values()) for k,d in old[K].items()})
    for rule,d in r.items():
        was=old[K][rule];x={g:v for g,v in d.items() if [list(s) for s in v]!=was.get(g)};gone=[g for g in was if g not in d]
        print(' ',rule,'новое или другое:',{('*' if g not in b else '')+g:v for g,v in x.items()},'исчезло:',gone)
