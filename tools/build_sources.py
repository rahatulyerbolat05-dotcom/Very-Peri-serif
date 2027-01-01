#!/usr/bin/env python3
import argparse, concurrent.futures, datetime, hashlib, io, json, logging, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pathops
import ttfautohint
import ufo2ft
import ufoLib2
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import _g_l_y_f
from refined_release import STEM as BASE
from variable_release import FAMILY as VARIABLE, STEM, smooth

SOURCES = Path('sources')
SPACES = {'Regular': f'{BASE}.designspace', 'Italic': f'{BASE}-Italic.designspace'}
SHAPES = dict(overlapsBackend='pathops', flattenComponents=True)
FINE = 0.0005


def space(root, style):
    return DesignSpaceDocument.fromfile(Path(root) / SPACES[style])


def master(root, style):
    return ufoLib2.Font.open(space(root, style).findDefault().path)


def stamp(font):
    date = json.loads(Path('data/params.json').read_text())['regular_release']['date']
    moment = datetime.datetime.fromisoformat(date).replace(tzinfo=datetime.timezone.utc)
    font['head'].modified = timestampSinceEpoch(int(moment.timestamp()))
    font.recalcTimestamp = False


def version(ufo):
    return f'{ufo.info.versionMajor}.{ufo.info.versionMinor:03d}'


def label(font, ufo, name, style, main):
    table = 'glyf' if 'glyf' in font else 'CFF '
    code = hashlib.sha256(font.getTableData(table)).hexdigest()[:12]
    font['name'].setName(f'{version(ufo)};{ufo.info.openTypeOS2VendorID};{name};{code}', 3, 3, 1, 0x409)
    upright = dict(value=1, name='Italic') if style == 'Italic' else dict(value=0, name='Roman', flags=2, linkedValue=1)
    buildStatTable(font, [dict(main, ordering=0), dict(tag='ital', name='Italic', ordering=1, values=[upright])], elidedFallbackName=2, macNames=False)
    font['name'].removeUnusedNames(font)


def save(font, path, folder):
    path.parent.mkdir(parents=True, exist_ok=True)
    font.save(path)
    web = TTFont(path)
    web.recalcTimestamp = False
    web.flavor = 'woff2'
    target = folder / path.with_suffix('.woff2').name
    target.parent.mkdir(parents=True, exist_ok=True)
    web.save(target)


def static(root, out, style, kind):
    ufo = master(root, style)
    if kind == 'ttf':
        font = ufo2ft.compileTTF(ufo, removeOverlaps=True, cubicConversionError=FINE, **SHAPES)
    else:
        font = ufo2ft.compileOTF(ufo, removeOverlaps=True, overlapsBackend='pathops')
    label(font, ufo, f'{BASE}-{style}', style, dict(tag='wght', name='Weight', values=[dict(value=400, name='Regular', flags=2)]))
    stamp(font)
    if kind == 'ttf':
        buffer = io.BytesIO()
        font.save(buffer)
        font = TTFont(io.BytesIO(ttfautohint.ttfautohint(in_buffer=buffer.getvalue(), no_info=True)))
        stamp(font)
        save(font, out / 'ttf' / f'{BASE}-{style}.ttf', out / 'webfonts')
    else:
        path = out / 'otf' / f'{BASE}-{style}.otf'
        path.parent.mkdir(parents=True, exist_ok=True)
        font.save(path)


def crossed(glyphs, name):
    path = pathops.Path()
    glyphs[name].draw(path.getPen(glyphSet=glyphs))
    whole = pathops.Path(path)
    whole.simplify(fix_winding=True)
    return abs(abs(whole.area) - abs(path.area)) > 1


def variable(root, out, style):
    doc = space(root, style)
    ufo = master(root, style)
    doc.loadSourceFonts(ufoLib2.Font.open)
    logging.disable(logging.ERROR)
    font = ufo2ft.compileVariableTTF(doc, cubicConversionError=FINE, flattenComponents=True)
    logging.disable(logging.NOTSET)
    glyphs = font.getGlyphSet()
    for name in font.getGlyphOrder():
        glyph = font['glyf'][name]
        if glyph.numberOfContours and crossed(glyphs, name):
            if glyph.isComposite():
                glyph.components[0].flags |= _g_l_y_f.OVERLAP_COMPOUND
            else:
                glyph.flags[0] |= _g_l_y_f.flagOverlapSimple
    names, script = font['name'], f'{STEM}-{style}'
    names.names = [r for r in names.names if r.platformID == 3]
    for key, text in {1: VARIABLE, 2: style, 4: f'{VARIABLE} {style}', 6: script, 25: STEM + ('Italic' if style == 'Italic' else '')}.items():
        names.setName(text, key, 3, 1, 0x409)
    for key in (16, 17, 21, 22):
        names.removeNames(nameID=key)
    axis = doc.axes[0]
    label(font, ufo, script, style, dict(tag=axis.tag, name=axis.name, values=[dict(value=v.userValue, name=v.name, flags=2 * v.elidable) for v in axis.axisLabels]))
    smooth(font)
    stamp(font)
    save(font, out / 'variable' / f'{STEM}-{style}.ttf', out / 'variable')


def exchange(root, out, style):
    from glyphsLib import to_glyphs
    doc = space(root, style)
    doc.loadSourceFonts(ufoLib2.Font.open)
    base = doc.sources[0].font
    for source in doc.sources[1:]:
        light = ufoLib2.Font.open(doc.sources[0].path)
        for glyph in base.layers[source.layerName]:
            target = light[glyph.name]
            target.contours, target.components = list(glyph.contours), list(glyph.components)
        light.info.styleName = source.layerName
        source.font, source.layerName = light, None
    for source in doc.sources:
        for name in [n for n in source.font.layers.keys() if n != source.font.layers.defaultLayer.name]:
            del source.font.layers[name]
    font = to_glyphs(doc, minimize_ufo_diffs=False)
    font.format_version = 3
    font.disablesAutomaticAlignment = True
    path = out / 'glyphs' / SPACES[style].replace('.designspace', '.glyphs')
    path.parent.mkdir(parents=True, exist_ok=True)
    font.save(path)


def job(task):
    kind, style, root, out = task
    logging.basicConfig(level=logging.ERROR)
    if kind == 'variable':
        variable(root, out, style)
    elif kind == 'glyphs':
        exchange(root, out, style)
    else:
        static(root, out, style, kind)
    return f'{kind} {style}'


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument('--sources', type=Path, default=SOURCES)
    ask.add_argument('--out', type=Path, default=Path('build/sources'))
    ask.add_argument('--only', nargs='*', default=['ttf', 'otf', 'variable'], choices=['ttf', 'otf', 'variable', 'glyphs'])
    ask.add_argument('--styles', nargs='*', default=list(SPACES), choices=list(SPACES))
    args = ask.parse_args()
    tasks = [(kind, style, args.sources, args.out) for style in args.styles for kind in args.only]
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        for done in pool.map(job, tasks):
            print('Built', done)


if __name__ == '__main__':
    main()
