#!/usr/bin/env python3
"""Publish the release in the layout of the Instrument Serif repository (and of Google Fonts family repositories):
  fonts/ttf/AspapSerif-{Regular,Italic}.ttf         TrueType, from regular_release.directory (tools/build_regular_release.py, tools/build_family.py)
  fonts/otf/AspapSerif-{Regular,Italic}.otf         OpenType CFF (tools/ttf2otf.py, checked against the TTF)
  fonts/webfonts/*.woff2, aspap-serif.css           WOFF2 and an @font-face stylesheet
  fonts/variable/AspapSerifVF-*.{ttf,woff2}         one file per style with the opsz axis (tools/variable_release.py)
  docs/qa/                                          the validation reports of the builds and of this step (package-check.json)
  docs/specimen/AspapSerif-Regular-Specimen.pdf
  dist/AspapSerif-<version>.zip                     the download: one folder AspapSerif-<version>/ with
      README.txt OFL.txt AUTHORS.txt CONTRIBUTORS.txt FONTLOG.txt ai-disclosure.json SHA256SUMS.txt fonts/{ttf,otf,webfonts}/ specimen/
Licence checks (docs/legal-review.md): OFL.txt opens with the copyright lines of name ID 0 and carries the official OFL 1.1 text unchanged
(compared with the copies shipped by Instrument and Cormorant); every font has the OFL in name IDs 13/14, the AI note in name ID 10, fsType 0;
the Cormorant line only where its outline is (the Regular). Every font passes the OpenType Sanitizer.
Usage: python3 -I tools/package_release.py
"""
import base64,concurrent.futures,hashlib,io,json,os,re,shutil,subprocess,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fontTools.ttLib import TTFont
import ots
import ttf2otf
from author_em import config as author_em_config
from refined_release import FAMILY,STEM,config as refined_config

CONFIG=json.loads(Path('data/params.json').read_text())['regular_release']
AUTHOR_EM_RELEASE=CONFIG['version']==author_em_config()['version']
REFINED_RELEASE=CONFIG['version']==refined_config()['version']
SRC=Path(CONFIG['directory']);FONTS=Path(CONFIG['release_directory']);DIST=Path(CONFIG['release_archive']);QA=Path('docs/qa')
STYLES=('Regular','Italic');LEGAL=('OFL.txt','AUTHORS.txt','CONTRIBUTORS.txt','FONTLOG.txt')
REPORTS=('build-manifest.json','validation.json','kerning-validation.json','release-validation.json','quality-summary.json','family-validation.json','family-acceptance.json','fontbakery-universal.json','optical-review.json')
OFL_COPIES=('reference/instrument-serif/OFL.txt','data/cormorant-de/OFL.txt')
FORMER=refined_config()['former'];SLUG=FAMILY.lower().replace(' ','-');LATEST=DIST/CONFIG['latest_archive']
CSS="""/* {family} {version}. SIL Open Font License 1.1, see OFL.txt. */
@font-face {{
  font-family: "{family}";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("{stem}-Regular.woff2") format("woff2");
}}
@font-face {{
  font-family: "{family}";
  font-style: italic;
  font-weight: 400;
  font-display: swap;
  src: url("{stem}-Italic.woff2") format("woff2");
}}
"""
VARIABLE_CSS="""/* {family} VF {version}. SIL Open Font License 1.1, see OFL.txt. */
@font-face {{
  font-family: "{family} VF";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("{stem}VF-Regular.woff2") format("woff2");
}}
@font-face {{
  font-family: "{family} VF";
  font-style: italic;
  font-weight: 400;
  font-display: swap;
  src: url("{stem}VF-Italic.woff2") format("woff2");
}}
"""
README="""{family} {version}
{line}

{renamed}
A Cyrillic extension of Instrument Serif: Russian, Kazakh and other Cyrillic alphabets in the Regular and the Italic.
Кириллическое расширение Instrument Serif: русский, казахский и другие кириллические алфавиты, начертания Regular и Italic.
Author of the Cyrillic extension / Автор кириллического расширения: {author}.

Install / Установка
  Desktop (Windows, macOS, Linux, Figma, Adobe, Office): install both files from fonts/ttf
  (or fonts/otf; install one format, not both). On Windows and in Office take the TTF files:
  the OTF files, like those of Instrument Serif, carry no instructions for screen pixels.
  Компьютер: установите оба файла из fonts/ttf (или fonts/otf; один формат, не оба). Для Windows и Office
  берите TTF: в OTF, как и у Instrument Serif, нет подсказок для экранных пикселей.
  Web / сайт: fonts/webfonts, connect {slug}.css.
  Large headlines: fonts/variable, family {family} VF. Its axis opsz goes from 36 (the same drawing as
  the static files) to 144 (thinner hairlines). It can be installed beside the static files.
  Крупные заголовки: fonts/variable, семейство {family} VF. Ось opsz идёт от 36 (рисунок обычных файлов)
  до 144 (тонкие линии тоньше). Его можно установить рядом с обычными файлами.

Keep kerning and contextual alternates on / Держите включёнными кернинг и контекстные варианты
  Letters adjust their corners to the neighbours (calt) and kerning keeps one gap between them (kern).
  Буквы сами подстраивают углы под соседей (calt), кернинг держит между ними одинаковый просвет (kern).
  Word: both are off by default. Font dialog (Ctrl+D), Advanced: Kerning for fonts, Use Contextual Alternates.
  Word: по умолчанию выключено. Окно «Шрифт» (Ctrl+D), «Дополнительно»: кернинг и контекстные варианты.
  InDesign, Illustrator: kerning Metrics or Auto, OpenType Contextual Alternates. / Кернинг «Метрический», OpenType.
  CSS: with letter-spacing other than 0 the browser switches the alternates off; add font-feature-settings: "calt" 1.
  CSS: при ненулевом letter-spacing браузер выключает варианты; добавьте font-feature-settings: "calt" 1.

Versions: Regular {regular}, Italic {italic}. Designed for display use.
Версии: Regular {regular}, Italic {italic}. Акцидентный шрифт.
Languages: Russian, Kazakh, Ukrainian, Belarusian, Serbian, Macedonian, Bulgarian, Tatar, Bashkir, Kyrgyz, Tajik,
Mongolian, Chuvash and others; the inherited Latin is unchanged. Letters outside Russian and Kazakh have not yet
been reviewed by native readers.
Языки: русский, казахский, украинский, белорусский, сербский, македонский, болгарский, татарский, башкирский,
киргизский, таджикский, монгольский, чувашский и другие; исходная латиница без изменений. Буквы за пределами
русского и казахского пока не проверяли носители этих языков.
Fractions: frac. Superscripts and subscripts: sups, subs, sinf. Punctuation for all-capital text: case.
Дроби: frac. Верхние и нижние цифры: sups, subs, sinf. Знаки препинания для набора прописными: case.
Tabular figures: enable tnum. / Табличные цифры: включите tnum.
Italic arched л is the default; ss10 restores the previous diagonal form.
Курсивная л с округлой аркой — основная; ss10 включает прежнюю диагональную форму.
Capital ligatures: dlig. Regular upright forms: ss11.
Лигатуры прописных: dlig. Прямые формы в Regular: ss11.
In the Regular ss11 also brings back the flat г and ғ of the releases before 1.124; ss09 gives the older angular tails.
В Regular ss11 также возвращает плоские г и ғ, какими они были до 1.124; ss09 включает прежние угловые хвосты.
The italic г and ғ are handwritten since 1.127, ss04 gives the printed ones.
С 1.127 курсивные г и ғ рукописные, ss04 включает печатные.
Since 1.130 the added letters are drawn with the curves of Instrument Serif; the OTF carries those curves.
С 1.130 добавленные буквы нарисованы кривыми Instrument Serif, в OTF лежат эти же кривые.
Since 1.126 the printed т is the default in the Regular and ss08 gives the three-legged т; in the Italic it is
the other way round, with the printed т in ss03.
С 1.126 в Regular основная т печатная, а ss08 включает трёхногую; в Italic наоборот, печатная т в ss03.
family.html is a live-font specimen. Family-Specimen.pdf contains outline examples of both styles and features.
family.html — образец с живым текстом; Family-Specimen.pdf — векторные образцы обоих начертаний и функций.

Licence / Лицензия
  SIL Open Font License 1.1 (OFL.txt). Free to use in any work, commercial included: print, logos, sites, apps.
  The font file itself may not be sold on its own; a modified version must stay under the OFL, and the names
  of the authors may not be used to promote it without their permission. The exact conditions are in OFL.txt.
  Можно использовать в любых работах, в том числе коммерческих. Нельзя продавать сам файл шрифта отдельно;
  изменённая версия остаётся под OFL, имена авторов нельзя использовать для её рекламы без их согласия.
  Точные условия в OFL.txt.

AI / ИИ
  The Cyrillic outlines were made with AI assistance (Anthropic Claude, OpenAI Codex) under the direction of the
  author; the Latin is Instrument Serif, unchanged. ai-disclosure.json, FONTLOG.txt.
  Кириллица сделана с помощью ИИ под руководством автора; латиница Instrument Serif не изменена.

Authors / Авторы: AUTHORS.txt, CONTRIBUTORS.txt. Source / Исходники: {url}
"""


RENAMED=(("""Up to {last} this family was called {former}. Aspap is the Kazakh word for an instrument. Programs see a new
family: in finished documents replace the font once.""",""" The letters, the spacing and the features are those of {last}."""),
         ("""До выпуска {last} включительно семейство называлось {former}. Аспап по-казахски инструмент. Для программ это новое
семейство: в готовых документах замените шрифт один раз.""",""" Буквы, интервалы и функции те же, что в {last}."""))


VARIABLE=[Path('variable')/f'{STEM}VF-{s}.{e}' for s in STYLES for e in ('ttf','woff2')]


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def publish_latest(archive):
    """Refresh the single download link after validating the versioned release."""
    archive=Path(archive)
    assert archive.name==f'{STEM}-{CONFIG["version"]}.zip'
    latest=LATEST
    pending=DIST/f'.{LATEST.name}.tmp'
    shutil.copyfile(archive,pending)
    assert sha(pending)==sha(archive)
    pending.replace(latest)
    metadata={'version':CONFIG['version'],'date':CONFIG['date'],'archive':archive.name,
              'download':latest.name,'sha256':sha(latest),'styles':list(STYLES)}
    pending=DIST/'.latest.json.tmp'
    pending.write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    pending.replace(DIST/'latest.json')
    return metadata


def ofl_body(path):return Path(path).read_text().split('-----------------------------------------------------------',1)[1]


def check_licence(fonts):
    checks={};ck=lambda label,ok:checks.__setitem__(label,bool(ok))
    text=Path('OFL.txt').read_text();head=text.split('\n\nThis Font Software')[0].splitlines()
    for p in OFL_COPIES:
        if Path(p).exists():ck('OFL.txt body is the official OFL 1.1 text ('+p+')',ofl_body('OFL.txt')==ofl_body(p))
    ck('OFL.txt preamble names OFL 1.1 and its FAQ address','This Font Software is licensed under the SIL Open Font License, Version 1.1.' in text and 'https://openfontlicense.org' in text)
    lines=CONFIG['copyright'].split(', Copyright ');lines=[lines[0]]+['Copyright '+x for x in lines[1:]]
    ck('OFL.txt opens with the project copyright lines',head[:len(lines)]==lines)
    ck('OFL.txt carries the Cormorant line',CONFIG['copyright_cormorant'].split(': ',1)[1] in text)
    ck('no Reserved Font Name claimed','Reserved Font Name' not in '\n'.join(head))
    for style,f in fonts.items():
        n=f['name'];c=n.getDebugName(0)
        ck(style+': name 0 = project copyright'+(' + Cormorant' if style=='Regular' else ''),c==(CONFIG['copyright']+'; '+CONFIG['copyright_cormorant'] if style=='Regular' else CONFIG['copyright']))
        ck(style+': name 13/14 OFL 1.1',n.getDebugName(13).startswith('This Font Software is licensed under the SIL Open Font License, Version 1.1') and n.getDebugName(14)=='https://openfontlicense.org')
        ck(style+': name 10 AI note',CONFIG['ai_note'] in (n.getDebugName(10) or ''))
        ck(style+': full Cyrillic author in designer metadata',CONFIG['cyrillic_author'] in (n.getDebugName(9) or ''))
        ck(style+': manufacturer identity',n.getDebugName(8)==CONFIG['manufacturer'])
        ck(style+': name 1 not Instrument Serif',n.getDebugName(1)==FAMILY and 'Instrument' not in n.getDebugName(6))
        ck(style+': installable and editable (fsType 0)',f['OS/2'].fsType==0)
    for p in LEGAL:ck(p+' present',Path(p).exists())
    ck('AUTHORS.txt names the Cyrillic author',CONFIG['cyrillic_author'] in Path('AUTHORS.txt').read_text())
    json.loads(Path('font/ai-disclosure.json').read_text());ck('ai-disclosure.json is valid JSON',True)
    return checks


def main():
    approved=json.loads(Path('data/premium-decisions.json').read_text()).get('approved_fonts',{})
    current={s:sha(SRC/f'{STEM}-{s}.ttf') for s in STYLES}
    if approved!=current:raise RuntimeError('Optical review is not current: inspect the proofs and record the accepted font hashes in data/premium-decisions.json')
    for d in ('ttf','otf','webfonts','variable'):(FONTS/d).mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True);Path('docs/specimen').mkdir(parents=True,exist_ok=True);DIST.mkdir(exist_ok=True)
    italic_version=TTFont(SRC/f'{STEM}-Italic.ttf')['name'].getDebugName(5).replace('Version ','')
    files={};otf_checks={}
    for s in STYLES:
        ttf=FONTS/'ttf'/f'{STEM}-{s}.ttf';shutil.copyfile(SRC/ttf.name,ttf)
        woff=FONTS/'webfonts'/f'{STEM}-{s}.woff2';shutil.copyfile(SRC/woff.name,woff)
        otf=FONTS/'otf'/f'{STEM}-{s}.otf';ttf2otf.convert(ttf,otf)
        files[s]=(ttf,otf,woff)
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        otf_checks=dict(zip(STYLES,pool.map(ttf2otf.check,[files[s][0] for s in STYLES],[files[s][1] for s in STYLES])))
    assert not any(c['over_limit'] for c in otf_checks.values()),otf_checks
    (FONTS/'webfonts'/f'{SLUG}.css').write_text(CSS.format(version=CONFIG['version'],family=FAMILY,stem=STEM))
    for p in VARIABLE:shutil.copyfile(SRC/p.name,FONTS/p)
    (FONTS/'variable'/f'{SLUG}-variable.css').write_text(VARIABLE_CSS.format(version=CONFIG['version'],family=FAMILY,stem=STEM))
    current_reports = REPORTS
    if AUTHOR_EM_RELEASE or REFINED_RELEASE:
        current_reports=('build-manifest.json','quality-summary.json','family-validation.json','family-acceptance.json','fontbakery-universal.json','optical-review.json')
    for r in current_reports:
        if (SRC/r).exists():shutil.copyfile(SRC/r,QA/r)
    specimen=Path(f'docs/specimen/{STEM}-Regular-Specimen.pdf');shutil.copyfile(SRC/'specimen.pdf',specimen)
    family_specimen=Path(f'docs/specimen/{STEM}-Family-Specimen.pdf');shutil.copyfile(SRC/'family-specimen.pdf',family_specimen)
    if '--browser' in sys.argv:subprocess.run(['node','tools/check_browser.cjs'],check=True)
    checks=check_licence({s:TTFont(files[s][0]) for s in STYLES})
    for s in STYLES:
        for p in files[s]:
            r=ots.sanitize(str(p),os.devnull,capture_output=True);checks['OpenType Sanitizer '+p.name]=r.returncode==0
        checks[s+': WOFF2 = TTF tables']=all(TTFont(files[s][2]).getTableData(t)==TTFont(files[s][0]).getTableData(t) for t in TTFont(files[s][0]).keys() if t not in ('GlyphOrder','head'))
    if not all(checks.values()):raise RuntimeError('Package validation failed: '+str([k for k,v in checks.items() if not v]))
    for name in ('family-acceptance.json','quality-summary.json'):
        assert (SRC/name).exists(), 'Run make quality before packaging'
    if CONFIG['version']=='1.116':
        # Validate the six files that will actually enter the archive, before
        # writing the immutable ZIP or refreshing its public latest alias.
        subprocess.run([sys.executable,'-I','tools/check_italic_revision.py','--root',str(FONTS)],check=True)
    if REFINED_RELEASE:
        subprocess.run([sys.executable,'-I','tools/check_name.py','--root',str(FONTS),'--report',f'docs/qa/name-{CONFIG["version"]}.json'],check=True)
        subprocess.run([sys.executable,'-I','tools/check_refined.py','--root',str(FONTS),'--report',f'docs/qa/refined-{CONFIG["version"]}.json'],check=True)
        subprocess.run([sys.executable,'-I','tools/check_curves.py','--report',f'docs/qa/curves-{CONFIG["version"]}.json'],check=True)
        subprocess.run([sys.executable,'-I','tools/check_variable.py','--root',str(FONTS),'--report',f'docs/qa/variable-{CONFIG["version"]}.json'],check=True)
        subprocess.run([sys.executable,'-I','tools/check_files.py','--root',str(FONTS),'--report',f'docs/qa/files-{CONFIG["version"]}.json'],check=True)
    if AUTHOR_EM_RELEASE:
        subprocess.run([sys.executable,'-I','tools/check_author_em.py','--root',str(FONTS),'--report','docs/qa/author-em-final.json'],check=True)
    qa=json.loads((SRC/'quality-summary.json').read_text())
    assert qa['fonts']=={p.name:sha(p) for s in STYLES for p in files[s] if p.suffix=='.ttf'}, 'QA is stale'
    acceptance=json.loads((SRC/'family-acceptance.json').read_text())
    assert acceptance['failed']==0 and {r['style']:r['sha256'] for r in acceptance['fonts']}==current, 'Functional acceptance is stale'
    optical=json.loads((SRC/'optical-review.json').read_text())
    assert {s:r['sha256'] for s,r in optical['styles'].items()}==current, 'Optical measurements are stale'
    # Embed WOFF2 in the downloadable specimen so it also opens offline as a
    # file:// document, without cross-origin restrictions on adjacent files.
    live=Path('docs/specimen/family.html').read_text()
    for s in STYLES:
        woff=FONTS/'webfonts'/f'{STEM}-{s}.woff2'
        live=live.replace('../../fonts/webfonts/'+woff.name,'data:font/woff2;base64,'+base64.b64encode(woff.read_bytes()).decode())
        woff=FONTS/'variable'/f'{STEM}VF-{s}.woff2'
        live=live.replace('../../fonts/variable/'+woff.name,'data:font/woff2;base64,'+base64.b64encode(woff.read_bytes()).decode())
    assert '../../fonts/' not in live
    # the download
    root=f'{STEM}-{CONFIG["version"]}';title=f'{FAMILY} {CONFIG["version"]}'
    members={'README.txt':README.format(family=FAMILY,slug=SLUG,renamed=''.join((line+same*bool(refined_config().get('only_names'))).format(former=FORMER['families'][-1],last=FORMER['last'])+'\n' for line,same in RENAMED),version=CONFIG['version'],line='='*len(title),regular=CONFIG['version'],italic=italic_version,url=CONFIG['project_url'],author=CONFIG['cyrillic_author']).encode(),
             'ai-disclosure.json':Path('font/ai-disclosure.json').read_bytes(),'specimen/'+specimen.name:specimen.read_bytes(),
             'specimen/'+family_specimen.name:family_specimen.read_bytes(),
             # Inside the archive fonts/ is one level above specimen/.
             'specimen/family.html':live.encode()}
    alternate_proof=Path(f'docs/specimen/{STEM}-El-Alternate-{CONFIG["version"]}.pdf')
    if alternate_proof.exists():
        members['specimen/'+alternate_proof.name]=alternate_proof.read_bytes()
    revision_proof=Path(f'docs/specimen/{STEM}-Italic-Revision-{CONFIG["version"]}.pdf')
    if revision_proof.exists():
        members['specimen/'+revision_proof.name]=revision_proof.read_bytes()
    author_proof=Path(f'docs/specimen/{STEM}-Author-Em-{CONFIG["version"]}.pdf')
    if AUTHOR_EM_RELEASE:
        assert author_proof.exists(), 'Generate the author em proof before packaging'
        members['specimen/'+author_proof.name]=author_proof.read_bytes()
    refined_proof=Path(f'docs/specimen/{STEM}-Refined-{CONFIG["version"]}.pdf')
    if REFINED_RELEASE:
        assert refined_proof.exists()
        members['specimen/'+refined_proof.name]=refined_proof.read_bytes()
    for p in LEGAL:members[p]=Path(p).read_bytes()
    for s in STYLES:
        for p in files[s]:members['fonts/'+p.parent.name+'/'+p.name]=p.read_bytes()
    members[f'fonts/webfonts/{SLUG}.css']=(FONTS/'webfonts'/f'{SLUG}.css').read_bytes()
    for p in VARIABLE+[Path(f'variable/{SLUG}-variable.css')]:members['fonts/'+p.as_posix()]=(FONTS/p).read_bytes()
    members['SHA256SUMS.txt']=''.join(hashlib.sha256(members[m]).hexdigest()+'  '+m+'\n' for m in sorted(members)).encode()
    archive=DIST/f'{root}.zip';date=tuple(map(int,CONFIG['date'].split('-')))+(0,0,0)
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as z:
        dirs={root+'/'}|{root+'/'+'/'.join(m.split('/')[:k])+'/' for m in members for k in range(1,m.count('/')+1)}
        for d in sorted(dirs):
            info=zipfile.ZipInfo(d,date_time=date);info.external_attr=0o40755<<16;z.writestr(info,b'')
        for m in sorted(members):
            info=zipfile.ZipInfo(root+'/'+m,date_time=date);info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,members[m])
    content=buffer.getvalue()
    if archive.exists():
        if archive.read_bytes()!=content:
            raise RuntimeError(f'{archive} already exists with different content; increment the family version. Existing releases are immutable.')
    else:archive.write_bytes(content)
    with zipfile.ZipFile(archive) as z:
        checks['archive opens and every member is intact']=z.testzip() is None
        checks['archive fonts identical to fonts/']=all(z.read(root+'/fonts/'+p.parent.name+'/'+p.name)==p.read_bytes() for s in STYLES for p in files[s]) and all(z.read(root+'/fonts/'+p.as_posix())==(FONTS/p).read_bytes() for p in VARIABLE)
    report=dict(version=CONFIG['version'],italic_version=italic_version,archive=str(archive),archive_sha256=sha(archive),
                members=sorted(members),otf=otf_checks,checks=checks,passed=sum(checks.values()),failed=[k for k,v in checks.items() if not v])
    (QA/'package-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(archive=str(archive),passed=report['passed'],failed=report['failed'],otf={s:otf_checks[s]['hausdorff_worst'] for s in STYLES}),ensure_ascii=False))
    if report['failed']:sys.exit(1)
    pinned=CONFIG.get('latest_pinned')
    if pinned and pinned!=CONFIG['version']:
        assert json.loads((DIST/'latest.json').read_text())['version']==pinned
        assert sha(LATEST)==sha(DIST/CONFIG['latest_pinned_archive'])
        print('latest stays at '+pinned)
    else:publish_latest(archive)


if __name__=='__main__':main()
