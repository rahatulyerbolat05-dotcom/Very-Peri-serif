#!/usr/bin/env python3
import argparse, collections, concurrent.futures, hashlib, io, itertools, json, os, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import box
from author_rule import Rule, deviations
from italic_rules_measure import polys, runs
from neighbour_rules import Neighbours
from outline_rules import arm, beak, breaks, dents, drawn, drop, entry, notch, repeats, shift, slits, survey, wide
from refined_release import FAMILY, STEM, STYLES, baseline, build, changed, config, outline
from text_rules import Setter, distances, heights, kerning, levels, points, signed_area
from weight_rules import dark, middle

UP = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ'
TEXTS = ('Съешь же ещё этих мягких французских булок', 'Қазақ тілі, Ұлы дала, Өнер және ғылым', '«Утро» 5 000 ₸ № 47 — „мысль“',
         'НЕ ТЕ АЛ КА ТТ ОО', 'AVATAR KAKAO office', 'за\u0301мок ға\u0301', 'по-казахски из-ю',
         'З’їзд ґанку, їжак і єнот', 'Ўсё добра, дзе ўзгоркі', 'Љубав, њива, ђак, ћуприја, џеп', 'Ѓорѓи ќе дојде, ѕвезда',
         'Җиңү көне, һава, өмет', 'Ҡурай ҙур, ҫәскә, ғаилә', 'Ҷаҳон, қонун, ӣд, ӯро', 'Ӗмӗр, ҫӗршыв, ӑста, ӳсӗм',
         'Ӧтнӧ, ӵуш, ӟеч, ӝыт', 'Ҳақ, мӣнавад; Ӕхсӕв', '1/2 13/25 м² H₂O ½ ¾ x³ y₁', '± ≠ ≤ ≥ ∞ ¬ ¤ ¦ µ ƒ100', '← → ↔ ↑ ↓ ↗ ↘ ↙ ↖ ↕',
         'Ѣѣ Ѳѳ Ѵѵ', 'Ӄӄ Ӆӆ Ӈӈ Ӷӷ Ԛԛ Ԝԝ', 'π ≈ 3,14; Δ √ ∑ ∏ ∫ ∂ Ω ‴', 'аттракцион кӛк тұтты', 'Ǵǵ Ȧȧ Ẽẽ')
FEATURES = ({}, {'dlig': True}, {'ss11': True}, {'ss10': True}, {'tnum': True}, {'ss01': True}, {'kern': False},
            {'frac': True}, {'case': True}, {'sups': True}, {'subs': True})


KINDS = ('new characters', 'new glyphs', 'changed glyphs', 'contour direction', 'other direction', 'changed pairs', 'kerning matrix', 'native kerning', 'spacing', 'row', 'overhang', 'tail clearance',
         'under the line', 'capitals too close', 'short form', 'feature name', 'feature', 'height', 'new letters', 'notdef', 'master', 'hinting', 'left side bearing', 'advances', 'version', 'dents', 'breaks', 'tilted', 'corners', 'doubles', 'entry stroke', 'notch', 'kept form',
         'sharp inner corner', 'drop', 'beak', 'author rule', 'stress mark', 'moved form', 'too wide', 'arm too long', 'shifted glyph', 'different gap', 'different white', 'close without kerning', 'tail and descender',
         'other script', 'darkness', 'outline drawn twice')


def shaper(path):
    font = TTFont(path)
    raw = Path(path).read_bytes()
    if font.flavor:
        font.flavor = None
        buffer = io.BytesIO()
        font.save(buffer)
        raw = buffer.getvalue()
    face = hb.Font(hb.Face(raw))
    order = font.getGlyphOrder()

    def shape(text, features=None, language=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        if language:
            buffer.language = language
        hb.shape(face, buffer, features or {})
        return [(order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buffer.glyph_infos, buffer.glyph_positions)]
    return font, shape


def instructions(font, name):
    program = getattr(font['glyf'][name], 'program', None)
    return program.getBytecode() if program else b''


def whites(font, name, height):
    ink = runs(polys(font, name, 0), height)
    return [b[0] - a[1] for a, b in zip(ink, ink[1:])]


def changes(font, old, script, moved):
    steps = distances(font, old, script, moved)
    cmap, index = old.getBestCmap(), old.getReverseGlyphMap()
    codes = [c for c in sorted(cmap) if c >= 32]
    rows = np.array([index[cmap[c]] for c in codes])
    seen = steps[np.ix_(rows, rows)]
    pairs = {chr(codes[i]) + chr(codes[j]): int(seen[i, j]) for i, j in zip(*np.nonzero(seen))}
    return pairs, {'changed_pairs': int(np.count_nonzero(steps)), 'sha256': hashlib.sha256(kerning(font, script).astype('<i4').tobytes()).hexdigest()}


def verify(style, root):
    root = Path(root)
    cfg = config()
    passed, failed = 0, []

    def ck(ok, label):
        nonlocal passed
        if ok:
            passed += 1
        else:
            failed.append(label)

    def locate(style, ext):
        flat = root / f'{STEM}-{style}.{ext}'
        return flat if flat.exists() else root / ('webfonts' if ext == 'woff2' else ext) / flat.name

    hashes = {}
    paths = {ext: locate(style, ext) for ext in ('ttf', 'otf', 'woff2')}
    opened = {ext: shaper(p) for ext, p in paths.items()}
    font, shape = opened['ttf']
    old = TTFont(io.BytesIO(baseline(style)))
    native = TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{style}.ttf')
    expected = build(style)
    added = [int(c[2:], 16) for c in cfg['new_characters']]
    masters = expected.getGlyphSet()
    natives = native.getGlyphSet()
    glyphs, before = font.getGlyphSet(), old.getGlyphSet()
    for ext, path in paths.items():
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        ck(ots.sanitize(str(path), os.devnull, capture_output=True).returncode == 0, (style, ext, 'OTS'))
        f = opened[ext][0]
        ck(f['name'].getDebugName(5) == 'Version ' + config()['version'], (style, ext, 'version'))
        ck(f['name'].getDebugName(1) == FAMILY and f['name'].getDebugName(6) == f'{STEM}-{style}', (style, ext, 'names'))
        ck(f.getGlyphOrder() == font.getGlyphOrder(), (style, ext, 'glyph order'))
        reached = f.getBestCmap()
        ck({c: reached.get(c) for c in old.getBestCmap()} == old.getBestCmap(), (style, ext, 'cmap kept'))
        ck(sorted(set(reached) - set(old.getBestCmap())) == added, (style, ext, 'new characters'))
    ck(font.getGlyphOrder() == old.getGlyphOrder() + cfg['new_glyphs'][style], (style, 'new glyphs'))
    present = set(font.getGlyphOrder())
    for name in expected.getGlyphOrder():
        ck(name in present and outline(font, glyphs, name) == outline(expected, masters, name) and font['hmtx'][name] == expected['hmtx'][name], (style, name, 'master'))
    for name in native.getGlyphOrder():
        ck(outline(font, glyphs, name) == outline(native, natives, name) and font['hmtx'][name] == native['hmtx'][name], (style, name, 'native'))
    cmap = font.getBestCmap()
    shared = set(old.getGlyphOrder())
    advances = [n for n in font.getGlyphOrder() if n in shared and font['hmtx'][n][0] != old['hmtx'][n][0]]
    ck(advances == cfg['changed_advances'][style], (style, 'advances', advances))
    scope = {n for n in changed(font, old) if n in shared}
    moved = cfg['shifted_glyphs'][style]
    known = set(cfg['changed_glyphs'][style]) | set(cfg['reoriented_glyphs'][style]) | set(moved)
    ck(scope == known, (style, 'changed glyphs', sorted(scope ^ known)))
    for name, step in moved.items():
        ck(shift(font, old, name) == step and (instructions(font, name) == instructions(old, name)) != (name in cfg['reoriented_glyphs'][style]), (style, name, 'shifted glyph', step))
    for name in cfg['reoriented_glyphs'][style]:
        ck(shift(font, old, name) == moved.get(name, 0) and signed_area(font, name) < signed_area(old, name), (style, name, 'same contour, other direction'))
    fresh = [n for n in old.getGlyphOrder() if n not in known and instructions(font, n) != instructions(old, n)]
    ck(fresh == cfg['new_programs'][style] and all(instructions(font, n) for n in fresh), (style, 'new instructions', fresh))
    for name in font.getGlyphOrder():
        ck(not repeats(font, name), (style, name, 'outline drawn twice'))
    own = drawn(font, native)
    for name in own:
        ck(signed_area(font, name) < 0, (style, name, 'contour direction'))
    for rule, rows in survey(font, own).items():
        for name in own:
            spots = [list(s) for s in rows.get(name, [])]
            ck(spots == cfg['outline_exceptions'][style][rule].get(name, []), (style, name, rule, spots))
    strokes = cfg['entry_strokes'][style]
    for model, names in strokes['models'].items():
        want = entry(native, model)
        for name in names:
            off = max((abs(a - b) for a, b in zip(entry(font, name), want)), default=999)
            ck(off <= strokes['tolerance'], (style, name, 'entry stroke', model, round(off, 1)))
    for name in own:
        if 'uni04' in name:
            spots = [list(s) for s in slits(font, name)]
            ck(spots == cfg['sharp_corners'][style].get(name, []), (style, name, 'sharp inner corner', spots))
    for name, frame, source, place, tolerance in cfg['drops'][style]:
        size, want = drop(font, name, frame), drop(native, source, place)
        ck(abs(size - want) <= tolerance, (style, name, 'drop', round(size, 1), source, round(want, 1)))
    for name, end, source, mirrored in cfg['beaks']['ends'][style]:
        off = beak(font, name, end, native, source, mirrored)
        ck(off <= cfg['beaks']['area'], (style, name, 'beak', end, source, round(off)))
    for name, depth in cfg['notches'][style].items():
        found = notch(font, name)
        ck(abs(found - depth) <= 3, (style, name, 'notch', round(found), depth))
    for name, source in cfg['kept_forms'][style].items():
        ck(name in present and outline(font, glyphs, name) == outline(old, before, source) and font['hmtx'][name] == old['hmtx'][source]
           and instructions(font, name) == instructions(old, source), (style, name, 'kept form'))
    for name, form in cfg['moved_forms'][style].items():
        source, step = form['source'], form['shift']
        ck(points(font, name) == [(x + step, y, on) for x, y, on in points(old, source)] and instructions(font, name) == instructions(old, source)
           and font['hmtx'][name] == (form['advance'], old['hmtx'][source][1] + step), (style, name, 'moved form', source))
    for name, source, low, high in cfg['widths'][style]['whole']:
        share = wide(font, name) / wide(native, source)
        ck(low <= share <= high, (style, name, 'too wide', source, round(share, 2)))
    for name, height, source, level, low, high in cfg['widths'][style]['arms']:
        share = arm(font, name, height) / arm(native, source, level)
        ck(low <= share <= high, (style, name, 'arm too long', source, round(share, 2)))
    if style == 'Italic':
        em, want = cmap[ord('м')], cfg['italic_em']
        top, low = whites(font, em, 433.1), whites(font, em, 92.1)
        ck(font['hmtx'][em] == (want['advance'], want['lsb']), (style, 'em metrics', font['hmtx'][em]))
        ck(abs(max(top) - want['head_gap']) <= 1.5, (style, 'em head gap', max(top)))
        ck(max(top) / low[0] <= want['gap_to_left_counter'], (style, 'em head gap to left counter', round(max(top) / low[0], 2)))
        ck(not breaks(font, em, 5, 1.5) and not dents(font, em), (style, 'em smooth contour'))
    record = json.loads(Path(cfg['kerning']['changes']).read_text())[style]
    ck(hashlib.sha256(Path(cfg['kerning']['changes']).read_bytes()).hexdigest() == cfg['kerning']['sha256'], (style, 'list of changed pairs'))
    for script, listed in (('latn', record['all_scripts'] | record['latin_only']), ('cyrl', record['all_scripts'] | record['cyrillic_only'])):
        pairs, matrix = changes(font, old, script, moved)
        ck(pairs == listed, (style, script, 'changed pairs', len(pairs), len(listed)))
        ck(matrix == cfg['kerning']['matrices'][style][script], (style, script, 'kerning matrix', matrix['changed_pairs']))
    for ext in ('ttf', 'woff2'):
        f = opened[ext][0]
        for tag in ('cvt ', 'fpgm', 'prep'):
            ck(f.getTableData(tag) == native.getTableData(tag), (style, ext, tag.strip(), 'hinting'))
        for name in native.getGlyphOrder():
            same = instructions(f, name) == instructions(native, name)
            ck(same != (name in cfg['repaired_programs']), (style, ext, name, 'hinting'))
        for name in f.getGlyphOrder():
            glyph = f['glyf'][name]
            ck(not glyph.numberOfContours or f['hmtx'][name][1] == glyph.xMin, (style, ext, name, 'left side bearing'))
    size = len(native.getGlyphOrder())
    ck(not (kerning(font, 'latn')[:size, :size] - kerning(native, 'latn')).any(), (style, 'native kerning'))
    raw = paths['ttf'].read_bytes()
    setter = Setter(raw)
    for reference, tolerance, followers in cfg['spacing'][style]:
        want = setter.gap(reference) if isinstance(reference, str) else reference
        for text in followers.split():
            ck(abs(setter.gap(text) - want) <= tolerance, (style, text, 'spacing', round(setter.gap(text)), round(want)))
    for rule, measure in (('row', setter.white), ('overhang', setter.overhang), ('tail clearance', setter.clearance), ('under the line', setter.under)):
        for reference, tolerance, followers in cfg['rows'][style].get(rule, []):
            want = measure(reference) if isinstance(reference, str) else reference
            for text in followers.split():
                ck(abs(measure(text) - want) <= tolerance, (style, text, rule, round(measure(text)), round(want)))
    near = cfg['author_rule']
    author = Setter(Path(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{style}.ttf').read_bytes())
    for kind, floor in near['floor'][style].items():
        texts = [a + b for a, b in itertools.product(*(near['letters'] if c == 'A' else near['letters'].lower() for c in kind))]
        for text, off in deviations(setter, Rule(author, kind), texts, floor).items():
            known = near['apart'][style].get(text)
            ck(abs(off) <= near['limit'] if known is None else abs(off - known) <= near['drift'], (style, text, 'author rule', round(off)))
    rule = cfg['darkness']
    around, latin = rule['around']
    for letter, source, low, high in rule['letters'][style]:
        share = dark(setter, letter, around) / dark(author, source, latin)
        ck(low <= share <= high, (style, letter, 'darkness', source, round(share, 3)))
    norm, (low, high) = middle(author, rule['reference'], latin), rule['limits'][style]
    for letter in rule['row']:
        share = dark(setter, letter, around) / norm
        ck(low <= share <= high, (style, letter, 'darkness', rule['reference'], round(share, 3)))
    capitals = [chr(c) for c in sorted(cmap) if 0x400 <= c < 0x530 and unicodedata.category(chr(c)) == 'Lu' and len(shape(chr(c))) == 1]
    for a, b in itertools.product(capitals, repeat=2):
        space = setter.gap(a + b)
        ck(space >= cfg['capital_floor'][style], (style, a + b, 'capitals too close', round(space, 1)))
    twins, index = cfg['short_forms'][style], font.getReverseGlyphMap()
    order, line = font.getGlyphOrder(), cfg['short_form_top']
    advance, still = np.array([font['hmtx'][n][0] for n in order]), {n for n in order if n == '.notdef' or not font['hmtx'][n][0]} | set(twins)
    plain = np.array([n not in still for n in order])
    tailed = np.array([bool(setter.edge(n).bounds) and setter.edge(n).bounds[1] < line for n in order])
    placed = kerning(font, 'cyrl') + advance[:, None]
    for short, source in twins.items():
        ck(short in present, (style, short, 'short form', 'missing'))
        if short not in present:
            continue
        a, b = index[short], index[source]
        upper = [setter.edge(n).intersection(box(-5000, line + 10, 5000, 5000)) for n in (short, source)]
        step = round(upper[0].bounds[0] - upper[1].bounds[0])
        apart = upper[0].hausdorff_distance(translate(upper[1], step, 0))
        ck(apart <= cfg['short_form_drift'], (style, short, 'short form', 'drawing above the line', round(apart, 1)))
        ck((abs(placed[a] - placed[b] - step)[plain] <= 1).all(), (style, short, 'short form', 'next letter'))
        off = placed[:, a] - placed[:, b] + step
        ck((abs(off)[plain & ~tailed] <= 1).all() and (off[plain & tailed] <= 1).all(), (style, short, 'short form', 'letter before'))
        for size in map(int, cfg['pixel_heights']['sizes']):
            tops = levels(raw, (short, source), size)
            ck(abs(tops[short] - tops[source]) <= .05, (style, short, 'short form', f'{size} px', 'height', tops))
    for text in cfg['short_form_texts'][style]:
        for ext in paths:
            ck({g[0] for g in opened[ext][1](text)} & set(twins), (style, ext, text, 'short form', 'not used'))
    near = Neighbours(setter)
    rule = cfg['neighbours']
    for bands, texts in rule['texts'].items() if style == 'Regular' else ():
        for text in texts.split():
            want = rule['apart'].get(text, rule['gap'])
            low, high = near.range(text, bands)
            ck(want - rule['tolerance'] <= low and high <= want + rule['tolerance'], (style, text, 'different gap', round(low, 1), round(high, 1), want))
    for a, b in itertools.product(UP.lower() + UP, repeat=2):
        if a.islower() and b.isupper():
            continue
        off = near.drift(a + b)
        ck(off <= rule['drift'], (style, a + b, 'different white', round(off, 1)))
    for name, features in (('kern off', {'kern': False}), ('all off', {'kern': False, 'calt': False})):
        known = set(cfg['bare']['near'][style][name].split())
        for a, b in itertools.product(UP.lower() + UP, UP.lower()):
            place = near.meet(a + b, features)
            ck(not place or a + b in known or near.gap(*place) >= cfg['bare']['floor'], (style, a + b, 'close without kerning', name))
    rule = cfg['tails']
    for a, (kind, floor) in itertools.product(rule['letters'][style], rule['floors'].items()):
        for b in rule['descenders'][kind]:
            space = setter.under(a + b)
            ck(not space < floor, (style, a + b, 'tail and descender', round(space, 1), floor))
    rule, shared = cfg['other_script'], set(native.getGlyphOrder()) | (set(cfg['native_cyrillic_clones']) if style == 'Italic' else set())
    for a, b in itertools.product(rule['letters'], UP.lower() + UP):
        for text in (a + b, b + a):
            run = {g[0] for g in setter.set(text)}
            if len(setter.set(text)) != 2 or run <= shared:
                continue
            space = setter.gap(text)
            ck(space >= rule['floor'], (style, text, 'other script', round(space, 1)))
    for case in cfg['shaping']:
        for ext in paths:
            found = [g[0] for g in opened[ext][1](case['text'], {f.lstrip('-'): f[0] != '-' for f in case['features']}, case['language'])]
            ck(found == case['glyphs'][style], (style, ext, case['text'], case['language'], 'feature', found))
    for ext, (language, key) in itertools.product(paths, ((0x409, 'feature_names'), (0x419, 'russian_names'))):
        f = opened[ext][0]
        labels = {r.FeatureTag: str(f['name'].getName(r.Feature.FeatureParams.UINameID, 3, 1, language)) for r in f['GSUB'].table.FeatureList.FeatureRecord
                  if r.FeatureTag in cfg[key][style]}
        ck(labels == cfg[key][style], (style, ext, 'feature name', labels))
    rule = cfg['pixel_heights']
    for size, want in rule['sizes'].items():
        for key, height in zip(('lowercase', 'capitals'), want):
            reachable = [c for c in rule[key] if ord(c) in cmap]
            off = {c: round(top, 2) for c, top in heights(raw, reachable, int(size)).items() if abs(top - height) > rule['tolerance']}
            ck(not off and len(reachable) == len(rule[key]), (style, size + ' px', key, 'height', off))
    for text, features in itertools.product(TEXTS + tuple(a + b for a, b in itertools.product(UP, UP.lower())), FEATURES):
        want = shape(text, features)
        ck('.notdef' not in {g[0] for g in want}, (style, text, features, 'notdef'))
        for ext in ('otf', 'woff2'):
            ck(opened[ext][1](text, features) == want, (style, ext, text, features))
    letters = [chr(c) for c in cmap if 0x400 <= c < 0x530]
    fresh = [c for c in cfg['extension_characters'] if 0x400 <= ord(c) < 0x530]
    for a, b in itertools.chain(itertools.product(fresh, letters), itertools.product(letters, fresh)):
        want = shape(a + b)
        ck('.notdef' not in {g[0] for g in want}, (style, a + b, 'notdef'))
        for ext in ('otf', 'woff2'):
            ck(opened[ext][1](a + b) == want, (style, ext, a + b, 'new letters'))
    formed = [a + b for a, b in itertools.product(UP, UP) if len(shape(a + b, {'dlig': True})) == 1]
    ck(len(formed) == 41, (style, 'dlig count', len(formed)))
    ck(all(len(shape(a + b)) == 2 for a, b in itertools.product(UP, UP)), (style, 'ligature without dlig'))
    ck(('uni043D.ss11' in {g[0] for g in shape('н', {'ss11': True})}) == (style == 'Regular'), (style, 'ss11'))
    for a, b in itertools.product(UP.lower(), UP.lower()):
        if len(unicodedata.normalize('NFC', a + '\u0301')) == 1:
            continue
        for plain, marked in ((a + b, a + '\u0301' + b), (b + a, b + a + '\u0301')):
            bare, stressed = shape(plain), shape(marked)
            if len(bare) == 2:
                ck(sum(g[1] for g in bare) == sum(g[1] for g in stressed), (style, plain, 'kerning across a stress mark'))
    return hashes, passed, [str(x) for x in failed]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='build/release')
    parser.add_argument('--report', default='build/release/refined.json')
    parser.add_argument('--summary', action='store_true')
    args = parser.parse_args()
    hashes, passed, failed = {}, 0, []
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        for part, count, errors in pool.map(verify, STYLES, [args.root] * 2):
            hashes.update(part)
            passed += count
            failed += errors
    report = {'version': config()['version'], 'fonts': hashes, 'passed': passed, 'failed': failed}
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': passed, 'failed': len(failed)}))
    for item in failed[:15]:
        print('FAIL', item)
    if args.summary:
        print(json.dumps(collections.Counter(next((k for k in KINDS if repr(k)[1:-1] in item), 'other') for item in failed), ensure_ascii=False, indent=1))
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
