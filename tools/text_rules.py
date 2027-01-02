#!/usr/bin/env python3
import io
import freetype
import numpy as np
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import MultiLineString, box

STEPS = 8
LEVELS = np.arange(1, 510, 7.0)
REACH = 60


class Lines(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.lines = []

    def _moveTo(self, point):
        self.lines.append([point])

    def _lineTo(self, point):
        self.lines[-1].append(point)

    def _qCurveToOne(self, control, end):
        start = self.lines[-1][-1]
        for i in range(1, STEPS + 1):
            t = i / STEPS
            self.lines[-1].append(tuple(a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t for a, b, c in zip(start, control, end)))

    def _closePath(self):
        self.lines[-1].append(self.lines[-1][0])


class Setter:
    def __init__(self, raw):
        self.font = TTFont(io.BytesIO(raw))
        self.glyphs = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.face = hb.Font(hb.Face(raw))
        self.edges = {}
        self.slant = np.tan(np.radians(-self.font['post'].italicAngle))
        self.sides = {}

    def set(self, text, features=None, language=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        if language:
            buffer.language = language
        hb.shape(self.face, buffer, features or {})
        return [(self.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buffer.glyph_infos, buffer.glyph_positions)]

    def edge(self, name):
        if name not in self.edges:
            pen = Lines(self.glyphs)
            self.glyphs[name].draw(pen)
            self.edges[name] = MultiLineString([line for line in pen.lines if len(line) > 1])
        return self.edges[name]

    def placed(self, text):
        run = self.set(text)
        if len(run) != 2:
            return None
        (left, advance, _, _), (right, _, dx, dy) = run
        return left, right, advance + dx, dy

    def gap(self, text):
        left, right, dx, dy = self.placed(text)
        return self.edge(left).distance(translate(self.edge(right), dx, dy))

    def overhang(self, text):
        left, right, dx, _ = self.placed(text)
        return self.edge(left).bounds[2] - self.edge(right).bounds[0] - dx

    def clearance(self, text, bottom=-300, top=-15):
        left, right, dx, dy = self.placed(text)
        band = box(-5000, bottom, 5000, top)
        return translate(self.edge(right), dx, dy).intersection(band).bounds[0] - self.edge(left).intersection(band).bounds[2]

    def under(self, text, bottom=-330, top=-12):
        left, right, dx, dy = self.placed(text)
        band = box(-5000, bottom, 5000, top)
        return self.edge(left).intersection(band).distance(translate(self.edge(right), dx, dy).intersection(band))

    def side(self, name):
        if name not in self.sides:
            low, high = np.full(len(LEVELS), np.nan), np.full(len(LEVELS), np.nan)
            for line in self.edge(name).geoms:
                spots = np.array(line.coords)
                for (x0, y0), (x1, y1) in zip(spots, spots[1:]):
                    hit = (LEVELS >= min(y0, y1)) & (LEVELS <= max(y0, y1)) if y0 != y1 else np.zeros(len(LEVELS), bool)
                    x = x0 + (LEVELS[hit] - y0) * (x1 - x0) / (y1 - y0) - LEVELS[hit] * self.slant if hit.any() else []
                    low[hit], high[hit] = np.fmin(low[hit], x), np.fmax(high[hit], x)
            self.sides[name] = low, high
        return self.sides[name]

    def white(self, text):
        left, right, dx, _ = self.placed(text)
        a, b = self.side(left)[1], self.side(right)[0] + dx
        a = np.fmax(a, np.nanmax(a) - 250)
        b = np.fmin(b, np.nanmin(b) + REACH)
        return float(np.mean(np.clip(b - a, -40, None)))


def scripts(font):
    table = font['GPOS'].table
    found = {}
    for record in table.ScriptList.ScriptRecord:
        found[record.ScriptTag] = sorted({
            lookup for i in record.Script.DefaultLangSys.FeatureIndex if table.FeatureList.FeatureRecord[i].FeatureTag == 'kern'
            for lookup in table.FeatureList.FeatureRecord[i].Feature.LookupListIndex})
    return found


def kerning(font, script):
    order = font.getGlyphOrder()
    index = font.getReverseGlyphMap()
    total = np.zeros((len(order), len(order)), np.int32)
    for lookup in scripts(font)[script]:
        values, taken = np.zeros_like(total), np.zeros(total.shape, bool)
        for table in font['GPOS'].table.LookupList.Lookup[lookup].SubTable:
            table = getattr(table, 'ExtSubTable', table)
            assert (table.LookupType, table.ValueFormat1, table.ValueFormat2) == (2, 4, 0)
            if table.Format == 1:
                for left, records in zip(table.Coverage.glyphs, table.PairSet):
                    for record in records.PairValueRecord:
                        spot = index[left], index[record.SecondGlyph]
                        if not taken[spot]:
                            taken[spot] = True
                            values[spot] = record.Value1.XAdvance if record.Value1 else 0
            else:
                second = np.array([table.ClassDef2.classDefs.get(g, 0) for g in order])
                for left in table.Coverage.glyphs:
                    row = index[left]
                    record = table.Class1Record[table.ClassDef1.classDefs.get(left, 0)].Class2Record
                    found = np.array([getattr(r.Value1, 'XAdvance', 0) or 0 for r in record])[second]
                    values[row] = np.where(taken[row], values[row], found)
                    taken[row] = True
        total += values
    return total


def signed_area(font, name):
    points, ends, _ = font['glyf'][name].getCoordinates(font['glyf'])
    total, start = 0, 0
    for end in ends:
        ring = points[start:end + 1]
        total += sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, list(ring[1:]) + [ring[0]])) / 2
        start = end + 1
    return total


def points(font, name):
    spots, _, flags = font['glyf'][name].getCoordinates(font['glyf'])
    return sorted((x, y, flag & 1) for (x, y), flag in zip(spots, flags))


def heights(raw, characters, size):
    face = freetype.Face(io.BytesIO(raw))
    face.set_pixel_sizes(0, size)
    tops = {}
    for character in characters:
        face.load_char(character, freetype.FT_LOAD_DEFAULT)
        tops[character] = max(y for _, y in face.glyph.outline.points) / 64
    return tops


def levels(raw, names, size):
    font = TTFont(io.BytesIO(raw), lazy=True)
    face = freetype.Face(io.BytesIO(raw))
    face.set_pixel_sizes(0, size)
    tops = {}
    for name in names:
        face.load_glyph(font.getGlyphID(name), freetype.FT_LOAD_DEFAULT)
        tops[name] = max(y for _, y in face.glyph.outline.points) / 64
    return tops


def distances(font, old, script, moved):
    order = old.getGlyphOrder()
    size = len(order)
    wide = [np.array([f['hmtx'][n][0] for n in order]) for f in (old, font)]
    blank = [i for i, n in enumerate(order) if not font['glyf'][n].numberOfContours]
    wide[1][blank] = wide[0][blank]
    step = np.array([moved.get(n, 0) for n in order])
    return kerning(font, script)[:size, :size] + wide[1][:, None] + step[None] - step[:, None] - kerning(old, script) - wide[0][:, None]
