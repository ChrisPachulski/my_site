# The yards behind the houses: the smith's wood, coal and scrap, the baker's washing, flour and faggots; and the hands' tools that the players' store,
# the garden and the houses' backs share: cloth cut from one grid into its stuffs, sticks, sacks, boards.
import math
from functools import cache

import numpy as np

import flora
import sculpt
import tkit
from polish import market, square, trades, walls
from polish.east import kit
from tkit import TAU, block, geo, join, lathe, loft, move, place, prism, rot, shift, tube, turn

lay, size = kit.lay, kit.size
FACE = 38.6                                                             # the houses' backs


# -- tools

def quads(P, closed=False, out=None):
    """A sheet through a grid of points (rows, across, 3), its faces turned to look along out(middles), or away from each row's middle."""
    P = np.asarray(P, dtype=np.float64)
    n, k = P.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k if closed else k - 1), indexing='ij')
    i, j = i.ravel(), j.ravel()
    j1 = (j + 1) % k
    F = np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j1, i * k + j1], axis=1)
    V = P.reshape(-1, 3)
    mid = V[F].mean(axis=1)
    N = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    away = mid - P.mean(axis=1)[i] if out is None else np.broadcast_to(np.array(out, dtype=np.float64), mid.shape)
    if (N * away).sum() < 0:
        F = F[:, ::-1]
    return tkit.Geo(V, F.ravel(), np.full(len(F), 4, dtype=np.int64))


def stuffs(g, label):
    """A shape of four-sided faces, smooth all over, cut into one piece a label: {label: Skin}. The pieces meet corner to corner."""
    s = square.soft(g)
    T, N, lab = s.L.reshape(-1, 3), s.N.reshape(-1, 3, 3), np.repeat(np.asarray(label, dtype=object), 2)
    return {key: part(s.V, T, N, lab == key) for key in dict.fromkeys(lab.tolist())}


def part(V, T, N, some):
    used, at = np.unique(T[some], return_inverse=True)
    return sculpt.Skin(V[used], at.reshape(-1, 3), N[some].reshape(-1, 3), np.zeros(int(some.sum()) * 3), None, None)


def both_sides(P, label, thick=0.004, out=(0, 0, 1)):
    """Cloth seen from before and behind: two sheets a thread apart, cut into its stuffs."""
    P = np.asarray(P, dtype=np.float64)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    n = n if (n * np.array(out)).sum() > 0 else -n
    one, two = stuffs(quads(P + n * thick / 2, out=out), label), stuffs(quads(P - n * thick / 2, out=-np.array(out)), label)
    return {k: square.skins([one[k], two[k]]) for k in one}


def set_down(m, parts, mats, M, layer='shell'):
    """parts {label: shape} laid at each matrix in the stuff mats[label] names."""
    for key, g in parts.items():
        lay(m, mats[key], g, M if isinstance(M, list) else [M], layer)


def shaded(m, x, z, a, b, yaw=0.0):
    kit.footed(m, [(x, z, a, b, yaw)])


@cache
def stick():
    return geo(tube([(0, 0, 0), (0, 1, 0)], 1.0, 8))


def rods(m, mat, ends, layer='shell'):
    """Round bars, each (a, b, radius)."""
    lay(m, mat, stick(), [square.span(a, b, r) for a, b, r in ends], layer)


@cache
def beam():
    """A metre of sawn timber along +x, 1 by 1 across, its arrises off."""
    return geo(block(0, 1, -0.5, 0.5, -0.5, 0.5, bevel=0))


@cache
def plank(k=0):
    """A board a metre long along +x and a metre broad, 1 thick, its ends sawn askew and its long edges worn: laid at its true size."""
    r = tkit.rng(('plank', k))
    n = 7
    rings = []
    for i in range(n):
        u = i / (n - 1)
        a, b = -0.5 + 0.035 * r.random(), 0.5 - 0.035 * r.random()
        e = 0.012 * (r.random() - 0.5)
        rings.append([(u + e * s, y, z) for y, z, s in ((0, a + 0.02, 0), (0.75, a, 0), (1.0, a + 0.03, 0), (1.0, 0.0, 1), (1.0, b - 0.03, 0), (0.75, b, 0), (0, b - 0.02, 0))])
    return geo(loft(rings))


def boards(m, mat, M, long, wide, count, thick=0.03, seed=0, layer='shell', gap=0.008):
    """A floor of boards along +x, count of them across +z, from M."""
    r = tkit.rng(('boards', seed))
    w = wide / count
    for k in range(3):
        some = [M @ shift(-0.02 * r.random(), 0.003 * r.random(), (i + 0.5) * w) @ rot('x', 0.8 * (r.random() - 0.5)) @ size(long + 0.03 * r.random(), thick, w - gap) for i in range(k, count, 3)]
        if some:
            lay(m, mat if isinstance(mat, str) else mat[k % len(mat)], plank(k), some, layer)


def wicker(m, M, r, h, handle=False, mat='stone-wicker'):
    square.basket(m, M, r, h, handle=handle, rounds=max(5, round(h / 0.032)), mat=mat)


@cache
def nail():
    return geo(lathe([(1, 0), (0.7, 0.55), (0, 0.8)], 8))


# -- the smithy's back

@cache
def split_log(k):
    """A round split by the axe, half a metre long along +x: (its bark, its pale cleft faces and cut ends). k 0 a half, 1 a quarter, 2 a thin whole one."""
    r = tkit.rng(('split', k))
    span = ((-1.62, 1.55), (-0.86, 0.80), (0, TAU))[k]
    q = (0.098, 0.118, 0.066)[k]
    n, L = (9, 7, 13)[k], 0.25
    arc = [span[0] + (span[1] - span[0]) * i / (n - 1) for i in range(n)][:n - (k == 2)]
    bump = [1 + 0.10 * (r.random() - 0.5) for _ in arc]
    sag = 0.0 if k == 2 else q * (0.42 if k == 0 else 0.62)
    ring = lambda x, e: [(x + 0.012 * e * math.sin(3 * a + k), q * f * math.cos(a) - sag, q * f * math.sin(a)) for a, f in zip(arc, bump)]      # noqa: E731
    rows = [ring(-L, 1), ring(-0.04, 0), ring(L, 1)]
    bark = square.soft(quads(np.array(rows), closed=k == 2, out=None if k == 2 else (0, 1, 0)))
    heart = [(-L, -sag * 1.04 - 0.004, 0.0), (L, -sag * 1.04 + 0.004, 0.0)]
    P, F = [], []
    for s, row in ((0, rows[0]), (1, rows[-1])):                         # an end, a fan from its pith
        at = len(P)
        P += [heart[s]] + row
        m_ = len(row)
        for i in range(m_ if k == 2 else m_ - 1):
            t = (at, at + 1 + i, at + 1 + (i + 1) % m_)
            F += t if s else t[::-1]
    if k != 2:                                                           # the faces the wedge left, from the pith out to the bark
        for e in (0, -1):
            at = len(P)
            P += [heart[0], heart[1], rows[2][e], rows[1][e], rows[0][e]]
            t = [(at, at + 1, at + 2), (at, at + 2, at + 3), (at, at + 3, at + 4)]
            F += [i for f in t for i in (f if e == 0 else f[::-1])]
    g = tkit.Geo(np.array(P, dtype=np.float64), np.array(F, dtype=np.int64), np.full(len(F) // 3, 3, dtype=np.int64))
    c = np.array([0, -sag * 0.3, 0])
    A = g.V[g.L.reshape(-1, 3)]
    N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    T = g.L.reshape(-1, 3).copy()
    wrong = (N * (A.mean(axis=1) - c)).sum(axis=1) < 0
    T[wrong] = T[wrong][:, ::-1]
    return bark, tkit.Geo(g.V, T.ravel(), g.C)


@cache
def shake(k):
    """A cleft oak shingle, 0.2 by 0.62."""
    r = tkit.rng(('shake', k))
    a, b = 0.092 + 0.01 * r.random(), 0.088 + 0.014 * r.random()
    return geo(prism([(-a, 0), (a, 0), (b, 0.60 + 0.03 * r.random()), (0.02, 0.62 + 0.03 * r.random()), (-b, 0.60 + 0.03 * r.random())], 0, 0.014, 'y', 0))


def woodpile(m, z0=38.2, z1=42.8):
    """Split logs in a lean-to against the wall: posts on stones, a roof of oak shakes, what was taken gone from one end."""
    r = tkit.rng('woodpile')
    at = {0: [], 1: [], 2: []}
    span = {k: np.concatenate([g.V for g in split_log(k)]) for k in at}
    tops = np.full(int((z1 - z0) * 100) + 40, 0.10)                     # how high the pile is so far, a centimetre of its length each: every log comes to rest on what lies under it
    for row in range(9):
        z = z0 + 0.12 + 0.05 * (row % 2)
        end = z1 - 0.24 - (0.0 if row < 4 else 0.42 * (row - 3) if row < 8 else 1.9)
        under = tops.copy()
        while z < end:
            k = r.choice((0, 0, 1, 1, 1, 2))
            up = r.choice((0, 0, 180, 90, -90)) if k == 1 else r.choice((0, 180)) if k == 0 else 360 * r.random()
            M = place(0, 0, 0, 5 * (r.random() - 0.5) + 180 * (r.random() < 0.5)) @ rot('x', up + 14 * (r.random() - 0.5)) @ size(1.0 + 0.10 * r.random(), 1, 1)
            W = span[k] @ np.array(M)[:3, :3].T
            lo, hi = W.min(axis=0), W.max(axis=0)
            cells = slice(int((z - z0) * 100), int((z - z0 + hi[2] - lo[2]) * 100) + 1)
            y = under[cells.start + 3:cells.stop - 3].max() - lo[1] - 0.008
            at[k].append(shift(FACE + 0.36 + 0.05 * (r.random() - 0.5), y, z - lo[2]) @ M)
            tops[cells] = np.where(tops[cells] > under[cells], np.maximum(tops[cells], y + hi[1]), y + hi[1])
            z += (hi[2] - lo[2]) * 0.98
    more = {k: [shift(0.52, 0, 0) @ M for M in v] for k, v in at.items()}
    for k in at:                                                        # two deep, the front one moved out from the wall whichever way round a log lies; the front one is what is seen
        bark, wood = split_log(k)
        some = [M for M in more[k]] + [M for M in at[k] if M[1, 3] > 1.1 or M[2, 3] > z1 - 2.1]
        cut = len(some) // 3
        lay(m, 'stone-bark', bark, some)
        lay(m, 'stone-bread', wood, some[:cut])
        lay(m, 'stone-wood-worn', wood, some[cut:])
    rods(m, 'stone-timber-dark', [((FACE + d, 0.055, z0 + 0.1), (FACE + d, 0.055, z1 - 0.08), 0.045) for d in (0.24, 0.66, 1.0)])
    posts = [z0 + 0.02, (z0 + z1) / 2, z1 - 0.02]
    top, back = 1.62, 1.98
    lay(m, 'stone-travertine', square.made('pad', block, -0.11, 0.11, -0.05, 0.10, -0.11, 0.11, 0.02), [place(FACE + 1.17, 0, z, 9 * k) for k, z in enumerate(posts)])
    m.add('stone-timber', [geo(b) for z in posts for b in (market.sawn((FACE + 1.17, 0.08, z), (FACE + 1.17, top, z), 0.10, 0.10, 0.014, 0.8, 0.4, z), market.sawn((FACE + 0.02, back, z), (FACE + 1.40, top - 0.045, z), 0.07, 0.09, 0.010))])
    m.add('stone-timber', [geo(market.sawn((FACE + d, h, z0 - 0.16), (FACE + d, h, z1 + 0.16), 0.08, 0.07, 0.010)) for d, h in ((0.08, back + 0.05), (0.66, (top + back) / 2 + 0.03), (1.32, top + 0.035))])
    m.add('stone-timber', [geo(market.sawn((FACE + 1.17, 1.16, z + s * 0.02), (FACE + 1.17, top - 0.02, z + s * 0.42), 0.06, 0.05, 0.008)) for z, s in ((posts[0], 1), (posts[1], -1), (posts[1], 1), (posts[2], -1))])
    slope = math.degrees(math.atan2(back - top + 0.03, 1.30))
    sets = {}
    for row in range(5):
        n = 24
        for i in range(n):
            if (row, i) in ((2, 17), (3, 6)):                           # one has slid, one is gone
                continue
            z = z0 - 0.16 + (z1 - z0 + 0.32) * (i + 0.5 * (row % 2) + 0.25) / n
            M = place(FACE + 0.0, back + 0.115, z, 90) @ rot('x', slope) @ shift(0, 0.018 * (row < 4) + 0.012 * r.random(), 0.285 * row - 0.03 * r.random()) @ rot('y', 3 * (r.random() - 0.5)) @ size(1.02, 1, 1)
            sets.setdefault((i * 7 + row * 3) % 3, []).append(M)
    for k, mat in enumerate(('stone-wood-grey', 'stone-wood-worn', 'stone-timber')):
        lay(m, mat, shake(k % 2), sets[k])
    shaded(m, FACE + 0.66, (z0 + z1) / 2, 0.62, 2.36)


@cache
def axe():
    """(haft, head): stood on its edge at 0, the haft up along +y and back."""
    haft = tube([(0, 0.06, 0.02), (0.0, 0.30, -0.02), (0.0, 0.56, -0.01), (0, 0.72, -0.05)], [0.016, 0.0145, 0.016, 0.021], 9)
    head = loft([[(-w, y - h, z), (w, y - h, z), (w, y + h, z), (-w, y + h, z)] for w, y, h, z in ((0.020, 0.075, 0.032, -0.030), (0.022, 0.075, 0.034, 0.030), (0.012, 0.070, 0.045, 0.080), (0.0025, 0.062, 0.075, 0.135))])
    return geo(haft), geo(head)


def block_and_axe(m, x, z):
    """The chopping block with the axe left in it, chips, and the last one split."""
    n = 26
    stump = np.array([[((0.235 + f + 0.012 * math.sin(5 * a) + 0.010 * math.sin(11 * a + 1)) * math.sin(a), y, (0.235 + f + 0.012 * math.sin(5 * a) + 0.010 * math.sin(11 * a + 1)) * math.cos(a)) for a in np.linspace(0, TAU, n, endpoint=False)] for f, y in ((0.045, -0.03), (0.018, 0.08), (0.0, 0.40))])
    lay(m, 'stone-bark', square.made('stump-bark', lambda: square.soft(quads(stump, True))), [shift(x, 0, z)])
    rim = stump[-1] * [1, 1, 1]
    dish = np.array([rim, rim * [0.95, 1, 0.95] + [0, 0.008, 0], rim * [0.55, 1, 0.55] + [0, 0.002, 0], rim * [0.02, 1, 0.02] + [0, -0.004, 0]])
    lay(m, 'stone-bread', square.made('stump-top', lambda: square.soft(quads(dish, True, (0, 1, 0)))), [shift(x, 0, z)])
    m.add('stone-timber', [geo(tube([(x + 0.10 * math.sin(a) + d, 0.4035, z + 0.19 * math.cos(a)), (x - 0.12 * math.sin(a) + d, 0.4035, z - 0.16 * math.cos(a))], 0.0026, 3)) for a, d in ((0.5, 0.03), (1.4, -0.04), (2.4, 0.0))])
    haft, head = axe()
    A = place(x + 0.02, 0.385, z - 0.02, 118) @ rot('x', 152) @ shift(0, -0.06, -0.12)
    A = place(x + 0.02, 0.372, z, 118) @ rot('x', 64) @ shift(0, -0.062, -0.130) @ size(1.05)
    lay(m, 'stone-wood-worn', haft, [A])
    lay(m, 'stone-iron', head, [A])
    r = tkit.rng('chips')
    chip = square.made('chip', lambda: geo(prism([(-0.5, -0.12), (0.2, -0.18), (0.5, 0.05), (0.1, 0.16), (-0.42, 0.10)], 0, 0.07, 'y', 0)))
    spots = [(x + 0.75 * r.gauss(0, 0.5), z + 0.75 * r.gauss(0, 0.5)) for _ in range(24)]
    chips = [place(a, -0.018 + 0.01 * r.random(), b, 360 * r.random()) @ rot('x', 16 * (r.random() - 0.5)) @ size(0.05 + 0.07 * r.random()) for a, b in spots if math.hypot(a - x, b - z) > 0.25 and a > FACE + 0.1]
    lay(m, 'stone-bread', chip, chips[::2])
    lay(m, 'stone-wood-worn', chip, chips[1::2])
    for k, (a, b, yaw) in enumerate(((x + 0.46, z + 0.16, 40), (x + 0.36, z - 0.40, 110), (x - 0.02, z + 0.50, -14))):
        bark, wood = split_log(k % 2)
        M = [place(a, 0.03, b, yaw) @ rot('x', (180, 90, 20)[k])]
        lay(m, 'stone-bark', bark, M)
        lay(m, 'stone-bread', wood, M)
    shaded(m, x, z, 0.24, 0.24)


@cache
def heap_skin(seed=0):
    """A heap a metre across and 1 high: lumps all over, a skirt that runs out on the ground."""
    n = 30
    rows = []
    for q, h in ((1.0, 0.0), (0.93, 0.035), (0.80, 0.17), (0.62, 0.42), (0.42, 0.70), (0.22, 0.90), (0.02, 1.0)):
        rows.append([((q + 0.07 * math.sin(3 * a + seed) * q + 0.035 * math.sin(8 * a + 2 * h * 5)) * math.sin(a), h + 0.035 * math.sin(5 * a + 9 * q) * (0 < h < 1), (q + 0.07 * math.sin(3 * a + seed) * q + 0.035 * math.sin(8 * a + 2 * h * 5)) * math.cos(a)) for a in np.linspace(0, TAU, n, endpoint=False)])
    return square.soft(quads(np.array(rows), True, (0, 1, 0)))


def shovel(m, M, long=1.15):
    """A shovel standing on its blade at M, its handle up +y: an ash shaft with a cross grip, an iron blade, dished."""
    rods(m, 'stone-wood-worn', [((M @ np.array([0, 0.26, 0, 1]))[:3], (M @ np.array([0, long, 0, 1]))[:3], 0.0165), ((M @ np.array([-0.07, long, 0, 1]))[:3], (M @ np.array([0.07, long, 0, 1]))[:3], 0.0155)])
    n = 7
    P = np.array([[(w * (2 * j / (n - 1) - 1), y, 0.030 * (2 * j / (n - 1) - 1) ** 2 * f) for j in range(n)] for y, w, f in ((0.0, 0.060, 0.4), (0.035, 0.105, 0.8), (0.16, 0.115, 1.0), (0.255, 0.108, 1.2), (0.275, 0.030, 2.0))])
    lay(m, 'stone-iron', square.made('blade', lambda: both_sides(P, ['a'] * 24, 0.006)['a']), [M])
    lay(m, 'stone-iron', square.made('socket', lambda: geo(tube([(0, 0.24, 0.004), (0, 0.42, 0)], [0.028, 0.020], 10))), [M])


def rake(m, M, long=1.5):
    """A rake standing on its handle's end, its head up."""
    A = lambda p: (M @ np.array([*p, 1]))[:3]      # noqa: E731
    rods(m, 'stone-wood-worn', [(A((0, 0, 0)), A((0, long, 0)), 0.0155)])
    m.add('stone-iron', geo(join(block(-0.19, 0.19, long - 0.015, long + 0.015, -0.010, 0.012, bevel=0.003), *[tube([(x, long, 0.0), (x, long - 0.005, 0.05), (x, long - 0.02, 0.095)], [0.0075, 0.006, 0.003], 5) for x in np.linspace(-0.175, 0.175, 8)])).xf(M))


def charcoal(m, x, z):
    """Charcoal in a heap: a black drift with sticks of it all over, the shovel stuck in, a basket half filled, the rake on the wall."""
    r = tkit.rng('charcoal')
    lay(m, 'stone-dark', heap_skin(1), [place(x, -0.03, z, 20) @ size(0.74, 0.54, 0.98)])
    names = ('coal-a', 'coal-b', 'coal-c')
    sets = {k: [] for k in names}
    for i in range(150):
        a, d = r.random() * TAU, math.sqrt(r.random()) ** 0.9
        h = 0.56 * float(np.interp(d, [0.02, 0.22, 0.42, 0.62, 0.80, 0.93, 1.0, 1.3], [1.0, 0.90, 0.70, 0.42, 0.17, 0.035, 0, 0])) - 0.03
        d *= 1.0 if i % 9 else 1.28
        q = (0.75 + 0.95 * r.random() ** 2) * (0.6 if d > 1 else 1.0)
        X, _, Z, _ = place(x, 0, z, 20) @ np.array([0.74 * d * math.sin(a), 0, 0.98 * d * math.cos(a), 1.0])
        if X > FACE + 0.06:
            sets[names[i % 3]].append(place(X, h + 0.006, Z, 360 * r.random()) @ rot('x', 40 * (r.random() - 0.5)) @ rot('z', 40 * (r.random() - 0.5)) @ size(q * 0.075))
    for k in names:
        lay(m, 'stone-soot' if k == 'coal-a' else 'stone-dark', trades.piece(k), sets[k])
    shovel(m, place(x + 0.30, 0.10, z - 0.42, 62) @ rot('x', 24) @ rot('z', 5), 1.12)
    rake(m, place(FACE + 0.42, -0.02, z - 0.86, 90) @ rot('x', -11.5), 1.62)
    B = place(x - 0.30, -0.02, z + 1.18, 30)
    wicker(m, B, 0.21, 0.26, True)
    lay(m, 'stone-soot', trades.piece('coal-b'), [B @ place(0.10 * math.sin(2.4 * k) * math.sqrt(k / 9), 0.175 + 0.02 * r.random(), 0.10 * math.cos(2.4 * k) * math.sqrt(k / 9), 90 * k) @ size(0.055) for k in range(16)])
    kit.footed(m, [(x, z, 0.70, 0.92, 0)])


@cache
def horseshoe():
    n = 13
    rows = [[((0.054 + a) * math.sin(t), z, -(0.060 + a) * math.cos(t) * 1.12) for a, z in ((-0.012, 0), (0.012, 0), (0.012, 0.009), (-0.012, 0.009))] for t in np.linspace(-2.5, 2.5, n)]
    return geo(loft(rows))


@cache
def wheel(spokes=8, out=0.33, wide=0.058):
    """A wheel on its side, its axle along +y: (rim and nave, one spoke, tyre)."""
    rim = lathe([(out - 0.055, -wide / 2), (out, -wide / 2), (out, wide / 2), (out - 0.055, wide / 2), (out - 0.055, -wide / 2)], 32)
    nave = lathe([(0, -0.075), (0.036, -0.075), (0.050, -0.045), (0.062, 0.0), (0.050, 0.045), (0.036, 0.075), (0, 0.075)], 18)
    spoke = tube([(0, 0, 0.04), (0, 0, out * 0.5), (0, 0, out - 0.04)], [0.020, 0.014, 0.016], 8)
    tyre = lathe([(out - 0.002, -wide / 2 - 0.002), (out + 0.009, -wide / 2 - 0.002), (out + 0.009, wide / 2 + 0.002), (out - 0.002, wide / 2 + 0.002), (out - 0.002, -wide / 2 - 0.002)], 32)
    band = [lathe([(0.044, y - 0.007), (0.052, y - 0.007), (0.052, y + 0.007), (0.044, y + 0.007), (0.044, y - 0.007)], 18) for y in (-0.052, 0.052)]
    return geo(join(rim, nave)), geo(spoke), geo(join(tyre, *band))


def wheel_at(m, M, spokes=8, wood='stone-wood-grey', lost=(), out=0.33, wide=0.058):
    rim, spoke, tyre = wheel(8, 0.50, 0.075)                              # one wheel, at every size
    M = M @ size(out / 0.50, wide / 0.075, out / 0.50)
    lay(m, wood, rim, [M])
    lay(m, wood, spoke, [M @ rot('y', 360 * k / spokes) for k in range(spokes) if k not in lost])
    lay(m, 'stone-iron', tyre, [M])


def crate_at(m, M, w=0.78, h=0.44, d=0.56, mat='stone-wood-worn'):
    """A crate of sawn slats with corner posts, a slat sprung, nails at its joints."""
    r = tkit.rng(('crate', round(float(M[2][3]), 1), round(float(M[1][3]), 1)))
    out, nails = [], []
    for s in (-1, 1):
        for k in range(3):
            y = 0.05 + (h - 0.13) * k / 2
            hi = 0.095
            out.append(M @ shift(-w / 2, y, s * d / 2) @ rot('z', 1.6 * (r.random() - 0.5)) @ rot('x', 90) @ size(w, 0.016, hi))
            out.append(M @ shift(s * w / 2, y, -d / 2 + 0.01) @ rot('y', -90) @ rot('x', 90) @ size(d - 0.02, 0.016, hi))
            nails += [M @ shift(sx * (w / 2 - 0.03), y, s * (d / 2 + (0.0 if s < 0 else 0.0))) @ rot('x', 90 * s) @ size(0.007) for sx in (-1, 1)]
    out += [M @ shift(-w / 2 + 0.01, 0.02, -d / 2 + d * (k + 0.5) / 5) @ size(w - 0.02, 0.016, d / 5 - 0.012) for k in range(5)]
    lay(m, mat, plank(1), out[::2])
    lay(m, mat, plank(2), out[1::2])
    lay(m, 'stone-timber', beam(), [M @ shift(sx * (w / 2 - 0.03), 0, sz * (d / 2 - 0.03)) @ rot('z', 90) @ size(h + 0.02, 0.040, 0.040) for sx in (-1, 1) for sz in (-1, 1)])
    lay(m, 'stone-iron', nail(), nails)


def scrap(m, x, z):
    """What waits for the fire: horseshoes, hoops, bars, a chain in a bin, a wheel with two spokes gone against the wall."""
    B = place(x + 0.02, -0.02, z, 86)
    crate_at(m, B, 0.80, 0.42, 0.56)
    r = tkit.rng('scrap')
    lay(m, 'stone-iron', horseshoe(), [B @ shift(0.24 * (r.random() - 0.5) - 0.18, 0.20 + 0.035 * k, 0.26 * (r.random() - 0.5)) @ rot('y', 360 * r.random()) @ rot('x', 50 * (r.random() - 0.5)) for k in range(9)] + [B @ shift(*p) @ rot('y', a) @ rot('x', b) for p, a, b in (((0.12, 0.0, 0.50), 30, 0), ((-0.30, 0.0, 0.42), 150, 0), ((0.30, 0.43, 0.27), 20, 72))])
    hoop = square.made('barrel-hoop', lathe, [(0.994, -0.10), (1.008, -0.10), (1.008, 0.10), (0.994, 0.10), (0.994, -0.10)], 32)
    lay(m, 'stone-iron', hoop, [B @ shift(0.20, 0.36, 0.02) @ rot('x', 58) @ rot('z', 12) @ size(0.26, 0.26, 0.24), B @ shift(0.24, 0.40, -0.04) @ rot('x', 68) @ rot('z', -20) @ size(0.215, 0.25, 0.23), B @ shift(-0.52, 0.31, -0.20) @ rot('z', 76) @ size(0.31, 0.27, 0.31)])
    rods(m, 'stone-iron', [((B @ np.array([*a, 1]))[:3], (B @ np.array([*b, 1]))[:3], q) for a, b, q in (((-0.30, 0.10, -0.1), (-0.10, 0.78, -0.22), 0.011), ((0.05, 0.10, 0.15), (0.20, 0.70, -0.24), 0.009), ((0.10, 0.12, 0.0), (-0.16, 0.86, -0.20), 0.013), ((-0.33, 0.30, 0.18), (0.42, 0.50, 0.10), 0.010), ((-0.2, 0.36, -0.1), (0.5, 0.44, -0.2), 0.012))])
    ring = square.made('link', lambda: geo(market.torus(1.0, 0.26, 12, 5)))
    path = sculpt.curve([(0.30, 0.45, 0.22), (0.33, 0.30, 0.335), (0.31, 0.08, 0.36), (0.36, 0.012, 0.48), (0.16, 0.012, 0.62)], 5)
    lay(m, 'stone-iron', ring, [B @ shift(*p) @ rot('y', 50 * k) @ rot('x', 90 * (k % 2)) @ size(0.022, 0.022, 0.030) for k, p in enumerate(path)])
    W = place(FACE + 0.30, 0.31, z + 1.02, 90) @ rot('x', 73) @ rot('y', 25)
    wheel_at(m, W, 8, 'stone-wood-grey', (2, 3))
    lay(m, 'stone-wood-grey', wheel()[1], [place(FACE + 0.62, 0.0, z + 0.86, 24)])
    kit.footed(m, [(x, z, 0.30, 0.42, 0), (FACE + 0.22, z + 1.02, 0.10, 0.30, 0)])


# -- the bakery's back

@cache
def linen(kind, seed=0):
    """What hangs on a line at y = 0, seen from both sides, {label: Skin}: 'sheet' with a border woven in, doubled over the line; 'tunic' with short
    sleeves, stripes and a neck, pinned by its hem's corners as washing is; 'towel' with a fringe of two stripes; 'cloth' small and square."""
    r = tkit.rng(('linen', kind, seed))
    p = [6 * r.random() for _ in range(4)]
    wide, fall = {'sheet': (1.30, 1.36), 'tunic': (0.62, 0.98), 'towel': (0.46, 0.92), 'cloth': (0.60, 0.58)}[kind]
    nu, nv = {'sheet': (26, 11), 'tunic': (18, 10), 'towel': (13, 9), 'cloth': (13, 7)}[kind]
    pins = {'sheet': 4, 'tunic': 3, 'towel': 2, 'cloth': 2}[kind]
    P, label = [], []
    vs = [0.0, 0.05, *np.linspace(0.05, 0.90, nv - 2)[1:], 0.955, 1.0]
    for v in vs:
        row = []
        for i in range(nu + 1):
            u = i / nu
            scallop = 0.045 * abs(math.sin(math.pi * pins * u)) ** 1.5 * (1 - v) ** 3                       # it sags between its pegs
            fold = (0.018 + 0.050 * v ** 0.7) * math.sin(TAU * (pins * 0.93) * u + p[0] + 1.1 * v) + 0.016 * math.sin(TAU * pins * 2.1 * u + p[1] - 2 * v) * (0.4 + v)
            gather = 1 - 0.10 * v - 0.03 * math.sin(3 * v + p[2])
            x = (u - 0.5) * wide * gather
            half = 1.0
            if kind == 'tunic':                                          # hung upside down: hem at the top, the shoulders at the foot, sleeves out
                half = 1.0 + (0.62 if 0.66 < v < 0.93 else 0.30 if v >= 0.93 else 0.0) * abs(2 * u - 1) ** 6
            drop = 0.030 * math.sin(2.3 * TAU * u + p[3]) * v
            row.append((x * half, -fall * v - scallop - drop * 0.6, fold + 0.10 * v ** 2))
        P.append(row)
    edge = lambda i, j: 'trim' if kind == 'sheet' and vs[i] >= 0.90 and i < len(vs) - 2 or kind == 'towel' and i in (1, len(vs) - 3) or kind == 'tunic' and (j in (nu // 2 - 4, nu // 2 + 3) or i == 0) or kind == 'cloth' and (j in (1, nu - 2) or i in (len(vs) - 3,)) else 'cloth'      # noqa: E731
    label = [edge(i, j) for i in range(len(vs) - 1) for j in range(nu)]
    return both_sides(np.array(P), label, 0.006)


@cache
def sack(k):
    """A flour sack of coarse linen, 0.7 high: k 0 tied, its neck a ruff; 1 fallen in on itself; 2 open, its lip rolled down. 28 sides, seams at its corners."""
    prof = {0: [(0.24, 0.0), (0.292, 0.035), (0.318, 0.12), (0.312, 0.27), (0.268, 0.42), (0.180, 0.515), (0.088, 0.560), (0.062, 0.585), (0.070, 0.610), (0.118, 0.660), (0.138, 0.690), (0.09, 0.678), (0.01, 0.62)],
            1: [(0.25, 0.0), (0.315, 0.035), (0.345, 0.11), (0.330, 0.23), (0.290, 0.33), (0.205, 0.395), (0.105, 0.425), (0.066, 0.445), (0.074, 0.470), (0.124, 0.505), (0.150, 0.520), (0.10, 0.52), (0.01, 0.47)],
            2: [(0.24, 0.0), (0.290, 0.035), (0.312, 0.12), (0.306, 0.27), (0.282, 0.38), (0.285, 0.43), (0.318, 0.40), (0.334, 0.425), (0.322, 0.475), (0.284, 0.495), (0.252, 0.480), (0.240, 0.43)]}[k]
    n, r = 28, tkit.rng(('sack', k))
    p = [6 * r.random() for _ in range(3)]
    rows = []
    for i, (q, y) in enumerate(prof):
        neck = k < 2 and 5 <= i <= 11
        row = []
        for j in range(n):
            a = TAU * j / n
            f = 1 + 0.035 * math.sin(3 * a + p[0] + 4 * y) + 0.025 * math.sin(5 * a + p[1] - 6 * y) + (0.10 * math.sin(7 * a + p[2]) if neck else 0.0) + 0.035 * abs(math.sin(a)) ** 14
            sunk = (0.5 + 0.5 * math.cos(a - 4.34)) * (y / 0.48) if k == 2 else 0.0      # the open one has settled to one side, and bulges there under its own meal
            f += 0.24 * sunk * (1.45 - y / 0.42) if i > 1 else 0.0
            row.append((q * f * math.sin(a) * (1.10 if not neck else 1), y * (1.08 if k == 2 else 1) - 0.175 * sunk + 0.012 * math.sin(2 * a + p[1]) * (i > 1) + (0.018 * math.sin(7 * a) if k < 2 and i >= 9 else 0), q * f * math.cos(a) * (0.92 if not neck else 1)))
        rows.append(row)
    return square.soft(quads(np.array(rows), True))


def sacks(m, x, z):
    """Three sacks of flour, one open with its scoop, flour spilt and trodden."""
    spots = [(FACE + 0.42, 0, z - 0.36, 20, 0, 0.98, 0), (FACE + 0.48, 0, z + 0.30, 130, 1, 1.0, 0), (FACE + 0.98, 0, z - 0.02, 250, 2, 0.92, 0)]
    for a, y, b, yaw, k, q, tip in spots:
        M = place(a, y - 0.03, b, yaw, q)
        lay(m, 'stone-rope', kit.fine(sack(k and 2)), [M])
        if k == 0:
            lay(m, 'stone-rope', square.made('plait', square.plaited), [M @ shift(0, 0.584 + 0.012 * j, 0) @ size(0.074, 0.16, 0.074) for j in (0, 1)])
            m.add('stone-rope', geo(tube([(0.07, 0.584, 0.02), (0.12, 0.55, 0.05), (0.155, 0.47, 0.07)], 0.0045, 5)).xf(M))
        lay(m, 'stone-paint-red' if k != 1 else 'stone-paint-blue', square.made('sack-mark', lambda: geo(join(*[turn(move(lathe([(0.052, 0), (0.060, 0), (0.060, 0.003), (0.052, 0.003), (0.052, 0)], 20), 0, 0, 0), 'x', 90), tkit.block(-0.03, 0.03, -0.004, 0.004, 0, 0.003, bevel=0), tkit.block(-0.004, 0.004, -0.03, 0.03, 0, 0.003, bevel=0)]))), [M @ rot('y', (100, -10, 200)[k]) @ shift(0, 0.21, (0.302, 0.325, 0.296)[k]) @ rot('x', (0, 6, 2)[k])]) if k == 1 else None
    M = place(FACE + 0.98, -0.03, z - 0.02, 250, 0.92)
    sunk = shift(0, 0.360, 0) @ rot('y', math.degrees(4.34)) @ shift(0, 0, 0.022) @ rot('x', 15.0) @ size(0.335, 0.085, 0.310)      # the meal lies as its sack does, up to the cloth all round
    lay(m, 'stone-petal-white', heap_skin(2), [M @ sunk])
    lay(m, 'stone-cloth-ochre', heap_skin(2), [place(FACE + 0.48, -0.03, z + 0.30, 130, 1.0) @ sunk])
    m.add('stone-wood-worn', geo(join(tube([(0.0, 0, 0), (0.17, 0.02, 0)], [0.013, 0.011], 8), lathe([(0, 0), (0.042, 0.004), (0.052, 0.045), (0.048, 0.045), (0.036, 0.010), (0, 0.008)], 16))).xf(M @ shift(0.02, 0.440, 0.02) @ rot('y', 30) @ rot('z', 24)))
    kit.footed(m, [(FACE + 0.60, z, 0.46, 0.56, 0)])


@cache
def faggot(k):
    """A bundle of brushwood a metre and a quarter long along +x: crooked rods, thin ends out. One shape, as a bundle is laid whole."""
    r = tkit.rng(('faggot', k))
    out = []
    for i in range(13):
        a, d = 2.4 * i, 0.046 * math.sqrt(i)
        y, z, t = d * math.sin(a), d * math.cos(a), 0.62 + 0.10 * (r.random() - 0.5)
        b = [0.020 * (r.random() - 0.5) for _ in range(4)]
        s = r.choice((-1, 1))
        q = 0.014 + 0.008 * r.random()
        out.append(tube([(-t * s, y * 1.18 + b[0], z * 1.18 + b[1]), (0.05 * s, y, z + b[3]), (t * s * 1.04, y * 1.35 + b[1], z * 1.35 + b[2])], [q, q * 0.9, q * 0.35], 4))
    return geo(join(*out))


def faggots(m, z):
    r = tkit.rng('faggots')
    band = square.made('withe', lambda: geo(turn(join(*[lathe([(0.160, o - 0.012), (0.180, o), (0.160, o + 0.012)], 14) for o in (0.0,)]), 'z', 90)))
    at = [[], []]
    for k, (y, d) in enumerate(((0.14, -0.38), (0.14, -0.01), (0.14, 0.37), (0.43, -0.19), (0.43, 0.18), (0.71, 0.0))):
        F = place(FACE + 0.72 + 0.05 * (r.random() - 0.5), y, z + d, 7 * (r.random() - 0.5) + 180 * (k % 2)) @ rot('x', 90 * k)
        at[k % 2].append(F)
    at[0].append(place(FACE + 0.30, 0.56, z + 0.92, 0) @ rot('y', 0) @ rot('z', 78))      # one stood up against the wall
    for k in (0, 1):
        lay(m, 'stone-bark' if k else 'stone-timber', faggot(0), at[k])
    lay(m, 'stone-straw', band, [F @ shift(s * 0.30, 0, 0) for F in at[0] + at[1] for s in (-1, 1)])
    r = tkit.rng('twigs')
    rods(m, 'stone-bark', [((a, -0.02, b), (a + 0.35 * math.sin(c), -0.015, b + 0.35 * math.cos(c)), 0.006) for a, b, c in ((FACE + 1.5, z + 0.3, 0.7), (FACE + 1.42, z - 0.5, 2.0), (FACE + 1.62, z - 0.1, 1.2), (FACE + 1.5, z + 0.62, 2.8))])
    kit.footed(m, [(FACE + 0.72, z, 0.60, 0.54, 0)])


def market_ring(R, q, up):
    return geo(market.torus(R, q, 18, 5, (0, up, 0)))


def washing(m, z0=67.4, z1=76.2):
    """Two lines of linen between poles let into the ground, pegged, sagging, a prop under one; the basket and the tub they came from."""
    poles = [(x, z) for x in (41.6, 44.2) for z in (z0, z1)]
    pole = square.made('line-pole', lambda: geo(tube([(0, -0.1, 0), (0.012, 1.1, 0.01), (-0.008, 2.3, -0.01), (0, 3.46, 0)], [0.062, 0.056, 0.050, 0.044], 14)))
    lay(m, 'stone-timber', pole, [place(x, 0, z, 77 * k) for k, (x, z) in enumerate(poles)])
    arm = square.made('line-arm', lambda: geo(join(tube([(0, 3.33, -0.36), (0, 3.35, 0), (0, 3.33, 0.36)], [0.022, 0.030, 0.022], 9), tube([(0, 3.05, 0.0), (0, 3.31, 0.24)], 0.016, 7), tube([(0, 3.05, 0.0), (0, 3.31, -0.24)], 0.016, 7), lathe([(0, 3.44), (0.056, 3.44), (0.060, 3.47), (0.030, 3.51), (0, 3.52)], 14))))
    lay(m, 'stone-timber', arm, [place(x, 0, z) for x, z in poles])
    lay(m, 'stone-tufa', square.made('line-stone', lambda: geo(flora.rough(tkit.ball(0.09, (0, 0, 0), 2, (1.2, 0.7, 1)), 0.02, 9, 2))), [place(x + 0.15 * math.sin(2.1 * k + i), -0.01, z + 0.15 * math.cos(2.1 * k + i), 80 * k, 0.8 + 0.12 * k) for i, (x, z) in enumerate(poles) for k in range(3)])
    r = tkit.rng('washing')
    sets, pegs = {}, []
    kinds = ((('sheet', 0), ('tunic', 0), ('towel', 0), ('sheet', 0), ('cloth', 0), ('tunic', 0), ('towel', 0)), (('tunic', 0), ('sheet', 0), ('towel', 0), ('sheet', 0), ('tunic', 0)))
    dye = {'sheet': ('stone-cloth-cream', 'stone-petal-white', 'stone-cloth-cream', 'stone-cloth-blue'), 'tunic': ('stone-cloth-ochre', 'stone-cloth-red', 'stone-cloth-cream', 'stone-cloth-violet'), 'towel': ('stone-petal-white', 'stone-cloth-green', 'stone-cloth-cream'), 'cloth': ('stone-cloth-teal', 'stone-cloth-cream')}
    trim = {'stone-cloth-cream': 'stone-cloth-red', 'stone-petal-white': 'stone-cloth-blue', 'stone-cloth-blue': 'stone-cloth-cream', 'stone-cloth-ochre': 'stone-cloth-red', 'stone-cloth-red': 'stone-cloth-ochre', 'stone-cloth-violet': 'stone-cloth-ochre', 'stone-cloth-green': 'stone-cloth-cream', 'stone-cloth-teal': 'stone-cloth-cream'}
    seen = {}
    for k, x in enumerate((41.6, 44.2)):
        prop = (0.56, 0.0)[k]                                           # a prop holds this line up here
        def high(t, k=k, prop=prop):
            sag = 0.46 * 4 * t * (1 - t)
            return 3.34 - (min(sag, 0.20 + 1.9 * abs(t - prop)) if prop else 0.40 * 4 * t * (1 - t))
        line = [(x, high(t), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 27)]
        m.add('stone-rope', geo(tube(line, 0.0075, 5)))
        widths = [{'sheet': 1.30, 'tunic': 0.62, 'towel': 0.46, 'cloth': 0.60}[a] for a, _ in kinds[k]]
        gap = (z1 - z0 - 0.7 - sum(widths)) / len(widths)
        z = z0 + 0.45
        for (what, s), w in zip(kinds[k], widths):
            mid = z + w / 2
            t = (mid - z0) / (z1 - z0)
            tilt = math.degrees(math.atan2(high(min(1, t + 0.04)) - high(max(0, t - 0.04)), 0.08 * (z1 - z0)))
            n = seen[what] = seen.get(what, -1) + 1
            mat = dye[what][n % len(dye[what])]
            M = place(x, high(t), mid, 90) @ rot('z', -tilt) @ rot('y', 180 * (r.random() < 0.5))
            for label, g in linen(what, s).items():
                sets.setdefault((mat if label == 'cloth' else trim[mat], (what, s, label)), (g, []))[1].append(M)
            pins = {'sheet': 5, 'tunic': 4, 'towel': 3, 'cloth': 3}[what]
            pegs += [M @ shift((j / (pins - 1) - 0.5) * w * 0.96, 0.006, 0) @ rot('z', 8 * (r.random() - 0.5)) @ size(1.5) for j in range(pins)]
            z += w + gap * (0.6 + 0.8 * r.random())
        from polish import fronts
        fronts.lamp_string(m, (x, 3.44, z0), (x, 3.44, z1), 0.34, 13)
        if prop:
            zp = z0 + (z1 - z0) * prop
            m.add('stone-wood-worn', geo(join(tube([(x + 0.62, -0.02, zp + 0.14), (x + 0.3, 1.56, zp + 0.05), (x + 0.02, high(prop) - 0.10, zp)], [0.022, 0.020, 0.017], 9), tube([(x + 0.02, high(prop) - 0.11, zp), (x, high(prop) + 0.05, zp - 0.05)], [0.013, 0.009], 6), tube([(x + 0.02, high(prop) - 0.11, zp), (x, high(prop) + 0.05, zp + 0.05)], [0.013, 0.009], 6))))
    for (mat, _), (g, Ms) in sets.items():
        lay(m, walls.wash(mat), g, Ms, 'day')
    lay(m, 'stone-wood-worn', walls.peg(), pegs, 'day')
    B = place(41.86, -0.02, z1 - 0.32, 20)                              # against the pole: the basket it was carried in, and the tub
    wicker(m, B, 0.25, 0.24, False)
    lay(m, 'stone-cloth-cream', heap_skin(3), [B @ shift(0, 0.17, 0) @ size(0.235, 0.17, 0.235)], 'day')
    lay(m, 'stone-cloth-blue', heap_skin(5), [B @ shift(0.05, 0.20, 0.05) @ rot('x', 20) @ size(0.15, 0.12, 0.17)], 'day')
    kit.footed(m, [(41.86, z1 - 0.32, 0.22, 0.22, 0), (41.30, z1 - 0.10, 0.26, 0.26, 0)])
