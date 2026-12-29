import collections
from fontTools.cffLib import SubrsIndex
from fontTools.misc.psCharStrings import T2CharString, calcSubrBias
from fontTools.pens.t2CharStringPen import T2CharStringPen

MOVES = ('rmoveto', 'hmoveto', 'vmoveto')
ENDS = MOVES + ('endchar',)
CALL, GAIN = 4, 8


def put(font, name, advance, draw):
    top = font['CFF '].cff.topDictIndex[0]
    strings = top.CharStrings
    pen = T2CharStringPen(advance, None, roundTolerance=0)
    pen.round = lambda value: round(value * 65536) / 65536
    draw(pen)
    program = pen.getCharString(private=top.Private, globalSubrs=font['CFF '].cff.GlobalSubrs)
    if name in strings.charStrings:
        strings[name] = program
        return
    strings.charStringsIndex.append(program)
    strings.charStrings[name] = len(strings.charStringsIndex) - 1
    if name not in top.charset:
        top.charset.append(name)


def split(program):
    parts, line = [], []
    for token in program:
        if token in MOVES:
            cut = len(line)
            while cut and not isinstance(line[cut - 1], str):
                cut -= 1
            parts += [line[:cut], line[cut:] + [token]]
            line = []
        elif token == 'endchar':
            parts += [line, [token]]
            line = []
        else:
            line.append(token)
    return [tuple(p) for p in parts + [line] if p]


def weight(body):
    string = T2CharString(program=[*body, 'return'])
    string.compile()
    return len(string.bytecode)


def share(font):
    top = font['CFF '].cff.topDictIndex[0]
    strings, private = top.CharStrings, top.Private
    table = {}
    for name in font.getGlyphOrder():
        strings[name].decompile()
        table[name] = split(strings[name].program)
    seen = collections.Counter(p for parts in table.values() for p in parts if p[-1] not in ENDS)
    bodies = sorted((b for b, count in seen.items() if (weight(b) - CALL) * (count - 1) > GAIN), key=lambda b: -seen[b])
    if not bodies:
        return 0
    bias = calcSubrBias(bodies)
    index = {body: i - bias for i, body in enumerate(bodies)}
    private.Subrs = SubrsIndex(file=None)
    for body in bodies:
        private.Subrs.append(T2CharString(program=[*body, 'return'], private=private, globalSubrs=font['CFF '].cff.GlobalSubrs))
    for name, parts in table.items():
        strings[name].program = [t for p in parts for t in ((index[p], 'callsubr') if p in index else p)]
        strings[name].bytecode = None
    return len(bodies)
