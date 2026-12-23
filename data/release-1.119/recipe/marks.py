import sys,itertools
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from mix import meas
U='АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';LC=U+U.lower();NA='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
END='.,:;!?…»”“’)–—-';BEG='«„“(–—-';DG='0123456789'
def job(K):
    p=f'VeryPeriSerif{sys.argv[1]}-{K}.ttf';m=meas(p);o=[K]
    cm=TTFont(p).getBestCmap()
    if K=='Regular':o.append('missing '+' '.join(c for c in '₸₽№«»„“”‘’–—…§°%€$×−·•/&@' if ord(c) not in cm))
    def side(marks,left):
        for q in marks:
            f=(lambda c:m(c+q)) if left else(lambda c:m(q+c))
            n=sorted((round(r[1]),c) for c in NA if(r:=f(c)));c=sorted((round(r[1]),c) for c in LC if(r:=f(c)));lo,hi=n[1][0],n[-2][0]
            o.append(f" {'x'+q if left else q+'x'} native {n[0]} {n[len(n)//2]} {n[-1]} | below {[x for x in c if x[0]<lo-3]} | above {[x for x in c[::-1] if x[0]>hi+3]}")
    side(END,True);side(BEG,False)
    o.append(' digits '+' '.join(f'{a}{b}:{r[1]:.0f}' for a,b in itertools.product(DG,'.,:%₸₽–)') if(r:=m(a+b)) and(r[1]<12 or r[1]>110)))
    o.append(' №/dig '+' '.join(f'{w}:{m(w)[1]:.0f}' for w in('№1','№4','№7','5-','-5','7-','«1','1»','(2','2)','«А','А»','У»','«Т','«У','Г»')if m(w)))
    return '\n'.join(o)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:
        for r in e.map(job,('Regular','Italic')):print(r)
