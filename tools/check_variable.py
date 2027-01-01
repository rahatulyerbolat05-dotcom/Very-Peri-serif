#!/usr/bin/env python3
import argparse, concurrent.futures, io, itertools, json, math, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import ots
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.varLib import instancer
from shapely.geometry import LineString
from outline_rules import crossings, ink, turn
from polish_audit import contours
from refined_release import STEM as BASE, STYLES, config, digest, outline
from text_rules import Setter
from variable_release import FAMILY, LAYOUT, STEM, lighten, thin

RAW = LAYOUT + ['gvar', 'fvar', 'avar', 'STAT', 'HVAR', 'cmap', 'name', 'prep', 'gasp']
AREA, RING = 60, 12
SMOOTH, BEND, ARM = 3, 9, 8
STROKE = 9, 12.5
NEAR, LOSS, ROUND = 11, 1, 1


def locate(root, name, ext):
    flat = Path(root) / f'{name}.{ext}'
    return flat if flat.exists() else Path(root) / ('variable' if name.startswith(STEM) else 'webfonts' if ext == 'woff2' else ext) / flat.name


def cut(path, spot, layout=False):
    font = TTFont(path)
    kept = {tag: font.getTableData(tag) for tag in LAYOUT}
    for tag in LAYOUT:
        del font[tag]
    font = instancer.instantiateVariableFont(font, {'opsz': spot})
    for tag in LAYOUT if layout else ():
        font[tag] = DefaultTable(tag)
        font[tag].data = kept[tag]
    buffer = io.BytesIO()
    font.save(buffer)
    return TTFont(io.BytesIO(buffer.getvalue())), buffer.getvalue()


def apart(font, other, name):
    spots = [f['glyf'][name].getCoordinates(f['glyf'])[0] if f['glyf'][name].numberOfContours else [] for f in (font, other)]
    return max((max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(*spots)), default=0) if len(spots[0]) == len(spots[1]) else math.inf


def pieces(font, name):
    shape = ink(font, name)
    parts = [p for p in getattr(shape, 'geoms', [shape]) if p.geom_type == 'Polygon' and p.area > AREA]
    return len(parts), sum(LineString(r).length > RING for p in parts for r in p.interiors)


def bends(font, name):
    found = []
    for contour in contours(font, name):
        size = len(contour)
        for i, spot in enumerate(contour):
            around = contour[i - 1], contour[(i + 1) % size]
            if spot[2] and min(math.dist(spot[:2], p[:2]) for p in around) >= ARM:
                found.append(abs(turn(around[0][:2], spot[:2], around[1][:2])))
            else:
                found.append(None)
    return found


def verify(style, root):
    cfg = config()
    axis = cfg['variable']['axis']
    passed, failed = 0, []

    def ck(ok, *label):
        nonlocal passed
        if ok:
            passed += 1
        else:
            failed.append(str((style,) + label))

    base = locate(root, f'{BASE}-{style}', 'ttf')
    paths = {ext: locate(root, f'{STEM}-{style}', ext) for ext in ('ttf', 'woff2')}
    plain, fonts = TTFont(base), {ext: TTFont(p) for ext, p in paths.items()}
    for ext, path in paths.items():
        font = fonts[ext]
        ck(ots.sanitize(str(path), os.devnull, capture_output=True).returncode == 0, ext, 'OTS')
        names = {i: font['name'].getDebugName(i) for i in (1, 2, 4, 5, 6, 25)}
        ck(names == {1: FAMILY, 2: style, 4: f'{FAMILY} {style}', 5: 'Version ' + cfg['version'], 6: f'{STEM}-{style}',
                     25: STEM + ('Italic' if style == 'Italic' else '')}, ext, 'names', names)
        size = font['fvar'].axes
        ck([(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in size] == [('opsz', axis['minimum'], axis['minimum'], axis['maximum'])], ext, 'axis')
        labels = [(font['name'].getDebugName(i.subfamilyNameID), i.coordinates) for i in font['fvar'].instances]
        ends = ('Regular', axis['name']) if style == 'Regular' else ('Italic', axis['name'] + ' Italic')
        ck(labels == [(ends[0], {'opsz': axis['minimum']}), (ends[1], {'opsz': axis['maximum']})], ext, 'instances', labels)
        ck(font.getGlyphOrder() == plain.getGlyphOrder() and font.getBestCmap() == plain.getBestCmap(), ext, 'characters')
        for tag in LAYOUT:
            ck(font.getTableData(tag) == plain.getTableData(tag), ext, tag, 'layout')
    for tag in RAW:
        ck((tag in fonts['ttf']) == (tag in fonts['woff2']) and (tag not in fonts['ttf'] or fonts['ttf'].getTableData(tag) == fonts['woff2'].getTableData(tag)), tag, 'web file')
    ends = {spot: cut(paths['ttf'], spot) for spot in (axis['minimum'], axis['maximum'])}
    light = lighten(TTFont(base), thin()[style])
    near, far = (ends[axis[k]][0] for k in ('minimum', 'maximum'))
    sets = near.getGlyphSet(), plain.getGlyphSet()
    for name in plain.getGlyphOrder():
        ck(outline(near, sets[0], name) == outline(plain, sets[1], name) and near['hmtx'][name][0] == plain['hmtx'][name][0], name, 'base drawing')
        ck(apart(far, light, name) <= ROUND and far['hmtx'][name][0] == plain['hmtx'][name][0], name, 'thin drawing')
    for name in plain.getGlyphOrder():
        if plain['glyf'][name].numberOfContours == 0:
            continue
        ck(pieces(plain, name) == pieces(far, name), name, 'pieces', pieces(plain, name), pieces(far, name))
        worst = max((b for a, b in zip(bends(plain, name), bends(far, name)) if a is not None and b is not None and a < SMOOTH), default=0)
        ck(worst <= BEND, name, 'bend', round(worst, 1))
    letter = far.getBestCmap()[ord('о')]
    left, _, right, _ = ink(far, letter).bounds
    strokes = [b - a for x in np.linspace(.4, .6, 9) for spots in [crossings(far, letter, left + (right - left) * x + .01, 0)] for a, b in zip(spots[::2], spots[1::2])]
    ck(STROKE[0] <= min(strokes) <= STROKE[1], 'thin stroke', round(min(strokes), 1))
    texts = sorted({t for rows in [cfg['spacing'][style]] for _, _, q in rows for t in q.split()} | set(' '.join(cfg['neighbours']['texts'].values()).split()))
    setters = Setter(base.read_bytes()), Setter(ends[axis['maximum']][1])
    from shapely.affinity import translate
    for text in texts:
        run = setters[0].placed(text)
        if run is None:
            continue
        a, b, dx, dy = run
        gaps = [s.edge(a).distance(translate(s.edge(b), dx, dy)) for s in setters]
        ck(gaps[1] >= min(gaps[0], NEAR) - LOSS, text, 'closer on the thin end', [round(g, 1) for g in gaps])
    return passed, failed, {p.name: digest(p.read_bytes()) for p in paths.values()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='build/release')
    parser.add_argument('--report', default='build/release/variable.json')
    args = parser.parse_args()
    passed, failed, hashes = 0, [], {}
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        for count, errors, files in pool.map(verify, STYLES, itertools.repeat(args.root)):
            passed, failed, hashes = passed + count, failed + errors, hashes | files
    Path(args.report).write_text(json.dumps({'version': config()['version'], 'fonts': hashes, 'passed': passed, 'failed': failed}, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': passed, 'failed': len(failed)}))
    for item in failed[:20]:
        print('FAIL', item)
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
