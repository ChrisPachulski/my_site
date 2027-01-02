# The forecourt's houses as one stands by them: kerb and quoins of separate worn stones, the bakery's door, the barred windows, the
# drainpipes with their hoppers and shoes, and what climbs the fronts; by day the shutters, what airs on the sills, washing and gutters;
# after hours the framing with its pegs, carved joist ends, leaded casements with a light standing open, and flower boxes.
#
# Every opening of a kind has one size (buildings.house), so each part of one is modelled once and laid wherever it is wanted: keep()
# collects them house by house, and lay() sets them down when the house is finished. A facade's own frame is parts.py's: u along the
# wall, y up, w out of it.
import functools
import math

import bpy  # noqa: F401  (before bmesh)
import bmesh
import numpy as np

import buildings
import detail
import flora
import layout
import parts
import sculpt
import tkit
from tkit import TAU, ball, block, cylinder, geo, join, lathe, loft, merge, move, place, prism, rot, scatter, shift, tube, turn

HOUSES = ('row-west', 'smithy', 'counting', 'bakery', 'schola')
PUBLIC = ('schola', 'lean')                                     # not a private house: palm leaves along its eaves
STONE, IRON = 'stone-travertine', 'stone-iron'
cache = functools.lru_cache(maxsize=None)
was = {}                                                        # the boards' own functions, by name: what install() stood in for
KEPT = {}                                                       # (house, layer, material, piece) -> (Geo, [4x4])

# What is at each upper window of a front by day, left to right, and after hours.
SILLS = {
    'row-west': ('blanket', None, 'cage', 'jug', None, 'pots'), 'smithy': (None, 'jug'), 'counting': ('blanket', None, 'cage'),
    'bakery': ('pots', None, 'herbs'), 'schola': ('jug', None, 'cage', None, 'pots'),
}
CATS = {('row-west', 2), ('counting', 2), ('schola', 3)}
OPEN_LIGHT = {('row-west', 0): 1, ('row-west', 3): -1, ('counting', 0): 1, ('bakery', 0): -1, ('smithy', 0): -1, ('schola', 2): 1}
PAINT = {                                                       # a house keeps to a colour or two, as its owner bought it, and the sun has had them since
    'row-west': ('stone-shutter-green', 'stone-wood-grey', 'stone-shutter-ochre', 'stone-shutter-green', 'stone-shutter-blue', 'stone-wood-worn'),
    'smithy': ('stone-wood-grey', 'stone-shutter-red'), 'counting': ('stone-shutter-blue', 'stone-wood-grey', 'stone-shutter-blue'),
    'bakery': ('stone-shutter-red', 'stone-shutter-green', 'stone-wood-worn'), 'schola': ('stone-wood-worn', 'stone-shutter-blue', 'stone-wood-grey', 'stone-shutter-ochre', 'stone-shutter-blue'),
}
# Its front's windows after hours, left to right: lit, shuttered or only dark; and the narrow ones hung between two bays, by the post each hangs on.
# src/world/village/finish.js (ROWS) lays the light of the lit ones of the two rows on the wall about them.
NIGHT = {'row-west': 'LDLLSL', 'smithy': 'LL', 'counting': 'LDL', 'bakery': 'LSL', 'schola': 'LSLLD'}
BETWEEN = {'row-west': {1: 'L', 2: 'L', 4: 'L', 5: 'D'}, 'smithy': {1: 'S'}, 'counting': {1: 'L'}, 'bakery': {2: 'L'}, 'schola': {1: 'L'}}
PLAIN = {('row-west', 3), ('row-west', 11), ('smithy', 1), ('counting', 2), ('bakery', 12), ('schola', 2)}      # square panes between bars, where the rest have lozenges in lead (a narrow window's number is 10 and its post's)
HIDDEN = {('smithy', 'right'), ('counting', 'left'), ('counting', 'right'), ('bakery', 'left')}  # walls that stand 0.8 m from the next house: nothing is spent there
WASHING = {'row-west': ((1, 2), (4, 5)), 'counting': ((0, 1),), 'bakery': ((1, 2),)}             # between which windows a line is strung


def keep(m, layer, mat, g, M):
    KEPT.setdefault((m.name, layer, mat, id(g)), (g, []))[1].append(np.array(M, dtype=np.float64))


def lay(m):
    for key in [k for k in KEPT if k[0] == m.name]:
        g, mats = KEPT.pop(key)
        m.add(key[2], scatter(g, mats) if len(mats) > 1 else g.xf(mats[0]), key[1])


def without(g, hidden):
    """g less the faces hidden(corners) says lie against a wall or the ground."""
    L, C, i = [], [], 0
    for c in g.C:
        f = g.L[i:i + c]
        i += c
        if not hidden(g.V[f]):
            L.extend(f)
            C.append(c)
    return tkit.Geo(g.V, np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


def on_wall(z=0.0):
    return lambda P: P[:, 2].max() < z + 1e-4


def bar(section, stations, axis='x', wear=0.0, seed=0):
    """A moulding: a closed section [(out, up)] carried along an axis through stations, no two cuts of it quite alike. Along x the section is
    (z, y); along y it is (x, z)."""
    r = tkit.rng(('bar', seed, len(section)))
    rings = []
    for s in stations:
        dx, dy = wear * (r.random() - 0.5), wear * (r.random() - 0.5)
        ring = []
        for a, b in section:
            a, b = a + dx + 0.5 * wear * (r.random() - 0.5), b + dy + 0.5 * wear * (r.random() - 0.5)
            ring.append((s, b, a) if axis == 'x' else (a, s, b))
        rings.append(ring)
    return loft(rings)


def spread(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


# -- masonry

@cache
def stone(long, high, deep, seed, n=3, wear=1.0, dip=0.0, under=False):
    """A cut stone along x, its back on the wall at z = 0, standing on y = 0: arrises worn round, a corner knocked off, its top trodden down by dip."""
    r = tkit.rng(('stone', long, high, deep, seed))
    xs = [-long / 2, -long / 2 + 0.014] + [long * ((k + 1) / (n + 1) - 0.5) + 0.2 * long / n * (r.random() - 0.5) for k in range(n)] + [long / 2 - 0.014, long / 2]
    rings = []
    for i, x in enumerate(xs):
        c = (0.011 + 0.026 * r.random() ** 3) * wear + (0.034 * wear if r.random() < (0.45 if i in (1, len(xs) - 2) else 0.16) else 0.0)
        q = 0.010 if i in (0, len(xs) - 1) else 0.0
        h, z = high - q - dip * math.cos(math.pi * x / long) ** 2 + 0.005 * (r.random() - 0.5), deep - q + 0.005 * (r.random() - 0.5)
        rings.append([(x, 0, 0), (x, 0, z), (x, h - c, z), (x, h - 0.29 * c, z - 0.29 * c), (x, h, z - c), (x, h, 0)])
    return without(geo(loft(rings)), lambda P: P[:, 2].max() < 1e-4 or not under and P[:, 1].max() < 1e-4)


WAY_IN = {('smithy', 1), ('row-west', 4), ('row-west', 0), ('counting', 1), ('schola', 2), ('domus', 2), ('insula-e', 2), ('bakery', 2)}                                               # a house and the bay of its front a visitor walks in by (interiors/rooms.py ROOMS)


def plinth(m, x0, x1, z0, z1, h=0.4, layer='shell', mat=STONE):
    """The kerb a house stands on: stones of all lengths with open joints, bedded against a core; under a shop's arch they are trodden."""
    if m.name not in HOUSES:
        return was['plinth'](m, x0, x1, z0, z1, h, layer, mat)
    m.add('stone-tufa', tkit.ring_moulding([(0, -0.05), (0.066, -0.05), (0.060, h - 0.035), (0, h - 0.035)], x0, x1, z0, z1), layer)
    w, d, _, _, _, bays, _ = layout.HOUSES[m.name]
    r, bw = tkit.rng(('kerb', m.name)), w / len(bays)
    lengths = (0.62, 0.78, 0.95, 1.14, 1.32)
    for face, F, length in buildings.faces(w, d):
        runs, trod, cur = [], [], -0.1
        if face == 'front':
            for i, bay in enumerate(bays):
                u = bw * (i + 0.5)
                if bay['kind'] == 'door' and m.name != 'smithy':        # the door has a threshold of its own
                    half = bay.get('w', 1.5) / 2 + 0.20
                    runs.append((cur, u - half))
                    cur = u + half
                elif (m.name, i) in WAY_IN:                             # leaves are hung here (interiors/hollow.py): the kerb's stones stop a corner stone short of each jamb
                    half = bay.get('w', 3.0) / 2 + 0.25
                    runs.append((cur, u - half))
                    cur = u + half
                elif bay['kind'] == 'arch':
                    half = bay.get('w', min(bw - 1.1, 3.0)) / 2
                    trod.append((u - half, u + half))
        if (m.name, face) in HIDDEN or face == 'back':
            continue
        runs.append((cur, length + 0.1))
        for a, b in runs:
            left = b - a
            n = max(1, round(left / (0.98 if face == 'front' else 1.25)))
            share = [0.62 + 0.76 * r.random() for _ in range(n)]
            at = a
            for s in share:
                long = left * s / sum(share)
                kind = min(range(5), key=lambda k: abs(lengths[k] - long))
                mid = at + long / 2
                worn = any(p < mid < q for p, q in trod)
                g = stone(lengths[kind], h, 0.10, kind + 5 * int(r.random() * 2) if face == 'front' else kind, n=4 if face == 'front' else 1, dip=0.022 if worn else 0.0, wear=1.5 if worn else 1.0)
                gap = 0.009 + 0.030 * r.random() ** 5
                sunk = 0.014 * r.random() ** 2
                keep(m, layer, mat, g, F @ place(mid, -sunk, 0.004 * (r.random() - 0.8), 0.5 * (r.random() - 0.5), ((long - gap) / lengths[kind], 1.0, 1.0)))
                at += long


@cache
def corner_stone(a, b, seed):
    """A quoin: a on one face, b on the other, its outer corner toward -x and -z, knocked about."""
    r, high = tkit.rng(('quoin', a, b, seed)), 0.352
    rings = []
    for i, y in enumerate((0.0, 0.013, high - 0.013, high)):
        c = 0.013 + 0.030 * r.random() ** 3 + (0.028 if i in (1, 2) and r.random() < 0.35 else 0.0)
        p = 0.030 - (0.010 if i in (0, 3) else 0.0) + 0.004 * (r.random() - 0.5)
        e, f = a - 0.022 * r.random() ** 2, b - 0.022 * r.random() ** 2
        rings.append([(e, y, -p), (c - p, y, -p), (0.3 * c - p, y, 0.3 * c - p), (-p, y, c - p), (-p, y, f), (0.02, y, f), (0.02, y, 0.02), (e, y, 0.02)])
    return without(geo(loft(rings)), lambda P: P[:, 0].min() > 0.019 and P[:, 2].min() > 0.019)


def quoins(m, w, d, y0, y1, layer='shell', mat=STONE):
    """The corners: long and short by turns, no two courses of one height or one face."""
    if m.name not in HOUSES:
        return was['quoins'](m, w, d, y0, y1, layer, mat)
    r = tkit.rng(('quoins', m.name))
    shut = {s for n, s in HIDDEN if n == m.name}
    for yaw, (cx, cz) in ((180, (-w / 2, -d / 2)), (90, (w / 2, -d / 2)), (0, (w / 2, d / 2)), (270, (-w / 2, d / 2))):
        if cz < 0 and ('right' if cx > 0 else 'left') in shut:
            continue
        m.add('stone-tufa', geo(block(-0.0215, 0.262, y0, y1, -0.0215, 0.262, bevel=0)).xf(place(cx, 0, cz, yaw) @ place(0, 0, 0, 0, (-1, 1, -1))), layer)      # mortar behind them: the dado's red showed in the joints
        for k in range(int((y1 - y0) / 0.38)):
            g = corner_stone(*(((0.52, 0.30), (0.46, 0.27)) if k % 2 else ((0.30, 0.52), (0.26, 0.47)))[int(r.random() * 2)], int(r.random() * 2))
            keep(m, layer, mat, g, place(cx, y0 + k * 0.38, cz, yaw) @ place(0, 0.006 * r.random(), 0, 0, (-1, 1.0 + 0.045 * r.random(), -1)))


# -- the ground floor's windows

@cache
def surround(w=0.8, h=0.8):
    """Four stones round a small window: a lintel that oversails, jambs, and a sill whose front lip throws the rain clear."""
    out = []
    for s in (-1, 1):
        jamb = [(s * (w / 2 - 0.004), -0.16), (s * (w / 2 - 0.004), 0.030), (s * (w / 2 + 0.012), 0.044), (s * (w / 2 + 0.105), 0.040), (s * (w / 2 + 0.115), 0.028), (s * (w / 2 + 0.115), -0.02)]
        out.append(bar(jamb, [0.0, h * 0.55, h], 'y', 0.006, s))
    out.append(bar([(-0.16, h), (0.044, h), (0.052, h + 0.012), (0.050, h + 0.120), (0.082, h + 0.140), (0.080, h + 0.175), (0.060, h + 0.186), (-0.02, h + 0.186)], spread(-w / 2 - 0.16, w / 2 + 0.16, 2), 'x', 0.006, 3))
    out.append(bar([(-0.16, 0.004), (0.02, 0.0), (0.108, -0.020), (0.118, -0.034), (0.116, -0.078), (0.092, -0.086), (0.088, -0.070), (0.055, -0.070), (0.046, -0.105), (-0.02, -0.105)], spread(-w / 2 - 0.17, w / 2 + 0.17, 3), 'x', 0.007, 4))
    return without(geo(join(*out)), on_wall(-0.015))


@cache
def grille(kind, w=0.8, h=0.8):
    """Wrought iron let into the stone at z = 0: upright bars through two flat ones with a collar at every crossing and a pair of scrolls (0), or
    flat straps riveted on the cross (1)."""
    out = []
    if kind == 0:
        for k in range(4):
            x = w * ((k + 1) / 5 - 0.5)
            out.append(tube([(x, -0.03, 0), (x, h * 0.5, 0), (x, h + 0.03, 0)], 0.0105, 8, caps=False))
            for y in (h * 0.26, h * 0.76):
                out.append(move(lathe([(0, -0.024), (0.0195, -0.016), (0.0195, 0.016), (0, 0.024)], 6), x, y, 0))
        for y in (h * 0.26, h * 0.76):
            out.append(block(-w / 2 - 0.02, w / 2 + 0.02, y - 0.013, y + 0.013, -0.005, 0.005, bevel=0))
        for s in (-1, 1):                                               # two scrolls back to back between the middle bars
            for up in (-1, 1):
                pts = [(s * (0.052 - (0.052 - 0.0036 * k) * math.cos(0.80 * k)), h * 0.51 + up * (0.010 + (0.052 - 0.0036 * k) * math.sin(0.80 * k) + 0.028), 0.004) for k in range(11)]
                out.append(tube(pts, [0.0068] * 9 + [0.008, 0.010], 4))
        out.append(ball(0.017, (0, h * 0.51, 0.004), 1))
    else:
        for s in (-1, 1):
            for k in range(-3, 4):
                a, b = clipped((k * w * 0.27, h / 2), (s * 0.72, 0.70), (-w / 2, 0.0), (w / 2, h))
                if a is not None:
                    long = math.hypot(b[0] - a[0], b[1] - a[1])
                    out.append(move(turn(block(0, long, -0.012, 0.012, -0.003 + 0.003 * s, 0.003 + 0.003 * s, bevel=0), 'z', math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), (0, 0, 0)), a[0], a[1], 0))
        out.append(join(block(-w / 2, w / 2, 0, 0.022, -0.008, 0.008, bevel=0), block(-w / 2, w / 2, h - 0.022, h, -0.008, 0.008, bevel=0)))
    return geo(join(*out))


def clipped(at, way, lo, hi):
    """Where a line through at, along way, enters and leaves a rectangle: a pair of points, or (None, None)."""
    t0, t1 = -9.0, 9.0
    for i in (0, 1):
        if abs(way[i]) < 1e-9:
            continue
        a, b = sorted(((lo[i] - at[i]) / way[i], (hi[i] - at[i]) / way[i]))
        t0, t1 = max(t0, a), min(t1, b)
    if t1 - t0 < 0.03:
        return None, None
    return tuple(at[i] + way[i] * t0 for i in (0, 1)), tuple(at[i] + way[i] * t1 for i in (0, 1))


@cache
def lining(w, h):
    """An opening's head and sides, a hair within them. The room behind (interiors/smithy.py) has its splay in the wall's own planes, lit from inside: by day it shone through as white lines."""
    x, y, z0, z1 = w / 2 - 0.006, h - 0.006, -0.40, -0.008
    V = [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1), (-x, 0, z0), (-x, 0, z1), (x, 0, z0), (x, 0, z1)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array([0, 1, 2, 3, 4, 0, 3, 5, 6, 7, 2, 1]), np.full(3, 4))


@cache
def inner_light(w=0.8, h=0.8):
    """The small wooden casement behind the bars."""
    return geo(join(*[block(x - 0.022, x + 0.022, 0, h, -0.02, 0.02, bevel=0) for x in (-w / 2 + 0.02, 0, w / 2 - 0.02)], *[block(-w / 2, w / 2, y - 0.02, y + 0.02, -0.018, 0.018, bevel=0) for y in (0.02, h * 0.62, h - 0.02)]))


def barred(m, w, d, bays):
    """Every barred window of a house, in place of the boards' wires: the front's with collars and scrolls, the sides' in crossed straps."""
    m.parts[('shell', IRON)] = [g for g in m.parts.get(('shell', IRON), []) if not (g.V[:, 1].min() > 2.2 and np.ptp(g.V[:, 1]) < 1.0)]
    m.parts[('shell', STONE)] = [g for g in m.parts[('shell', STONE)] if not (isinstance(g, tkit.Geo) and not isinstance(g, tkit.Scattered) and 2.2 < g.V[:, 1].min() < 2.45 and 3.2 < g.V[:, 1].max() < 3.4)]
    bw = w / len(bays)
    for face, F, length in buildings.faces(w, d):
        if (m.name, face) in HIDDEN:
            continue
        at = [(bw * (i + 0.5), 2.35, 1.0) for i, b in enumerate(bays) if b['kind'] == 'window'] if face == 'front' else [(length * (k + 1) / 3, 2.5, 0.875) for k in range(2)] if face != 'back' else [(w * (k + 1) / (len(bays) + 1), 2.5, 0.875) for k in range(len(bays))]
        for i, (u, y, s) in enumerate(at):
            G = F @ place(u, y, 0, 0, s)
            keep(m, 'shell', STONE, surround(), G)
            keep(m, 'shell', IRON, grille(0 if face == 'front' else 1), G @ shift(0, 0, -0.075))
            keep(m, 'shell', 'stone-timber-dark', inner_light(), G @ shift(0, 0, -0.30))
            if (m.name, face) == ('smithy', 'front'):
                keep(m, 'shell', STONE, lining(0.8, 0.8), G)


# -- the bakery's door

@cache
def leaf_boards(wide, high):
    """One leaf: three boards of three widths, a ledge across, and a rail at its foot the rain has got at."""
    out, x = [], 0.0
    for k, share in enumerate((0.37, 0.29, 0.34)):
        b = x + wide * share
        out.append(block(x + 0.003, b - 0.003, 0.004 * k, high - 0.002 * k, -0.034 + 0.003 * k, 0.030 + 0.004 * (k % 2), bevel=0.007))
        x = b
    out.append(bar([(0.028, 0.86), (0.052, 0.868), (0.060, 0.885), (0.060, 0.985), (0.052, 1.002), (0.028, 1.010)], [0.02, 0.05, wide * 0.5, wide - 0.05, wide - 0.02], 'x', 0.003, 1))
    out.append(bar([(0.028, 0.03), (0.054, 0.034), (0.060, 0.05), (0.058, 0.160), (0.050, 0.176), (0.028, 0.182)], [0.02, 0.05, wide * 0.35, wide * 0.7, wide - 0.02], 'x', 0.006, 2))
    return geo(join(*out))


@cache
def strap(long, thick=0.010):
    """A strap hinge from its knuckle at x = 0: tapering, swelled at the nails, split at its end into two curls and a spear."""
    top = [(0.0, 0.030), (0.10, 0.030), (long * 0.45, 0.021), (long * 0.70, 0.017), (long * 0.76, 0.040), (long * 0.83, 0.052), (long * 0.88, 0.040), (long * 0.84, 0.030), (long * 0.82, 0.016), (long * 0.90, 0.020), (long, 0.0)]
    plate = prism(top + [(x, -y) for x, y in reversed(top[:-1])], 0, thick, 'z')
    pin = lathe([(0, -0.056), (0.008, -0.056), (0.008, -0.044), (0.0175, -0.042), (0.0175, 0.042), (0.008, 0.044), (0.010, 0.060), (0, 0.066)], 10)
    return geo(join(plate, move(pin, -0.004, 0, 0.004)))


@cache
def nail(r=0.024, up=0.019, seg=8):
    """A clavo: a forged head, domed."""
    return without(geo(turn(lathe([(0, 0), (r, 0), (r * 0.92, up * 0.42), (r * 0.52, up * 0.88), (0, up)], seg), 'x', 90)), on_wall())


@cache
def dished(long, high, deep, dip):
    """A slab worn hollow where feet go: standing on y = 0, z from 0 to deep, its hollow deepest toward its front edge."""
    c, n, rings = min(0.034, 0.32 * high), 8, []                        # c: how far its edges are rubbed round
    ends = [(-0.5 * long + e, q) for e, q in ((0, c), (0.3 * c, 0.3 * c), (c, 0))]
    for k, (x, q) in enumerate([*ends, *[((long - 2 * c) * (j / n - 0.5), 0) for j in range(1, n)], *[(-x, q) for x, q in ends[::-1]]]):
        hollow = dip * math.exp(-((x - 0.05 * long) / (long * 0.21)) ** 2)
        top, z, e = high - q - 0.003 * math.sin(2.3 * k), deep - q - 0.12 * hollow, c + 0.35 * hollow
        rings.append([(x, 0, 0), (x, 0, z), (x, top - hollow - e, z), (x, top - hollow - 0.3 * e, z - 0.3 * e), (x, top - hollow * 0.98, z - e), (x, top - hollow * 0.6, deep * 0.45), (x, top - hollow * 0.15, 0)])
    return without(geo(loft(rings)), lambda P: P[:, 1].max() < 1e-4 or P[:, 2].max() < 1e-4)


def scroll_bracket(deep, high, wide, fine=True):
    """A console: an S seen from the side, z from 0 to deep, hanging down from y = 0."""
    side = [(0, 0), (deep, 0), (deep * 1.02, -high * 0.10), (deep * 0.96, -high * 0.22), (deep * 0.72, -high * 0.33), (deep * 0.52, -high * 0.47), (deep * 0.44, -high * 0.62), (deep * 0.50, -high * 0.76), (deep * 0.46, -high * 0.90), (deep * 0.28, -high), (0, -high * 0.96)]
    out = [prism(side, -wide / 2, wide / 2, 'x', 0.006 if fine else 0.0)]
    for s in (-1, 1) if fine else ():                                                   # the eye of each volute, on both cheeks
        for z, y, q in ((deep * 0.80, -high * 0.13, 0.13), (deep * 0.27, -high * 0.83, 0.10)):
            out.append(move(turn(lathe([(0, 0), (high * q, 0), (high * q * 0.8, 0.008), (high * q * 0.45, 0.004), (0, 0.012)], 12), 'z', -90 * s), s * wide / 2, y, z))
    return join(*out)


def door(m, M, u, w, h, layer='shell', mat='stone-timber', arch=False, studs=True, ajar=0.0, thick=0.4, frame=STONE):
    """A house's front door above the kerb: a moulded stone frame under a hood on consoles, two leaves of thick boards on strap hinges, clavos, a
    lion with a ring in its mouth on each, a lock, a plain knocker, a threshold and a step both worn by feet."""
    if m.name not in HOUSES or m.name == 'smithy':
        return was['door'](m, M, u, w, h, layer, mat, arch, studs, ajar, thick, frame)
    G, foot, half = M @ shift(u, 0, 0), 0.40, w / 2
    st = []
    for s in (-1, 1):
        side = [(s * (half + a), b) for a, b in ((-0.004, -0.24), (-0.004, 0.030), (0.004, 0.044), (0.064, 0.044), (0.070, 0.058), (0.122, 0.058), (0.132, 0.080), (0.176, 0.084), (0.186, 0.072), (0.186, -0.02))]
        st.append(bar(side, [foot - 0.02, foot + 0.9, h - 0.6, h + 0.004], 'y', 0.005, s))
        m.add(frame, stone(0.225, 0.24, 0.10, 3 + s, n=1).xf(G @ shift(s * (half + 0.092), foot - 0.01, 0.0)), layer)
        st.append(move(scroll_bracket(0.135, 0.30, 0.11), s * (half + 0.105), h + 0.265, 0.03))
    ends = spread(-half - 0.19, half + 0.19, 3)
    st.append(bar([(-0.24, h), (0.030, h), (0.044, h + 0.008), (0.044, h + 0.070), (0.058, h + 0.076), (0.058, h + 0.128), (0.080, h + 0.138), (0.084, h + 0.182), (0.060, h + 0.192), (0.050, h + 0.27), (-0.02, h + 0.27)], ends, 'x', 0.005, 5))
    st.append(bar([(-0.02, h + 0.262), (0.120, h + 0.262), (0.132, h + 0.275), (0.158, h + 0.290), (0.170, h + 0.316), (0.186, h + 0.328), (0.188, h + 0.360), (0.05, h + 0.386), (-0.02, h + 0.388)], spread(-half - 0.225, half + 0.225, 4), 'x', 0.007, 6))
    m.add(frame, without(geo(join(*st)), on_wall(-0.015)).xf(G), layer)
    m.add(frame, dished(w + 0.40, foot, 0.13, 0.036).xf(G), layer)
    m.add(frame, dished(w - 0.02, 0.05, 0.24, 0.016).xf(G @ shift(0, foot - 0.052, -0.24)), layer)
    m.add('stone-marble', dished(w + 0.62, 0.205, 0.34, 0.058).xf(G @ shift(0.03, -0.01, 0.10) @ rot('y', 0.7)), layer)
    iron, bronze, tall = [], [], h - foot - 0.02
    boards = []
    for s in (-1, 1):
        L = G @ shift(s * (half - 0.004), foot + 0.012, -0.115) @ rot('y', s * ajar)      # hung on its own jamb, x running in to the middle
        flip = np.diag([-s, 1.0, 1.0, 1.0])
        boards.append(leaf_boards(half - 0.010, tall).xf(L @ flip))
        for y in (0.36, tall - 0.26):
            keep(m, layer, IRON, strap(half * 0.94), L @ flip @ shift(0.004, y, 0.034))
            for x in (0.06, 0.20, 0.36, 0.50):
                keep(m, layer, IRON, nail(0.012, 0.010, 6), L @ flip @ shift(x, y, 0.043))
        for y, rows in ((0.106, 5), (0.64, 4), (0.935, 5), (1.62, 4)):
            for k in range(rows):
                x = 0.07 + (half - 0.16) * k / (rows - 1)
                if not (y == 0.935 and k == rows - 1 and s > 0):
                    keep(m, layer, IRON, nail(), L @ flip @ place(x, y + 0.004 * (-1) ** k, 0.058 if y in (0.106, 0.935) else 0.032, 0, 1.0 if y in (0.106, 0.935) else 0.86))
        lion = detail.lion()
        K = L @ flip @ shift(half * 0.50, 1.24, 0.036)
        bronze.append(turned_plate().xf(K))
        keep(m, layer, 'stone-bronze', lion, K @ place(0, 0.004, 0.012, 0, (-0.42 * s, 0.42, 0.42)))
        bronze.append(hoop(0.066, 0.0085).xf(K @ shift(0, -0.036, 0.098) @ rot('x', 14)))
    lock = [(-0.050, -0.10), (0.050, -0.10), (0.058, -0.06), (0.046, 0.0), (0.058, 0.06), (0.030, 0.10), (0, 0.125), (-0.030, 0.10), (-0.058, 0.06), (-0.046, 0.0), (-0.058, -0.06)]
    P = G @ shift(0.075, foot + 0.95, -0.052)
    iron.append(geo(prism(lock, 0, 0.007, 'z', 0.002)).xf(P))
    iron.append(geo(tube(sculpt.curve([(0.0, 0.31, 0.0), (0.0, 0.30, 0.045), (0.004, 0.25, 0.062), (0.0, 0.19, 0.045), (0.0, 0.18, 0.0)], 4), 0.009, 7)).xf(P))
    iron.append(geo(block(-0.022, 0.022, 0.15, 0.34, -0.022, 0.004, bevel=0.003)).xf(P))
    m.add('stone-dark', geo(join(prism([(-0.006, -0.050), (0.006, -0.050), (0.005, -0.012), (-0.005, -0.012)], 0.004, 0.0085, 'z'), move(turn(cylinder(0.011, 0.0085, (0, 0, 0), 10), 'x', 90), 0, -0.006, 0.0042))).xf(P), layer)
    boards.append(geo(bar([(-0.02, 0.0), (0.046, 0.0), (0.052, 0.012), (0.052, 0.036), (0.046, 0.048), (-0.02, 0.048)], [0, 0.6, 1.3, tall], 'x', 0.003, 9)).xf(G @ shift(0.024, foot + 0.012, -0.105) @ rot('z', 90)))      # the strip that covers the meeting of the leaves
    m.add(mat, boards, layer)
    m.add(IRON, tkit.merge(iron), layer)
    bronze.append(geo(knocker()).xf(G @ KNOCK))
    m.add('stone-bronze', tkit.merge(bronze), layer)
    m.add('stone-dark', geo(block(u - half, u + half, 0.3, h, -thick - 0.25, -thick - 0.2, bevel=0)).xf(M), layer)
    broom(m, G @ place(half + 0.52, 0.012, 0.175, 0), layer)


KNOCK = shift(-0.105, 0.40 + 1.02, -0.078)                         # where it hangs, from the middle of the way in: on the left leaf, by the lock


def knocker(plain=False):
    """What one knocks with: a bar hung from a hinge on a narrow plate, its thick end over a stud. plain: in a sixth of the faces, for leaves that have a limit."""
    if plain:
        return join(prism([(-0.028, -0.115), (0.028, -0.115), (0.028, 0.075), (0.0, 0.098), (-0.028, 0.075)], 0, 0.007, 'z'), tube([(0, 0.060, 0.008), (0, 0.010, 0.036), (0, -0.092, 0.027)], [0.0100, 0.0080, 0.0170], 4))
    plate = prism([(-0.022, -0.120), (0.022, -0.120), (0.030, -0.100), (0.024, 0.0), (0.030, 0.075), (0.0, 0.098), (-0.030, 0.075), (-0.024, 0.0), (-0.030, -0.100)], 0, 0.007, 'z', 0.002)
    hinge = tube([(-0.026, 0.055, 0.020), (0.026, 0.055, 0.020)], 0.0095, 8)
    arm = tube([(0, 0.055, 0.022), (0, 0.010, 0.036), (0, -0.050, 0.036), (0, -0.092, 0.027)], [0.0085, 0.0070, 0.0095, 0.0165], 8)
    return join(plate, hinge, arm, move(turn(cylinder(0.014, 0.012, (0, 0, 0), 10), 'x', 90), 0, -0.092, 0.010))


def broom(m, G, layer):
    """A besom left leaning by the door with its bucket, the floorcloth over the rim."""
    L = G @ rot('z', -9) @ rot('x', -5.5)
    m.add('stone-wood-worn', geo(tube([(0, 0.30, 0), (0.006, 0.80, 0.004), (0, 1.42, 0)], [0.0135, 0.0125, 0.0115], 8)).xf(L), layer)
    r = tkit.rng('broom')
    twigs = [tube([(0.020 * math.sin(a) * q, 0.42, 0.016 * math.cos(a) * q), (0.034 * math.sin(a) * q, 0.24, 0.022 * math.cos(a) * q), (0.095 * math.sin(a) * q + 0.02, 0.004 + 0.03 * r.random(), 0.040 * math.cos(a) * q)], [0.0075, 0.0070, 0.0038], 3) for a, q in [(2.4 * k, 0.35 + 0.65 * r.random()) for k in range(18)]]
    m.add('stone-straw', geo(join(*twigs)).xf(L), layer)
    m.add('stone-rope', geo(join(*[lathe([(0.018, y), (0.030, y), (0.0325, y + 0.008), (0.030, y + 0.016), (0.018, y + 0.016)], 10) for y in (0.30, 0.325, 0.385)])).xf(L), layer)
    P = G @ place(0.34, 0, 0.056, 20)
    staves = lathe([(0, 0.012), (0.092, 0.012), (0.090, 0.0), (0.102, 0.0), (0.122, 0.225), (0.111, 0.225), (0.095, 0.030), (0, 0.030)], 16)
    m.add('stone-wood-grey', geo(staves).xf(P), layer)
    m.add(IRON, geo(join(*[lathe([(q, y), (q + 0.004, y), (q + 0.0055, y + 0.022), (q + 0.0015, y + 0.022)], 16) for q, y in ((0.1055, 0.045), (0.1165, 0.165))], tube(sculpt.curve([(-0.121, 0.205, 0), (-0.118, 0.236, 0.03), (0.0, 0.243, 0.118), (0.118, 0.236, 0.03), (0.121, 0.205, 0)], 3), 0.0045, 5))).xf(P), layer)
    m.add('stone-cloth-cream', geo(sheet(lambda u, v: ((u - 0.5) * 0.15 + 0.012 * math.sin(9 * v), 0.232 - (0.11 * (2 * v - 1) ** 2 if v < 0.5 else 0.150 * (2 * v - 1) ** 1.3), 0.070 + 0.082 * v + 0.007 * math.sin(TAU * 1.6 * u + 2 * v)), 8, 8, 0.006)).xf(P), layer)


@cache
def turned_plate():
    """The rose behind a knocker."""
    return without(geo(turn(lathe([(0, 0), (0.108, 0), (0.110, 0.005), (0.098, 0.012), (0.086, 0.007), (0, 0.010)], 16), 'x', 90)), on_wall())


@cache
def hoop(r, thick, seg=22):
    """A ring hanging from its top at the origin, thicker where a hand takes it."""
    return geo(tube([(r * math.sin(TAU * k / seg), -r + r * math.cos(TAU * k / seg), 0) for k in range(seg + 1)], [thick * (1.0 + 0.45 * (0.5 - 0.5 * math.cos(TAU * k / seg)) ** 3) for k in range(seg + 1)], 8, caps=False))


# -- pipes

@cache
def pipe_length():
    """One clay length with its socket, a metre of it being 0.72 m of wall."""
    return without(geo(lathe([(0.050, 0), (0.0515, 0.604), (0.0705, 0.620), (0.0705, 0.702), (0.052, 0.720)], 12)), lambda P: False)


@cache
def pipe_foot():
    """The shoe: the pipe bends out from the wall over its splash stone, its lip thickened."""
    way = sculpt.curve([(0, 0.44, 0), (0, 0.26, 0), (0, 0.165, 0.028), (0, 0.115, 0.105), (0, 0.098, 0.150)], 2)
    return geo(join(tube(way, 0.051, 10), move(turn(lathe([(0.030, 0), (0.051, 0), (0.064, 0.010), (0.063, 0.028), (0.042, 0.030), (0, 0.002)], 10), 'x', 78), 0, 0.099, 0.138)))


@cache
def hopper():
    """The box at a pipe's head that the gutter empties into: a bell of clay with a rolled rim, hollow."""
    square = lambda r, y: [(r * (abs(math.cos(a)) ** 0.55) * math.copysign(1, math.cos(a)), y, 0.80 * r * (abs(math.sin(a)) ** 0.55) * math.copysign(1, math.sin(a))) for a in [TAU * k / 12 for k in range(12)]]
    return geo(loft([square(*p) for p in ((0.054, 0.0), (0.070, 0.045), (0.066, 0.065), (0.104, 0.160), (0.128, 0.184), (0.130, 0.206), (0.110, 0.206), (0.056, 0.080))]))


DRAIN = {'row-west': 'stone-lead', 'counting': 'stone-lead', 'schola': 'stone-lead', 'domus': 'stone-lead', 'insula-e': 'stone-lead'}      # the others' are old clay


@cache
def clamp(back=0.004, out=0.17, r=0.056):
    """A pipe's bracket: an iron strap round it where it stands out from the wall, its two ears nailed."""
    band = [((r + 0.003) * math.sin(a), 0, out + (r + 0.003) * math.cos(a)) for a in [math.pi * (k / 5 - 0.5) * 1.25 for k in range(6)]]
    way = [(-0.092, 0, back), (-0.062, 0, back), (-0.050, 0, back + 0.026), *band, (0.050, 0, back + 0.026), (0.062, 0, back), (0.092, 0, back)]
    flat = []
    for i, (x, _, z) in enumerate(way):
        a, b = way[max(0, i - 1)], way[min(len(way) - 1, i + 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        q = math.hypot(dx, dz) or 1
        nx, nz = -dz / q * 0.003, dx / q * 0.003
        flat.append([(x + nx, -0.024, z + nz), (x + nx, 0.024, z + nz), (x - nx, 0.024, z - nz), (x - nx, -0.024, z - nz)])
    return geo(join(loft(flat), *[move(turn(lathe([(0, 0), (0.0095, 0), (0, 0.007)], 5), 'x', 90), x, 0, back + 0.003) for x in (-0.077, 0.077)]))


@cache
def splash_stone(seed):
    """A flat stone under a shoe, hollowed by its water."""
    r = tkit.rng(('splash', seed))
    rim = [(0.235 * (1 + 0.16 * (r.random() - 0.5)) * math.cos(a), 0.205 * (1 + 0.16 * (r.random() - 0.5)) * math.sin(a)) for a in [TAU * k / 14 for k in range(14)]]
    rings = [[(x * q, y, 0.21 + z * q) for x, z in rim] for q, y in ((1.0, 0.0), (1.0, 0.030), (0.95, 0.046), (0.80, 0.048), (0.55, 0.026), (0.20, 0.018))]
    return without(geo(loft(rings)), lambda P: P[:, 1].max() < 1e-4)


@cache
def swan_neck():
    """What brings the rain from the gutter back to the wall, and the short end that enters the hopper; heights are the house's."""
    way = sculpt.curve([(0, 7.83, 0.435), (0, 7.70, 0.43), (0, 7.36, 0.13), (0, 7.10, 0), (0, 6.90, 0)], 4)
    return geo(join(tube(way, 0.050, 12), tube([(0, 4.20, 0), (0, 4.42, 0), (0, 4.46, 0)], 0.044, 12)))


@cache
def gutter_run():
    """A length of half-round gutter, 1.5 m, beaded along its lip, one end belled over the next."""
    def cut(q):
        out = [(0.068 * q * math.cos(a), 0.068 * q * math.sin(a)) for a in [math.pi + math.pi * k / 6 for k in range(7)]]
        lip = [(0.080 * q, 0.004), (0.082 * q, 0.016), (0.070 * q, 0.018), (0.060, 0.006)]
        inner = [(0.056 * math.cos(a), 0.056 * math.sin(a)) for a in [-math.pi * k / 4 for k in range(1, 4)]]
        return out + lip + inner
    r = tkit.rng('gutter')
    return geo(loft([[(x, y + (0.0 if x < 0.02 else 0.004 * (r.random() - 0.5)), z) for z, y in cut(q)] for x, q in ((0.0, 1.10), (0.055, 1.10), (0.060, 1.0), (1.51, 1.0))]))


@cache
def gutter_hook():
    return geo(tube([(0, 0.05, -0.20), (0, 0.045, -0.085)] + [(0, 0.0745 * math.sin(a), 0.0745 * math.cos(a)) for a in [math.pi + math.pi * k / 5 for k in range(6)]] + [(0, 0.022, 0.092)], 0.0065, 4))


def drains(m, name):
    """Clay pipes down a front in socketed lengths, each from a hopper under the string course to a shoe over a splash stone; by day the gutter at
    the eaves and the pipe that comes down from it, after hours a gutter of lead."""
    F, w, bays = detail.front_of(name)
    bw, r, out = w / len(bays), tkit.rng(('drains', name)), 0.17
    at = [w - 0.42] + ([bw * 4] if len(bays) > 4 and name != 'schola' else [])      # one to a house, and a second on the long row, where no washing hangs
    stuff = DRAIN.get(name, 'stone-clay-old')
    lengths, clamps, over, feet, stones = [], [[], []], [], [], [[], []]
    for n, u in enumerate(at):
        G = F @ place(u, 0, out, 1.2 * (r.random() - 0.5))
        lengths += [G @ shift(0, 0.42 + 0.72 * k, 0) for k in range(5)]
        clamps[n > 0] += [F @ shift(u, y + 0.06 * (r.random() - 0.5), 0) for y in (0.80, 2.24, 3.68)]
        feet.append(G)
        stones[tkit.h(name) % 2].append(F @ place(u, 0, 0.10, 8 * (r.random() - 0.5)))
        if name != 'schola':
            over.append(u)
    m.add(stuff, scatter(pipe_foot(), feet))
    m.add(stuff, scatter(hopper(), [G @ shift(0, 4.02, 0) for G in feet]))
    for k, mats in enumerate(stones):
        if mats:
            m.add(STONE, scatter(splash_stone(k), mats))
    m.add(stuff, scatter(pipe_length(), lengths))
    for back, mats in zip((0.033, 0.004), clamps):                       # at a corner the ears are on the quoins, which stand out
        if mats:
            m.add(IRON, scatter(clamp(back), mats))
    if over:
        m.add(stuff, scatter(swan_neck(), [F @ shift(u, 0, out) for u in over]), 'day')
        m.add(stuff, scatter(pipe_length(), [F @ shift(u, 4.46 + 0.72 * k, out) for u in over for k in range(4)]), 'day')
        m.add(IRON, scatter(clamp(-0.036), [F @ shift(u, y, 0) for u in over for y in (4.85, 5.72, 6.55)]), 'day')
    for layer, metal, y, z, a, b in (('day', 'stone-copper', 7.90, 0.625, -0.5, w + 0.5), ('night', 'stone-lead', 7.50, (0.5 if name != 'schola' else 0.0) + 0.43, -0.02, w + 0.02)):
        n = max(1, math.ceil((b - a) / 2.2))
        L = (b - a) / n
        m.add(metal, scatter(gutter_run(), [F @ shift(a + L * k, y + 0.012 * math.sin(2.3 * k), z) @ np.diag([L / 1.5, 1, 1, 1]) for k in range(n)]), layer)
        m.add(IRON, scatter(gutter_hook(), [F @ shift(a + 0.3 + (b - a - 0.6) * k / n, y + 0.012 * math.sin(2.3 * k), z) for k in range(n + 1)]), layer)
        m.add(metal, geo(join(*[move(turn(lathe([(0, 0), (0.074, 0), (0.074, 0.006), (0, 0.010)], 14), 'z', -90 * s), e, y, z) for s, e in ((-1, a), (1, b))])).xf(F), layer)


# -- what climbs

IVY = ((0.0, 0.0), (0.16, -0.05), (0.40, 0.10), (0.27, 0.30), (0.42, 0.62), (0.17, 0.62), (0.0, 1.0))
VINE = ((0.0, 0.0), (0.24, -0.10), (0.50, 0.16), (0.36, 0.34), (0.52, 0.66), (0.22, 0.72), (0.0, 1.0))
OVAL = ((0.0, 0.0), (0.17, 0.16), (0.27, 0.42), (0.20, 0.74), (0.0, 1.0))


@cache
def leaves(outline, count, seed, fold=0.32, droop=0.30, fan=1.0, under=True):
    """count leaves on one shoot, a metre long toward +y: each cut to its outline, folded on its rib and bent over at the tip."""
    r, V, L, C = tkit.rng(('leaves', outline, seed)), [], [], []
    for k in range(count):
        size = 0.62 + 0.22 * r.random()
        a = (k - (count - 1) / 2) * 52 * fan + 16 * (r.random() - 0.5)
        M = shift(0.05 * (r.random() - 0.5), 0.36 * (k % 2) * r.random() + 0.10 * (count - abs(2 * k - count + 1)) / count, 0.07 * (k % 3)) @ rot('z', -a) @ rot('x', 10 + 22 * (r.random() - 0.4)) @ rot('y', 40 * (r.random() - 0.5)) @ shift(0, 0.10, 0)
        bend = lambda x, y: (x * size, y * size, (fold * abs(x) - droop * y * y + 0.05) * size)
        n = len(outline)
        at = len(V)
        for s in (-1, 1):
            for x, y in outline:
                V.append((M @ np.array([*bend(s * x, y), 1.0]))[:3])
        for i in range(1, n - 1):                                       # each half a fan from the foot of its rib
            a_, b_ = i, i + 1
            L += [at + n, at + n + a_, at + n + b_] + [at, at + b_, at + a_]
            C += [3, 3]
        if not under:                                                   # on a wall it is only seen from in front
            continue
        wide = max(range(n), key=lambda i: outline[i][0])               # its underside, plainer: one face either side of the rib
        at = len(V)
        for s in (-1, 1):
            for x, y in (outline[0], outline[wide], outline[-1]):
                V.append((M @ np.array([*bend(s * x, y), 1.0]))[:3])
        L += [at, at + 1, at + 2, at + 3, at + 5, at + 4]
        C += [3, 3]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64))


WIDE = {IVY: 0.98, VINE: 1.12, OVAL: 0.56}                    # how wide its card is, a metre long: the site cuts the leaf out of it (finish.js, CUTOUT; paint.js says which leaf)
GREEN = {IVY: 'stone-sprig-ivy', VINE: 'stone-sprig-vine', OVAL: 'stone-sprig-laurel'}


def greens(outline):
    """A climber's paints, its old leaves' and its young ones'."""
    return GREEN[outline], GREEN[outline] + '-young'


def cards(Ms, wide, seed, shade=None, open_=0.92, out=(0, 0, 1), own=0.68, number=None):
    """Leaves on cards: through each 4x4 one card from its stalk (0) to its tip (+y), a metre long and wide across, its face to +z. A leaf takes the light own of
    it as it lies itself and for the rest as the mass it is of, whose way is out. number: which card each is, 0 to 63, where that is told by it."""
    r = np.random.default_rng(int(tkit.rng(('cards', seed)).random() * 2 ** 31))
    Ms, n = np.array(Ms), len(Ms)
    C = np.array([(-wide / 2, 0, 0, 1), (wide / 2, 0, 0, 1), (wide / 2, 1, 0, 1), (-wide / 2, 1, 0, 1)])
    V = np.einsum('nij,cj->nci', Ms, C)[:, :, :3].reshape(-1, 3)
    N = flora.unit(own * flora.unit(Ms[:, :3, 2]) + (1 - own) * np.broadcast_to(np.asarray(out, dtype=float), (n, 3)))
    K = np.zeros((n, 4))
    K[:, 0] = np.round((r.uniform(0.78, 1.0, n) if shade is None else np.asarray(shade)) * 31) * 8
    K[:, 1] = np.round(open_ * 15) * 17
    K[:, 2] = 128 + np.round((r.random(n) - 0.5) * 5) * 8
    K = np.repeat(K, 4, axis=0)
    K[:, 3] = np.tile(np.arange(4), n) + 4 * np.repeat(r.integers(0, 64, n) if number is None else np.asarray(number), 4)
    L = (np.arange(n)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).ravel()
    return flora.Leafage(V, L, np.repeat(N, 6, axis=0), np.clip(K, 0, 255)[L])


@cache
def patch(outline, seed, count=14, size=0.32, loose=1.3, open_=0.92, dim=1.0):
    """A climber's leaves as they cover a wall, a metre across, their faces to +z: laid like tiles, tips down (-y), each over the foot of the one below. One
    patch laid sixty times hides a wall. loose: how far they turn from it, each its own way. dim: how dark, for one that hangs behind others."""
    r, Ms, deep = tkit.rng(('patch', outline, seed)), [], []
    for k in range(count):
        a, d = 2.39996 * k + 0.5 * r.random(), 0.44 * math.sqrt((k + 0.5) / count)
        x, y, q = d * math.sin(a), d * math.cos(a), size * (0.80 + 0.40 * r.random())
        z = 0.02 + 0.05 * loose * r.random()
        Ms.append(shift(x, y + 0.5 * q, z) @ rot('z', 180 + 27 * r.gauss(0, 1)) @ rot('y', 13 * loose * r.gauss(0, 1)) @ rot('x', 10 + 8 * loose * r.gauss(0, 1)) @ np.diag([q, q, q, 1.0]))
        deep.append(dim * (0.46 + 0.54 * min(1.0, (z - 0.02) / (0.05 * loose))))      # the undermost lie in the others' shade
    return cards(Ms, WIDE[outline], ('patch', outline, seed), deep, open_)


@cache
def sprig(outline, seed, count=3, fan=1.0, size=0.72, open_=0.85):
    """count leaves on one shoot, a metre long toward +y, their faces to +z, each at a slant of its own."""
    r, Ms = tkit.rng(('sprig', outline, seed)), []
    for k in range(count):
        q = size * (0.82 + 0.36 * r.random())
        a = (k - (count - 1) / 2) * 52 * fan + 16 * (r.random() - 0.5)
        Ms.append(shift(0.05 * (r.random() - 0.5), 0.36 * (k % 2) * r.random() + 0.10 * (count - abs(2 * k - count + 1)) / count, 0.07 * (k % 3)) @ rot('z', -a) @ rot('x', 10 + 34 * (r.random() - 0.4)) @ rot('y', 56 * (r.random() - 0.5)) @ np.diag([q, q, q, 1.0]))
    return cards(Ms, WIDE[outline], ('sprig', outline, seed), None, open_)


def clothe(r, ways, height, gap, most, inside=lambda x, y: True, thin=0.32):
    """Where a climber's patches go: about its ways [[(x, y, z)]], no two nearer than gap, thin at its foot and ragged at its edge. [((x, y), how high, 0 to 1)]."""
    out = []
    for _ in range(most * 14):
        pts = ways[int(r.random() * len(ways))]
        t = r.random() ** 0.8 * (len(pts) - 1.001)
        i = int(t)
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        y = a[1] + (b[1] - a[1]) * (t - i)
        off = 0.05 + 0.17 * min(1.0, max(0.0, y / height))
        x, y = a[0] + (b[0] - a[0]) * (t - i) + r.gauss(0, off), y + r.gauss(0, 0.8 * off)
        high = min(1.0, max(0.0, y / height))
        if y < 0.30 or not inside(x, y) or high < 0.34 and r.random() < thin or any((x - u) ** 2 + (y - v) ** 2 < gap * gap for (u, v), _ in out):
            continue
        out.append(((x, y), high))
        if len(out) == most:
            break
    return out


@cache
def bract(seed):
    """Bougainvillea: three flowers, each three papery bracts, round and a little cupped, leaning together about a pale eye."""
    r, V, L = tkit.rng(('bract', seed)), [], []
    for f in range(3):
        c = np.array([0.34 * math.sin(2.1 * f + seed), 0.20 + 0.20 * r.random(), 0.34 * math.cos(2.1 * f + seed)])
        for k in range(3):
            a = TAU * k / 3 + f + 0.4 * r.random()
            d, s = np.array([math.sin(a), 0.75, math.cos(a)]), np.array([math.cos(a), 0.0, -math.sin(a)])
            leaf = [c, c + 0.17 * d + 0.20 * s, c + 0.36 * d + 0.17 * s + [0, 0.03, 0], c + 0.52 * d + [0, 0.02, 0], c + 0.36 * d - 0.17 * s + [0, 0.03, 0], c + 0.17 * d - 0.20 * s]
            for turn_ in ((0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5), (0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 5, 4)):      # both its faces: a sheet is drawn from one side
                b = len(V)
                V += leaf
                L += [b + i for i in turn_]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))


@cache
def rose_head():
    """A rose half blown: petals in three rounds, the outer ones turned back."""
    bud, V, L = lathe([(0, 0.0), (0.15, 0.12), (0.15, 0.36), (0, 0.44)], 7), [], []
    for n, size, lean, y in ((4, 0.40, 14, 0.02), (5, 0.52, 40, -0.02)):
        for k in range(n):
            P = rot('y', 360 * (k + 0.5 * (n == 5)) / n) @ shift(0, y, 0.10 * size) @ rot('x', lean) @ np.diag([size, size, size, 1.0])
            for way in (1, -1):
                b = len(V)
                V += [(P @ np.array([*p, 1.0]))[:3] for p in ((0, 0.52, -0.09), (0.10, 0, 0), (0.31, 0.60, 0.05), (0, 0.98, 0.20), (-0.31, 0.60, 0.05), (-0.10, 0, 0))]
                L += [i for c in range(1, 5) for i in ((b, b + c, b + c + 1) if way > 0 else (b, b + c + 1, b + c))]
    petals = tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))
    return tkit.merge([geo(bud), petals])


@cache
def grapes():
    """A bunch, hanging from the origin."""
    berry, at, r = geo(lathe([(0, -0.5), (0.5, 0.0), (0, 0.5)], 6)), [], tkit.rng('grapes')
    for k in range(13):
        t = k / 12
        q = 0.30 * math.sin(math.pi * min(1.0, 0.25 + 0.80 * t)) + 0.02
        at.append(place(q * math.sin(2.4 * k), -0.12 - 0.80 * t, q * math.cos(2.4 * k), 60 * k, 0.25 + 0.03 * r.random()))
    return tkit.merge([berry.xf(M) for M in at])


def facing(p, along, out, size):
    """The 4x4 that lays a shoot at p, growing along one way, its leaves' faces turned to another."""
    y = np.array(along, dtype=np.float64)
    y /= np.linalg.norm(y)
    z = np.array(out, dtype=np.float64)
    z -= y * (z @ y)
    z /= np.linalg.norm(z)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z) * size, y * size, z * size, p
    return M


KIND = {'row-west-1': 'vine', 'row-west-2': 'bougainvillea', 'counting-3': 'ivy', 'bakery-4': 'rose', 'schola-5': 'ivy'}


# A climber the wall shows through: how many gaps, how wide to each side, one patch in how many hangs behind, how large a leaf, how dark the darker half of the rest.
BROKEN = {'domus-20': (3, 0.30, 5, 0.27, 0.84), 'row-west-1': (6, 0.34, 6, 0.25, 0.84)}

UNDER, OVER = 3.42, 3.96          # an awning is hung at 3.80 and sags, and the wind (src/world/village/wind.js) lifts it 0.103 at most: what climbs beside it ends at the one, or goes on from the other


def awned(name):
    """[(u, u)]: where a front has an awning on it by day (buildings.house), and a hand to each side."""
    if name not in layout.HOUSES:
        return []
    w, _, _, _, _, bays, more = layout.HOUSES[name]
    bw = w / len(bays)
    return [(bw * i + 0.13, bw * (i + 1) - 0.13) for i in more.get('awnings', ())]


def ivy(m, name, u0, u1, height, count, seed, lean=0.0):
    """A climber on a front between u0 and u1: a vine, an ivy, a rose or a bougainvillea. Two stems wind up from one root and fork; the leaves are
    thin at the foot and thick at the head, where shoots lean out from the wall and hang. Under an awning it is cut back below the cloth; one that is
    taller goes up behind the cloth's edge, bare, and is in leaf again over it."""
    F, w, _ = detail.front_of(name)
    cloths, back = awned(name), np.linalg.inv(F)
    cut = height < OVER and any(a < u1 + 0.5 and u0 - 0.5 < b for a, b in cloths)
    if cut:
        height = min(height, UNDER - 0.17)

    def meets(V):
        return any(((V[:, 0] > a) & (V[:, 0] < b)).any() and V[:, 1].max() > UNDER and V[:, 1].min() < OVER for a, b in cloths)

    def clear(g, mats):
        """Those of the pieces that meet no cloth, nor, on a plant cut back, the people under it."""
        out = []
        for M in mats if cloths else ():
            V = (g.V @ M[:3, :3].T + M[:3, 3]) @ back[:3, :3].T + back[:3, 3]
            if not meets(V) and not (cut and ((V[:, 1] < 2.2) & (V[:, 2] > 0.30)).any()):
                out.append(M)
        return out if cloths else mats

    def behind(pts):
        """A stem's points, close to the wall where it passes a cloth."""
        p = np.array(pts, dtype=np.float64)
        if not cloths or not meets(p):
            return pts
        ys = np.unique(np.concatenate([p[:, 1], [UNDER - 0.12, UNDER, OVER, OVER + 0.12]]))
        ys = ys[(ys >= p[0, 1]) & (ys <= p[-1, 1])]
        return [(float(np.interp(y, p[:, 1], p[:, 0])), float(y), -0.004 if UNDER <= y <= OVER else float(np.interp(y, p[:, 1], p[:, 2]))) for y in ys]
    kind = KIND.get('%s-%d' % (name, seed), 'ivy')
    r, wide, mid = tkit.rng(('climb', name, seed)), u1 - u0, (u0 + u1) / 2
    ways = []                                                       # (points, thickness, how far up the plant it starts)
    for k in range(2):
        s = -1 if k else 1
        pts = [(mid + s * (0.05 + 0.10 * math.sin(3.3 * t + 2.2 * k)) + s * wide * 0.20 * t + lean * t + 0.05 * (r.random() - 0.5), 0.02 + height * (0.80 + 0.08 * k) * t, 0.135 - 0.075 * min(1, 5 * t) + 0.012 * math.sin(9 * t)) for t in spread(0, 1, 7)]
        ways.append((pts, 0.036 - 0.006 * k, 0.0))
    for k in range(9):
        pts, _, _ = ways[k % 2]
        i = 2 + int(5 * (k / 9) ** 0.8)
        a, s, reach = pts[min(i, 6)], (-1 if (k // 2) % 2 else 1), wide * (0.42 + 0.40 * r.random())
        t0 = min(i, 6) / 7
        tip = (min(w - 0.10, max(0.10, a[0] + s * reach)), min(height * 1.02, a[1] + height * (0.10 + 0.14 * r.random())), 0.07)
        lean_out = 0.13 if cut or tip[1] >= 3.9 else 0.32               # after hours a storey stands out over it; cut back, its shoots are where people's heads are
        bend = ((a[0] + tip[0]) / 2, a[1] + 0.25 * (tip[1] - a[1]), 0.06)
        end = [tip] if k < 5 else [tip, (tip[0] + s * 0.06, tip[1] + 0.02, 0.75 * lean_out), (tip[0] + s * 0.09, tip[1] - 0.30 - 0.25 * r.random(), lean_out)]      # the highest hang out over the front
        ways.append((sculpt.curve([a, bend, *end], 2), 0.015, t0))
    ways = ways[:2] + [way for way in ways[2:] if not cloths or not meets(np.array(way[0]))]
    m.add('stone-bark', [geo(tube(p, sculpt.along([q, q * 0.75, q * 0.35], len(p)), 5 if q > 0.02 else 3, caps=False)).xf(F) for p, q in [(behind(p) if k < 2 else p, q) for k, (p, q, _) in enumerate(ways)]])
    outline = {'vine': VINE, 'ivy': IVY}.get(kind, OVAL)
    laid, edge, bloom = [[], []], [[], []], []
    across = {'vine': 0.56, 'ivy': 0.44}.get(kind, 0.46)
    where = clothe(r, [p for p, _, _ in ways], height, 0.43 * across, int(36 + 0.15 * count), lambda x, y: (u0 + 0.16 if wide < 0.6 else 0.16) < x < w - 0.16, {'ivy': 0.05}.get(kind, 0.25))
    where = [it for it in where if any(0 < math.dist(it[0], o[0]) < 1.1 * across for o in where) and min(math.dist(it[0], q[:2]) for way, _, _ in ways for q in sculpt.curve(way, 3)) < 0.68 * across]      # none hangs by itself off its stems
    gaps, wide_gap, rear_of, leaf_, dark_ = [], 0.0, 3, 0.32, 1.0
    if '%s-%d' % (name, seed) in BROKEN:
        many, wide_gap, rear_of, leaf_, dark_ = BROKEN['%s-%d' % (name, seed)]
        for at, high in sorted(where, key=lambda it: math.sin(91.7 * it[0][0] + 57.3 * it[0][1])):
            if len(gaps) < many and high > 0.22 and all(math.dist(at, g) > 2.4 * wide_gap for g in gaps):
                gaps.append(at)
        where = [it for it in where if all(math.dist(it[0], g) > wide_gap for g in gaps)]
    rear = []
    for n, ((x, y), high) in enumerate(where):
        if gaps and n % rear_of == 0:
            rear.append(F @ facing((x, y, 0.006), (0.22 * r.gauss(0, 1), 1.0, 0.0), (0.13 * r.gauss(0, 1), 0.10, 1.0), across))
            continue
        low = y < (2.30 if cut else 1.95)                                           # beside a passer-by it keeps to the wall
        lift = 0.0 if low or r.random() < 0.6 else 0.04 + 0.12 * high * r.random()  # higher up some hangs out over the rest
        q = across * (0.84 + 0.36 * r.random()) * (0.86 if low else 1.0)
        laid[r.random() < (0.50 if gaps else 0.34)].append(F @ facing((x, y, 0.018 + lift), (0.22 * r.gauss(0, 1), 1.0, -0.30 * (lift > 0)), (0.13 * r.gauss(0, 1), 0.10 + 2.0 * lift, 1.0), q))
        if high > 0.34 and kind != 'ivy':
            for _ in range({'vine': 1, 'rose': 1, 'bougainvillea': 3}[kind]):
                if r.random() < {'vine': 0.22, 'rose': 0.62, 'bougainvillea': 0.50}[kind]:
                    bloom.append(np.array([x + 0.13 * r.gauss(0, 1), y + 0.12 * r.gauss(0, 1), (0.03 if cut and low else 0.075) + lift + (0.0 if low else 0.05 * r.random())]))
    for pts, _, _ in ways[2:]:                                          # and thin runners past its edge
        for t in (0.62, 0.84, 0.99):
            p = np.array(pts[int(t * (len(pts) - 1))]) + np.array([0.06 * r.gauss(0, 1), 0.06 * r.gauss(0, 1), 0.02])
            if (u0 if wide < 0.6 else 0.1) < p[0] < w - 0.1 and p[1] > 0.3:
                edge[r.random() < 0.6].append(F @ facing(p, (0.8 * r.gauss(0, 1), -0.4 + 0.5 * r.gauss(0, 1), 0.10), (0.2 * r.gauss(0, 1), 0.3, 1.0), 0.40 * across))
    def put(colour, g, mats):
        mats = clear(g, mats)
        if mats:
            m.add(colour, scatter(g, mats))

    put(greens(outline)[0], patch(outline, 2, size=leaf_, dim=0.42), rear)
    for k, green in enumerate(greens(outline)):
        put(green, patch(outline, k, size=leaf_), laid[k][::2] if gaps else laid[k])
        put(green, patch(outline, k + 3, size=leaf_, dim=dark_), laid[k][1::2] if gaps else [])
        put(green, sprig(outline, 0), edge[k])
    if not bloom:
        return
    if kind == 'vine':
        put('stone-fruit-plum', grapes(), [F @ place(*p, r.random() * 360, 0.19 + 0.07 * r.random()) for p in bloom])
    elif kind == 'rose':
        half = len(bloom) // 3
        for colour, some in (('stone-petal-red', bloom[half:]), ('stone-fruit-rose', bloom[:half])):
            put(colour, rose_head(), [F @ flora.outward(p, (r.gauss(0, 0.5), 0.25 + r.gauss(0, 0.3), 1.0), 0.090 + 0.050 * r.random(), r.random() * TAU) for p in some])
    else:
        for k in range(2):
            put('stone-bract', bract(k), [F @ flora.outward(p, (r.gauss(0, 0.5), 0.1 + r.gauss(0, 0.4), 1.0), 0.18 + 0.07 * r.random(), r.random() * TAU) for p in bloom[k::2]])


# -- by day: the upper windows

@cache
def sill(w):
    return without(geo(join(bar([(-0.10, -0.002), (0.03, 0.0), (0.138, -0.016), (0.150, -0.030), (0.148, -0.070), (0.126, -0.080), (0.120, -0.066), (0.085, -0.066), (0.076, -0.115), (-0.05, -0.115)], spread(-w / 2 - 0.17, w / 2 + 0.17, 5), 'x', 0.008, 11),
                            *[move(scroll_bracket(0.105, 0.20, 0.10, False), s * (w / 2 + 0.03), -0.112, 0) for s in (-1, 1)])), on_wall(-0.045))


@cache
def hood(w, kind):
    """Over a window: a moulded shelf (0), or a flat arch of bricks on edge (1)."""
    if kind == 0:
        return without(geo(bar([(-0.10, 0.0), (0.030, 0.0), (0.040, 0.010), (0.040, 0.105), (0.070, 0.118), (0.090, 0.150), (0.135, 0.162), (0.140, 0.196), (0.04, 0.216), (-0.05, 0.218)], spread(-w / 2 - 0.19, w / 2 + 0.19, 5), 'x', 0.007, 12)), on_wall(-0.045))
    n, out = 11, []
    for k in range(n):
        a = (k - (n - 1) / 2) / ((n - 1) / 2)
        x = a * (w / 2 + 0.045)
        q, hi = 0.040, 0.225 + (0.055 if k == n // 2 else 0.0) + 0.012 * math.sin(5 * k)
        lean = 0.075 * a
        out.append(prism([(x - q, 0.004), (x + q, 0.004), (x + q + lean + 0.006, hi), (x - q + lean - 0.006, hi)], -0.08, 0.016 + 0.010 * (k % 3) / 2 + (0.018 if k == n // 2 else 0), 'z'))
    return without(geo(join(*out)), on_wall(-0.045))


@cache
def reveal(w, h):
    """The wooden frame set back in the opening."""
    f = 0.052
    return geo(join(*[block(s * w / 2 - (f if s > 0 else 0), s * w / 2 + (f if s < 0 else 0), 0, h, -0.20, -0.125, bevel=0) for s in (-1, 1)], block(-w / 2 + f, w / 2 - f, h - f, h, -0.20, -0.13, bevel=0), block(-w / 2 + f, w / 2 - f, 0.0, f * 0.8, -0.205, -0.12, bevel=0)))


@cache
def lattice(w, h):
    """A light of thin laths, crossed and pinned, one of them broken short."""
    out = []
    for s in (-1, 1):
        for k in range(-4, 5):
            a, b = clipped((k * w * 0.245, h / 2), (s * 0.70, 0.72), (-w / 2 + 0.04, 0.04), (w / 2 - 0.04, h - 0.04))
            if a is None:
                continue
            if s > 0 and k == 1:
                b = tuple(a[i] + 0.44 * (b[i] - a[i]) for i in (0, 1))
            out.append(move(turn(block(0, math.hypot(b[0] - a[0], b[1] - a[1]), -0.013, 0.013, 0.004 * s - 0.004, 0.004 * s + 0.004, bevel=0), 'z', math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), (0, 0, 0)), a[0], a[1], -0.165))
    return geo(join(*out))


@cache
def shutter(kind, wide, high, fine=True):
    """One leaf from its hinge at x = 0: louvred (0), louvred with a slat gone and one slipped (1), boarded (2), or panelled (3)."""
    out, q = [], 0.062
    if kind == 2:
        x = 0.0
        for k, share in enumerate((0.30, 0.37, 0.33)):
            out.append(block(x + 0.002, x + wide * share - 0.002, 0.006 * (k == 1), high - 0.004 * k, -0.016, 0.016, bevel=0.005))
            x += wide * share
        out += [block(0.03, wide - 0.03, y, y + 0.085, s * 0.016 - 0.012, s * 0.016 + 0.012, bevel=0.005) for y in (0.17, high - 0.27) for s in (1, -1)]
        out.append(move(turn(block(0, math.hypot(wide - 0.10, high - 0.55), -0.035, 0.035, -0.026, -0.006, bevel=0.005), 'z', math.degrees(math.atan2(high - 0.55, wide - 0.10)), (0, 0, 0)), 0.05, 0.27, 0))
        return geo(join(*out))
    for a, b, c, d in ((0, q, 0, high), (wide - q, wide, 0, high), (q, wide - q, 0, q * 1.35), (q, wide - q, high - q, high), (q, wide - q, high * 0.47, high * 0.47 + q * 0.9)):
        out.append(block(a, b, c, d, -0.019, 0.019, bevel=0.005 if fine else 0))
    fields = ((q * 1.35, high * 0.47), (high * 0.47 + q * 0.9, high - q))
    for n, (lo, hi) in enumerate(fields):
        if kind == 3:
            out.append(block(q, wide - q, lo, hi, -0.006, 0.006, bevel=0))
            out += [prism([(q + 0.035, lo + 0.035), (wide - q - 0.035, lo + 0.035), (wide - q - 0.035, hi - 0.035), (q + 0.035, hi - 0.035)], min(0.0, s * 0.017), max(0.0, s * 0.017), 'z', 0.010) for s in (-1, 1)]
            continue
        out.append(block(q - 0.004, wide - q + 0.004, lo, hi, -0.003, 0.003, bevel=0))      # nobody sees through from the street, whichever way the leaf is turned
        count = 7
        for k in range(count):
            if kind == 1 and n == 1 and k == 2:
                continue
            slat = turn(block(q - 0.004, wide - q + 0.004, -0.0055, 0.0055, -0.040, 0.040, bevel=0), 'x', -42)
            if kind == 1 and n == 1 and k == 4:
                turn(slat, 'z', -7)
            out.append(move(slat, 0, lo + (hi - lo) * (k + 0.5) / count - (0.012 if kind == 1 and n == 1 and k == 4 else 0), 0))
    return geo(join(*out))


@cache
def shutter_iron(wide, high, back):
    """Two strap hinges that pass round the leaf, their pintles, and a ring to draw it by."""
    out = []
    for y in (0.215, high - 0.225):
        out.append(prism([(-0.004, y - 0.019), (wide * 0.60, y - 0.011), (wide * 0.66, y - 0.022), (wide * 0.76, y), (wide * 0.66, y + 0.022), (wide * 0.60, y + 0.011), (-0.004, y + 0.019)], -back, back, 'z'))
        out.append(move(lathe([(0.012, -0.036), (0.012, 0.038), (0, 0.054)], 6), -0.008, y, 0))
    out.append(move(geo_ring(0.030, 0.0042), wide - 0.032, high * 0.55, back + 0.004))
    return geo(join(*out))


def geo_ring(r, thick):
    return tube([(r * math.sin(TAU * k / 7), -r + r * math.cos(TAU * k / 7), 0) for k in range(8)], thick, 3, caps=False)


@cache
def stay():
    """The iron catch in the wall that holds a shutter back."""
    return geo(join(tube(sculpt.curve([(0, 0, -0.04), (0, 0, 0.045), (0, 0.004, 0.066), (0, 0.040, 0.070), (0.004, 0.062, 0.078)], 2), 0.0055, 4), move(turn(lathe([(0, 0), (0.018, 0), (0, 0.007)], 7), 'x', 90), 0, 0, 0.001)))


def sheet(f, nu, nv, thick=0.012):
    """A cloth: f(u, v) gives each of its points, u across it and v down it."""
    bm = bmesh.new()
    g = [[bm.verts.new(f(i / nu, k / nv)) for k in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for k in range(nv):
            bm.faces.new((g[i][k], g[i + 1][k], g[i + 1][k + 1], g[i][k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return tkit.thicken(bm, thick)


@cache
def blanket(seed):
    """Bedding over a sill at y = 0 to air: doubled over the ledge, it breaks at the edge and falls in folds that widen to its hem. (cloth, its stripes)"""
    r = tkit.rng(('blanket', seed))
    wide, inner, fall = 0.60 + 0.10 * r.random(), 0.26, 0.56 + 0.16 * r.random()
    p, q = 6 * r.random(), 2.3 + 0.8 * r.random()

    def f(u, v, off=0.0):
        s, x = v * (inner + fall), (u - 0.5) * wide
        hang = max(0.0, s - inner)
        deep = min(1.0, hang / 0.22)
        fold = (0.021 * math.sin(TAU * q * u + p) + 0.010 * math.sin(TAU * 2.1 * q * u + 2 * p)) * deep
        if s < inner:
            return (x * (1 + 0.02 * math.sin(9 * v)), 0.014 + 0.007 * math.sin(TAU * 1.4 * u + p) + off, -0.10 + s + 0.004)
        round_ = 0.022 * (1 - math.exp(-hang / 0.02))
        return (x * (1.0 - 0.07 * deep) + 0.03 * deep * math.sin(3 * u + p) + 0.02 * hang, 0.014 - hang + round_ * 0.3 + 0.020 * math.sin(TAU * 0.8 * u + p) * v * deep, 0.158 + round_ + fold + 0.028 * hang + off)
    marks = [sheet(lambda u, v, a=a, b=b: f(u, a + (b - a) * v, 0.0035), 14, 1, 0.003) for a, b in ((0.80, 0.845), (0.865, 0.88), (0.60, 0.615))]
    return geo(sheet(f, 14, 11)), geo(join(*marks))


@cache
def bird_cage():
    """A wicker cage on a hook, domed, with a perch: (wicker, hook and pan, the bird)."""
    ribs = [tube(sculpt.curve([(0.100 * math.sin(a), -0.36, 0.100 * math.cos(a)), (0.110 * math.sin(a), -0.27, 0.110 * math.cos(a)), (0.100 * math.sin(a), -0.16, 0.100 * math.cos(a)), (0.052 * math.sin(a), -0.085, 0.052 * math.cos(a)), (0, -0.07, 0)], 2), 0.0030, 3, caps=False) for a in [TAU * k / 12 for k in range(12)]]
    hoops = [move(turn(tube([(q * math.sin(TAU * k / 14), q * math.cos(TAU * k / 14), 0) for k in range(15)], 0.0038, 4, caps=False), 'x', 90), 0, y, 0) for q, y in ((0.111, -0.262), (0.102, -0.165))]
    pan = lathe([(0, -0.375), (0.108, -0.375), (0.112, -0.355), (0.104, -0.352), (0, -0.365)], 14)
    hook = tube(sculpt.curve([(0, -0.07, 0), (0, -0.03, 0), (0.014, -0.012, 0), (0, 0.004, 0), (-0.012, -0.010, 0)], 3), 0.0035, 4)
    bird = join(ball(0.024, (0, 0, 0), 1, (0.85, 0.95, 1.35)), ball(0.0145, (0, 0.024, 0.024), 1), move(turn(tkit.cone(0.005, 0.016, (0, 0, 0), 5), 'x', 90), 0, 0.024, 0.036), prism([(-0.008, -0.028), (0.008, -0.028), (0.011, -0.075), (-0.011, -0.075)], -0.004, 0.002, 'y'))
    return geo(join(*ribs, *hoops, tube([(-0.105, -0.27, 0), (0.105, -0.27, 0)], 0.0035, 4))), geo(join(pan, hook)), geo(move(bird, 0.02, -0.242, 0))


@cache
def jug():
    return geo(join(lathe([(0, 0), (0.046, 0), (0.050, 0.010), (0.078, 0.060), (0.092, 0.120), (0.080, 0.178), (0.046, 0.215), (0.038, 0.250), (0.044, 0.285), (0.054, 0.298), (0.048, 0.302), (0.032, 0.280), (0.028, 0.24), (0, 0.22)], 18), tube(sculpt.curve([(0.040, 0.284, 0), (0.088, 0.296, 0), (0.112, 0.235, 0), (0.084, 0.160, 0)], 3), 0.0095, 6)))


@cache
def bowl():
    return geo(lathe([(0, 0), (0.038, 0), (0.040, 0.010), (0.078, 0.036), (0.100, 0.066), (0.096, 0.070), (0.070, 0.044), (0.030, 0.022), (0, 0.020)], 18))


@cache
def bunch(seed):
    """Herbs tied and hung heads down from the origin: stalks and a knot of twine."""
    r = tkit.rng(('bunch', seed))
    stalks = [tube([(0.014 * math.sin(a), 0.02 + 0.02 * r.random(), 0.014 * math.cos(a)), (0.008 * math.sin(a), -0.05, 0.008 * math.cos(a)), (0.05 * math.sin(a), -0.17, 0.05 * math.cos(a))], 0.0028, 3) for a in [TAU * (k + 0.5 * r.random()) / 9 for k in range(9)]]
    return geo(join(*stalks, lathe([(0, -0.062), (0.016, -0.060), (0.018, -0.050), (0.016, -0.040), (0, -0.038)], 8), tube([(0, -0.045, 0.01), (0.004, 0.03, 0.004), (0, 0.10, 0)], 0.0022, 3)))


def window_roman(m, M, o, thick=0.4, layer='day', shutters=True, seed=0):
    """An upper window by day: a dripping sill on scrolls, a hood, a wooden frame deep in the reveal, shutters on their hinges in the house's
    colours, no two hung alike, and what the people inside have put out."""
    if m.name not in HOUSES:
        return was['window_roman'](m, M, o, thick, layer, shutters, seed)
    name, face, _, k = seed
    w, h, front = o['w'], round(o['y1'] - o['y0'], 3), face == 'front'
    r, G = tkit.rng(('wr', seed)), M @ shift(o['u'], o['y0'], 0)
    if (name, face) in HIDDEN:
        return keep(m, layer, 'stone-wood-grey', slab(w, h), G @ shift(0, 0, -0.07))      # boarded up
    put = lambda mat, g, at=np.eye(4): keep(m, layer, mat, g, G @ at)
    has = SILLS[name][k] if front and k < len(SILLS[name]) else None
    put(STONE, sill(w))
    brick = tkit.h((name, face, k, 'hood')) % 3 == 0
    put('stone-brick' if brick else STONE, hood(w, int(brick)), shift(0, h, 0))
    put('stone-chamber', slab(w, h), shift(0, 0, -thick))
    put('stone-wood-worn', reveal(w, h))
    if front and (name, k) == ('smithy', 1):
        put('stone-plaster-rose', lining(w, h))
    if r.random() < 0.3 and has != 'cage':
        put('stone-wood-worn', lattice(w, h))
    else:
        put(r.choice(('stone-cloth-cream', 'stone-cloth-ochre', 'stone-cloth-red')), curtain(w * 0.46, h - 0.10, int(r.random() * 2)), shift((-0.24 if r.random() < 0.5 else 0.24) * w, h - 0.05, -0.235))
        put(IRON, geo_rod(w), shift(0, h - 0.055, -0.235))
    if shutters:
        kind, colour = (0, 1, 0, 2, 0, 0, 1, 3)[tkit.h((name, face, k)) % 8], PAINT[name][k % len(PAINT[name])]
        # With something on the sill they stand open; else most are drawn to against the sun, or one of the two is.
        ways = r.choice(((0, 4), (3, 16), (26, 0), (0, 0), (52, 9), (6, 30))) if has else r.choice(((179, 179), (179, 172), (179, 179), (178, 6), (3, 179), (150, 160), (179, 128), (24, 2)))
        leaf, tall = round(w / 2 + 0.031, 3), round(h + 0.075, 3)
        for s, swing in zip((-1, 1), ways):
            L = shift(s * (w / 2 + 0.035), 0.004, 0.052) @ rot('y', -s * swing) @ np.diag([s, 1.0, 1.0, 1.0])
            put(colour, shutter(kind if front else kind % 2, leaf, tall, front), L)
            if front:
                put(IRON, shutter_iron(leaf, tall, 0.031 if kind == 2 else 0.0225), L)
            if swing < 10 and front:
                put(IRON, stay(), shift(s * (w / 2 + 0.035 + w * 0.36), -0.045, 0.0))
    if has == 'blanket':
        cloth, marks = blanket(0)
        c, d = (('stone-cloth-blue', 'stone-cloth-cream'), ('stone-cloth-red', 'stone-cloth-ochre'), ('stone-cloth-cream', 'stone-cloth-blue'), ('stone-cloth-ochre', 'stone-cloth-red'))[tkit.h((name, k)) % 4]
        at = place(0.10 * (1 if k % 2 else -1), 0, 0, 0, (0.88 + 0.26 * r.random(), 0.80 + 0.45 * r.random(), 1.0))
        put(c, cloth, at)
        put(d, marks, at)
    elif has == 'jug':
        put(('stone-glaze-honey', 'stone-glaze-green', 'stone-glaze-blue')[k % 3], jug(), place(-0.16, -0.004, 0.055, 30))
        put('stone-glaze-red', bowl(), place(0.10, -0.006, 0.05, 0, 0.9))
        put('stone-fruit-gold', ball_(0.036), shift(0.085, 0.045, 0.06))
        put('stone-fruit-green', ball_(0.034), shift(0.130, 0.046, 0.045))
    elif has == 'cage':
        for mat, g in zip(('stone-wicker', IRON, 'stone-petal-gold'), bird_cage()):
            put(mat, g, place(0.10, h - 0.055, 0.075, 0, 1.18))
        put(IRON, geo_arm(), shift(0.10, h - 0.05, 0))
    elif has == 'herbs':
        for x, s, t in ((-0.30, 1.0, 0), (-0.13, 0.84, 1), (0.06, 1.1, 0), (0.24, 0.9, 1)):
            H = place(x, h - 0.09, 0.065, 70 * x * 10, s)
            put('stone-straw' if t else 'stone-leaf-olive', bunch(t), H)
            for j in range(3):
                put(('stone-leaf-box', 'stone-leaf-olive')[t], leaves(OVAL, 4, 5, 0.32, 0.1, 0.5), H @ place(0, -0.09, 0, 120 * j) @ rot('x', 164) @ np.diag([0.20, 0.20, 0.20, 1.0]))
        put(IRON, geo_rod(w), shift(0, h - 0.055, 0.065))


@cache
def slab(w, h):
    return geo(block(-w / 2, w / 2, 0, h, -0.02, 0.04, bevel=0))


@cache
def ball_(r):
    return geo(ball(r, (0, 0, 0), 1))


@cache
def geo_rod(w):
    return geo(tube([(-w / 2, 0, 0), (0, -0.004, 0), (w / 2, 0, 0)], 0.007, 6))


@cache
def geo_arm():
    """A hook out from the wall to hang a cage by."""
    return geo(tube(sculpt.curve([(0, 0.02, -0.06), (0, 0.024, 0.045), (0, 0.004, 0.082), (0, 0.012, 0.094)], 3), 0.0055, 5))


@cache
def curtain(wide, fall, seed):
    r = tkit.rng(('curtain', seed))
    p = 6 * r.random()
    return geo(sheet(lambda u, v: ((u - 0.5) * wide * (1 - 0.16 * v), -fall * v, (0.022 + 0.008 * v) * math.sin(TAU * 3.5 * u + p + 0.7 * v)), 17, 2, 0.006))


FLOWERS = ('stone-petal-red', 'stone-petal-white', 'stone-fruit-rose', 'stone-petal-violet', 'stone-petal-gold')


@cache
def posy(seed):
    """A head of small flowers, five of five petals each, about a stalk that rises from the origin: (petals, their eyes)."""
    r, V, L, eyes = tkit.rng(('posy', seed)), [], [], []
    for f in range(5):
        a, t = TAU * f / 4 + 0.5 * r.random(), 0.0 if f == 4 else 0.75 + 0.25 * r.random()
        n = np.array([math.sin(a) * math.sin(t), math.cos(t), math.cos(a) * math.sin(t)])
        c = np.array([0, 0.70, 0]) + n * 0.27
        s = np.cross(n, [0.3, 0.1, 0.9])
        s /= np.linalg.norm(s)
        q = np.cross(n, s)
        b = len(V)
        V.append(c - n * 0.03)
        for k in range(10):
            d = s * math.cos(TAU * k / 10) + q * math.sin(TAU * k / 10)
            V.append(c + d * (0.20 if k % 2 == 0 else 0.10) + n * (0.045 if k % 2 == 0 else 0.0))
        L += [i for k in range(10) for i in (b, b + 1 + k, b + 1 + (k + 1) % 10)]
        b = len(V)
        V += V[b - 11:b]                                                # and its underside, for a window seen from the street
        L += [i for k in range(0, 10, 2) for i in (b, b + 1 + (k + 2) % 10, b + 1 + k)]
        eyes.append(place(*(c - n * 0.005), 0, 0.042))
    eye = without(geo(lathe([(0, 0), (1, 0), (0, 0.9)], 4)), lambda P: P[:, 1].max() < 1e-4)
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64)), tkit.merge([eye.xf(M) for M in eyes])


@cache
def flower_pot(kind):
    """A pot a hand across: a plain one with a rolled rim (0), a squat one with a waist (1)."""
    if kind:
        return geo(lathe([(0, 0), (0.062, 0), (0.070, 0.012), (0.098, 0.060), (0.094, 0.110), (0.108, 0.128), (0.108, 0.142), (0.092, 0.142), (0.086, 0.118), (0, 0.112)], 18))
    return geo(lathe([(0, 0), (0.066, 0), (0.068, 0.008), (0.086, 0.118), (0.099, 0.122), (0.103, 0.132), (0.101, 0.158), (0.088, 0.160), (0.084, 0.130), (0, 0.126)], 18))


def planted(add, at, size, colour, seed, heads=4):
    """What grows in a pot or a length of box: leaves all round, some hanging, and heads of flower over them."""
    r = tkit.rng(('planted', seed))
    for k in range(6):
        a = TAU * (k + 0.6 * r.random()) / 6
        up = 0.75 if k % 3 else 0.05
        add('stone-leaf-box', leaves(OVAL, 4, k % 2, 0.30, 0.35), at @ facing((0.05 * size * math.sin(a), 0, 0.05 * size * math.cos(a)), (math.sin(a), up, math.cos(a)), (0.2 * math.sin(a), 1.0, 0.2 * math.cos(a)), size * (0.80 + 0.35 * r.random())))
    for k in range(heads):
        a, d = TAU * (k + 0.5 * r.random()) / max(1, heads), 0.16 + 0.26 * r.random()
        P = at @ facing((d * size * 0.6 * math.sin(a), 0.10 * size, d * size * 0.6 * math.cos(a)), (0.55 * math.sin(a), 1.0, 0.55 * math.cos(a) + 0.12), (0, 0.1, 1), size * (0.72 + 0.35 * r.random()))
        petals, eyes = posy(k % 2)
        add(colour, petals, P)
        if k % 2 == 0:
            add('stone-petal-gold' if colour != 'stone-petal-gold' else 'stone-petal-red', eyes, P)


def sill_pots(m, name, ys, seed):
    """Pots of flowers on the sills that have them, by day."""
    F, w, bays = detail.front_of(name)
    for i, what in enumerate(SILLS[name]):
        if what != 'pots':
            continue
        r = tkit.rng(('pots', name, i))
        for j, x in enumerate((-0.27, 0.02, 0.29)):
            if j == 1 and r.random() < 0.4:
                continue
            P = F @ place(w * (i + 0.5) / len(bays) + x + 0.03 * r.random(), ys - 0.006, 0.025, r.random() * 360, 0.92 + 0.2 * r.random())
            keep(m, 'day', ('stone-clay', 'stone-glaze-green', 'stone-clay', 'stone-glaze-blue')[(i + j) % 4], flower_pot((i + j) % 2), P)
            keep(m, 'day', 'stone-soot', soil(), P @ shift(0, 0.128 if (i + j) % 2 == 0 else 0.114, 0))
            planted(lambda mat, g, M: keep(m, 'day', mat, g, M), P @ shift(0, 0.125, 0), 0.20, FLOWERS[(i * 2 + j) % 5], (name, i, j))
    lay(m)


@cache
def soil():
    return geo(lathe([(0, 0.0), (0.084, 0.0), (0.05, 0.014), (0, 0.010)], 10))


# -- by day: the eaves, and what hangs between the windows

@cache
def palmette():
    """An antefix: a palm leaf standing on two curls, facing down the slope (-z)."""
    edge = [(-0.120, 0.0), (0.120, 0.0), (0.144, 0.115), (0.098, 0.138), (0.112, 0.220), (0.052, 0.218), (0.0, 0.310), (-0.052, 0.218), (-0.112, 0.220), (-0.098, 0.138), (-0.144, 0.115)]
    out = [prism(edge, -0.010, 0.024, 'z')]
    for a, long in ((-52, 0.125), (0, 0.205), (52, 0.125)):
        bm = bmesh.new()
        foot_, left, rib, right, tip = [bm.verts.new(p) for p in ((0, 0, -0.010), (-0.024, long * 0.62, -0.010), (0, long * 0.62, -0.038), (0.024, long * 0.62, -0.010), (0, long, -0.012))]
        for three in ((foot_, rib, left), (foot_, right, rib), (left, rib, tip), (rib, right, tip)):
            bm.faces.new(three[::-1]).material_index = tkit.OPEN
        out.append(move(turn(bm, 'z', -a), 0, 0.072, 0))
    return without(geo(join(*out)), lambda P: P[:, 1].max() < 1e-4 or P[:, 2].min() > 0.02)


@cache
def rafter(over):
    """A rafter's end, cut to a hollow and a round."""
    a, b = -over * 0.55, over * 0.5
    return geo(prism([(a, -0.07), (b - 0.170, -0.07), (b - 0.150, -0.050), (b - 0.110, -0.036), (b - 0.080, -0.044), (b - 0.045, -0.044), (b - 0.012, -0.022), (b, 0.015), (b, 0.07), (a, 0.07)], -0.058, 0.058, 'x'))


@cache
def tile_end():
    """What shuts a cover tile's mouth over a plain house's eaves: a round of clay, as high as the tile."""
    return without(geo(prism([(0.103 * math.cos(math.pi * k / 7), 0.040 + 0.103 * math.sin(math.pi * k / 7)) for k in range(8)], 0.0, 0.030, 'z')), lambda P: P[:, 2].min() > 0.028)


def roof_tile(m, x0, x1, z0, z1, y, pitch=22.0, style='hip', over=0.55, layer='day', seed=0, soffit='stone-timber', antefix=True):
    """The boards' tiled roof, its rafters' ends moulded. A public building has palm leaves along its eaves, some of them lost; a house has plain ends
    to its tiles, and a leaf here and there that somebody had over."""
    before = {k: len(v) for k, v in m.parts.items()}
    top = was['roof_tile'](m, x0, x1, z0, z1, y, pitch, style, over, layer, seed, soffit, antefix)
    if m.name not in (*HOUSES, 'lean', 'dovecote'):                     # lean: the library porch's roof
        return top
    r = tkit.rng(('eaves', m.name))
    shut = {s for n, s in HIDDEN if n == m.name}
    open_ = lambda M: not (M[0, 3] > x1 - 0.1 and 'right' in shut or M[0, 3] < x0 + 0.1 and 'left' in shut)
    for mat, new, tall in (('stone-tile', palmette(), (0.24, 0.26)), (soffit, rafter(over), (0.13, 0.15))):
        have = m.parts.get((layer, mat), [])
        for i in range(before.get((layer, mat), 0), len(have)):
            g = have[i]
            if isinstance(g, tkit.Scattered) and tall[0] < np.ptp(g.proto.V[:, 1]) < tall[1] and np.ptp(g.proto.V[:, 0]) < 0.3:
                have[i] = None
                mats = [M for M in g.mats if open_(M)]
                if mat != 'stone-tile':
                    m.add(mat, scatter(new, mats), layer)
                    continue
                lot = [r.random() < (0.86 if m.name in PUBLIC else 0.05) for _ in mats]
                for which, stuff, piece in ((True, 'stone-clay-old', new), (False, 'stone-tile', tile_end())):
                    if which in lot:
                        m.add(stuff, scatter(piece, [M @ rot('z', 2.5 * r.randint(-2, 2)) if which else M for M, leaf in zip(mats, lot) if leaf == which]), layer)
        m.parts[(layer, mat)] = [g for g in m.parts[(layer, mat)] if g is not None]
    return top


# Wash on a line. The stuff is 'stone-wash-<hue>' (paint.js: linen and dyes gone pale), which the site's shader hangs, creases and moves in the wind by how far under its line a
# spot is (material.js, vlWind(); src/world/village/lines.js has the lines). (how wide, how long, where along itself it is pegged, folds, how deep they are, corners across and down)
WASH = {
    'tunic': (0.58, 1.08, (0.10, 0.90), 2.4, 0.050, 14, 7), 'towel': (0.44, 1.05, (0.05, 0.95), 1.6, 0.045, 9, 7), 'sheet': (1.46, 1.24, (0.02, 0.35, 0.66, 0.98), 4.4, 0.062, 24, 8),
    'shift': (0.66, 1.30, (0.06, 0.50, 0.94), 2.7, 0.052, 15, 8), 'band': (0.17, 1.24, (0.5,), 0.8, 0.024, 3, 8), 'bunch': (0.42, 1.24, (0.22, 0.80), 3.1, 0.075, 15, 6),
    'slipped': (0.90, 1.00, (0.03, 0.70), 3.0, 0.060, 17, 7), 'scrap': (0.36, 0.48, (0.08, 0.92), 1.4, 0.032, 7, 4),
}
HUES = ('cream', 'raw', 'blue', 'cream', 'ochre', 'raw', 'red', 'cream', 'teal', 'raw', 'violet', 'green')      # more of it undyed than not


def wash(mat):
    """The stuff mat names, as it is on a line."""
    return 'stone-wash-' + {'stone-petal-white': 'cream'}.get(mat, mat.rsplit('-', 1)[1])


# The same where nobody comes nearer than the street under it, in a fifth of the faces: (corners across and down, how many of its folds are cut: the shader draws the small ones)
FAR_OFF = {'tunic': (7, 3, 0.62), 'towel': (5, 3, 0.80), 'sheet': (12, 3, 0.62), 'shift': (8, 4, 0.70), 'band': (1, 4, 0.0), 'bunch': (8, 3, 0.72), 'slipped': (9, 3, 0.72), 'scrap': (4, 2, 0.90)}


@cache
def washing(kind, seed=0, far=False):
    """One thing on a line at y = 0, hanging by its pegs: between two of them its edge sinks and the slack is drawn into creases from peg to peg; from each a fold runs
    down and opens toward the hem, which is no straighter than the weave has shrunk."""
    wide, fall, pins, folds, deep, nu, nv = WASH[kind]
    small = 0.40
    if far:
        nu, nv, less = FAR_OFF[kind]
        folds, small, deep = folds * less, 0.0, deep * 1.7               # fewer folds, and deeper, that they are seen from the paving
    r = tkit.rng(('wash', kind, seed))
    p = [TAU * r.random() for _ in range(7)]
    lean = 0.10 * (r.random() - 0.5)

    def at(u, v):
        v = v ** 1.2
        k = sum(u > q for q in pins)
        near = min(abs(u - q) for q in pins) * wide
        if 0 < k < len(pins):
            s = (u - pins[k - 1]) / (pins[k] - pins[k - 1])
            slack = 4 * s * (1 - s)
            dip = 0.15 * (pins[k] - pins[k - 1]) * wide * slack
        else:                                                           # past its last peg a corner falls
            slack, dip = 0.0, (0.90 if kind == 'slipped' else 0.12 if kind == 'band' else 0.55) * near
        pleat = (0.62 + 0.38 * math.sin(3.1 * u + p[3] + 1.4 * v)) * math.sin(TAU * folds * u + p[0] + 1.3 * math.sin(3 * u + p[1]) + 0.7 * v + 1.1 * v * math.sin(2.6 * v + 5 * u + p[5])) + small * math.sin(TAU * folds * 2.2 * u + p[2] - 0.9 * v)
        crease = slack * math.sin(TAU * (v * fall / 0.27 - 0.8 * slack) + p[3]) * math.exp(-3.2 * v)
        w = wide * (0.70 + 0.34 * v if kind == 'bunch' else 1 - 0.05 * v)
        x = (u - 0.5) * w + 0.014 * v * math.sin(4 * v + p[4])
        if kind == 'shift' and v > 0.58:                                # pegged by its hem: the sleeves hang out and down at the foot of it
            x *= 1 + 0.42 * min(1.0, (v - 0.58) / 0.12) * abs(2 * u - 1) ** 5
        y = 0.012 - dip * (1 - v) ** 1.5 - fall * v * (1 + 0.034 * math.sin(4 * u + p[5]) + 0.016 * math.sin(7 * u + p[6]) + lean * (u - 0.5)) + 0.007 * v * pleat
        if kind == 'tunic':
            y -= 0.045 * (1 - v) ** 5 * (abs(2 * u - 1) < 0.36)         # its neck
        return x, y, 0.030 * math.exp(-(near / 0.07) ** 2) * (1 - v) ** 4 + deep * (0.12 + 0.88 * v ** 0.55) * pleat + (0.0 if far else 0.017) * crease + 0.03 * v * v
    def sleeve(s):
        return lambda u, v: (s * (0.215 + 0.20 * u - 0.05 * v * (1 - u)), -0.030 - 0.17 * u ** 1.4 - (0.23 - 0.03 * u) * v, 0.010 + 0.020 * math.sin(5 * u + 3 * v + s * p[4]) * (0.3 + v))

    if far:                                                             # its two sides, and no edge between them
        return tkit.merge([two_sides(at, nu, nv, pins)] + ([two_sides(sleeve(s), 1, 1) for s in (-1, 1)] if kind == 'tunic' else []))
    cloth = sheet(at, nu, nv, 0.008)
    return geo(join(cloth, *[sheet(sleeve(s), 3, 3, 0.008) for s in (-1, 1)]) if kind == 'tunic' else cloth)


def two_sides(f, nu, nv, pins=(), thick=0.006):
    """walls.sheet() as its two faces alone, a corner of it at each peg."""
    across = [i / nu for i in range(nu + 1)]
    for q in pins:
        i = min(range(1, nu), key=lambda i: abs(across[i] - q), default=None)
        if i and abs(across[i] - q) < 0.6 / nu:
            across[i] = q
    P = np.array([[f(u, k / nv) for k in range(nv + 1)] for u in across], dtype=np.float64)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n *= thick / 2 / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    w, all_ = nv + 1, (nu + 1) * (nv + 1)
    quads = [(i * w + k, (i + 1) * w + k, (i + 1) * w + k + 1, i * w + k + 1) for i in range(nu) for k in range(nv)]
    quads += [tuple(all_ + c for c in q[::-1]) for q in quads]
    return tkit.Geo(np.concatenate([(P + n).reshape(-1, 3), (P - n).reshape(-1, 3)]), np.array(quads, dtype=np.int64).ravel(), np.full(len(quads), 4, dtype=np.int64))


def pegged(r, long):
    """What is on a line so long: [(kind, where it begins, how wide it is let out, how long, its hue, whether it is turned about)]. Some of it is pushed together and
    some hangs alone, as the pegs came to hand; two alike are never side by side."""
    out, x, kind, hue = [], 0.25 + 0.4 * r.random(), None, None
    while x < long - 0.45:
        for _ in range(8):
            new = r.choice(('tunic', 'towel', 'sheet', 'shift', 'band', 'bunch', 'slipped', 'scrap', 'sheet', 'shift', 'tunic', 'towel', 'bunch', 'shift'))
            let = 0.88 + 0.28 * r.random()
            if new != kind and x + WASH[new][0] * let < long - 0.22:
                break
        else:
            break
        kind, hue = new, r.choice([h for h in HUES if h != hue])
        out.append((kind, x, let, 0.86 + 0.24 * r.random(), 'stone-wash-' + hue, r.random() < 0.5))
        x += WASH[kind][0] * let + (0.24 if kind == 'tunic' else 0.12 if kind == 'shift' else 0) + (0.03 + 0.05 * r.random() if r.random() < 0.72 else 0.25 + 0.45 * r.random())
    return out


def laden(long, sag, load):
    """How far a rope so long hangs down at each place along it, with what is pegged to it: most under the wet sheets, nearly straight where nothing hangs."""
    n = 96
    w = np.full(n + 1, 0.10)
    for kind, x, let, tall, *_ in load:
        a, b = x / long * n, (x + WASH[kind][0] * let) / long * n
        w[int(a):int(b) + 1] += WASH[kind][1] * tall
    bend = np.cumsum(np.cumsum(w))
    y = np.linspace(0, 1, n + 1) * bend[-1] - bend
    y *= sag / y.max()
    return lambda x: -float(np.interp(x / long, np.linspace(0, 1, n + 1), y))


def hang(load, down, G, garment, clip, far=False):
    """Each thing of pegged() on its rope (down: laden()) in the frame G, whose x runs along the rope: garment(hue, shape, 4x4), clip(4x4) for its pegs."""
    for k, (kind, x, let, tall, hue, turned) in enumerate(load):
        wide, _, pins, *_ = WASH[kind]
        at = [x + wide * let * (1 - q if turned else q) for q in pins]
        a, b = (min(at), max(at)) if len(at) > 1 else (at[0] - 0.05, at[0] + 0.05)
        tilt = math.atan2(down(b) - down(a), b - a)
        mid = x + wide * let / 2
        garment(hue, washing(kind, far=far), G @ shift(mid, (down(a) + down(b)) / 2 + math.tan(tilt) * (mid - (a + b) / 2) + 0.004, 0) @ rot('z', math.degrees(tilt)) @ rot('y', 180 if turned else 0) @ np.diag([let, tall, 1.0, 1.0]))
        for j, q in enumerate(at):
            clip(G @ shift(q, down(q), 0) @ rot('y', 14 * math.sin(7 * k + 3 * j)) @ rot('z', 9 * math.sin(5 * k + 2 * j)))


@cache
def peg(far=False):
    if far:
        return geo(block(-0.008, 0.008, -0.045, 0.028, -0.012, 0.012, bevel=0))
    return geo(join(block(-0.007, 0.007, -0.045, 0.028, 0.004, 0.012, bevel=0), block(-0.007, 0.007, -0.045, 0.028, -0.012, -0.004, bevel=0), block(-0.0075, 0.0075, 0.010, 0.028, -0.0125, 0.0125, bevel=0)))


@cache
def nest():
    """A swallow's nest of mud pellets, under a ledge at y = 0."""
    bm = lathe([(0, -0.115), (0.035, -0.108), (0.070, -0.072), (0.086, -0.034), (0.080, -0.012), (0.064, -0.012), (0.055, -0.045), (0, -0.075)], 12)
    return geo(flora.rough(bm, 0.012, 22.0, 4))


def between_windows(m, w, d, bays):
    """By day: lines of washing from window to window, and nests under the cornice."""
    F, bw, y = buildings.faces(w, d)[0][1], w / len(bays), 4.48
    for n, (i, j) in enumerate(WASHING.get(m.name, ())):
        r = tkit.rng(('line', m.name, n))
        a, b = bw * (i + 0.5) + 1.10, bw * (j + 0.5) - 1.10
        load = pegged(r, b - a)
        down = laden(b - a, 0.20, load)
        rope = lambda t: (a + (b - a) * t, y + 1.52 + down((b - a) * t) - 0.04 * t, 0.235)
        m.add('stone-rope', geo(tube([(a - 0.04, y + 1.53, 0.02), *[rope(k / 16) for k in range(17)], (b + 0.04, y + 1.49, 0.02)], 0.0060, 4)).xf(F), 'day')
        for e, up in ((a, 1.53), (b, 1.49)):
            keep(m, 'day', IRON, geo_arm(), F @ place(e, y + up - 0.02, 0.0, 0, (1.4, 1.4, 2.35)))
        hang(load, lambda x: down(x) - 0.04 * x / (b - a), F @ shift(a, y + 1.52, 0.235), lambda hue, g, M: keep(m, 'day', hue, g, M), lambda M: keep(m, 'day', 'stone-wood-worn', peg(), M))
    r = tkit.rng(('nests', m.name))
    for k in range(1 if len(bays) < 6 else 3):
        keep(m, 'day', 'stone-bark', nest(), F @ place(0.7 + (w - 1.4) * r.random(), y + 3.035, 0.025, 0, (1.35 + 0.3 * r.random(), 1.1, 1.05)))


# -- after hours: the frame

@cache
def post(long, wide, out, seed):
    """An upright: adzed, not sawn, so its arrises wander."""
    r = tkit.rng(('post', long, wide, out, seed))
    rings, p = [], 6 * r.random()
    for k, y in enumerate(spread(0, long, 4)):
        c = 0.012 + 0.010 * r.random()
        x, z = 0.008 * math.sin(p + 1.5 * k), out + 0.006 * (r.random() - 0.5)
        a, b = x - wide / 2 + 0.006 * (r.random() - 0.5), x + wide / 2 + 0.006 * (r.random() - 0.5)
        rings.append([(a, y, -0.04), (a, y, z - c), (a + c, y, z), (b - c, y, z), (b, y, z - c), (b, y, -0.04)])
    return without(geo(loft(rings)), on_wall(-0.03))


def beam(a, b, wide, out, bulge=0.0, seed=0, cuts=3):
    """A timber on a wall from a to b, (u, y) each; bulge bends it, as a brace is cut from a bough."""
    r = tkit.rng(('beam', seed, round(a[0], 2), round(a[1], 2)))
    dx, dy = b[0] - a[0], b[1] - a[1]
    long = math.hypot(dx, dy)
    dx, dy = dx / long, dy / long
    rings, p = [], 6 * r.random()
    for k in range(cuts + 1):
        t = k / cuts
        off = bulge * math.sin(math.pi * t) + 0.006 * math.sin(p + 1.9 * k)
        lean = bulge * math.pi / long * math.cos(math.pi * t)
        tx, ty = dx - dy * lean, dy + dx * lean
        q = math.hypot(tx, ty)
        nx, ny = -ty / q, tx / q
        x, y = a[0] + dx * long * t - dy * off, a[1] + dy * long * t + dx * off
        c, z, h = 0.012 + 0.010 * r.random(), out + 0.005 * (r.random() - 0.5), wide / 2 + 0.004 * (r.random() - 0.5)
        rings.append([(x + nx * e, y + ny * e, f) for e, f in ((-h, -0.04), (-h, z - c), (-h + c, z), (h - c, z), (h, z - c), (h, -0.04))])
    return without(geo(loft(rings)), on_wall(-0.03))


@cache
def trenail():
    """An oak peg, left standing out of its hole."""
    return without(geo(turn(lathe([(0, 0), (0.0150, 0), (0, 0.024)], 6), 'x', 90)), on_wall())


def timber_frame(m, M, length, y0, y1, posts, rails=(), braces=(), layer='night', u0=0.0, proud=0.05, t=0.2):
    """Framing as a carpenter leaves it: posts and plates adzed, braces bent, two pegs through every joint."""
    if m.name not in HOUSES:
        return was['timber_frame'](m, M, length, y0, y1, posts, rails, braces, layer, u0, proud, t)
    r = tkit.rng(('frame', m.name, round(float(M[0, 0]), 1), round(float(M[0, 2]), 1)))
    long = round(y1 - y0, 3)
    hidden = (m.name, 'right' if M[0, 2] > 0.9 else 'left' if M[0, 2] < -0.9 else '') in HIDDEN
    front = abs(M[0, 0]) > 0.5 and M[0, 0] > 0
    made = [beam((u0 - 0.02, y0 + t * 0.6), (u0 + length + 0.02, y0 + t * 0.6), t * 1.2, proud + 0.022, seed=1, cuts=max(2, int(length / 5)) if front else 1),
            beam((u0 - 0.02, y1 - t / 2), (u0 + length + 0.02, y1 - t / 2), t, proud + 0.020, seed=2, cuts=max(2, int(length / 5)) if front else 1)]
    pegs = []
    for k, u in enumerate(posts):
        end = min(abs(u - posts[0]), abs(u - posts[-1])) < 0.01
        keep(m, layer, 'stone-timber', post(long, t * (1.15 if end else (0.80, 0.94, 0.86)[k % 3]), proud + (0.006 if end else 0.0), k % 3), M @ shift(u, y0, 0))
        for y in (y0 + 0.13, y1 - 0.10, *[yy for yy, a, b in rails if a - 0.1 < u < b + 0.1]):
            pegs += [(u + s * 0.036, y + s * 0.022 * (-1) ** k, proud + (0.018 if y in (y0 + 0.13, y1 - 0.10) else 0.002)) for s in ((-1, 1) if y in (y0 + 0.13, y1 - 0.10) else ((-1) ** k,))]
    for n, (yy, a, b) in enumerate(rails):
        made.append(beam((a, yy), (b, yy), t * 0.78, proud - 0.007, seed=3 + n, cuts=max(2, int((b - a) / 5)) if front else 1))
    for n, (a, ya, b, yb) in enumerate(() if hidden else braces):
        steep = math.hypot(b - a, yb - ya)
        made.append(beam((a, ya), (b, yb), t * 0.70, proud - 0.014, bulge=0.055 * steep * (1 if (b - a) * (yb - ya) > 0 else -1) * (1 if steep < 1.6 else 0.5), seed=9 + n, cuts=1 if hidden else 4 if steep > 1.6 else 3 if front else 2))
        for q in (0.10, 0.90):
            pegs.append((a + (b - a) * q, ya + (yb - ya) * q, proud - 0.016))
    m.add('stone-timber', [g.xf(M) for g in made], layer)
    for u, y, z in () if hidden else pegs:
        keep(m, layer, 'stone-wood-worn', trenail(), M @ place(u + 0.012 * (r.random() - 0.5), y + 0.012 * (r.random() - 0.5), z - 0.004 * r.random()))


@cache
def joist(out):
    """A joist's end: a bead, a hollow and a round, its cheeks chamfered."""
    side = [(0, 0), (out - 0.215, 0), (out - 0.200, 0.018), (out - 0.170, 0.018), (out - 0.155, 0.002), (out - 0.120, 0.004), (out - 0.070, 0.040), (out - 0.035, 0.048), (out + 0.005, 0.070), (out + 0.024, 0.115), (out + 0.020, 0.2), (0, 0.2)]
    return without(geo(prism(side, -0.075, 0.075, 'x')), lambda P: P[:, 1].min() > 0.199 or P[:, 2].max() < 1e-4)


@cache
def beast(kind):
    """The head a joist ends in, looking out along +z from its neck at z = 0, chin at y = 0: a dragon (0), a wolf (1) or a ram (2)."""
    ell, path, both, carve, blend = sculpt.ell, sculpt.path, sculpt.both, sculpt.carve, sculpt.blend
    neck = path([(0, 0.105, -0.05), (0, 0.112, 0.05)], [0.082, 0.074])
    if kind == 0:
        f = blend(0.022, neck, ell((0, 0.122, 0.085), (0.068, 0.060, 0.068)), path([(0, 0.112, 0.10), (0, 0.096, 0.215)], [0.050, 0.038]), both(ell((0.021, 0.112, 0.232), (0.018, 0.016, 0.018))), path([(0, 0.050, 0.06), (0, 0.036, 0.185)], [0.040, 0.022]))
        f = blend(0.008, f, both(path([(0.016, 0.158, 0.150), (0.050, 0.170, 0.105), (0.072, 0.152, 0.045)], [0.012, 0.019, 0.010])), both(path([(0.070, 0.110, 0.05), (0.105, 0.118, -0.005), (0.128, 0.140, -0.03)], [0.022, 0.014, 0.004])), both(path([(0.046, 0.172, 0.055), (0.078, 0.190, 0.010), (0.092, 0.176, -0.035)], [0.018, 0.013, 0.005])))
        f = carve(f, path([(0, 0.066, 0.27), (0, 0.071, 0.105)], [0.013, 0.010], ((1, 0, 0), 4.0)), 0.006)
        f = carve(f, both(ell((0.022, 0.120, 0.252), 0.0065)), 0.004)
        f = blend(0.003, f, both(path([(0.026, 0.078, 0.222), (0.027, 0.060, 0.226)], [0.0065, 0.002])))
    elif kind == 1:
        f = blend(0.024, neck, ell((0, 0.122, 0.075), (0.072, 0.066, 0.066)), path([(0, 0.100, 0.10), (0, 0.082, 0.190)], [0.044, 0.030]), path([(0, 0.050, 0.07), (0, 0.044, 0.165)], [0.034, 0.018]), both(ell((0.055, 0.080, 0.055), (0.036, 0.045, 0.040))))
        f = blend(0.008, f, ell((0, 0.098, 0.213), (0.016, 0.012, 0.012)), both(path([(0.014, 0.146, 0.125), (0.050, 0.150, 0.092)], [0.012, 0.015])), both(path([(0.046, 0.165, 0.045), (0.060, 0.208, 0.030)], [0.026, 0.006], ((0, 0, 1), 0.5))))
        f = carve(f, path([(0, 0.062, 0.235), (0, 0.064, 0.105)], [0.010, 0.007], ((1, 0, 0), 4.0)), 0.005)
        f = blend(0.003, f, both(path([(0.020, 0.074, 0.198), (0.020, 0.052, 0.200)], [0.006, 0.002])))
    else:
        curl = [(0.030 + 0.040 * min(1.0, 0.3 * k), 0.128 + 0.058 * math.cos(0.78 * k), 0.030 - 0.058 * math.sin(0.78 * k) * (1 if k < 9 else 1)) for k in range(9)]
        f = blend(0.024, neck, ell((0, 0.122, 0.070), (0.062, 0.064, 0.068)), path([(0, 0.100, 0.10), (0, 0.062, 0.195)], [0.046, 0.032]), path([(0, 0.055, 0.06), (0, 0.040, 0.160)], [0.036, 0.022]))
        f = blend(0.006, f, both(path([(x + 0.018, y, z) for x, y, z in curl], [0.029, 0.029, 0.028, 0.026, 0.024, 0.021, 0.018, 0.014, 0.008])), both(path([(0.020, 0.146, 0.120), (0.048, 0.142, 0.095)], [0.010, 0.012])))
        f = carve(f, path([(0, 0.046, 0.24), (0, 0.054, 0.150)], [0.006, 0.005], ((1, 0, 0), 4.0)), 0.004)
        f = carve(f, both(ell((0.014, 0.072, 0.224), 0.0055)), 0.003)
    return sculpt.mould(f, 0.0075, 1050, eps=0.0060)


EYES = ((0.050, 0.143, 0.128, 0.0105), (0.040, 0.128, 0.128, 0.0085), (0.050, 0.126, 0.108, 0.0085))


@cache
def carved_run():
    """A length of the carving on a bressummer: four lozenges between beads."""
    out = []
    for k in range(4):
        x = 0.155 * (k - 1.5)
        V = [(x - 0.060, 0, 0), (x, -0.040, 0), (x + 0.060, 0, 0), (x, 0.040, 0), (x, 0, 0.022)]
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in V]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            bm.faces.new((vs[a], vs[b], vs[4])).material_index = tkit.OPEN
        out.append(bm)
    return geo(join(*out))


def jetty(m, M, length, y, out, layer='night', u0=0.0, spacing=0.62):
    """What carries an overhanging storey: moulded joists, one here and there ending in a beast's head with a spark in its eye, and on them a
    beam with a carved face."""
    if m.name not in HOUSES:
        return was['jetty'](m, M, length, y, out, layer, u0, spacing)
    if out < 0.2:                                                       # nothing overhangs: a beam, and no stubs of joists out of the wall under it
        return m.add('stone-timber', geo(block(u0 - 0.03, u0 + length + 0.03, y, y + 0.24, out - 0.2, out + 0.06, bevel=0.03)).xf(M), layer)
    n = max(2, int(length / spacing))
    first = len(m.name) % 3
    for i in range(n + 1):
        J = M @ shift(u0 + 0.2 + (length - 0.4) * i / n, y - 0.2, 0)
        keep(m, layer, 'stone-timber-dark', joist(out), J)
        if i % 5 == 2 or i in (0, n):
            kind = (i // 5 + first) % 3 if i not in (0, n) else 0
            H = J @ place(0, -0.035, out + 0.030, 0, 1.22)
            keep(m, layer, 'stone-timber', beast(kind), H)
            x, ey, ez, q = EYES[kind]
            for s in (-1, 1):
                keep(m, layer, 'lit-eye', eye_ball(), H @ place(s * x, ey, ez, 0, q))
    face = out + 0.060
    m.add('stone-timber', geo(bar([(out - 0.2, y), (face - 0.030, y), (face - 0.012, y + 0.010), (face - 0.004, y + 0.030), (face - 0.016, y + 0.050), (face - 0.022, y + 0.060), (face - 0.022, y + 0.165), (face - 0.010, y + 0.175), (face + 0.004, y + 0.190), (face + 0.004, y + 0.225), (face - 0.010, y + 0.240), (out - 0.2, y + 0.240)], spread(u0 - 0.03, u0 + length + 0.03, max(4, int(length / 2.5))), 'x', 0.005, m.name)).xf(M), layer)
    k = int((length - 0.3) / 0.62)
    for i in range(k):
        keep(m, layer, 'stone-timber', carved_run(), M @ shift(u0 + length / 2 + 0.62 * (i - (k - 1) / 2), y + 0.1125, face - 0.0215))


@cache
def eye_ball():
    return geo(ball(1.0, (0, 0, 0), 1))


# -- after hours: the casements

@cache
def casement_frame(w, h):
    """An oak frame, moulded round the light, on a sill that throws the rain off."""
    f, out = 0.095, []
    for s in (-1, 1):
        out.append(bar([(s * (w / 2 + a), b) for a, b in ((-0.007, -0.12), (-0.007, 0.020), (0.012, 0.034), (0.024, 0.036), (0.034, 0.052), (0.070, 0.070), (f, 0.066), (f, -0.12))], [0, h], 'y', 0.004, s))
    out.append(bar([(-0.12, h - 0.007), (0.020, h - 0.007), (0.034, h + 0.012), (0.036, h + 0.024), (0.052, h + 0.034), (0.074, h + 0.070), (0.100, h + 0.084), (0.104, h + 0.112), (-0.12, h + 0.120)], spread(-w / 2 - f - 0.03, w / 2 + f + 0.03, 2), 'x', 0.005, 21))
    out.append(bar([(-0.12, 0.008), (0.030, 0.006), (0.168, -0.022), (0.184, -0.036), (0.182, -0.072), (0.160, -0.084), (0.152, -0.070), (0.085, -0.074), (0.070, -0.135), (-0.12, -0.140)], spread(-w / 2 - f - 0.06, w / 2 + f + 0.06, 2), 'x', 0.006, 22))
    out.append(bar([(-0.028, -0.10), (-0.028, -0.012), (-0.012, 0.006), (0.012, 0.006), (0.028, -0.012), (0.028, -0.10)], [0, h], 'y', 0.003, 23))
    return geo(join(*out))


@cache
def light(w, h, plain=False):
    """One light, from its hinge at x = 0: stiles, rails, and lozenges of glass in lead, or plain panes between bars."""
    q, out = 0.042, []
    for a, b, c, d in ((0, q, 0, h), (w - q, w, 0, h), (q, w - q, 0, q * 1.3), (q, w - q, h - q, h)):
        out.append(block(a, b, c, d, -0.018, 0.016, bevel=0))
    if plain:
        return geo(join(*out, block(w / 2 - 0.011, w / 2 + 0.011, q, h - q, -0.010, 0.010, bevel=0), *[block(q, w - q, h * t - 0.011, h * t + 0.011, -0.009, 0.009, bevel=0) for t in (0.27, 0.51, 0.75)]))
    mid = (w / 2, h * 0.5)
    for s in (-1, 1):
        for k in range(-5, 6):
            a, b = clipped((mid[0] + k * 0.186, mid[1]), (s * 0.60, 0.80), (q, q * 1.3), (w - q, h - q))
            if a is not None:
                out.append(tube([(*a, 0.0015 * s), (*b, 0.0015 * s)], 0.0062, 3, caps=False))
    return geo(join(*out))


@cache
def light_iron(w, h):
    """A light's two hinges and the plate of its catch."""
    out = []
    for y in (0.16, h - 0.16):
        out.append(prism([(-0.012, y - 0.012), (w * 0.34, y - 0.008), (w * 0.42, y - 0.020), (w * 0.48, y), (w * 0.42, y + 0.020), (w * 0.34, y + 0.008), (-0.012, y + 0.012)], 0.014, 0.020, 'z'))
        out.append(block(-0.018, 0.002, y - 0.032, y + 0.032, 0.002, 0.021, bevel=0))
    out.append(block(w - 0.034, w - 0.010, h * 0.42, h * 0.52, 0.014, 0.020, bevel=0.002))
    return geo(join(*out))


@cache
def night_shutter(w, h):
    """A boarded leaf for a dark window: three boards, two ledges, and a moon cut through it."""
    out, x = [], 0.0
    for share in (0.31, 0.38, 0.31):
        out.append(block(x + 0.002, x + w * share - 0.002, 0.004 * (share > 0.35), h, -0.015, 0.015, bevel=0.005))
        x += w * share
    out += [block(0.02, w - 0.02, y, y + 0.08, 0.012, 0.032, bevel=0.006) for y in (0.14, h - 0.24)]
    return geo(join(*out))


@cache
def moon(r=0.075):
    ring = [(r * math.cos(a), r * math.sin(a)) for a in [math.pi * (0.5 + k / 9) for k in range(10)]] + [(-0.42 * r * math.cos(a), r * math.sin(a)) for a in [math.pi * (-0.5 + k / 7) for k in range(1, 7)]]
    return geo(prism(ring, 0.0148, 0.0172, 'z'))


@cache
def cat():
    """A cat sitting on a ledge at y = 0, its tail hung over the edge, looking out."""
    ell, path, both, blend = sculpt.ell, sculpt.path, sculpt.both, sculpt.blend
    f = blend(0.03, ell((0, 0.085, -0.03), (0.072, 0.085, 0.078)), ell((0, 0.150, 0.0), (0.052, 0.085, 0.050)), both(path([(0.026, 0.14, 0.028), (0.026, 0.012, 0.046)], [0.024, 0.016])), both(ell((0.052, 0.035, 0.0), (0.030, 0.036, 0.056))))
    f = blend(0.014, f, ell((0, 0.252, 0.022), (0.047, 0.042, 0.043)), ell((0, 0.240, 0.060), (0.020, 0.015, 0.016)), path([(0, 0.20, 0.0), (0, 0.24, 0.01)], [0.036, 0.034]))
    f = blend(0.004, f, both(path([(0.026, 0.278, 0.016), (0.037, 0.318, 0.012)], [0.019, 0.004], ((0, 0, 1), 0.55))), path([(0.05, 0.03, -0.06), (0.105, 0.02, 0.0), (0.110, 0.0, 0.062), (0.106, -0.10, 0.080), (0.090, -0.19, 0.074), (0.062, -0.215, 0.080)], [0.018, 0.017, 0.016, 0.0145, 0.013, 0.008]))
    return sculpt.mould(f, 0.0085, 1500, eps=0.006)


@cache
def trough(w):
    """A flower box: boards nailed at the corners, on two iron brackets, with earth in it. (wood, iron, earth)"""
    a = w / 2 + 0.03
    wood = join(block(-a, a, -0.20, 0.0, 0.17, 0.195, bevel=0.006), block(-a, a, -0.20, -0.004, -0.045, -0.02, bevel=0.006), *[block(min(s * a, s * (a - 0.025)), max(s * a, s * (a - 0.025)), -0.198, -0.012, -0.02, 0.17, bevel=0.005) for s in (-1, 1)], block(-a, a, -0.21, -0.19, -0.04, 0.19, bevel=0.004), block(-a - 0.012, a + 0.012, -0.022, 0.006, 0.165, 0.207, bevel=0.007))
    iron = join(*[tube(sculpt.curve([(s * w * 0.32, -0.215, 0.19), (s * w * 0.32, -0.222, 0.0), (s * w * 0.32, -0.235, -0.10), (s * w * 0.32, -0.30, -0.075), (s * w * 0.32, -0.34, -0.105)], 3), 0.0085, 5) for s in (-1, 1)], *[tube([(s * w * 0.32, -0.225, 0.13), (s * w * 0.32, -0.31, 0.02), (s * w * 0.32, -0.40, -0.105)], 0.0075, 5) for s in (-1, 1)])
    return geo(wood), geo(iron), geo(block(-a + 0.025, a - 0.025, -0.06, -0.035, -0.02, 0.17, bevel=0))


@cache
def dusk_star():
    """A flower that opens at dusk, wide open: five pointed petals round a small hollow, its face to +z, 1 m across."""
    ring = [(q * math.sin(TAU * j / 10), q * math.cos(TAU * j / 10), z) for j in range(10) for q, z in (((0.50, 0.05), (0.17, 0.0))[j % 2],)]
    V = np.array([(0, 0, -0.04), (0, 0, -0.13), *ring], dtype=np.float64)
    L = [i for j in range(10) for i in (0, 2 + (j + 1) % 10, 2 + j, 1, 2 + j, 2 + (j + 1) % 10)]
    return tkit.Geo(V, np.array(L), np.full(20, 3))


@cache
def star_flower():
    """One of them on its stalk, hanging from the origin and looking out, a little down."""
    return merge([dusk_star().xf(shift(0, -0.50, 0.24) @ rot('x', 18)), geo(tube([(0, 0.10, 0), (0, -0.28, 0.0), (0, -0.46, 0.13)], 0.03, 3))])


def window_casement(m, M, o, layer='night', box=False, seed=0, lit=True, shutters=False):
    """An upper window after hours: a moulded oak frame, two leaded lights with their hinges and catch, one of them standing open on some fronts, a
    box of real flowers under it, or a cat; the dark ones are shuttered."""
    if m.name not in HOUSES:
        return was['window_casement'](m, M, o, layer, box, seed, lit, shutters)
    name, face, _, k = seed
    w, h, front = round(o['w'], 3), round(o['y1'] - o['y0'], 3), face == 'front'
    if front and k < len(NIGHT[name]):
        lit, shutters = NIGHT[name][k] == 'L', NIGHT[name][k] == 'S'
    G = M @ shift(o['u'], o['y0'], 0)
    if (name, face) in HIDDEN:
        return keep(m, layer, 'stone-wood-grey', slab(w, h), G @ shift(0, 0, -0.07))      # boarded up
    put = lambda mat, g, at=np.eye(4): keep(m, layer, mat, g, G @ at)
    put('stone-timber', casement_frame(w, h))
    m.add('lit-window' if lit else 'stone-dark' if shutters else 'stone-chamber', geo(block(-w / 2, w / 2, 0, h, -0.10, -0.06, bevel=0)).xf(G), layer)      # no lamp in it: glass all the same, with the sky on it
    way, cats = OPEN_LIGHT.get((name, k), 0) if front and lit else 0, front and (name, k) in CATS
    half = round(w / 2 - 0.024, 3)
    for s in (-1, 1):
        L = shift(s * (w / 2 - 0.002), 0.002, -0.030) @ np.diag([-s, 1.0, 1.0, 1.0])
        if s == way:                                                # swung out over the street
            L = shift(s * (w / 2 - 0.002), 0.002, 0.040) @ rot('y', s * (98 if box else 74)) @ np.diag([-s, 1.0, 1.0, 1.0])
            put('stone-glass', pane(half, h - 0.004), L)
        put('stone-timber-dark', light(half, h - 0.004, front and (name, k) in PLAIN), L)
        if front:
            put(IRON, light_iron(half, h - 0.004), L)
    if shutters:
        for s, swing in ((-1, 0), (1, 0 if k % 2 else 24)):
            L = shift(s * (w / 2 + 0.004), 0.004, 0.060) @ rot('y', s * swing) @ np.diag([-s, 1.0, 1.0, 1.0])
            put(PAINT[name][k % len(PAINT[name])], night_shutter(round(w / 2 + 0.002, 3), h - 0.008), L)
            put(IRON, shutter_iron(round(w / 2 + 0.002, 3), h - 0.008, 0.0175), L)
            put('stone-dark', moon(), L @ shift(w * 0.26, h * 0.62, 0))
    if cats:
        C = place(-0.20 if k % 2 else 0.18, -0.010, 0.085, 14, 1.0)
        put('stone-fur-black', cat(), C)
        for s in (-1, 1):
            put('lit-eye', eye_ball(), C @ place(s * 0.0185, 0.258, 0.0595, 0, 0.0062))
        return
    if front and k < 10 and (box or k % 2 == 0 and name != 'schola'):
        T = shift(0, -0.160, 0.115)
        for mat, g in zip(('stone-wood-worn', IRON, 'stone-soot'), trough(w)):
            put(mat, g, T)
        r = tkit.rng(('box', name, k))
        n, first = 4, int(5 * r.random())
        for j in range(n):
            P = T @ place(w * ((j + 0.5) / n - 0.5) + 0.03 * (r.random() - 0.5), -0.045, 0.075 + 0.03 * (r.random() - 0.5), r.random() * 360)
            planted(put, P, 0.205 + 0.05 * r.random(), FLOWERS[(first + (j % 2) * 2) % 5], (name, k, j, 'n'), 3)
        for j in range(6):                                          # what hangs over the front of it
            x = w * (0.94 * r.random() - 0.47)
            put('stone-leaf-box', leaves(OVAL, 4, j % 2, 0.30, 0.35), T @ facing((x, 0.010, 0.185), (0.5 * (r.random() - 0.5), -1.0, 0.30), (0, 0.35, 1), 0.22 + 0.10 * r.random()))
            if j < 3:
                put(('lit-cyan', 'lit-magenta')[(j + k) % 2], star_flower(), T @ place(x + 0.05, -0.02 - 0.05 * r.random(), 0.235, 24 * (j - 1), 0.088))


@cache
def pane(w, h):
    return geo(block(0.03, w - 0.03, 0.04, h - 0.03, -0.0015, 0.0015, bevel=0))


# -- what years leave on a front

def cut_level(g, y):
    """A wall as two, below y and above it: what stands before its foot then shades its foot alone."""
    out = []
    for below in (True, False):
        bm = tkit.to_bm(g)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0), clear_outer=below, clear_inner=not below)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0)
        out.append(geo(bm))
    return out


@cache
def drift(seed):
    """What gathers at the foot of a kerb: a low bank of earth, its edge wandering."""
    r = tkit.rng(('drift', seed))
    rings = []
    for k in range(8):
        t = k / 7
        q, x = math.sin(math.pi * t) ** 0.6, 1.3 * (t - 0.5)
        rings.append([(x, -0.03, 0), (x, 0.004 + q * (0.030 + 0.026 * r.random()), 0), (x, 0.003 + q * 0.012, 0.03 + 0.03 * q * r.random()), (x, -0.03, 0.05 + q * (0.05 + 0.06 * r.random()))])
    return without(geo(loft(rings)), lambda P: P[:, 1].max() < -0.02 or P[:, 2].max() < 1e-4)


@cache
def coil():
    """A rope in a coil on a nail, its end hanging. (rope, nail)"""
    r, pts = tkit.rng('coil'), []
    for k in range(56):
        a, t = TAU * k / 11, k / 55
        q = 0.128 + 0.022 * math.sin(9.4 * t) + 0.004 * r.random()
        pts.append((q * math.sin(a) + 0.012 * math.sin(14 * t) * (0.5 - 0.5 * math.cos(a)), 0.006 - 1.30 * q * (1 - math.cos(a)), 0.020 + 0.030 * abs(math.sin(7.7 * t)) * (0.35 + 0.65 * (0.5 - 0.5 * math.cos(a)))))
    pts += [(0.05, -0.02, 0.062), (0.075, -0.16, 0.070), (0.060, -0.33, 0.052), (0.072, -0.47, 0.044)]
    return geo(tube(pts, 0.0100, 4)), geo(join(tube([(0, 0.010, -0.01), (0, 0.016, 0.075), (0, 0.030, 0.082)], 0.0055, 5), move(turn(lathe([(0, 0), (0.014, 0), (0, 0.006)], 7), 'x', 90), 0, 0.012, 0)))


def tally(m, F):
    """The house's reckoning: a black board on a thong, chalked in fives, and its chalk on a string."""
    G = F @ rot('z', -2.4)
    m.add('stone-wood-worn', geo(join(*[block(a, b, c, e, 0.004, 0.026, bevel=0.004) for a, b, c, e in ((-0.20, 0.20, -0.30, -0.268), (-0.20, 0.20, 0.268, 0.30), (-0.20, -0.168, -0.268, 0.268), (0.168, 0.20, -0.268, 0.268))])).xf(G))
    m.add('stone-paint-black', geo(block(-0.17, 0.17, -0.27, 0.27, 0.004, 0.016, bevel=0)).xf(G))
    marks = []
    for row in range(4):
        for five in range(3 if row != 2 else 2):
            x, y = -0.135 + 0.098 * five, 0.195 - 0.125 * row
            marks += [(x + 0.017 * k, y - 0.034, x + 0.017 * k + 0.003 * (-1) ** k, y + 0.034) for k in range(4)]
            if not (row == 3 and five == 2):
                marks.append((x - 0.012, y - 0.024, x + 0.064, y + 0.022))
    m.add('stone-paper', without(geo(join(*[move(turn(block(0, math.hypot(c - a, e - b), -0.0022, 0.0022, 0.0158, 0.0172, bevel=0), 'z', math.degrees(math.atan2(e - b, c - a))), a, b, 0) for a, b, c, e in marks])), lambda P: P[:, 2].min() < 0.0171).xf(G))
    m.add('stone-leather', geo(join(tube([(-0.15, 0.29, 0.016), (0, 0.40, 0.020), (0.15, 0.29, 0.016)], 0.0045, 4), tube([(0.18, -0.29, 0.02), (0.186, -0.42, 0.018), (0.182, -0.50, 0.018)], 0.0025, 3))).xf(G))
    m.add('stone-wax', geo(cylinder(0.009, 0.055, (0.182, -0.52, 0.018), 8)).xf(G))
    m.add(IRON, coil()[1].xf(F @ shift(0, 0.395, 0)))


def mended(m, w, d, bays):
    """A front as years leave it: earth and grass at the kerb's foot, things hung on a nail."""
    hz, r, F = d / 2, tkit.rng(('mended', m.name)), buildings.faces(w, d)[0][1]
    for g in m.parts.get(('shell', 'stone-paving-inset'), []):          # a shop's floor ran out under the kerb: a black slot along its foot
        g.V[g.V[:, 2] > hz + 0.05, 2] = hz + 0.03
    walls = m.parts[('shell', 'stone-plaster')]
    m.parts[('shell', 'stone-plaster')] = [tkit.merge(cut_level(g, 1.3)) if not isinstance(g, tkit.Scattered) and g.V[:, 2].min() > hz - 0.6 and g.V[:, 1].min() < 0.4 else g for g in walls]      # one piece again: as two, each took a tone of its own, and a line ran round every jamb at the cut
    if m.name == 'smithy':                                              # cut small, the forge's stack shades what is behind it and not a yard of wall beside it
        key = ('day', 'stone-plaster-rose')
        m.parts[key] = [geo(tkit.dice(tkit.to_bm(g), 1.2)) if not isinstance(g, tkit.Scattered) and g.V[:, 2].min() > hz - 0.6 else g for g in m.parts[key]]
    if m.name != 'schola':
        way_in = {i for name, i in WAY_IN if name == m.name}              # nothing gathers on the threshold of a bay a visitor walks in by
        u, tufts = 0.3, []
        while u < w - 0.6:
            if not any((b['kind'] == 'door' or i in way_in) and abs(u - w / len(bays) * (i + 0.5)) < (2.7 if i in way_in else 1.6) for i, b in enumerate(bays)):
                keep(m, 'shell', 'stone-earth', drift(int(r.random() * 2)), F @ place(u, 0, 0.098, 0, (0.7 + 0.7 * r.random(), 0.8 + 0.5 * r.random(), 0.72)))
                tufts += [F @ place(u + 1.0 * (r.random() - 0.5), -0.004, 0.125 + 0.03 * r.random(), 360 * r.random(), 0.07 + 0.11 * r.random() ** 2) for _ in range(2)]
            u += 1.0 + 1.1 * r.random()
        m.add('stone-blade-grass', scatter(flora.card(1.0), tufts))
    if m.name == 'counting':
        tally(m, F @ shift(1.36, 1.92, 0.0))
        for mat, g in zip(('stone-rope', IRON), coil()):
            m.add(mat, g.xf(F @ shift(9.10, 2.05, 0.0)))
    elif m.name == 'smithy':
        for mat, g in zip(('stone-leather', IRON), coil()):
            m.add(mat, g.xf(F @ shift(3.96, 2.62, 0.0)))


# -- the house

def house(name, w, d, front, *a, **k):
    """buildings.house(), with what this module lays on it set down when it stands."""
    m = was['house'](name, w, d, front, *a, **k)
    if name in BETWEEN:                                                 # hung before the posts, a hand proud of the wall: the wall behind is whole
        F, bw = buildings.faces(w, d, k.get('jet', 0.5), 0.0, 0.0)[0][1], w / len(front)
        for j, way in BETWEEN[name].items():
            window_casement(m, F @ shift(0, 0, 0.16), {'u': bw * j, 'w': 0.92 if name == 'row-west' else 0.80, 'y0': 5.43, 'y1': 6.78}, seed=(name, 'front', 0, 10 + j), lit=way == 'L', shutters=way == 'S')
    if name in HOUSES:
        barred(m, w, d, front)
        between_windows(m, w, d, front)
        mended(m, w, d, front)
        lay(m)
    return m


def install():
    for mod, names in ((parts, ('door', 'window_roman', 'window_casement', 'jetty', 'timber_frame', 'plinth', 'roof_tile')), (buildings, ('quoins', 'house')), (detail, ('drains', 'ivy', 'sill_pots'))):
        for n in names:
            was[n] = getattr(mod, n)
            setattr(mod, n, globals()[n])
