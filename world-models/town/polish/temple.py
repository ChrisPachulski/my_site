# The Workshop's outside, as the piazza sees it: what its pediment, its roof's edge and its foot were bare of. Leaf scrolls and an oak
# wreath carved in the pediment's field, palmettes on its corners and along its eaves, a moulded foot to the podium's sides, and what has
# been planted along it. The building itself is civic.py's.
import json
import math
import os

import numpy as np

import cast
import civic
import flora
import sculpt
import tkit
from polish.square import made
from tkit import TAU, ball, block, geo, join, lathe, loft, move, place, prism, run_moulding, scatter, shift, tube, turn

_rotunda = civic.rotunda
EAVE = 12.38                                                       # the pediment's foot over the room's floor
RISE, HALF = 4.4, 12.2
FIELD = 30.55                                                      # the carved field's face
FOOT = -0.45                                                       # the ground, from the room's floor


def leaf(w=0.5, fat=0.16):
    """One lobe a metre long toward +y: ridged along its middle, its tip turned out."""
    rows = []
    for y, k, z in ((0.0, 0.30, 0.10), (0.22, 0.86, 0.17), (0.5, 1.0, 0.20), (0.76, 0.72, 0.22), (0.95, 0.30, 0.27), (1.0, 0.05, 0.25)):
        rows.append([(-w / 2 * k, y, z * 0.35), (0.0, y, z + fat * k), (w / 2 * k, y, z * 0.35), (0.0, y, 0.0)])
    return loft(rows)


def scroll():
    """A stem that winds in on itself to a flower, a metre from its eye to its back, a leaf at each quarter of its way."""
    line, thick = [], []
    for k in range(38):
        t = k / 37
        a, r = -math.pi / 2 - 1.62 * TAU * t, 1.0 - 0.80 * t ** 0.86
        line.append((r * math.cos(a), r * math.sin(a), 0.03 + 0.09 * t))
        thick.append(0.105 - 0.055 * t)
    parts = [tube(line, thick, 7)]
    for k, size in ((2, 0.74), (7, 0.66), (12, 0.54), (17, 0.42), (23, 0.28)):
        (x0, y0, _), (x1, y1, _) = line[k], line[k + 2]
        one = leaf(0.66)
        for v in one.verts:
            v.co *= size
        turn(one, 'z', math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90 + 38)
        parts.append(move(one, x0, y0, 0.02))
    for k in range(6):                                              # the flower at its eye
        petal = ball(0.095, (0, 0.10, 0.12), 1, (0.72, 1.0, 0.55))
        parts.append(turn(petal, 'z', 60 * k))
    parts.append(ball(0.06, (0, 0, 0.16), 1))
    return geo(join(*parts))


def palmette():
    """A fan of nine leaves over two curls, a metre high, its back flat: what stands on a roof's corners."""
    parts = []
    for k in range(-4, 5):
        one = leaf(0.24, 0.10)
        for v in one.verts:
            v.co *= 0.90 - 0.055 * abs(k)
        parts.append(move(turn(one, 'z', -19 * k), 0, 0.16, 0))
    for s in (-1, 1):
        parts.append(tube([(s * (0.04 + 0.30 * t + 0.13 * math.sin(6.0 * t)), 0.05 + 0.11 * t + 0.10 * (1 - math.cos(5.2 * t)), 0.07) for t in [k / 11 for k in range(12)]], [0.06 - 0.003 * k for k in range(12)], 6))
    parts += [ball(0.10, (0, 0.13, 0.08), 1), block(-0.40, 0.40, -0.06, 0.03, -0.03, 0.17, bevel=0.012)]
    return geo(join(*parts))


def antefix():
    """The small one along an eave: five leaves out of a boss."""
    parts = [ball(0.12, (0, 0.12, 0.06), 1)]
    for k in range(-2, 3):
        x, long = 0.05 * k, 0.92 - 0.10 * abs(k)
        parts.append(move(turn(prism([(-0.05, 0.0), (0.05, 0.0), (0.13, 0.62 * long), (0.0, long), (-0.13, 0.62 * long)], -0.02, 0.10, 'z'), 'z', -27 * k), x, 0.08, 0))
    return geo(join(*parts))


def wreath(m):
    """Oak leaves round the seal, bound at the foot with a ribbon whose ends fly out."""
    y = EAVE + 1.65
    one = made('temple-oak', leaf, 0.46)                            # the shrine's wreath is of the same (edges.py)
    at = []
    for k in range(34):
        for row, (r, out, size) in enumerate(((1.50, 0.02, 0.34), (1.60, 0.00, 0.30))):
            a = TAU * (k + 0.5 * row) / 34
            side = 1 if math.sin(a) > 0 else -1                       # both halves climb from the knot
            at.append(shift(0, y, FIELD + out) @ tkit.rot('z', -math.degrees(a)) @ shift(0, r - 0.10, 0) @ tkit.rot('z', side * (-52 + 26 * row)) @ np.diag([size, size, size, 1.0]))
    m.add('stone-marble', scatter(one, at))
    m.add('stone-marble', geo(join(*[ball(0.045, (1.62 * math.sin(TAU * k / 17), y + 1.62 * math.cos(TAU * k / 17), FIELD + 0.12), 1) for k in range(17)])))


def field(m):
    """The scrolls that fill the pediment either side of the seal, each smaller than the last toward the corner."""
    one = scroll()
    at, x = [], 2.02
    for k in range(6):
        room = RISE * (1 - (x + 0.55) / HALF) - 0.62                  # what the raking cornice leaves over its middle
        r = max(0.16, room / 2.18)
        x += r * 0.98
        y = EAVE + 0.10 + r * 1.04
        for s in (-1, 1):
            at.append(place(s * x, y, FIELD, 0, (s * r, r * (1 if k % 2 == 0 else -1), r * 0.92)))
        x += r * 0.98
    m.add('stone-marble', scatter(one, at))


def small_palmette():
    from polish.west.kit import thin                                # here, and not above: that kit is built on this folder's
    return thin(palmette(), 380)


def edge(m):
    """Palmettes: a great one on each corner of the pediment, and small ones along both eaves behind them."""
    one = made('temple-palmette', small_palmette)    # and the shrine's corners have the same
    corner = [place(s * HALF, EAVE + 0.45 + 0.33, 31.0, 0, 1.15) for s in (-1, 1)]
    along = [place(s * (HALF + 0.02), EAVE + 0.30, 19.7 + 0.92 * k, 90 * s, 0.40) for s in (-1, 1) for k in range(12)]
    m.add('stone-marble', scatter(one, corner))
    m.add('stone-marble', scatter(antefix(), along))


def podium(m):
    """The podium's sides: a rolled foot, a face in courses and a lip, where there was a sawn edge on the grass."""
    foot = [(0, FOOT - 0.10), (0.15, FOOT - 0.10), (0.15, FOOT + 0.05), (0.13, FOOT + 0.10), (0.08, FOOT + 0.125), (0.05, FOOT + 0.15), (0, FOOT + 0.16)]
    lip = [(0, -0.115), (0.03, -0.115), (0.055, -0.085), (0.085, -0.07), (0.09, -0.03), (0.075, -0.012), (0, -0.012)]
    for s in (-1, 1):
        for prof in (foot, lip):
            m.add('stone-marble', run_moulding(prof, (s * HALF, 18.9), (s * HALF, 31.18), s))


def planting(m):
    """Along the podium's sides: acanthus, box and a rose gone wild, thick and thin, with a jar somebody waters them from."""
    r = tkit.rng('podium')
    box, grass = [], []
    for s in (-1, 1):
        z = 19.6
        while z < 30.8:
            size = 0.26 + 0.30 * r.random()
            x = s * (HALF + 0.28 + size * 0.7)
            lumps = [(x + 0.4 * size * (r.random() - 0.5), FOOT + size * (0.55 + 0.35 * j), z + 0.5 * size * (r.random() - 0.5), size * (0.95 - 0.2 * j), 0.9) for j in range(2)]
            box += flora.foliage(lumps, int(16 + 42 * size), 0.36, ('podium', s, round(z, 1)), n=1).mats
            for _ in range(3):
                grass.append(place(s * (HALF + 0.2 + 0.9 * r.random()), FOOT - 0.03, z + 0.8 * r.random(), 360 * r.random()) @ np.diag([0.34, 0.16 + 0.22 * r.random(), 0.34, 1.0]))
            z += size * 1.5 + 1.3 * r.random() ** 2
    m.add('stone-sprig-box', scatter(flora.card(n=1), box))
    m.add('stone-blade-grass', scatter(flora.card(1.0), grass))


def lanterns(m):
    """Four lanterns on long chains behind the front row of columns: after hours all but the middle of the front was one dark lilac."""
    cap = lathe([(0.0, 0.46), (0.035, 0.45), (0.05, 0.40), (0.10, 0.37), (0.19, 0.30), (0.20, 0.27), (0.17, 0.27)], 6)
    foot = lathe([(0, -0.31), (0.03, -0.29), (0.02, -0.26), (0.08, -0.23), (0.15, -0.20), (0.16, -0.17), (0.0, -0.17)], 6)
    bars = [tube([(0.145 * math.sin(TAU * k / 6), -0.18, 0.145 * math.cos(TAU * k / 6)), (0.175 * math.sin(TAU * k / 6), 0.28, 0.175 * math.cos(TAU * k / 6))], 0.011, 4) for k in range(6)]
    link = geo(block(-0.011, 0.011, 0, 0.085, -0.005, 0.005, bevel=0))
    rose = geo(lathe([(0, 9.42), (0.16, 9.42), (0.12, 9.34), (0.05, 9.30), (0, 9.28)], 12))
    pane = geo(lathe([(0.128, -0.17), (0.158, 0.27)], 6))
    flame = geo(lathe([(0, -0.10), (0.024, -0.05), (0.020, 0.02), (0, 0.10)], 8))
    wax = geo(lathe([(0.03, -0.17), (0.03, -0.09), (0, -0.09)], 10))
    spots = [(x, 4.15 + 0.25 * (abs(x) < 8), 28.3) for x in (-9.257, -6.171, 6.171, 9.257)]
    at = [place(*p, 30) for p in spots]
    for p in spots:
        m.light((p[0], p[1] + 0.02, p[2]), 'lit-lamp', 150.0, 0.12, 'night')
    m.add('stone-bronze', scatter(geo(join(cap, foot, *bars)), at))
    m.add('stone-bronze', scatter(link, [place(p[0], y, p[2], 90 * (k % 2)) for p in spots for k, y in enumerate(np.arange(p[1] + 0.44, 9.3, 0.075))]))
    m.add('stone-bronze', scatter(rose, [shift(p[0], 0, p[2]) for p in spots]))
    m.add('stone-wax', scatter(wax, at))
    m.add('stone-glass', scatter(pane, at), 'day')
    m.add('lit-lamp', scatter(flame, at), 'night')


def pressed(m):
    """What the great dragon's weight has done to the cornice under its forefeet, after hours: from each claw a crack runs down the face, thin as a hair at its
    end, and where two of the claws bite the edge has come away and the fresh stone shows. Its feet are SHAPE's."""
    V = np.concatenate([g.V for (_, _), gs in m.parts.items() for g in gs if len(g.V)])
    r = tkit.rng('pressed')
    dark, fresh, front = [], [], 0.0

    def ribbon(line, wide):
        """A crack: a strip on the face, its two sides uneven."""
        P = np.array(line)
        side = np.gradient(P, axis=0)[:, [1, 0, 2]] * [1, -1, 0]
        side /= np.linalg.norm(side, axis=1)[:, None]
        n = len(P)
        w = np.array([wide * (1 - i / (n - 1)) ** 0.8 * (0.6 + 0.8 * r.random()) + 0.002 for i in range(n)])[:, None]
        F = np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
        return tkit.Geo(np.concatenate([P + side * w, P - side * w]), F.ravel(), np.full(len(F), 4))

    def chip(at, wide, high, out, up=0.0, grow=1.0):
        a = np.linspace(0, TAU, 8)[:-1]
        q = [0.72 + 0.5 * tkit.h('chip-%d-%.2f' % (i, at[0])) / 96 for i in range(7)]
        P = np.array([(at[0], at[1] + up, front + out)] + [(at[0] + math.cos(t) * wide * k * grow, at[1] + up + math.sin(t) * high * k * grow, front + out) for t, k in zip(a, q)])
        F = np.array([(0, 1 + i, 1 + (i + 1) % 7) for i in range(7)])
        return tkit.Geo(P, F.ravel(), np.full(7, 3))
    for name in ('fore.R', 'fore.L'):
        x, y, z = shape()['legs'][name][-1][:3]
        near = V[(np.abs(V[:, 0] - x) < 1.6) & (V[:, 1] > y - 1.7) & (V[:, 1] < y - 0.25) & (V[:, 2] > z - 0.6)]
        front = max(front, float(near[:, 2].max()) if len(near) else 0.0)      # the block at the peak and the cornice beside it have one face
        for k, (dx, long) in enumerate(((-0.46, 0.62), (-0.06, 1.10), (0.40, 0.78))):
            line, p, a = [], np.array([x + dx, y - 0.34, front + 0.034]), 0.30 * (k - 1)
            long *= 0.62 if x > 1 else 1.0                              # down to the cornice's lower edge, no further
            for i in range(9):
                line.append(tuple(p))
                p = p + np.array([math.sin(a), -math.cos(a), 0]) * long / 8 * (0.6 + 0.8 * r.random())
                a = 0.34 * (k - 1) + 0.62 * r.gauss(0, 1)
            dark.append(ribbon(line, 0.021))
            for i, sg in ((3, 1), (5, -1)):                             # and finer ones off it
                q = np.array(line[i])
                dark.append(ribbon([tuple(q), tuple(q + [0.09 * sg, -0.05, 0]), tuple(q + [0.15 * sg, -0.13, 0]), tuple(q + [0.22 * sg, -0.16, 0])], 0.009))
        for dx, wide, high in ((-0.27, 0.15, 0.11), (0.18, 0.19, 0.13)):
            at = (x + dx, y - 0.50 - 0.34 * dx * (x > 1))
            dark.append(chip(at, wide, high, 0.037, 0.050, 1.14))
            fresh.append(chip(at, wide, high, 0.042))
    m.add('stone-dark', tkit.merge(dark), 'night')
    m.add('stone-marble', tkit.merge(fresh), 'night')


def rotunda():
    """civic.rotunda(), carved, lit and planted."""
    m = _rotunda()
    for dress in (field, wreath, edge, podium, lanterns, planting, pressed):
        dress(m)
    return m


# -- the great dragon on the roof after hours
#
# Its lines are written in src/world/village/dragon.js (SHAPE), which also moves it by them and draws its scales along them. Here they are given flesh: one
# solid for the body, its legs and its wings' arms, one for the head, one for the jaw, and what is laid on them. It is made where it stands: the forefeet on
# the block at the pediment's peak and on the slope beside it, the hind feet on the tiles, so its place in the town is the room's own frame.


def shape():
    """SHAPE, read out of the site's own script."""
    with open(os.path.join(tkit.kit.ROOT, 'src', 'world', 'village', 'dragon.js'), encoding='utf-8') as f:
        text = f.read().split('/* SHAPE */')[1].split('/* SHAPE ends */')[0]
    return json.loads(text.split('=', 1)[1].strip().rstrip(';'))


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / max(1e-9, np.linalg.norm(v))


class Line:
    """A smooth line through points with a thickness, and which way its back is, carried along it without a twist."""

    def __init__(self, pts, start=0, back=(0, 1, 0), n=6):
        A = np.array(sculpt.curve([p[:4] for p in pts], n))
        self.P, self.r = A[:, :3], np.maximum(A[:, 3], 0.03)
        self.T = np.gradient(self.P, axis=0)
        self.T /= np.linalg.norm(self.T, axis=1)[:, None]
        k = start * n
        self.B = np.zeros_like(self.P)
        b = unit(np.array(back, dtype=float) - self.T[k] * np.dot(back, self.T[k]))
        for run in (range(k, len(A)), range(k, -1, -1)):
            now = b
            for i in run:
                now = unit(now - self.T[i] * np.dot(now, self.T[i]))
                self.B[i] = now
        self.S = np.cross(self.B, self.T)

    def near(self, V):
        """(how far along the points, how far off, the turn from the back round) of each spot."""
        best, u, turn_ = np.full(len(V), 1e9), np.zeros(len(V)), np.zeros(len(V))
        for i in range(len(self.P) - 1):
            a, ab = self.P[i], self.P[i + 1] - self.P[i]
            t = np.clip((V - a) @ ab / (ab @ ab), 0, 1)
            q = V - a - t[:, None] * ab
            d = np.linalg.norm(q, axis=1)
            at = d < best
            best[at], u[at] = d[at], i + t[at]
            turn_[at] = np.arctan2(q[at] @ self.S[i], q[at] @ self.B[i])
        return u, best, turn_

    def at(self, u):
        i = min(int(u), len(self.P) - 2)
        t = u - i
        return tuple(a[i] * (1 - t) + a[i + 1] * t for a in (self.P, self.T, self.B, self.S, self.r))


def headframe(sh):
    """The head's own axes, x to its left, y up, z along the snout, as a 4x4."""
    z = unit(sh['head']['to'])
    x = unit(np.cross((0, 1, 0), z))
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, sh['head']['at']
    M[:3, :3] *= sh['head']['size']
    return M


def gullet(spine, legs):
    """Above 0 where the belly's broad plates are: the front of the neck, the chest and the belly, to a point under the tail."""
    wide = np.interp(np.arange(len(spine.P)), np.array([0, 2, 6, 7.5, 9, 10.2, 11.4]) * 6, [0.72, 0.80, 0.92, 0.95, 0.78, 0.50, -0.2])

    def g(V):
        u, d, a = spine.near(np.asarray(V, dtype=float))
        r = np.interp(u, np.arange(len(spine.r)), spine.r)
        out = np.abs(a) - (math.pi - np.interp(u, np.arange(len(wide)), wide))
        for leg in legs:                                             # and none of it down a leg
            u_, d_, _ = leg.near(np.asarray(V, dtype=float))
            out = np.minimum(out, d_ / np.interp(u_, np.arange(len(leg.r)), leg.r) - 1.18 + 2.5 * np.clip(0.55 - u_ / 6, 0, 1))
        return np.minimum(out, 1.62 - d / r)
    return g


def dragon_body(sh, spine):
    """The body, the neck, the tail, the legs and the wings' arms as one solid, muscle running from one into the next."""
    S = sculpt
    pts = [S.path(spine.P[k * 6:k * 6 + 7], list(spine.r[k * 6:k * 6 + 7])) for k in range(len(sh['spine']) - 1)]
    trunk = S.blend(0.25, *pts)
    fwd, up, left = (lambda i: (spine.T[i] * -1, spine.B[i], -spine.S[i]))(7 * 6)
    R = np.stack([left, up, fwd], axis=1)                            # a spot of the chest's: left, up, forward
    c, w, h = spine.P[7 * 6], spine.P[8 * 6], spine.P[9 * 6]
    turned = lambda p, r: S.ell(p, r, R)                             # noqa: E731
    more = [turned(c - 0.25 * up + 0.30 * fwd, (1.52, 1.92, 1.95)), turned(c - 1.20 * up + 1.0 * fwd, (0.72, 1.00, 1.20)),      # the ribs, and the keel its wings pull on
            turned((c + w) / 2 - 0.35 * up, (1.42, 1.60, 2.0)), turned(h + 0.05 * up, (1.30, 1.34, 1.7))]
    limbs = []
    for name, leg in sh['legs'].items():
        side = 1 if name.endswith('L') else -1
        A = [np.array(p[:3]) for p in leg]
        r = [p[3] for p in leg]
        low = name.startswith('hind')
        bones = [S.path(S.curve([A[0], (A[0] + A[1]) / 2 + (0.18 if low else 0.10) * side * left, A[1]], 4), S.along([r[0], r[0] * 0.92, r[1] * 0.82], 9)),
                 S.path(S.curve([A[1], A[1] * 0.62 + A[2] * 0.38, A[2]], 4), S.along([r[1] * 0.80, r[1] * 0.84, r[2] * 0.92], 9)), S.cap(A[2], A[3], r[2] * 0.95, r[3])]
        out = unit(np.array([A[3][0] - A[2][0], 0, A[3][2] - A[2][2]]) + (np.array([0, 0, 0.5])))
        across = np.cross((0, 1, 0), out)
        knee = S.ell(A[1], r[1] * 0.86)
        haunch = S.ell(A[0] * 0.72 + A[1] * 0.28, (r[0] * 0.98, r[0] * 1.12, r[0] * 0.98))
        toes = []
        for line, thick in toes_of(A[3], out, across, r[3]):
            toes.append(S.path(line, thick))
        limbs.append(S.blend(0.22, haunch, *bones, knee, S.ell(A[3] + 0.10 * out, (r[3] * 1.15, r[3] * 0.72, r[3] * 1.2)), *toes))
    for side, wing in sh['wings'].items():
        A = [np.array(p[:3]) for p in wing['arm']]
        r = [p[3] for p in wing['arm']]
        sag = np.array([0, -0.16, 0])
        limbs.append(S.blend(0.20, S.path(S.curve([A[0], (A[0] + A[1]) / 2 + sag, A[1]], 5), S.along([r[0], r[0] * 0.98, r[1] * 0.80, r[1]], 11)),
                             S.path(S.curve([A[1], A[1] * 0.6 + A[2] * 0.4 + sag * -0.6, A[2]], 5), S.along([r[1], r[1] * 1.02, r[2] * 0.76, r[2]], 11)),
                             S.ell(A[2], r[2] * 1.12), S.ell(A[0] + 0.15 * (c - A[0]), (0.92, 0.88, 1.0))))
    return S.blend(0.45, trunk, *more, *limbs)


def toes_of(paw, out, across, r):
    """Three toes before a paw and one behind, each knuckled and let down over the edge it holds: [(points, thickness)]."""
    all_ = []
    for k, (a, long) in enumerate(((-0.62, 0.86), (0.0, 1.0), (0.62, 0.86), (math.pi, 0.60))):
        d = math.cos(a) * out + math.sin(a) * across
        p = [paw + 0.10 * d, paw + d * 0.40 * long + np.array([0, 0.11, 0]), paw + d * 0.74 * long + np.array([0, -0.06, 0])]
        all_.append((p, [r * 0.62, r * 0.60, r * 0.42]))
    return all_


def short(f):
    """The head's solids are drawn a fifth longer than it is: from the eye forward this draws them in."""
    at = lambda z: np.where(z > 0.75, 0.75 + (z - 0.75) * SNOUT, z)      # noqa: E731
    back = lambda P: np.stack([P[:, 0], P[:, 1], np.where(P[:, 2] > 0.75, 0.75 + (P[:, 2] - 0.75) / SNOUT, P[:, 2])], 1).astype(sculpt.F32)      # noqa: E731
    return sculpt.Field(lambda P: f.d(back(P)) * SNOUT, [*f.lo[:2], float(at(f.lo[2]))], [*f.hi[:2], float(at(f.hi[2]))])


SNOUT = 0.72


def head_solid():
    """The skull and the upper jaw of an old one, about the joint of the neck, z along the snout, metres: a heavy brow over a sunk eye, a cheekbone, a bridge that
    dips and rises again to the nose, a lip that comes down over the fangs."""
    S = sculpt
    both = S.both
    skull = S.blend(0.20, S.ell((0, 0.12, 0.02), (0.45, 0.43, 0.62)), S.path([(0, 0.13, 0.45), (0, 0.06, 1.05), (0, 0.02, 1.62), (0, 0.02, 2.12), (0, -0.05, 2.40)], [0.40, 0.29, 0.225, 0.235, 0.17]))
    ridge = both(S.path([(0.20, 0.42, 0.72), (0.12, 0.30, 1.18), (0.085, 0.235, 1.62), (0.10, 0.27, 2.02)], [0.075, 0.062, 0.050, 0.060]))
    brow = both(S.path([(0.24, 0.40, -0.34), (0.42, 0.52, 0.12), (0.50, 0.50, 0.54), (0.43, 0.40, 0.90), (0.26, 0.30, 1.22)], [0.11, 0.165, 0.165, 0.120, 0.05]))
    cheek = both(S.blend(0.12, S.path([(0.34, 0.02, 1.16), (0.47, 0.04, 0.78), (0.52, 0.0, 0.36), (0.46, -0.06, 0.0)], [0.055, 0.090, 0.125, 0.12]), S.ell((0.38, -0.20, 0.04), (0.21, 0.34, 0.42))))
    lip = both(S.path([(0.40, -0.22, 0.34), (0.35, -0.20, 0.80), (0.29, -0.15, 1.24), (0.27, -0.20, 1.66), (0.23, -0.27, 2.06), (0.13, -0.27, 2.36), (0.0, -0.33, 2.50)], [0.075, 0.080, 0.078, 0.095, 0.110, 0.110, 0.115]))
    nose = both(S.blend(0.06, S.ell((0.17, 0.15, 2.20), (0.135, 0.125, 0.20)), S.path([(0.24, 0.10, 2.05), (0.27, 0.20, 2.16), (0.21, 0.25, 2.30)], [0.045, 0.050, 0.045])))
    f = S.blend(0.09, skull, ridge, brow, cheek, lip, nose)
    f = S.carve(f, both(S.ell((0.53, 0.25, 0.66), (0.14, 0.120, 0.21))), 0.05)
    f = S.carve(f, both(S.path([(0.30, 0.13, 2.36), (0.23, 0.15, 2.24), (0.22, 0.20, 2.12)], [0.062, 0.056, 0.030])), 0.04)
    f = S.carve(f, both(S.path([(0.50, 0.20, 1.30), (0.36, 0.13, 1.62)], [0.10, 0.05])), 0.10)                  # hollow under the bridge, as on an old horse
    lids = both(S.blend(0.03, S.path([(0.45, 0.23, 0.42), (0.525, 0.345, 0.58), (0.530, 0.335, 0.76), (0.46, 0.22, 0.93)], [0.045, 0.062, 0.060, 0.040]),
                        S.path([(0.45, 0.21, 0.42), (0.505, 0.120, 0.58), (0.500, 0.115, 0.76), (0.46, 0.20, 0.93)], [0.030, 0.034, 0.034, 0.030])))
    return S.blend(0.025, f, lids)


JAW = -9.0                                                           # degrees its mouth is open


def jaw_solid():
    S = sculpt
    side = S.both(S.path([(0.40, -0.30, 0.02), (0.37, -0.46, 0.45), (0.28, -0.45, 1.15), (0.19, -0.41, 1.80), (0.0, -0.37, 2.24)], [0.24, 0.23, 0.17, 0.15, 0.15]))
    floor = S.path([(0, -0.46, 0.1), (0, -0.60, 0.9), (0, -0.52, 1.9)], [0.28, 0.24, 0.17], flat=((0, 1, 0), 0.55))
    beard = S.both(S.path([(0.22, -0.66, 0.8), (0.18, -0.68, 1.4), (0.08, -0.64, 1.95)], [0.06, 0.07, 0.06]))
    return S.blend(0.10, side, floor, beard, S.ell((0, -0.54, 2.06), (0.17, 0.18, 0.22)))


def thorn(line, r0, r1=0.012, seg=5, flat=1.0):
    n = len(line)
    return tube(line, [r0 + (r1 - r0) * (k / (n - 1)) ** 0.85 for k in range(n)], seg)


def bend(a, b, c, n=5):
    """n + 1 points from a to c, drawn toward b."""
    a, b, c = (np.asarray(v, dtype=float) for v in (a, b, c))
    return [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for t in [k / n for k in range(n + 1)]]


def fin(p, t, b, s, long, high, thick):
    """One blade of the crest: along the back (t, toward the tail) and up (b), its point swept back, a ridge down either face."""
    q = lambda x, y, z: tuple(p + t * x * long + b * y * high + s * z)      # noqa: E731
    return loft([[q(-0.42, -0.25, 0), q(0.0, -0.25, thick), q(0.5, -0.25, 0), q(0.0, -0.25, -thick)], [q(-0.12, 0.45, 0), q(0.17, 0.42, thick * 0.6), q(0.50, 0.36, 0), q(0.17, 0.42, -thick * 0.6)],
                 [q(0.60, 1.0, 0), q(0.62, 0.985, thick * 0.05), q(0.64, 0.97, 0), q(0.62, 0.985, -thick * 0.05)]])


def sheet(A, B, dip, bow, nu, nv, turned=False):
    """A wing's skin between two lines of nu + 1 points that leave one place (or two): its free edge hollowed by dip, the whole of it filled by the air by bow.
    A corner's normal is not one: it says where on the skin it is, (along, across, 1) with 0.8 for a whole (dragon.js reads it back, and works out the facing)."""
    V, K = [], []
    face = unit(np.cross(A[-1] - A[0], B[-1] - B[0]))
    if face[1] > 0:
        face = -face
    wide = np.linalg.norm(A[-1] - B[-1])
    for i in range(nu + 1):
        for j in range(nv + 1):
            t, v = i / nu, j / nv
            s = t * (1 - dip * math.sin(math.pi * v) ** 0.8 * t ** 1.5)
            x = s * nu
            k = min(int(x), nu - 1)
            a, b = (L[k] * (1 - x + k) + L[k + 1] * (x - k) for L in (A, B))
            V.append(a * (1 - v) + b * v + face * (bow * wide * math.sin(math.pi * v) * s))
            K.append((0.8 * t, 0.8 * v, 1.0))
    T = []
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j
            T += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    V, T, K = np.array(V), np.array(T), np.array([unit(k) for k in K])
    return sculpt.Skin(V, T, K[T].reshape(-1, 3), np.zeros(len(T) * 3), None, 'sail')


def wing(sh, side):
    """[(material, shape)]: four fingers from the wrist to the rim, bowed as the skin pulls them, and the skin between them, back to the flank."""
    w = sh['wings'][side]
    S_, E, W = (np.array(p[:3]) for p in w['arm'])
    root, out = np.array(w['root']), []
    n = 8
    fingers = []
    mid = np.mean(w['tips'], axis=0)
    for k, tip in enumerate(w['tips']):
        tip = np.array(tip)
        pull = unit(mid - (W + tip) / 2) if k in (0, 3) else np.zeros(3)
        line = bend(W, (W + tip) / 2 - pull * 0.09 * np.linalg.norm(tip - W) + np.array([0, 0.30, 0.10]), tip, n)
        fingers.append(line)
        long = unit(line[-1] - line[-2])
        thick = [0.21, 0.150, 0.135, 0.150, 0.110, 0.085, 0.085, 0.055, 0.04]
        out.append(('stone-membrane', tube(line + [tip + long * 0.42 + np.array([0, -0.10, 0])], [q * (1.0 if k else 1.2) for q in thick] + [0.008], 5)))
    back = bend(E, (E + root) / 2 + np.array([0, -0.55, 0]), root, n)
    flank = bend(S_, (S_ + root) / 2, root, n)
    for a, b, dip, bow in ((fingers[0], fingers[1], 0.20, 0.10), (fingers[1], fingers[2], 0.22, 0.12), (fingers[2], fingers[3], 0.24, 0.13)):
        out.append(('stone-wing', sheet(a, b, dip, bow, n, 6)))
    out.append(('stone-wing', sheet(fingers[3], back, 0.26, 0.11, n, 7)))
    out.append(('stone-wing', sheet(back, flank, 0.0, 0.05, n, 3)))
    out.append(('stone-wing', sheet(bend(W, (W + E) / 2, E, n), bend(W, (W + S_) / 2 + (E - (W + S_) / 2) * 0.30, S_, n), 0.0, 0.0, n, 3)))      # and the strip before the elbow
    out.append(('stone-horn', thorn(bend(W, W + np.array([0, 0.55, 0.1]), W + unit(W - E) * 0.55 + np.array([0, 0.65, 0.35]), 4), 0.13)))
    return out


def snapped(shapes):
    """The whole beast on a grid of 30 mm that is a round number of the file's own steps (export_site.Glb.mesh(): 32767 to half its length, 62 to a cell), or a
    third of its bytes were the last bits of where its corners are: it is seen from thirty metres."""
    V = np.concatenate([g.V for _, g in shapes])
    lo = V.min(axis=0)
    cell = float((V.max(axis=0) - lo).max()) / 1057
    for _, g in shapes:
        g.V = lo + np.round((g.V - lo) / cell) * cell
    return shapes


def strolled(g):
    """A skin's triangles as a strip runs over it, each turned so that the corner it adds comes last (export_site.walked()): half the bytes of its faces."""
    T = g.L.reshape(-1, 3).tolist()
    across = {}
    for i, t in enumerate(T):
        for k in range(3):
            across.setdefault((t[k], t[(k + 1) % 3]), []).append((i, k))
    done, order = [False] * len(T), []
    for start in range(len(T)):
        if done[start]:
            continue
        now, trail = (start, 0), []
        while now:
            i, k = now
            done[i] = True
            a, b, c = (T[i][(k + j) % 3] for j in range(3))
            order.append([3 * i + (k + j) % 3 for j in range(3)])
            trail += [(a, c), (c, b)] if len(order) % 2 else [(c, b), (a, c)]
            now = None
            while trail and now is None:
                now = next((n for n in across.get(trail.pop(), ()) if not done[n[0]]), None)
    o = np.array(order).ravel()
    return sculpt.Skin(g.V, g.L[o].reshape(-1, 3), g.N[o], g.K[o], g.ramp, g.finish)


def hard(g, finish='nail'):
    """Horn, claw, blade: a plain shape, a corner the same for every face that meets in it. Which way they face dragon.js works out."""
    import export_site
    g = geo(g)
    vi = export_site.corners(g, 180.0)[2]
    return strolled(sculpt.Skin(g.V, vi.reshape(-1, 3), np.tile((0.0, 1.0, 0.0), (len(vi), 1)), np.zeros(len(vi)), None, finish))


def great_dragon():
    """[(material, Geo)], in the room's frame."""
    sh = shape()
    spine = Line(sh['spine'], sh['chest'])
    H = headframe(sh)
    top = unit(H[:3, 1])
    for i in range(0, 24):                                          # the neck's back turns to be the head's by the nape
        k = (1 - i / 24) ** 1.5
        b = spine.B[i] * (1 - k) + top * k
        spine.B[i] = unit(b - spine.T[i] * np.dot(b, spine.T[i]))
        spine.S[i] = np.cross(spine.B[i], spine.T[i])
    gold = gullet(spine, [Line(leg, 0, (0, 0.3, -1)) for leg in sh['legs'].values()])
    many = lambda n: n / sculpt.LEVEL                                # noqa: E731
    out = []

    def skin(field, step, tris, lines=(), eps=None, dear=None, hold=1.0, M=None, under='stone-scale-gold', over='stone-scale-red'):
        g = sculpt.mould(field, step, many(tris), None, 'scale', lines=lines, eps=eps, dear=dear, hold=hold)
        if M is not None:
            g = g.xf(M)
        pick = g.K.reshape(-1, 3)[:, 0] > 0.5
        for mat, at in ((over, ~pick), (under, pick)):
            if at.any():
                T, N = g.L.reshape(-1, 3)[at], g.N.reshape(-1, 3, 3)[at]
                used, new = np.unique(T, return_inverse=True)
                out.append((mat, strolled(sculpt.Skin(g.V[used], new.reshape(-1, 3), N.reshape(-1, 3), np.zeros(len(T) * 3), None, 'scale'))))
    paws = [np.array(leg[-1][:3]) for leg in sh['legs'].values()]
    dear = lambda P: np.clip(1.4 - np.min([np.linalg.norm(P - p, axis=1) for p in paws], axis=0), 0, 0.6) + 0.5 * (P[:, 1] > 24.0)      # noqa: E731
    skin(dragon_body(sh, spine), 0.085, BODY, [(gold, 1.0)], eps=0.09, dear=dear, hold=0.12)
    skin(short(head_solid()), 0.032, HEAD, [], eps=0.03, dear=lambda P: 0.5 * (P[:, 2] > 0.3) + 0.5 * np.clip(1.5 - np.linalg.norm((np.abs(P) * (1, 1, 1) - (0.50, 0.25, 0.66)), axis=1) / 0.28, 0, 1), hold=0.15, M=H)
    J = np.eye(4)
    J[:3, 3] = (0, -0.18, 0.0)
    jawed = H @ J @ tkit.rot('x', -JAW) @ np.linalg.inv(J)
    skin(short(jaw_solid()), 0.034, JAWS, [(lambda P: -0.50 - P[:, 1], 1.0)], eps=0.035, M=jawed)

    def lay(mat, shapes, M=None):
        g = tkit.merge([geo(s) for s in shapes])
        if M is not None:
            g = g.xf(M)
        out.append((mat, hard(g)))
    # the crest, a blade at a time from the crown to the tail's end, tall on the neck, low between the wings
    fins, u, k = [], 3.0, 0
    n = len(spine.P) - 1
    high = [0.62, 0.95, 0.90, 0.72, 0.62, 0.70, 0.62, 0.42, 0.30]
    while u < n - 7:
        p, t, b, s, r = spine.at(u)
        tall = np.interp(u, np.linspace(0, n, len(high)), high) * (0.66 + 0.68 * tkit.h('crest-%d' % k) / 96)      # no two of a height: grown, and some broken
        long = 0.32 + 0.50 * tall + 0.14 * tkit.h('long-%d' % k) / 96
        off = r * (1.0 + (0.12 if 38 < u < 60 else 0))
        lean = b + s * (0.34 * (tkit.h('lean-%d' % k) / 96 - 0.5))
        fins.append(fin(p + b * off, t, lean, s, long, tall, 0.045 + 0.10 * r))
        step = np.linalg.norm(spine.P[min(n, int(u) + 1)] - spine.P[int(u)])
        u += long * 0.72 / max(0.05, step)
        k += 1
    lay('stone-membrane', fins)
    # the tail's blade: a blade on edge, of the hide itself
    p, t, b, s, r = spine.at(n - 5)
    flat = unit(np.cross(t, (0.25, 0.1, 1.0)))
    ends = [(0.0, 0.14, 0.14, 0), (0.42, 0.24, 0.13, 0), (0.62, 0.62, 0.02, 0.62), (0.84, 0.36, 0.12, 0), (1.22, 0.44, 0.10, 0.05), (1.42, 0.60, 0.02, 0.42), (1.62, 0.33, 0.09, 0), (2.10, 0.30, 0.07, 0), (2.34, 0.37, 0.02, 0.30), (2.50, 0.19, 0.05, 0), (3.5, 0.02, 0.01, 0)]      # torn into points that lie back, as a pike's fin
    rings = []
    for x, w, th, back in ends:
        c = p + t * x
        nrm = np.cross(flat, t)
        rings.append([tuple(c + flat * w - t * back), tuple(c + nrm * th), tuple(c - flat * w * 0.84 - t * back * 0.7), tuple(c - nrm * th)])
    out.append(('stone-membrane', hard(loft(rings))))
    # the head: two great horns (SHAPE's own lines), the one toward the square snapped long ago, two small, thorns down the jaw, no two of a length; behind each cheek a frill
    # of skin on ribs, torn
    horn, fans, teeth = [], [], []
    for sg, line in ((-1, sh['horns']['R']), (1, sh['horns']['L'])):
        C = np.array(sculpt.curve(line, 4 if len(line) == 4 else 5))
        ringed = [r * (1.0 + (0.085 if i % 2 else -0.03) * (1 - i / len(C))) for i, r in enumerate(C[:, 3])]
        one = tube([tuple(p) for p in C[:, :3]], ringed, 8)
        if len(line) == 4:                                              # broken off: splinters where it goes on in the other
            end, way = C[-1, :3], unit(C[-1, :3] - C[-2, :3])
            for i, v in enumerate(sorted(one.verts, key=lambda v: np.linalg.norm(np.array(v.co) - end))[:9]):
                off = np.array(v.co) - end
                v.co = tuple(np.array(v.co) + way * ((0.40, 0.02, 0.10, -0.14, 0.22, -0.20, 0.52, -0.05, 0.12)[i] * (np.linalg.norm(off) > 0.02) - 0.10 * (np.linalg.norm(off) <= 0.02)))
        else:                                                           # and a bite out of the whole one's upper edge, where the sky is behind it
            for v in one.verts:
                off = np.array(v.co) - (0.53, 2.14, -1.14)
                near = max(0.0, 1.0 - np.linalg.norm(off) / 0.27)
                v.co = tuple(np.array(v.co) - np.array((0.0, 0.075, 0.062)) * min(1.0, 1.8 * near))
        horn.append(one)
    for sg in (-1, 1):
        m = lambda P: [(sg * x, y, z) for x, y, z in P]                # noqa: E731
        horn.append(tube(m(sculpt.curve([(0.43, 0.16, -0.26), (0.72, 0.18, -0.66), (0.94, 0.36, -1.10)], 3)), sculpt.along([0.115, 0.080, 0.01], 7), 5))
        for z, x, y, long in ((0.02, 0.50, -0.52, 0.56 if sg > 0 else 0.34), (0.36, 0.50, -0.60, 0.44), (0.72, 0.43, -0.60, 0.17 if sg > 0 else 0.30)):
            horn.append(tube(m(bend((x, y, z), (x + 0.08, y - 0.08, z - long * 0.5), (x + 0.15, y - 0.04, z - long), 3)), [0.075, 0.06, 0.035, 0.006], 4))
        for j, (x, y, z, long) in enumerate(((0.30, 0.60, 0.44, 0.24), (0.42, 0.62, 0.12, 0.34), (0.20, 0.44, 0.86, 0.13))):      # on the brow, not in a row
            horn.append(tube(m([(x, y - 0.04, z), (x + 0.03, y + long * 0.45, z - long * 0.35), (x + 0.02, y + long * 0.8, z - long)]), [0.070, 0.045, 0.006], 4))
        rings, n = [], 11
        for j in range(n):                                              # ribs at the even ones; between them the edge hangs in, and here and there it is gone
            a = math.radians(75 - 12.5 * j)
            long = (0.62, 0.42, 0.96, 0.34, 1.02, 0.82, 1.16, 0.80, 0.86, 0.34, 0.62)[j if sg < 0 else 10 - j]
            root = np.array([0.39 + 0.05 * math.cos(a), -0.05 + 0.34 * math.sin(a), -0.10 - 0.10 * math.cos(a)])
            way = unit(np.array([0.62, math.sin(a), -math.cos(a)]))
            tip, mid, thick = root + way * long, root + way * long * 0.5 + np.array([0.05, 0, 0.03]), np.array([0.018, 0, 0.018]) * (1.8 if j % 2 == 0 else 0.7)
            rings.append(m([tuple(root + thick), tuple(mid + thick * 0.8), tuple(tip), tuple(mid - thick * 0.8), tuple(root - thick)]))
        fans.append(loft(rings if sg > 0 else rings[::-1]))
        for j, (z, long) in enumerate(((0.98, 0.13), (1.20, 0.20), (1.44, 0.14), (1.70, 0.36), (1.92, 0.19), (2.14, 0.42), (2.33, 0.22))):      # fangs where the lip comes down, small between, and a gap
            if sg < 0 and j == 4:
                continue
            x = np.interp(z, (0.55, 1.24, 1.66, 2.06, 2.36), (0.38, 0.30, 0.29, 0.26, 0.14))
            y = np.interp(z, (0.80, 1.24, 1.66, 2.06, 2.36), (-0.23, -0.19, -0.25, -0.33, -0.33))
            z = 0.75 + (z - 0.75) * SNOUT
            teeth.append(tube(m([(x, y, z), (x * 1.0, y - long * 0.6, z + 0.01), (x * 0.94, y - long, z - 0.06)]), [0.058, 0.040, 0.004], 4))
    lay('stone-horn', horn, H)
    lay('stone-horn', teeth, H)
    lay('stone-membrane', fans, H)
    low = []
    for sg in (-1, 1):
        for z, long in ((0.90, 0.12), (1.32, 0.17), (1.82, 0.26), (2.04, 0.34)):
            x = np.interp(z, (0.5, 1.2, 1.85, 2.2), (0.32, 0.25, 0.19, 0.07))
            z = 0.75 + (z - 0.75) * SNOUT
            low.append(tube([(sg * x, -0.30, z), (sg * x * 1.08, -0.26 + long * 0.6, z), (sg * x * 1.02, -0.26 + long, z - 0.04)], [0.050, 0.034, 0.004], 4))
    low.append(tube([(0, -0.66, 1.64), (0, -0.88, 1.54), (0, -1.02, 1.32)], [0.09, 0.055, 0.006], 5))
    lay('stone-horn', low, jawed)
    lay('lit-eye', [ball(0.135, (sg * 0.425, 0.255, 0.665), 1, (0.78, 0.86, 1.22)) for sg in (-1, 1)], H)
    # claws
    claws = []
    for name, leg in sh['legs'].items():
        A = [np.array(p[:3]) for p in leg]
        o = unit(np.array([A[3][0] - A[2][0], 0, A[3][2] - A[2][2]]) + np.array([0, 0, 0.5]))
        for line, thick in toes_of(A[3], o, np.cross((0, 1, 0), o), leg[3][3]):
            d = unit(line[2] - line[1])
            tip = line[2]
            claws.append(tube([tip - d * 0.06 + np.array([0, 0.03, 0]), tip + d * 0.17 + np.array([0, 0.03, 0]), tip + d * 0.30 + np.array([0, -0.14, 0]), tip + d * 0.31 + np.array([0, -0.36, 0])], [0.105, 0.095, 0.06, 0.006], 5))
    lay('stone-horn', claws)
    for side in 'RL':
        for mat, s in wing(sh, side):
            out.append((mat, s if isinstance(s, sculpt.Skin) else hard(s)))
    return snapped(out)


BODY, HEAD, JAWS = 4700, 1500, 380                                 # triangles: the scales are the shader's


def roofed(make):
    """cast.dragon(), but the great one is great_dragon(), where it stands (cast_place.py asks for stands)."""
    def dragon(name, *a, **k):
        r = make(name, *a, **k)
        if name != 'great-dragon':
            return r

        def pose(*_, **__):
            m = tkit.Model(name)
            for mat, g in great_dragon():
                m.parts.setdefault(('shell', mat), []).append(g)
            return m
        r.pose, r.stands = pose, place(0.0, -GROUND, 0.0)
        return r
    return dragon


GROUND = -0.45                                                       # the town's ground in the room's frame (export_site.py)


def install():
    cast.dragon = roofed(cast.dragon)
    civic.rotunda = rotunda
