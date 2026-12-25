#!/usr/bin/env python3
import copy, datetime, hashlib, io, json, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.misc.timeTools import timestampSinceEpoch

MANIFEST = Path('data/release-1.126/manifest.json')
STYLES = ('Regular', 'Italic')
SHARED = ('GSUB', 'GPOS', 'GDEF', 'name', 'cmap', 'STAT', 'meta', 'OS/2')


def config():
    return json.loads(MANIFEST.read_text())


def is_current(font):
    return font['name'].getDebugName(5) == 'Version ' + config()['version']


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def baseline(style, fmt='ttf'):
    cfg = config()
    raw = Path(cfg['baseline_archive']).read_bytes()
    assert digest(raw) == cfg['baseline_sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        return archive.read(f'VeryPeriSerif-{cfg["baseline_version"]}/fonts/{fmt}/VeryPeriSerif-{style}.{fmt}')


def master(style):
    record = config()['masters'][style]
    raw = Path(record['path']).read_bytes()
    assert digest(raw) == record['sha256']
    return raw


def outline(font, glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return pen.value


def changed(new, old):
    a, b = new.getGlyphSet(), old.getGlyphSet()
    known = set(old.getGlyphOrder())
    return [n for n in new.getGlyphOrder() if n not in known or outline(new, a, n) != outline(old, b, n)
            or new['hmtx'][n][0] != old['hmtx'][n][0]]


def convert(src, dst):
    tt = TTFont(src)
    style = 'Italic' if tt['post'].italicAngle else 'Regular'
    old = TTFont(io.BytesIO(baseline(style)))
    otf = TTFont(io.BytesIO(baseline(style, 'otf')))
    otf.recalcTimestamp = False
    order = tt.getGlyphOrder()
    assert order[:len(old.getGlyphOrder())] == old.getGlyphOrder() == otf.getGlyphOrder()
    cff = otf['CFF '].cff
    top = cff.topDictIndex[0]
    strings = top.CharStrings
    glyphs = tt.getGlyphSet()
    private = strings['A'].private
    for name in changed(tt, old):
        pen = T2CharStringPen(tt['hmtx'][name][0], glyphs, roundTolerance=0)
        pen.round = lambda value: round(value * 65536) / 65536
        glyphs[name].draw(ReverseContourPen(pen))
        program = pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
        if name in strings.charStrings:
            strings[name] = program
        else:
            strings.charStringsIndex.append(program)
            strings.charStrings[name] = len(strings.charStringsIndex) - 1
            if name not in top.charset:
                top.charset.append(name)
    top.version = config()['version']
    otf.setGlyphOrder(order)
    otf['hmtx'] = copy.deepcopy(tt['hmtx'])
    for tag in SHARED:
        otf[tag] = DefaultTable(tag)
        otf[tag].data = tt.getTableData(tag)
    for field in ('created', 'modified', 'fontRevision'):
        setattr(otf['head'], field, getattr(tt['head'], field))
    otf['maxp'].numGlyphs = len(order)
    otf.save(dst)
    return dst


def build(style):
    cfg = config()
    font = TTFont(io.BytesIO(master(style)))
    font.recalcTimestamp = False
    old = TTFont(io.BytesIO(baseline(style)))
    glyphs = hashlib.sha256(b''.join(font['glyf'][n].compile(font['glyf']) for n in font.getGlyphOrder())).hexdigest()[:12]
    values = {1: 'Very Peri Serif', 3: f'{cfg["version"]};VPER;VeryPeriSerif-{style};{glyphs}', 4: f'Very Peri Serif {style}',
              5: 'Version ' + cfg['version'], 6: f'VeryPeriSerif-{style}'}
    for record in font['name'].names:
        if record.nameID in values:
            record.string = values[record.nameID]
        elif record.nameID < 256:
            assert record.toUnicode() == old['name'].getDebugName(record.nameID), record.nameID
    modified = datetime.datetime.fromisoformat(cfg['date']).replace(tzinfo=datetime.timezone.utc)
    font['head'].fontRevision = float(cfg['version'])
    font['head'].created = old['head'].created
    font['head'].modified = timestampSinceEpoch(int(modified.timestamp()))
    return font


def main():
    cfg = config()
    version = cfg['version']
    out = Path('build/release')
    out.mkdir(parents=True, exist_ok=True)
    release = json.loads(Path('data/params.json').read_text())['regular_release']
    assert (release['version'], release['date']) == (version, cfg['date'])
    drawings = {}
    for style in STYLES:
        font = build(style)
        path = out / f'VeryPeriSerif-{style}.ttf'
        font.save(path)
        web = TTFont(path)
        web.recalcTimestamp = False
        web.flavor = 'woff2'
        web.save(path.with_suffix('.woff2'))
        convert(path, path.with_suffix('.otf'))
        drawings[style] = changed(TTFont(path), TTFont(io.BytesIO(baseline(style))))
    from build_family import validate
    report = {'version': version, 'source': str(MANIFEST),
              'checks': validate(out / 'VeryPeriSerif-Regular.ttf', out / 'VeryPeriSerif-Italic.ttf'),
              'native_cyrillic_clones': cfg['native_cyrillic_clones']}
    for style in STYLES:
        path = out / f'VeryPeriSerif-{style}.ttf'
        report[style.lower()] = {'file': path.name, 'version': version, 'sha256': digest(path.read_bytes())}
    (out / 'family-validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    files = sorted(p for p in out.glob('VeryPeriSerif-*') if p.suffix in ('.ttf', '.otf', '.woff2'))
    (out / 'build-manifest.json').write_text(json.dumps({
        'family': 'Very Peri Serif', 'version': version, 'method': 'Pinned masters over the pinned previous release',
        'baseline_archive': cfg['baseline_archive'], 'baseline_sha256': cfg['baseline_sha256'], 'masters': cfg['masters'],
        'changed_or_new_drawings': drawings, 'fonts': {p.name: digest(p.read_bytes()) for p in files}}, ensure_ascii=False, indent=2) + '\n')
    from build_regular_release import specimen
    specimen(out / 'VeryPeriSerif-Regular.ttf', out / 'specimen.pdf', release)
    print(f'Built {version}', {s: len(v) for s, v in drawings.items()})


if __name__ == '__main__':
    main()
