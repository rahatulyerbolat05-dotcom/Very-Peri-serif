#!/usr/bin/env python3
from shapely.geometry import box
from outline_rules import ink

HEIGHT = 510


def length(setter, text):
    return sum(glyph[1] for glyph in setter.set(text))


def dark(setter, letter, around):
    shares = []
    for side in around:
        run = setter.set(side + letter + side)
        assert len(run) == 3, side + letter + side
        cell = sum(glyph[1] for glyph in run) - length(setter, side * 2)
        body = ink(setter.font, run[1][0]).intersection(box(-5000, 0, 5000, HEIGHT))
        shares.append(body.area / HEIGHT / cell)
    return sum(shares) / len(shares)


def middle(setter, letters, around):
    row = sorted(dark(setter, c, around) for c in letters)
    half = len(row) // 2
    return (row[half] + row[~half]) / 2
