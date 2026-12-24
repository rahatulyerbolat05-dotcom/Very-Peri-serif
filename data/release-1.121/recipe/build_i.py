import sys;sys.path.insert(0,'trial-12')
from ital import *
from build_r import SRC,anchors,compo,marked
def letters_i(f):
    k=KU(f)
    def P(name,r,uni=None,u=False):
        cs=r[0]
        if u:cs=segs(add(*[topath([c]) for c in cs]))
        put(f,name,slant(k,cs),r[1],uni)
    P('uni0404',iIE(k),0x404);P('uni0454',iIEl(k),0x454);P('uni0490',iGHEUP(k),0x490);P('uni0491',iGHEUPl(k),0x491)
    P('uni0402',iTSHE(k,hook=True),0x402);P('uni0452',iDJEl(k),0x452);P('uni040B',iTSHE(k),0x40B)
    P('uni0409',iLJE(k),0x409);P('uni0459',iLJEl(k),0x459);P('uni040A',iNJE(k),0x40A);P('uni045A',iNJEl(k),0x45A)
    P('uni040F',iDZHE(k),0x40F);r=iDZHEl(k);P('uni045F',(fillet(fillet(segs(add(*[topath([c]) for c in r[0]])),(128.8,-8),10),(184.5,28),12),r[1]),0x45F)
    P('uni0496',iZHED(k),0x496);P('uni0497',iZHEDl(k),0x497);P('uni04B2',iHAD(k),0x4B2);P('uni04B3',iHADl(k),0x4B3);P('uni04B6',iCHED(k),0x4B6);P('uni04B7',iCHEDl(k),0x4B7)
    P('uni04A0',iKABASH(k),0x4A0);P('uni04A1',iKABASHl(k),0x4A1);P('uni04A4',iENGHE(k),0x4A4);P('uni04A5',iENGHEl(k),0x4A5);P('uni0494',iGHEHOOK(k),0x494);P('uni0495',iGHEHOOKl(k),0x495)
    P('uni049C',iKASTROKE(k),0x49C,True);P('uni04B8',iCHESTROKE(k),0x4B8,True);P('uni04B9',iCHESTROKEl(k),0x4B9,True)
    r=iKASTROKEl(k);body=cut(topath([r[0][0]]),topath([rev(r[0][1])]));put(f,'uni049D',slant(k,segs(add(body,topath([r[0][2]])))),r[1],0x49D)
    k=Kit(f)
    for u,b,x in((0x498,'З',-25),(0x499,'з',-12)):compo(f,f'uni{u:04X}',[(k.n(b),0,0),('uni0327',x,0)],k.adv(b),u)
    for u,b in((0x408,'J'),(0x458,'j'),(0x405,'S'),(0x455,'s'),(0x4C0,'I'),(0x4CF,'I'),(0x4D4,'Æ'),(0x4D5,'æ'),(0x4AA,'Ç'),(0x4AB,'ç'),(0x400,'È'),(0x450,'è'),(0x4E6,'Ö'),(0x4E7,'ö'),(0x4D0,'Ă'),(0x4D1,'ă'),(0x407,'Ï'),(0x457,'ï'),(0x45B,'ħ'),(0x4E3,'ū'),(0x4E5,'ü'),(0x4F1,'ÿ')):
        for t in f['cmap'].tables:
            if t.isUnicode():t.cmap[u]=k.n(b)
    D,A,MA,BR,DA='uni0308','acutecomb','uni0304','uni0306','uni030B'
    L=((0x403,'Г',A),(0x40C,'К',A),(0x45C,'к',A),(0x4E2,'И',MA),(0x4EE,'У',MA),(0x4EF,'у',MA),(0x4DC,'Ж',D),(0x4DD,'ж',D),(0x4DE,'З',D),(0x4DF,'з',D),(0x4E4,'И',D),(0x4F0,'У',D),(0x4F2,'У',DA),(0x4F3,'у',DA),(0x4F4,'Ч',D),(0x4F5,'ч',D),(0x4D6,'Е',BR),(0x4D7,'е',BR))
    for u,b,m in L:marked(f,f'uni{u:04X}',k.n(b),m,u,b.isupper())
    marked(f,'uni0453','uni0433',A,0x453,False);marked(f,'uni0453.locl','imacron',A,None,False,anchors(f)[1]['imacron'][0]);g=f['glyf']['uni0453.locl'];g.components[1].y+=anchors(f)[1]['imacron'][0][1]-510;g.recalcBounds(f['glyf']);marked(f,'uni04D7.ss01','uni0435.ss01',BR,None,False)
    B=anchors(f)[1]
    for u,b in((0x40E,'У'),(0x45E,'у')):
        cap=b.isupper();q=sorted(k.cs('Й' if cap else 'й'),key=lambda c:abs(area(c)))[0];x=B[k.n(b)][0][0]-B[k.n('И' if cap else 'и')][0][0]
        put(f,f'uni{u:04X}',k.cs(b)+[sh(q,x)],k.adv(b),u)
    return f
if __name__=='__main__':
    from view import page
    f=TTFont(SRC%'Italic');letters_i(f);o='trial-12/try-I.ttf';f.save(o)
    page([(o,'ЂЄЅІЇЈЉЊЋЏЎҐЃЌЀ',150,'1'),(o,'ђєѕіїјљњћџўґѓќѐ',150,'2'),(o,'ҖҲҶҘҪҠҤҔҜҸӀӢӮӔ',150,'3'),(o,'җҳҷҙҫҡҥҕҝҹӏӣӯӕ',150,'4'),(o,'ӜӞӤӦӰӴӲӐӖ ӝӟӥӧӱӵӳӑӗ',150,'5'),(o,'гґнњьлљицџжҗхҳчҷкқҡн',130,'6')],o[:-9]+'i2.png',2100)
