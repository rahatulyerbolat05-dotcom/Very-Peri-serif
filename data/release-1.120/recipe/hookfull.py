import sys,concurrent.futures as cf,io,zipfile
from fontTools.ttLib import TTFont
from hooks import turns
from pathlib import Path
R=str(Path(__file__).resolve().parents[3])
def rel(v,k):
    with zipfile.ZipFile(f'{R}/dist/VeryPeriSerif-{v}.zip') as z:return TTFont(io.BytesIO(z.read(f'VeryPeriSerif-{v}/fonts/ttf/VeryPeriSerif-{k}.ttf')))
def one(a):
    k,i=a;f=TTFont(f'VeryPeriSerifT1131-{k}.ttf');o=rel('1.118',k);r=[]
    rev={}
    for c,n in f.getBestCmap().items():rev.setdefault(n,chr(c))
    for n in f.getGlyphOrder()[i::4]:
        g=f['glyf'][n]
        if g.isComposite() or g.numberOfContours<1:continue
        t=turns(f,n)
        if t:
            same=n in o['glyf'].glyphs and o['glyf'][n].compile(o['glyf'])==g.compile(f['glyf'])
            r.append((n,rev.get(n,''),len(t),'как 1.118' if same else 'новое',max(abs(x[1]) for x in t),max(abs(x[3]) for x in t)))
    return k,r
if __name__=='__main__':
    out={}
    with cf.ProcessPoolExecutor(4) as e:
        for k,r in e.map(one,[(k,i) for k in('Regular','Italic') for i in range(4)]):out.setdefault(k,[]).extend(r)
    for k,r in out.items():
        print('##',k,len(r));print('  '+'; '.join(f'{c or n}{"" if c else ""}[{n}] {m} {s}' for n,c,m,s,_,_ in sorted(r)))
