#!/usr/bin/env python3
import math
from polish_audit import contours, segments, tangent_out

DENT_SPAN, DENT_TURN = 16, 6
ARM, BREAK = 20, 4
LINE, SLOPE = 36, .022
CORNER = 30
ENTRY = (444, 450, 458, 466, 474, 482, 490, 498)


def turn(a, b, c):
    u = math.atan2(b[1] - a[1], b[0] - a[0])
    v = math.atan2(c[1] - b[1], c[0] - b[0])
    return math.degrees((v - u + math.pi) % (2 * math.pi) - math.pi)


def finish(segment):
    return segment[2] if segment[0] == 'L' else segment[3]


def trace(contour):
    points = []
    for s in segments(contour):
        for i in range(1 if s[0] == 'L' else 6):
            t = i / 6
            p = s[1] if s[0] == 'L' else tuple(
                s[1][k] * (1 - t) ** 2 + 2 * s[2][k] * t * (1 - t) + s[3][k] * t * t for k in (0, 1))
            if not points or math.dist(p, points[-1]) > .2:
                points.append(p)
    return points


def dents(font, name):
    found = []
    for contour in contours(font, name):
        points = trace(contour)
        n = len(points)
        nodes = [(turn(points[i - 1], points[i], points[(i + 1) % n]), points[i], math.dist(points[i - 1], points[i])) for i in range(n)]
        for i, (angle, point, _) in enumerate(nodes):
            if abs(angle) < DENT_TURN:
                continue
            path, j = 0, i
            while True:
                j = (j + 1) % n
                path += nodes[j][2]
                if path > DENT_SPAN or j == i:
                    break
                if nodes[j][0] * angle < 0 and abs(nodes[j][0]) > DENT_TURN:
                    found.append(((point[0] + nodes[j][1][0]) / 2, (point[1] + nodes[j][1][1]) / 2, min(abs(angle), abs(nodes[j][0]))))
                    break
    merged = []
    for spot in found:
        k = next((k for k, m in enumerate(merged) if abs(spot[0] - m[0]) + abs(spot[1] - m[1]) <= 24), None)
        if k is None:
            merged.append(spot)
        elif spot[2] > merged[k][2]:
            merged[k] = spot
    return [tuple(round(v) for v in m) for m in merged]


def breaks(font, name, arm=ARM, limit=BREAK):
    found = []
    for contour in contours(font, name):
        parts = segments(contour)
        for a, b in zip(parts[-1:] + parts[:-1], parts):
            u, v = tangent_out(a, end=True), tangent_out(b, end=False)
            if not u or not v or 'Q' not in (a[0], b[0]) or min(math.dist(a[1], finish(a)), math.dist(b[1], finish(b))) < arm:
                continue
            angle = math.degrees(math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))))
            if limit < angle < 26:
                found.append((round(b[1][0]), round(b[1][1]), round(angle, 1)))
    return found


def tilted(font, name):
    found = []
    for contour in contours(font, name):
        for a, b in zip(contour, contour[1:] + contour[:1]):
            if not (a[2] and b[2]):
                continue
            dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
            if dx >= LINE and 0 < dy <= dx * SLOPE + .01 or dy >= LINE and 0 < dx <= dy * SLOPE + .01:
                found.append((round(a[0]), round(a[1]), min(dx, dy)))
    return found


def corners(font, name):
    found = []
    for contour in contours(font, name):
        parts = segments(contour)
        for a, b in zip(parts[-1:] + parts[:-1], parts):
            before = a[1] if a[0] == 'L' else a[2]
            if math.dist(before, b[1]) < .5 or math.dist(b[2], b[1]) < .5:
                continue
            angle = abs(turn(before, b[1], b[2]))
            if angle > CORNER:
                found.append((round(b[1][0]), round(b[1][1]), round(angle)))
    return found


def doubles(font, name):
    return [(b[0], b[1]) for contour in contours(font, name) for a, b in zip(contour, contour[1:] + contour[:1])
            if a[:2] == b[:2] and (a[2] or b[2])]


def crossings(font, name, level, axis=1):
    found = []
    for contour in contours(font, name):
        points = trace(contour)
        for a, b in zip(points, points[1:] + points[:1]):
            if (a[axis] <= level) != (b[axis] <= level):
                t = (level - a[axis]) / (b[axis] - a[axis])
                found.append(a[1 - axis] + t * (b[1 - axis] - a[1 - axis]))
    return sorted(found)


def entry(font, name):
    sides = [crossings(font, name, level)[:1] for level in ENTRY]
    if not all(sides):
        return []
    edge = min(s[0] for s in sides)
    return [s[0] - edge for s in sides]


def notch(font, name):
    spots = [p[0] for contour in contours(font, name) for p in contour]
    tops = [max(crossings(font, name, x + .5, 0), default=0) for x in range(round(min(spots)), round(max(spots)))]
    return max(min(max(tops[:i + 1]), max(tops[i:])) - top for i, top in enumerate(tops))


RULES = {'dents': dents, 'breaks': breaks, 'tilted': tilted, 'corners': corners, 'doubles': doubles}


def survey(font, names):
    result = {}
    for rule, measure in RULES.items():
        rows = {n: measure(font, n) for n in names}
        result[rule] = {n: r for n, r in rows.items() if r}
    return result


def drawn(font, native):
    glyf, source = font['glyf'], native['glyf']
    known = set(native.getGlyphOrder())
    prints = {source[n].compile(source) for n in known}
    return [n for n in font.getGlyphOrder() if n not in known and glyf[n].numberOfContours > 0 and glyf[n].compile(glyf) not in prints]
