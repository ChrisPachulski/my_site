# What stands at the odeon's back: the players' store, a tiled lean-to with a place for every thing the plays need, and the players' door
# with its hood, its bench and its playbills. In the odeon's own frame, as districts/east_stage.py has it: the wall is at z = BACK, looking to -z.
import math
from functools import cache

import numpy as np

import parts
import tkit
from polish import market, square, walls
from polish.east import kit, yards
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

lay, size, made = kit.lay, kit.size, kit.made
BACK = -9.25
W, D, H0, H1 = 5.3, 1.9, 2.35, 3.05                                     # the store: along the wall, out from it, its eaves, its ridge
POSTS = (0.10, 1.85, 3.60, 5.20)
UP, DEEP, SHELF = (0.12, 1.25, 2.40, 3.55), 0.52, (0.42, 1.00, 1.58, 2.16)
DOOR = (2.6, 0.62, 0.14, 2.24, 0.02)                                    # the middle, a leaf's width, its foot, its head, its face's depth


def smoothed(pts, n=4):
    return [tuple(p) for p in square.smooth([tuple(map(float, p)) for p in pts], n)]


# -- masks

def cut_mask(kind, label):
    """A mask's skin cut by label(mean K, mean place) into Skins that meet corner to corner."""
    from districts.east_stage import MASK
    s = MASK(kind)
    T, N = s.L.reshape(-1, 3), s.N.reshape(-1, 3, 3)
    lab = label(np.asarray(s.K).reshape(-1, 3).mean(axis=1), s.V[T].mean(axis=1))
    return {key: yards.part(s.V, T, N, lab == key) for key in dict.fromkeys(lab.tolist())}


@cache
def masks_painted(kind):
    """A mask in the stuffs it is painted in: {'dark': mouth and eyes, 'face':, 'hair': hair and beard}."""
    parts_ = cut_mask(kind, lambda k, P: np.where(k < 0.5, 'dark', np.where(k > 1.5, 'hair', 'face')))
    return {key: kit.fine(g) for key, g in parts_.items()}


def kept(kind, tell):
    """cut_mask()'s pieces, thinned less than what is not looked in the face."""
    return {key: kit.fine(g) for key, g in cut_mask(kind, tell).items()}


@cache
def mask_half():
    """The one on the stool: white and red on one side, bare wood on the other."""
    return kept('comic', lambda k, P: np.where(k < 0.5, 'dark', np.where(P[:, 0] + 0.03 * np.sin(38 * P[:, 1]) < 0.01, 'bare', np.where(k > 1.5, 'hair', 'face'))))


def masks(m, spots):
    """Each (kind, 4x4, the face's stuff, the hair's)."""
    by = {}
    for kind, M, face, hair in spots:
        for key, mat in (('dark', 'stone-soot'), ('face', face), ('hair', hair)):
            by.setdefault((kind, key, mat), []).append(M)
    for (kind, key, mat), Ms in by.items():
        if key in masks_painted(kind):
            lay(m, mat, masks_painted(kind)[key], Ms)


# -- cloth

@cache
def garment(cut):
    """A costume on its hanger, hung from y = 0, its front to +z: {'cloth':, 'trim':, 'sash':}. 0 a tunic to the knee, short in the sleeve;
    1 a robe to the ground, its sleeves wide; 2 a cloak that falls from the shoulders in deep pleats."""
    r = tkit.rng(('garment', cut))
    p = [6 * r.random() for _ in range(4)]
    fall, belt, n = (0.98, 0.50, 28), (1.34, 0.46, 30), (1.24, None, 30)
    fall, belt, n = (fall, belt, n)[cut]
    vs = [0.0, 0.04, 0.14, 0.28, 0.42, 0.46, 0.50, 0.64, 0.82, 0.925, 0.955, 1.0]
    rows = []
    for v in vs:
        wide = np.interp(v, (0, 0.03, 0.09, 0.18, 0.45, 0.50, 0.56, 1.0), ((0.070, 0.13, 0.205, 0.200, 0.165, 0.158, 0.172, 0.235), (0.070, 0.14, 0.215, 0.205, 0.160, 0.150, 0.175, 0.275), (0.075, 0.16, 0.225, 0.235, 0.245, 0.250, 0.255, 0.300))[cut])
        deep = np.interp(v, (0, 0.03, 0.18, 0.48, 0.56, 1.0), (0.050, 0.058, 0.080, 0.066, 0.082, 0.120))
        fold = np.interp(v, (0, 0.10, 0.30, 0.47, 0.60, 1.0), (0.0, 0.05, 0.16, 0.13, 0.26, 0.42)) * (1.25 if cut == 2 else 1.0)
        row = []
        for j in range(n):
            a = TAU * j / n
            f = 1 + fold * (0.62 * math.sin((9 + cut) * a + p[0] + 0.7 * v) + 0.38 * math.sin(5 * a + p[1] - 1.2 * v))
            s, c = math.sin(a), math.cos(a)
            drop = 0.020 * math.sin(3 * a + p[2]) * v - (0.045 * max(0.0, c) ** 3 if v == 0 else 0)
            row.append((wide * math.copysign(abs(s) ** 0.8, s) * (1 + 0.12 * (f - 1)), -0.035 - fall * v + drop - 0.030 * abs(s) * (v < 0.05), deep * c * f + 0.012 * math.sin(4 * v + p[3])))
        rows.append(row)
    front = lambda j: abs((j + 0.5) / n - round((j + 0.5) / n))          # noqa: E731  # 0 at the middle of the breast
    label = []
    for i in range(len(vs) - 1):
        for j in range(n):
            key = 'cloth'
            if vs[i] >= 0.925 and i < len(vs) - 2 or i == 0:
                key = 'trim'
            if cut == 0 and 0.055 < front(j) < 0.085 or cut == 2 and front(j) < 0.025:
                key = 'trim'
            if belt and 4 <= i <= 5:
                key = 'sash'
            label.append(key)
    out = {k: [g] for k, g in yards.stuffs(yards.quads(np.array(rows), True), label).items()}
    if cut < 2:                                                          # sleeves: from under the shoulder, out and down, open at the cuff
        for s in (-1, 1):
            q = ((0.0, 0.070, 0.0), (0.10, 0.076, 0.3), (0.72, 0.092, 1.0), (0.86, 0.096, 1.0), (1.0, 0.098, 1.0)) if cut == 0 else ((0.0, 0.072, 0.0), (0.12, 0.078, 0.3), (0.45, 0.095, 0.8), (0.86, 0.135, 1.0), (0.93, 0.142, 1.0), (1.0, 0.146, 1.0))
            long, away = (0.30, 0.19) if cut == 0 else (0.62, 0.20)
            sl = []
            for t, rad, f in q:
                cx, cy = s * (0.150 + away * math.sin(min(1.0, 1.25 * t) * 1.5)), -0.135 - long * t ** 1.15
                sl.append([(cx + rad * 0.62 * math.sin(b) * (1 + 0.16 * f * math.sin(5 * b + p[1])), cy - 0.05 * f * s * math.sin(b) * (cut == 0), rad * math.cos(b) * (1 + 0.16 * f * math.sin(6 * b + p[2]))) for b in (TAU * j / 11 for j in range(11))])
            lab = ['trim' if i == len(q) - 2 else 'cloth' for i in range(len(q) - 1) for _ in range(11)]
            for k, g in yards.stuffs(yards.quads(np.array(sl), True), lab).items():
                out.setdefault(k, []).append(g)
    return {k: square.skins(g) if len(g) > 1 else g[0] for k, g in out.items()}


@cache
def hanger():
    """A bent stick with a hook."""
    return geo(join(tube(smoothed([(-0.19, -0.100, 0), (-0.10, -0.050, 0), (0, -0.030, 0), (0.10, -0.050, 0), (0.19, -0.100, 0)]), 0.010, 8), tube([(0, -0.032, 0), (0, 0.004, 0), (0.010, 0.028, 0), (0, 0.044, 0), (-0.014, 0.036, 0)], 0.0035, 6)))


@cache
def sash_end():
    """The knot at a belt and its two ends."""
    return geo(join(ball(0.021, (0, 0, 0), 2, (1.2, 0.9, 0.8)), *[loft([[(s * (0.008 + 0.05 * t) - w, -0.36 * t * (0.8 if s > 0 else 1), 0.006 + 0.012 * math.sin(5 * t)), (s * (0.008 + 0.05 * t) + w, -0.36 * t * (0.8 if s > 0 else 1), 0.006), (s * (0.008 + 0.05 * t) + w, -0.36 * t * (0.8 if s > 0 else 1), 0.0), (s * (0.008 + 0.05 * t) - w, -0.36 * t * (0.8 if s > 0 else 1), 0.0)] for t, w in ((0, 0.010), (0.3, 0.015), (0.7, 0.019), (1.0, 0.022))]) for s in (-1, 1)]))


def costume(m, M, cut, cloth, trim, sash, hung=True):
    yards.set_down(m, garment(cut % 2), {'cloth': cloth, 'trim': trim, 'sash': sash or trim}, M)
    if cut < 2:
        lay(m, sash, made('sash-end', sash_end), [M @ shift(0.03, (-0.51, -0.68)[cut], 0.075)])
    if hung:
        lay(m, 'stone-wood-worn', made('hanger', hanger), [M])


# -- things of the plays

@cache
def bay_leaf():
    P = np.array([[(w * s, 0.10 * math.sin(2.6 * t) + 0.18 * w * abs(s), t) for s in (-1, 0, 1)] for t, w in ((0, 0.02), (0.2, 0.13), (0.5, 0.19), (0.8, 0.12), (1.0, 0.01))])
    return yards.both_sides(P, ['a'] * 8, 0.012, (0, 1, 0))['a']


def laurel(m, M, r=0.115, mat='stone-gold'):
    """A wreath lying about M's y axis, open at the brow."""
    m.add('stone-bronze', geo(tube([(r * math.sin(a), 0, r * math.cos(a)) for a in np.linspace(0.18, TAU - 0.18, 25)], 0.0045, 6)).xf(M))
    at = []
    for s in (-1, 1):
        for k in range(12):
            a = s * (math.pi - 0.05 - k * 0.245)
            for side in (-1, 0, 1):
                at.append(M @ rot('y', math.degrees(a)) @ shift(0, 0.004 * side, r) @ rot('y', -s * 90 + side * 28) @ rot('x', -18 * (side == 0) - 8 * side) @ size(0.062, 0.062, 0.062))
    lay(m, mat, bay_leaf(), at)


def crown(m, M):
    m.add('stone-gold', [g.xf(M) for g in (geo(lathe([(0.084, 0), (0.094, 0), (0.097, 0.006), (0.092, 0.012), (0.093, 0.040), (0.098, 0.046), (0.094, 0.052), (0.085, 0.052), (0.084, 0)], 32)), *[geo(turn(join(tube([(0, 0.045, 0.090), (0, 0.082, 0.099), (0, 0.125, 0.112)], [0.013, 0.009, 0.003], 8), ball(0.0085, (0, 0.130, 0.113), 1)), 'y', 45 * k)) for k in range(8)])])
    lay(m, 'stone-paint-red', made('gem', lambda: geo(ball(1, (0, 0, 0), 2, (1, 1.2, 0.6)))), [M @ rot('y', 45 * k + 22.5) @ shift(0, 0.027, 0.094) @ size(0.0095) for k in range(8)])


def cushion(m, M, mat, w=0.15):
    n = 24
    rows = [[(w * q * math.copysign(abs(math.sin(a)) ** 0.55, math.sin(a)), y, w * q * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a))) for a in (TAU * j / n for j in range(n))] for q, y in ((0.02, 0.0), (0.72, 0.004), (0.96, 0.026), (1.0, 0.036), (0.94, 0.048), (0.70, 0.070), (0.35, 0.074), (0.02, 0.068))]
    lay(m, mat, made('cushion', lambda: square.soft(yards.quads(np.array(rows), True))), [M])


def horns(m, M):
    """A satyr's horns and ears on a leather band, on their block."""
    ridge = lambda t, k: 0.024 * (1 - 0.86 * t) * (1 + 0.10 * (k % 2))    # noqa: E731
    pts = [(0.045 + 0.085 * math.sin(2.7 * t), 0.10 + 0.17 * t - 0.05 * t * t, 0.03 - 0.16 * t * t + 0.05 * t) for t in np.linspace(0, 1, 19)]
    for s in (-1, 1):
        m.add('stone-horn', geo(tube([(s * x, y, z) for x, y, z in pts], [ridge(k / 18, k) for k in range(19)], 12)).xf(M))
    m.add('stone-leather', geo(join(lathe([(0.082, 0.070), (0.088, 0.070), (0.080, 0.108), (0.074, 0.108), (0.082, 0.070)], 28), *[loft([[(s * (0.080 + 0.10 * t), 0.075 + 0.03 * t + w, -0.004), (s * (0.080 + 0.10 * t), 0.075 + 0.03 * t, 0.012 - 0.01 * t), (s * (0.080 + 0.10 * t), 0.075 + 0.03 * t - w, -0.004), (s * (0.080 + 0.10 * t), 0.075 + 0.03 * t, -0.010)] for t, w in ((0, 0.010), (0.4, 0.024), (0.75, 0.017), (1, 0.002))]) for s in (-1, 1)])).xf(M))
    m.add('stone-wood-worn', geo(lathe([(0, 0), (0.062, 0), (0.064, 0.012), (0.050, 0.022), (0.056, 0.05), (0.074, 0.085), (0.066, 0.125), (0.035, 0.150), (0, 0.156)], 24)).xf(M))


def lyre(m, M):
    """A lyre on its foot, 0.52 high: a tortoise's shell with a skin over it, two horns, a yoke, seven strings."""
    m.add('stone-leather', geo(turn(lathe([(0.118, 0.0), (0.122, 0.010), (0.108, 0.040), (0.070, 0.066), (0, 0.076)], 28), 'x', -90)).xf(M @ shift(0, 0.125, 0)))
    m.add('stone-paint-cream', geo(turn(lathe([(0, 0.008), (0.090, 0.007), (0.119, 0.0), (0, -0.002)], 28), 'x', 90)).xf(M @ shift(0, 0.125, 0)))
    arm = smoothed([(0.070, 0.16, 0.0), (0.128, 0.25, 0.008), (0.140, 0.34, 0.012), (0.105, 0.43, 0.006), (0.112, 0.50, -0.006)])
    m.add('stone-cheese', [geo(tube([(s * x, y, z) for x, y, z in arm], list(np.linspace(0.015, 0.0075, len(arm))), 10)).xf(M) for s in (-1, 1)])
    m.add('stone-wood-worn', geo(join(tube([(-0.150, 0.445, 0.010), (0.150, 0.445, 0.010)], 0.0085, 10), block(-0.036, 0.036, 0.070, 0.080, 0.006, 0.020, bevel=0.002))).xf(M))
    yards.rods(m, 'stone-gold', [((M @ np.array([0.0095 * k, 0.076, 0.018, 1]))[:3], (M @ np.array([0.0145 * k, 0.446, 0.020, 1]))[:3], 0.0012) for k in range(-3, 4)])
    lay(m, 'stone-bronze', made('string-key', lambda: geo(lathe([(0, -0.012), (0.011, -0.010), (0.012, 0.010), (0, 0.012)], 10))), [M @ shift(0.0145 * k, 0.445, 0.010) @ rot('z', 90) @ size(1, 0.35, 1) for k in range(-3, 4)])


def drum(m, M, r=0.15, h=0.20):
    m.add('stone-paint-red', geo(lathe([(r * 0.97, 0.012), (r * 1.03, h * 0.5), (r * 0.97, h - 0.012)], 32)).xf(M))
    m.add('stone-paint-cream', geo(join(lathe([(0, h), (r * 0.92, h), (r, h - 0.006), (r * 1.01, h - 0.026), (r * 0.96, h - 0.026)], 32), lathe([(r * 0.96, 0.026), (r * 1.01, 0.026), (r, 0.004), (r * 0.9, 0), (0, 0)], 32))).xf(M))
    pts = [(1.045 * r * math.sin(TAU * k / 20), (0.028, h - 0.028)[k % 2], 1.045 * r * math.cos(TAU * k / 20)) for k in range(21)]
    m.add('stone-rope', geo(tube(pts, 0.0038, 5)).xf(M))


def thunder(m, M):
    """The jar that makes the thunder: a bronze pot with stones to roll in it, and more beside."""
    m.add('stone-bronze', geo(lathe([(0, 0), (0.10, 0), (0.125, 0.015), (0.182, 0.12), (0.196, 0.21), (0.180, 0.29), (0.150, 0.325), (0.172, 0.345), (0.178, 0.352), (0.168, 0.356), (0.138, 0.328), (0.166, 0.27), (0.15, 0.22), (0, 0.20)], 32)).xf(M))
    r = tkit.rng('thunder')
    lay(m, 'stone-tufa', made('thunder-stone', lambda: geo(ball(1, (0, 0, 0), 2, (1, 0.72, 0.86)))), [M @ place(0.085 * math.sin(2.4 * k) * (k > 0), 0.262 + 0.02 * (k % 3), 0.085 * math.cos(2.4 * k) * (k > 0), 77 * k, 0.040 + 0.012 * r.random()) for k in range(7)] + [M @ place(0.24 + 0.05 * k, 0.026, 0.10 - 0.09 * k, 50 * k, 0.038) for k in range(2)])


@cache
def sword(which=0):
    """A player's sword of wood, its point down at y = 0, its grip up: (blade, hilt)."""
    blade = loft([[(-w, y, 0), (0, y, t), (w, y, 0), (0, y, -t)] for y, w, t in ((0.0, 0.003, 0.001), (0.09, 0.026, 0.006), (0.30, 0.030 - 0.007 * which, 0.008), (0.56, 0.024, 0.008))])
    hilt = join(block(-0.062, 0.062, 0.556, 0.582, -0.016, 0.016, bevel=0.006), move(lathe([(0.012, 0), (0.017, 0.02), (0.013, 0.04), (0.017, 0.06), (0.012, 0.085), (0.026, 0.100), (0.029, 0.118), (0.016, 0.137), (0, 0.140)], 16), 0, 0.58, 0))
    return geo(blade), geo(hilt)


def arms(m, M):
    """Two wooden swords and a spear in a stand 0.6 wide."""
    m.add('stone-timber', [geo(b).xf(M) for b in (block(-0.30, 0.30, 0.0, 0.05, -0.13, 0.13, bevel=0.012), *[block(s * 0.27 - 0.022, s * 0.27 + 0.022, 0.05, 0.62, -0.022, 0.022, bevel=0.006) for s in (-1, 1)], block(-0.31, 0.31, 0.44, 0.475, 0.020, 0.050, bevel=0.006), block(-0.31, 0.31, 0.44, 0.475, -0.050, -0.020, bevel=0.006))])
    lay(m, 'stone-gold', made('knob', lambda: geo(ball(0.030, (0, 0.645, 0), 2))), [M @ shift(s * 0.27, 0, 0) for s in (-1, 1)])
    for k, (x, tip) in enumerate(((-0.13, 5), (0.02, -4))):
        blade, hilt = sword(k)
        lay(m, 'stone-petal-white' if k else 'stone-wood-worn', blade, [M @ shift(x, 0.052, 0) @ rot('z', tip)])
        lay(m, ('stone-paint-red', 'stone-paint-blue')[k], hilt, [M @ shift(x, 0.052, 0) @ rot('z', tip)])
    S = M @ shift(0.16, 0.05, 0) @ rot('z', -3)
    m.add('stone-wood-worn', geo(tube([(0, 0, 0), (0.004, 0.9, 0), (0, 1.72, 0)], [0.013, 0.014, 0.012], 12)).xf(S))
    m.add('stone-gold', geo(loft([[(-w, y, 0), (0, y, t), (w, y, 0), (0, y, -t)] for y, w, t in ((1.70, 0.012, 0.012), (1.76, 0.013, 0.010), (1.81, 0.036, 0.009), (1.98, 0.002, 0.001))])).xf(S))
    m.add('stone-cloth-red', geo(loft([[(q * math.sin(a) * (1 + 0.2 * math.sin(5 * a)), y, q * math.cos(a)) for a in (TAU * j / 15 for j in range(15))] for y, q in ((1.71, 0.013), (1.66, 0.030), (1.56, 0.036))])).xf(S))


def wings(m, M):
    """Wings on a frame, spread 1.3, hung by cords from the roof; M's z looks at who comes."""
    by = {}
    for s in (-1, 1):
        for row, (n, z, long0, long1, mat) in enumerate(((11, 0.0, 0.26, 0.46, 'stone-petal-white'), (9, 0.016, 0.17, 0.25, 'stone-cheese'), (7, 0.030, 0.10, 0.14, 'stone-paint-red'))):
            for k in range(n):
                t = k / (n - 1)
                root = np.array([s * (0.07 + 0.42 * t), 0.02 + 0.17 * math.sin(2.2 * t), z + 0.002 * k])
                a = math.radians(-86 + 92 * t ** 1.25)
                d = np.array([s * math.cos(a), math.sin(a), 0.0])
                L = (long0 + (long1 - long0) * math.sin(1.9 * t)) 
                F = np.eye(4)
                F[:3, 1], F[:3, 2] = (0, 0, L * 0.35), d * L
                F[:3, 0] = np.cross((0, 0, 1.0), d) * L * (1.15 if row == 0 else 1.6)
                F[:3, 3] = root
                by.setdefault(mat, []).append(M @ F)
    for mat, Ms in by.items():
        lay(m, mat, made('feather', square.feather), Ms)
    arm = [(0.05, -0.02), (0.16, 0.12), (0.30, 0.19), (0.49, 0.16)]
    m.add('stone-wood-worn', [geo(tube(smoothed([(s * x, y + 0.012, 0.040) for x, y in arm]), 0.011, 8)).xf(M) for s in (-1, 1)] + [geo(block(-0.07, 0.07, -0.16, 0.10, 0.02, 0.05, bevel=0.012)).xf(M)])
    m.add('stone-leather', [geo(tube(smoothed([(s * 0.045, 0.08, 0.05), (s * 0.085, 0.0, 0.10), (s * 0.045, -0.13, 0.05)]), 0.008, 6)).xf(M) for s in (-1, 1)])
    m.add('stone-rope', [geo(tube([(s * 0.30, 0.20, 0.04), (s * 0.26, 0.62, 0.04)], 0.004, 5)).xf(M) for s in (-1, 1)])


@cache
def scroll():
    """A play rolled on its rod, 0.30 long along +z from 0: (paper, rod)."""
    paper = [(0.0, 0.002)] + [(0.024 - 0.020 * k / 10, 0.003 * (k % 2)) for k in range(9, -1, -1)]
    return geo(turn(join(lathe(paper + [(0.0245, 0.29), (0.0, 0.292)], 20)), 'x', 90)), geo(turn(lathe([(0, -0.030), (0.007, -0.030), (0.009, -0.022), (0.005, -0.014), (0.005, 0.01), (0, 0.01)], 12), 'x', 90))


SIGNS = {'sun': lambda: join(lathe([(0, 0), (0.42, 0), (0.42, 0.10), (0.36, 0.14), (0, 0.16)], 24), *[turn(prism([(-0.09, 0.50), (0.09, 0.50), (0, 0.92)], 0, 0.08, 'y'), 'y', 45 * k) for k in range(8)]),
         'moon': lambda: prism([(0.8 * math.cos(a), 0.8 * math.sin(a)) for a in np.linspace(0.6, TAU - 0.6, 9)] + [(0.22 + 0.62 * math.cos(a), 0.62 * math.sin(a)) for a in np.linspace(TAU - 0.85, 0.85, 7)], 0, 0.10, 'y'),
         'star': lambda: prism([((0.9, 0.38)[k % 2] * math.sin(math.pi * k / 5), (0.9, 0.38)[k % 2] * math.cos(math.pi * k / 5)) for k in range(10)], 0, 0.10, 'y'),
         'wave': lambda: join(*[tube([(-0.8 + 0.1 * i, 0.03, d + 0.13 * math.sin(1.25 * i)) for i in range(17)], 0.065, 6) for d in (-0.32, 0.02, 0.36)])}


def sign(m, M, what, q, mat):
    """A painted sign on what M's +z looks out of, q from its middle to its edge."""
    lay(m, mat, made('sign-' + what, lambda: geo(SIGNS[what]())), [M @ rot('x', 90) @ size(q, 0.03, q)])


def box(m, M, w, h, d, mat, trim, what):
    """A painted box with a lid that oversails, corners bound, and its sign."""
    m.add(mat, geo(block(-w / 2, w / 2, 0.008, h * 0.80, -d / 2, d / 2, bevel=0.006)).xf(M))
    m.add(trim, [geo(b).xf(M) for b in (block(-w / 2 - 0.010, w / 2 + 0.010, h * 0.80, h * 0.92, -d / 2 - 0.010, d / 2 + 0.010, bevel=0.006), block(-w / 2 + 0.02, w / 2 - 0.02, h * 0.92, h, -d / 2 + 0.02, d / 2 - 0.02, bevel=0.008), block(-w / 2 - 0.006, w / 2 + 0.006, 0, 0.030, -d / 2 - 0.006, d / 2 + 0.006, bevel=0.004))])
    sign(m, M @ shift(0, h * 0.42, d / 2 + 0.001), what, min(w, h) * 0.27, trim)


@cache
def folded():
    """A cloth folded flat, 0.34 by 0.38: its layers show at the front."""
    r = tkit.rng('folded')
    return geo(join(*[block(-0.165 + 0.006 * r.random(), 0.165 - 0.006 * r.random(), 0.018 * k, 0.018 * k + 0.0205, -0.19, 0.19 + 0.006 * r.random(), bevel=0.008) for k in range(4)]))


def tag(m, S, spots):
    """The small painted tags on the shelves' edges, each (v, y, stuff, sign)."""
    board = made('tag', lambda: geo(block(-0.055, 0.055, -0.034, 0.034, 0, 0.008, bevel=0.003)))
    lay(m, 'stone-paint-cream', board, [S @ shift(v, y, 0) @ rot('z', 3 * math.sin(9 * v + y)) for v, y, _, _ in spots])
    for what in SIGNS:
        for mat in dict.fromkeys(t[2] for t in spots):
            some = [S @ shift(v, y, 0.008) @ rot('x', 90) @ size(0.024, 0.02, 0.024) for v, y, a, b in spots if (a, b) == (mat, what)]
            if some:
                lay(m, mat, made('sign-' + what, lambda what=what: geo(SIGNS[what]())), some)


# -- the store

def building(m, S):
    sawn = lambda *a: geo(market.sawn(*a)).xf(S)                         # noqa: E731
    z = D - 0.09
    m.add('stone-timber', [sawn((v, 0.10, z), (v, H0, z), 0.14, 0.14, 0.018) for v in POSTS] + [sawn((-0.10, H0 + 0.06, z), (W + 0.10, H0 + 0.06, z), 0.16, 0.16, 0.018), sawn((-0.10, H1 + 0.03, 0.19), (W + 0.10, H1 + 0.03, 0.19), 0.12, 0.12, 0.014)])
    m.add('stone-timber', [sawn((v + s * 0.04, H0 - 0.47, z), (v + s * 0.46, H0 + 0.01, z), 0.075, 0.065, 0.012) for v in POSTS for s in (-1, 1) if 0 < v + s * 0.46 < W])
    pegs = [((v + s * a, y, z - 0.01), (v + s * a, y, z + 0.082), 0.011) for v in POSTS for s, a, y in ((-1, 0.035, H0 - 0.05), (1, 0.035, H0 - 0.05), (1, 0.03, H0 - 0.43))]
    yards.rods(m, 'stone-wood-worn', [((S @ np.array([*a, 1]))[:3], (S @ np.array([*b, 1]))[:3], q) for a, b, q in pegs])
    lay(m, 'stone-travertine', made('store-pad', block, -0.15, 0.15, -0.1, 0.12, -0.15, 0.15, 0.028), [S @ shift(v, 0, z) @ rot('y', 90 * k) for k, v in enumerate(POSTS)])
    m.add('stone-paving-inset', geo(block(-0.05, W + 0.05, -0.1, 0.02, 0.1, D + 0.05, bevel=0)).xf(S))
    fall = lambda q: H1 + 0.10 - (q - 0.12) * (H1 - H0 + 0.05) / (D + 0.13)      # noqa: E731
    m.add('stone-timber', [sawn((v, fall(0.14) - 0.045, 0.14), (v, fall(D + 0.24) - 0.045, D + 0.24), 0.07, 0.085, 0.010) for v in np.linspace(0.02, W - 0.02, 9)])
    m.add('stone-timber-dark', geo(prism([(0.12, H1 + 0.10), (D + 0.25, H0 + 0.05), (D + 0.25, H0 + 0.08), (0.12, H1 + 0.14)], -0.15, W + 0.15, 'x')).xf(S))
    pitch = math.degrees(math.atan2(H1 - H0 + 0.05, D + 0.13))
    tile = made('store-tile', lambda: geo(prism([(-0.19, 0.0), (0.19, 0.0), (0.19, 0.03), (0.16, 0.03), (0.15, 0.012), (-0.15, 0.012), (-0.16, 0.03), (-0.19, 0.03)], 0, 0.50, 'z')))
    arc = [(q * math.cos(a), q * math.sin(a)) for q, aa in ((1.0, np.linspace(0, math.pi, 9)), (0.80, np.linspace(math.pi, 0, 9))) for a in aa]
    cover = made('store-cover', lambda: geo(loft([[(u * q, 0.012 + v * q, z_) for u, v in arc] for z_, q in ((0, 0.066), (0.50, 0.082))])))
    r = tkit.rng('store-roof')
    at = lambda v, k: S @ shift(v, H1 + 0.150, 0.12) @ rot('x', pitch) @ shift(0.008 * (r.random() - 0.5), 0, 0.44 * k + 0.014 * r.random()) @ rot('y', 2.4 * (r.random() - 0.5))      # noqa: E731
    lay(m, 'stone-clay', tile, [at(-0.12 + (W + 0.24) * (i + 0.5) / 14, k) for i in range(14) for k in range(5)])
    lay(m, 'stone-clay', cover, [at(-0.12 + (W + 0.24) * i / 14, k) for i in range(15) for k in range(5)])
    m.add('stone-room', geo(block(0.0, W, 0.02, H1, 0.13, 0.17, bevel=0)).xf(S))


def shelves(m, S):
    a, b = UP[0], UP[-1]
    z0, z1 = 0.18, 0.20 + DEEP
    m.add('stone-timber', [geo(block(v - 0.028, v + 0.028, 0.02, 2.62, z0, z1, bevel=0.006)).xf(S) for v in UP])
    for i in range(3):                                                  # two boards deep to a shelf, let into the uprights
        for q, (p0, p1) in enumerate(((z0, 0.452), (0.456, z1 + 0.012))):
            m.add('stone-wood-worn', geo(join(*[block(UP[i] + 0.026, UP[i + 1] - 0.026, y - 0.038, y, p0, p1, bevel=0.005) for y in SHELF])).xf(S))
    m.add('stone-timber-dark', geo(join(*[block(a, b, y0, y1, 0.172, 0.182, bevel=0.002) for y0, y1 in ((0.05, 0.40), (0.42, 0.68), (0.69, 0.98), (1.00, 1.28), (1.29, 1.56), (1.58, 1.86), (1.87, 2.14), (2.16, 2.40), (2.41, 2.60))])).xf(S))
    # the cornice: a fascia, a hollow, a lip, and a row of small blocks under it
    prof = [(0.0, 2.60), (0.018, 2.60), (0.022, 2.63), (0.034, 2.655), (0.060, 2.675), (0.066, 2.70), (0.066, 2.715), (0.0, 2.715)]
    m.add('stone-timber', geo(prism([(z1 + q, y) for q, y in prof] + [(z0, 2.715), (z0, 2.60)], a - 0.07, b + 0.07, 'x')).xf(S))
    lay(m, 'stone-gold', made('dentil', block, -0.016, 0.016, 0, 0.026, 0, 0.022, 0.003), [S @ shift(a + (b - a) * (k + 0.5) / 34, 2.60, z1 + 0.016) for k in range(34)])
    lay(m, 'stone-wood-worn', yards.nail(), [S @ shift(v, y - 0.019 + d, z1) @ rot('x', 90) @ size(0.009) for v in UP for y in SHELF for d in (-0.014, 0.014)])


def on_shelves(m, S):
    z = 0.47
    c = [(UP[i] + UP[i + 1]) / 2 for i in range(3)]
    hang = lambda v, row, yaw=0.0, k=0.94: S @ place(v, SHELF[row] + 0.222, z - 0.03, yaw, k) @ rot('x', -7)      # noqa: E731
    skin = ('stone-petal-white', 'stone-cheese', 'stone-fruit-rose', 'stone-paint-cream')
    hair = ('stone-paint-red', 'stone-hair', 'stone-hair-grey', 'stone-gold')
    spots = [(('comic', 'tragic')[(i + j) % 2], hang(c[i] + 0.355 * (j - 1), 2, 14 * math.sin(5 * i + 3 * j)), skin[(i * 2 + j) % 4], hair[(i + 3 * j + 1) % 4]) for i in range(3) for j in range(3) if (i, j) != (1, 1)]
    spots += [(('tragic', 'comic', 'tragic')[j], hang(c[2] + 0.355 * (j - 1), 1, -12 + 11 * j), skin[(j + 2) % 4], hair[(2 * j + 2) % 4]) for j in range(3)]
    masks(m, spots)
    gilt = hang(c[1], 2, -5, 0.98)
    lay(m, 'stone-gold', masks_painted('comic')['face'], [gilt])
    lay(m, 'stone-bronze', masks_painted('comic').get('hair', masks_painted('comic')['face']), [gilt])
    lay(m, 'stone-soot', masks_painted('comic').get('dark', masks_painted('comic')['face']), [gilt])
    pegs = [((S @ np.array([v, SHELF[row] + 0.05, z - 0.09, 1]))[:3], (S @ np.array([v, SHELF[row] + 0.33, z - 0.13, 1]))[:3], 0.011) for v, row in [(c[i] + 0.355 * (j - 1), 2) for i in range(3) for j in range(3)] + [(c[2] + 0.355 * (j - 1), 1) for j in range(3)]]
    yards.rods(m, 'stone-wood-worn', pegs)
    # pigeonholes of plays
    x0, x1, y0, y1 = UP[0] + 0.03, UP[1] - 0.03, SHELF[1], SHELF[2] - 0.04
    m.add('stone-wood-worn', geo(join(*[block(x0 + (x1 - x0) * k / 6 - 0.006, x0 + (x1 - x0) * k / 6 + 0.006, y0, y1, 0.36, 0.71, bevel=0.002) for k in range(1, 6)], *[block(x0, x1, y0 + (y1 - y0) * k / 3 - 0.006, y0 + (y1 - y0) * k / 3 + 0.006, 0.36, 0.708, bevel=0.002) for k in (1, 2)])).xf(S))
    paper, knob = scroll()
    r = tkit.rng('plays')
    by, knobs = {}, []
    for i in range(6):
        for j in range(3):
            for q, (dx, dy) in enumerate(((-0.040, 0.026), (0.012, 0.026), (0.060, 0.026), (-0.014, 0.068), (0.036, 0.068))[:r.choice((3, 4, 5, 5))]):
                M = S @ shift(x0 + (x1 - x0) * (i + 0.5) / 6 + dx - 0.008, y0 + (y1 - y0) * j / 3 + 0.007 + dy, 0.690 + 0.030 * r.random()) @ rot('y', 180) @ rot('z', 360 * r.random()) @ size(0.94)
                by.setdefault(('stone-paint-cream', 'stone-petal-white', 'stone-cloth-cream')[(i + q) % 3], []).append(M)
                knobs.append(M)
    for mat, Ms in by.items():
        lay(m, mat, paper, Ms)
    for k, mat in enumerate(('stone-paint-red', 'stone-gold', 'stone-paint-blue')):
        lay(m, mat, knob, knobs[k::3])
    # a crown, a wreath and the satyr's horns, each on its own cushion or block
    K = S @ shift(c[1] - 0.34, SHELF[1], 0.52)
    cushion(m, K, 'stone-cloth-violet')
    crown(m, K @ shift(0, 0.064, 0) @ rot('x', 6))
    K = S @ shift(c[1] + 0.02, SHELF[1], 0.52)
    cushion(m, K, 'stone-cloth-red')
    laurel(m, K @ shift(0, 0.085, 0) @ rot('x', 12))
    # folded stuffs, each of its own colour
    stacks = ((c[0] - 0.36, 'stone-cloth-red', 'stone-cloth-ochre'), (c[0], 'stone-cloth-violet', 'stone-cloth-cream'), (c[0] + 0.36, 'stone-cloth-teal', 'stone-cloth-blue'))
    for v, one, two in stacks:
        for mat, js in ((one, (0, 2, 4)), (two, (1, 3))):
            lay(m, mat, made('folded', folded), [S @ place(v, SHELF[0] + 0.078 * j, z, 3 * math.sin(7 * v + 2 * j)) for j in js])
    for k, (dx, w, h, mat, trim, what) in enumerate(((-0.34, 0.32, 0.26, 'stone-paint-blue', 'stone-gold', 'star'), (0.04, 0.34, 0.32, 'stone-paint-red', 'stone-paint-cream', 'sun'), (0.39, 0.28, 0.22, 'stone-cloth-green', 'stone-gold', 'star'))):
        box(m, S @ place(c[1] + dx, SHELF[0], z + 0.03, 4 - 5 * k), w, h, 0.32, mat, trim, what)
    box(m, S @ place(c[1] - 0.36, SHELF[0] + 0.26, z + 0.02, -6), 0.24, 0.15, 0.24, 'stone-paint-cream', 'stone-paint-red', 'moon')
    lyre(m, S @ place(c[2] - 0.32, SHELF[0], 0.50, 16))
    # above: jars, a basket, a box; below: baskets
    lay(m, 'stone-clay', made('store-amphora', lambda: square.amphora_shape(0.42)), [S @ place(c[1] + d, SHELF[3], z, 40 * k) for k, d in enumerate((-0.36, -0.06, 0.24))])
    yards.wicker(m, S @ shift(c[0] - 0.28, SHELF[3], z), 0.19, 0.22)
    yards.wicker(m, S @ shift(c[2] + 0.28, SHELF[3], z), 0.17, 0.20)
    box(m, S @ place(c[0] + 0.24, SHELF[3], z, 5), 0.42, 0.24, 0.34, 'stone-paint-red', 'stone-gold', 'moon')
    box(m, S @ place(c[2] - 0.24, SHELF[3], z, -4), 0.38, 0.27, 0.34, 'stone-paint-blue', 'stone-paint-cream', 'sun')
    for v, q, mat in ((c[0] - 0.27, 0.20, 'stone-cloth-ochre'), (c[0] + 0.25, 0.19, 'stone-cloth-violet'), (c[1] - 0.26, 0.20, 'stone-cloth-cream'), (c[2] + 0.25, 0.20, 'stone-cloth-red')):
        yards.wicker(m, S @ shift(v, 0.02, 0.48), q, 0.22)
        lay(m, mat, yards.heap_skin(3), [S @ place(v, 0.19, 0.48, 90 * v) @ size(q * 0.96, 0.11, q * 0.96)])
    signs = ('star', 'moon', 'star', 'moon')
    tag(m, S @ shift(0, 0, 0.20 + DEEP + 0.013), [(c[i] + 0.355 * (j - 1), y - 0.019, ('stone-paint-red', 'stone-paint-blue')[(i + j) % 2], signs[(i + 2 * j + k) % 4]) for k, y in enumerate(SHELF) for i in range(3) for j in range(3)])


def chest(m, C):
    """A coffer of boards banded with iron, its round lid thrown back, cloth heaped in it and the gilt mask on top."""
    w, d, h = 0.46, 0.27, 0.46
    walls_ = [block(-w, w, y0, y1, s * d - 0.018, s * d + 0.018, bevel=0.005) for y0, y1 in ((0.03, 0.172), (0.176, 0.318), (0.322, h)) for s in (-1, 1)] + [block(s * w - 0.018, s * w + 0.018, y0, y1, -d, d, bevel=0.005) for y0, y1 in ((0.03, 0.172), (0.176, 0.318), (0.322, h)) for s in (-1, 1)]
    m.add('stone-timber', geo(join(*walls_, block(-w, w, 0.03, 0.07, -d, d, bevel=0))).xf(C))
    m.add('stone-timber-dark', geo(join(*[block(sx * w - 0.045, sx * w + 0.045, 0, 0.05, sz * d - 0.045, sz * d + 0.045, bevel=0.010) for sx in (-1, 1) for sz in (-1, 1)])).xf(C))
    L = C @ shift(0, h, -d - 0.01) @ rot('x', -104)
    arc = [(d + (d + 0.02) * math.cos(a), 0.02 + 0.15 * math.sin(a)) for a in np.linspace(0, math.pi, 11)]
    inner = [(d + (d - 0.02) * math.cos(a), 0.02 + 0.115 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)]
    m.add('stone-timber', geo(prism(arc + inner, -w - 0.015, w + 0.015, 'x')).xf(L))
    m.add('stone-timber', [geo(prism(arc, s * w - 0.012, s * w + 0.012, 'x')).xf(L) for s in (-1, 1)])
    over = [(d + (d + 0.027) * math.cos(a), 0.02 + 0.158 * math.sin(a)) for a in np.linspace(0, math.pi, 11)]
    m.add('stone-iron', [geo(prism(over + arc[::-1], x - 0.022, x + 0.022, 'x')).xf(L) for x in (-0.32, 0.0, 0.32)])
    m.add('stone-iron', [geo(b).xf(C) for b in (*[block(x - 0.022, x + 0.022, 0.02, h + 0.002, d + 0.016, d + 0.025, bevel=0.002) for x in (-0.32, 0.32)], *[block(s * w - 0.05 * (s > 0), s * w + 0.05 * (s < 0), 0.03, h, d + 0.016, d + 0.024, bevel=0.002) for s in (-1, 1)], block(-0.055, 0.055, 0.27, 0.42, d + 0.016, d + 0.028, bevel=0.004))])
    lay(m, 'stone-iron', yards.nail(), [C @ shift(x, y, d + 0.024) @ rot('x', 90) @ size(0.012) for x in (-0.44, -0.32, 0.32, 0.44) for y in (0.10, 0.25, 0.39)])
    lay(m, 'stone-iron', made('chest-ring', lambda: walls.hoop(0.045, 0.007)), [C @ shift(s * (w + 0.022), 0.30, 0) @ rot('y', 90) for s in (-1, 1)])
    lay(m, 'stone-cloth-red', yards.heap_skin(1), [C @ shift(-0.08, 0.33, 0) @ size(0.33, 0.20, 0.235)])
    lay(m, 'stone-cloth-ochre', yards.heap_skin(4), [C @ place(0.24, 0.34, 0.05, 40) @ size(0.19, 0.17, 0.18)])
    lay(m, 'stone-cloth-teal', yards.heap_skin(2), [C @ place(-0.29, 0.36, 0.07, 10) @ size(0.14, 0.16, 0.16)])
    G = C @ place(0.10, 0.60, 0.10, 14, 0.82) @ rot('x', -52)
    masks(m, [('comic', G, 'stone-gold', 'stone-bronze')])


def workplace(m, S):
    """A stool with a mask half painted, its pots and brushes."""
    T = S @ place(0.88, 0.02, 1.18, 12)
    m.add('stone-wood-worn', geo(join(lathe([(0, 0.44), (0.200, 0.44), (0.212, 0.452), (0.212, 0.468), (0.200, 0.480), (0, 0.480)], 32), *[tube([(0.13 * math.sin(a), 0.45, 0.13 * math.cos(a)), (0.19 * math.sin(a), 0.0, 0.19 * math.cos(a))], [0.021, 0.016], 10) for a in (0.4, 2.5, 4.6)])).xf(T))
    G = T @ shift(-0.02, 0.655, -0.02) @ rot('x', -26)
    yards.set_down(m, mask_half(), {'dark': 'stone-soot', 'bare': 'stone-cheese', 'face': 'stone-petal-white', 'hair': 'stone-paint-red'}, G)
    pot = made('paint-pot', lambda: geo(lathe([(0, 0), (0.026, 0), (0.036, 0.016), (0.038, 0.034), (0.033, 0.046), (0.036, 0.050), (0.030, 0.050), (0.030, 0.036), (0, 0.034)], 20)))
    paint = made('paint-in', lambda: geo(lathe([(0, 0.0405), (0.031, 0.0405), (0.031, 0.036)], 18)))
    spots = [(T @ shift(0.13, 0.48, 0.10), 'stone-paint-red'), (T @ shift(0.05, 0.48, 0.155), 'stone-paint-blue'), (S @ place(1.18, 0.02, 1.30), 'stone-petal-white'), (S @ place(1.27, 0.02, 1.22), 'stone-paint-red')]
    lay(m, 'stone-clay', pot, [M for M, _ in spots])
    for mat in ('stone-paint-red', 'stone-paint-blue', 'stone-petal-white'):
        lay(m, mat, paint, [M for M, a in spots if a == mat])
    brush = made('brush', lambda: geo(tube([(0, 0, 0), (0, 0.10, 0), (0, 0.19, 0)], [0.0045, 0.005, 0.0025], 8)))
    tip = made('brush-tip', lambda: geo(lathe([(0, -0.030), (0.004, -0.022), (0.0075, -0.010), (0.006, 0.004), (0, 0.004)], 10)))
    at = [T @ shift(0.135, 0.525, 0.11) @ rot('z', -24), T @ shift(-0.12, 0.488, 0.13) @ rot('z', 90) @ rot('y', 20), S @ place(1.18, 0.065, 1.30) @ rot('z', 20) @ rot('x', 12)]
    lay(m, 'stone-wood-worn', brush, at)
    lay(m, 'stone-hair', tip, at)


def costumes(m, S):
    y, z = 2.02, 0.62
    rail = [(3.64, y, z), (4.4, y - 0.012, z), (5.18, y, z)]
    m.add('stone-wood-worn', geo(tube(rail, 0.019, 12)).xf(S))
    m.add('stone-iron', [geo(tube(smoothed([(v, y + 0.30, 0.17), (v, y + 0.26, z - 0.06), (v, y + 0.02, z + 0.026), (v, y - 0.026, z), (v, y + 0.004, z - 0.03)]), 0.008, 8)).xf(S) for v in (3.74, 5.08)])
    set_ = ((0, 'stone-cloth-violet', 'stone-gold', 'stone-cloth-ochre'), (1, 'stone-petal-white', 'stone-cloth-red', 'stone-cloth-red'), (2, 'stone-cloth-red', 'stone-gold', None), (1, 'stone-cloth-teal', 'stone-cloth-cream', 'stone-cloth-ochre'), (0, 'stone-cloth-ochre', 'stone-cloth-blue', 'stone-cloth-blue'), (2, 'stone-cloth-blue', 'stone-cloth-cream', None))
    for k, (cut, cloth, trim, sash) in enumerate(set_):
        costume(m, S @ place(3.86 + 0.232 * k, y - 0.024, z, -62 + 5 * math.sin(4 * k)) @ size(0.92 + 0.03 * (k % 3)), cut, cloth, trim, sash)
    # the king's robe on its stand, a gilt collar on it
    T = S @ place(4.98, 0.02, 1.36, -14)
    m.add('stone-timber', geo(join(lathe([(0, 0), (0.17, 0), (0.175, 0.02), (0.15, 0.035), (0.04, 0.055), (0.024, 0.08), (0.020, 1.52), (0.032, 1.54), (0.050, 1.58), (0.055, 1.63), (0.035, 1.68), (0, 1.69)], 24))).xf(T))
    R = T @ shift(0, 1.52, 0) @ size(0.88, 1.0, 0.88)
    costume(m, R, 1, 'stone-cloth-violet', 'stone-gold', 'stone-gold', False)
    m.add('stone-gold', geo(loft([[(a * math.sin(t), y_ - 0.028 * max(0, math.cos(t)), b * math.cos(t)) for t in (TAU * j / 28 for j in range(28))] for a, b, y_ in ((0.066, 0.052, -0.012), (0.090, 0.072, -0.030), (0.170, 0.098, -0.078), (0.178, 0.104, -0.094), (0.166, 0.092, -0.092))], caps=False)).xf(R))
    lay(m, 'stone-paint-blue', made('gem', lambda: geo(ball(1, (0, 0, 0), 2, (1, 1.2, 0.6)))), [R @ shift(0.135 * math.sin(t), -0.060 - 0.028 * max(0, math.cos(t)), 0.094 * math.cos(t)) @ rot('y', math.degrees(t)) @ size(0.012) for t in np.linspace(-1.3, 1.3, 7)])


def store(m, B):
    S = B @ shift(-6.3, 0, 0)
    building(m, S)
    shelves(m, S)
    on_shelves(m, S)
    costumes(m, S)
    chest(m, S @ place(4.20, 0.02, 1.27, 3))
    workplace(m, S)
    thunder(m, S @ place(2.02, 0.02, 1.02, 20))
    wings(m, S @ shift(4.42, 2.45, 0.42) @ rot('x', 8))
    kit.bracket(m, S @ shift(0, 0, D - 0.02), POSTS[1], 2.28, 0.40, 130.0)
    for at in ((1.5, 1.75, 1.55), (4.0, 1.7, 1.6)):
        m.light((S @ np.array([*at, 1.0]))[:3], 'lit-window', 170.0, 0.1, 'day')
    m.light((S @ np.array([3.6, 0.95, 1.40, 1.0]))[:3], 'lit-window', 46.0, 0.1, 'night')


# -- the players' door

def leaf(m, M, s):
    """One leaf of the door, its hinge at x = 0 and its meeting edge at x = s * its width: a frame, four fielded panels, straps, studs, a ring."""
    _, w, y0, y1, _ = DOOR
    at = lambda a, b: (min(s * a, s * b), max(s * a, s * b))             # noqa: E731
    h = y1 - y0
    m.add('stone-timber-dark', geo(block(*at(0, w), 0, h, 0, 0.022, bevel=0)).xf(M))
    rails = (0.0, 0.20, 0.92, 1.06, h - 0.14, h)
    m.add('stone-timber', [geo(block(*at(a, b), 0, h, 0.018, 0.052, bevel=0.007)).xf(M) for a, b in ((0.004, 0.095), (w - 0.095, w - 0.004))] + [geo(block(*at(0.095, w - 0.095), rails[i], rails[i + 1], 0.018, 0.050, bevel=0.007)).xf(M) for i in (0, 2, 4)])
    for a, b in ((rails[1], rails[2]), (rails[3], rails[4])):
        x0, x1 = at(0.108, w - 0.108)
        m.add('stone-wood-worn', geo(loft([[(x0 + q, a + 0.012 + q, z), (x1 - q, a + 0.012 + q, z), (x1 - q, b - 0.012 - q, z), (x0 + q, b - 0.012 - q, z)] for q, z in ((0, 0.020), (0.004, 0.030), (0.050, 0.040), (0.058, 0.046), (0.062, 0.046))])).xf(M))
    strap = made('door-strap', lambda: walls.strap(0.46))
    turned = M if s > 0 else M @ rot('z', 180)
    lay(m, 'stone-iron', strap, [turned @ shift(0.004, s * y, 0.053) for y in (0.10, h - 0.07)])
    lay(m, 'stone-bronze', yards.nail(), [M @ shift(s * x, y, 0.050) @ rot('x', 90) @ size(0.016) for x in (0.05, w - 0.05) for y in np.linspace(0.30, h - 0.24, 6)] + [M @ shift(s * x, 0.99, 0.050) @ rot('x', 90) @ size(0.016) for x in (0.20, 0.31, 0.42)])
    R = M @ shift(s * (w - 0.052), 1.03, 0.054)
    lay(m, 'stone-bronze', made('door-rose', lambda: geo(turn(lathe([(0, 0), (0.040, 0), (0.042, 0.005), (0.030, 0.010), (0.016, 0.012), (0.014, 0.026), (0, 0.028)], 24), 'x', 90))), [R])
    lay(m, 'stone-bronze', made('door-ring', lambda: walls.hoop(0.050, 0.008)), [R @ shift(0, -0.004, 0.022) @ rot('x', -6)])


def bill(m, M, kind, ground, face, hair):
    """A playbill painted with a mask between two bands, pinned at its corners, its foot curling."""
    P = np.array([[(0.15 * u, 0.21 - 0.42 * v, 0.004 + 0.022 * max(0, v - 0.8) ** 1.2 * 5 * (1 + u) * 0.5) for u in np.linspace(-1, 1, 7)] for v in (0, 0.06, 0.15, 0.30, 0.5, 0.7, 0.85, 0.94, 1.0)])
    lab = [('band' if i in (1, 6) else 'cloth') for i in range(8) for _ in range(6)]
    for key, g in yards.both_sides(P, lab, 0.002).items():
        m.add('stone-paint-cream' if key == 'cloth' else ground, g.xf(M))
    masks(m, [(kind, M @ shift(0, 0.0, 0.005) @ size(0.52, 0.52, 0.05), face, hair)])
    lay(m, 'stone-iron', yards.nail(), [M @ shift(x, y, 0.004) @ rot('x', 90) @ size(0.008) for x in (-0.135, 0.135) for y in (0.197, -0.150)])


def door(m, B):
    u, w, y0, y1, z = DOOR
    for s in (-1, 1):                                                   # each hung on its own jamb
        leaf(m, B @ shift(u + s * w, y0, z), -s)
    m.add('stone-iron', geo(block(u - 0.012, u + 0.012, y0, y1, z + 0.045, z + 0.058, bevel=0.003)).xf(B))
    dish = made('players-sill', lambda: walls.dished(1.46, 0.045, 0.20, 0.020))
    lay(m, 'stone-travertine', dish, [B @ shift(u, y0 - 0.044, z + 0.02)])
    m.add('stone-travertine', geo(block(u - 1.0, u + 1.0, -0.1, 0.03, 0.1, 1.2, bevel=0.03)).xf(B))
    M = B @ place(u, 0.034, 0.80, 2)                                     # the mat, plaited
    m.add('stone-straw', geo(join(block(-0.41, 0.41, 0, 0.012, -0.21, 0.21, bevel=0.005), *[block(-0.41, 0.41, 0.011, 0.017, -0.20 + 0.057 * i, -0.175 + 0.057 * i, bevel=0) for i in range(8)])).xf(M))
    m.add('stone-rope', geo(join(*[tube([(x, 0.016, -0.215), (x, 0.022, 0), (x, 0.016, 0.215)], 0.006, 5) for x in (-0.33, -0.11, 0.11, 0.33)])).xf(M))
    # the hood on its brackets
    sawn = lambda *a: geo(market.sawn(*a)).xf(B)                         # noqa: E731
    for s in (-1, 1):
        x = u + s * 0.92
        m.add('stone-timber', [sawn((x, 1.78, 0.055), (x, 2.50, 0.055), 0.11, 0.09, 0.014), sawn((x, 2.48, 0.0), (x, 2.48, 0.96), 0.11, 0.11, 0.014)])
        knee = smoothed([(x, 1.84, 0.09), (x, 2.02, 0.20), (x, 2.22, 0.50), (x, 2.44, 0.80)], 4)
        m.add('stone-timber', [sawn(a, b, 0.075, 0.075, 0.010) for a, b in zip(knee, knee[1:])])
        yards.rods(m, 'stone-wood-worn', [((B @ np.array([x - 0.075, y, q, 1]))[:3], (B @ np.array([x + 0.075, y, q, 1]))[:3], 0.011) for y, q in ((1.90, 0.06), (2.47, 0.74), (2.47, 0.06))])
    m.add('stone-timber', sawn((u - 1.06, 2.49, 0.90), (u + 1.06, 2.49, 0.90), 0.09, 0.10, 0.012))
    m.add('stone-timber', geo(block(u - 1.08, u + 1.08, 2.54, 2.60, 0.0, 1.02, bevel=0)).xf(B))
    sub = tkit.Model('hood')
    parts.roof_tile(sub, u - 1.05, u + 1.05, 0.0, 1.0, 2.58, pitch=20, style='gable_x', over=0.10, layer='shell', seed='hood', antefix=False)
    m.take(sub, B)
    kit.bracket(m, B, u + 1.42, 2.62, 0.62, 130.0)
    # a bench by the door, a bucket under its end
    N = B @ shift(4.62, 0, 0.32)
    m.add('stone-wood-worn', geo(join(block(-0.48, 0.48, 0.405, 0.445, -0.160, -0.004, bevel=0.010), block(-0.48, 0.48, 0.405, 0.445, 0.002, 0.160, bevel=0.010))).xf(N))
    m.add('stone-timber', geo(join(*[prism([(-0.13, -0.02), (-0.07, -0.02), (0, 0.10), (0.07, -0.02), (0.13, -0.02), (0.115, 0.405), (-0.115, 0.405)], x - 0.022, x + 0.022, 'x') for x in (-0.36, 0.36)], block(-0.40, 0.40, 0.20, 0.25, -0.016, 0.016, bevel=0.005))).xf(N))
    square.bucket(m, B @ place(3.92, -0.03, 0.36, 30))
    kit.footed(m, [(-4.62, BACK - 0.32, 0.44, 0.12, 0), (-3.92, BACK - 0.36, 0.12, 0.12, 0)])
    # the board of playbills
    P = B @ shift(1.18, 1.56, 0.0)
    m.add('stone-timber-dark', geo(join(*[block(-0.40 + 0.2 * k + 0.003, -0.20 + 0.2 * k - 0.003, -0.30, 0.30, 0.010, 0.034, bevel=0.004) for k in range(4)])).xf(P))
    m.add('stone-timber', geo(join(*[block(-0.44, 0.44, y, y + 0.055, 0.006, 0.055, bevel=0.008) for y in (-0.33, 0.275)], *[block(x - 0.027, x + 0.027, -0.30, 0.30, 0.006, 0.048, bevel=0.008) for x in (-0.41, 0.41)], prism([(0.0, 0.345), (0.0, 0.36), (0.16, 0.335), (0.16, 0.32)], -0.49, 0.49, 'x'))).xf(P))
    bill(m, P @ shift(-0.185, 0.005, 0.036) @ rot('z', 2), 'comic', 'stone-paint-red', 'stone-fruit-rose', 'stone-paint-red')
    bill(m, P @ shift(0.180, -0.010, 0.036) @ rot('z', -3), 'tragic', 'stone-paint-blue', 'stone-cheese', 'stone-soot')


def behind():
    """The store and the door against the odeon's back wall."""
    m = tkit.Model('odeon-behind')
    B = place(0, 0, BACK, 180)
    door(m, B)
    store(m, B)
    return m
