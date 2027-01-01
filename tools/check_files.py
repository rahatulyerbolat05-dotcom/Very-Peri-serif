#!/usr/bin/env python3
import argparse, collections, concurrent.futures, itertools, json, math, os, random, subprocess, sys, unicodedata
from pathlib import Path
os.environ.setdefault('FREETYPE_PROPERTIES', 'truetype:interpreter-version=40')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import freetype
import uharfbuzz as hb
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.maxContextCalc import maxCtxFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import Polygon
from refined_release import STEM as BASE, STYLES, config, digest, native, origins
from text_rules import Setter
from variable_release import STEM

VERSIONS = (35, 40)
SIZES = (8, 11, 12, 13, 14, 16, 17, 20, 24, 33, 48, 72)
LONGEST = {1: 31, 4: 31, 6: 63}
NARROW = ('uni200A',), ('uni2009', 'uni202F'), ('space', 'uni00A0')
SHELF = 'ТГҐҒЃҤӶҬУЎҮҰӮӰӲ'
FLOOR = {'letters': 7, 'shelf': 3.9, 'signs': 2.9}
FAR, EXACT = 20, .002
SKIP = set('\u25cc\ufffd⁄\\_¸˛´`¨¯˙˘ˇ˚˜˝^ƒȷ')
MODES = {
    'Regular': [('', 'ru'), ('ss01', 'ru'), ('ss07', 'ru'), ('ss08', 'ru'), ('ss09', 'ru'), ('ss11', 'ru'), ('ss08 ss11', 'ru'), ('ss07 ss09', 'ru'),
                ('ss01 ss07 ss08 ss09 ss11', 'ru'), ('', 'sr'), ('', 'mk'), ('', 'bg'), ('ss08', 'sr'), ('ss09', 'sr'), ('ss11', 'bg'), ('-calt', 'ru'),
                ('ss09 ss11', 'kk'), ('ss09 -calt', 'kk'), ('ss11 -calt', 'kk'), ('ss07 -calt', 'kk')],
    'Italic': [('', 'ru'), ('ss01', 'ru'), ('ss02', 'ru'), ('ss03', 'ru'), ('ss04', 'ru'), ('ss05', 'ru'), ('ss06', 'ru'), ('ss10', 'ru'),
               ('ss02 ss03 ss04 ss05 ss06 ss10', 'ru'), ('', 'sr'), ('', 'mk'), ('', 'bg'), ('-calt', 'ru'), ('ss03 ss04', 'kk'), ('ss04 ss05 -calt', 'kk')]}


class Flat(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _curveToOne(self, a, b, c):
        o = self.rings[-1][-1]
        for i in range(1, 13):
            t = i / 12
            u = 1 - t
            self.rings[-1].append(tuple(u ** 3 * o[k] + 3 * u * u * t * a[k] + 3 * u * t * t * b[k] + t ** 3 * c[k] for k in (0, 1)))


class Cubics(BasePen):
    def __init__(self):
        super().__init__(None)
        self.value = []

    def _moveTo(self, p):
        self.start = self.last = p
        self.value.append(('M', (p,)))

    def _lineTo(self, p):
        old, new = self.last, self._getCurrentPoint()
        steps = [(b[0] - a[0], b[1] - a[1]) for a, b in ((old, new), (new, p))]
        if self.value[-1][0] == 'L' and any(steps[0][k] == steps[1][k] == 0 and steps[0][1 - k] * steps[1][1 - k] > 0 for k in (0, 1)):
            self.value.pop()
        else:
            self.last = new
        self.value.append(('L', (p,)))

    def _curveToOne(self, a, b, c):
        self.value.append(('C', (a, b, c)))

    def _closePath(self):
        if self.value[-1] == ('L', (self.start,)):
            self.value.pop()
        self.value.append(('Z', ()))


def traced(draw):
    pen = Cubics()
    draw(pen)
    return pen.value


def programs(path):
    font, face, bad = TTFont(path), freetype.Face(str(path)), []
    order = font.getGlyphOrder()
    for size, mode in itertools.product(SIZES, (0, freetype.FT_LOAD_TARGET_MONO)):
        face.set_pixel_sizes(0, size)
        for index, name in enumerate(order):
            try:
                face.load_glyph(index, freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_PEDANTIC | mode)
            except freetype.FT_Exception:
                bad.append(name)
    return sorted(set(bad), key=order.index)


def wrong(font):
    glyphs, sign, found = font.getGlyphSet(), 1 if 'CFF ' in font else -1, []
    for name in font.getGlyphOrder():
        pen = Flat(glyphs)
        glyphs[name].draw(pen)
        rings = [r for r in pen.rings if len(r) > 2]
        shapes = [Polygon(r).buffer(0) for r in rings]
        for i, ring in enumerate(rings):
            if shapes[i].is_empty:
                continue
            spot = shapes[i].representative_point()
            depth = sum(shapes[j].area > shapes[i].area and shapes[j].contains(spot) for j in range(len(rings)) if j != i)
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) * sign
            if (area > 0) != (depth % 2 == 0):
                found.append(name)
                break
    return found


def titles(font):
    table, bad = font['name'], []
    english = {r.nameID for r in table.names if r.langID == 0x409}
    for record in table.names:
        text = record.toUnicode()
        if record.platformID != 3 or record.platEncID != 1 or not text.strip() or text != text.strip():
            bad.append((record.nameID, text))
        if len(text) > LONGEST.get(record.nameID, 10 ** 6):
            bad.append((record.nameID, len(text), text))
        if record.langID != 0x409 and record.nameID not in english:
            bad.append((record.nameID, 'no English name'))
    script = table.getDebugName(6)
    if any(not 32 < ord(c) < 127 or c in '[](){}<>/%' for c in script):
        bad.append((6, script))
    for record in font['GSUB'].table.FeatureList.FeatureRecord if 'GSUB' in font else ():
        if record.FeatureTag.startswith('ss') and any(table.getName(record.Feature.FeatureParams.UINameID, 3, 1, lang) is None for lang in (0x409, 0x419)):
            bad.append((record.FeatureTag, 'no name'))
    if 'fvar' in font:
        family = table.getDebugName(1)
        for instance in font['fvar'].instances:
            label = table.getDebugName(instance.subfamilyNameID)
            face = f'{family} {label}'.removesuffix(' Italic').removesuffix(' Regular')
            if len(face) > LONGEST[1]:
                bad.append(('fvar', len(face), face))
    return bad


def sums(font):
    bad, order, metrics = [], font.getGlyphOrder(), font['hmtx']
    glyphs, table = font.getGlyphSet(), font['OS/2']
    boxes = {}
    for name in order:
        pen = Flat(glyphs)
        glyphs[name].draw(pen)
        spots = [p for r in pen.rings for p in r]
        if spots:
            boxes[name] = min(p[0] for p in spots), min(p[1] for p in spots), max(p[0] for p in spots), max(p[1] for p in spots)
    head, hhea = font['head'], font['hhea']
    if 'glyf' in font:
        glyf, maxp = font['glyf'], font['maxp']
        boxes = {n: (glyf[n].xMin, glyf[n].yMin, glyf[n].xMax, glyf[n].yMax) for n in boxes}
        plain = [glyf[n] for n in order if not glyf[n].isComposite() and glyf[n].numberOfContours]
        mixed = [(glyf[n], glyf[n].getCompositeMaxpValues(glyf)) for n in order if glyf[n].isComposite()]
        size = max(len(g.program.getBytecode()) for g in plain + [m[0] for m in mixed] if hasattr(g, 'program'))
        want = {'numGlyphs': len(order), 'maxPoints': max(len(g.coordinates) for g in plain), 'maxContours': max(g.numberOfContours for g in plain),
                'maxCompositePoints': max(m[1].nPoints for m in mixed), 'maxCompositeContours': max(m[1].nContours for m in mixed),
                'maxComponentElements': max(len(m[0].components) for m in mixed), 'maxComponentDepth': max(m[1].maxComponentDepth for m in mixed)}
        bad += [(k, getattr(maxp, k), v) for k, v in want.items() if getattr(maxp, k) != v]
        if maxp.maxSizeOfInstructions < size:
            bad.append(('maxSizeOfInstructions', maxp.maxSizeOfInstructions, size))
        bad += [(n, 'left side bearing') for n in boxes if metrics[n][1] != boxes[n][0]]
    slack = 0 if 'glyf' in font else 2
    ends = {'xMin': min(b[0] for b in boxes.values()), 'yMin': min(b[1] for b in boxes.values()), 'xMax': max(b[2] for b in boxes.values()), 'yMax': max(b[3] for b in boxes.values())}
    bad += [(k, getattr(head, k), v) for k, v in ends.items() if abs(getattr(head, k) - v) > slack]
    want = {'advanceWidthMax': max(metrics[n][0] for n in order), 'minLeftSideBearing': min(b[0] for b in boxes.values()),
            'minRightSideBearing': min(metrics[n][0] - b[2] for n, b in boxes.items()), 'xMaxExtent': ends['xMax']}
    bad += [(k, getattr(hhea, k), v) for k, v in want.items() if abs(getattr(hhea, k) - v) > slack]
    widths = [metrics[n][0] for n in order if metrics[n][0]]
    codes = set(font.getBestCmap())
    want = {'xAvgCharWidth': otRound(sum(widths) / len(widths)), 'usFirstCharIndex': min(codes), 'usLastCharIndex': min(max(codes), 0xFFFF)}
    bad += [(k, getattr(table, k), v) for k, v in want.items() if getattr(table, k) != v]
    if len(set(order)) != len(order):
        bad.append(('glyph names', len(order) - len(set(order))))
    maps = [t.cmap for t in font['cmap'].tables if t.isUnicode()]
    if any(m != maps[0] for m in maps if len(m) == len(maps[0])):
        bad.append(('cmap', 'subtables differ'))
    return bad


def figures(font):
    names, metrics, rules = font.getBestCmap(), font['hmtx'], font['GSUB'].table
    found = {i for r in rules.FeatureList.FeatureRecord if r.FeatureTag == 'tnum' for i in r.Feature.LookupListIndex}
    swap = {k: v for i in found for s in rules.LookupList.Lookup[i].SubTable for k, v in getattr(s, 'ExtSubTable', s).mapping.items()}
    return {metrics[swap.get(names[ord(c)], names[ord(c)])][0] for c in '0123456789\u2007\u2012'}


def packed(plain, web):
    bad = []
    for tag in sorted(set(plain.reader.keys()) | set(web.reader.keys())):
        if tag in ('DSIG', 'loca'):
            continue
        if tag not in plain.reader.keys() or tag not in web.reader.keys():
            bad.append((tag, 'only in one file'))
        elif tag == 'glyf':
            bad += [n for n in plain.getGlyphOrder() if plain['glyf'][n] != web['glyf'][n]]
        elif tag == 'head':
            bad += [(tag, k) for k, v in vars(plain['head']).items() if k not in ('checkSumAdjustment', 'flags', 'tableTag') and getattr(web['head'], k) != v]
        elif plain.reader[tag] != web.reader[tag]:
            bad.append(tag)
    return bad


def drift(plain, print_font, style):
    first = native(style, 'otf')
    known, apart = origins(plain, style), {}
    ours, source, glyphs = print_font.getGlyphSet(), first.getGlyphSet(), plain.getGlyphSet()

    def place(name, pen, x=0, y=0):
        if name not in known:
            for part in plain['glyf'][name].components:
                place(part.glyphName, pen, x + part.x, y + part.y)
        elif known[name]:
            source[known[name]].draw(TransformPen(pen, (1, 0, 0, 1, x, y)))
        else:
            glyphs[name].draw(ReverseContourPen(TransformPen(pen, (1, 0, 0, 1, x, y))))

    for name in plain.getGlyphOrder():
        a, b = traced(ours[name].draw), traced(lambda pen: place(name, pen))
        same = [k for k, _ in a] == [k for k, _ in b]
        apart[name] = max((math.dist(p, q) for (_, u), (_, v) in zip(a, b) for p, q in zip(u, v)), default=0.) if same else math.inf
    return apart


def noise(path, seed, count=4000):
    source, font = TTFont(path), hb.Font(hb.Face(Path(path).read_bytes()))
    tags = sorted({r.FeatureTag for r in source['GSUB'].table.FeatureList.FeatureRecord})
    order, luck, bad = source.getGlyphOrder(), random.Random(seed), []
    codes = [c for c in source.getBestCmap() if c > 31]
    for _ in range(count):
        text = ''.join(chr(luck.choice(codes)) for _ in range(luck.randint(1, 9)))
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        buffer.language = luck.choice(('ru', 'kk', 'sr', 'mk', 'bg', 'en', 'tr', 'ro', 'ca'))
        hb.shape(font, buffer, {t: luck.random() < .5 for t in luck.sample(tags, min(4, len(tags)))})
        if any(order[i.codepoint] == '.notdef' for i in buffer.glyph_infos) or any(not -500 < p.x_advance < 2000 for p in buffer.glyph_positions):
            bad.append(text)
    return bad


def switches(text):
    return {t.lstrip('-'): t[0] != '-' for t in text.split()}


class Touch:
    def __init__(self, path, style):
        self.setter, self.seen = Setter(Path(path).read_bytes()), {}
        self.first = set(native(style).getGlyphOrder()) | (set(config()['native_cyrillic_clones']) if style == 'Italic' else set())
        codes = [chr(c) for c in sorted(self.setter.font.getBestCmap()) if c > 32]
        self.letters = [c for c in codes if '\u0400' <= c < '\u0530' and unicodedata.category(c) in ('Ll', 'Lu')]
        self.latin = [c for c in codes if c not in self.letters and unicodedata.category(c) in ('Ll', 'Lu') and c not in SKIP]
        self.signs = [c for c in codes if unicodedata.category(c)[0] in 'PSN' and c not in SKIP]

    def gap(self, text, features, language):
        run = self.setter.set(text, features, language)
        if len(run) != 2:
            return None
        (a, step, _, _), (b, _, dx, dy) = run
        if a in self.first and b in self.first:
            return None
        key = a, b, step + dx, dy
        if key not in self.seen:
            left, right = self.setter.edge(a), self.setter.edge(b)
            empty = left.is_empty or right.is_empty
            self.seen[key] = math.inf if empty or step + dx + right.bounds[0] - left.bounds[2] > FAR else left.distance(translate(right, step + dx, dy))
        return self.seen[key]

    def pairs(self, features, language):
        for a, b in itertools.product(self.letters, repeat=2):
            if a.islower() and b.isupper():
                continue
            space = self.gap(a + b, features, language)
            if space is not None and space < FLOOR['shelf' if a in SHELF else 'letters']:
                yield a + b, round(space, 1)

    def marks(self, letters, features, language):
        for a, b in itertools.product(letters, self.signs):
            for text in (a + b, b + a):
                space = self.gap(text, features, language)
                if space is not None and space < FLOOR['signs']:
                    yield text, round(space, 1)


def touch(job):
    path, style, features, language, kind = job
    probe, on = Touch(path, style), switches(features)
    if kind == 'letters':
        found = list(probe.pairs(on, language))
    elif kind == 'signs':
        found = list(probe.marks(probe.signs, on, language))
    elif not features and language == 'ru':
        found = list(probe.marks(probe.letters + probe.latin, on, language))
    else:
        plain = {c: probe.setter.set(c, {}, 'ru') for c in probe.letters}
        found = list(probe.marks([c for c in probe.letters if probe.setter.set(c, on, language) != plain[c]], on, language))
    return ('touching letters' if kind == 'letters' else 'touching signs', f'{features or "plain"} {language}', found)


def locate(root, name, ext):
    flat = Path(root) / f'{name}.{ext}'
    return flat if flat.exists() else Path(root) / ('variable' if name.startswith(STEM) else 'webfonts' if ext == 'woff2' else ext) / flat.name


def verify(job):
    kind, style, path, other = job
    font = TTFont(path)
    if kind == 'strict program':
        found = {}
        for version in VERSIONS:
            env = {**os.environ, 'FREETYPE_PROPERTIES': f'truetype:interpreter-version={version}'}
            found[version] = json.loads(subprocess.run([sys.executable, '-I', __file__, '--programs', str(path)], env=env, capture_output=True, text=True, check=True).stdout)
        return sorted(set(itertools.chain(*found.values())))
    if kind == 'context':
        want = maxCtxFont(font)
        return [] if font['OS/2'].usMaxContext == want else [(font['OS/2'].usMaxContext, want)]
    if kind == 'name':
        return titles(font)
    if kind == 'direction':
        return wrong(font)
    if kind == 'dotted circle':
        features = font['GPOS'].table.FeatureList.FeatureRecord
        used = {i for r in features if r.FeatureTag == 'mark' for i in r.Feature.LookupListIndex}
        tables = [(i, getattr(s, 'ExtSubTable', s)) for i in sorted(used) for s in font['GPOS'].table.LookupList.Lookup[i].SubTable]
        bases = collections.defaultdict(set)
        for i, table in tables:
            if table.LookupType == 4:
                bases[i] |= set(table.BaseCoverage.glyphs)
        circle = font.getBestCmap()[0x25CC]
        shared = {i for i in bases if circle in bases[i]}
        marks = {m for i, t in tables if t.LookupType == 4 for m in t.MarkCoverage.glyphs}
        reached = {m for i, t in tables if t.LookupType == 4 and i in shared for m in t.MarkCoverage.glyphs}
        return sorted(marks - reached)
    if kind == 'space':
        widths = [{font['hmtx'][n][0] for n in names} for names in NARROW]
        return [] if all(len(w) == 1 for w in widths) and max(widths[0]) < max(widths[1]) < max(widths[2]) else [[sorted(w) for w in widths]]
    if kind == 'tabular figure':
        widths = [figures(f) for f in (font, TTFont(other))]
        return [] if len(set().union(*widths)) == 1 else [sorted(w) for w in widths]
    if kind == 'table':
        return sums(font)
    if kind == 'web file':
        return packed(font, TTFont(other))
    if kind == 'outline':
        return [n for n, off in drift(TTFont(other), font, style).items() if off > EXACT]
    return noise(path, 7)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='build/release')
    parser.add_argument('--report', default='build/release/files.json')
    parser.add_argument('--programs')
    args = parser.parse_args()
    if args.programs:
        print(json.dumps(programs(args.programs)))
        return
    jobs, touches, hashes = [], [], {}
    for style in STYLES:
        names = [n for n in (f'{BASE}-{style}', f'{STEM}-{style}') if locate(args.root, n, 'ttf').exists()]
        for name in names:
            plain, web = locate(args.root, name, 'ttf'), locate(args.root, name, 'woff2')
            jobs += [(kind, style, plain, web) for kind in ('strict program', 'context', 'name', 'direction', 'dotted circle', 'space', 'table', 'web file', 'random text')]
            hashes |= {p.name: digest(p.read_bytes()) for p in (plain, web)}
        plain, prints = locate(args.root, names[0], 'ttf'), locate(args.root, names[0], 'otf')
        jobs += [(kind, style, prints, plain) for kind in ('context', 'name', 'direction', 'table', 'outline', 'random text')]
        jobs += [('tabular figure', style, locate(args.root, n, 'ttf'), locate(args.root, n.replace(style, STYLES[style == STYLES[0]]), 'ttf')) for n in names]
        hashes[prints.name] = digest(prints.read_bytes())
        touches += [(plain, style, features, language, kind) for features, language in MODES[style] for kind in ('letters', 'letters and signs')]
        touches += [(plain, style, features, 'ru', 'signs') for features in ('', 'case', 'tnum')] + [(plain, style, 'case', 'ru', 'letters and signs')]
    failed, checked = [], 0
    with concurrent.futures.ProcessPoolExecutor(min(4, os.cpu_count())) as pool:
        found = list(zip(touches, pool.map(touch, touches))) + list(zip(jobs, pool.map(verify, jobs)))
    for job, result in found:
        checked += 1
        if len(result) == 3 and isinstance(result, tuple):
            kind, mode, spots = result
            if spots:
                failed.append((kind, job[1], mode, len(spots), spots[:12]))
        elif result:
            failed.append((job[0], job[2].name, len(result), result[:12]))
    Path(args.report).write_text(json.dumps({'version': config()['version'], 'fonts': hashes, 'passed': checked - len(failed), 'failed': failed}, ensure_ascii=False, indent=2, default=str) + '\n')
    print(json.dumps({'passed': checked - len(failed), 'failed': len(failed)}))
    for item in failed:
        print('FAIL', str(item)[:420])
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
