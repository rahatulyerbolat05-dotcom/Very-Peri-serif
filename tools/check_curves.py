#!/usr/bin/env python3
import argparse, json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from refined_release import STYLES, config, curves

CORNER, AXIS = 26, 1.5
LEVELS = {'base': 'the drawing for text', 'thin': 'the thin end of the axis'}


def loops(lines):
    for line in lines:
        spots = [(*map(float, p.rstrip('~').split(',')), p[-1] != '~') for p in line.split(' ')]
        parts, start, count = [], 0, len(spots)
        while start < count:
            end = start + 1
            while not spots[end % count][2]:
                end += 1
            parts.append([spots[k % count][:2] for k in range(start, end + 1)])
            start = end
        yield parts


def step(a, b):
    return b[0] - a[0], b[1] - a[1]


def turn(u, v):
    return math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))


def bend(part, end):
    a, b, c = (part[3], part[2], part[1]) if end else part[:3]
    u, v = step(a, b), step(b, c)
    length = math.hypot(*u)
    return (u[0] * v[1] - u[1] * v[0]) * (-1 if end else 1) / length ** 3 if length else 0


def bent(lines, arm, limit):
    found = []
    for parts in loops(lines):
        for a, b in zip(parts[-1:] + parts[:-1], parts):
            u, v = step(a[-2], a[-1]), step(b[0], b[1])
            if len(a) + len(b) == 4 or min(math.hypot(*u), math.hypot(*v)) < arm:
                continue
            angle = abs(turn(u, v))
            if limit < angle < CORNER:
                found.append([round(b[0][0]), round(b[0][1]), round(angle, 1)])
    return found


def inside(lines, reach):
    found = []
    for parts in loops(lines):
        for a, b in zip(parts[-1:] + parts[:-1], parts):
            if len(a) < 4 or len(b) < 4 or min(math.dist(a[0], a[-1]), math.dist(b[0], b[-1])) < reach:
                continue
            u, v = step(a[-2], a[-1]), step(b[0], b[1])
            lean = abs(math.degrees(math.atan2(v[1], v[0]))) % 90
            if abs(turn(u, v)) < CORNER and min(lean, 90 - lean) > AXIS and bend(a, True) * bend(b, False) > 0:
                found.append([round(b[0][0]), round(b[0][1])])
    return found


def read(folder):
    import ufoLib2
    drawings = {}
    for style in STYLES:
        path = next(Path(folder).glob(f'*-{style}.ufo'))
        ufo = ufoLib2.Font.open(path)
        names, thin = ufo.lib['public.postscriptNames'], ufo.layers['Display']

        def line(contour):
            spots = list(contour)
            first = next(i for i, p in enumerate(spots) if p.type)
            return ' '.join(f'{p.x:g},{p.y:g}' + ('' if p.type else '~') for p in spots[first:] + spots[:first])

        drawings[style] = {names.get(g.name, g.name): {'base': [line(c) for c in g.contours], 'thin': [line(c) for c in thin[g.name].contours]}
                           for g in ufo if g.contours and g.markColor is not None}
    return drawings


def measure(drawings, rule):
    found = {}
    for style in STYLES:
        rows = drawings[style]
        found[style] = {'nodes inside an arc': {n: s for n, d in rows.items() if (s := inside(d['base'], rule['reach']))}}
        for level in LEVELS:
            found[style]['bent nodes, ' + LEVELS[level]] = {n: s for n, d in rows.items() if (s := bent(d[level], rule['arm'], rule['limit'][level]))}
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sources', help='a folder with UFO sources to measure instead of the release')
    parser.add_argument('--report', default='build/release/curves.json')
    args = parser.parse_args()
    rule = config()['curves']
    drawings = read(args.sources) if args.sources else {s: curves(s) for s in STYLES}
    found = measure(drawings, rule)
    passed, failed = 0, []
    for style, rules in found.items():
        for name, rows in rules.items():
            known = rule['known'][style].get(name, {})
            for glyph in drawings[style]:
                if rows.get(glyph, []) == known.get(glyph, []):
                    passed += 1
                else:
                    failed.append((style, glyph, name, rows.get(glyph, [])))
    totals = {s: {k: sum(map(len, v.values())) for k, v in r.items()} for s, r in found.items()}
    result = {'version': config()['version'], 'glyphs': {s: len(d) for s, d in drawings.items()}, 'found': totals, 'passed': passed, 'failed': [str(f) for f in failed]}
    if not args.sources:
        Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': passed, 'failed': len(failed), 'found': totals}))
    for item in failed[:15]:
        print('FAIL', item)
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
