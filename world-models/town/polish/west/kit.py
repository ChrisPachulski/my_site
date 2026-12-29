# What the west's makers share: a climber that grows on any wall, candles in a row, a garland, and a thing's contact shade on open earth.
import math

import bpy  # noqa: F401
import numpy as np

import detail
import flora
import sculpt
import tkit
from polish import walls
from polish.square import lay, made, size
from tkit import TAU, ball, geo, join, lathe, move, place, rot, scatter, shift, tube


FAR = ((0.0, 0.0), (0.44, 0.10), (0.34, 0.62), (0.0, 1.0))         # a leaf's outline where nobody comes near it


def shoot(seed, outline=walls.IVY):
    """Ivy as it lies on a wall: two shoots of three leaves, one over another, about two of their lengths across, growing toward +y with their faces to +z."""
    r = tkit.rng(('west-shoot', seed))
    out = []
    for k, (x, y) in enumerate(((-0.25, 0.10), (0.35, -0.50))):
        out.append(walls.leaves(outline, 3, k + 3 * seed, 0.62, 0.38, under=False).xf(shift(x + 0.12 * r.gauss(0, 1), y + 0.12 * r.gauss(0, 1), 0.10 * k) @ rot('z', 44 * r.gauss(0, 1)) @ size(0.85 + 0.3 * r.random())))
    return tkit.merge(out)


def thin(g, tris):
    """A shape in fewer triangles, each corner's normal the one it had: for what is made finer than anybody comes near it."""
    V, at = np.unique(np.round(g.V, 4), axis=0, return_inverse=True)
    at, F, i = at.ravel(), {}, 0
    for c in g.C:                                                 # a face as it is, hollow-sided ones too; a carved shape can have one twice
        f = [int(k) for k in at[g.L[i:i + c]]]
        f = [k for n, k in enumerate(f) if k != f[n - 1]]
        if len(set(f)) > 2 and len(set(f)) == len(f):
            F.setdefault(tuple(sorted(f)) if isinstance(g, sculpt.Skin) else (i,), f)
        i += c
    mesh = bpy.data.meshes.new('thin')
    mesh.from_pydata(V.tolist(), [], list(F.values()))
    o = bpy.data.objects.new('thin', mesh)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('thin', 'DECIMATE').ratio = min(1.0, tris / g.tris)
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    done.calc_loop_triangles()
    P = np.array([v.co for v in done.vertices])
    T = np.array([t.vertices[:] for t in done.loop_triangles], dtype=np.int64)
    bpy.data.objects.remove(o)
    if not isinstance(g, sculpt.Skin):
        return tkit.Geo(P, T.ravel(), np.full(len(T), 3, dtype=np.int64))
    was = np.zeros_like(V)
    np.add.at(was, at[g.L], g.N)
    near = np.array([np.argmin(((V - p) ** 2).sum(axis=1)) for p in P])
    N = was[near] / np.maximum(np.linalg.norm(was[near], axis=1), 1e-9)[:, None]
    return sculpt.Skin(P, T, N[T.ravel()], np.zeros(T.size), g.ramp, g.finish)


def lion():
    """The fountain's lion on a grid twice as wide: for a knocker, a spout, a cornice."""
    fine = sculpt.mould
    sculpt.mould = lambda field, step, tris, **k: fine(field, 1.9 * step, 0.34 * tris, **k)
    try:
        return detail.lion()
    finally:
        sculpt.mould = fine


WHOLE = {}                                                        # id of a shape that thrift.py is to leave in the triangles it has: the shape


def whole(g):
    WHOLE[id(g)] = g
    return g


def rose():
    """A rose a finger or two across, as a bush or a creeper has them by the dozen: seven petals in two rounds about a bud. walls.rose_head() is the one to hold."""
    V, L = [], []
    for n, long, lean, y in ((3, 0.42, 14, 0.02), (4, 0.56, 42, -0.02)):
        for k in range(n):
            P = rot('y', 360 * (k + 0.5 * (n == 4)) / n) @ shift(0, y, 0.10 * long) @ rot('x', lean) @ np.diag([long, long, long, 1.0])
            for way in (1, -1):
                b = len(V)
                V += [(P @ np.array([*p, 1.0]))[:3] for p in ((0, 0, 0), (0.36, 0.56, 0.02), (0, 1.0, 0.18), (-0.36, 0.56, 0.02))]
                L += [b, b + 1, b + 2, b, b + 2, b + 3] if way > 0 else [b, b + 2, b + 1, b, b + 3, b + 2]
    petals = tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(len(L) // 3, 3, dtype=np.int64))
    return whole(tkit.merge([geo(lathe([(0, 0.0), (0.15, 0.12), (0.15, 0.36), (0, 0.44)], 5)), petals]))


def climb(m, wall, wide, high, seed, count=60, leaf=0.19, mat='stone-leaf-box', bloom=None, night=None, low=0.25, flat=None):
    """A climber on a wall. wall(u, y) is the 4x4 of a spot of its face, x along it, y up, z out. It winds up from one root at u = 0 in three stems that
    fork, thin at the foot and thick at the head. flat: the wall's 4x4 at (0, 0) when it is a flat one; its stems are then one shape, laid. bloom: a material for heads of flower by day; night: one for the few that glow after hours."""
    r = tkit.rng(('west-climb', seed if flat is None else 'flat'))
    if flat is not None:
        flat, wide, high = flat @ size(wide / 2.2, high / 5.0, 1.0), 2.2, 5.0
        wall = lambda u, y: flat @ shift(u, y, 0)
    ways = []
    for k in range(3):
        s, lean = (-1, 1, 0.2)[k], (0.42, 0.34, 0.9)[k]
        pts = [(s * wide * lean * t ** 1.2 + 0.09 * math.sin(4.1 * t + 2.0 * k) + 0.05 * (r.random() - 0.5), high * (0.72 + 0.14 * k) * t, 0.10 - 0.05 * min(1, 4 * t)) for t in np.linspace(0, 1, 8)]
        ways.append((pts, 0.040 - 0.006 * k, 0.0))
    for k in range(10):
        pts = ways[k % 3][0]
        i = 1 + int(6 * ((k + 0.5) / 10) ** 0.8)
        a, s = pts[i], -1 if (k // 2) % 2 else 1
        tip = (min(wide, max(-wide, a[0] + s * wide * (0.35 + 0.4 * r.random()))), min(high, a[1] + high * (0.10 + 0.16 * r.random())), 0.06)
        ways.append((sculpt.curve([a, ((a[0] + tip[0]) / 2, a[1] + 0.3 * (tip[1] - a[1]), 0.05), tip], 3), 0.016, i / 7))
    on = lambda p: (wall(p[0], p[1]) @ np.array([0, 0, p[2], 1.0]))[:3] if flat is None else p
    stems = lambda: geo(join(*[tube([tuple(on(p)) for p in pts], sculpt.along([q, q * 0.75, q * 0.35], len(pts)), 5 if q > 0.02 else 3, caps=False) for pts, q, _ in ways]))
    if flat is None:
        m.add('stone-bark', stems())
    else:
        lay(m, 'stone-bark', made('west-stems', stems), [flat])
        r = tkit.rng(('west-climb', seed))
    laid, heads = [[], [], []], []
    for _ in range(count):
        pts, q, t0 = ways[int(r.random() * 3)] if r.random() < 0.30 else ways[3 + int(r.random() * 10)]
        t = r.random() ** 0.7 * (len(pts) - 1.001)
        i = int(t)
        p = np.array(pts[i]) + (np.array(pts[i + 1]) - np.array(pts[i])) * (t - i)
        up = p[1] / high
        off = 0.05 + 0.13 * up
        p = p + np.array([r.gauss(0, off), r.gauss(0, off * 0.8), 0.02 + 0.10 * r.random() * (0.4 + up)])
        if p[1] < low or up < 0.3 and r.random() < 0.5:
            continue
        grown = leaf * (1.0 + 0.3 * r.random() if r.random() < 0.4 else 0.62 + 0.2 * r.random())
        M = wall(p[0], p[1]) @ walls.facing((0, 0, p[2]), (r.gauss(0, 0.75), -0.75 + r.gauss(0, 0.35), 0.18 + 0.25 * r.random()), (r.gauss(0, 0.42), 0.55 + r.gauss(0, 0.35), 1.0), grown)
        kind = int(r.random() * 2)
        laid[2 if M[1, 3] > 3.0 else kind].append(M)
        if bloom and up > 0.3 and r.random() < 0.55:
            heads.append(wall(p[0], p[1]) @ flora.outward((0, 0, p[2] + 0.05), (r.gauss(0, 0.5), 0.2 + r.gauss(0, 0.4), 1.0), 0.10 + 0.06 * r.random(), r.random() * TAU))
    for k, mats in enumerate(laid):
        if mats:
            m.add(mat, scatter(made(('west-shoot', k), shoot, *((k,) if k < 2 else (0, FAR))), mats))
    if heads:                                                      # a third of them glow after hours
        m.add(bloom, scatter(made('west-rose', rose), [h for k, h in enumerate(heads) if k % 3 or not night]))
        if night:
            m.add(bloom, scatter(made('west-rose', rose), heads[::3]), 'day')
            m.add(night, scatter(made('west-rose', rose), heads[::3]), 'night')


def cushion():
    """Moss as it lies on a stone: a crust a metre in radius, of low pads run into one another, thin at its edge."""
    r, out = tkit.rng('west-moss'), []
    for k in range(5):
        a, d, q = 2.4 * k, 0.60 * (k / 5) ** 0.6, 0.56 - 0.045 * k
        out.append(move(flora.rough(tkit.lathe([(q, -0.03), (q * 0.80, 0.11), (0, 0.21)], 6), 0.10, 3.1, k), d * math.sin(a), 0.03 * r.random(), d * math.cos(a)))
    return join(*out)


def moss(m, at, layer='shell'):
    """Moss at 4x4s, a few centimetres across: each says where, and size() how much."""
    lay(m, 'stone-leaf-olive', made('west-moss', cushion), at, layer)


def candle():
    """A candle burnt part way, its wax run over: 1 high, 0.3 across."""
    return lathe([(0, 0), (0.26, 0), (0.24, 0.05), (0.155, 0.10), (0.165, 0.80), (0.10, 1.0), (0, 0.93)], 7)


def candles(m, at, spots, watts=0.0, layer='night'):
    """Candles at spots [(x, y, z, high)] of the frame at, lit; one light for them all when watts is given."""
    lay(m, 'stone-wax', made('west-candle', candle), [at @ shift(x, y, z) @ size(h * 0.32 + 0.02, h, h * 0.32 + 0.02) for x, y, z, h in spots], layer)
    lay(m, 'lit-lamp', made('west-flame', lambda: lathe([(0, 0), (0.30, 0.18), (0.34, 0.36), (0, 1.1)], 6)), [at @ shift(x, y + h * 0.95, z) @ size(0.030, 0.062, 0.030) for x, y, z, h in spots], layer)
    if watts:
        p = at @ np.array([sum(s[0] for s in spots) / len(spots), max(s[1] + s[3] for s in spots) + 0.10, max(s[2] for s in spots) + 0.10, 1.0])
        m.light(tuple(float(v) for v in p[:3]), 'lit-lamp', watts, 0.1, layer)


def bunch():
    """Five leaves about a stem, their tips out, 1 m across: what a garland is bound of."""
    out = []
    for k in range(6):
        a = 60 * k
        long = 0.50 if k % 2 else 0.42
        V = [(0, 0, 0.02), (0.13, 0.05, long * 0.5), (-0.13, 0.05, long * 0.5), (0, 0.16, long * 0.5), (0, 0.05, long)]
        out.append(tkit.Geo(np.array(V, dtype=np.float64), np.array([0, 3, 1, 0, 2, 3, 1, 3, 4, 3, 2, 4]), np.full(4, 3)).xf(rot('y', a) @ rot('x', -10 + 14 * (k % 3))))
    return tkit.merge(out)


def band(pts, wide, twist):
    """A flat ribbon along pts, seen from both sides, its breadth lying across the way it goes in x and y and turning out of the wall as it falls."""
    line = np.array(sculpt.curve([np.array(p, dtype=float) for p in pts], 2))
    ws = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(wide)), wide) / 2
    d = np.gradient(line, axis=0)
    out = np.stack([-d[:, 1], d[:, 0], np.zeros(len(d))], axis=1)
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    a = np.radians(twist) * np.sin(np.linspace(0, 1, len(line)) * 5.0)
    side = out * np.cos(a)[:, None] + np.array([0, 0, 1.0]) * np.sin(a)[:, None]
    n, V, L = len(line), [], []
    for lift, way in ((0.0012, 1), (-0.0012, -1)):
        at = len(V)
        V += [p for i in range(n) for p in (line[i] + side[i] * ws[i] + (0, 0, lift), line[i] - side[i] * ws[i] + (0, 0, lift))]
        for i in range(n - 1):
            f = (at + 2 * i, at + 2 * i + 1, at + 2 * i + 3, at + 2 * i + 2)
            L += f if way > 0 else f[::-1]
    V, L = np.array(V), np.array(L).reshape(-1, 4)
    A = V[L[0]]
    return tkit.Geo(V, (L if np.cross(A[1] - A[0], A[2] - A[0])[2] > 0 else L[:, ::-1]).ravel(), np.full(len(L), 4))


def festoon(part):
    """A garland 2.4 m from hook to hook, sagging 0.44, about its middle at the height of its hooks: its leaves, its fruit, its lamps, or the ribbons it is tied with."""
    r, n = tkit.rng('festoon'), 10
    line = lambda t: (2.4 * (t - 0.5), -0.44 * 4 * t * (1 - t))
    out = []
    if part == 'ribbons':
        for s in (-1, 1):
            ends = [band([(0, 0.0, 0.055), (q * 0.030, -0.07, 0.074), (q * 0.060, -0.17, 0.060), (q * 0.052, -0.27, 0.074), (q * 0.082, -0.37, 0.058), (q * 0.078, -0.46 - 0.05 * (q > 0), 0.068)], (0.014, 0.034, 0.044, 0.047, 0.050, 0.054), 26 * q) for q in (-1, 1)]
            loops = [band([(0, 0.004, 0.066), (q * 0.055, 0.030, 0.086), (q * 0.125, 0.022, 0.080), (q * 0.142, -0.022, 0.070), (q * 0.095, -0.042, 0.082), (q * 0.035, -0.022, 0.076), (0, 0.0, 0.066)], (0.014, 0.034, 0.046, 0.048, 0.044, 0.030, 0.014), 0) for q in (-1, 1)]
            out.append(tkit.merge([g.xf(shift(1.2 * s, 0, 0)) for g in (*ends, *loops, geo(ball(0.026, (0, 0, 0.074), 1, (0.9, 1.1, 0.8))))]))
        return tkit.merge(out)
    leaf, berry = geo(bunch()), geo(lathe([(0, -1.0), (0.80, -0.60), (1.0, 0.10), (0.68, 0.74), (0, 1.0)], 7) if part == 'fruit' else ball(1.0, (0, 0, 0), 1))
    for k in range(n):
        t = (k + 0.5) / n
        u, v = line(t)
        fat = 0.62 + 0.42 * math.sin(math.pi * t)
        if part == 'leaves':
            out += [leaf.xf(shift(u, v + 0.03 * q, 0.075 + 0.02 * fat) @ rot('x', 78 + 34 * q) @ rot('y', 360 * r.random()) @ size(0.30 * fat, 0.42 * fat, 0.30 * fat)) for q in (-1, 1)]
        elif part == 'fruit' and k % 2 and 0.1 < t < 0.99:
            out.append(berry.xf(shift(u + 0.03 * r.gauss(0, 1), v - 0.03, 0.13 + 0.04 * fat) @ size(0.036 + 0.010 * r.random())))
        elif part == 'lamps' and k % 2 == 0:
            out.append(berry.xf(shift(u, v - 0.05, 0.15 + 0.04 * fat) @ size(0.030)))
    return whole(tkit.merge(out)) if part == 'fruit' else tkit.merge(out)


def garland(m, at, seed, ribbon='stone-cloth-violet', lamps=False):
    """Festoons of box and laurel at 4x4s (the middle between two hooks, x along the wall, z out of it): fat in the middle, tied at their ends with ribbons that hang."""
    lay(m, 'stone-leaf-box', made('west-festoon', festoon, 'leaves'), at)
    lay(m, ('stone-fruit-gold', 'stone-fruit-red', 'stone-fruit-rose')[seed % 3], made('west-festoon-fruit', festoon, 'fruit'), at)
    lay(m, ribbon, made('west-festoon-ribbons', festoon, 'ribbons'), at)
    if lamps:
        lay(m, 'lit-lamp', made('west-festoon-lamps', festoon, 'lamps'), at, 'night')


def ring(part):
    """Seven mushrooms as they come up together, a metre across: their stalks, or their caps."""
    r, out = tkit.rng('west-ring'), []
    stalk = geo(lathe([(0.15, 0), (0.085, 0.16), (0.075, 0.80)], 6))
    cap = geo(lathe([(0.06, 0.79), (0.42, 0.71), (0.39, 0.86), (0.23, 0.99), (0, 1.055)], 9))
    for k in range(7):
        a, d, h = 2.4 * k + 0.5 * r.random(), 0.5 * ((k + 0.3) / 7) ** 0.5, (0.27, 0.12, 0.20, 0.09, 0.15, 0.10, 0.23)[k]
        out.append((stalk if part == 'stalks' else cap).xf(shift(d * math.sin(a), -0.01, d * math.cos(a)) @ rot('x', 14 * (r.random() - 0.5)) @ size(0.95 * h, h, 0.95 * h)))
    return tkit.merge(out)


def glow_ring(m, x, z, seed, count=7, wide=0.5, y=0.0):
    """Mushrooms that light themselves, in the town's frame, after hours: seven in one colour, and a ring of small ones beside in another."""
    r = tkit.rng(('west-caps', seed))
    for k, s in enumerate((1.0, 0.62) if count > 6 else (0.9,)):
        at = [place(x + 1.1 * wide * k * math.sin(seed), y, z + 1.1 * wide * k * math.cos(seed), 360 * r.random()) @ size(2 * wide * s, 0.72 + 0.32 * s, 2 * wide * s)]
        lay(m, 'stone-petal-white', made('west-ring-stalks', lambda: whole(ring('stalks'))), at, 'night')
        lay(m, ('lit-cyan', 'lit-magenta', 'lit-violet', 'lit-cyan')[(seed + k) % 4], made('west-ring-caps', lambda: whole(ring('caps'))), at, 'night')
