#!/usr/bin/env python3
import argparse, io, json, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from refined_release import FAMILY, STEM, STYLES, config, digest

PROJECT = json.loads(Path('data/params.json').read_text())['regular_release']['project_url']
FOLDERS = {'ttf': 'ttf', 'otf': 'otf', 'woff2': 'webfonts'}
FREE = {1, 3, 4, 5, 6, 25}
HEAD = ('fontRevision', 'modified', 'checkSumAdjustment')


def forms(family):
    return {family, family.replace(' ', ''), family.replace(' ', '-'), family.replace(' ', '_'), family.split(' Serif')[0]}


OLD = sorted({f for n in config()['former']['families'] for f in forms(n)}, key=len, reverse=True)
CODES = config()['former']['vendors']
TRACE = re.compile('|'.join(map(re.escape, OLD)), re.I)


def clean(text):
    return text.replace(PROJECT, '')


def files(root, stem):
    for part, kinds in (('', FOLDERS), ('VF', {'ttf': 'variable', 'woff2': 'variable'})):
        for style in STYLES:
            for kind, folder in kinds.items():
                flat = Path(root) / f'{stem}{part}-{style}.{kind}'
                yield (flat if flat.exists() else Path(root) / folder / flat.name), part, style, kind


def words(font):
    for record in font['name'].names:
        yield f'name {record.nameID}', record.toUnicode()
    yield 'OS/2 vendor', font['OS/2'].achVendID
    if 'CFF ' in font:
        table = font['CFF '].cff
        for name in table.fontNames:
            yield 'CFF name', name
        for key, value in table.topDictIndex[0].rawDict.items():
            if isinstance(value, str):
                yield f'CFF {key}', value


def raw(font):
    for tag in font.keys():
        if tag in ('GlyphOrder', 'name', 'CFF '):
            continue
        data = font.getTableData(tag)
        for name in OLD:
            if name.encode() in data or name.encode('utf-16-be') in data:
                yield tag, name


def titles(font, part, style):
    family, script = FAMILY + (' ' + part if part else ''), f'{STEM}{part}-{style}'
    cfg, names = config(), font['name']
    want = {1: family, 2: style, 4: f'{family} {style}', 5: 'Version ' + cfg['version'], 6: script, 16: None, 17: None,
            25: STEM + part + ('Italic' if style == 'Italic' else '') if part else None}
    found = {i: names.getDebugName(i) for i in want}
    bad = [(f'name {i}', found[i], want[i]) for i in want if found[i] != want[i]]
    mark = names.getDebugName(3).split(';')
    if mark[:3] != [cfg['version'], cfg['vendor'], script]:
        bad.append(('name 3', ';'.join(mark)))
    if font['OS/2'].achVendID != cfg['vendor']:
        bad.append(('OS/2 vendor', font['OS/2'].achVendID, cfg['vendor']))
    if 'CFF ' in font:
        table = font['CFF '].cff
        top = table.topDictIndex[0]
        seen = table.fontNames, top.FamilyName, top.FullName
        if seen != ([script], family, f'{family} {style}'):
            bad.append(('CFF names', *map(str, seen)))
    return bad


def drawn(font):
    glyphs = font.getGlyphSet()
    for name in font.getGlyphOrder():
        pen = RecordingPen()
        glyphs[name].draw(pen)
        yield name, glyphs[name].width, pen.value


def moved(new, old):
    bad = []
    if set(new.keys()) != set(old.keys()) or new.getGlyphOrder() != old.getGlyphOrder():
        bad.append('tables or glyph order')
    for tag in old.keys():
        if tag in ('GlyphOrder', 'name', 'CFF ', 'head', 'OS/2') or tag not in new:
            continue
        if new.getTableData(tag) != old.getTableData(tag):
            bad.append(tag)
    for tag, free in (('head', HEAD), ('OS/2', ('achVendID',))):
        a, b = ({k: v for k, v in vars(f[tag]).items() if k not in free and k != 'panose'} for f in (new, old))
        if a != b or tag == 'OS/2' and vars(new[tag].panose) != vars(old[tag].panose):
            bad.append(tag)
    if 'CFF ' in old and list(drawn(new)) != list(drawn(old)):
        bad.append('CFF ')
    a, b = ({(r.nameID, r.langID): r.toUnicode() for r in f['name'].names if r.nameID not in FREE} for f in (new, old))
    if a != b:
        bad.append('name')
    return bad


def styles(root):
    slug = FAMILY.lower().replace(' ', '-')
    for folder, name, part in (('webfonts', f'{slug}.css', ''), ('variable', f'{slug}-variable.css', 'VF')):
        path = Path(root) / folder / name
        if not path.exists():
            yield f'{folder}/{name}', 'no such file'
            continue
        text, family = path.read_text(), FAMILY + (' ' + part if part else '')
        if TRACE.search(text):
            yield name, 'former name'
        if set(re.findall(r'font-family: "([^"]+)"', text)) != {family}:
            yield name, 'family'
        for link in re.findall(r'url\("([^"]+)"\)', text):
            if not (path.parent / link).exists():
                yield name, 'broken link', link


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='build/release')
    parser.add_argument('--stem', default=STEM)
    parser.add_argument('--report', default='build/release/name.json')
    args = parser.parse_args()
    cfg, checked, failed, hashes = config(), 0, [], {}

    def ck(found, *label):
        nonlocal checked
        checked += 1
        if found:
            failed.append((*label, found))

    before = None
    if cfg.get('only_names'):
        pack = Path(cfg['baseline_archive']).read_bytes()
        assert digest(pack) == cfg['baseline_sha256']
        before = zipfile.ZipFile(io.BytesIO(pack))
    former = cfg['baseline_family'].replace(' ', '')
    for path, part, style, kind in files(args.root, args.stem):
        font = TTFont(path)
        hashes[path.name] = digest(path.read_bytes())
        ck([(place, text) for place, text in words(font) if TRACE.search(clean(text)) or any(c in text for c in CODES)], path.name, 'former name')
        ck(list(raw(font)), path.name, 'former name in a table')
        ck(titles(font, part, style), path.name, 'names')
        ck(TRACE.findall(path.name), path.name, 'file name')
        if before:
            folder = 'variable' if part else FOLDERS[kind]
            old = before.read(f'{former}-{cfg["baseline_version"]}/fonts/{folder}/{former}{part}-{style}.{kind}')
            ck(moved(font, TTFont(io.BytesIO(old))), path.name, 'more than the name differs from ' + cfg['baseline_version'])
    if (Path(args.root) / 'webfonts').exists():
        ck(list(styles(args.root)), 'stylesheets')
        ck([str(p) for p in Path(args.root).rglob('*') if TRACE.search(p.name)], 'file names')
    Path(args.report).write_text(json.dumps({'version': cfg['version'], 'family': FAMILY, 'fonts': hashes, 'passed': checked - len(failed), 'failed': failed}, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': checked - len(failed), 'failed': len(failed)}))
    for item in failed:
        print('FAIL', str(item)[:420])
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
