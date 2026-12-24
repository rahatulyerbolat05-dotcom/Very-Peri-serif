import sys;sys.path.insert(0,'trial-12');sys.path.insert(1,'work/vp')
from fixpairs import run
from oldk import run_old,run_ctx,run_case
from punct2 import run_punct
from ritm import run_ritm
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder
CLOSE={(a,b):-70 for a in('quotedblleft','quoteleft') for b in('comma','period','ellipsis')}
MAN={'Regular':{('uni0457','uni0457'):40,('uni0407','uni0407'):12,**CLOSE},'Italic':dict(CLOSE)}
def append(font,pairs):
    lk=builder.buildLookup(builder.buildPairPosGlyphs(pairs,font.getReverseGlyphMap()),flags=8)
    g=font['GPOS'].table;g.LookupList.Lookup.append(lk);g.LookupList.LookupCount+=1;k=len(g.LookupList.Lookup)-1
    for f in {id(r.Feature):r.Feature for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'}.values():f.LookupListIndex.append(k);f.LookupCount+=1
def fix(K,extra=None):
    res,log=run(f'sm-{K}.ttf',K);res.update(MAN[K])
    for k,v in run_old(f'sm-{K}.ttf',K)[0].items():res[k]=max(v,res.get(k,0))
    for k,v in (extra or {}).items():res[k]=res.get(k,0)+v
    for k,v in run_case(f'sm-{K}.ttf').items():
        if '.case' in k[0]+k[1]:res[k]=max(v,res.get(k,0))
    def out():
        f=TTFont(f'sm-{K}.ttf');V=lambda v:builder.buildValue({'XAdvance':round(v)});append(f,{k:(V(v),None) for k,v in res.items() if v});f.save(f'k-{K}.ttf')
    out()
    if K=='Regular':
        q=run_ctx(f'k-{K}.ttf')
        for k,v in q.items():res[k]=res.get(k,0)+v
        out();print('контекстные формы',len(q),'осталось',len(run_ctx(f'k-{K}.ttf')))
    q=run_punct(f'k-{K}.ttf',K)
    for k,v in q.items():res[k]=res.get(k,0)+v
    out();print(K,'знаки',len(q),'осталось',len(run_punct(f'k-{K}.ttf',K)))
    q=run_ritm(f'k-{K}.ttf',K)
    for k,v in q.items():res[k]=res.get(k,0)+v
    out();print(K,'ритм',len(q),'осталось',len(run_ritm(f'k-{K}.ttf',K)))
    return res
if __name__=='__main__':
    for K in sys.argv[1:] or('Regular','Italic'):
        r=fix(K);q,log=run(f'k-{K}.ttf',K);print(K,'исправлено пар',len(r),'осталось',len(q),sorted({(v,w) for w,v in log},reverse=True)[:60])
