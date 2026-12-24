import sys;sys.path.insert(0,'trial-12')
from lowr import *
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphComponent
SRC='fonts/ttf/VeryPeriSerif-%s.ttf'
def anchors(f):
    x=f['GPOS'].table.LookupList.Lookup[1].SubTable[0];x=getattr(x,'ExtSubTable',x)
    M={g:(m.Class,m.MarkAnchor.XCoordinate,m.MarkAnchor.YCoordinate) for g,m in zip(x.MarkCoverage.glyphs,x.MarkArray.MarkRecord)}
    B={g:[(a.XCoordinate,a.YCoordinate) if a else None for a in b.BaseAnchor] for g,b in zip(x.BaseCoverage.glyphs,x.BaseArray.BaseRecord)}
    return M,B
def compo(f,name,parts,adv,uni=None):
    g=Glyph();g.numberOfContours=-1;g.components=[]
    for i,(n,dx,dy) in enumerate(parts):
        c=GlyphComponent();c.glyphName=n;c.x,c.y=round(dx),round(dy);c.flags=0x204 if i==0 else 4;g.components.append(c)
    o=f.getGlyphOrder()
    if name not in o:f.setGlyphOrder(o+[name])
    f['glyf'].glyphs[name]=g;f['glyf'].glyphOrder=f.getGlyphOrder();g.recalcBounds(f['glyf']);f['hmtx'].metrics[name]=(round(adv),g.xMin)
    if uni:
        for t in f['cmap'].tables:
            if t.isUnicode():t.cmap[uni]=name
def marked(f,name,base,mark,uni,cap,at=None,dx=0):
    M,B=anchors(f);x,y=at if at else B[base][0];y=720 if cap else 510;m=M[mark];compo(f,name,[(base,0,0),(mark,x-m[1]+dx,y-m[2])],f['hmtx'][base][0],uni)
def letters_r(f,dz='hook'):
    k=Kit(f)
    def P(name,r,uni=None):put(f,name,r[0],r[1],uni)
    P('uni0404',IE(k),0x404);P('uni0454',IEl(k),0x454);P('uni0490',GHEUP(k),0x490);P('uni0491',GHEUPl(k),0x491)
    P('uni0402',TSHE(k,116,196,140,hook=True),0x402);P('uni0452',DJEl(k),0x452);P('uni040B',TSHE(k,116,196,140),0x40B);compo(f,'uni045B',[('hbar',0,0)],k.adv('ħ'),0x45B)
    P('uni0409',LJE(k),0x409);P('uni0459',LJEl(k),0x459);P('uni040A',NJE(k),0x40A);P('uni045A',NJEl(k),0x45A)
    P('uni040F',DZHE(k,dz),0x40F)
    r=DZHEl(k);P('uni045F',(fillet(fillet(segs(add(topath([r[0][0]]),topath([r[0][1]]))),(180,-9),10),(226,2),8),r[1]),0x45F)
    P('uni0496',ZHED(k),0x496);P('uni0497',ZHEDl(k),0x497);P('uni04B2',HAD(k),0x4B2);P('uni04B3',HADl(k),0x4B3);P('uni04B6',CHED(k),0x4B6);P('uni04B7',CHEDl(k),0x4B7)
    P('uni04A0',KABASH(k),0x4A0);P('uni04A1',KABASHl(k),0x4A1);P('uni04A4',ENGHE(k),0x4A4);P('uni04A5',ENGHEl(k),0x4A5);P('uni0494',GHEHOOK(k),0x494);P('uni0495',GHEHOOKl(k),0x495)
    for n,r,u in(('uni049C',KASTROKE(k),0x49C),('uni049D',KASTROKEl(k),0x49D),('uni04B8',CHESTROKE(k),0x4B8),('uni04B9',CHESTROKEl(k),0x4B9),('uni049D.ss11',KASTROKEl(k,'uni043A.ss11'),None),('uni04B9.ss11',CHESTROKEl(k,'uni0447.ss11'),None)):
        P(n,(segs(add(*[topath([c]) for c in r[0]])),r[1]),u)
    P('uni0459.ss11',LJEs(k));P('uni045A.ss11',NJEs(k));P('uni045F.ss11',DZHEs(k));P('uni04B7.ss11',CHEDs(k));P('uni04A1.ss11',KABASHs(k));P('uni04A5.ss11',ENGHEs(k))
    k.refresh();h=k.cm
    for u,b,x in((0x498,'З',-52),(0x499,'з',-62),(0x4AA,'С',122),(0x4AB,'с',28)):compo(f,f'uni{u:04X}',[(k.n(b),0,0),('uni0327',x,0)],k.adv(b),u)
    clone=((0x408,'J'),(0x458,'j'),(0x405,'S'),(0x455,'s'),(0x4C0,'І'),(0x4CF,'І'),(0x4D4,'AE'),(0x4D5,'ae'))
    for u,b in clone:compo(f,f'uni{u:04X}',[(k.n(b),0,0)],k.adv(b),u)
    D,A,MA,G,BR,DA='uni0308','acutecomb','uni0304','gravecomb','uni0306','uni030B'
    L=((0x400,'Е',G),(0x450,'е',G),(0x403,'Г',A),(0x453,'г',A),(0x40C,'К',A),(0x45C,'к',A),(0x4E2,'И',MA),(0x4E3,'и',MA),(0x4EE,'У',MA),(0x4EF,'у',MA),(0x4DC,'Ж',D),(0x4DD,'ж',D),(0x4DE,'З',D),(0x4DF,'з',D),(0x4E4,'И',D),(0x4E5,'и',D),(0x4E6,'О',D),(0x4E7,'о',D),(0x4F0,'У',D),(0x4F1,'у',D),(0x4F2,'У',DA),(0x4F3,'у',DA),(0x4F4,'Ч',D),(0x4F5,'ч',D),(0x4D0,'А',BR),(0x4D1,'а',BR),(0x4D6,'Е',BR),(0x4D7,'е',BR),(0x407,'І',D))
    for u,b,m in L:marked(f,f'uni{u:04X}',k.n(b),m,u,b.isupper())
    marked(f,'uni0457','uni0456.dotless',D,0x457,False)
    for n,b,m in(('uni045C.ss11','uni043A.ss11',A),('uni04E3.ss11','uni0438.ss11',MA),('uni04E5.ss11','uni0438.ss11',D),('uni04F5.ss11','uni0447.ss11',D),('uni0450.ss01','uni0435.ss01',G),('uni04D1.ss01','uni0430.ss01',BR),('uni04D7.ss01','uni0435.ss01',BR)):
        x=dict(anchors(f)[1]);at_=x.get(b,[None])[0] or x[b.split('.')[0]][0];marked(f,n,b,m,None,False,at_)
    compo(f,'uni04AB.ss01',[('uni0441.ss01',0,0),('uni0327',28,0)],f['hmtx']['uni0441.ss01'][0])
    B=anchors(f)[1]
    for u,b in((0x40E,'У'),(0x45E,'у')):
        cap=b.isupper();q=sorted(k.cs('Й' if cap else 'й'),key=lambda c:abs(area(c)))[0];x=B[k.n(b)][0][0]
        P(f'uni{u:04X}',(k.cs(b)+[sh(q,x-(273 if cap else 216))],k.adv(b)),u)
    return f
if __name__=='__main__':
    from view import page
    f=TTFont(SRC%'Regular');letters_r(f);o='trial-12/try-R.ttf';f.save(o)
    page([(o,'ЂЄЅІЇЈЉЊЋЏЎҐЃЌЀ',150,'1'),(o,'ђєѕіїјљњћџўґѓќѐ',150,'2'),(o,'ҖҲҶҘҪҠҤҔҜҸӀӢӮӔ',150,'3'),(o,'җҳҷҙҫҡҥҕҝҹӏӣӯӕ',150,'4'),(o,'ӜӞӤӦӰӴӲӐӖ ӝӟӥӧӱӵӳӑӗ',150,'5'),(o,'<span style="font-feature-settings:\'ss11\'">љњџҷҡҥҝҹќӣӥӵ</span>',150,'ss11')],o[:-9]+'r1.png',2100)
