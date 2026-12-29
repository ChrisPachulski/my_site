# The street's four houses, by the piazza's makers: the domus with its burrow door, two tenements, the guard house by the gate.
#
# polish/walls.py makes a front's stone, doors, windows, shutters, drains and climbers for the houses it knows by name, and polish/fronts.py the
# awnings, lanterns, shrines and shops. install() makes these four known to both, and gives each its colours, its sills and its trades; what a
# street needs that a square does not (a raised footway, three storeys by day, a round door after hours, signs of its own) is made here.
import contextlib
import math

import bpy  # noqa: F401
import numpy as np

import buildings
import detail
import flora
import layout
import parts
import props
import sculpt
import tkit
from polish import fronts, walls
from polish.south import whole
from polish.fronts import circle, leaf_relief, lay, proto, rim, shield, sized, torus
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

kit = tkit.kit
FOOT = 0.14                                                          # the footways, over the open ground
STREET = buildings.STREET
STONE, IRON = 'stone-travertine', 'stone-iron'
GONE = ('detail-domus', 'detail-insula-w', 'detail-insula-e', 'detail-house-se', 'detail-household')
KNOWN = fronts.TRADE                                                 # its trades by (house, bay)
was = {}

# What is on each sill by day, a storey at a time from the first, left to right.
SILL = {
    'domus': (('pots', None, 'blanket', 'cage', None), (None, 'blanket', None, 'jug', None)),
    'insula-w': ((None, 'blanket', 'pots', None), (None, 'cage', None, None)),
    'insula-e': (('jug', None, 'herbs', None), ('blanket', None, None, 'pots')),
    'house-se': (('pots', 'blanket'),),
}
COLOURS = {
    'domus': ('stone-shutter-green', 'stone-wood-worn', 'stone-shutter-ochre', 'stone-wood-grey', 'stone-shutter-green'),
    'insula-w': ('stone-shutter-blue', 'stone-wood-grey', 'stone-shutter-red', 'stone-shutter-blue'),
    'insula-e': ('stone-shutter-red', 'stone-wood-grey', 'stone-wood-worn', 'stone-shutter-green'),
    'house-se': ('stone-wood-grey', 'stone-shutter-blue'),
}
TRADES = {('domus', 0): 'loaves', ('domus', 4): 'cards', ('insula-w', 0): 'cloth', ('insula-w', 1): 'oil', ('insula-w', 3): 'jars',
          ('insula-e', 1): 'fruit', ('insula-e', 2): 'cheese', ('insula-e', 3): 'herbs'}
AWNING = {('domus', 0): ('striped', 'stone-cloth-violet'), ('insula-w', 1): ('cream', 'stone-cloth-cream'),
          ('insula-e', 1): ('fringe', 'stone-cloth-violet'), ('insula-e', 2): ('patched', 'stone-cloth-green'), ('insula-e', 3): ('bordered', 'stone-cloth-violet')}
SIGN = {('domus', 13.55): 'cards', ('domus', 3.62): 'loaf', ('insula-w', 1.88): 'shears', ('insula-w', 5.70): 'amphora', ('insula-w', 11.30): 'jug',
        ('insula-e', 3.86): 'apple', ('insula-e', 10.86): 'page', ('insula-e', 14.05): 'mortar'}      # by the house and how far along its front


# -- the kit's makers, told of the street

@contextlib.contextmanager
def thrift(name, away=True):
    """buildings.thrift(), which keeps its own list of the street's houses. Within a roof the list stands; elsewhere the piazza's makers do the work, and
    they save by laying."""
    if name not in STREET:
        with was['thrift'](name, away):
            yield
        return
    buildings.STREET = STREET
    held = was['thrift'](name, away)
    held.__enter__()
    buildings.STREET = STREET if not away else ()
    try:
        yield
    finally:
        buildings.STREET = STREET
        held.__exit__(None, None, None)
        buildings.STREET = ()


def outside(name, *a, **k):
    buildings.STREET = STREET
    try:
        return was['outside'](name, *a, **k)
    finally:
        buildings.STREET = ()


def window_roman(m, M, o, thick=0.4, layer='day', shutters=True, seed=0):
    if m.name in STREET:
        name, _, floor, _ = seed
        walls.SILLS[name] = SILL[name][min(floor, len(SILL[name]) - 1)]
        c = COLOURS[name]
        walls.PAINT[name] = c if not floor else c[1:] + c[:1]
    return was['window_roman'](m, M, o, thick, layer, shutters, seed)


def awning(m, M, u, w, y, out=2.2, drop=0.75, layer='day', mat='stone-cloth-violet', poles=True, seed=0, scallop=True):
    kind, cloth = AWNING.get(tuple(seed), (None, mat))
    return was['awning'](m, M, u, w, y, out, drop, layer, cloth, poles, seed, scallop)


ARCHES = {}


def arch_dress(m, M, o, **k):
    if m.name not in STREET:
        return was['arch_dress'](m, M, o, **k)
    if m.name == 'domus' and abs(o['w'] - 2.0) < 1e-6:                    # after hours the round door has a ring of its own
        k['layer'] = 'day'
    key = (round(o['w'], 2), round(o['y1'], 2))
    if key not in ARCHES:                                                # one arch, set round every opening of its size
        ARCHES[key] = tkit.Model('arch')
        was['arch_dress'](ARCHES[key], np.eye(4), dict(o, u=0.0), **dict(k, layer='shell'))
    for (_, mat), shapes in ARCHES[key].parts.items():
        for g in shapes:
            lay(m, mat, g, [np.array(M) @ shift(o['u'], 0, 0)], k.get('layer', 'shell'))


def plinth(m, *a, **k):
    """The round door is stepped over as an arch is."""
    if m.name != 'domus':
        return was['plinth'](m, *a, **k)
    row = layout.HOUSES['domus']
    layout.HOUSES['domus'] = (*row[:5], [dict(b, kind='arch', w=2.0) if b['kind'] == 'round' else b for b in row[5]], row[6])
    try:
        return was['plinth'](m, *a, **k)
    finally:
        layout.HOUSES['domus'] = row


def mended(m, w, d, bays):
    """walls.mended() for a front that stands on a footway: what gathers at the kerb's foot lies on the slabs."""
    if m.name not in STREET:
        return was['mended'](m, w, d, bays)
    hz, r, F = d / 2, tkit.rng(('mended', m.name)), buildings.faces(w, d)[0][1]
    for g in m.parts.get(('shell', 'stone-paving-inset'), []):
        g.V[g.V[:, 2] > hz + 0.05, 2] = hz + 0.03
    cut = m.parts[('shell', 'stone-plaster')]
    m.parts[('shell', 'stone-plaster')] = [p for g in cut for p in (walls.cut_level(g, 1.02 if m.name == 'domus' else 1.3) if not isinstance(g, tkit.Scattered) and g.V[:, 2].min() > hz - 0.6 and g.V[:, 1].min() < 0.4 else [g])]
    u, tufts = 0.4, []
    while u < w - 0.6:
        i = min(len(bays) - 1, int(u / (w / len(bays))))
        if not (bays[i]['kind'] in ('door', 'round') and abs(u - w / len(bays) * (i + 0.5)) < 1.7):
            drift = walls.drift(int(r.random() * 2)), F @ place(u, FOOT, 0.098, 0, (0.6 + 0.6 * r.random(), 0.55 + 0.4 * r.random(), 0.55))
            green = [F @ place(u + 1.0 * (r.random() - 0.5), FOOT - 0.004, 0.125 + 0.03 * r.random(), 360 * r.random(), 0.07 + 0.10 * r.random() ** 2) for _ in range(2)]
            if not (m.name == 'insula-e' and abs(u - w / len(bays) * 2.5) < 2.0):      # the copy house's is walked in by, and nothing gathers there
                walls.keep(m, 'shell', 'stone-earth', *drift)
                tufts += green
        u += 1.4 + 1.3 * r.random()
    m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))


def shop_counter(m, M, o, layer='shell', seed=0):
    """fronts.shop_counter() in an arch narrower than the piazza's: the same room, drawn in."""
    if m.name not in STREET:
        return was['shop_counter'](m, M, o, layer, seed)
    if tuple(seed[:2]) == ('insula-e', 2):                                # the copy house: its inside is a room one walks into (interiors/tenement.py)
        return None
    k = o['w'] / 2.85
    at = np.array(M) @ shift(o['u'], 0, 0) @ sized(k, 1.0, 1.0)
    if KNOWN.get((seed[0], seed[1])) == 'cards':
        return cards_shop(m, at, layer, seed)
    return was['shop_counter'](m, at, dict(o, u=0.0, w=2.85), layer, seed)


def shops(m, name):
    """What hangs in the arches; the card seller has lengths of painted cloth on his rail."""
    if name != 'domus':
        return was['shops'](m, name)
    fronts.TRADE[('domus', 4)] = 'cloth'
    try:
        return was['shops'](m, name)
    finally:
        fronts.TRADE[('domus', 4)] = 'cards'


# -- the card seller's shop

def rounded(wide, tall, q=0.005):
    """A card's outline, its corners cut twice."""
    return [(sx * (wide / 2 - q * a), sz * (tall / 2 - q * b)) for sx, sz, ab in ((1, 1, ((0, 1), (0.3, 0.3), (1, 0))), (-1, 1, ((1, 0), (0.3, 0.3), (0, 1))), (-1, -1, ((0, 1), (0.3, 0.3), (1, 0))), (1, -1, ((1, 0), (0.3, 0.3), (0, 1)))) for a, b in ab]


def flat(*shapes):
    """What is printed: outlines in x, z a hair over the card, [(y, [(x, z)...])], facing up."""
    V, C = [], []
    for y, o in shapes:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))
        V += [(x, y, z) for x, z in (o if area < 0 else o[::-1])]
        C.append(len(o))
    return tkit.Geo(np.array(V, dtype=float), np.arange(len(V)), np.array(C))


def slip():
    """A card: a hair thick, lying flat about its middle. Nobody sees its underside."""
    return detail.seen(geo(prism(rounded(0.063, 0.088), 0.0, 0.0022, 'y')), lambda P: P[:, :, 1].max(axis=1) > 0.0010)


HUES = ('stone-paint-red', 'stone-paint-blue', 'stone-paint-green', 'stone-cloth-violet', 'stone-glaze-honey', 'stone-glaze-blue', 'stone-paint-black', 'stone-petal-gold')
box_ = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]       # noqa: E731


def card(m, G, hue, seed=0, layer='shell'):
    """One painted card in G's plane, facing its +y: a pale border, a coloured frame, a picture of three parts and a line of gold. Every card is these same few
    pieces, so a hundred of them cost a visitor their places alone."""
    k = tkit.h(('card', seed))
    lay(m, 'stone-paper', proto('card', slip), [G], layer)
    lay(m, hue, proto('card-frame', lambda: flat((0.0026, rounded(0.053, 0.078, 0.004)))), [G], layer)
    sky, land, thing = (('stone-glaze-blue', 'stone-leaf-box', 'stone-petal-gold'), ('stone-petal-gold', 'stone-paint-red', 'stone-paint-black'), ('stone-petal-violet', 'stone-paint-blue', 'stone-petal-white'), ('stone-paint-cream', 'stone-paint-green', 'stone-petal-red'), ('stone-paint-black', 'stone-petal-violet', 'stone-gold'))[k % 5]
    lay(m, sky, proto('card-sky', lambda: flat((0.0030, box_(-0.0205, 0.0205, -0.0270, 0.0060)))), [G], layer)
    lay(m, land, proto('card-land', lambda: flat((0.0034, [(-0.0205, 0.0060), (0.0205, 0.0060), (0.0205, -0.0060), (0.0100, -0.0100), (0.0010, -0.0050), (-0.0080, -0.0130), (-0.0205, -0.0080)]))), [G @ (rot('y', 0) if k // 5 % 2 else shift(0, 0, 0))], layer)
    if k % 3:
        lay(m, thing, proto('card-sun', lambda: flat((0.0038, [(0.0062 * math.sin(TAU * j / 9), 0.0062 * math.cos(TAU * j / 9)) for j in range(9)]))), [G @ shift(0.009 * (-1) ** (k // 7), 0, -0.0170)], layer)
    else:
        lay(m, thing, proto('card-tower', lambda: flat((0.0038, [(-0.006, 0.002), (0.006, 0.002), (0.005, -0.014), (0.009, -0.016), (0.0, -0.026), (-0.009, -0.016), (-0.005, -0.014)]))), [G], layer)
    lay(m, 'stone-paper', proto('card-text', lambda: flat(*[(0.0030, box_(-0.0195, x, z, z + 0.0032)) for x, z in ((0.0195, 0.0110), (0.0150, 0.0170), (0.0185, 0.0230), (0.0050, 0.0290))])), [G], layer)


def carton(m, G, hue, layer='shell'):
    """A long box of cards on their edges, one standing up out of the rest as a mark. x along it."""
    lay(m, 'stone-wood-worn', proto('carton', lambda: join(block(-0.17, 0.17, 0, 0.012, -0.041, 0.041, bevel=0), *[block(-0.17, 0.17, 0.0, 0.062, s * 0.038 - 0.004, s * 0.038 + 0.004, bevel=0.002) for s in (-1, 1)], *[block(s * 0.168 - 0.005, s * 0.168 + 0.005, 0, 0.070, -0.041, 0.041, bevel=0.002) for s in (-1, 1)])), [G], layer)
    lay(m, 'stone-paper', proto('deck', lambda: join(*[move(turn(block(-0.0035, 0.0035, 0, 0.086, -0.031, 0.031, bevel=0), 'z', -8 - 5 * math.sin(3.1 * k)), -0.148 + 0.0148 * k, 0.012, 0) for k in range(21) if k not in (6, 13)])), [G], layer)
    lay(m, hue, proto('marks', lambda: join(*[move(turn(block(-0.002, 0.002, 0, 0.104, -0.031, 0.031, bevel=0), 'z', -4), x, 0.012, 0) for x in (-0.060, 0.045)])), [G], layer)


def cards_shop(m, M, layer, seed):
    """Where the painted cards are bought and sold: cartons of them on three shelves, the good ones framed on the wall, a counter with a glazed case let into it."""
    fronts.TRADE[tuple(seed)[:2]] = 'cloth'                                # (its lamp, stool and cloak)
    S = fronts.Shop(m, M, {'u': 0.0, 'w': 2.85}, layer, seed)
    fronts.TRADE[tuple(seed)[:2]] = 'cards'
    r, top = S.r, 0.985
    S.back()
    S.bar(0.05, 1.94, -0.76, -0.26, face='gem')
    end = 1.99
    for y in (1.36, 1.72, 2.08):
        S.shelf(-0.26, end, y)
        x = -0.20
        while x < end - 0.36:
            if r.random() < 0.86:
                T = S.M @ place(round(x + 0.18, 2), y, -2.42 + 0.02 * r.random(), 3 * (r.random() - 0.5))
                carton(m, T, r.choice(HUES), layer)
                if r.random() < 0.5:
                    carton(m, T @ place(0.01, 0.118, 0, 4), r.choice(HUES), layer)
            x += 0.365
    # on the counter: a case under glass with the dear ones on a cloth, an album open, a carton being gone through, a scale to weigh gold
    C = S.M @ shift(0.62, top, -0.50)
    lay(m, 'stone-wood-red', proto('case', lambda: join(*[block(s * 0.36 - 0.014, s * 0.36 + 0.014, 0, 0.11, -0.19, 0.19, bevel=0.004) for s in (-1, 1)], *[block(-0.36, 0.36, 0, 0.11, s * 0.19 - 0.014, s * 0.19 + 0.014, bevel=0.004) for s in (-1, 1)], block(-0.013, 0.013, 0.098, 0.112, -0.19, 0.19, bevel=0.003))), [C], layer)
    S.add('stone-cloth-violet', block(0.27, 0.97, top, top + 0.030, -0.68, -0.32, bevel=0))
    for k in range(10):
        card(m, C @ place(-0.28 + 0.14 * (k % 5), 0.034, -0.085 + 0.155 * (k // 5), 6 * (r.random() - 0.5), 1.45), HUES[(3 * k) % 8], ('case', k), layer)
    S.add('stone-glass', block(0.28, 0.96, top + 0.104, top + 0.107, -0.67, -0.33, bevel=0))
    B = S.M @ place(1.36, top, -0.50, 12)
    lay(m, 'stone-leather', proto('album', lambda: block(-0.235, 0.235, 0, 0.010, -0.165, 0.165, bevel=0.003)), [B], layer)
    lay(m, 'stone-paper', proto('album-leaves', lambda: join(*[loft([[(s * q, 0.010 + h, z) for q, h in ((0.0, 0.004), (0.05, 0.020), (0.13, 0.017), (0.222, 0.006), (0.222, 0.0), (0.0, 0.0))] for z in (-0.155, 0.155)]) for s in (-1, 1)])), [B], layer)
    for k in range(8):
        card(m, B @ place((0.075 + 0.075 * (k % 2)) * (1 if k > 3 else -1), 0.030 - 0.004 * (k % 2), -0.075 + 0.145 * (k // 2 % 2), 0, 1.05), HUES[(5 * k + 2) % 8], ('album', k), layer)
    carton(m, S.M @ place(1.76, top, -0.50, 84), 'stone-paint-red', layer)
    S.set('lamp', 0.16, top, -0.46, 20, 1.05)
    # framed, on the wall behind the shelves' end and on the pier inside
    for k, (x, y) in enumerate(((2.28, 1.62), (2.28, 1.22))):
        W = S.M @ shift(x, y, -2.585) @ rot('x', 90)
        lay(m, 'stone-gold', proto('frame', lambda: turn(rim([(-0.12, -0.16), (0.12, -0.16), (0.12, 0.16), (-0.12, 0.16)], 0.022, 0.030), 'x', -90)), [W], layer)
        card(m, W @ sized(3.2, 1.0, 3.2), HUES[k + 3], ('framed', k), layer)
    S.done()


# -- the burrow's door

def bowed(x, r, y):
    """How high a board of a round leaf stands at x."""
    return y + math.sqrt(max(0.0, r * r - x * x))


def day_leaf(s):
    """One of the pair by day, boarded, cut to the arch, ledged, nailed and hung on straps, a ring on it: the one whose jamb is on the side s (1: to the right as one
    faces the house)."""
    m, R, spring, y0, lap = tkit.Model('leaf'), 0.985, 1.1, FOOT + 0.040, -0.030 if s > 0 else 0.032
    boards, n = [], 5
    for k in range(n):
        a, b = s * (0.012 + (R - 0.018) * k / n), s * (0.012 + (R - 0.018) * (k + 1) / n - 0.006)
        a, b = min(a, b), max(a, b)
        top = [(b + (a - b) * j / 4, bowed(b + (a - b) * j / 4, R, spring)) for j in range(5)]
        boards.append(prism([(a, y0 + 0.004 * k), (b, y0 + 0.004 * k), *top], -0.036 + 0.003 * (k % 2), 0.024 + 0.004 * ((k + 1) % 3), 'z', 0.006))
    m.add('stone-timber-dark', prism([(s * lap, y0 + 0.02), (s * 1.008, y0 + 0.02), *[(s * x, bowed(max(x, 0.0), 1.008, spring)) for x in (1.008, 0.80, 0.60, 0.40, 0.20, lap)]][::s], -0.050, -0.036, 'z'))      # behind the joints, over the other's edge and a little into the stone: no light comes through
    for y in (0.60, 1.38):
        boards.append(walls.bar([(0.024, y - 0.075), (0.052, y - 0.066), (0.058, y - 0.050), (0.058, y + 0.050), (0.052, y + 0.066), (0.024, y + 0.075)], [s * q for q in (0.03, 0.05, 0.45, 0.92, 0.945)][::s], 'x', 0.003, 3 + s))
    m.add('stone-wood-red', join(*boards))
    hang = shift(s * 0.965, 0, 0) @ np.diag([-s, 1.0, 1.0, 1.0])
    lay(m, IRON, walls.strap(0.80), [hang @ shift(0, y, 0.060) for y in (0.60, 1.38)])
    lay(m, IRON, walls.nail(), [place(s * (0.12 + 0.24 * k), y + 0.03 * (-1) ** k, 0.057) for y in (0.60, 1.38) for k in range(4)])
    K = shift(s * 0.15, 1.02, 0.030)
    lay(m, 'stone-bronze', walls.turned_plate(), [K])
    lay(m, 'stone-bronze', walls.hoop(0.066, 0.0085), [K @ shift(0, -0.040, 0.045) @ rot('x', 10)])
    return m


def round_leaf(r=1.02, y=1.1):
    """After hours one round green leaf, boarded, banded with iron, hung on two scrolled straps, a brass knob in its middle and a little round window over it with a
    light behind."""
    m, out = tkit.Model('leaf'), {}
    G, layer = shift(0, y, 0), 'shell'

    def add(mat, *shapes):
        out.setdefault(mat, []).extend(shapes)
    R, boards = r - 0.045, []
    edge = [-R + 2 * R * k / 9 for k in range(10)]
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        a, b = a + 0.003, b - 0.003
        up = [(b + (a - b) * j / 5, bowed(b + (a - b) * j / 5, R, 0)) for j in range(6)]
        hole = k == 4
        body = up + [(x, -v) for x, v in reversed(up)]
        if hole:                                                        # the middle board stops for the window
            body = [(b, 0.33), (a, 0.33), *[(x, -v) for x, v in reversed(up)]]
            add('stone-paint-green', prism([*up, (a, 0.67), (b, 0.67)], -0.05, 0.030, 'z', 0.0))
        add('stone-paint-green', prism(body, -0.05, 0.030 + 0.003 * (k % 3), 'z', 0.0))
    add('stone-paint-green', turn(lathe([(R - 0.085, 0.028), (R - 0.078, 0.052), (R - 0.02, 0.058), (R - 0.004, 0.046), (R - 0.004, 0.0)], 36), 'x', 90))      # a rim round it
    add('stone-timber-dark', turn(lathe([(R - 0.03, -0.050), (r - 0.012, -0.050), (r - 0.012, -0.036), (R - 0.03, -0.036)], 28), 'x', 90))      # the stop it shuts on: no light comes round it
    add(IRON, turn(lathe([(R - 0.063, 0.054), (R - 0.060, 0.063), (R - 0.040, 0.063), (R - 0.037, 0.054)], 40), 'x', 90))
    # the window: a brass ring, four lights
    W = lambda bm: move(bm, 0, 0.50, 0)
    add('stone-bronze', W(turn(lathe([(0.150, 0.020), (0.150, 0.062), (0.166, 0.072), (0.196, 0.062), (0.202, 0.030)], 28), 'x', 90)))
    add('stone-bronze', W(block(-0.150, 0.150, -0.008, 0.008, 0.036, 0.054, bevel=0.003)), W(block(-0.008, 0.008, -0.150, 0.150, 0.036, 0.054, bevel=0.003)))
    add('lit-window', W(turn(cylinder(0.152, 0.008, (0, 0.030, 0), 24, 0), 'x', 90)))
    add('stone-dark', W(block(-0.155, 0.155, -0.18, 0.18, -0.05, 0.012, bevel=0)))
    # the knob on its rose, a letter flap under it, a knocker of a mouse's ring
    add('stone-gold', turn(lathe([(0, 0.215), (0.045, 0.206), (0.074, 0.176), (0.078, 0.150), (0.062, 0.122), (0.030, 0.104), (0.024, 0.074), (0.050, 0.062), (0.104, 0.052), (0.112, 0.040), (0.112, 0.030)], 18), 'x', 90))
    add('stone-gold', *[kit.boss(0.0085, 0.008, (0.092 * math.sin(TAU * k / 8), 0.092 * math.cos(TAU * k / 8), 0.050), 'z', 6) for k in range(8)])
    add('stone-bronze', block(-0.125, 0.125, -0.315, -0.235, 0.030, 0.044, bevel=0.005), block(-0.098, 0.098, -0.300, -0.250, 0.044, 0.052, bevel=0.004), tube([(-0.09, -0.247, 0.054), (0.09, -0.247, 0.054)], 0.007, 8))
    for mat, shapes in out.items():
        m.add(mat, geo(join(*shapes)).xf(G), layer)
    lay(m, IRON, walls.strap(1.02, 0.012), [G @ shift(-0.90, v, 0.044) for v in (0.34, -0.34)], layer)
    lay(m, IRON, walls.nail(0.018, 0.015, 6), [G @ shift(-0.90 + x, v, 0.056) for v in (0.34, -0.34) for x in (0.07, 0.20, 0.34, 0.60)] + [G @ shift((R - 0.050) * math.sin(TAU * k / 12), (R - 0.050) * math.cos(TAU * k / 12), 0.062) for k in range(12)], layer)
    return m


def round_frame(r=1.02, y=1.1):
    """What the round leaf shuts in: a ring of cut stones, as deep as the wall, and two stones that fill the corners under it."""
    m, G, out = tkit.Model('frame'), shift(0, y, 0), []
    n = 17
    for k in range(n):                                                  # the ring: a stone at the head stands a little proud
        a, half = TAU * k / n, math.pi / n - 0.006
        o, z = 0.27 + (0.055 if k == 0 else 0.018 * math.sin(5.1 * k)), 0.10 + (0.03 if k == 0 else 0.008 * math.sin(3.3 * k))
        ring = [(q * math.sin(a + e), q * math.cos(a + e)) for q, es in ((r - 0.02, (-half, 0, half)), (r + o, (half, half / 2, 0, -half / 2, -half))) for e in es]
        out.append(prism(ring, -0.10, z, 'z', 0.012))
    out.append(turn(lathe([(r - 0.03, -0.50), (r + 0.02, -0.50), (r + 0.02, 0.028), (r - 0.012, 0.040), (r - 0.03, 0.028)], 48), 'x', 90))
    m.add(STONE, geo(join(*out)).xf(G))
    for s in (-1, 1):
        under = [(s * r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0.30, 1.05, 8)]
        m.add(STONE, geo(prism([*under, (s * 1.004, under[-1][1]), (s * 1.004, -y - 0.05), (under[0][0], -y - 0.05)][::-s], -0.50, 0.012, 'z')).xf(G))
    return m


def domus_door():
    """The domus's way in, for interiors/hollow.py: its day pair, its round leaf after hours and that one's frame, set back in the wall."""
    F, w, bays = detail.front_of('domus')
    M = F @ shift(w / 2, 0, 0)
    hung = [(k, 'day', day_leaf(s), M @ shift(0, 0, -0.392)) for k, s in ((0, 1), (1, -1))]                      # as one faces it the lower z is to the right
    hung += [(1, 'night', round_leaf(), M @ shift(0, 0, -0.386)), (None, 'night', round_frame(), M @ shift(0, 0, 0.02))]
    return [(k, layer, mat, g if not isinstance(g, tkit.Scattered) else tkit.merge([g.proto.xf(T) for T in g.mats]), at) for k, layer, one, at in hung for (_, mat), shapes in one.parts.items() for g in shapes]


def round_door(m, M, u, layer='night', r=1.02, y=1.1):
    """What lies before the round door: a mat worn in the middle, and an iron to scrape a boot on. The door itself is hung by interiors/hollow.py (domus_door())."""
    P = M @ shift(u, 0, 0)
    strands = [move(turn(tube([(-0.50, 0, 0), (-0.2, 0.006 * math.sin(k), 0), (0.2, 0.004 * math.cos(2 * k), 0), (0.50, 0, 0)], 0.019, 6), 'y', 0.6 * math.sin(4 * k)), 0.006 * math.sin(9 * k), FOOT + 0.013, 0.36 + 0.034 * k) for k in range(15)]
    m.add('stone-straw', geo(join(*strands)).xf(P), layer)
    m.add('stone-paint-red', geo(join(*[block(x - 0.018, x + 0.018, FOOT + 0.010, FOOT + 0.0345, 0.34, 0.86, bevel=0.005) for x in (-0.43, 0.43)])).xf(P), layer)
    m.add(IRON, geo(join(*[tube([(1.40, FOOT, 0.30 + s * 0.12), (1.40, FOOT + 0.17, 0.30 + s * 0.12), (1.40, FOOT + 0.21, 0.30 + s * 0.15)], 0.010, 7) for s in (-1, 1)], block(1.395, 1.405, FOOT + 0.10, FOOT + 0.145, 0.18, 0.42, bevel=0.002))).xf(P), layer)


def ring_pull():
    """What a street's door is pulled by where the bakery has a lion: a turned boss, and a ring hung from it."""
    boss = turn(lathe([(0.47, 0.0), (0.47, 0.07), (0.41, 0.12), (0.35, 0.07), (0.23, 0.10), (0.17, 0.27), (0.10, 0.34), (0, 0.36)], 22), 'x', 90)
    ring = tube([(0.33 * math.sin(a), -0.33 + 0.33 * math.cos(a), 0.30 + 0.06 * math.cos(a)) for a in np.linspace(0, TAU, 19)], 0.044, 7)
    return whole(geo(join(boss, ring)).xf(sized(0.68, 0.68, 0.68)))


DOORS = {}


def door(m, M, u, w, h, *a, **k):
    """walls.door(), made once and hung three times."""
    if m.name == 'leaf':                                                  # the domus's: hung by interiors/hollow.py (domus_door())
        return None
    if m.name == 'house-se':                                              # what stays of it is gate_house_frame()'s, and its leaves are hung by interiors/hollow.py
        return None
    if m.name == 'insula-w' and h == 2.7:                                 # the same, of the west tenement's (bell_hall_frame())
        return None
    if m.name not in STREET:
        return was['door'](m, M, u, w, h, *a, **k)
    if (w, h) not in DOORS:
        one, lion = tkit.Model('insula-e'), detail.lion
        detail.lion = lambda: proto('ring-pull', ring_pull)
        try:
            was['door'](one, np.eye(4), 0.0, w, h, *a, **k)
            walls.lay(one)
        finally:
            detail.lion = lion
        DOORS[(w, h)] = one
    for (layer, mat), shapes in DOORS[(w, h)].parts.items():
        for g in shapes:
            many = isinstance(g, tkit.Scattered)
            lay(m, mat, g.proto if many else g, [np.array(M) @ shift(u, 0, 0) @ T for T in (g.mats if many else [np.eye(4)])], layer)


def dark_room(m, M, o, depth=2.4, **k):
    """parts.dark_room(). Behind the toll's arch it is narrower on one side: there is a room to walk into there (interiors/gatehouse.py), and its lid and joists hung in that."""
    if m.name != 'house-se' or 'bay' not in o:
        return was['dark_room'](m, M, o, depth=depth, **k)
    less = 0.245
    was['dark_room'](m, M, dict(o, u=o['u'] + less / 2, w=o['w'] - less, rise=o['w'] / 2), depth=depth, **k)
    m.add('stone-paving-inset', geo(block(o['u'] - o['w'] / 2, o['u'] - o['w'] / 2 + less, -0.05, 0.03, -depth, 0.12, bevel=0.01)).xf(M), 'shell')


def gate_house_parted():
    """The street's door as what swings and what stays: [(k, material, Geo, whole)], k 0 or 1 for the leaf to the left or the right as one faces it, None for the
    rest. whole: a shape none of which swings, laid here as it is laid at the street's other doors."""
    from interiors.hollow import apart
    if (1.5, 2.7) not in DOORS:
        door(tkit.Model('insula-e'), np.eye(4), 0.0, 1.5, 2.7)
    out = []
    for (_, mat), shapes in DOORS[(1.5, 2.7)].parts.items():
        for g in shapes:
            solids = [(None, solid) for solid in ([g.proto.xf(T) for T in g.mats] if isinstance(g, tkit.Scattered) else apart(g)) if len(solid.C)]
            for i, (_, solid) in enumerate(solids):
                lo, hi = solid.V.min(axis=0), solid.V.max(axis=0)
                if mat != STONE and max(-lo[0], hi[0]) < 0.78 and lo[1] > 0.402 and hi[1] < 2.72 and lo[2] > -0.3:
                    solids[i] = (int(lo[0] + hi[0] > 0), solid)
            if all(k is None for k, _ in solids):
                if not (mat == 'stone-dark' and g.V[:, 2].max() < -0.4):  # the dark behind it goes: there is a room now
                    out.append((None, mat, g, True))
                continue
            out += [(k, mat, solid, False) for k, solid in solids]
    return out


def gate_house_at():
    F, w, bays = detail.front_of('house-se')
    return F @ shift(w / len(bays) / 2, 0, 0)


def gate_house_frame():
    """The stone round the gate house's door, its step and broom."""
    m, M, by = tkit.Model('gatehouse'), gate_house_at(), {}
    for k, mat, g, all_ in gate_house_parted():
        if all_:
            lay(m, mat, g.proto if isinstance(g, tkit.Scattered) else g, [M @ T for T in (g.mats if isinstance(g, tkit.Scattered) else [np.eye(4)])])
        elif k is None:
            by.setdefault(mat, []).append(g)
    for mat, shapes in by.items():
        m.add(mat, tkit.merge(shapes).xf(M))
    return m


def gate_house_door():
    """The gate house's way in, for interiors/hollow.py: the two leaves the street's door has, set back in the wall so that they swing clear of its jambs."""
    M, by, pulls = gate_house_at() @ shift(0, 0, -0.27), {}, {}
    for k, mat, g, _ in gate_house_parted():
        if k is None:
            continue
        lo, hi = g.V.min(axis=0), g.V.max(axis=0)
        if mat == IRON and max(hi[0] - lo[0], hi[1] - lo[1]) < 0.055:     # a nail: a dome of five sides, for leaves have a limit of their own
            r, up, at = (hi[0] - lo[0]) / 2, hi[2] - lo[2], ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
            g = geo(turn(lathe([(r, 0), (r * 0.70, up * 0.75), (0, up)], 5), 'x', 90)).xf(shift(*at))
        elif mat == IRON and hi[0] - lo[0] < 0.045 and 0.10 < hi[1] - lo[1] < 0.14:      # a hinge's pin
            g = geo(tkit.cylinder(0.0165, hi[1] - lo[1], ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2), 8))
        elif mat == 'stone-bronze':                                       # the pull is made again below, round in fewer faces than thinning leaves it, and so is the knocker by the meeting of the leaves
            if max(-lo[0], hi[0]) > 0.20:
                pulls.setdefault(k, []).append(g)
            continue
        by.setdefault((k, mat), []).append(g)
    by[(0, 'stone-bronze')] = [geo(walls.knocker(plain=True)).xf(walls.KNOCK)]
    for k, shapes in pulls.items():
        V = np.concatenate([g.V for g in shapes])
        x, y, z = (V[:, 0].min() + V[:, 0].max()) / 2, V[:, 1].max(), V[:, 2].min()
        r = 0.43 * (V[:, 0].max() - V[:, 0].min())
        boss = turn(lathe([(r, 0.0), (r * 0.95, 0.017), (r * 0.62, 0.016), (r * 0.30, 0.050), (0, 0.062)], 28), 'x', 90)
        ring = tube([(0.70 * r * math.sin(a), -0.62 * r + 0.70 * r * math.cos(a), 0.062 + 0.010 * math.cos(a)) for a in np.linspace(0, TAU, 21)], 0.0095, 5)
        by.setdefault((k, 'stone-bronze'), []).append(geo(join(boss, ring)).xf(shift(x, y - r, z)))
    for k in (0, 1):                                                      # a strip behind each joint of the planks: with no dark behind the door any more, the day shows through
        planks = sorted([(*g.V.min(axis=0), *g.V.max(axis=0)) for g in by[(k, 'stone-timber')] if np.ptp(g.V[:, 1]) > 1.5 and np.ptp(g.V[:, 0]) > 0.10])
        for a, b in zip(planks, planks[1:]):
            x, back = (a[3] + b[0]) / 2, min(a[2], b[2])
            by[(k, 'stone-timber')].append(geo(block(x - 0.030, x + 0.030, max(a[1], b[1]) + 0.004, min(a[4], b[4]) - 0.004, back - 0.014, back + 0.002, bevel=0)))
    return [(k, 'shell', mat, tkit.merge(shapes), M) for (k, mat), shapes in by.items()]


def bell_hall_at():
    """From the gate house's door to the west tenement's, which is the same door in its third bay."""
    F, w, bays = detail.front_of('insula-w')
    return F @ shift(w / len(bays) * 2.5, 0, 0) @ np.linalg.inv(gate_house_at())


def bell_hall_frame():
    m = gate_house_frame()
    m.name = 'bellhall'                                                   # as its room is called: hollow.py hangs the sill with it
    return m


def bell_hall_door():
    """The west tenement's way in, for interiors/hollow.py: the street's two leaves."""
    return [(k, layer, mat, g, bell_hall_at() @ M) for k, layer, mat, g, M in gate_house_door()]


# -- signs

def sign(kind):
    """A trade's board on the piazza's wrought arm: the shape says what is sold."""
    if kind in ('amphora', 'loaf'):
        return fronts.hanging_sign(kind)
    if kind == 'jug':
        return fronts.hanging_sign('amphora', 1)
    m = tkit.Model('sign-' + kind)
    fronts.sign_arm(m, np.eye(4))
    head = {'cards': 0.23, 'shears': 0.25, 'apple': 0.24, 'cheese': 0.20, 'mortar': 0.245, 'page': 0.245}[kind]
    lay(m, IRON, proto('link', lambda: torus(0.016, 0.0052, 6, 3, 1.7)), [shift(0, -0.054 - (0.44 - head - 0.060) * k / 3, z) @ rot('y', 90 * (k % 2)) for z in (0.32, 0.78) for k in range(4)])
    G = shift(0, -0.44, 0.55) @ rot('x', 1.6) @ rot('y', -90)
    two = [G @ rot('y', 0 if f > 0 else 180) for f in (-1, 1)]

    def board(outline, paint, edge):
        lay(m, paint, prism(outline, -0.018, 0.018, 'z', 0.0), [G])
        lay(m, edge, rim(outline, 0.022, 0.052), [G])

    def both(mat, *shapes):
        lay(m, mat, detail.seen(geo(join(*shapes)), lambda P: P[:, :, 2].max(axis=1) > 0.0185), two)
    lay(m, IRON, proto('sign-strap', lambda: join(block(-0.014, 0.014, -0.10, 0.012, -0.034, 0.034, bevel=0.004), *[kit.boss(0.008, 0.007, (0, -0.07, s * 0.033), 'z' if s > 0 else '-z', 6) for s in (-1, 1)])), [G @ shift(x, head, 0) for x in (-0.23, 0.23)])
    if kind == 'cards':                                                 # three cards in a fan on a dark round
        board(circle(0.29, 0.27), 'stone-paint-blue', 'stone-gold')
        for k, (a, hue) in enumerate(((24, 'stone-paint-red'), (0, 'stone-cloth-violet'), (-24, 'stone-paint-green'))):
            lift = 0.018 + 0.009 * k
            at = [T @ shift(0, -0.17, lift) @ rot('z', a) for T in two]
            lay(m, 'stone-paint-cream', proto('sign-card', lambda: prism([(-0.082, 0.08), (0.082, 0.08), (0.090, 0.09), (0.090, 0.325), (0.082, 0.335), (-0.082, 0.335), (-0.090, 0.325), (-0.090, 0.09)], 0, 0.008, 'z', 0)), at)
            lay(m, hue, proto('sign-card-in', lambda: block(-0.072, 0.072, 0.098, 0.317, 0.0, 0.0105, bevel=0)), at)
            lay(m, 'stone-gold', proto('sign-star', lambda: prism([((0.052 if j % 2 == 0 else 0.022) * math.sin(TAU * j / 10), 0.215 + (0.052 if j % 2 == 0 else 0.022) * math.cos(TAU * j / 10)) for j in range(10)], 0.0, 0.0150, 'z', 0)), at)
    elif kind == 'shears':
        board(shield(0.60, 0.62), 'stone-paint-red', 'stone-gold')
        for s in (-1, 1):
            both('stone-gold', prism([(s * -0.018, 0.02), (s * 0.018, 0.0), (s * 0.075, 0.215), (s * 0.052, 0.222)], 0.016 + 0.010 * (s > 0), 0.030 + 0.010 * (s > 0), 'z', 0.0))
            both('stone-gold', move(tkit.to_bm(torus(0.058, 0.014, 18, 6, 1.25)), s * 0.075, -0.135, 0.024), tube([(s * 0.016, 0.01, 0.024), (s * -0.012, -0.03, 0.024), (s * 0.040, -0.075, 0.024)], 0.012, 6))
        both('stone-bronze', kit.boss(0.020, 0.024, (0, 0.006, 0.018), 'z', 12))
    elif kind == 'apple':                                               # an apple cut out whole, two leaves
        o = [(0.0, 0.17), (0.06, 0.215), (0.15, 0.215), (0.225, 0.15), (0.240, 0.04), (0.205, -0.09), (0.13, -0.195), (0.055, -0.222), (0.0, -0.200)]
        board(o + [(-x, v) for x, v in o[-2:0:-1]], 'stone-glaze-red', 'stone-paint-green')
        both('stone-wood-worn', tube([(0, 0.15, 0.016), (0.012, 0.21, 0.020), (0.045, 0.262, 0.016)], [0.012, 0.010, 0.013], 7))
        lay(m, 'stone-paint-green', proto('leaf', leaf_relief), [T @ shift(0.018, 0.20, 0.020) @ rot('z', a) @ sized(0.17, 0.17, 0.14) for T in two for a in (-62, 58)])
        both('stone-petal-gold', prism([(-0.155, 0.02), (-0.130, 0.10), (-0.085, 0.145), (-0.110, 0.09), (-0.125, 0.02)], 0.018, 0.0215, 'z', 0))
    elif kind == 'cheese':                                              # a wheel with a wedge out of it
        cutaway = [(0, 0)] + [(0.235 * math.cos(a), 0.235 * math.sin(a)) for a in np.linspace(0.95, TAU + 0.10, 30)]
        board(cutaway, 'stone-cheese', 'stone-wax')
        both('stone-wood-worn', *[turn(cylinder(q, 0.004, (0, 0, 0), 12, 0), 'x', 90, (0, 0, 0)) and move(turn(cylinder(q, 0.004, (0, 0, 0), 12, 0), 'x', 90), x, v, 0.020) for x, v, q in ((-0.10, 0.09, 0.026), (-0.04, -0.12, 0.034), (0.10, -0.08, 0.020), (-0.15, -0.04, 0.018), (0.02, 0.15, 0.015), (0.15, 0.0, 0.012))])
    elif kind == 'page':                                                # the copy house's: a page, one line of it come loose, a quill across its foot
        board(fronts.arch_board(0.52, 0.60, 12, 0.05), 'stone-paint-cream', 'stone-paint-green')
        both('stone-soot', *[block(-0.165, x, y - 0.010, y + 0.010, 0.018, 0.0215, bevel=0) for x, y in ((0.165, 0.150), (0.10, 0.095), (0.165, -0.040), (0.13, -0.095))])
        lay(m, 'stone-paint-red', proto('sign-loose', lambda: block(-0.170, 0.170, -0.017, 0.017, 0.020, 0.032, bevel=0)), [T @ shift(0.012, 0.030, 0.0) @ rot('z', -7) for T in two])
        both('stone-gold', tube([(-0.12, -0.225, 0.026), (0.03, -0.165, 0.030), (0.15, -0.120, 0.026)], [0.004, 0.010, 0.022], 6))
    else:                                                               # a mortar and its pestle, a sprig over it
        board(fronts.arch_board(0.56, 0.58, 12, 0.05), 'stone-paint-cream', 'stone-paint-green')
        both('stone-paint-green', prism([(-0.075, -0.215), (0.075, -0.215), (0.085, -0.190), (0.050, -0.170), (0.100, -0.120), (0.145, -0.010), (0.160, 0.005), (0.160, 0.030), (-0.160, 0.030), (-0.160, 0.005), (-0.145, -0.010), (-0.100, -0.120), (-0.050, -0.170), (-0.085, -0.190)], 0.018, 0.034, 'z', 0))
        both('stone-gold', tube([(0.02, 0.03, 0.026), (0.115, 0.19, 0.026)], [0.013, 0.024], 8), block(-0.13, 0.13, -0.075, -0.062, 0.034, 0.038, bevel=0))
        lay(m, 'stone-paint-green', proto('leaf', leaf_relief), [T @ shift(-0.055 - 0.006 * j, 0.045 + 0.038 * j, 0.020) @ rot('z', (-1) ** j * 52 + 8) @ sized(0.085, 0.085, 0.12) for T in two for j in range(5)])
    return m


# -- what a front carries

def drains(m, name):
    """walls.drains() for a street: pipes that stand on the footway, and by day a gutter as high as the house."""
    F, w, bays = detail.front_of(name)
    r, out, floors = tkit.rng(('drains', name)), 0.17, layout.HOUSES[name][6].get('floors', 1)
    at = [0.42 if name in ('insula-e', 'house-se') else w - 0.42]      # one to a house, where its climber has hold of it
    stuff = walls.DRAIN.get(name, 'stone-clay-old')
    eaves = 7.90 + 3.1 * (floors - 1)
    lengths, feet, clamps = [], [], [[], []]
    for n, u in enumerate(at):
        G = F @ place(u, 0, out, 1.2 * (r.random() - 0.5))
        lengths += [G @ shift(0, 0.42 + 0.72 * k, 0) for k in range(5)]
        clamps[n > 1] += [F @ shift(u, y + 0.06 * (r.random() - 0.5), 0) for y in (0.92, 2.24, 3.68)]
        feet.append(G @ shift(0, FOOT, 0) @ sized(1, (0.43 - FOOT) / 0.42, 1))
    m.add(stuff, scatter(walls.pipe_foot(), feet))
    m.add(stuff, scatter(walls.hopper(), [F @ shift(u, 4.02, out) for u in at]))
    m.add(STONE, scatter(walls.splash_stone(tkit.h(name) % 2), [F @ place(u, FOOT - 0.01, 0.10, 8 * (r.random() - 0.5)) for u in at]))
    m.add(stuff, scatter(walls.pipe_length(), lengths))
    for back, mats in zip((0.033, 0.004), clamps):
        if mats:
            m.add(IRON, scatter(walls.clamp(back), mats))
    over = at[:2]
    n = 4 + 4 * (floors - 1)
    step = (eaves - 0.55 - 4.46) / n
    m.add(stuff, scatter(walls.swan_neck(), [F @ shift(u, eaves - 7.90, out) for u in over]), 'day')
    m.add(stuff, scatter(walls.pipe_length(), [F @ shift(u, 4.46 + step * k, out) @ sized(1, step / 0.72, 1) for u in over for k in range(n)]), 'day')
    m.add(IRON, scatter(walls.clamp(-0.036), [F @ shift(u, y, 0) for u in over for y in ((4.85, 6.55) if floors < 2 else (4.85, 6.9, 9.5))]), 'day')
    for layer, metal, y, z, a, b in (('day', 'stone-copper', eaves, 0.625, -0.5, w + 0.5), ('night', 'stone-lead', 7.50, 0.93, -0.02, w + 0.02)):
        n = max(1, math.ceil((b - a) / 2.2))
        L = (b - a) / n
        m.add(metal, scatter(walls.gutter_run(), [F @ shift(a + L * k, y + 0.012 * math.sin(2.3 * k), z) @ np.diag([L / 1.5, 1, 1, 1]) for k in range(n)]), layer)
        m.add(IRON, scatter(walls.gutter_hook(), [F @ shift(a + 0.3 + (b - a - 0.6) * k / n, y + 0.012 * math.sin(2.3 * k), z) for k in range(n + 1)]), layer)


def bowl_of_bay(m, F, u, s):
    """A bay in a clay jar beside the round door, a ribbon tied in it."""
    J = F @ place(u, FOOT, 0.30, 40 * s)
    m.add('stone-clay', geo(lathe([(0, 0), (0.120, 0), (0.135, 0.012), (0.150, 0.05), (0.196, 0.24), (0.206, 0.262), (0.222, 0.268), (0.226, 0.300), (0.216, 0.322), (0.186, 0.326), (0.172, 0.295), (0, 0.292)], 26)).xf(J))
    m.add('stone-clay', geo(lathe([(0, 0), (0.17, 0), (0.205, 0.022), (0.198, 0.030), (0.165, 0.014), (0, 0.012)], 24)).xf(J @ shift(0, -0.002, 0)))
    m.add('stone-soot', geo(cylinder(0.180, 0.012, (0, 0.296, 0), 18, 0)).xf(J))
    bow = [kit.spline([(0, 0, 0), (q * 0.05, 0.035, 0.012), (q * 0.085, 0.010, 0.010), (0, 0, 0.004)], 3) for q in (-1, 1)]
    m.add('stone-cloth-violet', geo(join(*[tube(b, 0.0085, 5) for b in bow], *[tube([(0, 0, 0.004), (q * 0.03, -0.06, 0.012), (q * 0.045, -0.13, 0.006)], 0.008, 5) for q in (-1, 1)])).xf(J @ shift(0, 0.46, 0.03)))


def household(m):
    """Round the burrow's door: a garland over it hung with what a new child is given, a bay in a jar each side, a cradle set ready."""
    F, _, _ = detail.front_of('domus')
    u = 17.0 / 5 * 2.5
    r = tkit.rng('garland')
    swag = [(u - 1.42 + 2.84 * k / 44, 3.06 - 0.27 * math.sin(math.pi * k / 44), 0.10) for k in range(45)]
    m.add('stone-bark', geo(tube(swag[::2], 0.018, 6)).xf(F))
    greens = []
    for k in range(120):
        p = np.array(swag[int(r.random() * 45)]) + np.array([r.gauss(0, 0.02), r.gauss(0, 0.035), 0.02 + 0.03 * r.random()])
        greens.append(F @ walls.facing(tuple(p), (r.gauss(0.6, 0.5), r.gauss(-0.4, 0.6), 0.25), (r.gauss(0, 0.4), 0.3, 1), 0.105 + 0.05 * r.random()))
    for v in range(2):
        m.add('stone-leaf-box' if v else 'stone-leaf-olive', scatter(walls.leaves(walls.OVAL, 4, v, 0.30, 0.25), greens[v::2]))
    for k in range(9):
        p = swag[3 + 5 * k]
        lay(m, ('stone-petal-white', 'stone-petal-gold', 'stone-petal-red')[k % 3], proto('rose-head', walls.rose_head), [F @ shift(p[0], p[1] - 0.01, p[2] + 0.055) @ rot('x', 66 + 14 * math.sin(k)) @ rot('y', 50 * k) @ sized(*[0.080 + 0.025 * r.random()] * 3)])
    for s in (-1, 1):
        x, y = u + s * 1.42, 3.06
        m.add(IRON, geo(tube([(x, y + 0.13, -0.02), (x, y + 0.13, 0.085), (x, y + 0.155, 0.10)], 0.010, 7)).xf(F))
        m.add('stone-cloth-violet', geo(join(*[prism([(x + s * q, y + 0.13), (x + s * q + 0.045, y + 0.13), (x + s * q * 1.8 + 0.05, y - 0.34 - 0.1 * j), (x + s * q * 1.8 + 0.025, y - 0.30 - 0.1 * j), (x + s * q * 1.8, y - 0.35 - 0.1 * j)], 0.085 + 0.012 * j, 0.092 + 0.012 * j, 'z') for j, q in enumerate((-0.02, 0.03))], ball(0.035, (x, y + 0.13, 0.105), 2, (1.3, 1, 0.7)))).xf(F))
    for k, (at, mat) in enumerate(((9, 'stone-gold'), (22, 'stone-glaze-blue'), (35, 'stone-gold'))):      # a moon, a bird, a star on threads
        p = swag[at]
        drop = 0.17 + 0.05 * (k == 1)
        m.add('stone-rope', geo(tube([(p[0], p[1], p[2] + 0.02), (p[0], p[1] - drop, p[2] + 0.03)], 0.003, 4)).xf(F))
        shape = ([(0.055 * math.sin(a), 0.055 * math.cos(a)) for a in np.linspace(0.5, TAU - 0.5, 15)] + [(0.018 + 0.040 * math.sin(a), 0.010 + 0.040 * math.cos(a)) for a in np.linspace(TAU - 0.6, 0.6, 11)] if k == 0
                 else [(-0.075, 0.030), (-0.035, 0.012), (0.0, 0.034), (0.012, 0.060), (0.040, 0.056), (0.056, 0.040), (0.072, 0.034), (0.052, 0.022), (0.036, -0.012), (0.0, -0.032), (-0.030, -0.018)] if k == 1
                 else [((0.060 if j % 2 == 0 else 0.026) * math.sin(TAU * j / 10), (0.060 if j % 2 == 0 else 0.026) * math.cos(TAU * j / 10)) for j in range(10)])
        m.add(mat, geo(prism(shape, -0.008, 0.008, 'z', 0.003)).xf(F @ shift(p[0], p[1] - drop - 0.05, p[2] + 0.03)))
    for s in (-1, 1):
        bowl_of_bay(m, F, u + s * 1.52, s)
    # the cradle, on rockers: panelled sides pierced with a heart, turned posts, a hood, a quilt turned back
    C = F @ place(u + 2.25, FOOT, 0.48, 6)
    wood, lines = [], []
    for s in (-1, 1):
        side = [(-0.40, 0.17), (0.38, 0.17), (0.42, 0.42), (0.15, 0.435), (-0.05, 0.47), (-0.20, 0.55), (-0.44, 0.56)]
        P = turn(prism(side, -0.011, 0.011, 'z', 0.004), 'x', s * 9, (0, 0.17, 0))
        wood.append(move(P, 0, 0, s * 0.185))
        lines.append(turn(move(walls.bar([(-0.012, 0.0), (0.012, 0.0), (0.017, 0.010), (0.012, 0.022), (-0.012, 0.022), (-0.017, 0.010)], [-0.40, 0.0, 0.37], 'x'), 0, 0.185, 0), 'x', s * 9, (0, 0.17, 0)))
        lines[-1] = move(lines[-1], 0, 0, s * 0.195)
        for x, tall in ((-0.42, 0.74), (0.41, 0.52)):
            post = lathe([(0, 0), (0.017, 0), (0.021, 0.02), (0.021, 0.30), (0.016, 0.31), (0.021, 0.33), (0.021, tall - 0.40 + 0.28), (0.013, tall - 0.40 + 0.30), (0.023, tall - 0.40 + 0.33), (0.018, tall - 0.40 + 0.36), (0, tall - 0.40 + 0.37)], 14)
            wood.append(turn(move(post, x, 0.10, s * 0.20), 'x', s * 9, (0, 0.17, 0)))
        lay(m, 'stone-paint-red', proto('heart', lambda: prism([(0, -0.040), (0.034, -0.004), (0.036, 0.016), (0.022, 0.028), (0.006, 0.022), (0, 0.012), (-0.006, 0.022), (-0.022, 0.028), (-0.036, 0.016), (-0.034, -0.004)], 0, 0.006, 'z')), [C @ shift(-0.02, 0.17, s * 0.185) @ rot('x', s * 9) @ shift(0, 0.15, 0.010 if s > 0 else -0.016)])
    wood += [prism([(-0.185, 0.16), (0.185, 0.16), (0.235, 0.60), (0.12, 0.70), (0, 0.735), (-0.12, 0.70), (-0.235, 0.60)], -0.430, -0.408, 'x', 0.004), prism([(-0.185, 0.16), (0.185, 0.16), (0.222, 0.40), (0.10, 0.455), (0, 0.470), (-0.10, 0.455), (-0.222, 0.40)], 0.398, 0.420, 'x', 0.004), block(-0.41, 0.40, 0.16, 0.18, -0.19, 0.19, bevel=0)]
    hood = [[(x, 0.60 + 0.155 * math.sin(math.pi * j / 8) - 0.0, -0.235 * math.cos(math.pi * j / 8)) for j in range(9)] + [(x, 0.588 + 0.150 * math.sin(math.pi * j / 8), -0.222 * math.cos(math.pi * j / 8)) for j in range(8, -1, -1)] for x in (-0.44, -0.12)]
    wood.append(loft(hood))
    for x in (-0.33, 0.33):
        wood.append(prism([(0.30, 0.125), (0.31, 0.105), (0.17, 0.040), (0.0, 0.012), (-0.17, 0.040), (-0.31, 0.105), (-0.30, 0.125), (-0.15, 0.072), (0.0, 0.050), (0.15, 0.072)], x - 0.019, x + 0.019, 'x', 0.005))
        wood += [block(x - 0.016, x + 0.016, 0.05, 0.20, s * 0.13 - 0.016, s * 0.13 + 0.016, bevel=0.003) for s in (-1, 1)]
    m.add('stone-wood-red', geo(join(*wood)).xf(C))
    m.add('stone-wood-worn', geo(join(*lines)).xf(C))
    puff = lambda x0, x1, z0, z1, y, up, nu, nv, k: geo(walls.sheet(lambda a, b: (x0 + (x1 - x0) * a, y + up * (math.sin(math.pi * a) * math.sin(math.pi * b)) ** 0.45 + 0.010 * math.sin(k * math.pi * a) * math.sin(4 * math.pi * b), z0 + (z1 - z0) * b), nu, nv, 0.030))      # noqa: E731
    m.add('stone-cloth-cream', puff(-0.38, 0.38, -0.185, 0.185, 0.285, 0.060, 12, 7, 5).xf(C))
    m.add('stone-cloth-violet', puff(-0.06, 0.39, -0.205, 0.205, 0.335, 0.070, 12, 8, 6).xf(C))
    m.add('stone-cloth-cream', geo(walls.bar([(-0.215, 0.36), (-0.12, 0.42), (0.0, 0.437), (0.12, 0.42), (0.215, 0.36), (0.215, 0.352), (0.12, 0.408), (0, 0.424), (-0.12, 0.408), (-0.215, 0.352)], [-0.11, -0.07, 0.0, 0.03], 'x', 0.004, 2)).xf(C))
    m.add('stone-paint-cream', geo(flora.rough(tkit.box(0.17, 0.075, 0.25, (-0.28, 0.375, 0), bevel=0.034), 0.006, 14.0, 3)).xf(C))
    # a rattle on the quilt, a rag hare sat against the foot
    m.add('stone-wood-worn', geo(join(tube([(0.10, 0.422, 0.05), (0.22, 0.425, 0.00)], 0.0075, 8), ball(0.024, (0.24, 0.430, -0.008), 2))).xf(C))
    hare = sculpt.blend(0.014, sculpt.ell((0, 0.065, 0), (0.044, 0.060, 0.040)), sculpt.ell((0, 0.148, 0.008), (0.034, 0.034, 0.034)), sculpt.both(sculpt.path([(0.014, 0.17, 0), (0.024, 0.225, -0.008), (0.030, 0.262, 0.004)], [0.011, 0.013, 0.008])), sculpt.both(sculpt.path([(0.026, 0.03, 0.02), (0.034, 0.016, 0.075)], [0.020, 0.016])), sculpt.both(sculpt.path([(0.036, 0.10, 0.008), (0.054, 0.062, 0.030)], [0.013, 0.012])))
    m.add('stone-wicker', sculpt.mould(hare, 0.010, 620).xf(C @ place(0.60, 0.0, 0.10, 60)))


def climb(m, name, u0, u1, tall, count, seed, lean):
    walls.ivy(m, name, u0, u1, tall, count, seed, lean=lean)


def dress(name):
    """What a front carries, both registers."""
    m = tkit.Model('detail-' + name)
    detail.shops(m, name)
    drains(m, name)
    detail.strings(m, name)
    first = 4.3 + 0.18 + 0.95
    for k, row in enumerate(SILL[name]):
        walls.SILLS[name] = [s or 'none' for s in row]
        walls.sill_pots(m, name, first + 3.1 * k, k + 1)
    u = {'domus': 4.12, 'insula-w': 7.62, 'insula-e': 3.75}.get(name)
    if u is not None:
        detail.street_shrine(m, name, u)
        if name == 'domus':                                              # its lamp shows the footway below, dark between the two brackets
            m.light((detail.front_of(name)[0] @ np.array([u, 1.62, 0.62, 1.0]))[:3], 'lit-window', 120.0, 0.08, 'night')
    for u0, u1, tall, count, lean in {'domus': ((16.10, 16.95, 6.9, 120, -0.25),), 'insula-w': ((14.05, 14.95, 5.8, 105, -0.3),), 'insula-e': ((0.08, 0.92, 6.4, 120, 0.1),)}.get(name, ()):
        climb(m, name, u0, u1, tall, count, 20, lean)
    F, _, _ = detail.front_of(name)
    for (house, at), kind in SIGN.items():
        if house == name:
            m.take(sign(kind), F @ shift(at, 3.66 if kind == 'page' else 3.42, 0.0), 'shell')      # beside the copy house's arch, which is walked through
    if name == 'domus':
        household(m)
    walls.lay(m)
    return m


def own():
    here = np.eye(4)
    out = [(dress(name), here, None, name) for name in STREET]
    out.append((gate_house_frame(), here, None, 'house-se'))
    out.append((bell_hall_frame(), bell_hall_at(), None, 'insula-w'))
    for (house, *_), z, u in zip((out[0], out[2]), (102.0, 100.9), (8.2, -11.2)):      # a lantern on the end each house turns to the crossing
        parts.bracket_lantern(house, place(0, 0, z, 180), u, 3.45, 'night', watts=170.0)
    return out


def no_sign(kind='amphora', *a):
    """The plan's two jars on this street: dress() hangs a trade's own there."""
    return tkit.Model('sign-' + kind) if kind == 'amphora' else was['sign'](kind)


def install():
    fronts.install()
    walls.install()
    walls.HOUSES = (*walls.HOUSES, *STREET)
    detail.FRONTS = (*detail.FRONTS, *STREET)
    fronts.TRADE.update(TRADES)
    fronts.STYLE.update({k: v[0] for k, v in AWNING.items()})
    walls.KIND.update({'domus-20': 'vine', 'insula-w-20': 'bougainvillea', 'insula-e-20': 'rose'})
    walls.CATS |= {('domus', 1), ('insula-e', 1)}
    walls.OPEN_LIGHT.update({('domus', 3): 1, ('insula-w', 2): -1, ('insula-e', 0): 1})
    walls.NIGHT.update({'domus': 'LLLLD', 'insula-w': 'LDLL', 'insula-e': 'LLSL', 'house-se': 'LS'})
    walls.PLAIN |= {('domus', 1), ('insula-w', 3), ('insula-e', 0)}
    walls.HIDDEN |= {(name, 'back') for name in STREET} | {('domus', 'left'), ('insula-w', 'right'), ('house-se', 'right')}      # and the walls of the two gaps nobody walks through
    walls.WASHING.update({'domus': ((1, 2),), 'insula-w': ((2, 3),), 'insula-e': ((0, 1),)})
    # With fewer faces a shutter lost its slats and stood as an empty frame, a brick arch most of its bricks, and a window half its lead.
    walls.shutter, walls.hood, walls.light, walls.patch = (lambda *a, make=make, **k: whole(make(*a, **k)) for make in (walls.shutter, walls.hood, walls.light, walls.patch))
    parts.LOOSE.update({name: 0.10 for name in STREET})                 # what lies in line is fetched a row at a time
    for name in STREET:
        walls.SILLS[name], walls.PAINT[name] = SILL[name][0], COLOURS[name]
        layout.HOUSES[name][6]['plaster'] = buildings.COAT[name]
    was.update(thrift=buildings.thrift, outside=buildings.outside, window_roman=parts.window_roman, awning=parts.awning, arch_dress=parts.arch_dress, plinth=parts.plinth, door=parts.door, dark_room=parts.dark_room,
               mended=walls.mended, shop_counter=fronts.shop_counter, sign=props.hanging_sign, shops=detail.shops)
    buildings.thrift, buildings.outside, buildings.round_door = thrift, outside, round_door
    buildings.STREET = ()
    parts.window_roman, parts.awning, parts.arch_dress, parts.plinth, parts.door = window_roman, awning, arch_dress, plinth, door
    parts.dark_room = dark_room
    walls.mended = mended
    detail.shop_counter = buildings.shop_counter = shop_counter
    detail.shops = shops
    layout.once = fronts._once
    props.hanging_sign = no_sign
