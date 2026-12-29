# What the Workshop's drum wears behind the porch: five aedicules with what stands in them, pilasters with carved panels between them, garlands, tall
# windows under the relieving arches, dentils and brackets under the cornices, palmettes on the last of them, a creeper, and what is planted and
# has been left along its foot. The drum itself is civic.py's and is in the piazza's files; this stands on its face, in the town's frame.
import math

import bpy  # noqa: F401
import numpy as np

import civic
import flora
import layout
import tkit
from polish import library, temple, trades, walls
from polish.square import bay as bay_tree
from polish.square import frame, laurel, lay, made, size, urn
from polish.west.ground import bushes
from polish.west.kit import candles, climb, garland, glow_ring, thin, whole
from tkit import TAU, ball, block, geo, join, lathe, move, place, prism, rot, scatter, shift, tube, turn

R = civic.DRUM_R
UP = layout.FLOOR                                                  # the drum's y = 0 over the open ground
STONE, FACE = 'stone-travertine', 'stone-marble'
DEG = math.degrees(1 / R)                                          # a metre along the wall
BAYS = (90, 135, 180, 225, 270)                                    # the middle of each stretch between two slits
SLITS = (67.5, 112.5, 157.5, 202.5, 247.5, 292.5)
ARCHES = [11.25 + 22.5 * k for k in range(2, 14)]
FIRST, LAST = 50, 310                                              # the block of the porch stands before the rest


def on(a, y=0.0, out=0.0):
    """A spot of the drum's face a degrees round from the door, y over its floor: x along the wall, z out of it."""
    return place(0, UP + y, 0, a) @ shift(0, 0, R + out)


def ring(profile, a0=FIRST, a1=LAST, n=66):
    """A moulding carried round the drum from a0 to a1: profile of (out, y)."""
    return tkit.loft([[((R + o) * math.sin(a), UP + y, (R + o) * math.cos(a)) for o, y in profile] for a in np.radians(np.linspace(a0, a1, n))])


# -- the aedicules

W, SPRING, FOOT = 0.62, 2.62, 1.12                                 # the niche: half its width, where its arch springs, its floor


def niche():
    """The hollow of a niche: a wall half round, a shell over it."""
    deep, rows = 0.40, []
    for y in np.linspace(FOOT, SPRING, 3):
        rows.append([(W * math.cos(a), y, deep - (deep - 0.012) * math.sin(a)) for a in np.linspace(0, math.pi, 13)])
    g = tkit.loft(rows, ring_closed=False, caps=False)
    return geo(g)


def shell():
    """The scallop in its head: nine ribs that spread from a boss at its foot, turned over at the rim."""
    V, L, C = [], [], []
    n, k = 37, 6
    for i in range(n):
        a = math.pi * i / (n - 1)
        rib = 0.5 - 0.5 * math.cos(TAU * 9 * i / (n - 1))
        for j in range(k):
            t = j / (k - 1)
            q = W * (0.10 + 0.90 * math.sin(t * math.pi / 2))
            out = 0.40 - (0.40 - 0.03) * math.cos(t * math.pi / 2) + 0.055 * rib * t * (1.15 - t)
            V.append((q * math.cos(a), SPRING + q * math.sin(a), out))
    for i in range(n - 1):
        for j in range(k - 1):
            L += [i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j]
            C.append(4)
    return tkit.Geo(np.array(V), np.array(L), np.array(C))


def looks_out(g):
    """An open sheet, both of whose sides are drawn: nobody can tell which way it was turned."""
    return tkit.merge([g, tkit.Geo(g.V, *tkit._flip(g.L, g.C))])


def body():
    """An aedicule from its brackets to its entablature: the wall about a niche, its arch, its shelf."""
    arch = [(-W, FOOT)] + [(W * math.cos(b), SPRING + W * math.sin(b)) for b in np.linspace(math.pi, 0, 15)] + [(W, FOOT)]
    out = [prism([(-1.12, FOOT), *arch, (1.12, FOOT), (1.12, 3.42), (-1.12, 3.42)], -0.12, 0.40, 'z')]
    out += tkit.voussoirs(2 * W, SPRING, 0.06, thick=0.13, n=9, z=0.40, proud=0.025, key=1.5, bevel=0)
    out += [block(s * (W + 0.065) - 0.065, s * (W + 0.065) + 0.065, FOOT, SPRING, 0.38, 0.425, bevel=0.006) for s in (-1, 1)]
    out += [block(s * (W + 0.07) - 0.09, s * (W + 0.07) + 0.09, SPRING - 0.07, SPRING + 0.015, 0.36, 0.45, bevel=0.010) for s in (-1, 1)]
    out.append(prism([(-0.12, 0.98), (0.36, 0.98), (0.40, 1.00), (0.40, 1.03), (0.46, 1.05), (0.48, 1.07), (0.48, 1.11), (0.45, 1.13), (-0.12, 1.13)], -1.40, 1.40, 'x'))
    out += [move(walls.scroll_bracket(0.42, 0.52, 0.20), s * 1.02, 0.985, 0.0) for s in (-1, 1)]
    out.append(prism([(-0.12, 3.40), (0.46, 3.40), (0.46, 3.46), (0.485, 3.47), (0.485, 3.55), (0.44, 3.56), (0.44, 3.66), (0.50, 3.69), (0.58, 3.72), (0.60, 3.78), (-0.12, 3.78)], -1.34, 1.34, 'x'))
    return join(*out)


def head(pointed):
    """What it wears: a gable, its field sunk between two raking bars, or a low bow."""
    if pointed:
        return join(prism([(-1.30, 3.78), (1.30, 3.78), (0, 4.36)], -0.12, 0.42, 'z'), *[raking(s) for s in (-1, 1)])
    bow = [(1.42 * math.sin(b), 3.80 + 0.58 * (math.cos(b) - 0.30) / 0.70) for b in np.linspace(-1.26, 1.26, 10)]
    return join(prism([(x * 0.94, y - 0.02) for x, y in bow], -0.12, 0.42, 'z'), tkit.loft([[(x, y - 0.03, -0.12), (x, y - 0.03, 0.58), (x * 1.03, y + 0.07, 0.60), (x * 1.03, y + 0.07, -0.12)] for x, y in bow]))


def tooth(x0, x1, deep, out):
    """A dentil hung from y = 0 against z = 0: the four sides of it that show."""
    V = [(x, y, z) for z in (0.0, out) for y in (-deep, 0.0) for x in (x0, x1)]
    F = (4, 5, 7, 6), (0, 1, 5, 4), (0, 4, 6, 2), (1, 3, 7, 5)
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(F, dtype=np.int64).ravel(), np.full(4, 4, dtype=np.int64))


def aedicules(m, spots):
    """Little temple fronts on the drum, at (degrees, pointed or bowed, what stands in it)."""
    every = [on(a) for a, _, _ in spots]
    lay(m, STONE, made('west-aedicule', body), every)
    for pointed in (True, False):
        some = [on(a) for a, p, _ in spots if p == pointed]
        lay(m, STONE, made(('west-gable', pointed), head, pointed), some)
        lay(m, 'stone-plaster-ochre' if pointed else 'stone-dado', made('west-niche', lambda: looks_out(niche())), some)
        lay(m, FACE, made('west-wreath', laurel), [T @ shift(0, 3.99 if pointed else 4.02, 0.425) @ size(1.25) for T in some])
    lay(m, FACE, made('west-shell', lambda: looks_out(shell())), every)
    lay(m, FACE, made('west-dentil', lambda: whole(tkit.merge([tooth(x - 0.036, x + 0.036, 0.085, 0.085) for x in np.linspace(-1.24, 1.24, 20)]))), [T @ shift(0, 3.70, 0.42) for T in every])
    columns = [T @ shift(s * 0.97, FOOT, 0.44) for T in every for s in (-1, 1)]
    lay(m, 'stone-granite', made('west-shaft', small_shaft), columns)
    lay(m, FACE, made('west-column-ends', lambda: thin(geo(column_ends()), 560)), columns)
    stand(m, [on(a) for a, _, kind in spots if kind == 'bust'], [on(a) for a, _, kind in spots if kind == 'bay'])


def raking(s):
    """One raking cornice of a gable, from its foot to the ridge."""
    x0, y0, x1, y1 = s * 1.42, 3.76, 0.0, 4.36
    side = [(-0.12, 0.0), (0.50, 0.0), (0.56, 0.03), (0.60, 0.06), (0.60, 0.115), (-0.12, 0.115)]
    return tkit.loft([[(x, y + up, z) for z, up in side] for x, y in ((x0, y0), (x1, y1))])


def small_shaft():
    """A column's shaft, 1.93 m: it swells a little and narrows to its neck."""
    return lathe([(0, 0.17), (0.098, 0.17), (0.092, 0.20), (0.094, 0.70), (0.090, 1.30), (0.080, 2.02), (0.086, 2.04), (0, 2.04)], 15)


def column_ends():
    """Its base and its capital: eight leaves in one row, two scrolls to a side, a hollow-sided slab."""
    base = join(block(-0.135, 0.135, 0, 0.055, -0.135, 0.135, bevel=0.006), lathe([(0, 0.05), (0.128, 0.055), (0.136, 0.075), (0.126, 0.098), (0.108, 0.106), (0.106, 0.124), (0.116, 0.138), (0.112, 0.160), (0.098, 0.172), (0, 0.172)], 20))
    bell = lathe([(0, 2.02), (0.084, 2.02), (0.082, 2.12), (0.100, 2.22), (0.125, 2.25), (0, 2.25)], 16)
    slab = block(-0.150, 0.150, 2.25, 2.30, -0.150, 0.150, bevel=0.010)
    out = [geo(join(base, bell, slab))]
    for k in range(8):
        one = temple.leaf(0.60, 0.16)
        for v in one.verts:
            v.co *= 0.165
        out.append(geo(turn(move(one, 0, 2.035, 0.070), 'y', 45 * k + 22.5)))
    curl = lambda s: tube([(s * (0.03 + 0.10 * t), 2.13 + 0.10 * math.sin(2.6 * t), 0.100 + 0.045 * t) for t in np.linspace(0, 1, 6)] + [(s * 0.128, 2.185, 0.150), (s * 0.112, 2.175, 0.146), (s * 0.108, 2.198, 0.146)], 0.012, 5)
    out += [geo(turn(curl(s), 'y', 90 * k)) for k in range(4) for s in (-1, 1)]
    return tkit.merge(out)


def stand(m, busts, bays):
    """What is in the niches: a portrait with flowers at its foot, or a bay in an urn; candles by each."""
    was = library.ancestor(1)
    for (layer, mat), geos in was.parts.items():
        bust = whole(tkit.merge([(thin(g, (0.56 if g.tris > 1000 else 0.32) * g.tris) if g.tris > 400 else g).xf(shift(0, FOOT, 0.22) @ size(0.874, 0.874, 0.80)) for g in geos]))
        lay(m, FACE if mat == STONE else mat, bust, busts, layer)
    heads = [T @ shift(x, FOOT + 0.02, z) @ rot('x', 70) @ rot('y', 90 * k) @ size(0.055) for T in busts for k, (x, z) in enumerate(((-0.22, 0.40), (-0.28, 0.33), (0.30, 0.36), (0.19, 0.42), (0.26, 0.45)))]
    lay(m, 'stone-petal-red', walls.rose_head(), heads[::2], 'day')
    lay(m, 'stone-petal-white', walls.rose_head(), heads[1::2], 'day')
    for T in busts:
        candles(m, T, [(0.31, FOOT, 0.36, 0.16), (0.40, FOOT, 0.28, 0.24), (-0.33, FOOT, 0.34, 0.20), (-0.25, FOOT, 0.42, 0.11)], 143.0)
    pot = tkit.Model('pot')
    urn(pot)
    bay_tree(pot, 0.555)
    for T in bays:
        for (layer, mat), geos in pot.parts.items():
            for g in geos:
                if isinstance(g, tkit.Scattered) and len(g.mats) > 100:
                    g = scatter(g.proto, [M @ size(1.25) for M in g.mats[::2]])
                m.add(mat, g.xf(T @ shift(0, FOOT, 0.30) @ size(0.86, 0.94, 0.72)), layer)
        candles(m, T, [(0.38, FOOT, 0.38, 0.18), (-0.42, FOOT, 0.36, 0.13)], 110.0)


# -- between the aedicules and the slits

def pilaster():
    """A flat pier from the plinth to under the first cornice, two hollows down its face, a capital of three leaves."""
    out = [block(-0.24, 0.24, 1.0, 1.10, -0.1, 0.15, bevel=0.012), block(-0.215, 0.215, 1.10, 1.17, -0.1, 0.125, bevel=0.018),
           prism([(-0.19, -0.1), (-0.19, 0.095), (-0.135, 0.095), (-0.115, 0.070), (-0.045, 0.070), (-0.025, 0.095), (0.025, 0.095), (0.045, 0.070), (0.115, 0.070), (0.135, 0.095), (0.19, 0.095), (0.19, -0.1)], 1.17, 3.86, 'y'),
           block(-0.21, 0.21, 3.86, 3.905, -0.1, 0.115, bevel=0.010), block(-0.19, 0.19, 3.90, 4.30, -0.1, 0.09, bevel=0), block(-0.27, 0.27, 4.30, 4.385, -0.1, 0.19, bevel=0.014)]
    g = [geo(join(*out))]
    for x, high, lean in ((-0.13, 0.36, 9), (0.13, 0.36, -9), (0.0, 0.44, 0)):
        one = temple.leaf(0.62, 0.18)
        for v in one.verts:
            v.co *= high
        g.append(geo(move(turn(one, 'z', lean), x, 3.90, 0.075 if lean else 0.10)))
    return tkit.merge(g)


def panel(m, a, which):
    """A carved panel in a moulded frame: two scrolls back to back about a wreath, a dolphin over a wave, or a trade's own jar."""
    T = on(a, 2.62)
    lay(m, FACE, made('west-frame', frame, 1.42, 1.50, 0.050), [T @ shift(0, 0, -0.012) @ size(1, 1, 1.4)])
    m.add('stone-plaster-ochre' if which % 2 else 'stone-dado', geo(block(-0.69, 0.69, -0.73, 0.73, -0.12, 0.010, bevel=0)).xf(T))
    if which % 2:
        s = made('west-scroll', lambda: thin(geo(temple.scroll()), 300))
        lay(m, FACE, s, [T @ shift(x, y, 0.0) @ rot('z', turned) @ size(0.31, 0.31, 0.34) for x, y, turned in ((0.345, -0.36, 0), (0.345, 0.36, 90), (-0.345, 0.36, 180), (-0.345, -0.36, 270))])
        lay(m, FACE, made('west-boss', ball, 1.0, (0, 0, 0), 2), [T @ size(0.075, 0.075, 0.07)])
    else:
        lay(m, FACE, made('west-wreath', lambda: thin(geo(laurel()), 420)), [T @ shift(0, 0.06, 0.0) @ size(3.5, 3.5, 2.4)])
        tool(m, T @ shift(0, 0.09, 0.02) @ size(1.35), which // 2)


def tool(m, T, which):
    """What is made in the Workshop, by the tool it is made with: a hammer across a pair of compasses, a square and a plumb line, a book, a pen and a scroll."""
    out = []
    if which % 3 == 0:
        out += [move(turn(join(block(-0.014, 0.014, -0.25, 0.19, 0, 0.030, bevel=0), block(-0.085, 0.060, 0.17, 0.24, 0, 0.055, bevel=0.008)), 'z', 38), 0, 0, 0.02)]
        out += [tube([(0.0, 0.22, 0.045), (s * 0.05, 0.06, 0.045), (s * 0.115, -0.22, 0.040)], [0.016, 0.014, 0.004], 5) for s in (-1, 1)] + [ball(0.026, (0, 0.23, 0.045), 1)]
    elif which % 3 == 1:
        out += [block(-0.20, 0.16, -0.20, -0.155, 0, 0.032, bevel=0), block(-0.20, -0.155, -0.20, 0.20, 0, 0.032, bevel=0), tube([(0.05, 0.22, 0.03), (0.05, -0.05, 0.03)], 0.006, 5), move(lathe([(0, -0.09), (0.030, -0.03), (0.030, 0.0), (0.012, 0.025), (0, 0.03)], 8), 0.05, -0.06, 0.03)]
    else:
        out += [move(turn(block(-0.15, 0.15, -0.105, 0.105, 0, 0.035, bevel=0), 'z', 8), -0.02, -0.04, 0), move(turn(block(-0.004, 0.004, -0.105, 0.105, 0.03, 0.040, bevel=0), 'z', 8), -0.02, -0.04, 0), tube([(-0.12, 0.09, 0.04), (0.16, 0.20, 0.05)], [0.010, 0.004], 6), tube([(-0.16, 0.16, 0.03), (0.02, 0.23, 0.03)], 0.028, 10)]
    m.add('stone-bronze', geo(join(*out)).xf(T))


# -- the tall windows under the relieving arches

def window():
    """The marble of a window 2.4 m wide: a sill on three brackets, an arched frame, two mullions and a bar across."""
    half, sill, spring = 1.16, 5.86, 7.02
    line = [(-half, sill), *[(half * math.cos(b), spring + half * math.sin(b)) for b in np.linspace(math.pi, 0, 14)], (half, sill)]
    prof = [(0.0, -0.10), (0.0, 0.03), (0.03, 0.055), (0.12, 0.060), (0.14, 0.085), (0.18, 0.085), (0.20, 0.05), (0.20, -0.10)]      # out from the opening, and proud
    mid, rings = np.array([0, spring]), []
    for k, (x, y) in enumerate(line):
        d = np.array([x, y]) - mid if 0 < k < len(line) - 1 else np.array([math.copysign(1, x), 0.0])
        d = d / np.linalg.norm(d)
        rings.append([(x + d[0] * o, y + d[1] * o, z) for o, z in prof])
    out = [tkit.loft(rings)]
    out.append(prism([(-0.10, sill - 0.16), (0.14, sill - 0.16), (0.17, sill - 0.12), (0.23, sill - 0.09), (0.24, sill - 0.03), (0.21, sill), (-0.10, sill + 0.02)], -half - 0.36, half + 0.36, 'x'))
    out += [move(walls.scroll_bracket(0.20, 0.30, 0.13, False), x, sill - 0.155, -0.02) for x in (-1.08, 0.0, 1.08)]
    for x in (-0.40, 0.40):
        top = spring + math.sqrt(half * half - x * x)
        out.append(prism([(x - 0.075, -0.06), (x - 0.075, 0.03), (x - 0.045, 0.055), (x + 0.045, 0.055), (x + 0.075, 0.03), (x + 0.075, -0.06)], sill, top, 'y'))
    out.append(block(-half, half, spring - 0.06, spring + 0.06, -0.06, 0.045, bevel=0.012))
    return geo(join(*out))


def lattice():
    """Bronze bars crossed before the glass."""
    half, sill, spring = 1.15, 5.87, 7.02
    bars = []
    for s in (-1, 1):
        for k in range(-6, 7):
            c, pts = 0.36 * k, []
            for t in np.linspace(-1.8, 1.8, 73):                   # where the bar enters the opening and leaves it
                x, y = c + s * t, spring + t
                if abs(x) < half and y > sill and (y < spring or math.hypot(x, y - spring) < half):
                    pts.append((x, y))
            if len(pts) > 2:
                (x0, y0), (x1, y1) = pts[0], pts[-1]
                bars.append(tube([(x0, y0, 0.020 + 0.004 * s), (x1, y1, 0.020 + 0.004 * s)], 0.013, 3, caps=False))
    return geo(join(*bars))


def pane():
    half, sill, spring = 1.16, 5.86, 7.02
    pts = [(-half, sill), *[(half * math.cos(b), spring + half * math.sin(b)) for b in np.linspace(math.pi, 0, 17)], (half, sill)]
    return geo(prism(pts, -0.10, 0.004, 'z'))


# -- the slits: the room's own narrow lights, seven metres of glass between the bays (civic.py rotunda())

def slit():
    """What makes a window of a slit: a second, deeper frame round its first, a stone bar where each storey ends, a hood on two brackets, a sill."""
    out = [tkit.loft([[(s * (0.30 + o), y, z) for o, z in ((0.0, -0.05), (0.0, 0.14), (0.03, 0.17), (0.10, 0.17), (0.13, 0.13), (0.13, -0.05))] for y in (1.22, 8.52)]) for s in (-1, 1)]
    out += [block(-0.19, 0.19, y - 0.07, y + 0.07, -0.02, 0.10, bevel=0.012) for y in (3.30, 5.36, 7.20)]
    out += [prism([(-0.05, 8.50), (0.16, 8.50), (0.20, 8.56), (0.27, 8.60), (0.27, 8.68), (-0.05, 8.72)], -0.52, 0.52, 'x'), prism([(-0.05, 1.06), (0.16, 1.06), (0.22, 1.12), (0.22, 1.20), (0.18, 1.24), (-0.05, 1.25)], -0.54, 0.54, 'x')]
    return geo(join(*out))


def cames():
    """The bronze that holds its glass: one bar up the middle and one across every half metre, a stud where they cross."""
    ys = [y for y in np.arange(1.55, 8.4, 0.46) if min(abs(y - q) for q in (3.30, 5.36, 7.20)) > 0.12]
    return geo(join(block(-0.011, 0.011, 1.25, 8.55, 0.012, 0.040, bevel=0), *[block(-0.18, 0.18, y - 0.010, y + 0.010, 0.012, 0.034, bevel=0) for y in ys]))


# -- under and over the cornices

def bracket():
    """A bracket under the last cornice: a leaf on an S."""
    g = geo(walls.scroll_bracket(0.40, 0.17, 0.17, False))
    one = temple.leaf(0.55, 0.12)
    for v in one.verts:
        v.co *= 0.30
    return tkit.merge([g, geo(move(turn(one, 'x', 112), 0, -0.14, 0.05))])


def drum():
    m = tkit.Model('drum-dress')
    aedicules(m, [(a, k % 2 == 0, 'bay' if k % 2 else 'bust') for k, a in enumerate(BAYS)])
    flat = made('west-pilaster', pilaster)
    lay(m, FACE, flat, [on(a + s * d) for a in BAYS for s in (-1, 1) for d in (8.4, 18.6)] + [on(a) for a in (53.6, 306.4)])
    for k, a in enumerate(BAYS):
        for j, s in enumerate((-1, 1)):
            panel(m, a + s * 13.5, 2 * k + j + k % 2)
    for k, ribbon in enumerate(('stone-cloth-red', 'stone-cloth-cream')):
        garland(m, [on(a + s * 13.5, 4.16, -0.02) for a in BAYS[k::2] for s in (-1, 1)], k, ribbon, lamps=True)
    lay(m, STONE, made('west-window', window), [on(a) for a in ARCHES])
    lay(m, 'stone-bronze', made('west-lattice', lattice), [on(a) for a in ARCHES])
    lay(m, 'lit-window', made('west-pane', pane), [on(a) for a in ARCHES])
    lay(m, FACE, made('west-slit', slit), [on(a) for a in SLITS])
    lay(m, 'stone-bronze', made('west-cames', cames), [on(a) for a in SLITS])
    lay(m, 'lit-window', made('west-slit-pane', lambda: geo(block(-0.18, 0.18, 1.25, 8.55, -0.02, 0.016, bevel=0))), [on(a) for a in SLITS], 'day')      # by day sky in the glass; after hours the room's own violet behind it
    dentils = made('west-dentils', lambda: whole(tkit.merge([tooth(-0.068, 0.068, 0.15, 0.15).xf(shift(0, 0, -R) @ rot('y', 0.98 * (k - 2.5)) @ shift(0, 0, R)) for k in range(6)])))
    lay(m, FACE, dentils, [on(a, y, 0.13) for y in (4.74, 8.94) for a in np.arange(FIRST + 2.9, LAST - 2, 5.88)])
    m.add(FACE, geo(ring([(-0.05, 4.58), (0.13, 4.58), (0.13, 4.755), (-0.05, 4.755)])))
    m.add(FACE, geo(ring([(-0.05, 8.78), (0.13, 8.78), (0.13, 8.955), (-0.05, 8.955)])))
    lay(m, FACE, made('west-bracket', bracket), [on(a, 12.27, 0.12) for a in np.arange(FIRST + 1.5, LAST, 3.0)])
    lay(m, FACE, made('west-antefix', temple.antefix), [on(a, 12.68, 0.50) @ size(0.52) for a in np.arange(FIRST + 1.5, LAST, 3.0)])
    climb(m, None, 2.0, 7.6, 'east', 0, 0.30, gap=1.18, bloom='stone-petal-violet', night='lit-magenta', low=-0.2, flat=on(76.0))
    climb(m, None, 2.2, 8.4, 'west', 0, 0.30, gap=1.18, bloom='stone-petal-white', night='lit-cyan', low=-0.2, flat=on(293.0))
    foot(m)
    rooted(m)
    patch(m)
    wings(m)
    lay(m, 'stone-marble', made('west-wreath', lambda: thin(geo(laurel()), 420)), [on(a, 10.98, 0.0) @ size(4.4, 4.4, 3.0) for a in np.arange(67.5, 300, 22.5)])
    lay(m, 'stone-bronze', made('west-shield', lambda: turn(lathe([(0, 0.10), (0.06, 0.095), (0.09, 0.06), (0.24, 0.05), (0.30, 0.03), (0.34, 0.035), (0.35, 0.0), (0, 0.0)], 26), 'x', 90)), [on(a, 10.98, 0.0) for a in np.arange(67.5, 300, 22.5)])
    return m


def wings(m):
    """The bare sides of the block between the drum and the porch: a pair of the drum's windows, a frieze of scrolls under them, and roses."""
    for s in (-1, 1):
        side = lambda z, y=0.0, out=0.0, s=s: place(s * (11.40 + out), UP + y, z, 90 * s)
        at = [side(z) for z in (14.45, 17.15)]
        lay(m, STONE, made('west-window', window), at)
        lay(m, 'stone-bronze', made('west-lattice', lattice), at)
        lay(m, 'lit-window', made('west-pane', pane), at)
        lay(m, FACE, made('west-scroll', lambda: thin(geo(temple.scroll()), 300)), [side(15.8, 4.55) @ shift(x, 0, 0.02) @ rot('z', turned) @ size(0.42) for x, turned in ((-2.05, 180), (-1.20, 0), (1.20, 180), (2.05, 0))])
        lay(m, FACE, made('west-wreath', lambda: thin(geo(laurel()), 420)), [side(15.8, 4.60) @ shift(0, 0, 0.0) @ size(4.2, 4.2, 2.6)])
        m.add(FACE, geo(join(prism([(-0.02, 5.10), (0.10, 5.10), (0.16, 5.18), (0.16, 5.26), (-0.02, 5.30)], -2.75, 2.75, 'x'), prism([(-0.02, 3.86), (0.12, 3.90), (0.14, 3.98), (0.06, 4.02), (-0.02, 4.02)], -2.75, 2.75, 'x'))).xf(side(15.8)))
        climb(m, None, 1.7, 5.6, 'wing%d' % s, 0, 0.27, gap=1.18, bloom='stone-petal-red' if s > 0 else 'stone-fruit-rose', night='lit-magenta', flat=side(17.6 - 0.4 * (s > 0), -UP))


def acanthus():
    """One leaf of the living plant: lobed, folded on its rib, arching over."""
    V, L = [], []
    rows = ((0.0, 0.05, 0.0), (0.16, 0.13, 0.13), (0.24, 0.07, 0.18), (0.38, 0.19, 0.26), (0.47, 0.10, 0.28), (0.62, 0.19, 0.27), (0.71, 0.09, 0.25), (0.84, 0.12, 0.18), (1.0, 0.0, 0.04))
    for out, half, y in rows:
        V += [(-half, y + 0.30 * half, out), (0.0, y, out), (half, y + 0.30 * half, out)]
    for k in range(len(rows) - 1):
        a, b = 3 * k, 3 * k + 3
        for q in ((a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)):
            L += [*q, *q[::-1]]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L), np.full(len(L) // 4, 4))


def rooted(m):
    """What the birds have sown along the cornices: grass out of a joint, in a few places and no more."""
    r = tkit.rng('drum-ledge')
    grass = []
    for a, y, n in ((62, 5.02, 5), (118, 9.22, 7), (163, 5.02, 4), (219, 9.22, 6), (254, 12.70, 5), (283, 9.22, 7), (301, 5.02, 4)):
        for _ in range(n):
            grass.append(on(a + 2.2 * (r.random() - 0.5), y - 0.02, 0.14 + 0.20 * r.random()) @ rot('y', 360 * r.random()) @ size(0.46, 0.24 + 0.34 * r.random(), 0.46))
    m.add('stone-blade-grass', scatter(flora.card(1.0), grass))


def patch(m):
    """New stucco beside the scaffold, still wet at its edge, where the old had fallen."""
    for a, y, wide, high, seed in ((197.0, 7.3, 1.5, 1.0, 1), (205.8, 5.9, 0.8, 0.5, 5)):
        at = lambda u, v, a=a, y=y: (tuple((on(a + u * DEG, y + v) @ np.array([0, 0, 0.022, 1.0]))[:3]), tuple(on(a + u * DEG)[:3, 2]))
        m.add('stone-plaster', trades.sheet(at, lambda b, w=wide, h=high: 1 / math.hypot(math.cos(b) / w, math.sin(b) / h), seed, n=30, sink=0.03))


def foot(m):
    """Along the foot: acanthus and box in drifts, a capital and a length of cornice that came down, and after hours what lights itself."""
    r = tkit.rng('drum-foot')
    box, grass, leaves_ = [], [], []
    for a in np.arange(FIRST + 4, LAST - 4, 2.8):
        thick = 0.5 + 0.5 * math.sin(a * 0.19 + 0.6) + 0.25 * math.sin(a * 0.53)
        if 188 < a < 212:                                          # the scaffold's feet
            continue
        if thick > 0.62 and r.random() < 0.85:
            q, s = R + 0.62 + 0.25 * r.random(), 0.24 + 0.24 * r.random()
            x, z = q * math.sin(math.radians(a)), q * math.cos(math.radians(a))
            box.append((x, z, ('box', 'rosemary', 'box', 'rose')[int(4 * r.random())], 1.55 * s))
        for _ in range(1 + int(2 * r.random())):
            q, b = R + 0.50 + 0.5 * r.random() ** 2, math.radians(a + 2 * r.random())
            grass.append(place(q * math.sin(b), -0.04, q * math.cos(b), 360 * r.random()) @ size(0.34, 0.16 + 0.24 * r.random(), 0.34))
        if thick < 0.5 and r.random() < 0.42:
            q, b = R + 0.66, math.radians(a)
            leaves_ += [place(q * math.sin(b), -0.02, q * math.cos(b), 40 * k + 20 * r.random()) @ rot('x', -26 * (k % 2) - 8 * r.random()) @ size(0.44 + 0.16 * r.random()) for k in range(5)]
    bushes(m, box, 'drum')
    m.add('stone-blade-grass', scatter(flora.card(1.0), grass))
    lay(m, 'stone-leaf-pine', made('west-acanthus', acanthus), leaves_)
    for k, a in enumerate((58, 84, 100, 126, 149, 170, 215, 236, 259, 276, 300)):
        q = R + 0.72
        glow_ring(m, q * math.sin(math.radians(a)), q * math.cos(math.radians(a)), k, 6 + k % 4, 0.34)
