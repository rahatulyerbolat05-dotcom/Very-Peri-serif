import hashlib,json,os,sys,unicodedata
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3]);sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from author_rule import BANDS,Rule,deviations
from outline_rules import arm,beak,drawn,drop,entry,notch,slits,survey,wide
from refined_release import changed,outline
from text_rules import Setter,heights,kerning,points
D=Path('data/release-1.126');V='1.126';B='1.125';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
new=lambda k:(D/f'masters/{k}.ttf').read_bytes()
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
source=lambda k:Path(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf').read_bytes()
load=lambda b:TTFont(__import__('io').BytesIO(b))
M={k:load(new(k)) for k in S};O={k:load(base(k)) for k in S};N={k:load(source(k)) for k in S}
TE,LEGS='uni0442','uni0442.ss08'
KEPT={'Regular':{**old['kept_forms']['Regular'],LEGS:TE},'Italic':dict(old['kept_forms']['Italic'])}
MOVED={'Regular':{TE:{'source':LEGS,'shift':18,'advance':326}},'Italic':{}}
WIDTHS={'Regular':{'whole':[['uni0414','A',.9,1.05],['uni04D8','C',.98,1.13]],'arms':[['uni042A',446,'T',360,.71,.97]]},'Italic':{'whole':[['uni0414','A',.87,1.08],['uni04D8','C',1.,1.06]],'arms':[['uni042A',446,'T',360,.73,.93]]}}
LABELS={'Regular':{'ss08':'Three-legged Cyrillic te'},'Italic':{}}
STROKES=json.loads(json.dumps(old['entry_strokes']));STROKES['Regular']['models']['n']=[LEGS if g==TE else g for g in STROKES['Regular']['models']['n']]
RULE={**old['author_rule'],'apart':{}}
PAIRS=[['-т',6,'т- т– т—'],['.т',6,'т. т… …т'],[',т',6,'т,'],['«т',6,'т»'],['‹т',6,'т›'],['(т',6,'т)'],['+т',6,'т+']]
FIRM={'Regular':'те ет то от та ат тс ст ти ит тн нт ту ут тү үт тұ ұт тк кт қт тх хт тт гт ғт ть ты тр рт тв тя тө өт тә әт ті іт лт Гт Ғт Тт Ет Ст От Ат Эт т: т; т! т? т" “т т“ 5т т5 ӘД ДӘ КӘ ӘН НӘ СӘ ӘЛ ӘР ГД ОД ДА ДЪ ОБ БЪ СЪ ЪЕ -Ъ «Ъ .Ъ ”Ә "Ә -Д','Italic':'ӘД ДӘ КӘ ӘН НӘ СӘ ӘЛ ӘР ГД ОД ДА ДЪ БЪ СЪ ЪЕ -Ъ «Ъ .Ъ ”Ә "Ә -Д'}
CASES=[{'text':'тот','features':[],'language':'ru','glyphs':{'Regular':[TE,'uni043E',TE],'Italic':[TE,'o',TE]}},{'text':'тот','features':['ss08'],'language':'kk','glyphs':{'Regular':[LEGS,'uni043E',LEGS],'Italic':[TE,'o',TE]}},{'text':'т','features':['ss11'],'language':'ru','glyphs':{'Regular':[TE],'Italic':[TE]}},{'text':'т','features':['ss08','ss11'],'language':'ru','glyphs':{'Regular':[LEGS],'Italic':[TE]}},{'text':'тот','features':[],'language':'bg','glyphs':{'Regular':[LEGS,'uni043E',LEGS],'Italic':[TE,'o',TE]}},{'text':'т','features':['ss08'],'language':'sr','glyphs':{'Regular':[LEGS],'Italic':['uni0442.srb']}}]
off=lambda f,n,m:max((abs(a-b) for a,b in zip(entry(f,n),entry(f,m))),default=99)
exc={};pairs={};mats={};wider={};sharp={};DRAWN={}
for k in S:
    a,b=O[k],M[k];assert b.getGlyphOrder()==a.getGlyphOrder() and a.getBestCmap()==b.getBestCmap()
    x,y=a.getGlyphSet(),b.getGlyphSet();DRAWN[k]=changed(b,a);wider[k]=[g for g in a.getGlyphOrder() if a['hmtx'][g][0]!=b['hmtx'][g][0]];assert all(outline(b,y,t)==outline(a,x,s) and b['hmtx'][t]==a['hmtx'][s] for t,s in KEPT[k].items())
    for g,q in MOVED[k].items():assert points(b,g)==[(u+q['shift'],v,o) for u,v,o in points(a,q['source'])] and b['hmtx'][g]==(q['advance'],a['hmtx'][q['source']][1]+q['shift'])
    print(k,'рисунок или ширина',DRAWN[k],'ширина',{g:(a['hmtx'][g][0],b['hmtx'][g][0]) for g in wider[k]},'таблицы, которые изменились',[t for t in a.reader.keys() if a.reader[t]!=b.reader[t]])
    for g,s,lo,hi in WIDTHS[k]['whole']:u,v=wide(b,g)/wide(N[k],s),wide(a,g)/wide(N[k],s);assert lo<=u<=hi<v;print(k,'ширина',g,'к',s,round(v,2),'→',round(u,2),'обычно',lo,hi)
    for g,y1,s,y2,lo,hi in WIDTHS[k]['arms']:u,v=arm(b,g,y1)/arm(N[k],s,y2),arm(a,g,y1)/arm(N[k],s,y2);assert lo<=u<=hi<v;print(k,'козырёк',g,'к',s,round(v,2),'→',round(u,2),'обычно',lo,hi)
    for m,glyphs in STROKES[k]['models'].items():
        for g in glyphs:assert off(b,g,m)<=STROKES[k]['tolerance'],(k,g,off(b,g,m))
    for g,d in old['notches'][k].items():assert abs(notch(b,g)-d)<=3,(g,notch(b,g))
    letters=[g for g in drawn(b,N[k]) if 'uni04' in g];sharp[k]={g:[list(q) for q in slits(b,g)] for g in letters if slits(b,g)}
    for g in sorted(set(sharp[k])|set(old['sharp_corners'][k])):
        if sharp[k].get(g)!=old['sharp_corners'][k].get(g):print(k,'острый угол',g,old['sharp_corners'][k].get(g),'→',sharp[k].get(g))
    for g,p,s,q,t in old['drops'][k]:assert abs(drop(b,g,p)-drop(N[k],s,q))<=t
    for g,e,s,m in old['beaks']['ends'][k]:assert beak(b,g,e,N[k],s,m)<=old['beaks']['area'],(k,g,e)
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
    if k=='Regular':
        for ref,t,words in PAIRS:
            for w in words.split():assert abs(G[k].gap(w)-G[k].gap(ref))<=t,(ref,w,G[k].gap(ref),G[k].gap(w))
    seen={w for _,_,q in old['spacing'][k] for w in q.split()};firm={}
    for w in FIRM[k].split():
        if w not in seen:firm.setdefault(round(G[k].gap(w)),[]).append(w)
    more=[[g,2,' '.join(w)] for g,w in sorted(firm.items())]
    spacing[k],c,moved,bad=settle(old['spacing'][k]+(PAIRS if k=='Regular' else [])+more,G[k].gap,P[k].gap);print(k,'spacing пар',c,'встали по-новому',moved,'не так в',B,bad);rows[k]={}
    for rule,name in(('row','white'),('overhang','overhang'),('tail clearance','clearance'),('under the line','under')):
        if rule in old['rows'][k]:rows[k][rule],c,moved,bad=settle(old['rows'][k][rule],getattr(G[k],name),getattr(P[k],name));print(k,rule,'пар',c,'встали по-новому',moved,'не так в',B,bad)
    RULE['apart'][k]={};author=Setter(source(k))
    for kind in BANDS:
        rule=Rule(author,kind);A,Z=(RULE['letters'] if q=='A' else RULE['letters'].lower() for q in kind);T=[p+q for p in A for q in Z];d=deviations(G[k],rule,T,RULE['floor'][k][kind]);w=deviations(P[k],rule,T,RULE['floor'][k][kind]);far={t:round(v) for t,v in d.items() if abs(v)>RULE['limit']};RULE['apart'][k].update(far);rms=lambda q:round(float(np.sqrt(np.mean(np.square(list(q.values()))))),1);was={t for t,v in w.items() if abs(v)>RULE['limit']}
        print(k,kind,'пар',len(T),'дальше',RULE['limit'],'единиц от правила в',B,len(was),'в',V,len(far),'среднее квадратичное',rms(w),'→',rms(d),'новые',{t:far[t] for t in far if t not in was},'ушли',sorted(was-set(far)))
    caps=[chr(c) for c in sorted(M[k].getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(G[k].set(chr(c)))==1];assert all(G[k].gap(a+b)>=old['capital_floor'][k] for a in caps for b in caps)
    size=old['pixel_heights']
    for px in size['sizes']:
        for key,want in zip(('lowercase','capitals'),size['sizes'][px]):assert all(abs(h-want)<=size['tolerance'] for h in heights(new(k),size[key],int(px)).values()),(k,px,key)
shaping=json.loads(json.dumps(old['shaping']))
for case in shaping:case['glyphs']['Regular']=[{TE:LEGS,LEGS:TE}.get(g,g) for g in case['glyphs']['Regular']]
shaping+=CASES
for k in S:
    for case in shaping:
        found=[q[0] for q in G[k].set(case['text'],{q.lstrip('-'):q[0]!='-' for q in case['features']},case['language'])];assert found==case['glyphs'][k],(k,case,found)
m={**old,'version':V,'date':'2026-12-25','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha(new(k))} for k in S},'new_characters':[],'new_glyphs':{k:[] for k in S},'changed_glyphs':DRAWN,'reoriented_glyphs':{k:[] for k in S},'changed_advances':wider,'entry_strokes':STROKES,'kept_forms':KEPT,'moved_forms':MOVED,'widths':WIDTHS,'feature_names':LABELS,
'sharp_corners':sharp,'author_rule':RULE,'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':spacing,'rows':rows,'shaping':shaping,'outline_exceptions':exc}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print({k:{s:len(v) for s,v in pairs[k].items()} for k in S},{k:{s:v['changed_pairs'] for s,v in mats[k].items()} for k in S},'манифест',len(t),'пары',len(kern))
