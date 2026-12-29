import json,sys
from build27 import *
from store27 import dots,table,write
from fontTools.misc.xmlWriter import XMLWriter
import text_rules
from text_rules import kerning
def one(f,i):
    keep=text_rules.scripts;text_rules.scripts=lambda _:{'x':[i]}
    try:return kerning(f,'x')
    finally:text_rules.scripts=keep
def shape(f,n):
    g=f['glyf'][n]
    if g.isComposite():return 'parts',[[c.glyphName,c.x,c.y,c.flags&0x1604] for c in g.components]
    if g.numberOfContours<=0:return 'rings',[]
    c,e,t=g.getCoordinates(f['glyf']);s=[0,*[i+1 for i in e]];p=[(x,y,k&1) for (x,y),k in zip(c,t)];return 'rings',[p[a:b] for a,b in zip(s,s[1:])]
def xml(f,l):
    b=io.StringIO();w=XMLWriter(b,newlinestr='');[s.toXML(w,f) for s in l.SubTable];return b.getvalue()
def dump(l,f):
    t=real(l);d={'flag':l.LookupFlag}
    if t[0].LookupType==1:assert len(t)==1;d['swap']=dict(sorted(t[0].mapping.items()))
    elif t[0].LookupType==6 and all(s.Format==3 for s in t):d['chain']=[[[' '.join(sorted(c.glyphs)) for c in s.BacktrackCoverage],[' '.join(sorted(c.glyphs)) for c in s.InputCoverage],[' '.join(sorted(c.glyphs)) for c in s.LookAheadCoverage],[[r.SequenceIndex,r.LookupListIndex] for r in s.SubstLookupRecord]] for s in t]
    else:return {'flag':l.LookupFlag,'type':t[0].LookupType,'text':xml(f,l)}
    return d
def bearings(f,i):
    if i is None:return {}
    s,=real(f['GPOS'].table.LookupList.Lookup[i]);v=lambda a,b:s.Class1Record[a].Class2Record[b].Value1.XAdvance or 0;Z={n:[-v(0,s.ClassDef2.classDefs.get(n,0)),-v(s.ClassDef1.classDefs.get(n,0),0)] for n in s.Coverage.glyphs};assert v(0,0)==0;return {n:z for n,z in Z.items() if any(z)}
def collect(K,path):
    a,b=TTFont(MASTERS/f'{K}.ttf'),TTFont(path);moved=bearings(b,PLACE[K]['sides']);A,B=a.getGlyphOrder(),b.getGlyphOrder();assert B[:len(A)]==A;old=set(A);P=PLACE[K];S={}
    for n in B:
        k,v=shape(b,n);adv=b['hmtx'][n][0]
        if n in old:
            k0,v0=shape(a,n)
            if (k,v)==(k0,v0) and adv==a['hmtx'][n][0]:continue
            if k==k0=='rings' and [len(r) for r in v]==[len(r) for r in v0]:
                d={(x-p,y-q,m-w) for r,s in zip(v,v0) for (x,y,m),(p,q,w) in zip(r,s)}
                if len(d)==1 and (z:=d.pop())[1:]==(0,0):S[n]={'advance':adv,'by':z[0]};continue
        S[n]={'advance':adv,k:dots(v) if k=='rings' else v}
    cm,was=b.getBestCmap(),a.getBestCmap();codes={}
    for c in sorted(cm):
        if was.get(c)!=cm[c]:codes.setdefault(cm[c],[]).append(f'{c:04X}')
    kinds=b['GDEF'].table.GlyphClassDef.classDefs;assert all(kinds.get(n)==a['GDEF'].table.GlyphClassDef.classDefs.get(n) for n in A)
    G,H=a['GSUB'].table,b['GSUB'].table;x,y=[dump(l,a) for l in G.LookupList.Lookup],[dump(l,b) for l in H.LookupList.Lookup];new={i:d for i,d in enumerate(y) if i>=len(x) or x[i]!=d};assert all('type' not in d for d in new.values())
    F,E=G.FeatureList.FeatureRecord,H.FeatureList.FeatureRecord;feats,extra={},[];k=0
    for i,r in enumerate(E):
        if k<len(F) and F[k].FeatureTag==r.FeatureTag:
            if F[k].Feature.LookupListIndex!=r.Feature.LookupListIndex:feats[r.FeatureTag]=r.Feature.LookupListIndex
            k+=1
        else:extra.append({'tag':r.FeatureTag,'lookups':r.Feature.LookupListIndex,'systems':[[s.ScriptTag,t] for s in H.ScriptList.ScriptRecord for t,q in[('dflt',s.Script.DefaultLangSys)]+[(x.LangSysTag.strip(),x.LangSys) for x in s.Script.LangSysRecord] if q and i in q.FeatureIndex]})
    assert k==len(F)
    base=[one(b,i) for i in P['base']];M=np.concatenate(base,1);N=np.concatenate([m.T for m in base],1);m=len(A);rows,cols={},{}
    for i in range(m):rows.setdefault(M[i].tobytes(),A[i]);cols.setdefault(N[i].tobytes(),A[i])
    twins={}
    for i in range(m,len(B)):
        r,c=M[i],N[i];first=rows.get(r.tobytes()) if r.any() else '';second=cols.get(c.tobytes()) if c.any() else ''
        if first is None or second is None:
            k=[[n for n in A if n.split('.')[0]==B[i].split('.')[0]][:1] or ['']][0][0];first=k if first is None else first;second=k if second is None else second
        twins[B[i]]=[first or None,second or None]
    an=lambda r:[None if q is None else [q.XCoordinate,q.YCoordinate] for q in r.BaseAnchor];anchors={}
    for i,(l,k) in enumerate(zip(a['GPOS'].table.LookupList.Lookup,b['GPOS'].table.LookupList.Lookup)):
        s,t=real(l),real(k)
        if s[0].LookupType==4:
            (s,),(t,)=s,t;w=dict(zip(s.BaseCoverage.glyphs,map(an,s.BaseArray.BaseRecord)));z=dict(zip(t.BaseCoverage.glyphs,map(an,t.BaseArray.BaseRecord)));assert set(w)<=set(z);anchors[str(i)]={n:v for n,v in z.items() if w.get(n)!=v}
    Q=kerning(b,'cyrl')-kerning(b,'latn');cy={(B[i],B[j]):int(Q[i,j]) for i,j in zip(*np.nonzero(Q))}
    out={'glyphs':{'shapes':S,'codes':codes,'kinds':{n:kinds[n] for n in B if n not in old and kinds.get(n,1)!=1}},'rules':{'lookups':{str(i):d for i,d in sorted(new.items())},'features':feats,'extra':extra},'spacing':{'sides':moved,'twins':twins,'anchors':anchors,'cyrillic':table(cy),'pairs':{}}}
    f=make(K,*[json.loads(json.dumps(out[k])) for k in('glyphs','rules','spacing')],last=False);D=kerning(b,'latn')-kerning(f,'latn');out['spacing']['pairs']=table({(B[i],B[j]):int(D[i,j]) for i,j in zip(*np.nonzero(D))});print(K,'контуров',len(S),'сдвинуто',sum('by' in d for d in S.values()),'правил',len(new),'поля',len(moved),'пар',int(np.count_nonzero(D)),'строк в файле',len(out['spacing']['pairs']),'в кириллице',len(cy),'якорей',{i:len(v) for i,v in anchors.items()});return out
if __name__=='__main__':
    R,I=sys.argv[1:3];Z={'Regular':collect('Regular',R),'Italic':collect('Italic',I)}
    for k in('glyphs','rules','spacing'):write(HERE/f'{k}27.json',{K:z[k] for K,z in Z.items()})
