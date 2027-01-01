# All of him as light shapes with their places on two sheets, kept in one file for paint.py and pack.py.
#   blender --background --factory-startup --python shape.py -- FIGURE.json BODY.npz TUNIC.npz MANTLE.npz OUT.npz [LOOK.png]      MANTLE.npz: - for whoever wears none
# "clothes" in person.json may say: "belt": false; "roll": true (a book roll in the left fist, the old man's if it is not said); "wool": "#b9ae92", the tunic's; "stripes": false, or their colour.
# "shown" in person.json, beside "clothes": ["head"]: skin of those bones (fig.json's names) that only their own hands and forearms shut in, a chin on a fist, is kept, for it shows as they turn; left out if it is not said.
# Things of their own come from people/WHO/own.py, if there is one (people/proof-large/own.py is the least of them):
#   pieces(b, J, share, X, Q, folder, size) -> {name: wear.Piece}      b: BODY.npz; J: {joint: place}; share('hand.R', ...): how much each corner goes with those bones; X, Q: the fallen tunic and its
#       squares; folder: where BODY.npz lies; size: 1 for one as tall as the old man. Each piece is light already, with V, T, uv (metres of the sheet, as they are to stand there), N, W and kind; how open
#       it lies is worked out here
#   skin(R, N, W, names, J, here) -> more, tint, laid, much, dull      marks on their skin, for each texel of it that is drawn: R, N, W: where it is on them at rest, which way it faces, its bones; more: relief in
#       metres; tint: multiplies the colour; laid, much: a colour laid over it and how much of it; dull: how much less it shines
#   paint(s, col, high, x, y, k) -> col, high[, blue]      paint.py's sheet after everything of the clothes is on it: x, y: metres of the sheet, k: texels to a metre, high: relief in metres; blue: the
#       second picture's third colour, how open it lies or, for kind 7, how it shines
# With no mantle its place on the sheet is free: 0 to 2.07 across and 0 to 1.32 down.
# The cloths' sheet is SHEET metres: the mantle as it lies flat, under it the tunic's front and back, and beside them the leather, the papyrus and the bronze.
import importlib.util
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from mathutils import Vector                                 # noqa: E402
from scipy import ndimage as nd                              # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import body                                                  # noqa: E402
from apart import apart, whole                               # noqa: E402
import wear                                                  # noqa: E402
from measures import measures                                # noqa: E402
from wear import Piece, TAU, joined, rod, smooth, swept, tris, unit      # noqa: E402

SHEET = (2.88, 2.78)
TUNIC_AT = ((0.518, 1.365), (1.552, 1.365))  # the middle of the front's shoulder on the sheet, and the back's
SIDE = 2.075                                 # where the small things' column begins
DROP = 0.22                                  # and how much lower than they are written here, since the mantle is deeper
SKIN, TABBY, TWILL, HIDE, BRONZE, ROLL, EYE = range(7)
MANY = {'mantle': int(os.environ.get('MANTLE_TRIS', 17000)), 'tunic': int(os.environ.get('TUNIC_TRIS', 10800))}


def own(who):
    """people/WHO/own.py, or None."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people', who or '')
    if not who or not os.path.exists(folder + '/own.py'):
        return None
    sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location('own_of_' + who.replace('-', '_'), folder + '/own.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lent(P, N, body, W, allowed, spread=6):
    """The bones' weights at P from the skin nearest it."""
    mine = np.flatnonzero(allowed)
    far, i = cKDTree(body[mine]).query(P, k=spread)
    w = 1 / (far + 0.012) ** 2
    return (W[mine[i]] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)


def cords(t, X, NX, WX, light, slit):
    """The twisted cords his tunic's edges end in, each along its edge; and the one down beside the slit, with its knot and what hangs from it."""
    I, h = t['ids'], float(t['h'])                            # noqa: E741
    nx, (rows, cols) = int(t['nx']), t['ids'].shape[1:]
    s, d = round(slit / h), int(np.flatnonzero((I[0, :, 0] >= 0))[-1])
    F, K = I
    body_ = np.flatnonzero(F[-1] >= 0)
    edge = wear.tree((light.V, light.T))
    lines = [(np.r_[F[0, nx - s:nx + s + 1], K[0, nx - s + 1:nx + s][::-1], F[0, nx - s]], 0.0021, 0.009, 7, 0.0)]
    lines += [(np.r_[F[:d + 1, j], K[:d + 1, j][::-1]], 0.0019, 0.012, 6, 0.0) for j in (0, cols - 1)]
    round_hem = np.r_[F[-1, body_], K[-1, body_[1:-1]][::-1], F[-1, body_[0]]]
    third = len(round_hem) // 3
    lines += [(round_hem[third * k:third * (k + 1) + 1 if k < 2 else None], 0.0026, 0.014, 6, 0.0) for k in range(3)]
    lines += [(F[0:round(long / h), nx + g * (s + 1)], 0.0014, 0.009, 6, 0.0018) for g, long in ((-1, 0.115), (1, 0.092))]
    out = []
    for k, (line, r, gap, sides, off) in enumerate(lines):
        P = X[line]
        P = P + nd.gaussian_filter1d(np.array([edge.find_nearest(Vector(p))[0] for p in P]) - P, 1.0, axis=0, mode='nearest') + NX[line] * off      # onto the light cloth
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = max(4, round(far[-1] / gap))
        g = np.linspace(0, far[-1], n)
        P = np.stack([np.interp(g, far, P[:, c]) for c in range(3)], 1)
        w = WX[line][np.abs(far[:, None] - g).argmin(0)]
        r = np.full(n, r)
        if k >= len(lines) - 2:                               # the knot, and a tassel of the ends
            down = unit(np.array([0.0, -1.0, 0.0]) * 0.8 + unit(P[-1] - P[-3]) * 0.2)
            P = np.concatenate([P, P[-1] + down * np.array([0.003, 0.006, 0.009, 0.012, 0.020, 0.030])[:, None] + NX[line[-1]] * 0.002])
            r = np.concatenate([r, [0.0040, 0.0046, 0.0036, 0.0030, 0.0042, 0.0046]])
            w = np.concatenate([w, np.repeat(w[-1:], 6, 0)])
        p = rod(P, r, (SIDE + 0.005, 2.485), (min(0.78, far[-1]), 0.030), sides)
        i = cKDTree(P).query(p.V)[1]
        p.W, p.line = w[i], (P, r, w, sides, p.uv[0, 0], p.uv[len(P) * (sides + 1) - 1, 0], TABBY)
        out.append(p)
    return out


def fringe(m, M, WM):
    """The mantle's warp left long at its short ends: twisted two and two, uneven, knotted."""
    ids, q = m['ids'], np.random.default_rng(77)
    out = []
    step = 0.020 / float(m['h'])
    for end, inner in ((ids[0], ids[4]), (ids[-1], ids[-5])):
        for j in np.arange(1, len(end) - 1, step) + q.uniform(-0.6, 0.6, len(np.arange(1, len(end) - 1, step))):
            j = int(np.clip(round(j), 0, len(end) - 1))
            at, way, long = M[end[j]], unit(M[end[j]] - M[inner[j]]), q.uniform(0.060, 0.092)
            t = np.array([0, 0.25, 0.62, 0.90, 0.95, 1.0])
            down = np.array([0, -1.0, 0]) + q.normal(0, 0.16, 3) * [1, 0, 0.5]
            P = at + way * (0.0025 * (1 - np.exp(-t * 9)))[:, None] + down * (long * t ** 1.3)[:, None]
            p = rod(P, [0.0013, 0.0012, 0.0011, 0.0011, 0.0024, 0.0010], (SIDE + 0.01 + q.uniform(0, 0.5), 2.534), (0.10, 0.018), 4, False)
            p.W = np.tile(WM[end[j]], (len(p.V), 1))
            p.line = (P, [0.0013, 0.0012, 0.0011, 0.0011, 0.0024, 0.0010], np.tile(WM[end[j]], (len(P), 1)), 4, p.uv[0, 0], p.uv[-1, 0], TWILL)
            out.append(p)
    for end, inner in ((ids[0], ids[4]), (ids[-1], ids[-5])):      # and at each corner a thicker cord with its knot
        for j in (0, -1):
            t = np.array([0, 0.2, 0.45, 0.7, 0.84, 0.88, 0.92, 0.95, 1.0])
            P = M[end[j]] + unit(M[end[j]] - M[inner[j]]) * (0.010 * (1 - np.exp(-t * 9)))[:, None] + np.array([0.02, -1.0, 0.01]) * (0.125 * t)[:, None]
            p = rod(P, [0.0026, 0.0025, 0.0024, 0.0025, 0.0024, 0.0048, 0.0050, 0.0026, 0.0040], (SIDE + 0.01, 2.534), (0.12, 0.018), 6, False)
            p.W = np.tile(WM[end[j]], (len(p.V), 1))
            p.line = (P, [0.0026, 0.0025, 0.0024, 0.0025, 0.0024, 0.0048, 0.0050, 0.0026, 0.0040], np.tile(WM[end[j]], (len(P), 1)), 6, p.uv[0, 0], p.uv[-1, 0], TWILL)
            out.append(p)
    print('FRINGE', len(out), 'threads')
    p = joined(out)
    p.kind[:] = TWILL
    return p, [q.line for q in out]


def lines(all_, corners, open_, give):
    """The cords and the fringe as the lines they were spun round: the page spins them again (near.js), which is a tenth of sending the threads."""
    P = np.concatenate([q[0] for q in all_])
    i = cKDTree(corners).query(P)[1]
    each = np.array([[len(q[0]), q[3], q[6], q[4], q[5]] for q in all_], float)      # how many points, how many sides, of what cloth, and its stretch of the sheet
    return {'line.P': P, 'line.r': np.concatenate([q[1] for q in all_]), 'line.W': np.concatenate([q[2] for q in all_]), 'line.each': each, 'line.open': open_[i], 'line.give': give[i]}


def given(fig, W, X, act):
    """How far each corner has to be moved before its bones for it to come out at act when he is at the other end of what he does."""
    held, then = body.town_bones(fig), body.town_bones(fig, 1.0)
    D = np.stack([then[b[0]] @ np.linalg.inv(held[b[0]]) for b in fig['bones']])
    B = np.einsum('ij,jkl->ikl', W, D)
    return np.linalg.solve(B[:, :3, :3], (act - B[:, :3, 3])[..., None])[..., 0] - X


def evened(W, E, times):
    n = np.bincount(E.ravel(), minlength=len(W))[:, None]
    for _ in range(times):
        s = np.zeros_like(W)
        np.add.at(s, E[:, 0], W[E[:, 1]])
        np.add.at(s, E[:, 1], W[E[:, 0]])
        W = 0.5 * W + 0.5 * s / n
    return W


def footprint(P, past=0.0042, many=64):
    """The outline a sole is cut to round the places P a foot stands on (along, across), one after the other: past them all round, bridged over the gaps between the toes."""
    c = (P.max(0) + P.min(0)) / 2
    Q, wide = P - c, 0.014
    r = []
    for th in np.linspace(0, TAU, 361)[:-1]:
        u = np.array([math.cos(th), math.sin(th)])
        on, off = Q @ u, np.abs(Q @ [-u[1], u[0]])
        near = (on > 0) & (off < wide)
        r.append((on[near] + np.sqrt(wide ** 2 - off[near] ** 2)).max() - wide + past if near.any() else np.nan)
    th, r = np.linspace(0, TAU, 361)[:-1], np.array(r)
    r = np.interp(th, th[np.isfinite(r)], r[np.isfinite(r)], period=TAU)
    ring = np.stack([np.cos(th), np.sin(th)], 1) * r[:, None]
    for go in range(2):                                      # evenly along it, and then the knife's own smooth line
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([ring, ring[:1]]), axis=0), axis=1))])
        at = np.linspace(0, s[-1], (360, many)[go] + 1)[:-1]
        ring = np.stack([np.interp(at, s, np.append(ring[:, k], ring[0, k])) for k in (0, 1)], 1)
        if go == 0:
            k = np.exp(-(np.arange(-30, 31) / 14.0) ** 2)
            ring = np.stack([np.convolve(np.pad(ring[:, j], 30, 'wrap'), k / k.sum(), 'valid') for j in (0, 1)], 1)
    return ring + c


def drawn(P, step=0.0065, closed=False):
    """A strap's line, smooth and with a corner every step metres."""
    Q = np.concatenate([P, P[:1]]) if closed else P
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = max(4, int(round(s[-1] / step)))
    at = np.linspace(0, s[-1], n + 1)[:-1 if closed else None]
    return np.stack([np.interp(at, s, Q[:, k]) for k in range(3)], 1)


def sandal(bvh, foot, yaw, W):
    """One laced sandal under and round a foot: foot, its corners; yaw, which way it points. The sole is cut to the foot; every strap is drawn tight over it and goes into the sole."""
    way, side = np.array([math.sin(yaw), 0, math.cos(yaw)]), np.array([math.cos(yaw), 0, -math.sin(yaw)])
    Y = np.array([0, 1.0, 0])
    inner = -np.sign(yaw)                                     # his great toe's side
    rng = np.random.default_rng(int(abs(yaw) * 1000) + (yaw > 0))
    low = foot[foot[:, 1] < 0.040]
    ring = footprint(np.stack([low @ way, low @ side], 1))
    m = len(ring)
    out2 = unit(np.stack([np.roll(ring[:, 1], -1) - np.roll(ring[:, 1], 1), np.roll(ring[:, 0], 1) - np.roll(ring[:, 0], -1)], 1))
    c = ring.mean(0)
    if ((ring - c) * out2).sum() < 0:
        out2 = -out2
    s = np.arange(m) / m
    ring = ring + out2 * (0.0007 * np.sin(TAU * (3 * s + rng.random())) + 0.0005 * np.sin(TAU * (7 * s + rng.random())))[:, None]
    a0, long = ring[:, 0].min(), np.ptp(ring[:, 0])
    t = (ring[:, 0] - a0) / long
    lift = 0.0030 * smooth(t, 0.80, 1.0) + 0.0045 * smooth(t, 0.24, 0.02)      # it cups the heel and turns up a little at the toes
    V, N, uv = [], [], []
    for g, y, up, v in ((-0.0010, 0.0004, -0.6, 1.612), (0.0, 0.0022, -0.1, 1.618), (0.0, 0.0085, 0.1, 1.632), (-0.0005, 0.0106, 0.5, 1.637), (-0.0016, 0.0117, 1.4, 1.641), (-0.0080, 0.0116, 9.0, 1.662)):
        q = ring + out2 * g
        V.append(way * q[:, :1] + side * q[:, 1:] + Y * (y + lift * min(1.0, y / 0.0085))[:, None])
        N.append(unit(way * out2[:, :1] + side * out2[:, 1:] + Y * up))
        uv.append(np.stack([SIDE + 0.02 + 0.76 * np.abs(2 * s - 1), np.full(m, v)], 1))
    n = len(V)
    I = np.arange(n * m).reshape(n, m)                        # noqa: E741
    A, B, C, D = I[:-1].ravel(), np.roll(I[:-1], -1, 1).ravel(), np.roll(I[1:], -1, 1).ravel(), I[1:].ravel()
    p = Piece(np.concatenate(V), np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)]), np.concatenate(uv), np.concatenate(N))
    f = np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]])
    over = (f * p.N[p.T].sum(1)).sum(1) < 0
    p.T[over] = p.T[over][:, ::-1]
    # the bed: from its rim, in, down to where the foot stands
    rows, flat = [V[-1]], [ring + out2 * -0.0080]
    for g, y in ((0.84, 0.0112), (0.50, 0.0106)):
        q = c + (flat[0] - c) * g
        flat.append(q)
        rows.append(way * q[:, :1] + side * q[:, 1:] + Y * (y + lift * (0.6 if g > 0.8 else 0.1))[:, None])
    mid_ = way * c[0] + side * c[1] + Y * 0.0106
    BV = np.concatenate(rows + [mid_[None]])
    J = np.arange(3 * m).reshape(3, m)
    A, B, C, D = J[:-1].ravel(), np.roll(J[:-1], -1, 1).ravel(), np.roll(J[1:], -1, 1).ravel(), J[1:].ravel()
    BT = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1), np.stack([J[2], np.roll(J[2], -1), np.full(m, 3 * m)], 1)])
    f = np.cross(BV[BT[:, 1]] - BV[BT[:, 0]], BV[BT[:, 2]] - BV[BT[:, 0]])
    BT[f[:, 1] < 0] = BT[f[:, 1] < 0][:, ::-1]
    place = np.concatenate(flat + [c[None]]) - c
    bed = Piece(BV, BT, [SIDE + 0.17, 1.75] + place * [1.0, inner * 0.8], wear.normals(BV, BT))
    parts = [p, bed]

    def spot(t_, off, y):
        across = ring[np.abs(t - min(max(t_, 0.04), 0.96)) < 0.05][:, 1]
        return way * (a0 + long * t_) + side * ((across.max() + across.min()) / 2 + off) + Y * y

    def hoop(c_, n_, up, reach, wide, closed=False, thick=0.0022, over_=0.0):
        """A strap round the foot in the plane through c_ whose normal is n_, drawn tight; up is where it is nought degrees, reach how far it goes to either side."""
        n_ = unit(n_)
        up = unit(up - n_ * (up @ n_))
        right = np.cross(up, n_)
        degs = np.linspace(0, TAU, 73)[:-1] if closed else np.radians(np.linspace(-reach, reach, 61))
        P = []
        for d in degs:
            r = up * math.cos(d) + right * math.sin(d)
            hit = bvh.ray_cast(Vector(c_ + r * 0.16), Vector(-r), 0.16)
            if hit[0] is not None and (closed or hit[0][1] > 0.023):
                P.append(np.array(hit[0]))
        P = np.array(P)
        hub = P.mean(0)
        for _ in range(60):                                   # tight: it bridges every hollow
            mean = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2
            if not closed:
                mean[0], mean[-1] = P[0], P[-1]
            o = unit(P - hub)
            P = P + o * np.maximum(((mean - P) * o).sum(1, keepdims=True), 0)
        if not closed:                                        # and into the sole at both ends, a little way out from the foot
            ends = []
            for q in (P[0], P[-1]):
                o = unit((q - hub) * [1, 0, 1])
                ends.append([q + o * 0.0010 - Y * (q[1] - 0.0170), q + o * 0.0004 - Y * (q[1] - 0.0070)])
            P = np.concatenate([ends[0][::-1], P, ends[1]])
        P = drawn(P, closed=closed)
        O = unit(P - hub - n_ * ((P - hub) @ n_)[:, None])
        for _ in range(6):                                    # it turns down into the sole without a jog
            mean = (np.roll(O, 1, 0) + np.roll(O, -1, 0)) / 2
            if not closed:
                mean[0], mean[-1] = O[1], O[-2]
            O = unit(O + mean)
        k = len(P)
        w = wide * (1 + 0.10 * np.sin(np.linspace(0, 9, k) + rng.random() * 6)) if not closed else wide
        parts.append(swept(P + O * (0.0002 + over_), O, w, thick, (SIDE + 0.02 + 0.3 * rng.random(), 1.41 + 0.035 * rng.integers(0, 5)), (0.35, 0.030), closed))
        return P
    hoop(spot(0.71, 0, 0.018), way + side * 0.14 * inner * -1, Y, 112, 0.0135)
    hoop(spot(0.53, 0, 0.024), way + side * 0.50, Y, 112, 0.0095)
    hoop(spot(0.53, 0, 0.024), way - side * 0.50, Y, 112, 0.0095, over_=0.0020)
    hoop(spot(0.27, 0, 0.040), way * 0.75 - Y * 0.62, Y + way, 126, 0.0105)

    def about(low_, high_):
        """The middle of the leg between two heights; wider apart where a stretched shin has no corner there."""
        while not (on_ := (foot[:, 1] > low_) & (foot[:, 1] < high_)).any():
            low_, high_ = low_ - 0.004, high_ + 0.004
        return foot[on_].mean(0)
    ank, shin = about(0.10, 0.115), about(0.140, 0.160)
    hoop(ank + [0, -0.004, 0], Y + way * 0.20, way, 180, 0.0110, closed=True, over_=0.0008)
    hoop(shin, Y - way * 0.10 + side * 0.06, way, 180, 0.0090, closed=True)
    # the thong: up through the sole between the first two toes, and over the foot to the strap round the ankle
    P, O = [], []
    for t_ in np.linspace(0.835, 0.30, 40):
        h = bvh.ray_cast(Vector(spot(t_, inner * 0.016 * float(smooth(t_, 0.35, 0.80)), 0.30)), Vector((0, -1, 0)), 0.4)
        if h[0] is None and not P:                            # clean through between the toes
            continue
        if h[0] is None or h[0][1] > ank[1] + 0.002:          # the shin begins
            break
        P.append(np.array(h[0]))
        O.append(np.array(h[1]) if h[1][1] > 0 else Y)
    P = np.array(P)
    for _ in range(60):
        mean = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2
        mean[0], mean[-1] = P[0], P[-1]
        P[:, 1] = np.maximum(P[:, 1], mean[:, 1])
    P = drawn(np.concatenate([[P[0] * [1, 0, 1] + Y * 0.0085], P]))
    O = unit(np.gradient(P, axis=0))
    O = unit(Y + way * 0.35 - O * ((Y + way * 0.35) * O).sum(1, keepdims=True))
    parts.append(swept(P + O * 0.0002, O, np.interp(np.linspace(0, 1, len(P)), [0, 0.15, 0.5, 1], [0.006, 0.008, 0.011, 0.014]), 0.0022, (SIDE + 0.1, 1.58), (0.3, 0.028)))

    def laid(rows_, wide, turn=0.0):
        """A loose end or a loop at the front of the ankle, lying on what is under it: (to the side, up, off the skin) from the knot, in mm."""
        q = drawn(np.array(rows_, float) / 1000, 0.004)
        P_ = []
        for x, y, z in q:
            o = knot + side * x + Y * y
            h_ = bvh.ray_cast(Vector(o + way * 0.12), Vector(-way), 0.24)
            P_.append((np.array(h_[0]) if h_[0] is not None else o) + way * (0.0040 + z))
        P_ = np.array(P_)
        for _ in range(3):
            P_[1:-1] = (P_[:-2] + 2 * P_[1:-1] + P_[2:]) / 4
        to = unit(np.gradient(P_, axis=0))
        lean = way + np.cross(to, way) * np.linspace(0, turn, len(P_))[:, None]
        parts.append(swept(P_, lean, wide, 0.0017, (SIDE + 0.3, 1.41), (0.12, 0.028)))
    h = bvh.ray_cast(Vector(ank + way * 0.15 + Y * 0.004), Vector(-way), 0.3)
    knot = np.array(h[0])
    for sg, far, end in ((-1, 34, 46), (1, 27, 36)):          # a bow: a loop to each side, no two alike, and its two ends
        laid([(0, 0, 3), (sg * far * 0.45, 9, 6), (sg * far * 0.92, 5, 6), (sg * far, -3, 5), (sg * far * 0.80, -9, 4), (sg * far * 0.40, -5, 3), (0, -1, 2)], 0.0060, 0.5 * sg)
        laid([(sg * 1, -1, 2), (sg * 9, -0.25 * end, 3), (sg * 14, -0.62 * end, 1), (sg * 13, -end, 2)], np.linspace(0.0065, 0.0045, 40)[:len(drawn(np.array([(sg * 1, -1, 2), (sg * 9, -0.25 * end, 3), (sg * 14, -0.62 * end, 1), (sg * 13, -end, 2)], float) / 1000, 0.004))], 0.7 * sg)
    k0 = knot + way * 0.0065
    parts.append(swept([k0 + Y * 0.0060 - way * 0.004, k0 + Y * 0.003, k0 - Y * 0.003, k0 - Y * 0.0070 - way * 0.004], np.tile(way, (4, 1)), [0.0075, 0.0085, 0.0085, 0.0075], 0.0035, (SIDE + 0.4, 1.45), (0.03, 0.028)))
    out_ = joined(parts)
    out_.W = np.tile(W, (len(out_.V), 1))
    out_.kind[:] = HIDE
    print('SANDAL', round(long * 1000), 'mm', len(out_.T), 'triangles')
    return out_


def belt(X, mid, at):
    """His belt on the tunic, its buckle a little to his right, the end let through it and hanging."""
    def ring(deg, y, tall=0.017):
        a = np.degrees(np.arctan2(X[:, 0] - mid[0], X[:, 2] - mid[1]))
        r = np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[1])
        near = np.abs(X[:, 1] - y) < tall
        d = np.abs((a[None, near] - deg[:, None] + 180) % 360 - 180)
        return np.array([np.percentile(r[near][k < 7], 80) if (k < 7).any() else 0 for k in d])
    deg = np.linspace(-180, 180, 73)[:-1]
    y = at - 0.012 * np.cos(np.radians(deg))
    r = ring(deg, at)
    r = np.where(r <= 0, np.median(r), r)
    k = np.exp(-0.5 * (np.arange(-6, 7) / 2.6) ** 2)
    r = np.convolve(np.pad(np.maximum(r, np.convolve(np.pad(r, 6, 'wrap'), k / k.sum(), 'valid')), 6, 'wrap'), k / k.sum(), 'valid') + 0.0015
    on = lambda d, off=0.0, dy=0.0: np.array([mid[0] + math.sin(math.radians(d)) * (np.interp(d, deg, r) + off), at - 0.012 * math.cos(math.radians(d)) + dy, mid[1] + math.cos(math.radians(d)) * (np.interp(d, deg, r) + off)])      # noqa: E731
    P = np.stack([mid[0] + np.sin(np.radians(deg)) * r, y, mid[1] + np.cos(np.radians(deg)) * r], 1)
    O = np.stack([np.sin(np.radians(deg)), 0 * deg, np.cos(np.radians(deg))], 1)
    leather = [swept(P, O, 0.034, 0.0042, (SIDE + 0.01, 1.170), (0.76, 0.060), True, bow=0.12)]
    B = -14.0
    out, right = np.array([math.sin(math.radians(B)), 0, math.cos(math.radians(B))]), np.array([math.cos(math.radians(B)), 0, -math.sin(math.radians(B))])
    c = on(B, 0.0070)
    Y = np.array([0, 1.0, 0])
    # the end past the buckle: under a loop, up behind the belt, over it and down, for a strap turns over and does not bend in its own plane
    q = np.array([on(x, o) for x, o in ((B + 1.5, 0.0062), (B - 3, 0.0080), (B - 7, 0.0074), (B - 12, 0.0070), (B - 17, 0.0052), (B - 20, 0.0030))])
    leather.append(swept(q, unit((q - [mid[0], 0, mid[1]]) * [1, 0, 1]), 0.028, 0.0034, (SIDE + 0.02, 1.245), (0.10, 0.050)))
    F = B - 17.0
    over_ = unit(on(F, 0.02) - on(F, 0.0))
    fall = [(-0.0010, 0.006), (0.0010, 0.0165), (0.0062, 0.0215), (0.0118, 0.0185), (0.0128, 0.008), (0.0126, -0.006), (0.0118, -0.018), (0.0105, -0.034), (0.0110, -0.055), (0.0130, -0.078), (0.0145, -0.100), (0.0150, -0.120), (0.0165, -0.134), (0.0185, -0.143)]
    q = np.array([on(F - 0.012 * max(0, -y_) * 1000 * 0.35, o, y_) for o, y_ in fall])
    n_ = len(q)
    fine = np.linspace(0, n_ - 1, 40)
    q = np.stack([nd.gaussian_filter1d(np.interp(fine, np.arange(n_), q[:, k]), 1.3, mode='nearest') for k in range(3)], 1)
    way_ = unit(np.gradient(q, axis=0))
    side_ = np.array([math.cos(math.radians(F)), 0, -math.sin(math.radians(F))])
    face = unit(np.cross(side_, way_))
    face = face * np.sign((face @ over_)[24])
    leather.append(swept(q, face, np.interp(fine, [0, 11, 12, 13], [0.027, 0.026, 0.021, 0.009]), 0.0034, (SIDE + 0.12, 1.245), (0.24, 0.050)))
    a = np.linspace(-0.5 * math.pi, 0.5 * math.pi, 13)
    lx, ly = np.abs(np.cos(a)) ** 0.45, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.45
    lp = [on(B - 7.0, 0.0020 + 0.0102 * x_, 0.0182 * y_) for x_, y_ in zip(lx, ly)]
    leather.append(swept(lp, [out * math.cos(t) + Y * math.sin(t) for t in a], 0.0090, 0.0022, (SIDE + 0.4, 1.250), (0.08, 0.028)))
    a = np.linspace(-0.56 * math.pi, 0.56 * math.pi, 21)
    bow = np.array([c + right * (0.021 * math.cos(t) - 0.002) + Y * 0.0245 * np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.8 for t in a])
    bow = np.concatenate([[c + right * -0.0088 - Y * 0.0195, c + right * -0.0082 - Y * 0.0228], bow, [c + right * -0.0082 + Y * 0.0228, c + right * -0.0088 + Y * 0.0195]])      # and round to its bar
    a = np.concatenate([[a[0]] * 2, a, [a[-1]] * 2])
    bar_ = np.array([bow[-1], c + right * -0.0085 + Y * 0.012, c + right * -0.0085, c + right * -0.0085 - Y * 0.012, bow[0]])
    knob = [np.array([c + right * -0.0095 + out * 0.0015, c + right * -0.004 + out * 0.0062, c + right * 0.004 + out * 0.0076, c + right * 0.0130 + out * 0.0074, c + right * 0.0205 + out * 0.0070, c + right * 0.0245 + out * 0.0052])]
    uv = (SIDE + 0.42, 1.80)
    metal = [rod(bow, 0.0030 + 0.0011 * np.cos(a), uv, (0.12, 0.05), 10), rod(bar_, 0.0024, uv, (0.12, 0.05), 7), rod(knob[0], [0.0030, 0.0034, 0.0031, 0.0029, 0.0027, 0.0017], uv, (0.10, 0.04), 8)]
    leather, metal = joined(leather), joined(metal)
    leather.kind[:], metal.kind[:] = HIDE, BRONZE
    return joined([leather, metal])


def held(J, side):
    """Where a hand that is closed round something has it: its middle, which way it lies (toward the thumb), and how far it is from there to the middle of each finger."""
    a = unit(J['finger2-2.' + side] - J['finger5-2.' + side])
    middle, wide = [], []                                     # the round through a finger's three joints
    for f in ('finger2', 'finger3', 'finger4', 'finger5'):
        p, q, s = [J['%s-%d.%s' % (f, i, side)] - a * (J['%s-%d.%s' % (f, i, side)] @ a) for i in (1, 2, 3)]
        u, v = q - p, s - p
        n = np.cross(u, v)
        o = p + (np.cross(n, u) * (v @ v) + np.cross(v, n) * (u @ u)) / (2 * n @ n)
        middle.append(o)
        wide.append(np.linalg.norm(o - p))
    o = np.mean(middle, axis=0)
    return o + a * (sum(J['finger%d-1.%s' % (i, side)] @ a for i in (2, 3, 4, 5)) / 4), a, wide


def roll(J):
    """The book roll in his left fist: papyrus round a rod with two knobs, its last turn standing off a little, and the strip that says what it is."""
    c, a, wide = held(J, 'L')
    r, half = float(np.clip(np.mean(wide) - 0.0095, 0.010, 0.016)), 0.135
    print('ROLL', np.round(wide, 4).tolist(), r)
    c = c + a * 0.035
    x = unit(np.cross(a, [0.2, 0.1, 1.0]))
    y = np.cross(a, x)
    V, N, uv, T = [], [], [], []
    n = 40
    turn = np.linspace(0, TAU * 1.13, n)
    rr = r + 0.0011 * turn / TAU + 0.0016 * smooth(turn, TAU * 1.03, TAU * 1.13)
    for z in (-1, -0.5, 0, 0.5, 1):
        q = c + a * half * z
        o = np.outer(np.cos(turn), x) + np.outer(np.sin(turn), y)
        V.append(q + o * rr[:, None])
        N.append(o)
        uv.append(np.stack([SIDE + 0.02 + 0.30 * (z * 0.5 + 0.5) * np.ones(n), 1.90 + 0.12 * turn / turn[-1]], 1))
    I = np.arange(5 * n).reshape(5, n)                        # noqa: E741
    A, B, C, D = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    p = Piece(np.concatenate(V), T, np.concatenate(uv), np.concatenate(N))
    if (np.cross(p.V[T[:, 1]] - p.V[T[:, 0]], p.V[T[:, 2]] - p.V[T[:, 0]]) * p.N[T].sum(1)).sum() < 0:
        p.T = p.T[:, ::-1]
    parts = [p]
    for z in (-1, 1):                                         # its ends: the turns, seen edge on
        q = c + a * (half - 0.0015) * z
        o = np.outer(np.cos(turn[:-4]), x) + np.outer(np.sin(turn[:-4]), y)
        rows = [q + o * rr[:-4, None] * g - a * z * (0.004 * (1 - g)) for g in (1.0, 0.24)]
        m = len(o)
        T = np.concatenate([np.stack([np.arange(m - 1), np.arange(1, m), np.arange(1, m) + m], 1), np.stack([np.arange(m - 1), np.arange(1, m) + m, np.arange(m - 1) + m], 1)])
        e = Piece(np.concatenate(rows), T, np.concatenate([np.stack([SIDE + 0.42 + 0.05 * g * np.cos(turn[:-4]), 1.96 + 0.05 * g * np.sin(turn[:-4])], 1) for g in (1.0, 0.24)]), np.tile(a * z, (2 * m, 1)))
        if (np.cross(e.V[T[:, 1]] - e.V[T[:, 0]], e.V[T[:, 2]] - e.V[T[:, 0]]) @ (a * z)).sum() < 0:
            e.T = e.T[:, ::-1]
        parts.append(e)
        s = half + np.array([-0.004, 0.012, 0.0165, 0.020, 0.027, 0.034, 0.037])
        parts.append(rod(c + np.outer(s * z, a), [0.0040, 0.0040, 0.0062, 0.0092, 0.0098, 0.0066, 0.0015], (SIDE + 0.55, 1.90), (0.10, 0.10), 12))
    tag = [c - a * (half + 0.001) + x * (r + 0.0005) * k for k in (0.75,)]
    q = [tag[0] + a * 0.012, tag[0] - a * 0.004, tag[0] - a * 0.018 - np.array([0, 0.006, 0]), tag[0] - a * 0.026 - np.array([0, 0.022, 0]), tag[0] - a * 0.028 - np.array([0, 0.042, 0])]
    parts.append(swept(q, np.tile(x, (5, 1)), 0.013, 0.0007, (SIDE + 0.55, 2.03), (0.10, 0.03)))
    out = joined(parts)
    out.kind[:] = ROLL
    return out


def main(figure, body_, tunic_, mantle_, out, look=None):
    b, t, m = [np.load(f) if f != '-' else None for f in (body_, tunic_, mantle_)]
    fig = json.load(open(figure))
    who, mine = fig['person'], own(fig.get('who'))
    has = {'belt': True, 'roll': 'targets' in who, 'fringe': True, **who.get('clothes', {})}
    names, W, V, F = list(b['names']), b['W'].astype(float), b['V'], b['F']
    J = dict(zip(b['jnames'], b['J']))
    size, broad, made, _ = measures(who, J, dict(zip(b['jnames'], b['straight'])) if 'straight' in b else None)      # the heights and breadths below are the old man's, at their size
    share = lambda *who: W[:, [names.index(w) for w in who]].sum(1)      # noqa: E731
    skin = np.arange(len(V)) < 13380
    X = wear.eased(t['X'], wear.edges(t['quads']), 10)
    crossed = who.get('clothes', {}).get('uncrossed', [])     # ["mantle"], ["tunic"] or both: whose folds went through each other, and had teeth there: they are taken out again (apart.py)
    taken = np.zeros_like(X)
    if 'tunic' in crossed:
        taken = apart(X, tris(t['quads']), t['rest'] * [1, 1, 5.0], rounds=450, step=0.004, say='tunic', body=(V[:13380], tris(F[skin[F].all(1)]))) - X
        X = X + taken
    in_ = np.zeros_like(X)
    if m is not None:                                         # the two were let fall one after the other: where the tunic still stands out through the mantle it is pressed in under it
        M = wear.eased(m['X'], wear.edges(m['quads']))
        if 'mantle' in crossed:
            M = apart(M, tris(m['quads']), np.c_[m['rest'][:, :2], np.zeros(len(M))], rounds=450, step=0.004, say='mantle', body=(V[:13380], tris(F[skin[F].all(1)])))
        N_ = wear.normals(M, tris(m['quads']))
        middle = np.array([0, 0, float(X[:, 2].mean())])
        N_ *= np.where((N_ * ((M - middle) * [1, 0, 1])).sum(1) < 0, -1, 1)[:, None]
        for _ in range(4):
            far, i = cKDTree(M).query(X + in_)
            out_ = ((X + in_ - M[i]) * N_[i]).sum(1)
            go = np.where((far < 0.016) & (X[:, 1] < 1.18 * size), np.maximum(out_ + 0.007, 0), 0)
            in_ = wear.eased(in_ - N_[i] * go[:, None], wear.edges(t['quads']))
        X = X + in_
        print('PRESSED', int((np.linalg.norm(in_, axis=1) > 0.001).sum()), 'at most', np.linalg.norm(in_, axis=1).max().round(4))
        NM = wear.normals(M, tris(m['quads']))
    NB, NX = wear.normals(V, tris(F)), wear.normals(X, tris(t['quads']))
    theirs = mine.pieces(b, J, share, X, t['quads'], os.path.dirname(os.path.abspath(body_)), size) if hasattr(mine, 'pieces') else {}
    all_ = wear.tree((V, F), (X, t['quads']), *([] if m is None else [(M, m['quads'])]), *[(p.V, p.T) for p in theirs.values()])
    print('sky ...', flush=True)
    if m is not None:
        sm, im = wear.sky(all_, M, NM), wear.sky(all_, M, -NM, 32)
    sx, ix, sb = wear.sky(all_, X, NX), wear.sky(all_, X, -NX, 32), np.ones(len(V))
    sb[skin] = wear.sky(all_, V[skin], NB[skin])

    # the bones they go with: the nearest skin's, evened along the cloth
    arms = share('forearm.R', 'hand.R', 'hand.L', 'head')
    left, right = skin & (V[:, 0] > -0.02), skin & (V[:, 0] < 0.02)
    WX = lent(X, NX, V, W, skin & (arms < 0.05), 8)
    WX = evened(WX, wear.edges(t['quads']), 24)
    WM = None if m is None else evened(lent(M, NM, V, W, skin & (arms + share('upperarm.R') < 0.05), 8), wear.edges(m['quads']), 90)
    for w in (WX,) if m is None else (WX, WM):                                        # a hem hangs from the hips, whatever a leg does
        legs = [names.index(n + s) for n in ('thigh', 'shin', 'foot') for s in ('.L', '.R')]
        w[:, names.index('pelvis')] += w[:, legs].sum(1)
        w[:, legs] = 0

    # what nobody can see of the cloths is left out before they are thinned
    def cloth(P, Q, uvq, so, si, inner, w, many, kind, on):
        seen = (np.maximum(so, si * inner)[Q] > 0.012).any(1) | (kind == TWILL)
        near = np.zeros(len(P), bool)
        near[Q[seen].ravel()] = True
        for _ in range(2):
            near[Q[near[Q].any(1)].ravel()] = True
        keep = near[Q].all(1)
        print(kind, 'squares', len(Q), 'kept', int(keep.sum()))
        dear = (P[:, 1] > 1.27 * size) & (np.abs(P[:, 0]) < 0.15 * broad) & (P[:, 2] > 0) if kind == TABBY else None      # his neck, where one looks
        spot = has.get('dear', {}).get('tunic' if kind == TABBY else 'mantle')      # and wherever person.json says: {"dear": {"mantle": [[x, y, z], metres round it]}}
        if spot:
            on_ = np.linalg.norm(P - spot[0], axis=1) < spot[1]
            dear = on_ if dear is None else dear | on_
        p, T, uv, N = wear.thin(P, Q[keep], uvq[keep], many, dear)
        if ('tunic' if kind == TABBY else 'mantle') in crossed:      # with fewer corners they do it again
            first, back = whole(p, uv)                        # a seam's two corners stay one
            q = apart(p[first], back[T], np.c_[uv[first], np.zeros(len(first))] * room, rounds=250, step=0.004, say='as sent', body=(V[:13380], tris(F[skin[F].all(1)])))
            p, N = q[back], wear.normals(q, back[T])[back]
        if kind == TABBY:
            print('AT THE NECK', int(((p[:, 1] > 1.27 * size) & (np.abs(p[:, 0]) < 0.15 * broad) & (p[:, 2] > 0)).sum()), 'of', len(p))
        if spot:
            print('DEAR', 'tunic' if kind == TABBY else 'mantle', int((np.linalg.norm(p[T].mean(1) - spot[0], axis=1) < spot[1]).sum()), 'of', len(T), 'triangles')
        k = cKDTree(P)
        far, i = k.query(p, k=4)
        a = 1 / (far + 1e-4)
        a /= a.sum(1, keepdims=True)
        q = Piece(p, T, uv, N, (w[i] * a[..., None]).sum(1), kind, (so[i] * a).sum(1))
        return wear.rimmed(q, on, kind)

    h = float(t['h'])
    of, rest = t['of'], t['rest']
    at = np.array(TUNIC_AT)
    wide, long, ends = np.abs(rest[:, 0]).max(), -rest[:, 1].min(), np.zeros(2) if m is None else m['rest'][:, :2].max(0)
    # the sheet was laid out for the old man's cloths: larger ones lie on it smaller, so many metres of cloth to a metre of sheet
    room = float(max(1.0, wide / 0.516, long / 1.401, ends[0] / 2.80, ends[1] / 1.305))
    print('ROOM', round(room, 3))
    flat = np.stack([at[of][:, None, 0] + rest[t['quads']][..., 0] / room * np.where(of == 0, 1, -1)[:, None], at[of][:, None, 1] - rest[t['quads']][..., 1] / room], -1)

    def hem(uv):
        s = (uv[:, 0] > (TUNIC_AT[0][0] + TUNIC_AT[1][0]) / 2).astype(int)
        x, y = np.abs(uv[:, 0] - at[s, 0]) * room, (uv[:, 1] - at[s, 1]) * room
        return (y > long - 0.004) | (x > wide - 0.004) | ((y < 0.003) & (x < made['slit'] + 0.002))
    ends = ends / room
    small = lambda uv: (uv[:, 0] < 0.004 + 0.01) | (uv[:, 0] > ends[0] + 0.01 - 0.004) | (uv[:, 1] < 0.014) | (uv[:, 1] > ends[1] + 0.006)      # noqa: E731
    pieces = {'tunic': cloth(X, t['quads'], flat, sx, ix, 0.8 * ((X[:, 1] < (0.45 * size if 'targets' in who else max(0.45 * size, X[rest[:, 1] < -long + 0.6 * h][:, 1].max() + 0.05))) | (np.abs(rest[:, 0]) > 0.40 * broad)), WX, MANY['tunic'], TABBY, hem)}
    if m is not None:
        pieces['mantle'] = cloth(M, m['quads'], m['rest'][m['quads']][..., :2] / room + 0.01, sm, im, 0.8, WM, MANY['mantle'], TWILL, small)

    # leather, bronze, papyrus
    side_ = [share('foot.L', 'shin.L') > 0.5, share('foot.R', 'shin.R') > 0.5]
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    for s, on, yaw in (('L', side_[0], math.radians(12)), ('R', side_[1], math.radians(-12))):
        g = V[skin & on, 1].min()
        g = np.array([0, g if g > 0.1 else 0.0, 0])           # who sits has the ground higher up in their frame
        foot = V[skin & on & (V[:, 1] < g[1] + 0.25 * size)] - g
        ten = foot[foot[:, 1] < 0.04]
        c = ten[:, [0, 2]] - ten[:, [0, 2]].mean(0)
        way = np.linalg.svd(c, full_matrices=False)[2][0]
        yaw = math.atan2(way[0], way[1]) if way[1] > 0 else math.atan2(-way[0], -way[1])
        print('FOOT', s, round(math.degrees(yaw), 1))
        pieces['sandal' + s] = sandal(wear.tree((V[:13380] - g, F[on[F].all(1)])), foot, yaw, row('foot.' + s))      # its laces are drawn round this leg alone: a child's two stand closer than they reach
        pieces['sandal' + s].V = pieces['sandal' + s].V + g
    mid = np.array([0.0, float(X[np.abs(X[:, 1] - made['at']) < 0.02][:, 2].mean())])
    if has['belt']:
        pieces['belt'] = belt(X, mid, made['at'])
        pieces['belt'].W = lent(pieces['belt'].V, None, V, W, skin & (share('pelvis', 'spine', 'chest') > 0.95), 12)
    spun = cords(t, X, NX, WX, pieces['tunic'], made['slit'])
    pieces['cord'] = joined(spun)
    pieces['cord'].kind[:] = TABBY
    tassels = []
    if m is not None and has['fringe']:
        pieces['fringe'], tassels = fringe(m, M, WM)
    if has['roll']:
        pieces['roll'] = roll(J)
        pieces['roll'].W = np.tile(row('hand.L'), (len(pieces['roll'].V), 1))
    for n in ('sandalL', 'sandalR', 'belt', 'roll', 'cord', 'fringe'):
        if n not in pieces:
            continue
        p = pieces[n]
        p.uv[:, 1] += DROP
        p.open = wear.sky(all_, p.V, p.N, 40, 0.4, 0.006)
        if n.startswith('sandal'):                            # light goes back and forth between a foot and what it stands on
            p.open = np.maximum(p.open, 0.24)
        if n == 'belt':
            keep = (p.open[p.T] > 0.02).any(1)
            print(n, len(p.T), int(keep.sum()))
            p.T = p.T[keep]
            p.open = np.maximum(p.open, 0.32)                 # white wool all round it gives light back
    for n, p in theirs.items():
        p.open = np.maximum(wear.sky(all_, p.V, p.N, 40, 0.4, 0.006), 0.05)
        pieces[n] = p

    # his skin where it shows
    arm = (share('upperarm.R', 'forearm.R', 'hand.R') > 0.3) & (np.linalg.norm(V - J['upperarm01.R'], axis=1) > 0.13 * size)      # as he talks it comes further out of its sleeve
    if 'targets' in who:
        see = share('head', 'neck') > 0.02
        see |= (V[:, 1] > 1.43 * size) & (np.abs(V[:, 0]) < 0.115 * broad)
        see |= (V[:, 1] > 1.20 * size) & (np.abs(V[:, 0]) < 0.17 * broad) & (V[:, 2] > 0.0)      # his breast, down into the sagging neck
        see |= share('forearm.R', 'hand.R', 'forearm.L', 'hand.L') > 0.05
        see |= (V[:, 1] > 1.10 * size) & (V[:, 1] < 1.40 * size) & (V[:, 0] < -0.07 * broad)               # his side, through the open sleeve
        see |= arm | ((share('upperarm.L') > 0.3) & (np.linalg.norm(V - J['upperarm01.L'], axis=1) > 0.08 * size))
        see |= V[:, 1] < 0.50 * size
        see &= ~((V[:, 1] > 1.38 * size) & (V[:, 0] < -0.115 * broad) & (V[:, 0] > -0.30 * broad) & (share('forearm.R', 'hand.R') < 0.02))      # on top of the shoulder that moves the tunic lies on him whatever he does
    else:                                                    # of others what no cloth lies over, as plain.py asks, whatever they wear
        from skin import landmarks                           # skin.py reads this file, so not before
        cover = wear.tree((X, t['quads']), *([] if m is None else [(M, m['quads'])]), *[(p.V, p.T) for n, p in theirs.items() if p.kind[0] in (TABBY, TWILL) and not n.startswith('lining')])      # a lining hides no skin: it lies under it
        see = np.zeros(len(V), bool)
        far = lambda i, long_: cover.ray_cast(Vector(V[i] - NB[i] * 0.020), Vector(NB[i]), long_ * size)[0] is None      # noqa: E731      from a little inside: cloth drawn tight lies in the skin as often as on it
        see[:13380] = [far(i, 0.10) for i in range(13380)]
        see |= share('hand.L', 'hand.R') > 0.5               # a palm on a hip has cloth before it
        see |= (share('head') > 0.5) & (b['rest'][:, 2] > landmarks(b['rest'])['ear'][2] - 0.01) | (share('neck') > 0.4)      # the face and the neck turn in what is over them
        trunk = np.flatnonzero((share('chest', 'spine') > 0.5) & skin & (V[:, 1] < J['neck01'][1] - 0.08 * size))
        bare = np.mean([far(i, 0.6) for i in trunk])
        print('BARE', round(float(bare), 3), 'of the breast and the back has no cloth before it, near or far')
        if who.get('years', 30) < 18 and bare > 0.12:
            raise SystemExit('Error: a child\'s tunic has fallen off, or fell on another body: nothing is written')
        deep_ = (share('chest', 'spine', 'pelvis', 'thigh.L', 'thigh.R') < 0.2) | (V[:, 1] > J['neck01'][1] - (0.10 if who.get('years', 30) < 18 else 0.18) * size)
        see &= deep_
        if fig.get('act'):
            see |= arm
        low = X[rest[:, 1] < -long + 0.6 * h]                # and the legs up to a hand over the hem
        see |= (share('thigh.L', 'thigh.R', 'shin.L', 'shin.R') > 0.5) & (V[:, 1] < low[cKDTree(low[:, [0, 2]]).query(V[:, [0, 2]])[1], 1] + 0.10 * size)
        see[:13380] |= [bool(sb[i] > 0.03 and deep_[i]) and far(i, 0.026) for i in range(13380)]  # what light reaches past the cloth a visitor sees too, down an open neck; not where the cloth lies on the skin
        see[F[(see & skin)[F].any(1)]] = True                                                     # one square in under every edge: on a shoulder that is 2 cm, and three came through the tunic
    see &= skin
    # round the neck it goes on under the cloth, drawn in: where it stopped at the edge one saw its toothed end, and the far side of the tunic past it
    under_, collar = np.zeros(len(V)), np.zeros(len(V), bool)
    if 'targets' not in who:
        young = who.get('years', 30) < 18
        collar = skin & (share('neck', 'chest', 'spine') > 0.35) & (V[:, 1] > J['neck01'][1] - (0.13 if young else 0.25) * size)
        for ring in range(1, 5):
            more = np.zeros(len(V), bool)
            more[F[(see & skin)[F].any(1)]] = True
            more &= collar & ~see
            under_[more] = min(0.004 * ring, 0.012) * size
            see |= more
        print('COLLAR', int((under_ > 0).sum()), 'corners more, under the cloth')
    # what is well under the tunic is drawn in a little, or it comes through as he breathes and talks
    under, i = cKDTree(X).query(V)
    a, b_ = np.abs(t['rest'][i][:, 0]), -t['rest'][i][:, 1]
    edge = np.minimum(np.hypot(np.maximum(a - made['slit'], 0), b_), np.where(b_ < made['deep'], np.abs(t['rest'][:, 0]).max() - a, 9))
    sink = 0.020 * (size if who.get('years', 30) < 18 else 1) * smooth(edge, -0.008, 0.030) * (under < 0.06) * (V[:, 1] > 1.0 * size) * smooth(share('head', 'neck', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R'), 0.5, 0.1)
    sink = np.maximum(sink, under_)
    keep = see[F].all(1) & ((sb[F] > 0.015).any(1) | collar[F].all(1) | (arm | (share('forearm.L', 'hand.L') > 0.5))[F].all(1))      # his left wrist too, seen between the folds
    for part in who.get('shown', []):                        # what only his own hands shut in, a chin on a fist, shows as he turns: how open it lies is asked again without them
        hands = share('forearm.L', 'hand.L', 'forearm.R', 'hand.R') > 0.5
        there = np.flatnonzero(see & (share(part) > 0.5) & ~hands & (sb < 0.10))
        free = wear.tree((V, F[~hands[F].any(1)]), (X, t['quads']), *([] if m is None else [(M, m['quads'])]), *[(p.V, p.T) for p in theirs.values()])
        then, more = np.zeros(len(V)), keep.copy()
        then[there] = wear.sky(free, V[there], NB[there])
        keep |= see[F].all(1) & (then[F] > 0.015).any(1)
        sb = np.maximum(sb, 0.5 * then)                       # and not black, for the hand is not always there
        print('SHOWN', part, int((keep & ~more).sum()), 'squares more, that his hands shut in')
    print('SKIN squares', int(keep.sum()), 'head', int((keep & (share('head')[F] > 0.5).all(1)).sum()))
    if look:
        import show
        things = [dict(V=V, F=F[keep], color=(0.62, 0.42, 0.32))]
        colours = {'tunic': (0.72, 0.66, 0.54), 'mantle': (0.30, 0.10, 0.055), 'belt': (0.12, 0.05, 0.02), 'roll': (0.7, 0.55, 0.3)}
        for n, p in pieces.items():
            things.append(dict(V=p.V, F=p.T, color=colours.get(n, (0.16, 0.07, 0.03)), rough=0.8))
        show.shots(things, look, [(20, 2.6, 0.95, 45), (-65, 2.6, 0.95, 45), (110, 2.6, 0.95, 45), (200, 2.6, 0.95, 45), (-10, 0.75, 1.08, 50), (10, 0.8, 0.10, 50), (100, 0.8, 0.10, 50), (30, 0.7, 1.12, 50, 0.16, 0.15)])
    G = given(fig, WX, X, wear.eased(t['act'], wear.edges(t['quads']), 10) + in_ + taken)
    G *= smooth(np.linalg.norm(G, axis=1), 0.0008, 0.003)[:, None]
    far, i = cKDTree(X).query(np.concatenate([pieces['tunic'].V, pieces['cord'].V]), k=3)
    a = 1 / (far + 1e-4)
    give = (G[i] * (a / a.sum(1, keepdims=True))[..., None]).sum(1)
    print('GIVES at most', np.linalg.norm(give, axis=1).max().round(3))
    for n, p in pieces.items():
        print(n, len(p.V), 'corners', len(p.T), 'triangles')
    both = [pieces[n] for n in ('cord', 'fringe') if n in pieces]
    gone = np.concatenate([give[len(pieces['tunic'].V):], *[np.zeros((len(q.V), 3)) for q in both[1:]]])
    spun = lines([q.line for q in spun] + tassels, np.concatenate([q.V for q in both]), np.concatenate([q.open for q in both]), gone)
    rows = {f'{n}.{k}': getattr(p, k) for n, p in pieces.items() for k in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')}
    if m is not None:
        rows.update(M=M, NM=NM, sm=sm, idm=m['ids'], hm=float(m['h']))
    np.savez_compressed(out, person=json.dumps(who), who=fig.get('who', ''), sink=sink, give=give, names=names, skin=F[keep], skinT=b['FT'][keep], sb=sb, NB=NB, X=X, NX=NX, sx=sx, ids=t['ids'], cut=json.dumps(made), room=room, h=h, nx=t['nx'], **rows, **spun)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
