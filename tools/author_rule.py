#!/usr/bin/env python3
import numpy as np
from shapely.affinity import translate

BANDS = {'AA': (-20, 740), 'aa': (-20, 520), 'Aa': (-20, 740), 'aA': (-20, 740)}
LETTERS = {'A': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'a': 'abcdefghijklmnopqrstuvwxyz'}
STEP, AXIS, POWER = 10, 250, 2.2
DEPTH, FAR = 140, 196
SPREAD, NOISE, SWING = 35, 4, 18
MEETING, CLOSEST = 3, 4


def outline(setter, name, band):
    levels = np.arange(band[0], band[1] + 1, STEP) + .5
    low, high = np.full(len(levels), np.inf), np.full(len(levels), -np.inf)
    for line in setter.edge(name).geoms:
        spots = np.array(line.coords)
        for (x0, y0), (x1, y1) in zip(spots, spots[1:]):
            hit = (levels >= min(y0, y1)) & (levels <= max(y0, y1)) if y0 != y1 else np.zeros(len(levels), bool)
            if hit.any():
                x = x0 + (levels[hit] - y0) * (x1 - x0) / (y1 - y0) - (levels[hit] - AXIS) * setter.slant
                low[hit], high[hit] = np.minimum(low[hit], x), np.maximum(high[hit], x)
        x = spots[:, 0] - (spots[:, 1] - AXIS) * setter.slant
        row = np.round((spots[:, 1] - levels[0]) / STEP).astype(int)
        inside = (row >= 0) & (row < len(levels))
        np.minimum.at(low, row[inside], x[inside])
        np.maximum.at(high, row[inside], x[inside])
    return low, high


class Shapes:
    def __init__(self, setter, band):
        self.setter, self.band, self.known = setter, band, {}
        rows = np.arange(len(np.arange(band[0], band[1] + 1, STEP))) * STEP
        self.rise = (rows[:, None] - rows[None]) ** 2.

    def sides(self, name):
        if name not in self.known:
            self.known[name] = outline(self.setter, name, self.band)
        return self.known[name]

    def relief(self, name, right):
        low, high = self.sides(name)
        edge = high if right else -low
        drawn = np.isfinite(edge)
        depth = np.minimum(np.where(drawn, edge[drawn].max() - edge, FAR), FAR)
        depth = np.where(depth > DEPTH, DEPTH, depth)
        bell = np.exp(-.5 * (np.arange(-3, 4) / 1.5) ** 2)
        return np.convolve(np.pad(depth, 3, 'edge'), bell / bell.sum(), 'valid')[::3]

    def push(self, left, right, place):
        a, b = self.sides(left)[1], self.sides(right)[0] + place
        a, b = np.where(np.isfinite(a), a, -1e6), np.where(np.isfinite(b), b, 1e6)
        apart = np.maximum(b[None] - a[:, None], 1.)
        return float(((apart * apart + self.rise) ** (-POWER / 2)).sum())

    def balance(self, left, right, level):
        advance = self.setter.font['hmtx'][left][0]
        goal = level ** (-1 / POWER)
        measure = lambda x: self.push(left, right, x) ** (-1 / POWER) - goal
        x0, x1, low, high = advance - 60., advance + 20., advance - 300., advance + 400.
        f0, f1 = measure(x0), measure(x1)
        for _ in range(12):
            if abs(f1) < 1e-9 or abs(x1 - x0) < .02:
                break
            x = x1 - f1 * (x1 - x0) / (f1 - f0) if f1 != f0 else (low + high) / 2
            low, high = (low, min(high, x1)) if f1 > 0 else (max(low, x1), high)
            x = x if low <= x <= high else (low + high) / 2
            x0, f0, x1 = x1, f1, x
            f1 = measure(x1)
        return x1


class Rule:
    def __init__(self, native, kind):
        shapes = Shapes(native, BANDS[kind])
        runs = [native.set(a + b) for a in LETTERS[kind[0]] for b in LETTERS[kind[1]]]
        pairs = [(run[0][0], run[1][0], run[0][1] + run[1][2]) for run in runs if len(run) == 2]
        self.kind = kind
        self.level = float(np.exp(np.median(np.log([shapes.push(*p) for p in pairs]))))
        lefts = [shapes.relief(p[0], True) for p in pairs]
        rights = [shapes.relief(p[1], False) for p in pairs]
        rest = [place - shapes.balance(a, b, self.level) for a, b, place in pairs]
        if kind[0] == kind[1]:
            lefts, rights, rest = lefts + rights, rights + lefts, rest * 2
        self.lefts, self.rights = np.array(lefts), np.array(rights)
        rest = np.array(rest)
        self.middle = float(np.median(rest))
        likeness = self.alike(self.lefts, self.rights) + np.eye(len(rest)) * NOISE ** 2
        self.weights = np.linalg.solve(likeness, rest - self.middle)

    def alike(self, lefts, rights):
        gap = lambda a, b: ((a[:, None] - b[None]) ** 2).mean(2)
        return SWING ** 2 * np.exp(-.5 * (gap(lefts, self.lefts) + gap(rights, self.rights)) / SPREAD ** 2)

    def places(self, setter, pairs):
        shapes = Shapes(setter, BANDS[self.kind])
        lefts = np.array([shapes.relief(a, True) for a, _ in pairs])
        rights = np.array([shapes.relief(b, False) for _, b in pairs])
        return [shapes.balance(a, b, self.level) + extra for (a, b), extra in zip(pairs, self.alike(lefts, rights) @ self.weights + self.middle)]


def deviations(setter, rule, texts, floor):
    placed = [setter.placed(t) for t in texts]
    found = {}
    for text, (left, right, place, _), goal in zip(texts, placed, rule.places(setter, [p[:2] for p in placed])):
        distance = lambda x: setter.edge(left).distance(translate(setter.edge(right), x, 0))
        near, least = distance(goal), floor
        if rule.kind[1] == 'a' and near >= MEETING:
            least = min(floor, max(near - .1, CLOSEST))
        if near < least:
            if goal < place and distance(place) <= least:
                goal = place
            else:
                low, high = goal, max(goal, place) + 140
                for _ in range(13):
                    middle = (low + high) / 2
                    low, high = (low, middle) if distance(middle) >= least else (middle, high)
                goal = high
        found[text] = place - goal
    return found
