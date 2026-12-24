import json,math
from geo import *
from fontTools.ttLib.tables import otTables as ot
from text_rules import kerning
D=REPO/'data/release-1.121/masters'
def lookup(X,o,flag):
    l=ot.Lookup();l.LookupType=2;l.LookupFlag=flag;s=ot.PairPos();s.Format=1;s.ValueFormat1=4;s.ValueFormat2=0
    s.Coverage=ot.Coverage();rows=[i for i in range(len(o)) if X[i].any()];s.Coverage.glyphs=[o[i] for i in rows];s.PairSet=[]
    for i in rows:
        q=ot.PairSet();q.PairValueRecord=[]
        for j in np.nonzero(X[i])[0]:
            r=ot.PairValueRecord();r.SecondGlyph=o[j];v=ot.ValueRecord();v.XAdvance=int(X[i,j]);r.Value1=v;q.PairValueRecord.append(r)
        q.PairValueCount=len(q.PairValueRecord);s.PairSet.append(q)
    s.PairSetCount=len(s.PairSet);l.SubTable=[s];l.SubTableCount=1;return l
FLAT='уүұўӳжҗӝгґҕғмхҳчҷҹӵъҡд';FORMS=('ss07','ss08','ss11')
YS=np.arange(1,510,7.)
TAIL='қңщцҷҳҗ';SIGN=(',','.',';',':','…','‚','„')
def low(w,l,r,x):
    z=box(-5000,-300,9000,-15);a,b=w.shp(l).intersection(z),w.shp(r).intersection(z)
    return b.bounds[0]+x-a.bounds[2]
def ghe(w,M,ix):
    hm=w.f['hmtx'];out={};cm=w.cm
    names=[cm[ord(c)] for c in FLAT if ord(c) in cm];names+=[n for n in w.o if '.' in n and n.split('.',1)[1] in FORMS and (n.split('.')[0] in names or n=='uni0442.ss08')]
    for G in 'ГҒЃ':
        g=cm[ord(G)];a=w.shp(g);over=lambda n:hm[g][0]+int(M[ix[g],ix[n]])+w.shp(n).bounds[0]-a.bounds[2]
        aim=round(over(cm[ord('о')]))+2
        for n in names:
            d=round(aim-over(n))
            if n in('uni0434.ss07','uni0434.ss11'):d=round(aim-over(cm[ord('д')]))
            if d>0:out[g,n]=d
    return out
def tails(w,M,ix,aim=66):
    hm=w.f['hmtx'];out={};cm=w.cm
    for c in TAIL:
        t=cm[ord(c)];x=hm[t][0]+int(M[ix[t],ix['comma']]);d=round(aim-low(w,t,'comma',x))
        if d>0:
            for s in SIGN:out[t,cm[ord(s)]]=d
        for s,near,free in((')',55,68),(']',55,68),('}',55,68),('/',40,50)):
            n=cm[ord(s)];x=hm[t][0]+int(M[ix[t],ix[n]]);k=0;gap=lambda k:w.shp(t).distance(translate(w.shp(n),x+k,0))
            if gap(0)<near:
                while gap(k)<free:k+=1
                out[t,n]=k
    return out
ROW={'Regular':{'оөӧеёѐӗсєҫф':154,'аӑӓӕ':160,'д':158,'жҗӝӂхҳ':163,'уүұўӯӱӳ':166,'м':160,'птр':180,'гґғҕѓ':170,'ъҡ':170,'э':153,'я':141,'зҙӟ':130,'ә':137,'љл':112,'кќқҝ':183},
'Italic':{'оөӧсєҫф':181,'еёѐӗ':180,'аӑӓӕ':173,'дәѕ':187,'влљ':188,'мьнт':192,'хҳэ':183,'я':185,'б':195,'ъҡ':191,'р':205,'гґѓҕ':184,'ж':196}}
SHAPE={'uni0442.ss08':170,'uni0434.ss07':112,'uni0434.ss11':112}
def edges(w,n,tan):
    if n not in w.e:
        z=w.shp(n);l=np.full(len(YS),np.nan);r=np.full(len(YS),np.nan)
        for i,y in enumerate(YS):
            q=z.intersection(box(-5000,y-.5,9000,y+.5))
            if not q.is_empty:l[i],r[i]=q.bounds[0]-y*tan,q.bounds[2]-y*tan
        w.e[n]=l,r
    return w.e[n]
def white(w,a,b,x,tan,cap=60):
    r=edges(w,a,tan)[1];m=np.nanmax(r);r=np.where(np.isnan(r),m-250,np.maximum(r,m-250));l=edges(w,b,tan)[0]+x;q=np.nanmin(l);l=np.where(np.isnan(l),q+cap,np.minimum(l,q+cap))
    return float(np.mean(np.clip(l-r,-40,None)))
def urow(w,M,ix,K,near=25,step=6):
    w.e={};hm=w.f['hmtx'];cm=w.cm;tan=math.tan(math.radians(13)) if K=='Italic' else 0;T={cm[ord(c)]:v for s,v in ROW[K].items() for c in s if ord(c) in cm};out={}
    for c in 'УЎӮӰӲ':
        u=cm[ord(c)]
        for n in w.o:
            b=n.split('.')[0]
            if b not in T:continue
            x=hm[u][0]+int(M[ix[u],ix[n]]);d=round(SHAPE.get(n,T[b])-white(w,u,n,x,tan));gap=lambda d:w.shp(u).distance(translate(w.shp(n),x+d,0))
            while d<0 and gap(d)<near:d+=1
            if abs(d)>=step:out[u,n]=d
    return out
def apply(f,P):
    o=f.getGlyphOrder();ix={n:i for i,n in enumerate(o)};g=f['GPOS'].table;L=g.LookupList.Lookup
    ks=[r.Feature.LookupListIndex for r in g.FeatureList.FeatureRecord if r.FeatureTag=='kern'];last=ks[0][-1];assert all(k[-1]==last for k in ks) and len(L)==last+1
    s=L[last].SubTable;assert len(s)==1 and s[0].LookupType==2 and s[0].Format==1;A=np.zeros((len(o),len(o)),np.int32)
    for l,ps in zip(s[0].Coverage.glyphs,s[0].PairSet):
        for r in ps.PairValueRecord:A[ix[l],ix[r.SecondGlyph]]=r.Value1.XAdvance
    n=int(np.count_nonzero(A))
    for (l,r),d in P.items():A[ix[l],ix[r]]+=d
    L[last]=lookup(A,o,L[last].LookupFlag);return n,int(np.count_nonzero(A))
if __name__=='__main__':
    log={}
    for K,make in(('Regular',ghe),('Italic',tails)):
        raw=(D/f'{K}.ttf').read_bytes();w=W(raw);ix={n:i for i,n in enumerate(w.o)};M=kerning(w.f,'cyrl');P=make(w,M,ix);Q=urow(w,M,ix,K);assert not set(P)&set(Q);P|=Q
        f=TTFont(io.BytesIO(raw));f.recalcTimestamp=False;print(K,'пар',len(P),'записей в таблице',apply(f,P));f.save(f'm-{K}.ttf')
        g=TTFont(f'm-{K}.ttf');N=kerning(g,'cyrl');E=kerning(g,'latn')-kerning(w.f,'latn');d=N-M;assert {(w.o[i],w.o[j]):int(d[i,j]) for i,j in zip(*np.nonzero(d))}==P and (E==d).all()
        same=[t for t in g.keys() if t not in('GlyphOrder','GPOS','head') and g.getTableData(t)!=w.f.getTableData(t)];print('  другие таблицы изменены:',same);log[K]=[[l,r,v] for (l,r),v in P.items()]
        rev={n:chr(c) for c,n in w.cm.items()};nm=lambda n:rev[n.split('.')[0]]+('.'+n.split('.',1)[1] if '.' in n else '');print('  ',' '.join(f'{nm(l)}{nm(r)}{v:+d}' for (l,r),v in P.items()))
    json.dump(log,open('delta22.json','w'),ensure_ascii=False)
