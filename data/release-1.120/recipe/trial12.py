import json,sys
from fontTools.ttLib import TTFont
import em9
from polish12 import polish
V='T1132';B='VeryPeriSerifT1131-';N='reference/instrument-serif/fonts/ttf/InstrumentSerif-%s.ttf'
def rename(f,K):
    fam=f'Very Peri Serif {V}';ps=f'VeryPeriSerif{V}-{K}'
    for n in f['name'].names:
        t={1:fam,2:K,3:f'1.132;VPER;{ps}',4:f'{fam} {K}',5:'Version 1.132',6:ps,16:fam,17:K}.get(n.nameID)
        if t:n.string=t
    f['head'].fontRevision=1.132
if __name__=='__main__':
    M=json.load(open('em-1.120.json'));root=sys.argv[1]
    for K in('Regular','Italic'):
        f=TTFont(B+K+'.ttf');native=set(TTFont(f'{root}/'+N%K).getGlyphOrder())
        if K=='Italic':em9.put(f,.35,True,P=M,DX=15)
        print(K,polish(f,K,native));rename(f,K);f.save(f'VeryPeriSerif{V}-{K}.ttf');w=TTFont(f'VeryPeriSerif{V}-{K}.ttf');w.flavor='woff2';w.save(f'VeryPeriSerif{V}-{K}.woff2')
