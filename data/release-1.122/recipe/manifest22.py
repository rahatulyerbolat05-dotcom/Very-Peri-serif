import hashlib,json,os,sys
from pathlib import Path
R=Path(os.environ.get('VERY_PERI_REPO',Path(__file__).resolve().parents[3]));sys.path.insert(0,str(R/'tools'));os.chdir(R)
import numpy as np
from fontTools.ttLib import TTFont
from outline_rules import drawn,survey
from refined_release import outline
from text_rules import Setter,heights,kerning
D=Path('data/release-1.122');V='1.122';B='1.121';S=('Regular','Italic')
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
base=lambda k:Path(f'data/release-{B}/masters/{k}.ttf').read_bytes()
M={k:TTFont(D/f'masters/{k}.ttf') for k in S};O={k:TTFont(f'data/release-{B}/masters/{k}.ttf') for k in S};N={k:TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{k}.ttf') for k in S}
exc={};pairs={};mats={}
for k in S:
    a,b=O[k],M[k];assert a.getGlyphOrder()==b.getGlyphOrder() and a.getBestCmap()==b.getBestCmap()
    x,y=a.getGlyphSet(),b.getGlyphSet();assert all(outline(a,x,n)==outline(b,y,n) and a['hmtx'][n]==b['hmtx'][n] for n in a.getGlyphOrder())
    print(k,'таблицы, которые изменились',[t for t in a.reader.keys() if a.reader[t]!=b.reader[t]])
    exc[k]={r:{n:[list(q) for q in v] for n,v in d.items()} for r,d in survey(b,drawn(b,N[k])).items()};assert exc[k]==old['outline_exceptions'][k]
    cm=a.getBestCmap();ch=[c for c in sorted(cm) if c>=32];ix=np.array([a.getReverseGlyphMap()[cm[c]] for c in ch]);mats[k]={};pairs[k]={}
    for sc in('latn','cyrl'):
        p,q=kerning(a,sc),kerning(b,sc);d=q-p;mats[k][sc]={'changed_pairs':int(np.count_nonzero(d)),'sha256':sha(q.astype('<i4').tobytes())}
        e=d[np.ix_(ix,ix)];pairs[k][sc]={chr(ch[i])+chr(ch[j]):[int(p[ix[i],ix[j]]),int(q[ix[i],ix[j]])] for i,j in zip(*np.nonzero(e))}
    assert all(pairs[k]['cyrl'].get(w)==v for w,v in pairs[k]['latn'].items())
    pairs[k]={'all_scripts':pairs[k]['latn'],'cyrillic_only':{w:v for w,v in pairs[k]['cyrl'].items() if w not in pairs[k]['latn']}}
kern=json.dumps(pairs,ensure_ascii=False,indent=1)+'\n';(D/'kerning-changes.json').write_text(kern)
rows={'Regular':{'row':[['Yo',3,'Уо Уө Уе Ус Уф'],['Ya',3,'Уа'],['Yx',4,'Уж Ух Уу Уү Уұ'],['Yd',4,'Уд Ум'],['Yn',4,'Ун Уп Ур Ут']],
'overhang':[['Го',4,'Гу Гү Гұ Гж Гг Гм Гх Гч Гд Ғо Ғу Ғү Ғұ Ғж Ғг Ғм Ғх Ғч Ғд']],'tail clearance':[[66,3,'қ, ң, ц, щ,']]},
'Italic':{'row':[['Yo',8,'Уо Уө Уе Ус Уф'],['Ya',8,'Уа'],['Yd',9,'Уд Ув Ул Уә'],['Yn',8,'Ун Ум Уп Ут']],'overhang':[],'tail clearance':[[66,2,'қ, ң, ц, щ, ҷ, ҳ,']]}}
for k in S:
    n,o=Setter((D/f'masters/{k}.ttf').read_bytes()),Setter(base(k))
    for rule,f,g in(('row',n.white,o.white),('overhang',n.overhang,o.overhang),('tail clearance',n.clearance,o.clearance)):
        c=bad=0
        for ref,t,ws in rows[k][rule]:
            for w in ws.split():
                want=f(ref) if isinstance(ref,str) else ref;was=g(ref) if isinstance(ref,str) else ref;c+=1;bad+=abs(g(w)-was)>t;assert abs(f(w)-want)<=t,(k,rule,w,f(w),want)
        print(k,rule,'пар',c,'нарушено в',B,bad,' '.join(f'{w}:{g(w):.0f}>{f(w):.0f}' for r in rows[k][rule] for w in r[2].split()),'образцы',[(r[0],round(f(r[0])) if isinstance(r[0],str) else r[0]) for r in rows[k][rule]])
    for ref,t,ws in old['spacing'][k]:
        want=n.gap(ref) if isinstance(ref,str) else ref
        for w in ws.split():assert abs(n.gap(w)-want)<=t,(k,w)
    for case in old['shaping']:assert [g[0] for g in n.set(case['text'],{q:True for q in case['features']},case['language'])]==case['glyphs'][k],(k,case)
    raw=(D/f'masters/{k}.ttf').read_bytes();rule=old['pixel_heights']
    for px in('12','16','24'):
        for key,want in zip(('lowercase','capitals'),rule['sizes'][px]):assert all(abs(h-want)<=rule['tolerance'] for h in heights(raw,rule[key],int(px)).values()),(k,px,key)
m={'version':V,'date':'2026-12-24','baseline_version':B,'baseline_archive':f'dist/VeryPeriSerif-{B}.zip','baseline_sha256':sha(Path(f'dist/VeryPeriSerif-{B}.zip').read_bytes()),
'masters':{k:{'path':str(D/f'masters/{k}.ttf'),'sha256':sha((D/f'masters/{k}.ttf').read_bytes())} for k in S},'native_cyrillic_clones':old['native_cyrillic_clones'],
'new_characters':[],'extension_characters':''.join(chr(int(c[2:],16)) for c in old['new_characters']),'new_glyphs':{k:[] for k in S},'changed_glyphs':{k:[] for k in S},'reoriented_glyphs':{k:[] for k in S},'changed_advances':{k:[] for k in S},'italic_em':old['italic_em'],
'kerning':{'changes':str(D/'kerning-changes.json'),'sha256':sha(kern.encode()),'matrices':mats},'spacing':old['spacing'],'rows':rows,'shaping':old['shaping'],'pixel_heights':old['pixel_heights'],'native_contacts':old['native_contacts'],'cyrillic_languages':old['cyrillic_languages'],'outline_exceptions':exc}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==json.loads(json.dumps(m));(D/'manifest.json').write_text(t)
print({k:{s:len(v) for s,v in pairs[k].items()} for k in S},mats,'манифест',len(t),'пары',len(kern))
