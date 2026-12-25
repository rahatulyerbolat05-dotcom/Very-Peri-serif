import json,sys,unicodedata
from build26 import *
from space26 import *
import numpy as np
from gp import LO,U
from store import load,save
from settle25 import tails
from text_rules import kerning
NEAR,SCHWA=9.5,'uni018F'
def schwa(K,new,old):
    f=new.s.font;cm=f.getBestCmap();kind={};P={}
    for c,n in cm.items():
        b=unicodedata.normalize('NFD',chr(c))[0]
        if c<0x250 and b in U+LO and n!=SCHWA:kind.setdefault(cm[ord(b)],set()).add(n)
    N,O=(kerning(r.s.font,'latn') for r in(new,old));ix=new.ix;at=lambda M,a,b:new.adv[a]+int(M[ix[a],ix[b]]) if M is N else old.adv[a]+int(M[ix[a],ix[b]])
    for T,letters in(('AA',U),('aA',LO)):
        r=rule(K,T);row=[(cm[ord(x)],SCHWA) for x in letters];t,e=r.predict(new.s,row);u,_=r.predict(old.s,row)
        for (a,b),t,u,e in zip(row,t,u,e):
            d,p=at(N,a,b)-t,at(O,a,b)-u;z=max(float(np.clip(.55*e,2.5,8.)),abs(p)+1.);k=int(round(max(0.,-d-z)))
            if k<4:continue
            for x in kind[a]:
                if at(N,x,b)==at(N,a,b):P[x,b]=k
    return P
def copy(old,P):
    A,B=(old.ix[n] for n in('uni04D8',SCHWA));n=0
    for (a,b),k in list(P.items()):
        x=SCHWA if a=='uni04D8' else a;y=SCHWA if b=='uni04D8' else b
        if (x,y)==(a,b) or (x,y) in P or old.kern[old.ix[a],old.ix[b]]!=old.kern[old.ix[x],old.ix[y]]:continue
        P[x,y]=k;n+=1
    return n
def guard(K,new,old,P):
    marks={n for n,c in new.s.font['GDEF'].table.GlyphClassDef.classDefs.items() if c==3};ink=[n for n in new.s.order if n not in marks and n!='.notdef' and new.s.edge(n).length>0];own=[*NEW[K],SCHWA];n=[];back={TE:LEGS} if K=='Regular' else {}
    for a,b in sorted({(x,y) for x in own for y in ink}|{(x,y) for x in ink for y in own}):
        x=new.at(a,b)+P.get((a,b),0);g=new.gap(a,b,x)
        if g>=NEAR-.4:continue
        p,q=back.get(a,a),back.get(b,b);need=min(NEAR,old.gap(p,q,old.at(p,q)))
        if g>=need-.4:continue
        k=int(np.ceil(reach(new,a,b,x,need)-x));P[a,b]=P.get((a,b),0)+k;n.append((a,b,round(g,1),round(need,1),k))
    return n
def settle(K,new,P,short,bare):
    tail=tails(new.s.font);names=NEW[K];n=0
    for tuck,plain in short.items():
        for a in names:
            v=P.get((a,tuck if a in tail else plain),0)
            for b in(tuck,plain):n+=P.get((a,b),0)!=v;P[a,b]=v
            v=P.get((plain,a),0)
            for b in(tuck,plain):n+=P.get((b,a),0)!=v;P[b,a]=v
    dotted,naked=bare
    for a in names:
        for x,y in(((a,dotted),(a,naked)),((dotted,a),(naked,a))):n+=P.get(x,0)!=P.get(y,0);P[y]=P.get(x,0)
    return n
if __name__=='__main__':
    K,trial,out,*parts=sys.argv[1:];P={}
    for p in parts:
        q=load(p)[K][1];assert not set(q)&set(P);P.update(q)
    new,old=Rows(K,trial),Rows(K,str(REPO/f'data/release-1.125/masters/{K}.ttf'));cfg=json.loads((REPO/'data/release-1.125/manifest.json').read_text());own=set(TTFont(REPO/f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{K}.ttf').getGlyphOrder());E=schwa(K,new,old);assert not set(E)&set(P);P.update(E);c=copy(old,P)
    s=settle(K,new,P,cfg['short_forms'][K],{'Regular':('uni0456','uni0456.dotless'),'Italic':('i','dotlessi')}[K]);g=guard(K,new,old,P);s2=settle(K,new,P,cfg['short_forms'][K],{'Regular':('uni0456','uni0456.dotless'),'Italic':('i','dotlessi')}[K]);P={k:v for k,v in P.items() if v}
    assert not any(a in own and b in own for a,b in P);save(out,{K:({},P)});print(K,'пар',len(P),'с Ə',len(E),'и как у Ә',c,'у и і выровнено',s,s2,'придержано',len(g),g[:60])
