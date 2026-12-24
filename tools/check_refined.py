#!/usr/bin/env python3
import argparse, concurrent.futures, hashlib, io, itertools, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from italic_rules_measure import polys, runs
from outline_rules import breaks, dents, drawn, survey
from refined_release import STYLES, baseline, build, changed, config, outline

UP = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ'
TEXTS = ('Съешь же ещё этих мягких французских булок', 'Қазақ тілі, Ұлы дала, Өнер және ғылым', '«Утро» 5 000 ₸ № 47 — „мысль“',
         'НЕ ТЕ АЛ КА ТТ ОО', 'AVATAR KAKAO office', 'за\u0301мок ға\u0301', 'по-казахски из-ю')
FEATURES = ({}, {'dlig': True}, {'ss11': True}, {'ss10': True}, {'tnum': True}, {'ss01': True}, {'kern': False})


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

    def shape(text, features=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(face, buffer, features or {})
        return [(order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buffer.glyph_infos, buffer.glyph_positions)]
    return font, shape


def whites(font, name, height):
    ink = runs(polys(font, name, 0), height)
    return [b[0] - a[1] for a, b in zip(ink, ink[1:])]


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
        flat = root / f'VeryPeriSerif-{style}.{ext}'
        return flat if flat.exists() else root / ('webfonts' if ext == 'woff2' else ext) / flat.name

    hashes = {}
    paths = {ext: locate(style, ext) for ext in ('ttf', 'otf', 'woff2')}
    opened = {ext: shaper(p) for ext, p in paths.items()}
    font, shape = opened['ttf']
    old = TTFont(io.BytesIO(baseline(style)))
    native = TTFont(f'reference/instrument-serif/fonts/ttf/InstrumentSerif-{style}.ttf')
    expected = build(style)
    masters = expected.getGlyphSet()
    natives = native.getGlyphSet()
    glyphs, before = font.getGlyphSet(), old.getGlyphSet()
    for ext, path in paths.items():
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        ck(ots.sanitize(str(path), os.devnull, capture_output=True).returncode == 0, (style, ext, 'OTS'))
        f = opened[ext][0]
        ck(f['name'].getDebugName(5) == 'Version ' + config()['version'], (style, ext, 'version'))
        ck(f['name'].getDebugName(1) == 'Very Peri Serif' and f['name'].getDebugName(6) == f'VeryPeriSerif-{style}', (style, ext, 'names'))
        ck(f.getGlyphOrder() == font.getGlyphOrder(), (style, ext, 'glyph order'))
        ck(f.getBestCmap() == old.getBestCmap(), (style, ext, 'cmap'))
    for name in font.getGlyphOrder():
        ck(outline(font, glyphs, name) == outline(expected, masters, name) and font['hmtx'][name] == expected['hmtx'][name], (style, name, 'master'))
    for name in native.getGlyphOrder():
        ck(outline(font, glyphs, name) == outline(native, natives, name) and font['hmtx'][name] == native['hmtx'][name], (style, name, 'native'))
    cmap = font.getBestCmap()
    advances = [n for n in font.getGlyphOrder() if font['hmtx'][n][0] != old['hmtx'][n][0]]
    ck(advances == cfg['changed_advances'][style], (style, 'advances', advances))
    scope = sorted(changed(font, old))
    ck(scope == cfg['changed_glyphs'][style], (style, 'changed glyphs', sorted(set(scope) ^ set(cfg['changed_glyphs'][style]))))
    own = drawn(font, native)
    for rule, rows in survey(font, own).items():
        for name in own:
            spots = [list(s) for s in rows.get(name, [])]
            ck(spots == cfg['outline_exceptions'][style][rule].get(name, []), (style, name, rule, spots))
    if style == 'Italic':
        em, want = cmap[ord('м')], cfg['italic_em']
        top, low = whites(font, em, 433.1), whites(font, em, 92.1)
        ck(font['hmtx'][em] == (want['advance'], want['lsb']), (style, 'em metrics', font['hmtx'][em]))
        ck(abs(max(top) - want['head_gap']) <= 1.5, (style, 'em head gap', max(top)))
        ck(max(top) / low[0] <= want['gap_to_left_counter'], (style, 'em head gap to left counter', round(max(top) / low[0], 2)))
        ck(not breaks(font, em, 5, 1.5) and not dents(font, em), (style, 'em smooth contour'))
    for text, features in itertools.product(TEXTS + tuple(a + b for a, b in itertools.product(UP, UP.lower())), FEATURES):
        want = shape(text, features)
        ck('.notdef' not in {g[0] for g in want}, (style, text, features, 'notdef'))
        for ext in ('otf', 'woff2'):
            ck(opened[ext][1](text, features) == want, (style, ext, text, features))
    single = {c: cmap[ord(c)] for c in UP}
    formed = [a + b for a, b in itertools.product(UP, UP) if len(shape(a + b, {'dlig': True})) == 1]
    ck(len(formed) == 41, (style, 'dlig count', len(formed)))
    ck(all(len(shape(a + b)) == 2 for a, b in itertools.product(UP, UP)), (style, 'ligature without dlig'))
    ck(('uni043D.ss11' in {g[0] for g in shape('н', {'ss11': True})}) == (style == 'Regular'), (style, 'ss11'))
    for a, b in itertools.product(UP.lower(), UP.lower()):
        plain = [g for g in shape(a + b)]
        marked = [g for g in shape(a + '\u0301' + b)]
        if len(plain) == 2:
            ck(sum(g[1] for g in plain) == sum(g[1] for g in marked), (style, a + b, 'kerning across a stress mark'))
    return hashes, passed, [str(x) for x in failed]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='build/release')
    parser.add_argument('--report', default='build/release/refined.json')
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
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
