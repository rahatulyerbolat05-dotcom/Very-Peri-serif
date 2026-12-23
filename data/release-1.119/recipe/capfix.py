import itertools,sys
from fontTools.ttLib import TTFont
from fontTools.otlLib import builder
from assemble import append
from caps2 import meas,C,N
H='АВЕКМНОРСТХІ'
FLOOR={'Regular':10,'Italic':20}
if __name__=='__main__':
    for K in('Regular','Italic'):
        p=f'VeryPeriSerifT1126-{K}.ttf';m=meas(p)
        ref={w:round(m(w)[0]) for w in('YA','AY','VA','AV','TA','AT','PA','FA','LT','LY','OV','YO','KO','AO','TO','WA')};print(K,ref)
        nat=sorted(x[0] for x in(m(a+b) for a,b in itertools.product(N,repeat=2)) if x);lo=(ref['YA']+ref['AY']+ref['VA'])/3;hi=nat[int(.98*len(nat))]+8;print('  window',round(lo),round(hi))
        P={};up=[];down=[];stuck=0
        for a,b in itertools.product(C,repeat=2):
            if a in H and b in H:continue
            g,d,x,y=m(a+b);v=0
            if g<lo:v=round(lo-g)
            elif g>hi:
                while g+v>hi and v>-95 and m(a+b,v-1)[1]>=max(FLOOR[K],14):v-=1
                if g+v>hi+4:stuck+=1
            if abs(v)>=4:P[x,y]=v;(up if v>0 else down).append((abs(v),a+b))
        print('  wider',len(up),' '.join(f'{w}+{v}' for v,w in sorted(up,reverse=True)[:60]));print('  closer',len(down),' '.join(f'{w}-{v}' for v,w in sorted(down,reverse=True)[:70]),'| serif-limited',stuck)
        f=TTFont(p);cm=f.getBestCmap();T={cm[ord(q)]:cm[ord(z)] for q,z in('ИЙ','ЕЁ')}
        for (x,y),v in list(P.items()):
            for q in{(T.get(x,x),y),(x,T.get(y,y)),(T.get(x,x),T.get(y,y))}:P.setdefault(q,v)
        append(f,{k:(builder.buildValue({'XAdvance':v}),None) for k,v in P.items()})
        for r in f['name'].names:
            s=r.toUnicode()
            if '1126' in s or '1.126' in s:r.string=s.replace('1126','1127').replace('1.126','1.127')
        f['head'].fontRevision=1.127;f.save(f'VeryPeriSerifT1127-{K}.ttf')
