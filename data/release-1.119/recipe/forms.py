from fontTools.pens.ttGlyphPen import TTGlyphPen
from scan import segs
from fix import emit,swap,rounded
def remap(cs,cutx,cuty,dx=-6):
    def f(p):
        x,y=map(float,p);return (x-sum(d for a,d in cutx if x>a)+dx,y-sum(d for a,d in cuty if y>a))
    return [[tuple(f(p) for p in s) for s in c] for c in cs]
def ii(cs):
    out=[]
    def f(p):
        x,y=map(float,p)
        if x>=372 and 590<=y<=631:q=y-210
        elif x>=371 and x<=387 and 520<=y<=545:q=y-187
        elif x<=175 and x>=159 and 175<=y<=195:q=y-42
        elif x<=175 and x>=159 and 88<=y<=125:q=y-20
        elif y>600:q=y-210
        else:q=y
        return (x-sum(d for a,d in TWO if x>a)-6,q)
    return [[tuple(f(p) for p in s) for s in c] for c in cs]
OUT=[(500,4)]
LEFT=[(45,4),(120,3),(205,6),(270,48),(340,6),(420,3)]
TWO=LEFT+OUT
THREE=[(45,4),(120,3),(207,4),(240,9),(270,4),(350,3),(435,4),(466,9),(495,4),(580,3)]
cutsum=lambda c:sum(d for _,d in c)
Y1=[(300,210)];Y2=[(200,107),(520,103)]
def el(cs):
    def f(p):
        x,y=map(float,p)
        if y>600:x,y=x-(3 if x>300 else 0),y-210
        elif x>=190:x=x-(3 if x>300 else 0)
        else:x=x+30-(8 if x>100 else 0)
        return (x-16,y)
    return [[tuple(f(p) for p in s) for s in c] for c in cs]
def make(font):
    S=lambda n:segs(font,n);w=lambda n:font['hmtx'][n][0]
    new={}
    def add(n,cs,adv):emit(font,n,cs,adv);new[n]=1
    add('uni043F.ss11',remap(S('uni041F'),TWO,Y1),w('uni041F')-cutsum(TWO)-12)
    add('uni043D.ss11',remap(S('uni041D'),TWO,Y2),w('uni041D')-cutsum(TWO)-12)
    add('uni04A3.ss11',remap(S('uni04A2'),LEFT,Y2),w('uni04A2')-cutsum(LEFT)-10)
    add('uni0446.ss11',remap(S('uni0426'),LEFT,Y1),w('uni0426')-cutsum(LEFT)-10)
    add('uni0448.ss11',remap(S('uni0428'),THREE+[(660,4)],Y1),w('uni0428')-cutsum(THREE)-16)
    add('uni0449.ss11',remap(S('uni0429'),THREE,Y1),w('uni0429')-cutsum(THREE)-10)
    i=ii(S('uni0418'));add('uni0438.ss11',i,w('uni0418')-cutsum(TWO)-12)
    k=drop(0,(w('uni0418')-cutsum(TWO)-12)/2,577,1.07,False);add('uni0439.ss11',i+[k],w('uni0418')-cutsum(TWO)-12)
    add('uni043B.ss11',el(S('uni041B')),396)
    q=next(c for c in[segs(font,'uni043B.ss11')]);foot=[(round(a[0][0],1),round(a[0][1],1)) for c in q for a in c]
    swap(font,'uni043B.ss11',[((95,60),(104,36),(90,46)),((55.5,36),(64,60),(56.4,38))])
    add('uni0434.ss11',rounded(S('uni0434.ss07')),w('uni0434.ss07'))
    return new
def drop(slant,mid,low,w,flip):
    h=[((-104,22),(-104,-36),(-60,-78),(0,-78)),((0,-78),(60,-78),(104,-36),(104,22)),((104,22),(104,35),(95,44),(82,44)),((82,44),(69,44),(60,35),(60,22)),((60,22),(60,6),(71,-4),(66,-20)),((66,-20),(59,-42),(32,-51),(0,-51)),((0,-51),(-32,-51),(-59,-42),(-66,-20)),((-66,-20),(-71,-4),(-60,6),(-60,22)),((-60,22),(-60,35),(-69,44),(-82,44)),((-82,44),(-95,44),(-104,35),(-104,22))]
    cy=low+78*w
    r=[tuple((mid+x*w+slant*y*w,cy+y*w) for x,y in s) for s in h]
    return [tuple(reversed(s)) for s in reversed(r)] if flip else r
