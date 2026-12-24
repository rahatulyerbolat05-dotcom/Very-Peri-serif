import sys
sys.path.insert(0,'trial-12')
from punct2 import Kern,Pairs
from shapely.affinity import translate
ALLOW='абвгдежзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі'
CAPS='БВГҒЕИЙКҚНҢПРЦШЩЫЬЮІҺ'
no=lambda x:''.join(c for c in ALLOW if c not in x)
RITM={
 'Regular':[('гғ','л',-18),('әөорюб','з',0),('ж','ә',-26),(('к.short',),'ийшцщ',-25),('т','а',-6),('е','ч',0),('п','у',-24),
  ('Р','внкқыьюңз',0,8,60),('Р','э',10,20,60),('К','внкқыьюңһл',0,8,60),('Қ','внкқыьюң',-10,4,60),('Қ','а',-14),('Қ','дл',0,4,60),('Қ','һ',4),
  ('Э',no('азләуұүъчжхэ'),-16,-8,60),('Э','уұүъчжхэ',-8,-4,60),('ИН','ә',-30),('В','з',-16),('С','лдм',0,8,60),('С','ж',6),('ОӨӘЮ','з',0,-60,-8),
  ('Э',CAPS,-28,-16,20),('Э','ОӨС',-14,-8,60),('Р','Т',0),('С','УЭ',0,8,60)],
 'Italic':[('аи','ч',0),('г','ч',-10),('ь','гтпғңі',0),('ншчлмй','у',0),('гғ','у',-10),('қ','осөеє',-14),('урд','ж',-25),('л','ж',-12),
  ('ОӨӘ','нкқыью',8,16,60),('ОӨӘ',no('нкқыьючъ'),0,16,60),('В',no('ъ'),0,16,60),('Ф',no('чъ'),0,16,60),('Ф','ч',16),
  ('ЭЮ',no('чъжз'),-30,-10,60),('ЭЮ','ч',0,10,60),('К','ныьюкқ',-32),('К','ң',-36),('К','йцшщ',-38),('К','гғ',-46),
  ('Қ','аес',-40),('Қ','лм',-32),('Қ','оөд',-36),('Қ','ә',-40),('С','ныьюкқң',-6),('С','йцшщ',-12),('С','ч',-16),('С','гғ',-20),
  ('Р','Т',0),('ОӨӘВ','ОӨСӘ',0,16,60),('ЭЮ',CAPS,-36,-16,20),('ЭЮ','ОӨС',-32,-10,60)]}
def run_ritm(path,K,log=None):
    from fixpairs import SRCS
    P=Pairs(path);f=P.f;k=Kern(f);cm=f.getBestCmap();G=f.getGlyphOrder();H=f['hmtx'];res={}
    vari=lambda n:[n]+[m for m in G if m.startswith(n+'.')]
    kin=lambda c,i:[c]+[x for x,q in SRCS.items() if q[i]==c and x!=c and ord(x) in cm]
    gap=lambda a,b,v:P.shp(a).distance(translate(P.shp(b),H[a][0]+v,0))
    for A,B,t,*lim in RITM[K]:
        for a in A:
            a,tail=(a.split('.',1)[0],'.'+a.split('.',1)[1]) if '.' in a else (a,'')
            for b in B:
                base=k.val(cm[ord(a)]+tail,cm[ord(b)]);d=t-base
                if abs(d)<4 or (lim and not lim[0]<=base<=lim[1]):continue
                for x in ([a] if tail else kin(a,1)):
                    for y in kin(b,0):
                        for g in ([cm[ord(x)]+tail] if tail else vari(cm[ord(x)])):
                            for h in vari(cm[ord(y)]):
                                v=k.val(g,h)
                                if abs(v-base)>4:continue
                                w=t-v
                                if w<0:
                                    was=gap(g,h,v);w=max(w,-60)
                                    while w<0 and gap(g,h,v+w)<min(10,was)-.4:w+=1
                                if w:
                                    res[g,h]=w
                                    if log is not None and g==cm[ord(x)]+tail and h==cm[ord(y)]:log.append((x+y,v,v+w,round(gap(g,h,v)),round(gap(g,h,v+w))))
    return res
if __name__=='__main__':
    for K in('Regular','Italic'):
        log=[];r=run_ritm(f'h-{K}.ttf',K,log);print(K,len(r),' '.join(f'{w}:{a:+d}>{b:+d}({c}>{d})' for w,a,b,c,d in log))
