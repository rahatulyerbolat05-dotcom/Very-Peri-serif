import hashlib,json,os,sys,unicodedata
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3]);sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from author_rule import BANDS,Rule,deviations
from outline_rules import beak,drawn,drop,entry,notch,slits,survey
from refined_release import changed,outline
from text_rules import Setter,heights,kerning
D=Path('data/release-1.125');V='1.125';B='1.124';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
new=lambda k:(D/f'masters/{k}.ttf').read_bytes()
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
source=lambda k:Path(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf').read_bytes()
load=lambda b:TTFont(__import__('io').BytesIO(b))
M={k:load(new(k)) for k in S};O={k:load(base(k)) for k in S};N={k:load(source(k)) for k in S}
DRAWN={'Regular':['uni0427','uni042D','uni0431','uni0433','uni0434','uni0436','uni0437','uni043C','uni0493','uni04D8','uni0427_uni0415','uni0453','uni018F','uni0417','uni0497','uni0498','uni0499','uni049C','uni049D','uni049D.ss11','uni04B6','uni04B8','uni04DD','uni04DE','uni04DF','uni04F4'],'Italic':[]}
KEPT={k:{g:g for g in old['kept_forms'][k]} for k in S}
STROKES={'Regular':{'tolerance':old['entry_strokes']['Regular']['tolerance'],'models':{'n':old['entry_strokes']['Regular']['glyphs']}},'Italic':{'tolerance':.3,'models':{}}}
DROPS={'Regular':[['uni0437',[-40,-15,80,110],'three',[0,-15,110,110],4],['uni0431',[280,600,380,760],'f',[200,600,320,760],1.5]],'Italic':[['uni0437',[-40,-15,80,115],'y',[-140,-240,20,-110],7]]}
BEAKS={'area':200,'ends':{'Regular':[['uni042D','top','C',True],['uni042D','bottom','C',True],['uni04D8','top','C',True]],'Italic':[['uni042D','top','C',True],['uni042D','bottom','S',False],['uni04D8','top','C',True]]}}
RULE={'limit':15,'drift':3,'floor':{'Regular':{'AA':9.5,'aa':11,'Aa':11,'aA':11},'Italic':{'AA':10,'aa':11,'Aa':11,'aA':11}},'letters':'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ','apart':{}}
MARKS={'Regular':[['„Д',2],['«У',2],['-З',2],['-Ч',2],['ЬЧ',3],['РУ',3],['БУ',3]],'Italic':[['„Д',2],['-Ч',2],['ЬЧ',3],['РУ',3],['БУ',3]]}
off=lambda f,n,m:max((abs(a-b) for a,b in zip(entry(f,n),entry(f,m))),default=99)
for n in drawn(M['Italic'],N['Italic']):
    if 'uni04' in n and entry(M['Italic'],n):
        m=min('nu',key=lambda q:off(M['Italic'],n,q))
        if off(M['Italic'],n,m)<=.05:STROKES['Italic']['models'].setdefault(m,[]).append(n)
exc={};pairs={};mats={};wide={};sharp={}
for k in S:
    a,b=O[k],M[k];n=len(a.getGlyphOrder());assert b.getGlyphOrder()==a.getGlyphOrder() and a.getBestCmap()==b.getBestCmap()
    x,y=a.getGlyphSet(),b.getGlyphSet();DRAWN[k]=changed(b,a);wide[k]=[g for g in a.getGlyphOrder() if a['hmtx'][g][0]!=b['hmtx'][g][0]];assert all(outline(b,y,t)==outline(a,x,s) and b['hmtx'][t]==a['hmtx'][s] for t,s in KEPT[k].items())
    print(k,'рисунок или ширина',len(DRAWN[k]),'ширина',wide[k],'таблицы, которые изменились',[t for t in a.reader.keys() if a.reader[t]!=b.reader[t]])
    for m,glyphs in STROKES[k]['models'].items():
        for g in glyphs:assert off(b,g,m)<=STROKES[k]['tolerance'],(k,g,off(b,g,m))
        print(k,'вход как у',m,len(glyphs),'не так в',B,sum(off(a,g,m)>STROKES[k]['tolerance'] for g in glyphs))
    for g,d in old['notches'][k].items():assert abs(notch(b,g)-d)<=3,(g,notch(b,g))
    letters=[g for g in drawn(b,N[k]) if 'uni04' in g];sharp[k]={g:[list(q) for q in slits(b,g)] for g in letters if slits(b,g)};print(k,'острых внутренних углов',sum(map(len,sharp[k].values())),'в',B,sum(len(slits(a,g)) for g in letters))
    for g,p,s,q,t in DROPS[k]:u,v,w=drop(b,g,p),drop(N[k],s,q),drop(a,g,p);assert abs(u-v)<=t,(k,g,u,v);print(k,'капля',g,round(w),'→',round(u),'у автора',s,round(v))
    for g,e,s,m in BEAKS['ends'][k]:u=beak(b,g,e,N[k],s,m);assert u<=BEAKS['area'],(k,g,e,u);print(k,'клюв',g,e,round(beak(a,g,e,N[k],s,m)),'→',round(u))
    exc[k]={r:{g:[list(q) for q in v] for g,v in d.items()} for r,d in survey(b,drawn(b,N[k])).items()}
    for r,d in exc[k].items():
        was=old['outline_exceptions'][k][r]
        for g in sorted(set(d)|set(was)):
            if d.get(g)!=was.get(g):print(k,'место контура',r,g,was.get(g),'→',d.get(g))
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);mats[k]={};pairs[k]={}
    for sc in('latn','cyrl'):
        p,q=kerning(a,sc),kerning(b,sc);d=q-p;mats[k][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(q.astype('<i4').tobytes())}
        e=d[np.ix_(ix,ix)];pairs[k][sc]={chr(ch[i])+chr(ch[j]):[int(p[ix[i],ix[j]]),int(q[ix[i],ix[j]])] for i,j in zip(*np.nonzero(e))}
    assert all(pairs[k]['cyrl'].get(w)==v for w,v in pairs[k]['latn'].items())
    pairs[k]={'all_scripts':pairs[k]['latn'],'cyrillic_only':{w:v for w,v in pairs[k]['cyrl'].items() if w not in pairs[k]['latn']}}
line=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def rows_of(d):
    q={}
    for w,v in d.items():q.setdefault(w[0],{})[w]=v
    return '{\n'+',\n'.join(line(v)[1:-1] for _,v in sorted(q.items()))+'\n}' if d else '{}'
kern='{\n'+',\n'.join(f'"{k}":{{'+',\n'.join(f'"{s}":{rows_of(d)}' for s,d in pairs[k].items())+'}' for k in S)+'\n}\n';assert json.loads(kern)==json.loads(json.dumps(pairs));(D/'kerning-changes.json').write_text(kern)
G={k:Setter(new(k)) for k in S};P={k:Setter(base(k)) for k in S}
def settle(rows,f,g):
    keep,loose,known=[],{},0
    for ref,t,words in rows:
        want=f(ref) if isinstance(ref,str) else ref;good=[w for w in words.split() if abs(f(w)-want)<=t];known+=len(words.split())-len(good)
        if good:keep.append([ref,t,' '.join(good)])
        for w in words.split():
            if w not in good:loose.setdefault(t,{})[w]=f(w)
    for t,d in loose.items():
        group=[]
        for w,v in sorted(d.items(),key=lambda q:q[1]):
            if group and v-d[group[0]]>2*t-.6:keep.append([round((d[group[0]]+d[group[-1]])/2,1),t,' '.join(group)]);group=[]
            group.append(w)
        keep.append([round((d[group[0]]+d[group[-1]])/2,1),t,' '.join(group)])
    for ref,t,words in keep:
        want=f(ref) if isinstance(ref,str) else ref
        for w in words.split():assert abs(f(w)-want)<=t,(w,f(w),want)
    count=sum(len(q[2].split()) for q in keep);bad=sum(abs(g(w)-(g(ref) if isinstance(ref,str) else ref))>t for ref,t,words in keep for w in words.split());return keep,count,known,bad
spacing,rows={},{}
for k in S:
    spacing[k],c,moved,bad=settle(old['spacing'][k]+[[round(G[k].gap(w),1),t,w] for w,t in MARKS[k]],G[k].gap,P[k].gap);print(k,'spacing пар',c,'встали по-новому',moved,'не так в',B,bad);rows[k]={}
    for rule,name in(('row','white'),('overhang','overhang'),('tail clearance','clearance'),('under the line','under')):
        if rule in old['rows'][k]:rows[k][rule],c,moved,bad=settle(old['rows'][k][rule],getattr(G[k],name),getattr(P[k],name));print(k,rule,'пар',c,'встали по-новому',moved,'не так в',B,bad)
    RULE['apart'][k]={};author=Setter(source(k))
    for kind in BANDS:
        rule=Rule(author,kind);A,Z=(RULE['letters'] if q=='A' else RULE['letters'].lower() for q in kind);T=[p+q for p in A for q in Z];d=deviations(G[k],rule,T,RULE['floor'][k][kind]);w=deviations(P[k],rule,T,RULE['floor'][k][kind]);far={t:round(v) for t,v in d.items() if abs(v)>RULE['limit']};RULE['apart'][k].update(far);rms=lambda q:round(float(np.sqrt(np.mean(np.square(list(q.values()))))),1)
        print(k,kind,'пар',len(T),'дальше',RULE['limit'],'единиц от правила в',B,sum(abs(v)>RULE['limit'] for v in w.values()),'в',V,len(far),'среднее квадратичное',rms(w),'→',rms(d))
    caps=[chr(c) for c in sorted(M[k].getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(G[k].set(chr(c)))==1];assert all(G[k].gap(a+b)>=old['capital_floor'][k] for a in caps for b in caps)
    for case in old['shaping']:assert [q[0] for q in G[k].set(case['text'],{q.lstrip('-'):q[0]!='-' for q in case['features']},case['language'])]==case['glyphs'][k],(k,case)
    size=old['pixel_heights']
    for px in size['sizes']:
        for key,want in zip(('lowercase','capitals'),size['sizes'][px]):assert all(abs(h-want)<=size['tolerance'] for h in heights(new(k),size[key],int(px)).values()),(k,px,key)
m={**old,'version':V,'date':'2026-12-24','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha(new(k))} for k in S},'new_characters':[],'new_glyphs':{k:[] for k in S},'changed_glyphs':DRAWN,'reoriented_glyphs':{k:[] for k in S},'changed_advances':wide,'entry_strokes':STROKES,'kept_forms':KEPT,
'drops':DROPS,'beaks':BEAKS,'sharp_corners':sharp,'author_rule':RULE,'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':spacing,'rows':rows,'outline_exceptions':exc}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print({k:{s:len(v) for s,v in pairs[k].items()} for k in S},{k:{s:v['changed_pairs'] for s,v in mats[k].items()} for k in S},'манифест',len(t),'пары',len(kern))
