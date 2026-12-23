import itertools,warnings
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.otlLib import builder
from assemble import append
from mix import meas
from marks import LC,NA,END,BEG,DG
warnings.filterwarnings('ignore')
HG=set('АВЕКМНОРСТХІаеорсухі')
def job(K):
    p=f'VeryPeriSerifT1128-{K}.ttf';names=TTFont(p).getGlyphOrder();P={};log=[]
    for feat in([{}] if K=='Italic' else[{},{'ss11':True}]):
        m=meas(p,feat=feat)
        def fit(w,lo,hi):
            r=m(w)
            if not r:return
            d,x,z=r[1:];v=0
            if(x,z) in P:return
            if d<lo-3:
                while m(w,v)[1]<lo and v<75:v+=1
            elif hi and d>hi+8:
                while m(w,v)[1]>hi and v>-110:v-=1
            if abs(v)<4:return
            P[x,z]=v
            if not feat:log.append(f'{w}{v:+d}')
            for q in names:
                if '.ss' in q:continue
                if '.ss' not in x and q.startswith(x.split('.')[0]+'.'):P.setdefault((q,z),v)
                if '.ss' not in z and q.startswith(z.split('.')[0]+'.'):P.setdefault((x,q),v)
        for marks,left in((END,True),(BEG,False)):
            for q in marks:
                n=sorted(r[1] for c in NA if(r:=m(c+q if left else q+c)));lo,hi=n[1],n[-2]
                if q in '„“' and left is False and q=='„':lo=n[0]
                if q=='“' and left:lo=30
                for c in LC:
                    if c in HG:continue
                    fit(c+q if left else q+c,lo,hi)
        for g in DG:
            fit(g+'₸',75,None);fit('₸'+g,75,None)
    f=TTFont(p);append(f,{k:(builder.buildValue({'XAdvance':v}),None) for k,v in P.items()})
    for r in f['name'].names:
        s=r.toUnicode()
        if '1128' in s or '1.128' in s:r.string=s.replace('1128','1129').replace('1.128','1.129')
    f['head'].fontRevision=1.129;f.save(f'VeryPeriSerifT1129-{K}.ttf');return f'{K} {len(log)}: '+' '.join(log)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:
        for r in e.map(job,('Regular','Italic')):print(r)
