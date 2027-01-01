import hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parents[3];os.chdir(R)
V,B='1.129','1.128';D=Path(f'data/release-{V}');S=('Regular','Italic')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
old=json.loads(Path(f'data/release-{B}/manifest.json').read_text())
for r in [*old['masters'].values(),old['variable']['thin']]:assert sha(r['path'])==r['sha256'],r['path']
pairs={k:{s:{} for s in('all_scripts','latin_only','cyrillic_only')} for k in S}
changes=D/'kerning-changes.json';changes.write_text(json.dumps(pairs,indent=1)+'\n')
archive=f'dist/VeryPeriSerif-{B}.zip';none={k:[] for k in S};same={k:{} for k in S}
name={'family':'Aspap Serif','vendor':'ASPP','only_names':True,'former':{'families':['Very Peri Serif'],'vendors':['VPER'],'last':B}}
m={'version':V,'date':'2027-01-02',**name,'baseline_version':B,'baseline_family':'Very Peri Serif'}
m|={k:v for k,v in old.items() if k not in m}
m|={'baseline_archive':archive,'baseline_sha256':sha(archive),'new_characters':[],'new_glyphs':none,'changed_glyphs':none,'shifted_glyphs':same,'reoriented_glyphs':none,'new_programs':none,'changed_advances':none,'moved_forms':same}
m['kerning']={'changes':str(changes),'sha256':sha(changes),'matrices':{k:{s:{**r,'changed_pairs':0} for s,r in old['kerning']['matrices'][k].items()} for k in S}}
def compact(x,l=0):
    p=' '*l
    if isinstance(x,dict) and x and l<4:return '{\n'+',\n'.join(p+' '+json.dumps(k,ensure_ascii=False)+': '+compact(v,l+1) for k,v in x.items())+'\n'+p+'}'
    return json.dumps(x,ensure_ascii=False)
t=compact(m)+'\n';assert json.loads(t)==m;(D/'manifest.json').write_text(t);print('манифест',V,len(t))
