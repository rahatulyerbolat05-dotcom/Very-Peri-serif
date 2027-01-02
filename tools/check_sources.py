#!/usr/bin/env python3
import argparse, concurrent.futures, itertools, json, math, os, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pathops
import shapely
import uharfbuzz as hb
import ufoLib2
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from build_sources import SOURCES, SPACES, master, space, version
from refined_release import STEM as PLAIN
from variable_release import STEM

SHORT, BEND, ROUGH, TURN = 2.9, 1.8, 2.7, 25
LONG, OVER, COIL, PAST = 75, 9, 262, 1.15
CLOSE, THIN, FEW, BENT = 1.8, 2.5, 5.5, 9.5
STRAIGHT = {'Oslash', 'oslash', 'multiply', 'plus', 'less', 'greater', 'cent', 'dollar', 'yen', 'Hbar', 'hbar', 'dcroat', 'd', 'dcaron', 'ampersand', 'ae', 'sterling', 'perthousand'}
WALL = '\ue000'
STRESS = '\u0301'
SPARE = {('Italic', 'Latn'): 'aæAÆ'}
LEFT = ['', 'о', 'к', 'т', 'щ', 'қ', 'г', 'Д', 'і', 'К', 'у', 'х']
RIGHT = ['', 'о', 'н', 'т', 'б', 'ъ', 'у', 'в', 'к', 'кт', 'м', 'и', 'з', 'Н', 'ҡ', 'мт', 'жт', 'л', 'ң', 'пн', 'тт', 'д', 'і', 'ғ']
NEAR = 'ктпнлжхуиймщбъ'
SETS = {'Regular': ('ss01', 'ss07', 'ss08', 'ss09', 'ss11'), 'Italic': ('ss01', 'ss02', 'ss03', 'ss04', 'ss05', 'ss06', 'ss10')}
NUMBERS = ('numr', 'dnom', 'sups', 'subs', 'sinf', 'ordn', 'frac', 'tnum', 'case')
BASE = {'Cyrl': ('ru', {}), 'Latn': ('en', {}), 'Zyyy': ('und', {})}
CAPITALS = {'A': 'А', 'E': 'Е', 'K': 'К', 'T': 'Т', 'O': 'О'}
FONTS = {}


class Trace(BasePen):
    def __init__(self, step=3.0):
        super().__init__(None)
        self.rows, self.step = [], step

    def _moveTo(self, p):
        self.here = self.first = np.array(p, float)

    def _lineTo(self, p):
        p = np.array(p, float)
        n = max(1, int(math.dist(p, self.here) / self.step))
        self.rows.append((self.here + (p - self.here) * (np.arange(n) / n)[:, None], p))
        self.here = p

    def _curveToOne(self, a, b, p):
        a, b, p = (np.array(v, float) for v in (a, b, p))
        n = max(5, int((math.dist(a, self.here) + math.dist(b, a) + math.dist(p, b)) / self.step))
        t = (np.arange(n) / n)[:, None]
        u = 1 - t
        self.rows.append((u ** 3 * self.here + 3 * u * u * t * a + 3 * u * t * t * b + t ** 3 * p, p))
        self.here = p

    def _qCurveToOne(self, a, p):
        a, p = (np.array(v, float) for v in (a, p))
        n = max(4, int((math.dist(a, self.here) + math.dist(p, a)) / self.step))
        t = (np.arange(n) / n)[:, None]
        u = 1 - t
        self.rows.append((u * u * self.here + 2 * u * t * a + t * t * p, p))
        self.here = p

    def _closePath(self):
        if math.dist(self.here, self.first) > 1e-6:
            self._lineTo(self.first)


def outline(glyphs, name):
    path = pathops.Path()
    glyphs[name].draw(path.getPen(glyphSet=glyphs))
    path.simplify(fix_winding=True, keep_starting_points=False)
    pen = Trace()
    path.draw(pen)
    if not pen.rows:
        return np.zeros((0, 2)), np.zeros((0, 2, 2))
    points = np.concatenate([r for r, _ in pen.rows])
    lines = np.concatenate([np.stack([r, np.concatenate([r[1:], [end]])], 1) for r, end in pen.rows])
    return points, lines


def far(points, lines):
    return shapely.STRtree(shapely.linestrings(lines)).query_nearest(shapely.points(points), return_distance=True, all_matches=False)[1]


def apart(task):
    new, old, spot, part, parts = task
    x, y = TTFont(new), TTFont(old)
    at = {'opsz': spot} if spot else None
    a, b = x.getGlyphSet(location=at), y.getGlyphSet(location=at)
    out = []
    for name in y.getGlyphOrder()[part::parts]:
        if name not in a:
            continue
        (p, m), (q, n) = outline(a, name), outline(b, name)
        if len(p) and len(q):
            out.append((round(float(max(far(p, n).max(), far(q, m).max())), 2), name))
        elif len(p) or len(q):
            out.append((999.0, name))
    return out


def arms(points, k):
    n = len(points)
    p = points[k]
    return np.array([p.x - points[k - 1].x, p.y - points[k - 1].y], float), np.array([points[(k + 1) % n].x - p.x, points[(k + 1) % n].y - p.y], float)


def bulge(points):
    q = np.array(points, float)
    t = np.linspace(0, 1, 33)[:, None]
    line = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t * t * q[2] + t ** 3 * q[3]
    return float(max((np.minimum(q[0], q[3]) - line.min(0)).max(), (line.max(0) - np.maximum(q[0], q[3])).max()))


def swirl(points):
    q = np.array(points, float)
    t = np.linspace(0, 1, 41)[:, None]
    way = (1 - t) ** 2 * (q[1] - q[0]) + 2 * (1 - t) * t * (q[2] - q[1]) + t * t * (q[3] - q[2])
    way = way[np.hypot(*way.T) > 1e-6]
    angle = np.degrees(np.unwrap(np.arctan2(way[:, 1], way[:, 0])))
    chord = q[3] - q[0]
    past = max((q[1] - q[0]) @ chord, (q[3] - q[2]) @ chord) / max(chord @ chord, 1e-9)
    return float(np.abs(np.diff(angle)).sum()), float(abs(angle[-1] - angle[0])), float(past)


def drawing(root, style):
    doc, ufo = space(root, style), master(root, style)
    fail, note = [], dict(glyphs=len(ufo), own=0, layers=0, nodes=0, smooth=0)
    layers = [ufo.layers[s.layerName] for s in doc.sources if s.layerName]
    if sorted(ufo.lib['public.glyphOrder']) != sorted(g.name for g in ufo):
        fail.append((style, 'glyph order and glyphs differ'))
    for glyph in ufo:
        own = glyph.markColor is not None
        note['own'] += own
        views = [('base', glyph)] + [(l.name, l[glyph.name]) for l in layers if glyph.name in l]
        note['layers'] += len(views) - 1
        shape = [[(p.type, p.smooth) for p in c.points] for c in glyph.contours], [c.baseGlyph for c in glyph.components]
        for title, view in views:
            if ([[(p.type, p.smooth) for p in c.points] for c in view.contours], [c.baseGlyph for c in view.components]) != shape:
                fail.append((style, glyph.name, title, 'layers do not interpolate'))
            if view.width != glyph.width:
                fail.append((style, glyph.name, title, 'width differs'))
            for c in view.components:
                if c.baseGlyph not in ufo:
                    fail.append((style, glyph.name, title, 'component is missing', c.baseGlyph))
            for contour in view.contours:
                points = contour.points
                kinds = [p.type for p in points]
                if any(k not in (None, 'line', 'curve') for k in kinds) or any(p.x != round(p.x) or p.y != round(p.y) for p in points):
                    fail.append((style, glyph.name, title, 'not an integer cubic contour'))
                spots = [i for i, p in enumerate(points) if p.type]
                note['nodes'] += len(spots) if title == 'base' else 0
                for i, j in zip(spots, spots[1:] + spots[:1]):
                    a, b = points[i], points[j]
                    if math.dist((a.x, a.y), (b.x, b.y)) < SHORT:
                        fail.append((style, glyph.name, title, 'short segment', (a.x, a.y)))
                    if b.type == 'curve':
                        total, ends, past = swirl([(p.x, p.y) for p in (a, points[(i + 1) % len(points)], points[(i + 2) % len(points)], b)])
                        if total > COIL or (past > PAST and ends < 120):
                            fail.append((style, glyph.name, title, 'curve loops', (a.x, a.y), round(total), round(past, 2)))
                    if own and b.type == 'curve' and math.dist((a.x, a.y), (b.x, b.y)) >= LONG:
                        over = bulge([(p.x, p.y) for p in (a, points[(i + 1) % len(points)], points[(i + 2) % len(points)], b)])
                        if over > OVER:
                            fail.append((style, glyph.name, title, 'no node at the extreme', (a.x, a.y), round(over, 1)))
                for i in spots:
                    if points[i].smooth:
                        u, v = arms(points, i)
                        turn = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)))
                        reach = min(math.hypot(*u), math.hypot(*v))
                        off = reach * math.sin(math.radians(min(turn, 90)))
                        note['smooth'] += title == 'base'
                        if off > (BEND if own else ROUGH) or (turn > TURN and reach > 2):
                            fail.append((style, glyph.name, title, 'smooth node is bent', (points[i].x, points[i].y), round(turn), round(off, 1)))
    used = {}
    for name, members in ufo.groups.items():
        side = name[:13]
        for m in members:
            if m not in ufo:
                fail.append((style, name, 'unknown glyph in a kerning group', m))
            if used.setdefault((side, m), name) != name:
                fail.append((style, m, 'glyph is in two kerning groups', name))
    for a, b in ufo.kerning:
        for x, side in ((a, 'public.kern1.'), (b, 'public.kern2.')):
            if x not in ufo and not (x.startswith(side) and x in ufo.groups):
                fail.append((style, x, 'unknown name in kerning'))
    note['groups'], note['kerning'] = len(ufo.groups), len(ufo.kerning)
    return fail, note


def face(path):
    if path not in FONTS:
        FONTS[path] = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    return FONTS[path]


def shape(path, text, script, language, features):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.direction, buffer.script, buffer.language = 'ltr', script, language
    hb.shape(face(path), buffer, features)
    return np.array([(g.codepoint, p.x_advance, p.x_offset, p.y_offset) for g, p in zip(buffer.glyph_infos, buffer.glyph_positions)])


def letters(path):
    cyrillic, latin, common, marks = [], [], [], []
    for u in sorted(TTFont(path).getBestCmap()):
        c = chr(u)
        kind = unicodedata.category(c)[0]
        if kind == 'M':
            marks.append(c)
        elif 0x400 <= u <= 0x52F:
            cyrillic.append(c)
        elif kind == 'L' and unicodedata.name(c, '').startswith('LATIN'):
            latin.append(c)
        elif kind != 'C':
            common.append(c)
    return cyrillic, latin, common, marks


def modes(style):
    sets = SETS[style]
    rows = [(script, *BASE[script]) for script in BASE]
    rows += [('Cyrl', 'ru', f) for f in ({'calt': False}, {'dlig': True}, {s: True for s in sets})] + [('Latn', 'en', f) for f in ({'liga': False}, {'ss01': True})]
    rows += [('Cyrl', 'ru', {s: True for s in c}) for k in (1, 2) for c in itertools.combinations(sets, k)]
    rows += [('Cyrl', l, {}) for l in ('sr', 'mk', 'bg', 'kk', 'uk')] + [('Latn', l, {}) for l in ('tr', 'ro', 'ca', 'kk')]
    rows += [(s, BASE[s][0], {t: True}) for s in ('Cyrl', 'Latn') for t in NUMBERS]
    return rows


def ligatures(path):
    font = TTFont(path)
    code = {}
    for u, n in font.getBestCmap().items():
        code.setdefault(n, chr(u))
    out = {'Cyrl': set(), 'Latn': {'l\u00b7l', 'L\u00b7L'}, 'Zyyy': set()}
    for lookup in font['GSUB'].table.LookupList.Lookup:
        for table in lookup.SubTable:
            table = getattr(table, 'ExtSubTable', table)
            if table.LookupType == 4:
                for first, rows in table.ligatures.items():
                    for row in rows:
                        parts = [code.get(p, '') for p in (first, *row.Component)]
                        if not all(parts) or any(unicodedata.category(p)[0] == 'M' for p in parts):
                            continue
                        cyrillic = any('\u0400' <= p <= '\u052f' for p in parts) or all(p in CAPITALS for p in parts)
                        out['Cyrl' if cyrillic else 'Latn'].add(''.join(CAPITALS.get(p, p) if cyrillic else p for p in parts))
    return {k: sorted(v) for k, v in out.items()}


def probe(path, char, tails, script, language, features):
    rows = [(len(p), p + char) for p in LEFT] + [(0, char + s) for s in RIGHT[1:]] + [(0, char + t) for t in tails] + [(len(t), t + char) for t in tails]
    spots, start = [], 0
    for at, row in rows:
        spots.append(start + at)
        start += len(row) + 1
    buffer = hb.Buffer()
    buffer.add_str(WALL.join(r for _, r in rows))
    buffer.direction, buffer.script, buffer.language = 'ltr', script, language
    hb.shape(face(path), buffer, features)
    place = {g.cluster: g.codepoint for g in reversed(buffer.glyph_infos)}
    return tuple(place.get(i) for i in spots)


def compare(task):
    new, old, style, k, count, full = task
    script, language, features = modes(style)[k]
    base = (language, features) == BASE[script]
    whole = full or base
    cyrillic, latin, common, marks = letters(old)
    own = {'Cyrl': cyrillic, 'Latn': latin}.get(script, [])
    chars = own + common
    pairs = ligatures(old)[script]
    tails = sorted(set(''.join(pairs)))
    small = [c for c in own if c in 'аоАОaoAO']
    spare = {c for c in own if unicodedata.normalize('NFD', c)[0] in SPARE.get((style, script), '')}
    rng = random.Random(k)
    total, bad, rows = 0, [], []

    def flush(limit=0):
        nonlocal total
        if len(rows) <= limit:
            return
        text = WALL.join(rows)
        a, b = shape(new, text, script, language, features), shape(old, text, script, language, features)
        total += len(b)
        if a.shape != b.shape or (a != b).any():
            for r in rows:
                p, q = shape(new, r, script, language, features), shape(old, r, script, language, features)
                if p.shape != q.shape or (p != q).any():
                    bad.append((style, 'text differs', script, language, ' '.join(features), r))
        rows.clear()

    if whole:
        touched = chars
    else:
        touched = [c for c in chars if probe(old, c, tails, script, language, features) != probe(old, c, tails, script, *BASE[script])]
    others = [] if whole else [c for c in chars if c not in set(touched)]
    for x in touched:
        rows += [x + y for y in chars] + [y + x for y in others]
        flush(5000)
    if whole:
        for x in own:
            rows += [x + STRESS + y for y in own if x not in spare]
            flush(5000)
    if script == 'Cyrl':
        alone = lambda text, end: shape(old, text, script, language, features)[end][0]
        bends = [c for c in chars if c in NEAR or len({alone(p + c, -1) for p in LEFT}) > 1 or len({alone(c + s, 0) for s in RIGHT}) > 1]
        for x in bends:
            for y in bends:
                if whole or x in touched or y in touched:
                    rows += [p + x + y for p in LEFT[1:]] + [x + y + s for s in RIGHT[1:]]
            flush(5000)
    if base or full or 'dlig' in features or language == 'ca':
        for x in pairs:
            rows += [x + y for y in chars] + [y + x for y in chars]
            flush(5000)
    for _ in range(count * (5 if base else 1)):
        row = [rng.choice(chars) for _ in range(rng.randint(3, 9))]
        spot = rng.randint(1, len(row))
        if rng.random() < 0.3 and row[spot - 1] not in spare:
            row.insert(spot, rng.choice(marks))
        if rng.random() < 0.3:
            row = [rng.choice(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '/', '\u2044', *small]) for _ in range(4)] + row
        rows.append(''.join(row))
        flush(5000)
    flush()
    return total, bad


def tables(new, old, style):
    x, y = TTFont(new), TTFont(old)
    fail = []
    if x.getGlyphOrder() != y.getGlyphOrder():
        fail.append((style, 'glyph order differs'))
    if x.getBestCmap() != y.getBestCmap():
        fail.append((style, 'characters differ'))
    wide = [n for n in y.getGlyphOrder() if x['hmtx'].metrics.get(n, (None,))[0] != y['hmtx'][n][0]]
    if wide:
        fail.append((style, 'widths differ', len(wide), wide[:8]))
    for tag, fields in {'OS/2': None, 'hhea': ('ascent', 'descent', 'lineGap', 'caretSlopeRise', 'caretSlopeRun', 'caretOffset', 'advanceWidthMax'), 'post': ('italicAngle', 'underlinePosition', 'underlineThickness', 'isFixedPitch'), 'head': ('unitsPerEm', 'macStyle', 'flags', 'created', 'fontRevision')}.items():
        a, b = x[tag], y[tag]
        for field in fields or [k for k in vars(b) if k not in ('tableTag', 'panose')]:
            if getattr(a, field, None) != getattr(b, field):
                fail.append((style, tag, field, getattr(a, field, None), getattr(b, field)))
    text = lambda f: {(r.nameID, r.langID): r.toUnicode() for r in f['name'].names if r.nameID < 256 and r.nameID != 3}
    if text(x) != text(y):
        fail.append((style, 'names differ', [k for k in text(y) if text(x).get(k) != text(y)[k]]))
    label = lambda f: sorted((r.FeatureTag, *sorted((n.langID, n.toUnicode()) for n in f['name'].names if n.nameID == getattr(r.Feature.FeatureParams, 'UINameID', None))) for r in f['GSUB'].table.FeatureList.FeatureRecord if getattr(r.Feature.FeatureParams, 'UINameID', None))
    if {json.dumps(v) for v in label(x)} != {json.dumps(v) for v in label(y)}:
        fail.append((style, 'feature names differ'))
    kinds = lambda f: f['GDEF'].table.GlyphClassDef.classDefs
    if kinds(x) != kinds(y):
        fail.append((style, 'glyph classes differ', [n for n in y.getGlyphOrder() if kinds(x).get(n) != kinds(y).get(n)][:8]))
    return fail


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument('--sources', type=Path, default=SOURCES)
    ask.add_argument('--built', type=Path, default=Path('build/sources'))
    ask.add_argument('--release', type=Path, default=Path('fonts'))
    ask.add_argument('--rows', type=int, default=2000)
    ask.add_argument('--full', action='store_true')
    ask.add_argument('--styles', nargs='*', default=list(SPACES), choices=list(SPACES))
    args = ask.parse_args()
    failed = []
    with concurrent.futures.ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        jobs = {s: pool.submit(drawing, args.sources, s) for s in args.styles}
        same = {}
        for style in args.styles:
            fail, note = jobs[style].result()
            failed += fail
            print(style, note)
            new, old = args.built / 'ttf' / f'{PLAIN}-{style}.ttf', args.release / 'ttf' / f'{PLAIN}-{style}.ttf'
            same[style] = version(master(args.sources, style)) == TTFont(old)['name'].getDebugName(5).split()[-1]
            if not same[style]:
                print(style, 'the sources are newer than the release: differences are reported, not failed')
            issues = tables(new, old, style)
            views, ufo = [(new, old, None)], master(args.sources, style)
            own = {ufo.lib['public.postscriptNames'].get(g.name, g.name) for g in ufo if g.markColor is not None}
            if (args.built / 'variable').exists():
                views += [(args.built / 'variable' / f'{STEM}-{style}.ttf', args.release / 'variable' / f'{STEM}-{style}.ttf', v) for v in (36, 144)]
            for a, b, spot in views:
                rows = sorted((r for v in pool.map(apart, [(a, b, spot, k, 12) for k in range(12)]) for r in v), reverse=True)
                over = [(d, n) for d, n in rows if d > (CLOSE if spot != 144 else BENT if n.split('.')[0] in STRAIGHT else THIN if n in own else FEW)]
                print(style, 'drawing', spot or 'static', 'worst', rows[0], 'mean', round(sum(d for d, _ in rows) / len(rows), 2), 'over the limit', len(over))
                issues += [(style, 'drawing differs', spot or 'static', n, d) for d, n in over]
            total, count = 0, 0
            for t, bad in pool.map(compare, [(new, old, style, k, args.rows, args.full) for k in range(len(modes(style)))]):
                total += t
                count += len(bad)
                issues += bad[:3]
            print(style, 'text', total, 'glyphs in', len(modes(style)), 'modes, rows that differ', count)
            if same[style]:
                failed += issues
            else:
                for i in issues[:60]:
                    print('  ', *i)
    for f in failed[:60]:
        print('FAIL', *f)
    print('Sources', 'failed' if failed else 'passed', len(failed))
    sys.exit(bool(failed))


if __name__ == '__main__':
    main()
