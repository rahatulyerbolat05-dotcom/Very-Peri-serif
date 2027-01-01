#!/usr/bin/env python3
import concurrent.futures, datetime, hashlib, json, logging, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools import varLib
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from refined_release import FAMILY as STATIC, STEM as BASE, STYLES, config, digest

FAMILY = STATIC + ' VF'
STEM = FAMILY.replace(' ', '')
LAYOUT = ['GSUB', 'GPOS', 'GDEF']
HINTS = ('fpgm', 'prep', 'cvt ', 'gasp', 'STAT', 'DSIG')


def thin():
    record = config()['variable']['thin']
    raw = Path(record['path']).read_bytes()
    assert digest(raw) == record['sha256']
    return json.loads(raw)


def bare(path):
    font = TTFont(path)
    font.recalcTimestamp = False
    for tag in HINTS:
        if tag in font:
            del font[tag]
    for name in font.getGlyphOrder():
        glyph = font['glyf'][name]
        if hasattr(glyph, 'program'):
            glyph.removeHinting()
    return font


def lighten(font, drawing):
    glyphs, metrics = font['glyf'], font['hmtx']
    for name, line in drawing['points'].items():
        spots = [tuple(map(int, p.split(','))) for p in line.split(' ')]
        assert len(spots) == len(glyphs[name].coordinates), name
        glyphs[name].coordinates = GlyphCoordinates(spots)
    for name, (dx, dy) in drawing['moves'].items():
        part = glyphs[name].components[-1]
        part.x, part.y = part.x + dx, part.y + dy
    for name in font.getGlyphOrder():
        glyph = glyphs[name]
        if glyph.numberOfContours:
            glyph.recalcBounds(glyphs)
            metrics[name] = (metrics[name][0], glyph.xMin)
    return font


def smooth(font):
    program = Program()
    program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]'])
    font['prep'] = newTable('prep')
    font['prep'].program = program
    font['gasp'] = newTable('gasp')
    font['gasp'].version = 1
    font['gasp'].gaspRange = {0xFFFF: 15}
    font['head'].flags |= 1 << 3
    for field in ('maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs', 'maxSizeOfInstructions'):
        setattr(font['maxp'], field, 0)
    font['maxp'].maxZones, font['maxp'].maxStackElements = 1, 1


def build(style, root):
    cfg = config()
    axis = cfg['variable']['axis']
    italic = style == 'Italic'
    path = Path(root) / f'{BASE}-{style}.ttf'
    space = DesignSpaceDocument()
    size = AxisDescriptor()
    size.tag, size.name, size.minimum, size.default, size.maximum = 'opsz', 'Optical Size', axis['minimum'], axis['minimum'], axis['maximum']
    size.map = [tuple(p) for p in axis['map']]
    space.addAxis(size)
    for font, spot in ((bare(path), 0), (lighten(bare(path), thin()[style]), 1000)):
        source = SourceDescriptor()
        source.font, source.name, source.location = font, str(spot), {'Optical Size': spot}
        source.familyName, source.styleName = FAMILY, style
        space.addSource(source)
    for label, spot in ((None, 0), (axis['name'], 1000)):
        instance = InstanceDescriptor()
        instance.familyName, instance.location = FAMILY, {'Optical Size': spot}
        instance.styleName = ' '.join(p for p in (label, 'Italic' if italic else None) if p) or 'Regular'
        space.addInstance(instance)
    logging.disable(logging.CRITICAL)
    font, _, _ = varLib.build(space, exclude=LAYOUT)
    logging.disable(logging.NOTSET)
    layout = TTFont(path)
    for tag in LAYOUT:
        font[tag] = layout[tag]
    names = font['name']
    names.names = [r for r in names.names if r.platformID == 3]
    glyphs = hashlib.sha256(b''.join(font['glyf'][n].compile(font['glyf']) for n in font.getGlyphOrder())).hexdigest()[:12]
    script = f'{STEM}-{style}'
    values = {1: FAMILY, 2: style, 3: f'{cfg["version"]};{cfg["vendor"]};{script};{glyphs}', 4: f'{FAMILY} {style}', 6: script, 25: STEM + ('Italic' if italic else '')}
    for key, text in values.items():
        names.setName(text, key, 3, 1, 0x409)
    for key in (16, 17, 21, 22):
        names.removeNames(nameID=key)
    upright = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=2, linkedValue=1)
    buildStatTable(font, [dict(tag='opsz', name='Optical Size', ordering=0, values=[dict(value=axis['minimum'], name='Regular', flags=2), dict(value=axis['maximum'], name=axis['name'])]),
                          dict(tag='ital', name='Italic', ordering=1, values=[upright])], elidedFallbackName=2, macNames=False)
    names.removeUnusedNames(font)
    for tag in LAYOUT:
        font[tag] = DefaultTable(tag)
        font[tag].data = layout.reader[tag]
    smooth(font)
    modified = datetime.datetime.fromisoformat(cfg['date']).replace(tzinfo=datetime.timezone.utc)
    font['head'].modified = timestampSinceEpoch(int(modified.timestamp()))
    font.recalcTimestamp = False
    return font


def ship(style):
    path = Path('build/release') / f'{STEM}-{style}.ttf'
    build(style, path.parent).save(path)
    web = TTFont(path)
    web.recalcTimestamp = False
    web.flavor = 'woff2'
    web.save(path.with_suffix('.woff2'))
    return style, path.stat().st_size, path.with_suffix('.woff2').stat().st_size


def main():
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        print('Built', FAMILY, list(pool.map(ship, STYLES)))


if __name__ == '__main__':
    main()
