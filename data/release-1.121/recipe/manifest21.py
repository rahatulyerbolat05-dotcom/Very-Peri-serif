import hashlib,io,json,sys
from pathlib import Path
R=Path('.');sys.path.insert(0,str(R/'tools'))
import os;os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from outline_rules import drawn,survey
from refined_release import outline
from text_rules import Setter,heights,kerning,points,signed_area
D=Path('data/release-1.121');V='1.121';B='1.120'
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((R/f'data/release-{B}/manifest.json').read_text());S=('Regular','Italic')
M={k:TTFont(D/f'masters/{k}.ttf') for k in S};O={k:TTFont(f'fonts/ttf/VeryPeriSerif-{k}.ttf') for k in S};N={k:TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf') for k in S}
assert all(O[k]['name'].getDebugName(5)=='Version '+B for k in S)
new={k:sorted(set(M[k].getBestCmap())-set(O[k].getBestCmap())) for k in S};assert new['Regular']==new['Italic'];new=new['Regular']
for k in S:assert all(M[k].getBestCmap()[c]==n for c,n in O[k].getBestCmap().items())
changed={k:[] for k in S};turned={k:[] for k in S};adv={k:[] for k in S};added={k:[] for k in S}
for k in S:
    a,b=O[k].getGlyphSet(),M[k].getGlyphSet();was=set(O[k].getGlyphOrder())
    for n in M[k].getGlyphOrder():
        if n not in was:added[k].append(n);continue
        if M[k]['hmtx'][n][0]!=O[k]['hmtx'][n][0]:adv[k].append(n)
        if outline(M[k],b,n)==outline(O[k],a,n):continue
        (turned if points(M[k],n)==points(O[k],n) and signed_area(O[k],n)*signed_area(M[k],n)<0 else changed)[k].append(n)
exc={};pairs={};mats={}
for k in S:
    exc[k]={r:{n:[list(x) for x in v] for n,v in d.items()} for r,d in survey(M[k],drawn(M[k],N[k])).items()}
    a=kerning(O[k],'latn');c=len(a);cm=O[k].getBestCmap();ch=[x for x in sorted(cm) if x>=32];ix=np.array([O[k].getReverseGlyphMap()[cm[x]] for x in ch]);mats[k]={};pairs[k]={}
    for sc in('latn','cyrl'):
        m=kerning(M[k],sc);d=m[:c,:c]-a;mats[k][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(m.astype('<i4').tobytes())}
        e=d[np.ix_(ix,ix)];pairs[k][sc]={chr(ch[i])+chr(ch[j]):[int(a[ix[i],ix[j]]),int(m[ix[i],ix[j]])] for i,j in zip(*np.nonzero(e))}
    assert all(pairs[k]['cyrl'].get(w)==v for w,v in pairs[k]['latn'].items())
    pairs[k]={'all_scripts':pairs[k]['latn'],'cyrillic_only':{w:v for w,v in pairs[k]['cyrl'].items() if w not in pairs[k]['latn']}}
kern=json.dumps(pairs,ensure_ascii=False,indent=1)+'\n';(D/'kerning-changes.json').write_text(kern)
SP={'Regular':[['n,',3,'т, я, ч, ы, қ,'],['n.',3,'т. я. ч. ы. қ.'],['o,',3,'ь, ъ, ю,'],['p,',3,'в, р,'],['o-',3,'э- ю- ө-'],['Ка',3,'Қа'],['От',3,'Эт Өт'],['Он',5,'Эн Өн'],[30,3,'Га Го Гә Гө Ғо Ға Гл'],[30,3,'ки кн'],[47,3,'оз өз'],[57,3,'гл'],['кр',3,'кш']],
'Italic':[['o-',3,'э- ю- ө-'],['x-',3,'х- ж-'],['On',4,'Он Ой Өт Әк Ок Өн Эн'],['ay',3,'ач ич'],['ту',10,'ну му лу гу'],['ож',5,'уж дж рж'],['Во',3,'Вө'],['Гн',3,'Ғы Гы'],['Тн',3,'Ты'],[112,3,'д,'],[79,3,'Қа'],[49,3,'Кн Кы']]}
def gap(s,x):return s.gap(x) if isinstance(x,str) else x
for k in S:
    n,o=Setter((D/f'masters/{k}.ttf').read_bytes()),Setter(Path(f'fonts/ttf/VeryPeriSerif-{k}.ttf').read_bytes());bad=0
    for ref,t,ws in SP[k]:
        for w in ws.split():
            assert abs(n.gap(w)-gap(n,ref))<=t,(k,ref,w,gap(n,ref),n.gap(w));bad+=abs(o.gap(w)-gap(o,ref))>t
    print(k,'правил интервалов',len(SP[k]),'пар',sum(len(r[2].split()) for r in SP[k]),'нарушены в 1.120',bad)
FE=[('1/2',['frac'],'ru'),('13/25',['frac'],'ru'),('1⁄2',[],'ru'),('м23',['sups'],'ru'),('Н2О',['subs'],'ru'),('H2O',['sinf'],'en'),('123',['numr'],'ru'),('123',['dnom'],'ru'),('«А-Б»',['case'],'ru'),('(1)@¿¡—–[2]{3}‹›',['case'],'ru'),('бгдпт',[],'sr'),('гдѓ',[],'mk'),('Ґєї',[],'uk'),('Ӏӏ',[],'ru')]
shp=[]
for t,f,l in FE:
    e={'text':t,'features':f,'language':l,'glyphs':{}}
    for k in S:
        n,o=Setter((D/f'masters/{k}.ttf').read_bytes()),Setter(Path(f'fonts/ttf/VeryPeriSerif-{k}.ttf').read_bytes());q={x:True for x in f}
        e['glyphs'][k]=[g[0] for g in n.set(t,q,l)];assert e['glyphs'][k]!=[g[0] for g in o.set(t,q,l)],(k,t)
    shp.append(e)
LO='аеосухвгджзиклмнптцчшщъыьэюяәғқңөұүєљњџѕҡҙҫҷҳ';UP='АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІЄЉЊЏЈЅҠҘҪҶҲ';ra={'sizes':{},'lowercase':LO,'capitals':UP,'tolerance':.1}
for px in range(12,25):
    v=set()
    for k in S:
        raw=(D/f'masters/{k}.ttf').read_bytes();a,b=[heights(raw,c,px).values() for c in(LO,UP)];v.add((round(min(a)),round(min(b))));assert max(a)-min(a)<=.1 and max(b)-min(b)<=.1,(k,px,min(a),max(a),min(b),max(b))
    assert len(v)==1,v;ra['sizes'][str(px)]=list(v.pop())
for k in S:
    raw=Path(f'fonts/ttf/VeryPeriSerif-{k}.ttf').read_bytes();cm=set(O[k].getBestCmap());r=[]
    for px in range(12,25):
        a,b=[heights(raw,[c for c in t if ord(c) in cm],px).values() for t in(LO,UP)];r.append((px,round(max(a)-min(a),2),round(max(b)-min(b),2)))
    print(k,'разброс высот в 1.120, размер, строчные, прописные',r)
la=json.loads(Path(__file__).with_name('langs-Regular.json').read_text())['Cyrillic'];assert la==json.loads(Path(__file__).with_name('langs-Italic.json').read_text())['Cyrillic']
m={'version':V,'date':'2026-12-24','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha((D/f'masters/{k}.ttf').read_bytes())} for k in S},'native_cyrillic_clones':old['native_cyrillic_clones'],
'new_characters':[f'U+{c:04X}' for c in new],'new_glyphs':added,'changed_glyphs':{k:sorted(changed[k]) for k in S},'reoriented_glyphs':{k:sorted(turned[k]) for k in S},'changed_advances':adv,'italic_em':old['italic_em'],
'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':SP,'shaping':shp,'pixel_heights':ra,'native_contacts':{'Regular':[],'Italic':['ХҲ','ҠХ','ҠҲ','ҲХ','ҲҲ']},'cyrillic_languages':la,'outline_exceptions':exc}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print('новых знаков',len(new),'кириллицы',sum(0x400<=c<0x530 for c in new),{k:len(added[k]) for k in S},'изменены',m['changed_glyphs'],'повёрнуты',{k:len(turned[k]) for k in S},'ширины',adv,'манифест',len(t),'пары',len(kern),{k:{s:len(v) for s,v in pairs[k].items()} for k in S},mats)
