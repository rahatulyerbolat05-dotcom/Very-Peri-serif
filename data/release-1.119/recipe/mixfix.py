import itertools
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.otlLib import builder
from assemble import append
from mix import meas
U='АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';L='абвгдеёжзийклмнопрстуфхцчшщыэюяәғқңөұүһі'
HU=set('АВЕКМНОРСТХІУ');HL=set('аеорсухі')
def job(K):
    p=f'VeryPeriSerifT1127-{K}.ttf';P={};up=[];down=[];it=K=='Italic';names=TTFont(p).getGlyphOrder()
    for feat in([{}] if it else[{},{'ss11':True}]):
        m=meas(p,feat=feat);t=m('Tu')[0]+4;y=m('Yu')[0]+8;f=max(m('Fa')[0],m('Fo')[0])+6;H={'Т':t,'У':y,'Ү':y,'Ұ':y,'Г':f,'Ғ':f}
        for a,b in itertools.product(U,L):
            if a in HU and b in HL and a!='У':continue
            g,d,x,z=m(a+b);v=0
            if(x,z) in P:continue
            hi=H.get(a,212)
            if g<110:v=round(110-g)
            if v>0 or(d<8 and a in 'СЕЁЗЭ' and g<=hi0(H,a)):
                while m(a+b,v)[1]<8 and v<70:v+=1
            if v==0 and g>hi:
                while g+v>hi and v>-125 and m(a+b,v-1)[1]>=(26 if it else 14):v-=1
            if abs(v)<4:continue
            P[x,z]=v
            if not feat:(up if v>0 else down).append((abs(v),a+b))
            for q in names:
                if q.startswith(z.split('.')[0]+'.') and '.ss' not in q and '.ss' not in z:P.setdefault((x,q),v)
    f=TTFont(p);append(f,{k:(builder.buildValue({'XAdvance':v}),None) for k,v in P.items()})
    for r in f['name'].names:
        s=r.toUnicode()
        if '1127' in s or '1.127' in s:r.string=s.replace('1127','1128').replace('1.127','1.128')
    f['head'].fontRevision=1.128;f.save(f'VeryPeriSerifT1128-{K}.ttf')
    return f'{K} wider {len(up)}: '+' '.join(f'{w}+{v}' for v,w in sorted(up,reverse=True)[:30])+f'\n  closer {len(down)}: '+' '.join(f'{w}-{v}' for v,w in sorted(down,reverse=True)[:80])
def hi0(H,a):return H.get(a,212)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:
        for r in e.map(job,('Regular','Italic')):print(r)
