#!/usr/bin/env python3
import numpy as np
from shapely.affinity import translate
from shapely.geometry import box
from text_rules import LEVELS

BANDS = {'u': (370, 560), 'l': (-25, 150)}
PLACES = (('', ''), ('', 'о'), ('', 'н'), ('', 'т'), ('к', ''), ('к', 'о'), ('к', 'н'), ('к', 'т'), ('т', 'о'), ('т', 'н'), ('щ', ''), ('щ', 'н'))
BODY, OPEN = (LEVELS > 20) & (LEVELS < 492), 130


class Neighbours:
    def __init__(self, setter):
        self.setter, self.parts, self.known = setter, {}, {}

    def meet(self, text, features=None, before='', after=''):
        run = self.setter.set(before + text + after, features)
        if len(run) != len(before + text + after):
            return None
        (left, advance, _, _), (right, _, shift, _) = run[len(before):len(before) + 2]
        return left, right, advance + shift

    def places(self, text):
        around = [(a.upper(), b.upper()) if text.isupper() else (a, b) for a, b in PLACES]
        return sorted({p for p in (self.meet(text, None, a, b) for a, b in around) if p})

    def part(self, name, band):
        if (name, band) not in self.parts:
            edge = self.setter.edge(name)
            self.parts[name, band] = edge if band is None else edge.intersection(box(-400, BANDS[band][0], 1700, BANDS[band][1]))
        return self.parts[name, band]

    def gap(self, left, right, place, bands=(None,)):
        key = left, right, place, tuple(bands)
        if key not in self.known:
            self.known[key] = min(self.part(left, b).distance(translate(self.part(right, b), place, 0))
                                  if not self.part(left, b).is_empty and not self.part(right, b).is_empty else 999. for b in bands)
        return self.known[key]

    def white(self, left, right, place):
        room = self.setter.side(right)[0] + place - self.setter.side(left)[1]
        room = room[BODY & np.isfinite(room)]
        return float(np.mean(np.clip(room, 0, OPEN))) if len(room) else None

    def range(self, text, bands):
        found = [self.gap(*p, bands) for p in self.places(text)]
        return min(found), max(found)

    def drift(self, text):
        whites = [w for w in (self.white(*p) for p in self.places(text)) if w is not None]
        return max(whites) - min(whites) if whites else 0.
