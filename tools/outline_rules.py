#!/usr/bin/env python3
import math
import numpy as np
from shapely import maximum_inscribed_circle
from shapely.affinity import scale, skew, translate
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from polish_audit import contours, segments, tangent_out
from text_rules import points

DENT_SPAN, DENT_TURN, DENT_STEP = 16, 6, 2
ARM, BREAK = 20, 4
LINE, SLOPE = 36, .022
CORNER = 30
ENTRY = (444, 450, 458, 466, 474, 482, 490, 498)
SLIT_SPAN, SLIT_TURN, SLIT_ARM, SLIT_DEPTH, SLIT = 11, 115, 26, 3, 6
BEAK_ENDS = {'top': (530, 660), 'bottom': (-50, 200)}
BEAK_REACH = 60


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


def spaced(points, step):
    ring = np.array(points + points[:1], float)
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]
    spots = np.linspace(0, way[-1], max(3, round(way[-1] / step)), endpoint=False)
    return [tuple(map(float, p)) for p in np.c_[np.interp(spots, way, ring[:, 0]), np.interp(spots, way, ring[:, 1])]]


def dents(font, name):
    found = []
    for contour in contours(font, name):
        points = spaced(trace(contour), DENT_STEP)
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


def repeats(font, name):
    glyf, seen, found, start = font['glyf'], set(), [], 0
    if not glyf[name].numberOfContours:
        return found
    spots, ends, flags = glyf[name].getCoordinates(glyf)
    for end in ends:
        for part in segments([(*spots[i], bool(flags[i] & 1)) for i in range(start, end + 1)]):
            head, tail = part[1], finish(part)
            step = (frozenset((head, tail)), None if part[0] == 'L' else part[2])
            if head != tail and step in seen:
                found.append(tail)
            seen.add(step)
        start = end + 1
    return found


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


def slits(font, name, limit=SLIT):
    found = set()
    for contour in contours(font, name):
        points = trace(contour)
        ring = np.array(points + points[:1])
        way = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]
        count = int(way[-1])
        if count < 60:
            continue
        spots = np.linspace(0, way[-1], count, endpoint=False)
        path = np.c_[np.interp(spots, way, ring[:, 0]), np.interp(spots, way, ring[:, 1])]
        step = np.roll(path, -1, 0) - path
        course = np.arctan2(step[:, 1], step[:, 0])
        bend = (course - np.roll(course, 1) + math.pi) % (2 * math.pi) - math.pi
        total = sum(np.roll(bend, k) for k in range(-SLIT_SPAN, SLIT_SPAN + 1))
        smooth = sum(np.roll(total, k) for k in range(-2, 3))
        for i in np.nonzero(total > math.radians(SLIT_TURN))[0]:
            around = [(i + k) % count for k in range(-16, 17)]
            if smooth[i] < smooth[around].max():
                continue
            arms = [path[(i + k) % count] - path[i] for k in (-SLIT_ARM, SLIT_ARM)]
            axis = sum(a / np.hypot(*a) for a in arms)
            axis /= np.hypot(*axis)
            near = [(i + k) % count for k in range(-22, 23)]
            tip = min(near, key=lambda k: path[k] @ axis)
            sides = [next((path[(tip + way * k) % count] for k in range(1, 60)
                           if (path[(tip + way * k) % count] - path[tip]) @ axis >= SLIT_DEPTH), None) for way in (-1, 1)]
            if any(s is None for s in sides):
                continue
            across = sides[1] - sides[0]
            if abs(axis[0] * across[1] - axis[1] * across[0]) < limit:
                found.add((round(float(path[tip][0])), round(float(path[tip][1]))))
    return sorted(found)


def ink(font, name):
    parts = {True: [], False: []}
    for contour in contours(font, name):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(contour, contour[1:] + contour[:1]))
        parts[area < 0].append(Polygon(trace(contour)).buffer(0))
    return unary_union(parts[True]).difference(unary_union(parts[False]))


def drop(font, name, frame):
    return 2 * maximum_inscribed_circle(ink(font, name).intersection(box(*frame)), 1).length


def beak(font, name, end, native, source, mirrored):
    angle, band = font['post'].italicAngle, BEAK_ENDS[end]
    shapes = [skew(ink(f, n), angle, 0, origin=(0, 0)) for f, n in ((font, name), (native, source))]
    if mirrored:
        shapes[1] = scale(shapes[1], -1, 1, origin=(0, 0))
    shapes = [s.intersection(box(-5000, band[0], 5000, band[1])) for s in shapes]
    shapes = [translate(s, -s.bounds[0], 0).intersection(box(-1, -1000, BEAK_REACH, 2000)) for s in shapes]
    return shapes[0].symmetric_difference(shapes[1]).area


def upright(font, name):
    return skew(ink(font, name), font['post'].italicAngle, 0, origin=(0, 0))


def wide(font, name):
    left, _, right, _ = upright(font, name).bounds
    return right - left


def arm(font, name, height):
    shape = upright(font, name)
    return shape.intersection(LineString([(-5000, height), (5000, height)])).bounds[0] - shape.bounds[0]


RULES = {'dents': dents, 'breaks': breaks, 'tilted': tilted, 'corners': corners, 'doubles': doubles}


def survey(font, names):
    result = {}
    for rule, measure in RULES.items():
        rows = {n: measure(font, n) for n in names}
        result[rule] = {n: r for n, r in rows.items() if r}
    return result


def figure(glyf, name):
    spots, ends, flags = glyf[name].getCoordinates(glyf)
    left = min(x for x, _ in spots)
    return tuple((x - left, y, flag & 1) for (x, y), flag in zip(spots, flags)), tuple(ends)


def drawn(font, native):
    glyf, source = font['glyf'], native['glyf']
    known = set(native.getGlyphOrder())
    prints = {figure(source, n) for n in known if source[n].numberOfContours > 0}
    return [n for n in font.getGlyphOrder() if n not in known and glyf[n].numberOfContours > 0 and figure(glyf, n) not in prints]


def shift(font, old, name):
    a, b = points(old, name), points(font, name)
    step = {(q[0] - p[0], q[1] - p[1], q[2] - p[2]) for p, q in zip(a, b)}
    return next(iter(step))[0] if len(a) == len(b) and len(step) == 1 and next(iter(step))[1:] == (0, 0) else None
