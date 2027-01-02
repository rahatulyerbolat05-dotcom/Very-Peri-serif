#!/usr/bin/env python3
import copy, datetime, hashlib, io, json, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.misc.roundTools import otRound
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.timeTools import timestampSinceEpoch
from cff_outlines import put, share

MANIFEST = Path('data/release-1.130/manifest.json')
NATIVE = Path('reference/instrument-serif/fonts')
STYLES = ('Regular', 'Italic')
SHARED = ('GSUB', 'GPOS', 'GDEF', 'name', 'cmap', 'STAT', 'meta', 'OS/2')


def config():
    return json.loads(MANIFEST.read_text())


FAMILY = config()['family']
STEM = FAMILY.replace(' ', '')


def is_current(font):
    return font['name'].getDebugName(5) == 'Version ' + config()['version']


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def baseline(style, fmt='ttf'):
    cfg = config()
    raw = Path(cfg['baseline_archive']).read_bytes()
    assert digest(raw) == cfg['baseline_sha256']
    stem = cfg['baseline_family'].replace(' ', '')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        return archive.read(f'{stem}-{cfg["baseline_version"]}/fonts/{fmt}/{stem}-{style}.{fmt}')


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


def native(style, fmt='ttf'):
    return TTFont(NATIVE / fmt / f'InstrumentSerif-{style}.{fmt}')


def origins(font, style):
    first = native(style)
    own, glyphs = first.getGlyphSet(), font.getGlyphSet()
    drawings = {n: repr(outline(first, own, n)) for n in first.getGlyphOrder() if first['glyf'][n].numberOfContours}
    same = {drawing: n for n, drawing in reversed(drawings.items())}
    return {n: n if n in own else same.get(repr(outline(font, glyphs, n))) for n in font.getGlyphOrder()
            if n in own or not font['glyf'][n].isComposite()}


def curves(style):
    record = config()['curves']
    raw = Path(record['path']).read_bytes()
    assert digest(raw) == record['sha256']
    return json.loads(raw)[style]


def trace(lines, pen):
    for line in lines:
        spots = [(*map(int, p.rstrip('~').split(',')), p[-1] != '~') for p in line.split(' ')]
        pen.moveTo(spots[0][:2])
        handles = []
        for x, y, on in spots[1:] + spots[:1]:
            if not on:
                handles.append((x, y))
            elif handles:
                pen.curveTo(*handles, (x, y))
                handles = []
            elif (x, y) != spots[0][:2]:
                pen.lineTo((x, y))
        pen.closePath()


def placer(font, style):
    known, source, drawn = origins(font, style), native(style, 'otf').getGlyphSet(), curves(style)
    glyphs = font.getGlyphSet()

    def place(name, pen, x=0, y=0):
        moved = TransformPen(pen, (1, 0, 0, 1, x, y))
        if name not in known:
            for part in font['glyf'][name].components:
                place(part.glyphName, pen, x + part.x, y + part.y)
        elif known[name]:
            source[known[name]].draw(moved)
        elif name in drawn:
            trace(drawn[name]['base'], moved)
        else:
            glyphs[name].draw(ReverseContourPen(moved))

    return place


def convert(src, dst):
    tt = TTFont(src)
    style = 'Italic' if tt['post'].italicAngle else 'Regular'
    otf = TTFont(io.BytesIO(baseline(style, 'otf')))
    otf.recalcTimestamp = False
    order = tt.getGlyphOrder()
    assert order[:len(otf.getGlyphOrder())] == otf.getGlyphOrder()
    first = native(style, 'otf')
    top = otf['CFF '].cff.topDictIndex[0]
    top.version, top.Weight = config()['version'], 'Regular'
    top.FamilyName, top.FullName = FAMILY, f'{FAMILY} {style}'
    otf['CFF '].cff.fontNames = [f'{STEM}-{style}']
    for key in ('BlueScale', 'BlueFuzz', 'StdHW', 'StdVW', 'StemSnapH', 'StemSnapV'):
        setattr(top.Private, key, getattr(first['CFF '].cff.topDictIndex[0].Private, key))

    place = placer(tt, style)
    for name in order:
        put(otf, name, tt['hmtx'][name][0], lambda pen: place(name, pen))
    share(otf)
    otf.setGlyphOrder(order)
    otf['hmtx'] = copy.deepcopy(tt['hmtx'])
    drawn = otf.getGlyphSet()
    for name in order:
        pen = BoundsPen(drawn)
        drawn[name].draw(pen)
        otf['hmtx'][name] = tt['hmtx'][name][0], otRound(pen.bounds[0]) if pen.bounds else 0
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
    values = {1: FAMILY, 3: f'{cfg["version"]};{cfg["vendor"]};{STEM}-{style};{glyphs}', 4: f'{FAMILY} {style}',
              5: 'Version ' + cfg['version'], 6: f'{STEM}-{style}'}
    for record in font['name'].names:
        if record.nameID in values:
            record.string = values[record.nameID]
        elif record.nameID < 256:
            assert record.toUnicode() == old['name'].getDebugName(record.nameID), record.nameID
    font['OS/2'].achVendID = cfg['vendor']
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
    assert [release[k] for k in ('version', 'date', 'family', 'vendor_id', 'postscript_name')] == [version, cfg['date'], FAMILY, cfg['vendor'], STEM + '-Regular']
    drawings = {}
    for style in STYLES:
        font = build(style)
        path = out / f'{STEM}-{style}.ttf'
        font.save(path)
        web = TTFont(path)
        web.recalcTimestamp = False
        web.flavor = 'woff2'
        web.save(path.with_suffix('.woff2'))
        convert(path, path.with_suffix('.otf'))
        drawings[style] = changed(TTFont(path), TTFont(io.BytesIO(baseline(style))))
    from build_family import validate
    report = {'version': version, 'source': str(MANIFEST),
              'checks': validate(out / f'{STEM}-Regular.ttf', out / f'{STEM}-Italic.ttf'),
              'native_cyrillic_clones': cfg['native_cyrillic_clones']}
    for style in STYLES:
        path = out / f'{STEM}-{style}.ttf'
        report[style.lower()] = {'file': path.name, 'version': version, 'sha256': digest(path.read_bytes())}
    (out / 'family-validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    files = sorted(p for p in out.glob(STEM + '-*') if p.suffix in ('.ttf', '.otf', '.woff2'))
    (out / 'build-manifest.json').write_text(json.dumps({
        'family': FAMILY, 'version': version, 'method': 'Pinned masters over the pinned previous release',
        'baseline_archive': cfg['baseline_archive'], 'baseline_sha256': cfg['baseline_sha256'], 'masters': cfg['masters'],
        'changed_or_new_drawings': drawings, 'fonts': {p.name: digest(p.read_bytes()) for p in files}}, ensure_ascii=False, indent=2) + '\n')
    from build_regular_release import specimen
    specimen(out / f'{STEM}-Regular.ttf', out / 'specimen.pdf', release)
    print(f'Built {version}', {s: len(v) for s, v in drawings.items()})


if __name__ == '__main__':
    main()
