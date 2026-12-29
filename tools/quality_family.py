#!/usr/bin/env python3
"""Fresh offline FontBakery Universal and Hyperglot checks of both final TTFs."""
import concurrent.futures
import hashlib
import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path
from hyperglot.checker import FontChecker
from hyperglot.languages import Languages
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refined_release import baseline,config

KNOWN_WARNINGS={'<FontBakeryCheck:contour_count>'}


def supported(path):
    checker=FontChecker(str(path))
    return {iso for iso in Languages().keys() if checker.supports_language(iso)}


def warned(report):
    return [{'font':c.get('filename'),'check':c['key'][1],
             'messages':[l['message'] for l in c['logs'] if l['status']=='WARN']}
            for section in report['sections'] for c in section['checks']
            if any(l['status']=='WARN' for l in c['logs'])]


def main():
    root=Path('build/release');root.mkdir(parents=True,exist_ok=True)
    fonts=[root/f'VeryPeriSerif-{s}.ttf' for s in ('Regular','Italic')]
    report=root/'fontbakery-universal.json'
    report.unlink(missing_ok=True)
    with (root/'fontbakery-universal.log').open('w') as log:
        result=subprocess.run([sys.executable,'-m','fontbakery','check-universal','--skip-network',
                               '--no-progress','--no-colors','--json',str(report),*map(str,fonts)],
                              stdout=log,stderr=subprocess.STDOUT)
    if not report.exists():
        raise RuntimeError('FontBakery did not produce a current report; see '+str(log.name))
    fb=json.loads(report.read_text())
    if result.returncode or fb['result'].get('FAIL',0) or fb['result'].get('ERROR',0):
        raise RuntimeError('FontBakery failed: '+str(fb['result']))
    warnings=warned(fb);fresh=[(w['font'],w['check']) for w in warnings if w['check'] not in KNOWN_WARNINGS]
    if fresh:
        raise RuntimeError('FontBakery has new warnings: '+str(fresh))
    languages={};counts={};wanted=config()['cyrillic_languages']
    previous=[root/('previous-'+path.name) for path in fonts]
    for path in previous:path.write_bytes(baseline(path.stem.split('-')[2]))
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        known=dict(zip(previous+fonts,pool.map(supported,previous+fonts)))
    for path,earlier in zip(fonts,previous):
        before,found=known[earlier],known[path];earlier.unlink()
        languages[path.name]={iso:iso in found for iso in wanted}
        assert all(languages[path.name].values()),sorted(set(wanted)-found)
        assert not before-found,sorted(before-found)
        counts[path.name]={'previous_release':len(before),'this_release':len(found)}
    summary={'fonts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in fonts},
             'tools':{m:importlib.metadata.version(m) for m in ('fonttools','fontbakery','hyperglot','uharfbuzz')},
             'fontbakery_profile':'universal','network_checks':'SKIPPED','fontbakery':fb['result'],
             'warnings':warnings,'hyperglot_primary_with_shaping':languages,'hyperglot_languages':counts,'failed':0}
    (root/'quality-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':main()
