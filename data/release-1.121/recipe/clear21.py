import json,sys,unicodedata
sys.path.insert(0,'trial-12')
from shapely.affinity import translate
from shapely.geometry import box
from shapely.ops import unary_union
from fontTools.ttLib import TTFont
from collide import Pairs
from dense import matrix
R=''
Z=unary_union([box(-3000,55,6000,2000),box(-3000,-1000,6000,-25)])
REDRAWN={0x18f,0x259,0x2020,0x2021,0x20b4,0x20bd,0x2248}
SUP=set('⁰¹²³⁴⁵⁶⁷⁸⁹½¼¾⅓⅔');FL='ƒ'
def rule(a,b):
    if FL in(a,b) and (a!=FL or b.isalpha() and ord(b)<0x530 or b in SUP):return None
    return (14,24,70) if b in SUP and a not in SUP else (4.5,10,130)
CAPX={'Х','Ҳ','К','Қ','Ҡ','Ҝ','Ќ'}
def scan(K,p,native,old,clones):
    f=TTFont(p);P=Pairs(p);g=f.getGlyphOrder();ix={n:i for i,n in enumerate(g)};T=matrix(f,[0,5]);X=matrix(f,[6]);cm=f.getBestCmap();own=set(g)-set(native.getGlyphOrder())-(set(clones) if K=='Italic' else set())
    was=set(old.getBestCmap());cyr=[c for c in cm if 0x400<=c<0x530];nc=[c for c in cyr if c not in was];sg=[c for c in cm if (c not in was or c in REDRAWN) and c>32 and not 0x400<=c<0x530 and c not in(0x2044,)]
    lat=[c for c in cm if c in was and 'LATIN' in unicodedata.name(chr(c),'') and c<0x180];pu=[ord(c) for c in '0123456789.,:;!?«»„“”()[]–—-№%/*']
    mix=[c for c in map(ord,'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz’ʼ‑₸₽₴′″†‡≈Əə{}&@…') if c in cm]
    J=[(nc,cyr+pu+sg+mix),(cyr+pu+sg+mix,nc),(sg,cyr+pu+lat+sg),(cyr+pu+lat+sg,sg)]
    var={}
    for n in g:var.setdefault(n.split('.')[0],[]).append(n)
    def forms(c):
        n=cm[c];return [n]+[m for m in var.get(n,[]) if m!=n and m.split('.')[1] in('ss01','ss02','ss03','ss04','ss05','ss10','ss11','short','flag','context','alternate','tail_old') and f['glyf'][m].numberOfContours]
    cut={}
    def shp(n):
        if n not in cut:cut[n]=P.shp(n).intersection(Z)
        return cut[n]
    out={};done=set()
    def look(l,r,a,b,lim,cy):
        NEAR,FREE,TOP=lim;u,v=shp(l),shp(r)
        if (l,r) in done or u.is_empty or v.is_empty:return
        done.add((l,r));x=f['hmtx'][l][0]+int(T[ix[l],ix[r]])+(int(X[ix[l],ix[r]]) if cy else 0)
        if v.bounds[0]+x-u.bounds[2]>=NEAR:return
        q=u.distance(translate(v,x,0));ar=u.intersection(translate(v,x,0)).area
        if q>=NEAR or NEAR<10 and ar<.02:return
        d=0
        while u.distance(translate(v,x+d,0))<FREE and d<TOP:d+=2
        out[l,r]=(d if d<TOP else -1,a+b,round(ar),l in own or r in own)
    held=set(old.getGlyphOrder());rev={}
    for c,n in cm.items():rev.setdefault(n,chr(c))
    caps=[c for c in cyr+lat if chr(c).isupper()]+[ord(c) for c in '0123456789']
    for n in g:
        if '.' not in n or n in held or n.split('.')[0] not in cm.values():continue
        base,tail=n.split('.',1);z=rev[base]
        if tail=='srb':near=[(m,chr(c)) for c in cyr+pu+mix for m in forms(c)]
        elif tail=='case':near=[(m,chr(c)) for c in caps for m in forms(c)]+[(m,rev[m.split('.')[0]]) for m in g if m.endswith('.case')]
        else:continue
        for m,c in near:look(n,m,z,c,(4.5,10,130),True);look(m,n,c,z,(4.5,10,130),True)
    for A,B in J:
        for a in A:
            for b in B:
                lim=rule(chr(a),chr(b))
                if not lim:continue
                NEAR,FREE,TOP=lim
                for l in (forms(a) if a>=0x400 or a<65 else [cm[a]]):
                    for r in forms(b):
                        if (l,r) in done:continue
                        done.add((l,r));cy=0x400<=a<0x530 or 0x400<=b<0x530
                        if K=='Italic' and chr(a) in CAPX and chr(b) in CAPX:continue
                        u,v=shp(l),shp(r)
                        if u.is_empty or v.is_empty:continue
                        x=f['hmtx'][l][0]+int(T[ix[l],ix[r]])+(int(X[ix[l],ix[r]]) if cy else 0)
                        if v.bounds[0]+x-u.bounds[2]>=NEAR:continue
                        q=u.distance(translate(v,x,0))
                        ar=u.intersection(translate(v,x,0)).area
                        if q>=NEAR or NEAR<10 and ar<.02:continue
                        d=0
                        while u.distance(translate(v,x+d,0))<FREE and d<TOP:d+=2
                        out[l,r]=(d if d<TOP else -1,chr(a)+chr(b),round(ar),l in own or r in own)
    return out
if __name__=='__main__':
    K,p=sys.argv[1:3];C=json.load(open(R+'data/release-1.120/manifest.json'))['native_cyrillic_clones']
    o=scan(K,p,TTFont(R+f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf'),TTFont(R+f'fonts/ttf/VeryPeriSerif-{K}.ttf'),C)
    json.dump([[l,r,*v] for (l,r),v in o.items()],open(f'clear-{K}.json','w'),ensure_ascii=False)
    print(K,'пар глифов',len(o),'только родные',[(v[1],v[0],v[2]) for v in o.values() if not v[3]]);print(' '.join(f'{v[1]}{v[0]:+d}' for (l,r),v in o.items() if v[3] and '.' not in l+r));print('не раздвинулись',[(v[1],l,r,v[2]) for (l,r),v in o.items() if v[0]<0])
