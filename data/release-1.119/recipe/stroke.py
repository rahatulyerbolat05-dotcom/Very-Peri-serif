from fontTools.ttLib import TTFont
from scan import segs
from fix import emit,near
from soften import soften,union
def path(start,items):
    o=[];p=start
    for i in items:
        i=tuple(i);o.append((p,)+i);p=i[-1]
    if p!=start:o.append((p,start))
    return [o]
def cutrun(c,a,b):
    i=next(i for i,s in enumerate(c) if near(s[0],a));c=c[i:]+c[:i];j=next(j for j,s in enumerate(c) if near(s[-1],b));return [s[1:] for s in c[:j+1]]
def zhe(f,ball):
    c=segs(f,'uni0436')[0];d=lambda pts,x,y=0:[tuple((p[0]+x,p[1]+y) for p in s) for s in pts]
    X=segs(f,'x')[0]
    entry=[((180,474),(153,436)),((130,404),(116,332)),((113,319),(103,319)),((89,319),(92,337)),((104,406),(125.5,445)),((147,484),(171.5,500)),((196,516),(217,516))]
    start=(338,312)
    if ball:
        a=cutrun(c,start,(170,33))+[((122,-9),(96,-9)),((66,-10),)]+d(cutrun(X,(33,-10),(78,46)),33)+[((138,46),(176,125))]
    else:a=cutrun(c,start,(176,125))
    a+=cutrun(c,(176,125),(245,387))+[((242,430),(234,452)),((226,474),(210,474))]+entry+cutrun(c,(217,516),(490,402))
    if ball:
        a+=[((526,454),(563,485)),((600,516),(620,516)),((642,516),)]+d(cutrun(X,(406,516),(363,460)),236)+[((584,460),(565,437)),((546,415),(529,378)),((511,336),(494,284))]+cutrun(c,(494,284),start)
    else:a+=cutrun(c,(490,402),start)
    emit(f,'uni0436',path(start,a),f['hmtx']['uni0436'][0])
def em(f,drop):
    c=segs(f,'uni043C')[0]
    if drop:
        start=(20,-9);a=[((-6,-9),(-6,32)),((-6,118),(35,240)),((70,350),(110,452))]+cutrun(c,(110,452),(211,440))
        leg=[((98,335),(71,222)),((49,130),(47,72)),((47,66),(48,34)),((50,-9),(20,-9))]
    else:
        start=(0,0);a=[((-5,0),(-7,2)),((-9,5),(-7,12)),((45,235),(110,452))]+cutrun(c,(110,452),(211,440))
        leg=[((77,240),(22,11)),((20,0),(10,0)),((0,0),)]
    a+=[((228,250),(228,55))]+cutrun(c,(228,55),(237,53))+[((312,216),(360,412))]+cutrun(c,(360,412),(468,467))+[((384,99),)]+[((373,62),(386,52))]+cutrun(c,(386,52),(403,463))+[((402,464),(400.5,464.5)),((399,465),(397.5,464.5)),((396,464),(396,462)),((340,238),(253,44))]+cutrun(c,(253,44),(162,62))+[((160,258),(145,454))]+leg
    emit(f,'uni043C',path(start,a),f['hmtx']['uni043C'][0])
def tidy(f):
    for n in('uni0436','uni043C'):emit(f,n,soften(union(f,n),11.8,8.1)[0],f['hmtx'][n][0])
if __name__=='__main__':
    for v in(1,2):
        f=TTFont('VeryPeriSerifT1124-Italic.ttf');zhe(f,v==1);em(f,v==1);tidy(f);f.save(f'stroke{v}.ttf')
