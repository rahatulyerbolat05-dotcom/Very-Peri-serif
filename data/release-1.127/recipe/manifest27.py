import collections,hashlib,io,itertools,json,os,sys,unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3]);sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from author_rule import BANDS,Rule,deviations
from neighbour_rules import Neighbours
from check_refined import instructions
from hint27 import BROKEN
from outline_rules import arm,beak,drawn,drop,entry,notch,shift,slits,survey,wide
from refined_release import changed,outline
from text_rules import Setter,distances,heights,kerning,points,signed_area
D=Path('data/release-1.127');V='1.127';B='1.126';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
new=lambda k:(D/f'masters/{k}.ttf').read_bytes()
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
source=lambda k:Path(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf').read_bytes()
load=lambda b:TTFont(io.BytesIO(b))
LOWER='абвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі';UPPER=LOWER.upper()
FIRM=('ен то не ме ан на ар да ке ай по ол ст но ал ер де ын ді ть ін қа ің ла та ға те сы ды ет ра ни із ма ро пр ты нд го ба ко от ка ың он сі ли се во чт ит ге эт ны жа мо ір ті ор бі ва ов ні ос ак мы ас ре ім ес ел ат ог ри рі за же бо ам ом ақ ек ем од ве ағ мі бы че до лд ым са ль лы об ыр ло ил бе ой ти ыз ей ся хо ле вы ры сл ад ож ин ып шы вс ег жо ви ав ди кі зд рд кө йд ық им оқ ұр оч зн аз ед еб ае ыс сь мн тр тт шь ші қт ғы ня ск ну тв йт ңд ис лм ау со ду ыл іл бұ қы қо іс еш ми ап па лі уд әр му ое аю ру йы ок мд ша гі сп зі ид из ұл ше чи лу ча іп дн ик уж ңі ки си аң пе гд ие ік еп уы өз жи жн рм лғ ош өр ив кт йм ут рс тс ығ қс ум ля ку бу бя нь тұ ят аш ең лю аж ха их рг йл ңы оз ьс ез уч ия кр ту ый нн би аб рт св ои ая рл үр тү ши йс ьн өт оп ич иш га ее '
'Не По Ке Ме Қа На Жа Пр Ба Чт Бі Эт Се Бо Ол Ты Ма Он Де Ал Мо Та Кө За Бы Жо Те Ка Да Вы Бе То Ко Вс До Бұ Қо Хо Ра Со Но Ай Са От Же Сі Мн Во Мы Зн Ва Шы Го Ни Тұ Ес Ст Ем Ос Ад Сл Ве Кі Өз Че Ск Тү Ну Об Иә Бу Құ Сп Ек Св Ха Өт Кү Іс Ег Из Ед Бә Жұ Жү Ау Әк Ой Дә Ми Үш Ду Пе Па Ар Ен Қы Ви Ғо Лю Зд Еш См Ша Ті Од Тв Мү Ре Ли '
'Қу Ху щук цуг ңук').split()
FIRM=[t for t in FIRM if len(t)==2]
CASES=['кн','кт','кб','къ','қт','қн','тт','ттт','нт','ут','үт','ұт','хт','жт','ин','цн','ын','лн','мн','Кн','Хн','кл','тл','аттракцион','қатты','ку\u0301','т\u0301т','у\u0301т']
FORMS=[('кн',[],'sr'),('кн',['ss11'],'ru'),('тт',[],'bg'),('тт',[],'sr'),('ин',[],'mk'),('қт',['ss09'],'kk'),('ңң',['ss09'],'kk'),('кн',['-calt'],'ru'),('тт',['-calt'],'ru'),('ғү',[],'kk'),('ғг',['ss04'],'kk'),('ӄӈӆӷ',[],'ckt'),('ѣѳѵ',[],'ru'),('ӆ',['ss11'],'ru')]
MORE={'lowercase':'ӄӈӆӷѳѵԛԝӓӛӫ','capitals':'ӃӇӅӶѲѴѢԚԜ'}
RULE={**old['author_rule'],'apart':{}}
TAILED='қңцщҳҷҗҫҙҡҝҥҵӆӄӈӷдџҚҢЦЩҲҶҖҪҘҠҜҤҴӅӃӇӶДЏ'
TAILS={'letters':{k:TAILED for k in S},'descenders':{'hook':'уўӯӱӳ','stem':'рцщңқдфҷҳҗӆүұ','je':'ј'},'floors':{'hook':32,'stem':24,'je':17}}
OTHER={'letters':'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz','floor':6}
HOOKED=old['short_form_texts']+['Җуан','Ҳуқуқ','Ӄу','ҷуфт','щучка','щукт','цут']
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
def study(k):
    say=lambda *q:print(k,*q);m={};a,b,N=load(base(k)),load(new(k)),load(source(k));size=len(a.getGlyphOrder())
    assert b.getGlyphOrder()[:size]==a.getGlyphOrder() and all(b.getBestCmap()[c]==n for c,n in a.getBestCmap().items())
    fresh=sorted(set(b.getBestCmap())-set(a.getBestCmap()));m['new']=[f'U+{c:04X}' for c in fresh];m['glyphs']=b.getGlyphOrder()[size:]
    known=set(a.getGlyphOrder());touched=[n for n in changed(b,a) if n in known];moved={n:shift(b,a,n) for n in touched};m['turned']=[n for n in touched if moved[n] is not None and points(b,n) and signed_area(b,n)<signed_area(a,n)];m['shifted']={n:d for n,d in moved.items() if d is not None and (d or n not in m['turned'])};m['redrawn']=[n for n in touched if moved[n] is None];m['programs']=[n for n in a.getGlyphOrder() if n not in touched and instructions(b,n)!=instructions(a,n)];assert all(instructions(b,n) and (n in BROKEN or not instructions(a,n)) for n in m['programs']);m['advances']=[n for n in a.getGlyphOrder() if a['hmtx'][n][0]!=b['hmtx'][n][0]]
    say('перерисованы',len(m['redrawn']),'развёрнуты',m['turned'],'новые программы',len(m['programs']),'сдвинуты',len(m['shifted']),'ширина',len(m['advances']),'новых глифов',len(m['glyphs']),'новых знаков',len(fresh))
    same=lambda g,s:outline(b,b.getGlyphSet(),g)==outline(a,a.getGlyphSet(),s) and b['hmtx'][g]==a['hmtx'][s]
    m['kept']={g:g for g in old['kept_forms'][k] if same(g,g)};m['kept'].update({g:g for g in a.getGlyphOrder() if '.tail_old' in g and same(g,g)});say('прежние формы',m['kept'],'не те',[g for g in old['kept_forms'][k] if g not in m['kept']])
    strokes=old['entry_strokes'][k];off=lambda g,s:max((abs(p-q) for p,q in zip(entry(b,g),entry(N,s))),default=99);models={}
    for s,names in strokes['models'].items():
        models[s]=[g for g in names if off(g,s)<=strokes['tolerance']];lost=[(g,round(off(g,s),1)) for g in names if g not in models[s]];say('вход по',s,len(models[s]),'не проходят',lost)
    m['strokes']={'tolerance':strokes['tolerance'],'models':models};m['notches']={g:d for g,d in old['notches'][k].items() if abs(notch(b,g)-d)<=3};assert len(m['notches'])==len(old['notches'][k])
    own=drawn(b,N);m['sharp']={g:[list(q) for q in slits(b,g)] for g in own if 'uni04' in g and slits(b,g)}
    for g in sorted(set(m['sharp'])|set(old['sharp_corners'][k])):
        if m['sharp'].get(g)!=old['sharp_corners'][k].get(g):say('острый угол',g,old['sharp_corners'][k].get(g),'→',m['sharp'].get(g))
    for g,s,lo,hi in old['widths'][k]['whole']:assert lo<=wide(b,g)/wide(N,s)<=hi
    for g,y1,s,y2,lo,hi in old['widths'][k]['arms']:assert lo<=arm(b,g,y1)/arm(N,s,y2)<=hi
    for g,p,s,q,t in old['drops'][k]:say('капля',g,round(drop(b,g,p),1),round(drop(N,s,q),1),t)
    for g,e,s,mir in old['beaks']['ends'][k]:assert beak(b,g,e,N,s,mir)<=old['beaks']['area'],(k,g,e)
    m['exceptions']={r:{g:[list(q) for q in v] for g,v in d.items()} for r,d in survey(b,own).items()}
    for r,d in m['exceptions'].items():
        was=old['outline_exceptions'][k][r];say('место контура',r,'стало',len(d),'новые',{g:v for g,v in d.items() if g not in was} if r!='corners' else [g for g in d if g not in was],'ушли',[g for g in was if g not in d])
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);m['matrices'],q={},{}
    for sc in('latn','cyrl'):
        d=distances(b,a,sc,m['shifted']);m['matrices'][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(kerning(b,sc).astype('<i4').tobytes())};e=d[np.ix_(ix,ix)];q[sc]={chr(ch[i])+chr(ch[j]):int(e[i,j]) for i,j in zip(*np.nonzero(e))}
    both={w:v for w,v in q['latn'].items() if q['cyrl'].get(w)==v};m['pairs']={'all_scripts':both,'latin_only':{w:v for w,v in q['latn'].items() if w not in both},'cyrillic_only':{w:v for w,v in q['cyrl'].items() if w not in both}};say('пар',{s:len(v) for s,v in m['pairs'].items()})
    G,P=Setter(new(k)),Setter(base(k));seen={w for _,_,q in old['spacing'][k] for w in q.split()};firm={}
    for w in FIRM:
        if w not in seen:firm.setdefault(round(G.gap(w)),[]).append(w)
    m['spacing'],c,known,bad=settle(old['spacing'][k]+[[g,2,' '.join(w)] for g,w in sorted(firm.items())],G.gap,P.gap);say('интервалы',c,'встали по-новому',known,'не так в',B,bad);m['rows']={}
    for rule,name in(('row','white'),('overhang','overhang'),('tail clearance','clearance'),('under the line','under')):
        if rule in old['rows'][k]:m['rows'][rule],c,known,bad=settle(old['rows'][k][rule],getattr(G,name),getattr(P,name));say(rule,'пар',c,'встали по-новому',known,'не так в',B,bad)
    m['apart']={};author=Setter(source(k))
    for kind in BANDS:
        rule=Rule(author,kind);A,Z=(RULE['letters'] if q=='A' else RULE['letters'].lower() for q in kind);T=[p+q for p in A for q in Z];d=deviations(G,rule,T,RULE['floor'][k][kind]);w=deviations(P,rule,T,RULE['floor'][k][kind]);far={t:round(v) for t,v in d.items() if abs(v)>RULE['limit']};m['apart'].update(far);rms=lambda q:round(float(np.sqrt(np.mean(np.square(list(q.values()))))),1)
        say(kind,'пар',len(T),'дальше',RULE['limit'],'от правила в',B,sum(abs(v)>RULE['limit'] for v in w.values()),'в',V,len(far),'среднее квадратичное',rms(w),'→',rms(d))
    caps=[chr(c) for c in sorted(b.getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(G.set(chr(c)))==1];low=sorted((round(G.gap(p+q),1),p+q) for p in caps for q in caps);say('прописных',len(caps),'теснее всего',low[:8],'порог',old['capital_floor'][k])
    size=json.loads(json.dumps(old['pixel_heights']));add={}
    for key in MORE:
        add[key]=''.join(c for c in MORE[key] if all(abs(h-size['sizes'][px][key=='capitals'])<=size['tolerance'] for px in size['sizes'] for h in heights(new(k),c,int(px)).values()));bad={px:{c:round(h,2) for c,h in heights(new(k),size[key],int(px)).items() if abs(h-size['sizes'][px][key=='capitals'])>size['tolerance']} for px in size['sizes']};say('высота в пикселях',key,'новые',add[key],'сбои',{p:v for p,v in bad.items() if v})
    m['tall']=add;z=Neighbours(G);w=Neighbours(P);lists=json.loads((Path(__file__).parent/'neighbours27.json').read_text());m['gap'],was={},0
    if k=='Regular':
        for bands,texts in lists.items():
            for t in texts.split():
                lo,hi=z.range(t,bands);p,q=w.range(t,bands);was+=not(31.5<=p and q<=34.5)
                if not(31.5<=lo and hi<=34.5):assert hi-lo<=3,(t,lo,hi);m['gap'][t]=round((lo+hi)/2,1)
        n=sum(len(t.split()) for t in lists.values());say('уступающая и главная часть: соседств',n,'вне 33±1,5 в',B,was,'в',V,len(m['gap']))
    pairs=[x+y for x in LOWER+UPPER for y in LOWER+UPPER if not(x.islower() and y.isupper())];m['drift']=round(max(z.drift(t) for t in pairs),1);say('разный белый в разных местах слова: не больше',m['drift'],'в',B,round(max(w.drift(t) for t in pairs),1));m['bare']={}
    for name,fe in(('kern off',{'kern':False}),('all off',{'kern':False,'calt':False})):
        T=[x+y for x in LOWER+UPPER for y in LOWER];near=lambda u:[t for t in T for p in[u.meet(t,fe)] if p and u.gap(*p)<7];m['bare'][name]=' '.join(near(z));say('без кернинга',name,'теснее 7',len(m['bare'][name].split()),'в',B,len(near(w)))
    m['cases']=[]
    for case in old['shaping']:
        fe={q.lstrip('-'):q[0]!='-' for q in case['features']};f=[q[0] for q in G.set(case['text'],fe,case['language'])];m['cases'].append([case['text'],case['features'],case['language'],f])
        if f!=case['glyphs'][k]:say('замена стала другой',case['text'],case['features'],case['language'],case['glyphs'][k],'→',f)
    for t,fe,l in [(t,[],'ru') for t in CASES]+FORMS:m['cases'].append([t,fe,l,[q[0] for q in G.set(t,{q.lstrip('-'):q[0]!='-' for q in fe},l)]])
    twins=dict(old['short_forms'][k]);names=set(b.getGlyphOrder())
    for short,origin in old['short_forms'][k].items():
        for end in('.entry','.short','.entry.short','.long','.entry.long'):
            if short+end in names:assert origin+end in names;twins[short+end]=origin+end
    m['twins']=twins;m['hooked']=[t for t in HOOKED if {q[0] for q in G.set(t)}&set(twins)];say('укороченный крючок',len(twins),m['hooked'],'лишние',[n for n in names if '.tuck' in n and n not in twins])
    for kind,floor in TAILS['floors'].items():
        v=[(round(q,1),x+y) for x in TAILED for y in TAILS['descenders'][kind] for q in[G.under(x+y)] if q==q];assert min(v)[0]>=floor,(k,kind,min(v));say('под строкой',kind,min(v))
    own_=set(N.getGlyphOrder())|(set(old['native_cyrillic_clones']) if k=='Italic' else set());v=[(round(G.gap(t),1),t) for x in OTHER['letters'] for y in LOWER+UPPER for t in(x+y,y+x) if len(G.set(t))==2 and not {q[0] for q in G.set(t)}<=own_];assert min(v)[0]>=OTHER['floor'],(k,min(v));say('рядом с латиницей',len(v),min(v))
    name=lambda l:{r.FeatureTag:str(b['name'].getName(r.Feature.FeatureParams.UINameID,3,1,l)) for r in b['GSUB'].table.FeatureList.FeatureRecord if r.FeatureTag[:2]=='ss'};m['labels'],m['russian']=name(0x409),name(0x419);say('наборы',m['labels'],m['russian']);return m
with ProcessPoolExecutor(2) as ex:M=dict(zip(S,ex.map(study,S)))
assert M['Regular']['new']==M['Italic']['new'];fresh=M['Regular']['new']
line=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def rows_of(d):
    q={}
    for w,v in d.items():q.setdefault(w[0],{})[w]=v
    return '{\n'+',\n'.join(line(v)[1:-1] for _,v in sorted(q.items()))+'\n}' if d else '{}'
pairs={k:M[k]['pairs'] for k in S};kern='{\n'+',\n'.join(f'"{k}":{{'+',\n'.join(f'"{s}":{rows_of(d)}' for s,d in pairs[k].items())+'}' for k in S)+'\n}\n';assert json.loads(kern)==pairs;(D/'kerning-changes.json').write_text(kern)
shaping=[{'text':t,'features':fe,'language':l,'glyphs':{'Regular':g,'Italic':h[3]}} for (t,fe,l,g),h in zip(M['Regular']['cases'],M['Italic']['cases'])]
size=json.loads(json.dumps(old['pixel_heights']))
for key in MORE:size[key]+=''.join(c for c in M['Regular']['tall'][key] if c in M['Italic']['tall'][key])
languages=json.loads((Path(__file__).parent/'languages27.json').read_text());archive=f'dist/VeryPeriSerif-{B}.zip';thin=D/'thin.json'
RULE['apart']={k:M[k]['apart'] for k in S};of=lambda key:{k:M[k][key] for k in S}
m={**old,'version':V,'date':'2026-12-29','baseline_version':B,'baseline_archive':archive,'baseline_sha256':sha(Path(archive).read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha(new(k))} for k in S},'new_characters':fresh,'extension_characters':old['extension_characters']+''.join(chr(int(c[2:],16)) for c in fresh),'new_glyphs':of('glyphs'),'changed_glyphs':of('redrawn'),'shifted_glyphs':of('shifted'),'reoriented_glyphs':of('turned'),'new_programs':of('programs'),'repaired_programs':list(BROKEN),'changed_advances':of('advances'),'entry_strokes':of('strokes'),'kept_forms':of('kept'),'moved_forms':{k:{} for k in S},'feature_names':of('labels'),'russian_names':of('russian'),
'sharp_corners':of('sharp'),'author_rule':RULE,'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':of('matrices')},'spacing':of('spacing'),'rows':of('rows'),'shaping':shaping,'pixel_heights':size,'cyrillic_languages':languages,'outline_exceptions':of('exceptions'),
'short_forms':of('twins'),'short_form_texts':of('hooked'),'tails':TAILS,'other_script':OTHER,
'neighbours':{'gap':33,'tolerance':1.5,'texts':json.loads((Path(__file__).parent/'neighbours27.json').read_text()),'apart':M['Regular']['gap'],'drift':1.5},'bare':{'floor':7,'near':of('bare')},
'variable':{'thin':{'path':str(thin),'sha256':sha(thin.read_bytes())},'axis':{'minimum':36,'maximum':144,'name':'Display','map':[[36,0],[72,570],[144,1000]]}}}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t);print('манифест',len(t),'пары',len(kern))
