import hashlib,json,os,sys,unicodedata
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO',Path(__file__).resolve().parents[3]));sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from outline_rules import drawn,entry,notch,survey
from refined_release import changed,outline
from text_rules import Setter,heights,kerning
D=Path('data/release-1.124');V='1.124';B='1.123';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
M={k:TTFont(D/f'masters/{k}.ttf') for k in S};O={k:TTFont(f'data/release-{B}/masters/{k}.ttf') for k in S};N={k:TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf') for k in S}
GHES=('uni0433','uni0493','uni0491','uni0495','uni0453')
KEPT={'Regular':{n+'.ss11':n for n in GHES},'Italic':{}}
DRAWN={'Regular':['uni0432','uni0433','uni043A','uni0493','uni049B','uni043A.short','uni043A.flag','uni043A.short.flag','uni049B.context','uni049B.tail_old','uni049B.context.tail_old','uni0491','uni0495','uni049D','uni0453','uni045C'],'Italic':[]}
WIDE={'Regular':['uni0433','uni0493','uni0491','uni0495','uni0453'],'Italic':[]}
STROKES={'Regular':{'tolerance':6,'glyphs':['uni0432','uni0433','uni043A','uni043D','uni043F','uni0440','uni0442','uni044B','uni044C','uni044E','uni0493','uni049B','uni04A3','uni0456','uni043F.flag','uni043A.short','uni043A.flag','uni043A.short.flag','uni049B.context','uni0491','uni0495','uni049D','uni045A','uni04A5']},'Italic':{'tolerance':0,'glyphs':[]}}
NOTCH={'Regular':{'uni0432':35,'uni0433':0,'uni0493':0,'uni0491':0},'Italic':{}}
for g in STROKES['Regular']['glyphs']:assert max(abs(a-b) for a,b in zip(entry(M['Regular'],g),entry(M['Regular'],'n')))<=6,g
print('флажок не родной в',B,[g for g in STROKES['Regular']['glyphs'] if max(abs(a-b) for a,b in zip(entry(O['Regular'],g),entry(O['Regular'],'n')))>6])
for g,d in NOTCH['Regular'].items():assert abs(notch(M['Regular'],g)-d)<=3,(g,notch(M['Regular'],g))
print('выемка в',B,{g:round(notch(O['Regular'],g)) for g in NOTCH['Regular']})
exc={};pairs={};mats={}
for k in S:
    a,b=O[k],M[k];n=len(a.getGlyphOrder());assert b.getGlyphOrder()==a.getGlyphOrder()+list(KEPT[k]) and a.getBestCmap()==b.getBestCmap()
    x,y=a.getGlyphSet(),b.getGlyphSet();known=set(a.getGlyphOrder());moved=[g for g in changed(b,a) if g in known];assert sorted(moved)==sorted(DRAWN[k]),(k,moved);DRAWN[k]=moved
    assert [g for g in a.getGlyphOrder() if a['hmtx'][g][0]!=b['hmtx'][g][0]]==WIDE[k];assert all(outline(b,y,t)==outline(a,x,s) and b['hmtx'][t]==a['hmtx'][s] for t,s in KEPT[k].items())
    print(k,'таблицы, которые изменились',[t for t in a.reader.keys() if a.reader[t]!=b.reader[t]])
    exc[k]={r:{g:[list(q) for q in v] for g,v in d.items()} for r,d in survey(b,drawn(b,N[k])).items()};want=json.loads(json.dumps(old['outline_exceptions'][k]))
    if k=='Regular':want['dents'].pop('uni0432')
    assert exc[k]==want
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);mats[k]={};pairs[k]={}
    for sc in('latn','cyrl'):
        p,q=kerning(a,sc),kerning(b,sc);d=q[:n,:n]-p;mats[k][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(q.astype('<i4').tobytes())}
        e=d[np.ix_(ix,ix)];pairs[k][sc]={chr(ch[i])+chr(ch[j]):[int(p[ix[i],ix[j]]),int(q[ix[i],ix[j]])] for i,j in zip(*np.nonzero(e))}
    assert all(pairs[k]['cyrl'].get(w)==v for w,v in pairs[k]['latn'].items())
    pairs[k]={'all_scripts':pairs[k]['latn'],'cyrillic_only':{w:v for w,v in pairs[k]['cyrl'].items() if w not in pairs[k]['latn']}}
kern=json.dumps(pairs,ensure_ascii=False,indent=1)+'\n';(D/'kerning-changes.json').write_text(kern)
spacing=json.loads(json.dumps(old['spacing']));spacing['Regular']+=[[17,1,'аз аҙ аӟ ӑз ӑҙ ӑӟ яз яҙ яӟ тз тҙ тӟ'],[19.5,1.5,'Гг Ғг Гғ Ғғ']]
rows=json.loads(json.dumps(old['rows']));rows['Regular']['row']+=[[r,5,w] for r,w in(('ун','уг уғ'),('үн','үг ұг үғ ұғ'),('он','ог оғ өг өғ'),('гн','гг гғ ғг ғғ'),('ен','ег еғ'),('ин','иг иғ нг нғ йг йғ'),('ан','аг ағ'),('рн','рг рғ'),('лн','лг лғ'),('ын','ыг ығ'),('ін','іг іғ'),('ңн','ңг ңғ'),('кн','кг кғ'),('сн','сг сғ'),('-н','-г -ғ'))]
shaping=json.loads(json.dumps(old['shaping']));G={k:Setter((D/f'masters/{k}.ttf').read_bytes()) for k in S}
def form(k,case):return [q[0] for q in G[k].set(case['text'],{q.lstrip('-'):q[0]!='-' for q in case['features']},case['language'])]
for case in shaping:
    if (case['text'],case['language']) in(('бгдпт','sr'),('гдѓ','mk')):case['glyphs']['Regular']=[g+'.ss11' if g in GHES else g for g in case['glyphs']['Regular']]
for text,lang,features in(('гғґҕѓ','kk',[]),('гғґҕѓ','kk',['ss11']),('қағаз','kk',[]),('қағаз','kk',['ss11'])):
    case={'text':text,'features':features,'language':lang,'glyphs':{}}
    for k in S:case['glyphs'][k]=form(k,case);assert sum(g in KEPT[k] for g in case['glyphs'][k])==(sum(c in 'гғґҕѓ' for c in text) if k=='Regular' and 'ss11' in features else 0)
    shaping.append(case)
measures=lambda s:(('row',s.white),('overhang',s.overhang),('tail clearance',s.clearance),('under the line',s.under))
for k in S:
    n,o=G[k],Setter(base(k))
    for (rule,f),(_,g) in zip(measures(n),measures(o)):
        c=bad=0
        for ref,t,ws in rows[k].get(rule,[]):
            for w in ws.split():
                want=f(ref) if isinstance(ref,str) else ref;was=g(ref) if isinstance(ref,str) else ref;c+=1;bad+=abs(g(w)-was)>t;assert abs(f(w)-want)<=t,(k,rule,w,f(w),want)
        print(k,rule,'пар',c,'нарушено в',B,bad)
    c=bad=0
    for ref,t,ws in spacing[k]:
        want=n.gap(ref) if isinstance(ref,str) else ref;was=o.gap(ref) if isinstance(ref,str) else ref
        for w in ws.split():c+=1;bad+=abs(o.gap(w)-was)>t;assert abs(n.gap(w)-want)<=t,(k,w,n.gap(w),want)
    print(k,'spacing пар',c,'нарушено в',B,bad)
    caps=[chr(c) for c in sorted(M[k].getBestCmap()) if 0x400<=c<0x530 and unicodedata.category(chr(c))=='Lu' and len(n.set(chr(c)))==1];assert all(n.gap(a+b)>=old['capital_floor'][k] for a in caps for b in caps)
    for case in shaping:assert form(k,case)==case['glyphs'][k],(k,case)
    raw=(D/f'masters/{k}.ttf').read_bytes();rule=old['pixel_heights']
    for px in rule['sizes']:
        for key,want in zip(('lowercase','capitals'),rule['sizes'][px]):assert all(abs(h-want)<=rule['tolerance'] for h in heights(raw,rule[key],int(px)).values()),(k,px,key)
m={'version':V,'date':'2026-12-24','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha((D/f'masters/{k}.ttf').read_bytes())} for k in S},'native_cyrillic_clones':old['native_cyrillic_clones'],
'new_characters':[],'extension_characters':old['extension_characters'],'new_glyphs':{k:list(KEPT[k]) for k in S},'changed_glyphs':DRAWN,'reoriented_glyphs':{k:[] for k in S},'changed_advances':WIDE,'entry_strokes':STROKES,'notches':NOTCH,'kept_forms':KEPT,'italic_em':old['italic_em'],
'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':spacing,'rows':rows,'capital_floor':old['capital_floor'],'short_forms':old['short_forms'],'short_form_top':old['short_form_top'],'short_form_texts':old['short_form_texts'],'shaping':shaping,'pixel_heights':old['pixel_heights'],'native_contacts':old['native_contacts'],'cyrillic_languages':old['cyrillic_languages'],'outline_exceptions':exc}
assert set(old)<=set(m)
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print({k:{s:len(v) for s,v in pairs[k].items()} for k in S},{k:{s:v['changed_pairs'] for s,v in mats[k].items()} for k in S},'манифест',len(t),'пары',len(kern))
