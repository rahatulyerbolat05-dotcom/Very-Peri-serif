import hashlib,json,os,sys,unicodedata
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO',Path(__file__).resolve().parents[3]));sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from outline_rules import drawn,survey
from refined_release import outline
from text_rules import Setter,heights,kerning
D=Path('data/release-1.123');V='1.123';B='1.122';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
M={k:TTFont(D/f'masters/{k}.ttf') for k in S};O={k:TTFont(f'data/release-{B}/masters/{k}.ttf') for k in S};N={k:TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf') for k in S}
T={k:{f'uni{ord(c):04X}.tuck':M[k].getBestCmap()[ord(c)] for c in 'уўӯӱӳ'} for k in S}
exc={};pairs={};mats={}
for k in S:
    a,b=O[k],M[k];n=len(a.getGlyphOrder());assert b.getGlyphOrder()==a.getGlyphOrder()+list(T[k]) and a.getBestCmap()==b.getBestCmap()
    x,y=a.getGlyphSet(),b.getGlyphSet();assert all(outline(a,x,g)==outline(b,y,g) and a['hmtx'][g]==b['hmtx'][g] for g in a.getGlyphOrder())
    print(k,'таблицы, которые изменились',[t for t in a.reader.keys() if a.reader[t]!=b.reader[t]])
    exc[k]={r:{g:[list(q) for q in v] for g,v in d.items()} for r,d in survey(b,drawn(b,N[k])).items()};assert exc[k]==old['outline_exceptions'][k]
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);mats[k]={};pairs[k]={}
    for sc in('latn','cyrl'):
        p,q=kerning(a,sc),kerning(b,sc);d=q[:n,:n]-p;mats[k][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(q.astype('<i4').tobytes())}
        e=d[np.ix_(ix,ix)];pairs[k][sc]={chr(ch[i])+chr(ch[j]):[int(p[ix[i],ix[j]]),int(q[ix[i],ix[j]])] for i,j in zip(*np.nonzero(e))}
    assert all(pairs[k]['cyrl'].get(w)==v for w,v in pairs[k]['latn'].items())
    pairs[k]={'all_scripts':pairs[k]['latn'],'cyrillic_only':{w:v for w,v in pairs[k]['cyrl'].items() if w not in pairs[k]['latn']}}
kern=json.dumps(pairs,ensure_ascii=False,indent=1)+'\n';(D/'kerning-changes.json').write_text(kern)
add={'Regular':[[72,2,'ОЭ ӨЭ'],[85,2,'ӨЗ ОЗ'],[49,2,'ВЗ БЗ'],[25,2,'ЬЗ ЪЗ'],[41,2,'ЯТ'],[58,2,'ЭТ'],[73,2,'РЖ'],[36,2,'ГО ГӨ ҒО'],[33,2,'ЯМ'],['НА',2,'АН АМ МА ПА ЛА АЗ ТҮ ҮТ'],[56,2,'әс әе әо әө']],
'Italic':[['Но',3,'По До Де Йо Ше Чо Ио Ло Не Пе Че Ие Ле Да'],['На',4,'Па Ла Ша'],[12,2.5,'НА АН АМ МА КА ПА ЛА ИА АИ АК АП АЛ ДА АД ША АШ АЦ ІА АІ АҚ АҢ ЯА АЯ АВ АР ҺА АҺ ЖА АЖ ЖЖ АХ ХА ТҮ'],[38,2,'ГО'],[74,2,'УД'],[70,2,'ОД'],[111,2,'УЛ'],[59,2,'ЭТ'],[45,2,'ВЗ'],[40,2,'НН НИ ИН НТ ТН'],['Tp',8,'Гр Ғр Ѓр']]}
spacing={k:old['spacing'][k]+add[k] for k in S}
rows=json.loads(json.dumps(old['rows']))
rows['Regular']['row']+=[['ос',7,'әс әе әо әө']];rows['Italic']['row']+=[[r,4,w] for r,w in(('ор','әр'),('ол','әл'),('он','ән'),('от','әт'),('ок','әк'))]
rows['Regular']['under the line']=[[47,5,'қу ңу цу щу ҷу Ду қў ңӯ'],[26,2,'Қу']];rows['Italic']['under the line']=[[51,3,'қу ңу цу щу Қу Ду ұу үу қў ңӯ'],[38,2,'ҷу']]
add_shaping=[]
for text,lang,features in(('қу','kk',[]),('Қу','kk',[]),('ңу','kk',[]),('цу','ru',[]),('щу','ru',[]),('Ду','ru',[]),('ҷӯ','tg',[]),('қў','uz',[]),('қу\u0301','kk',[]),('ду','sr',[]),('ду','ru',[]),('үу','kk',[]),('оу','ru',[]),('қу','kk',['-calt']),('қу','kk',['ss11']),('қу','kk',['ss09'])):
    case={'text':text,'features':features,'language':lang,'glyphs':{}}
    for k in S:
        g=Setter((D/f'masters/{k}.ttf').read_bytes()).set(text,{q.lstrip('-'):q[0]!='-' for q in features},lang);case['glyphs'][k]=[q[0] for q in g]
        short=(text in('қу','Қу','ңу','цу','щу','Ду','ҷӯ','қў','қу\u0301') or(text,lang)==('ду','sr') or text=='үу' and k=='Italic') and '-calt' not in features and not(k=='Regular' and 'ss11' in features);assert any(q in T[k] for q in case['glyphs'][k])==short,(k,case)
    add_shaping.append(case)
shaping=old['shaping']+add_shaping
texts=['қу','Қу','ңу','цу','щу','Ду','ҷӯ','қў','ңӯ','қу\u0301','щу\u0301ка','қуаныш','таңу','цунами','Дублин','Қуан']
floor={'Regular':7.5,'Italic':9.4};top=-50;contacts={k:[] for k in S}
measures=lambda s:(('row',s.white),('overhang',s.overhang),('tail clearance',s.clearance),('under the line',s.under))
for k in S:
    n,o=Setter((D/f'masters/{k}.ttf').read_bytes()),Setter(base(k))
    for (rule,f),(_,g) in zip(measures(n),measures(o)):
        c=bad=0
        for ref,t,ws in rows[k][rule]:
            for w in ws.split():
                want=f(ref) if isinstance(ref,str) else ref;was=g(ref) if isinstance(ref,str) else ref;c+=1;bad+=abs(g(w)-was)>t;assert abs(f(w)-want)<=t,(k,rule,w,f(w),want)
        print(k,rule,'пар',c,'нарушено в',B,bad)
    c=bad=0
    for ref,t,ws in spacing[k]:
        want=n.gap(ref) if isinstance(ref,str) else ref;was=o.gap(ref) if isinstance(ref,str) else ref
        for w in ws.split():c+=1;bad+=abs(o.gap(w)-was)>t;assert abs(n.gap(w)-want)<=t,(k,w,n.gap(w),want)
    print(k,'spacing пар',c,'нарушено в',B,bad)
    caps=[chr(c) for c in sorted(M[k].getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(n.set(chr(c)))==1];g=[(n.gap(a+b),o.gap(a+b),a+b) for a in caps for b in caps]
    print(k,'пар прописных',len(g),'теснее порога сейчас',sum(x<floor[k] for x,_,_ in g),'в',B,sum(y<floor[k] for _,y,_ in g),'наименьшее',[(w,round(x,1)) for x,_,w in sorted(g)[:3]]);assert all(x>=floor[k] for x,_,_ in g)
    for case in shaping:assert [g[0] for g in n.set(case['text'],{q.lstrip('-'):q[0]!='-' for q in case['features']},case['language'])]==case['glyphs'][k],(k,case)
    raw=(D/f'masters/{k}.ttf').read_bytes();rule=old['pixel_heights']
    for px in('12','16','24'):
        for key,want in zip(('lowercase','capitals'),rule['sizes'][px]):assert all(abs(h-want)<=rule['tolerance'] for h in heights(raw,rule[key],int(px)).values()),(k,px,key)
m={'version':V,'date':'2026-12-24','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha((D/f'masters/{k}.ttf').read_bytes())} for k in S},'native_cyrillic_clones':old['native_cyrillic_clones'],
'new_characters':[],'extension_characters':old['extension_characters'],'new_glyphs':{k:list(T[k]) for k in S},'changed_glyphs':{k:[] for k in S},'reoriented_glyphs':{k:[] for k in S},'changed_advances':{k:[] for k in S},'italic_em':old['italic_em'],
'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':spacing,'rows':rows,'capital_floor':floor,'short_forms':T,'short_form_top':top,'short_form_texts':texts,'shaping':shaping,'pixel_heights':old['pixel_heights'],'native_contacts':contacts,'cyrillic_languages':old['cyrillic_languages'],'outline_exceptions':exc}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print({k:{s:len(v) for s,v in pairs[k].items()} for k in S},mats,'манифест',len(t),'пары',len(kern))
