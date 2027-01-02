import hashlib,io,json,os,sys,unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO') or Path(__file__).resolve().parents[3]);sys.path[:0]=[str(R/'tools'),str(R/'data/release-1.127/recipe')];os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from author_rule import BANDS,Rule,deviations
from neighbour_rules import Neighbours
from check_refined import instructions
from outline_rules import arm,beak,drawn,drop,entry,notch,shift,slits,survey,wide
from refined_release import changed,outline
from text_rules import Setter,distances,heights,kerning
from weight_rules import dark,middle
from check_curves import measure
D=Path('data/release-1.130');V='1.130';B='1.129';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
new=lambda k:(D/f'masters/{k}.ttf').read_bytes()
base=lambda k:Path(old['masters'][k]['path']).read_bytes()
source=lambda k:Path(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf').read_bytes()
load=lambda b:TTFont(io.BytesIO(b))
LOWER='абвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі';UPPER=LOWER.upper();DARK=old['darkness'];DRIFT=2;CURVES={'arm':12,'reach':24,'limit':{'base':1.5,'thin':3}}
CASES=[('явь',[],'ru'),('жвя',['ss11'],'ru'),('ҝҹѣ',[],'ru'),('№5',[],'ru')]
RULE={**old['author_rule'],'apart':{}}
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
    return keep,sum(len(q[2].split()) for q in keep),known,sum(abs(g(w)-(g(ref) if isinstance(ref,str) else ref))>t for ref,t,words in keep for w in words.split())
def study(k):
    say=lambda *q:print(k,*q);m={};a,b,N=load(base(k)),load(new(k)),load(source(k));assert b.getGlyphOrder()==a.getGlyphOrder() and b.getBestCmap()==a.getBestCmap()
    touched=changed(b,a);moved={n:shift(b,a,n) for n in touched};m['shifted']={n:d for n,d in moved.items() if d is not None};m['redrawn']=[n for n in touched if moved[n] is None];m['programs']=[n for n in a.getGlyphOrder() if n not in touched and instructions(b,n)!=instructions(a,n)];m['advances']=[n for n in a.getGlyphOrder() if a['hmtx'][n][0]!=b['hmtx'][n][0]];assert not m['programs'] and not m['shifted'] and not m['advances'];say('перерисованы',len(m['redrawn']),'ширина',len(m['advances']))
    same=lambda g,s:outline(b,b.getGlyphSet(),g)==outline(a,a.getGlyphSet(),s) and b['hmtx'][g]==a['hmtx'][s];m['kept']={g:g for g in old['kept_forms'][k] if same(g,g)};say('прежние формы',len(m['kept']),'перерисованы',len([g for g in old['kept_forms'][k] if g not in m['kept']]))
    strokes=old['entry_strokes'][k];off=max(abs(p-q) for s,names in strokes['models'].items() for g in names for p,q in zip(entry(b,g),entry(N,s)));m['strokes']={**strokes,'tolerance':{'Regular':6,'Italic':.6}[k]};say('входной штрих дальше всего от родного',round(off,2));assert off<=m['strokes']['tolerance']
    m['notches']={g:round(notch(b,g)) for g in old['notches'][k]};say('ямки',{g:(d,m['notches'][g]) for g,d in old['notches'][k].items()})
    more=[];own=drawn(b,N);m['sharp']={g:[list(q) for q in slits(b,g)] for g in own if 'uni04' in g and slits(b,g)}
    for g in sorted(set(m['sharp'])|set(old['sharp_corners'][k])):
        if m['sharp'].get(g)!=old['sharp_corners'][k].get(g):say('острый угол',g,old['sharp_corners'][k].get(g),'→',m['sharp'].get(g));more.append(g) if len(m['sharp'].get(g,[]))>len(old['sharp_corners'][k].get(g,[])) else None
    say('новые узкие щели',more);m['widths']=old['widths'][k]
    for g,s,lo,hi in m['widths']['whole']:assert lo<=wide(b,g)/wide(N,s)<=hi,(g,wide(b,g)/wide(N,s))
    for g,y1,s,y2,lo,hi in m['widths']['arms']:assert lo<=arm(b,g,y1)/arm(N,s,y2)<=hi
    for g,p,s,q,t in old['drops'][k]:say('капля',g,round(drop(a,g,p),1),round(drop(b,g,p),1),'родная',round(drop(N,s,q),1));assert abs(drop(b,g,p)-drop(N,s,q))<=t,(k,g)
    for g,e,s,mir in old['beaks']['ends'][k]:assert beak(b,g,e,N,s,mir)<=old['beaks']['area'],(k,g,e)
    m['exceptions']={r:{g:[list(q) for q in v] for g,v in d.items()} for r,d in survey(b,own).items()}
    for r,d in m['exceptions'].items():
        was=old['outline_exceptions'][k][r]
        for g in sorted(set(d)|set(was)):
            if d.get(g)!=was.get(g):say('место контура',r,g,was.get(g),'→',d.get(g));None
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);m['matrices'],q={},{}
    for sc in('latn','cyrl'):
        d=distances(b,a,sc,m['shifted']);m['matrices'][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(kerning(b,sc).astype('<i4').tobytes())};e=d[np.ix_(ix,ix)];q[sc]={chr(ch[i])+chr(ch[j]):int(e[i,j]) for i,j in zip(*np.nonzero(e))}
    both={w:v for w,v in q['latn'].items() if q['cyrl'].get(w)==v};m['pairs']={'all_scripts':both,'latin_only':{w:v for w,v in q['latn'].items() if w not in both},'cyrillic_only':{w:v for w,v in q['cyrl'].items() if w not in both}};say('пар',{s:len(v) for s,v in m['pairs'].items()})
    G,P,A=Setter(new(k)),Setter(base(k)),Setter(source(k));m['spacing'],c,known,bad=settle(old['spacing'][k],G.gap,P.gap);say('интервалы',c,'встали по-новому',known,'не так в',B,bad);m['rows']={}
    for rule,name in(('row','white'),('overhang','overhang'),('tail clearance','clearance'),('under the line','under')):
        if rule in old['rows'][k]:m['rows'][rule],c,known,bad=settle(old['rows'][k][rule],getattr(G,name),getattr(P,name));say(rule,'пар',c,'встали по-новому',known,'не так в',B,bad)
    m['apart']={}
    for kind in BANDS:
        rule=Rule(A,kind);X,Y=(RULE['letters'] if q=='A' else RULE['letters'].lower() for q in kind);d,w=(deviations(s,rule,[p+q for p in X for q in Y],RULE['floor'][k][kind]) for s in(G,P));far={t:round(v) for t,v in d.items() if abs(v)>RULE['limit']};m['apart'].update(far);rms=lambda q:round(float(np.sqrt(np.mean(np.square(list(q.values()))))),1);say(kind,'пар',len(d),'дальше',RULE['limit'],'от правила в',B,sum(abs(v)>RULE['limit'] for v in w.values()),'в',V,len(far),'среднее квадратичное',rms(w),'→',rms(d))
    norm=middle(A,DARK['reference'],'no');lo,hi=DARK['limits'][k];row=lambda s:{c:round(dark(s,c,'но')/norm,3) for c in DARK['row']};d,w=row(G),row(P);assert all(lo<=v<=hi for v in d.values()),d;say('темнота против',DARK['reference'],{c:(w[c],d[c]) for c in d if w[c]!=d[c]},'самая светлая',min(d.items(),key=lambda q:q[1]),'самая тёмная',max(d.items(),key=lambda q:q[1]))
    for c,s,lo,hi in DARK['letters'][k]:p,q=(dark(z,c,'но')/dark(A,s,'no') for z in(P,G));say('темнота',c,'против',s,round(p,3),'→',round(q,3));assert lo<=q<=hi
    size=old['pixel_heights'];bad={(px,key):{c:round(h,2) for c,h in heights(new(k),size[key],int(px)).items() if abs(h-size['sizes'][px][key=='capitals'])>size['tolerance']} for px in size['sizes'] for key in('lowercase','capitals')};assert not any(bad.values()),bad
    z,w=Neighbours(G),Neighbours(P);n=old['neighbours'];m['gap'],was={},0
    for bands,texts in n['texts'].items() if k=='Regular' else ():
        for t in texts.split():
            lo,hi=z.range(t,bands);p,q=w.range(t,bands);was+=not(31.5<=p and q<=34.5)
            if not(31.5<=lo and hi<=34.5):assert hi-lo<=3,(t,lo,hi);m['gap'][t]=round((lo+hi)/2,1)
    say('уступающая и главная часть: вне 33±1,5 в',B,was,'в',V,len(m['gap']),'ушли',sorted(set(n['apart'])-set(m['gap'])) if k=='Regular' else '','пришли',sorted(set(m['gap'])-set(n['apart'])))
    pairs=[x+y for x in LOWER+UPPER for y in LOWER+UPPER if not(x.islower() and y.isupper())];far=max(z.drift(t) for t in pairs);say('разный белый в разных местах слова: не больше',round(far,1));assert far<=n['drift'];m['bare']={}
    for name,fe in(('kern off',{'kern':False}),('all off',{'kern':False,'calt':False})):
        T=[x+y for x in LOWER+UPPER for y in LOWER];near=[t for t in T for p in[z.meet(t,fe)] if p and z.gap(*p)<7];m['bare'][name]=' '.join(near);was=set(old['bare']['near'][k][name].split());say('без кернинга',name,'теснее 7',len(near),'в',B,len(was),'новые',[t for t in near if t not in was]);None
    m['cases']=[]
    for case in old['shaping']:
        f=[q[0] for q in G.set(case['text'],{q.lstrip('-'):q[0]!='-' for q in case['features']},case['language'])];assert f==case['glyphs'][k],case
    for t,fe,l in CASES:m['cases'].append([t,fe,l,[q[0] for q in G.set(t,{q.lstrip('-'):q[0]!='-' for q in fe},l)]])
    caps=[chr(c) for c in sorted(b.getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(G.set(chr(c)))==1];low=min((round(G.gap(p+q),1),p+q) for p in caps for q in caps);assert low[0]>=old['capital_floor'][k];return m
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:M=dict(zip(S,ex.map(study,S)))
    line=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
    def rows_of(d):
        q={}
        for w,v in d.items():q.setdefault(w[0],{})[w]=v
        return '{\n'+',\n'.join(line(v)[1:-1] for _,v in sorted(q.items()))+'\n}' if d else '{}'
    pairs={k:M[k]['pairs'] for k in S};kern='{\n'+',\n'.join(f'"{k}":{{'+',\n'.join(f'"{s}":{rows_of(d)}' for s,d in pairs[k].items())+'}' for k in S)+'\n}\n';assert json.loads(kern)==pairs;(D/'kerning-changes.json').write_text(kern)
    shaping=[{'text':t,'features':fe,'language':l,'glyphs':{'Regular':g,'Italic':h[3]}} for (t,fe,l,g),h in zip(M['Regular']['cases'],M['Italic']['cases'])];archive=f'dist/AspapSerif-{B}.zip';thin=D/'thin.json';of=lambda key:{k:M[k][key] for k in S};none={k:[] for k in S};RULE['apart']=of('apart')
    curve=D/'curves.json';own={k:json.loads(curve.read_text())[k] for k in S};rule={**CURVES,'known':{k:{} for k in S}};rule['known']={k:{r:g for r,g in d.items() if g} for k,d in measure(own,rule).items()};print('кривые: известные места',{k:{r:sum(map(len,g.values())) for r,g in d.items()} for k,d in rule['known'].items()})
    m={**{k:v for k,v in old.items() if k!='only_names'},'version':V,'date':'2027-01-02','baseline_version':B,'baseline_family':'Aspap Serif','baseline_archive':archive,'baseline_sha256':sha(Path(archive).read_bytes()),'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha(new(k))} for k in S},'new_characters':[],'new_glyphs':none,'changed_glyphs':of('redrawn'),'shifted_glyphs':of('shifted'),'reoriented_glyphs':none,'new_programs':of('programs'),'changed_advances':of('advances'),'kept_forms':of('kept'),'moved_forms':{k:{} for k in S},'entry_strokes':of('strokes'),'notches':of('notches'),'short_form_drift':DRIFT,'curves':{'path':str(curve),'sha256':sha(curve.read_bytes()),**rule},'sharp_corners':of('sharp'),'widths':of('widths'),'darkness':DARK,'author_rule':RULE,'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':of('matrices')},'spacing':of('spacing'),'rows':of('rows'),'shaping':old['shaping']+shaping,'outline_exceptions':of('exceptions'),'neighbours':{**old['neighbours'],'apart':M['Regular']['gap']},'bare':{**old['bare'],'near':of('bare')},'variable':{**old['variable'],'thin':{'path':str(thin),'sha256':sha(thin.read_bytes())}}}
    def compact(x,l=0):
        p=' '*l
        if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
        return json.dumps(x,ensure_ascii=False)
    t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t);print('манифест',len(t),'пары',len(kern))
