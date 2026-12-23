# The town's houses: one generator, house(), that every shop row and street house is an instance of.
#
# A house is its footprint (w across the front, d deep, centred, front toward +z), a ground floor
# that is shell (it never changes), and an upper part that each register builds its own way:
#   day     plastered Roman storeys with shuttered windows, a modillion cornice and a tiled roof
#   night   a jettied timber-framed storey with leaded casements, a steep slate roof, dormers, chimneys
# The front is a list of bays; each bay says what the ground floor has there.
import contextlib
import math

import bpy  # noqa: F401
import numpy as np

import flora
import parts
import tkit
from tkit import block, geo, join, move, place, shift, turn, web

T = 0.5                                                        # ground-floor wall thickness
STREET = ('domus', 'insula-w', 'insula-e', 'house-se')         # the south's houses (districts/south.py): thrift() is for what the site fetches of them
COAT = dict(zip(STREET, ('stone-plaster-rose', 'stone-plaster-ochre', 'stone-plaster', 'stone-plaster-rose')))      # their upper storeys, as boards 09 and 18 have the street: pale on the side that stands in its own shade, rose where the sun is


def courses(proto, mats, most=4):
    """Tiles or slates laid in runs of up to four along their course, where each used to be laid alone: a run is fetched once and each has its own tone in it."""
    import export_site
    P, N, _ = export_site.corners(proto)
    wide = float(np.ptp(P[:, 0]))
    mats = [np.array(M, dtype=float) for M in mats]
    runs, now = [], []
    for M in mats:
        if now:
            a, x = now[-1], now[-1][:3, 0] / np.linalg.norm(now[-1][:3, 0])
            step = M[:3, 3] - a[:3, 3]
            along = float(step @ x)
            same = np.abs(M[:3, 1:3] - a[:3, 1:3]).max() < 1e-6 and 0 < along < 1.6 and np.linalg.norm(step - x * along) < 0.06
            if not same or len(now) == most:
                runs.append(now)
                now = []
        now.append(M)
    runs.append(now)
    sets = {}
    for n, run in enumerate(runs):
        k, sx = len(run), [float(np.linalg.norm(M[:3, 0])) for M in run]
        x = run[0][:3, 0] / sx[0]
        gap = float((run[1][:3, 3] - run[0][:3, 3]) @ x) if k > 1 else 0.0
        alike = max(sx) - min(sx) < 1e-6
        a, b = -sx[0] * wide / 2, float((run[-1][:3, 3] - run[0][:3, 3]) @ x) + sx[-1] * wide / 2
        T = run[0].copy()
        T[:3, 0], T[:3, 3] = x * (1.0 if alike else (b - a)), run[0][:3, 3] + x * (0.0 if alike else (a + b) / 2)
        sets.setdefault((k, round(gap, 2) if alike else 0, round(sx[0], 3) if alike else 0, 0 if alike else tkit.h(('run', n)) % 2, alike), []).append(T)
    out = []
    for (k, gap, sx, kind, alike), Ts in sets.items():
        r = tkit.rng(('run', k, kind, alike))
        share = np.array([1.0 if alike else 0.75 + 0.55 * r.random() for _ in range(k)])
        share = share / share.sum()
        at = np.concatenate([[0], np.cumsum(share)])[:-1] + share / 2 - 0.5
        V, NN, K = [], [], []
        for i in range(k):
            S = np.array([sx if alike else (share[i] - 0.012 / (0.5 * k)) / wide, 1.0, 1.0])
            V.append(P * S + [gap * i if alike else at[i], 0.004 * r.random(), 0.0 if alike else 0.03 * (r.random() - 0.5)])
            NN.append(N / S / np.linalg.norm(N / S, axis=1)[:, None])
            K.append(np.tile([255.0, 255.0, 128 + 8 * round(9 * (r.random() - 0.5)), 255.0], (len(P), 1)))
        V = np.concatenate(V)
        out.append(tkit.scatter(flora.Leafage(V, np.arange(len(V)), np.concatenate(NN), np.concatenate(K)), Ts))
    return out


def outside(name, g, thick, F, front=True):
    """A wall's outer face and its reveals. Its inner face, against the dark that fills the house, is fetched for nothing."""
    if g is None or not parts.SKIN or name not in STREET:
        return g and g.xf(F)
    L, C, i = [], [], 0
    for c in g.C:
        f = g.L[i:i + c]
        i += c
        if g.V[f][:, 2].max() > -thick + 1e-4:
            L.extend(f)
            C.append(c)
    kept = tkit.Geo(g.V, np.array(L), np.array(C))
    return kept.xf(F) if front else tkit.scatter(kept, [F])            # one thing laid once: export_site.py does not cut it small for the shade under eaves nobody stands beneath


def once(m, make, M, o, **more):
    """A window made about its own sill and set down whole, so that a street of them is fetched once each kind. make: parts.window_*."""
    if not parts.SKIN or m.name not in STREET:
        make(m, M, o, **more)
        return
    one = tkit.Model('window')
    make(one, np.eye(4), dict(o, u=0.0, y0=0.0, y1=round(o['y1'] - o['y0'], 4), w=round(o['w'], 4)), **more)
    at = M @ shift(o['u'], o['y0'], 0)
    for (layer, mat), made in one.parts.items():
        for g in made:
            keep(layer, mat, g, at)


LAID = {}                                                      # what a house has of one piece, and where: { (layer, material, piece): (Geo, [4x4]) }


def keep(layer, mat, g, at):
    LAID.setdefault((layer, mat, tkit.h((np.round(g.V, 3) + 0.0).tolist(), 2 ** 31), g.tris), (g, []))[1].append(at)


def lay_kept(m):
    for (layer, mat, *_), (g, mats) in LAID.items():
        m.add(mat, tkit.scatter(g, mats) if len(mats) > 1 else g.xf(mats[0]), layer)
    LAID.clear()


def frame(m, F, length, y0, y1, posts, rails, braces, t=0.2, proud=0.05):
    """parts.timber_frame(), stick by stick: a street's posts are one post."""
    if not parts.SKIN or m.name not in STREET:
        parts.timber_frame(m, F, length, y0, y1, posts, rails, braces)
        return

    def stick(long, wide, out, at):
        keep('night', 'stone-timber', geo(block(0, round(long, 2), -wide / 2, wide / 2, -0.04, out, bevel=0)), F @ at)
    for y, wide in ((y0 + t * 0.6, t * 1.2), (y1 - t / 2, t)):
        stick(length + 0.04, wide, proud + 0.02, shift(-0.02, y, 0))
    for u in posts:
        stick(y1 - y0, t, proud, shift(u, y0, 0) @ tkit.rot('z', 90))
    for y, a, b in rails:
        stick(b - a, t * 0.8, proud - 0.005, shift(a, y, 0))
    for a, ya, b, yb in braces:
        stick(math.hypot(b - a, yb - ya), t * 0.72, proud - 0.012, shift(a, ya, 0) @ tkit.rot('z', math.degrees(math.atan2(yb - ya, b - a))))


def gable(G, half, slope):
    """A gable's timbers, every one from joint to joint: rafters, a tie at half height, a king post and two queens, a strut from each queen's foot."""
    top = half * slope
    for wide, (a, ya), (b, yb) in ((0.20, (-half, 0.0), (0.0, top)), (0.20, (half, 0.0), (0.0, top)), (0.17, (-half / 2, top / 2), (half / 2, top / 2)), (0.18, (0.0, 0.0), (0.0, top - 0.1)),
                                   (0.16, (-half / 2, 0.0), (-half / 2, top / 2)), (0.16, (half / 2, 0.0), (half / 2, top / 2)), (0.14, (-half / 2, 0.1), (0.0, top / 2)), (0.14, (half / 2, 0.1), (0.0, top / 2))):
        long = math.hypot(b - a, yb - ya)
        keep('night', 'stone-timber', geo(block(0, round(long, 2), -wide / 2, wide / 2, -0.04, 0.03 + 0.1 * wide, bevel=0)), G @ shift(a, ya, 0) @ tkit.rot('z', math.degrees(math.atan2(yb - ya, b - a))))


def shutters(m, F, o, seed):
    """parts.window_roman()'s two leaves, flat on the wall, ajar or shut: one leaf, hung as often as the street has windows."""
    r, w, h = tkit.rng(('shut', seed)), o['w'], o['y1'] - o['y0']
    sw = w / 2
    leaf = [block(0, sw, y, y + 0.07, -0.02, 0.02, bevel=0) for y in (0, h - 0.07)] + [block(x, x + 0.07, 0, h, -0.02, 0.02, bevel=0) for x in (0, sw - 0.07)]
    slats = 8
    leaf += [move(turn(block(0.06, sw - 0.06, -0.006, 0.006, -0.035, 0.035, bevel=0), 'x', -32), 0, 0.09 + (h - 0.18) * (k + 0.5) / slats, 0) for k in range(slats)]
    leaf = geo(join(*leaf))
    ways = r.choice(((0, 0), (0, 14), (28, 0), (0, 176), (176, 0), (176, 176), (52, 38), (20, 176), (0, 96)))
    for s, ajar in zip((-1, 1), ways):                                  # the left leaf is the right one turned over: it is the same both ways up
        at = F @ shift(o['u'] + s * (w / 2 + 0.03), o['y0'], 0.03) @ tkit.rot('y', -s * ajar)
        keep('day', 'stone-timber', leaf, at if s > 0 else at @ shift(0, h, 0) @ tkit.rot('z', 180))


@contextlib.contextmanager
def thrift(name, away=True):
    """What the site fetches of the south's houses costs less in here, and looks the same from anywhere a visitor stands: arrises are left square on
    walls that face away from the street (away), and a roof's courses are laid in runs and not a tile at a time."""
    if not parts.SKIN or name not in STREET:
        yield
        return
    cut, one = parts.block, parts.scatter
    if away:
        parts.block = lambda *a, bevel=0, **k: cut(*a, bevel=0, **k)
    else:
        parts.scatter = lambda proto, mats: courses(proto, mats) if len(mats) > 200 else one(proto, mats)
    try:
        yield
    finally:
        parts.block, parts.scatter = cut, one


def faces(w, d, jf=0.0, js=0.0, jb=0.0):
    """The four facades as (name, 4x4 from facade to model coordinates, length). jf, js and jb push
    the front, the sides and the back out (a jettied storey)."""
    return [('front', place(0, 0, 0, 0) @ shift(-w / 2 - js, 0, d / 2 + jf), w + 2 * js),
            ('right', place(0, 0, 0, 90) @ shift(-d / 2 - jb, 0, w / 2 + js), d + jf + jb),
            ('back', place(0, 0, 0, 180) @ shift(-w / 2 - js, 0, d / 2 + jb), w + 2 * js),
            ('left', place(0, 0, 0, 270) @ shift(-d / 2 - jf, 0, w / 2 + js), d + jf + jb)]


def quoins(m, w, d, y0, y1, layer='shell', mat='stone-travertine'):
    if web():
        return
    proto_a = geo(block(-0.03, 0.52, 0, 0.34, -0.03, 0.3, bevel=0.015))
    proto_b = geo(block(-0.03, 0.3, 0, 0.34, -0.03, 0.52, bevel=0.015))
    mats_a, mats_b = [], []
    n = int((y1 - y0) / 0.38)
    for yaw, (cx, cz) in ((180, (-w / 2, -d / 2)), (90, (w / 2, -d / 2)), (0, (w / 2, d / 2)), (270, (-w / 2, d / 2))):
        for k in range(n):
            M = place(cx, y0 + k * 0.38, cz, yaw) @ place(0, 0, 0, 0, (-1, 1, -1))
            (mats_a if k % 2 else mats_b).append(M)
    m.add(mat, tkit.scatter(proto_a, mats_a), layer)
    m.add(mat, tkit.scatter(proto_b, mats_b), layer)


def shop_counter(m, M, o, layer='shell', seed=0):
    """A thermopolium's counter just inside a shop arch: an L of masonry with jars sunk in its top."""
    u, w = o['u'], o['w']
    r = tkit.rng(('counter', seed))
    c = [block(u - w / 2 + 0.05, u + w / 2 - 0.9, 0, 0.92, -0.75, -0.25, bevel=0.02), block(u - w / 2 + 0.05, u - w / 2 + 0.6, 0, 0.92, -1.9, -0.75, bevel=0.02)]
    m.add('stone-counter', geo(join(*c)).xf(M), layer)
    m.add('stone-counter', geo(block(u - w / 2 + 0.02, u + w / 2 - 0.86, 0.915, 0.985, -0.79, -0.2, bevel=0.01)).xf(M), layer)
    jars = []
    n = int((w - 1.2) / 0.55)
    for k in range(n):
        x = u - w / 2 + 0.4 + k * 0.55
        jars.append(tkit.lathe([(0, 0.9), (0.14, 0.9), (0.17, 0.99), (0.19, 1.02), (0.15, 1.04), (0.12, 1.0), (0, 1.0)], 10))
        move(jars[-1], x, 0, -0.5)
    if jars:
        m.add('stone-clay', [geo(j).xf(M) for j in jars] if m.name in STREET else geo(join(*jars)).xf(M), layer)
    shelf = [block(u - w / 2 + 0.3, u + w / 2 - 0.3, 1.5 + 0.55 * k, 1.55 + 0.55 * k, -2.35, -2.05, bevel=0.008) for k in range(2)]
    m.add('stone-timber', geo(join(*shelf)).xf(M), layer)
    stock(m, M, u, w, STOCK[(o.get('bay', 0) + len(str(seed[0]))) % len(STOCK)], r, layer)


STOCK = ('jars', 'loaves', 'cloth', 'bronze', 'fruit', 'oil')


def stock(m, M, u, w, kind, r, layer):
    """What a shop sells, on its two shelves and its counter's end: no two arches side by side alike."""
    out = {}

    def add(mat, bm, x, y, z, yaw=0.0):
        out.setdefault(mat, []).append(move(turn(bm, 'y', yaw), x, y, z))
    lathe, ball = tkit.lathe, tkit.ball
    for k in range(2):
        y = 1.55 + 0.55 * k
        x = u - w / 2 + 0.42
        while x < u + w / 2 - 0.4:
            s = 0.75 + 0.45 * r.random()
            if kind == 'jars':
                add(r.choice(('stone-clay', 'stone-clay', 'stone-cloth-cream')), lathe([(0, 0), (0.07 * s, 0), (0.1 * s, 0.04 * s), (0.125 * s, 0.14 * s), (0.11 * s, 0.24 * s), (0.055 * s, 0.3 * s), (0.05 * s, 0.33 * s), (0.07 * s, 0.35 * s), (0, 0.34 * s)], 14), x, y, -2.2)
                x += 0.3 + 0.25 * r.random()
            elif kind == 'loaves':
                add('stone-bread', ball(0.12 * s, (0, 0.06 * s, 0), 2, (1.25, 0.6, 1)), x, y, -2.2, 90 * r.random())
                if r.random() < 0.5:
                    add('stone-bread', ball(0.11 * s, (0, 0.17 * s, 0), 2, (1.2, 0.6, 1)), x + 0.1, y, -2.22, 90 * r.random())
                x += 0.27 + 0.1 * r.random()
            elif kind == 'cloth':
                c = r.choice(('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-green', 'stone-cloth-cream', 'stone-cloth-teal'))
                add(c, tkit.box(0.4, 0.075, 0.27, (0, 0.04, 0), bevel=0.025), x, y, -2.2, 6 * (r.random() - 0.5))
                for j in range(int(1 + 3 * r.random())):
                    add(r.choice(('stone-cloth-red', 'stone-cloth-blue', 'stone-cloth-ochre', 'stone-cloth-green', 'stone-cloth-cream')), tkit.box(0.4, 0.07, 0.26, (0, 0.118 + 0.075 * j, 0), bevel=0.025), x, y, -2.2, 8 * (r.random() - 0.5))
                x += 0.47
            elif kind == 'bronze':
                add('stone-bronze', lathe(r.choice(([(0, 0), (0.06, 0), (0.11, 0.07), (0.1, 0.16), (0.045, 0.21), (0.05, 0.28), (0.075, 0.3), (0, 0.29)], [(0, 0), (0.05, 0), (0.15, 0.09), (0.16, 0.11), (0.14, 0.1), (0, 0.03)], [(0, 0), (0.09, 0), (0.1, 0.18), (0.11, 0.19), (0, 0.17)])), 14), x, y, -2.2)
                x += 0.33 + 0.12 * r.random()
            elif kind == 'fruit':
                c = r.choice(('stone-fruit-red', 'stone-fruit-gold', 'stone-fruit-plum', 'stone-leaf-box'))
                add('stone-rope', lathe([(0, 0), (0.13, 0), (0.17, 0.13), (0.185, 0.14), (0.16, 0.12), (0, 0.08)], 12), x, y, -2.2)
                for j in range(9):
                    add(c, ball(0.05, (0.095 * math.sin(2.4 * j) * (j > 0), 0.13 + 0.035 * (j < 4), 0.095 * math.cos(2.4 * j) * (j > 0)), 1), x, y, -2.2)
                x += 0.44
            else:
                add('stone-clay', lathe([(0, 0), (0.045, 0), (0.06, 0.05), (0.09, 0.2), (0.075, 0.33), (0.03, 0.38), (0.028, 0.47), (0.045, 0.49), (0, 0.48)], 12), x, y, -2.2)
                x += 0.2 + 0.06 * r.random()
    x = u - w / 2 + 0.33                                               # and on the counter's return, one good armful of it
    if kind == 'loaves':
        for j in range(5):
            add('stone-bread', ball(0.13, (0.02 * (j % 2), 0.07 + 0.085 * (j // 3), -0.27 * (j % 3)), 2, (1.2, 0.6, 1)), x, 0.985, -0.95, 0)
    elif kind == 'fruit':
        for j in range(14):
            add(('stone-fruit-red', 'stone-fruit-gold')[j % 2], ball(0.055, (0.1 * (j % 3) - 0.1, 0.05 + 0.08 * (j // 9), -0.1 * (j % 9 // 3)), 1), x, 0.985, -0.95)
    elif kind == 'cloth':
        for j in range(3):
            add(('stone-cloth-violet', 'stone-cloth-cream', 'stone-cloth-red')[j], turn(tkit.cylinder(0.075, 0.6, (0, 0, 0), 12), 'x', 90), x - 0.14 + 0.15 * j, 1.06, -1.2)
    for mat, bms in out.items():
        m.add(mat, [geo(b).xf(M) for b in bms] if m.name in STREET else geo(join(*bms)).xf(M), layer)      # apart, a jar is fetched once however often it stands there


def round_door(m, M, u, layer='night', r=1.02, y=1.1):
    """The burrow house's door: a round boarded leaf in a stone ring, a brass knob at its centre."""
    ring = tkit.lathe([(r - 0.02, -0.1), (r + 0.26, -0.1), (r + 0.28, 0.02), (r + 0.2, 0.1), (r - 0.02, 0.1)], 32)
    turn(ring, 'x', 90)
    move(ring, u, y, 0.0)
    m.add('stone-travertine', geo(ring).xf(M), layer)
    leaf = tkit.lathe([(0, 0), (r, 0), (r, 0.07), (r - 0.05, 0.1), (0, 0.1)], 32)
    turn(leaf, 'x', 90)
    move(leaf, u, y, 0.02)
    m.add('stone-cloth-green', geo(leaf).xf(M), layer)
    boards = [block(u - r + 0.25 * k + 0.02, u - r + 0.25 * k + 0.035, y - math.sqrt(max(0.01, r * r - (0.25 * k - r) ** 2)) + 0.05,
                    y + math.sqrt(max(0.01, r * r - (0.25 * k - r) ** 2)) - 0.05, 0.11, 0.125, bevel=0) for k in range(1, int(2 * r / 0.25))]
    m.add('stone-timber-dark', geo(join(*boards)).xf(M), layer)
    brass = [tkit.ball(0.085, (u, y, 0.2), 2), tkit.cylinder(0.035, 0.1, (u, y, 0.14), 8), ]
    turn(brass[1], 'x', 90, (u, y, 0.14))
    for s in (-1, 1):
        h = tkit.prism([(0, -0.05), (0.55, -0.03), (0.6, 0), (0.55, 0.03), (0, 0.05)], 0.12, 0.14, 'z')
        move(h, u - r + 0.04, y + s * 0.55, 0)
        brass.append(h)
    m.add('stone-bronze', geo(join(*brass)).xf(M), layer)
    m.add('lit-cyan', geo(block(u - 0.5, u + 0.5, -0.02, 0.04, 0.1, 0.9, bevel=0.01)).xf(M), layer)   # the lit mat


def house(name, w, d, front, ground=4.3, upper=3.1, floors=1, plaster='stone-plaster-ochre', day_roof='hip', night_roof='gable_x', seed=0,
          awnings=(), lanterns=True, jet=0.5, dormers=2, chimneys=1, lit=0.75, side_windows=2, day_pitch=21.0, night_pitch=52.0,
          back_arches=0, flower_boxes=0.35, awning_mat='stone-cloth-violet', night_floors=None, counter=True, unlit=()):
    """A house. front: one dict a bay, left to right as you face it:
         {'kind': 'arch'}        a shop arch (add 'shop': False for an empty one, 'w' and 'spring' to size it)
         {'kind': 'door'}        a boarded door in a stone frame
         {'kind': 'round'}       the burrow door: a plain door by day, the round one after hours
         {'kind': 'window'}      a small barred window high in the wall
         {'kind': 'blank'}
       unlit: the bays whose upper storey has no window to the street.
       Gives the Model, with an anchor 'bay<i>' on the pavement before each bay."""
    if parts.SKIN and name in STREET:
        plaster, lit = COAT[name], 0.92
    m = tkit.Model(name)
    r = tkit.rng((name, seed))
    nb = len(front)
    bw = w / nb
    hx, hz = w / 2, d / 2

    # ---- the shell: the ground floor
    openings = []
    for i, bay in enumerate(front):
        u = bw * (i + 0.5) - (1.15 if name == 'house-se' and i and parts.SKIN else 0.0)      # the gate's tower stood across half this arch
        kind = bay['kind']
        if kind == 'arch':
            ow = bay.get('w', min(bw - 1.1, 3.0))
            openings.append({'u': u, 'w': ow, 'y0': 0.0, 'y1': bay.get('spring', 2.15), 'arch': True, 'bay': i})
        elif kind in ('door', 'round'):
            if kind == 'round':
                openings.append({'u': u, 'w': 2.0, 'y0': 0.0, 'y1': 1.1, 'arch': True, 'bay': i})
            else:
                openings.append({'u': u, 'w': bay.get('w', 1.5), 'y0': 0.0, 'y1': bay.get('h', 2.7), 'bay': i})
        elif kind == 'window':
            openings.append({'u': u, 'w': 0.8, 'y0': 2.35, 'y1': 3.15, 'bay': i})
    side_ops = [{'u': d * (k + 1) / (side_windows + 1), 'w': 0.7, 'y0': 2.5, 'y1': 3.2} for k in range(side_windows)]
    back_ops = [{'u': w * (k + 0.5) / max(1, back_arches), 'w': 2.4, 'y0': 0.0, 'y1': 2.1, 'arch': True} for k in range(back_arches)]
    if not back_arches:
        back_ops = [{'u': w * (k + 1) / (nb + 1), 'w': 0.7, 'y0': 2.5, 'y1': 3.2} for k in range(nb)]
    for fname, F, length in faces(w, d):
        ops = {'front': openings, 'back': back_ops}.get(fname, side_ops)
        u0, ln = (0.0, length) if fname in ('front', 'back') else (T, length - 2 * T)
        m.add('stone-plaster', outside(name, geo(parts.wall(ln, 0.35, ground, T, ops, u0=u0)), T, F, fname == 'front'))
        dado_ops = [dict(o, arch=False, y1=9) for o in ops if o.get('y0', 0) < 1.3]
        m.add('stone-dado', geo(parts.wall(ln, 0.35, 1.3, 0.02, dado_ops, u0=u0)).xf(F @ shift(0, 0, 0.018)))
        if not web():                                             # the dado's top line
            for a, b in _gaps(u0, u0 + ln, dado_ops):
                m.add('stone-travertine', geo(block(a, b, 1.3, 1.36, 0.0, 0.035, bevel=0.01)).xf(F))
        for o in ops:
            if o.get('arch'):
                round_ = parts.SKIN and name in STREET and 'bay' in o and front[o['bay']]['kind'] == 'round'      # after hours the round door has a ring of its own, and the arch's keystone stood over it
                parts.arch_dress(m, F, o, depth=T, layer='day' if round_ else 'shell')
                parts.dark_room(m, F, o, depth=2.6)
            elif o.get('y0', 0) > 1:                               # a barred window with a stone frame
                fr = [block(o['u'] - o['w'] / 2 - 0.1, o['u'] + o['w'] / 2 + 0.1, o['y0'] - 0.1, o['y0'], -0.1, 0.07, bevel=0.015),
                      block(o['u'] - o['w'] / 2 - 0.1, o['u'] + o['w'] / 2 + 0.1, o['y1'], o['y1'] + 0.12, -0.1, 0.07, bevel=0.015)]
                m.add('stone-travertine', geo(join(*fr)).xf(F))
                bars = [tkit.tube([(o['u'] - o['w'] / 2 + o['w'] * (k + 1) / 4, o['y0'], -0.2), (o['u'] - o['w'] / 2 + o['w'] * (k + 1) / 4, o['y1'], -0.2)], 0.014, 5) for k in range(3)]
                bars.append(tkit.tube([(o['u'] - o['w'] / 2, (o['y0'] + o['y1']) / 2, -0.2), (o['u'] + o['w'] / 2, (o['y0'] + o['y1']) / 2, -0.2)], 0.014, 5))
                m.add('stone-iron', geo(join(*bars)).xf(F))
                m.add('lit-window', geo(block(o['u'] - o['w'] / 2, o['u'] + o['w'] / 2, o['y0'], o['y1'], -T - 0.02, -T + 0.03, bevel=0)).xf(F))
    F0 = faces(w, d)[0][1]
    for o in openings:
        bay = front[o['bay']]
        if bay['kind'] == 'arch' and bay.get('shop', True) and counter:
            shop_counter(m, F0, o, seed=(name, o['bay']))
        if bay['kind'] == 'door':
            parts.door(m, F0, o['u'], o['w'], o['y1'], ajar=bay.get('ajar', 0))
        if bay['kind'] == 'round':
            parts.dark_room(m, F0, o, depth=1.2)
            leaf = tkit.Model('leaf')
            parts.door(leaf, np.eye(4), o['u'], 1.5, 2.05, frame='stone-travertine', thick=0.2)
            m.take(leaf, F0 @ shift(0, 0, -0.25), layer='day')
            round_door(m, F0 @ shift(0, 0, 0.02), o['u'], 'night')
    parts.plinth(m, -hx, hx, -hz, hz, 0.4)
    parts.string_course(m, -hx, hx, -hz, hz, ground - 0.02)
    quoins(m, w, d, 0.4, ground - 0.1)
    m.add('stone-dark', block(-hx + T, hx - T, ground - 0.3, ground + 0.1, -hz + T, hz - T, bevel=0))   # a lid, so the sky is not seen through an arch
    for i in range(nb):
        m.anchor('bay%d' % i, -hx + bw * (i + 0.5), 0, hz + 1.3, 0)

    # ---- Office hours: Roman storeys
    y = ground + 0.18
    for fl in range(floors):
        top = y + upper
        for fname, F, length in faces(w, d):
            n = nb if fname in ('front', 'back') else max(1, int(d / 3.4))
            ops = [{'u': length * (k + 0.5) / n, 'w': 0.95, 'y0': y + 0.95, 'y1': y + 2.25} for k in range(n)]
            if fname == 'back' or (fname != 'front' and web()):
                ops = ops[::2]
            if fname == 'front':
                ops = [o for k, o in enumerate(ops) if k not in unlit]
            u0, ln = (0.0, length) if fname in ('front', 'back') else (0.36, length - 0.72)
            m.add(plaster, outside(name, geo(parts.wall(ln, y, top, 0.36, ops, u0=u0)), 0.36, F @ shift(0, 0, -0.04), fname == 'front'), 'day')
            with thrift(name) if fname != 'front' else contextlib.nullcontext():
                for k, o in enumerate(ops):
                    if parts.SKIN and name in STREET:
                        once(m, parts.window_roman, F @ shift(0, 0, -0.04), o, thick=0.36, seed=(name, fname, fl, k), shutters=False)
                        shutters(m, F @ shift(0, 0, -0.04), o, (name, fname, fl, k))
                    else:
                        parts.window_roman(m, F @ shift(0, 0, -0.04), o, thick=0.36, seed=(name, fname, fl, k))
        if fl < floors - 1:
            parts.string_course(m, -hx + 0.04, hx - 0.04, -hz + 0.04, hz - 0.04, top - 0.02, 'day', size=0.8)
        y = top
    parts.cornice(m, -hx + 0.04, hx - 0.04, -hz + 0.04, hz - 0.04, y - 0.05, 'day')
    m.add('stone-dark', block(-hx + 0.4, hx - 0.4, ground, y, -hz + 0.4, hz - 0.4, bevel=0), 'day')
    with thrift(name, away=False):
        parts.roof_tile(m, -hx, hx, -hz, hz, y + 0.36, pitch=day_pitch, style=day_roof, seed=name)
    if day_roof != 'hip':                                           # the gable ends' walls
        _gable_walls(m, w, d, y + 0.3, day_pitch, day_roof, plaster, 'day')
    for i in awnings:
        parts.awning(m, F0, bw * (i + 0.5), bw - 0.5, ground - 0.5, out=2.3, drop=0.85, seed=(name, i), mat=awning_mat)

    # ---- After hours: a jettied timber storey under slate
    nfl = night_floors or floors
    y = ground + 0.18
    js = 0.0
    for fl in range(nfl):
        jf = jet * (fl + 1)
        top = y + upper
        J = faces(w, d, jf, js, 0.0)
        for fname, F, length in J:
            if fname == 'front':
                parts.jetty(m, F0 if fl == 0 else faces(w, d, jet * fl)[0][1], w, y - 0.18 if fl == 0 else y - 0.24, jet)
                n = nb
            else:
                n = nb if fname == 'back' else max(1, int(length / 3.2))
            ww = min(1.25, length / n - 1.2)
            ops = [{'u': length * (k + 0.5) / n, 'w': ww, 'y0': y + 0.95, 'y1': y + 2.3} for k in range(n)]
            ops = [o for k, o in enumerate(ops) if (k not in unlit if fname == 'front' else (k + fl) % 2 == 0)]
            u0, ln = (0.0, length) if fname in ('front', 'back') else (0.3, length - 0.6)
            m.add('stone-infill', outside(name, geo(parts.wall(ln, y + 0.02, top, 0.3, ops, u0=u0)), 0.3, F, fname == 'front'), 'night')
            posts = sorted({0.1, length - 0.1} | {length * k / n for k in range(1, n)} | {o['u'] + s * (o['w'] / 2 + 0.19) for o in ops for s in (-1, 1)})
            rails = [(y + 0.95 - 0.19, 0.0, length), (y + 2.3 + 0.19, 0.0, length)]
            braces = []
            edge = sorted({0.1, length - 0.1} | {length * k / n for k in range(1, n)})
            for k in range(len(edge) - 1):
                a, b = edge[k], edge[k + 1]
                near = [o for o in ops if a < o['u'] < b]
                if not near and b - a > 1.0:                        # an unglazed panel takes a brace, or a saltire
                    if r.random() < 0.5 and not web():
                        braces += [(a + 0.1, y + 0.3, b - 0.1, top - 0.25), (a + 0.1, top - 0.25, b - 0.1, y + 0.3)]
                    else:
                        braces.append((a + 0.1, y + 0.25, b - 0.1, top - 0.25) if k % 2 else (a + 0.1, top - 0.25, b - 0.1, y + 0.25))
                elif near and not web():                             # short braces under the sill
                    o = near[0]
                    braces += [(a + 0.1, y + 0.76, o['u'] - o['w'] / 2 - 0.1, y + 0.22), (b - 0.1, y + 0.76, o['u'] + o['w'] / 2 + 0.1, y + 0.22)]
            with thrift(name):
                frame(m, F, length, y, top, posts, rails, braces)
                for k, o in enumerate(ops):
                    on = r.random() < (lit if fname == 'front' else lit * 0.6)
                    once(m, parts.window_casement, F, o, seed=(name, fname, fl, k), lit=on, box=(fname == 'front' and r.random() < flower_boxes), shutters=(not on and (r.random() < 0.6 or (parts.SKIN and name in STREET))))
        m.add('stone-dark', block(-hx + 0.3, hx - 0.3, y, top, -hz + 0.3, hz - 0.3 + jf, bevel=0), 'night')
        y = top
    jf = jet * nfl
    rx0, rx1, rz0, rz1 = -hx - js, hx + js, -hz, hz + jf
    with thrift(name, away=False):
        own = parts.SKIN and name in STREET
        ridge = parts.roof_slate(m, rx0, rx1, rz0, rz1, y, pitch=night_pitch, style=night_roof, seed=name, timber=not own)
        for yaw, half, depth in () if not own else ((90, (rz1 - rz0) / 2, (rx1 - rx0) / 2), (270, (rz1 - rz0) / 2, (rx1 - rx0) / 2)) if night_roof == 'gable_x' else ((0, (rx1 - rx0) / 2, (rz1 - rz0) / 2), (180, (rx1 - rx0) / 2, (rz1 - rz0) / 2)):
            gable(place((rx0 + rx1) / 2, y, (rz0 + rz1) / 2, yaw) @ shift(0, 0, depth), half, math.tan(night_pitch * tkit.RAD))
    rise = math.tan(night_pitch * tkit.RAD)
    if night_roof == 'gable_x':
        for k in range(dormers):
            x = rx0 + (rx1 - rx0) * (k + 0.5) / dormers + (r.random() - 0.5) * 0.6
            zf = rz1 - 0.9
            parts.dormer(m, x, zf, y + 0.9 * rise + 0.25, 0, seed=(name, k), lit=r.random() < lit)
        for k in range(chimneys):
            x = rx0 + (rx1 - rx0) * (k + 0.3 + 0.4 * r.random()) / chimneys
            zc = (rz0 + rz1) / 2 - 1.1 - 0.8 * r.random()
            parts.chimney(m, x, zc, y + ((rz1 - rz0) / 2 - abs(zc - (rz0 + rz1) / 2)) * rise - 0.3, ridge + 0.9)
    else:
        for k in range(chimneys):
            zc = rz0 + (rz1 - rz0) * (k + 0.5) / chimneys
            xc = (rx0 + rx1) / 2 + 1.0
            parts.chimney(m, xc, zc, y + ((rx1 - rx0) / 2 - 1.0) * rise - 0.3, ridge + 0.9)
    if lanterns:
        step = 2 if nb > 4 else 1
        for i in range(0, nb, step):
            u = bw * (i + 0.5) + (bw / 2 if nb > 1 and front[i]['kind'] == 'arch' and i < nb - 1 else 0)
            if front[i]['kind'] not in ('arch', 'door', 'round'):    # beside a window, not across it
                u += bw * 0.32 * (-1 if i < nb / 2 else 1)
            parts.bracket_lantern(m, F0, min(u, w - 0.4), ground - 0.75, watts=150.0)
    lay_kept(m)
    return m


def _gaps(a, b, ops):
    out, cur = [], a
    for o in sorted(ops, key=lambda o: o['u']):
        if o['u'] - o['w'] / 2 > cur:
            out.append((cur, o['u'] - o['w'] / 2))
        cur = o['u'] + o['w'] / 2
    if cur < b:
        out.append((cur, b))
    return out


def _gable_walls(m, w, d, y, pitch, style, mat, layer):
    t = math.tan(pitch * tkit.RAD)
    if style == 'gable_x':
        for s in (-1, 1):
            tri = tkit.prism([(-d / 2, 0), (d / 2, 0), (0, d / 2 * t)], s * (w / 2 - 0.4), s * (w / 2 - 0.04), 'x')
            m.add(mat, move(tri, 0, y, 0), layer)
    else:
        for s in (-1, 1):
            tri = tkit.prism([(-w / 2, 0), (w / 2, 0), (0, w / 2 * t)], s * (d / 2 - 0.4), s * (d / 2 - 0.04), 'z')
            m.add(mat, move(tri, 0, y, 0), layer)
