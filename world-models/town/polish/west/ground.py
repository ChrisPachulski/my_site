# The ground along the wall: the trodden ways with their stones, grass and flowers in drifts, bushes on their stems, roots and what trees let fall, the
# shade a thing throws where it stands, and the keeper's small things in the fold. Everything is in the town's frame; districts/west.py has the
# paths and says where nothing may grow.
import math

import bpy  # noqa: F401
import numpy as np

import detail
import flora
import sculpt
import tkit
from polish import beds, fronts, trades
from polish.square import basket, bucket, lay, leaves, made, size
from polish.west import fold, wall
from polish.west.kit import glow_ring, rose, thin
from tkit import TAU, ball, geo, join, lathe, place, rot, scatter, shift, tube

GROUND = -0.03                                                     # the open earth's own height
PINES, CYPRESSES, OLIVES = [(-40, -22), (-34, -2), (-58, 27), (-30, 100), (-52, 136)], [(-60, 40), (-60, 70), (-60, 100), (-60, 130), (-60, 6)], [(-52, 52), (-48, 88), (-36, 118), (-44, 140), (-50, -12)]


# -- what is walked on

def slab(kind):
    """A stone trodden into a path, about a metre across: broken by hand, its top rubbed hollow, its edge worn round, one with a crack through it."""
    r = tkit.rng(('west-flag', kind))
    n = 8 + kind % 3
    ring = []
    for j in range(n):
        a = TAU * (j + 0.55 * (r.random() - 0.5)) / n
        q = 0.44 * (1 + 0.24 * math.sin(2 * a + kind) + 0.10 * math.sin(3 * a + 2 * kind)) + 0.05 * (r.random() - 0.5)
        ring.append((q * math.sin(a), q * math.cos(a)))
    rows = [[(x * k, y + 0.004 * math.sin(7 * x + 5 * z + kind), z * k) for x, z in ring] for k, y in ((1.02, -0.045), (0.985, 0.018), (0.90, 0.030))]
    V = [p for row in rows for p in row] + [(0.0, 0.021, 0.0)]
    F = [(n * j + i, n * j + (i + 1) % n, n * (j + 1) + (i + 1) % n, n * (j + 1) + i) for j in range(2) for i in range(n)]
    L = [k for f in F for k in f] + [k for i in range(n) for k in (2 * n + i, 2 * n + (i + 1) % n, 3 * n)]
    return tkit.Geo(np.array(V), np.array(L, dtype=np.int64), np.array([4] * len(F) + [3] * n, dtype=np.int64))


def along(way, step):
    """Points every step metres of a way, and which way it runs there."""
    pts = [np.array(p, dtype=float) for p in way]
    line = sculpt.curve([np.array([p[0], 0.0, p[1]]) for p in pts], 6)
    line = [np.array(p) for p in line]
    out, left = [], 0.0
    for a, b in zip(line, line[1:]):
        long = float(np.linalg.norm(b - a))
        u = left
        while u < long:
            out.append((a + (b - a) * u / long, (b - a) / long))
            u += step
        left = u - long
    return out


def paths(ways):
    """The ways: big stones down the middle where feet fall, smaller ones filling in, gravel spilt from between them and grass that has come up at the edge."""
    m = tkit.Model('west-paths')
    r = tkit.rng('west-paths')
    flags, grit, blades = [[], []], [], []
    for name, way in ways.items():
        for k, (p, d) in enumerate(along(way, 0.84)):
            side = np.array([-d[2], 0, d[0]])
            yaw = math.degrees(math.atan2(d[0], d[2]))
            lost = 0.5 + 0.5 * math.sin(p[0] * 0.33 + p[2] * 0.21)     # here and there a stretch has sunk or been carried off
            for lane, big in ((0.26 * (-1) ** k, 1.10), (0.80 * (-1) ** (k + 1), 0.66), (-0.80 * (-1) ** (k + 1), 0.50)):
                if r.random() < (0.05 if big > 1 else 0.22) + 0.55 * lost ** 4:
                    continue
                q = p + side * (lane + 0.10 * r.gauss(0, 1)) + d * 0.12 * r.gauss(0, 1)
                s = big * (0.84 + 0.30 * r.random())
                flags[int(2 * r.random())].append(place(q[0], -0.043 + 0.010 * r.random(), q[2], yaw + 90 * int(4 * r.random()) + 24 * (r.random() - 0.5)) @ rot('x', 2.2 * r.gauss(0, 1)) @ size(s, 1.0, s * (0.8 + 0.3 * r.random())))
            if r.random() < 0.5:                                       # and grass in the gaps between them
                q = p + side * (0.52 * (-1) ** k + 0.10 * r.gauss(0, 1)) + d * 0.42
                blades.append(place(q[0], -0.047, q[2], 30 * int(12 * r.random())) @ size(0.30, 0.07 + 0.05 * r.random(), 0.30))
            for _ in range(k % 2):
                q = p + side * 1.3 * r.gauss(0, 0.7) + d * 0.4 * r.gauss(0, 1)
                grit.append(place(q[0], GROUND, q[2], 45 * int(8 * r.random())) @ size(0.024 + 0.045 * r.random() ** 2.0))
            for s in (-1, 1):
                if r.random() < 0.16 + 0.2 * lost:
                    q = p + side * s * (1.35 + 0.45 * r.random())
                    blades.append(place(q[0], -0.047, q[2], 360 * r.random()) @ size(0.36 + 0.3 * r.random(), 0.09 + 0.09 * r.random(), 0.36 + 0.3 * r.random()))
    for k, (p, d) in enumerate(q for way in ways.values() for q in along(way, 6.4)):      # after hours something shines beside it every few steps
        s = 1.55 * (-1) ** k
        glow_ring(m, p[0] - s * d[2], p[2] + s * d[0], 80 + k, 5, 0.34, GROUND)
    for k, at in enumerate(flags):
        lay(m, 'stone-basalt', made(('west-flag', k), slab, k), at)      # one stone each: tufa is drawn in courses, whose joints ran across them
    lay(m, 'stone-tufa', made('west-grit', lambda: flora.rough(ball(1.0, (0, 0.35, 0), 1, (1.0, 0.7, 0.85)), 0.35, 1.7, 2)), grit)
    m.add('stone-blade-grass', scatter(flora.card(1.0), blades))
    return m


# -- what grows

def wood(kind):
    """A bush's stems: seven from one crown, crooked, each forked twice."""
    r, out = tkit.rng(('west-bush', kind)), []
    for k in range(7):
        a, lean = TAU * (k + 0.4 * r.random()) / 7, 0.30 + 0.35 * r.random()
        d = np.array([math.sin(a), 0, math.cos(a)])
        mid, tip = d * lean * 0.42 + [0, 0.35, 0], d * lean + [0, 0.78 - 0.25 * lean, 0]
        out.append(tube([tuple(d * 0.05 - [0, 0.05, 0]), tuple(d * lean * 0.16 + [0.02 * r.gauss(0, 1), 0.17, 0.02 * r.gauss(0, 1)]), tuple(mid), tuple(tip)], [0.020, 0.015, 0.010, 0.004], 4, caps=False))
        for t in (0.35, 0.75):                                          # and it forks, and forks again
            b, at = a + r.choice((-1, 1)) * (0.7 + 0.6 * r.random()), mid + (tip - mid) * (t - 0.35)
            out.append(tube([tuple(at), tuple(at + [0.16 * math.sin(b), 0.20 + 0.10 * r.random(), 0.16 * math.cos(b)])], [0.008, 0.003], 3, caps=False))
    return geo(join(*out))


# How each bush grows: its masses (x, y, z, half across, half high), its leaf, how many sprays, how tall and broad they are, and how much they climb.
GROWN = {
    'rosemary': ([(0.0, 0.42, 0.0, 0.32, 0.42), (0.26, 0.34, -0.12, 0.26, 0.34), (-0.24, 0.30, 0.14, 0.27, 0.32), (0.05, 0.26, 0.30, 0.26, 0.26)], 'stone-needle-rosemary', 80, 0.36, 0.64, 1.7),
    'rose': ([(0.0, 0.50, 0.0, 0.42, 0.34), (0.42, 0.42, 0.10, 0.36, 0.26), (-0.36, 0.46, -0.16, 0.38, 0.28), (0.02, 0.32, 0.40, 0.36, 0.26), (0.10, 0.76, -0.12, 0.30, 0.24)], 'stone-sprig-box', 160, 0.36, 0.95, 0.1),
}


def bush(kind, made_={}):
    """(sprays, their paint) of a bush a metre across: leaves over a solid crown that is not itself there, in one piece, so that it is fetched once and laid whole."""
    if kind not in made_:
        balls, leaf, count, tall, wide, climbs = GROWN[kind]
        crown = sculpt.blend(0.08, *[sculpt.ell((x, y, z), (q, h, q)) for x, y, z, q, h in balls]).shifted(lambda P: 0.055 * sculpt.noise(P, 0.24, 3) + 0.03 * sculpt.noise(P, 0.11, 8))
        sprays = flora.sow(crown, count, lambda p: tall, lambda P, N: N * [0.8, 0.5, 0.8] + np.array([0, climbs, 0]), wide=wide, seed=('west', kind), step=0.09, reach=0.25, sink=0.07, swing=60)
        made_[kind] = sprays, leaf
    return made_[kind]


SHRUBS = [(-57.5, 92, 'box', 1.1), (-56.4, 93.2, 'rosemary', 0.9), (-37.6, 98.5, 'rose', 1.2), (-39.4, 82.5, 'box', 1.0), (-38.6, 81.6, 'rosemary', 0.8), (-58.4, 134, 'rose', 1.2), (-46.5, 146, 'rosemary', 1.0), (-45.4, 146.9, 'box', 0.8), (-33.5, 129, 'box', 1.2),
          (-32.6, 128, 'rose', 0.8), (-31.5, 112, 'rose', 1.1), (-24.5, -29.8, 'box', 1.1), (-25.8, -30.6, 'rosemary', 1.0), (-44.5, -28, 'box', 1.2), (-43.3, -29.2, 'rose', 1.0), (-55.5, -24, 'rose', 1.3), (24.4, -30.8, 'rosemary', 1.1), (-29.5, -9, 'rosemary', 1.0),
          (-30.3, -10.1, 'box', 0.8), (24.5, -14, 'box', 1.1), (-40.4, 77.4, 'rosemary', 0.9), (-58.8, 77.5, 'rose', 1.1), (-37, 146.5, 'box', 1.1), (-53.8, 40.2, 'rose', 1.1), (-52.9, 41.3, 'rosemary', 0.9), (-31.8, 30.6, 'rosemary', 0.9), (-29.4, 20.2, 'box', 0.9), (-55.8, 147.6, 'rose', 1.2)]


def bushes(m, spots, seed):
    """Bushes at spots of (x, z, kind, size), in the town's frame: a rosemary flowers, a rose has its blossom by day and buds that shine after hours."""
    r, r2 = tkit.rng(('west-bushes', seed)), tkit.rng(('west-bushes', seed, 'more'))      # a rose keeps its blossom where a visitor does not walk into it, whatever a rosemary has
    laid, blue, bloom = {}, [], []
    for x, z, kind, s in spots:
        M = place(x, -0.03, z, 360 * r.random()) @ size(s * (0.92 + 0.16 * r.random()), s * (0.88 + 0.24 * r.random()), s * (0.92 + 0.16 * r.random()))
        laid.setdefault(kind, []).append(M)
        if kind == 'box':
            continue
        for bx, by, bz, q, h in GROWN[kind][0]:
            for n in range(4 if kind == 'rosemary' else 3):
                r_ = r if n < 3 else r2
                a, u = TAU * r_.random(), 0.25 + 0.7 * r_.random()
                c = math.sqrt(1 - u * u)
                way = np.array([c * math.sin(a), u, c * math.cos(a)])
                (blue if kind == 'rosemary' else bloom).append(M @ flora.outward((bx + way[0] * q * 1.12, by + way[1] * h * 1.12, bz + way[2] * q * 1.12), way, (0.015 if kind == 'rosemary' else 0.085) * (0.8 + 0.5 * r_.random()), TAU * r_.random()))
    for kind, at in laid.items():
        sprays, leaf = bush('rose' if kind == 'box' else kind)      # a box is the rose's own bush with nothing in flower
        lay(m, leaf, sprays, at)
        lay(m, 'stone-bark', made('west-wood', wood, 0), at)
    if blue:
        lay(m, 'stone-petal-violet', made('west-floret', lambda: ball(1.0, (0, 0.6, 0), 1, (0.8, 1.2, 0.8))), blue)
    if bloom:
        lay(m, 'stone-fruit-rose', made('west-rose', rose), bloom, 'day')
        lay(m, 'lit-magenta', made('west-rose', rose), bloom[::2], 'night')


def clump(kind):
    """(stalks, heads, eyes, buds) of seven flowers as they come up together, half a metre across."""
    r = tkit.rng('west-clump')                                     # all grow alike: one set of stalks, eyes and buds does for the three
    one = beds.flower(*((4, 0.047, 0.030, 0.30), (9, 0.036, 0, 0.27), (7, 0.032, 0, 0.27))[kind], True)
    bud = geo(lathe([(0, 0.0), (0.010, 0.010), (0.013, 0.028), (0, 0.055)], 5)).xf(shift(0.008, float(one[1].V[:, 1].min()), 0))
    at = []
    for k in range(7):
        a, d = 2.4 * k + r.random(), 0.30 * (k / 7) ** 0.5
        at.append(place(d * math.sin(a), 0, d * math.cos(a), 360 * r.random()) @ rot('x', 26 * (r.random() - 0.5)) @ size(0.72 + 0.55 * r.random()))
    return [tkit.merge([g.xf(M) for M in at]) for g in (*one, bud)]


def meadow(m, floor, r, taken, away):
    """Grass in drifts, tall and short, and flowers among it that shut after hours. floor: the model that takes what is of the ground itself."""
    blades, tries, sown_ = [], 0, 0                                # sown_: with those left out where nobody comes near
    while sown_ < 720 and tries < 60000:
        tries += 1
        x, z = r.uniform(-61, 27), r.uniform(-32.5, 150)
        sown = -4.2 <= z <= 79                                     # detail.py has sown there too
        if taken(x, z) or sown and r.random() < 0.72:
            continue
        d = away(x, z)
        drift = 0.5 * math.sin(x * 0.31 + 1.0) + 0.5 * math.sin(z * 0.27 + 0.12 * x) + 0.35 * math.sin(x * 0.9 - z * 0.7)
        if d < 1.5 or drift + 0.9 * r.random() < 0.72 or d > 9.0 and r.random() < 0.6:      # most of it where a visitor passes
            continue
        for n in range(2 + int(3 * r.random())):                    # a tussock: a tall one or two, and low growth about their feet
            wide, q = ((0.44, 0.36), (0.50, 0.46), (0.62, 0.27))[int(3 * r.random())] if n < 2 else ((0.62, 0.19), (0.70, 0.15))[n % 2]
            M = place(round((x + (0.10 if n < 2 else 0.27) * r.gauss(0, 1)) * 32) / 32, -0.047, round((z + (0.10 if n < 2 else 0.27) * r.gauss(0, 1)) * 32) / 32, 30 * int(12 * r.random())) @ size(wide, q, wide)
            sown_ += 1
            if d < 3.0 or n == 0:                                   # three metres off a tall one stands for the tussock
                blades.append(M)
    for k in range(200):                                           # along the wall's foot, half as thick where no way comes near it
        x, z = (-61.75 + 0.5 * r.random() ** 2, r.uniform(-30, 150)) if r.random() < 0.65 else (r.uniform(-60, 27), -32.85 + 0.5 * r.random() ** 2)
        if not taken(x, z):
            M = place(round(x * 32) / 32, -0.047, round(z * 32) / 32, 30 * int(12 * r.random())) @ size(0.55, (0.22, 0.32, 0.46)[int(3 * r.random())], 0.55)
            if k % 2 == 0 or away(x, z) < 3.0:
                blades.append(M)
    kinds = (('stone-petal-poppy', ((-50.5, 33.0), (-41, 94), (-33.6, 109), (-52.5, -18), (-24.5, -10.5), (-45, 131), (-33, 38.0), (-52, 2)), 1.9),
             ('stone-petal-white', ((-43.5, 30.5), (-55.6, 80.5), (-39, 126), (-30.5, -14), (18.5, -20.5), (-55, 45), (-42, -10), (-39.5, 107)), 1.7),
             ('stone-petal-gold', ((-47, 34.4), (-37.6, 111), (-54.8, 95.4), (-20, -24.6), (-33.5, 5), (-40.5, 142)), 1.7))
    for kind, (petal, spots, wide) in enumerate(kinds):
        at = []
        for x, z in spots:
            for n in range(6):
                a, d = TAU * r.random(), wide * r.random() ** 1.2
                px, pz = x + 1.4 * d * math.sin(a), z + 0.8 * d * math.cos(a)
                if not taken(px, pz) and away(px, pz) > 1.1:
                    w = 0.8 + 0.6 * r.random()
                    turn_, high = 360 * r.random(), 0.62 + 0.22 * r.random()
                    at.append(place(px, -0.03, pz, turn_) @ (size(w, high, w) if kind else size(0.62 + 0.36 * high)))      # none higher than a step: feet go through them
                    if n % 2 == 0:                                  # and not by themselves: they come up in the grass
                        blades.append(place(round((px + 0.16 * r.gauss(0, 1)) * 32) / 32, -0.047, round((pz + 0.16 * r.gauss(0, 1)) * 32) / 32, 30 * int(12 * r.random())) @ size(0.50, 0.28 if n == 4 else 0.19, 0.50))
        if kind == 0:
            stalk, head, eye, bud = (made(('west-poppies', k), lambda k=k: beds.poppies('west', 0.30, (0.215, 0.14, 0.19, 0.11, 0.23, 0.165, 0.13, 0.20))[k]) for k in range(4))
        else:
            stalk, _, eye, bud = (made(('west-clump', k), lambda k=k: thin(clump(0)[k], 120) if k == 0 else clump(0)[k]) for k in range(4))
            head = made(('west-heads', kind), lambda: clump(kind)[1])
        lay(m, 'stone-leaf-box', stalk, at)
        lay(m, petal, head, at, 'day')
        lay(m, beds.EYES.get(petal, 'stone-petal-gold'), eye, at, 'day')
        lay(m, petal, bud, at, 'night')
    # beside the ways the earth lies in low swells, a few tufts on each: they are one draw with the floor
    r2, about = tkit.rng('west-swells'), []
    for _ in range(9000):
        x, z = r2.uniform(-60, 26), r2.uniform(-31, 148)
        if 1.9 < away(x, z) < 5.0 and not any(taken(x + a, z + b) for a in (-1.3, 0, 1.3) for b in (-1.3, 0, 1.3)) and all(math.hypot(x - a, z - b) > 6.0 for a, b in about):
            about.append((x, z))
            if len(about) == 14:
                break
    for k, (x, z) in enumerate(about):
        high = 0.10 + 0.05 * r2.random()
        S = place(x, -0.03, z, 360 * r2.random()) @ size(1.15 + 0.45 * r2.random(), high, 0.85 + 0.30 * r2.random())
        floor.add('stone-earth', scatter(detail.swell(k % 2, 3), [S]))
        for n in range(3):
            q = 0.55 * r2.random()
            p = S @ np.array([q * math.sin(2.1 * n + k), 1.0, q * math.cos(2.1 * n + k), 1.0])
            blades.append(place(round(p[0] * 32) / 32, -0.055 + high * (1.0 - 1.1 * q * q), round(p[2] * 32) / 32, 30 * int(12 * r2.random())) @ size(0.52, 0.30 + 0.16 * r2.random(), 0.52))
    m.add('stone-blade-grass', scatter(flora.card(1.0, 1), blades))


# -- the trees' feet

def roots(kind):
    """What a bole does where it meets the earth: seven roots that heave up and go under."""
    r, out = tkit.rng(('west-roots', kind)), []
    for k in range(7):
        a, long, high = TAU * (k + 0.5 * r.random()) / 7, 0.75 + 0.65 * r.random(), 0.10 + 0.06 * r.random()
        d, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        bend = 0.18 * r.gauss(0, 1)
        out.append(tube([tuple(d * 0.10 + [0, 0.30, 0]), tuple(d * 0.32 + [0, high, 0]), tuple(d * 0.32 * long + d * 0.22 + s * bend * 0.4 + [0, high * 0.45, 0]), tuple(d * long + s * bend + [0, -0.06, 0])], [0.12, 0.085, 0.055, 0.022], 7, caps=False))
    return join(*out)


def cone():
    """A pine cone, open: rows of scales about a core."""
    out = [lathe([(0, 0.0), (0.024, 0.010), (0.028, 0.040), (0, 0.088)], 6)]
    for j in range(3):
        for k in range(6):
            a, q, y = TAU * (k + 0.5 * (j % 2)) / 6, (0.035, 0.036, 0.024)[j], 0.012 + 0.022 * j
            out.append(tkit.move(tkit.turn(tkit.prism([(-0.012, 0.0), (0.012, 0.0), (0, 0.022)], -0.004, 0.003, 'z'), 'y', math.degrees(a)), q * math.sin(a), y, q * math.cos(a)))
    return join(*out)


def litter(m, r):
    """Under each tree its own: needles and cones, or leaves and what fell of the olives."""
    lay(m, 'stone-bark', made(('west-roots', 0), roots, 0), [place(x, -0.05, z, 70 * k) @ size(s) for k, (x, z, s) in enumerate([(x, z, 1.0) for x, z in PINES] + [(x, z, 0.62) for x, z in CYPRESSES[::2]] + [(x, z, 0.92) for x, z in OLIVES[::2]])])
    lay(m, 'stone-bark', made(('west-roots', 1), roots, 1), [place(x, -0.05, z, 50 * k) @ size(s) for k, (x, z, s) in enumerate([(x, z, 0.62) for x, z in CYPRESSES[1::2]] + [(x, z, 0.92) for x, z in OLIVES[3::2]])])
    ring = lambda x, z, near, far: (lambda a, d: (x + d * math.sin(a), z + d * math.cos(a)))(TAU * r.random(), near + (far - near) * r.random() ** 1.5)
    needles, cones, dead = [], [], {'stone-leaf-olive': [], 'stone-straw': [], 'stone-bark': []}
    for x, z in PINES:
        for _ in range(16):
            px, pz = ring(x, z, 0.4, 3.6)
            needles.append(place(px, -0.026, pz, 360 * r.random()) @ size(0.22 + 0.20 * r.random()))
        for _ in range(7):
            px, pz = ring(x, z, 0.8, 4.0)
            cones.append(place(px, 0.004, pz, 360 * r.random()) @ rot('x', 74 + 20 * r.random()) @ size(1.0 + 0.5 * r.random()))
    for x, z in OLIVES:
        for _ in range(26):
            px, pz = ring(x, z, 0.4, 2.9)
            mat = ('stone-leaf-olive', 'stone-straw', 'stone-leaf-olive', 'stone-bark')[int(4 * r.random())]
            dead[mat].append(place(px, -0.026, pz, 360 * r.random()) @ size(0.17 + 0.09 * r.random()))
    lay(m, 'stone-bark', made('west-needles', lambda: join(*[tube([(0.4 * math.sin(2.4 * k) - 0.3 * math.cos(1.7 * k), 0.02, 0.4 * math.cos(2.4 * k) - 0.3 * math.sin(1.7 * k)), (0.4 * math.sin(2.4 * k) + 0.3 * math.cos(1.7 * k), 0.03, 0.4 * math.cos(2.4 * k) + 0.3 * math.sin(1.7 * k))], 0.012, 3, caps=False) for k in range(11)])), needles)
    lay(m, 'stone-wood-worn', made('west-cone', cone), cones)
    for mat, at in dead.items():
        lay(m, mat, made('west-leaves', leaves), at)
    for k, (x, z) in enumerate(PINES + OLIVES):
        a = 2.4 * k
        glow_ring(m, x + 0.95 * math.sin(a), z + 0.95 * math.cos(a), 60 + k, 8, 0.45, GROUND)


# -- shade where things stand

def shaded(spots, step=0.68):
    """The earth again round a thing, in cells small enough to carry the shade of its foot: spots of (x, z, half across, half deep, yaw), and for small feet close together a smaller cell. It lies on the open
    earth, a hair over it, and is drawn as that is, so nothing of it shows but the shade."""
    m = tkit.Model('west-shade')
    for x, z, w, d, yaw, *fine in spots:
        cell = fine[0] if fine else step
        nx, nz = max(2, round(2 * w / cell)), max(2, round(2 * d / cell))
        T = place(x, -0.022, z, yaw)
        P = [(T @ np.array([w * (2 * i / nx - 1), 0, d * (2 * j / nz - 1), 1.0]))[:3] for i in range(nx + 1) for j in range(nz + 1)]
        P = [(p[0], p[1] - (0.030 if i in (0, nx) or j in (0, nz) else 0.0), p[2]) for (i, j), p in zip(((i, j) for i in range(nx + 1) for j in range(nz + 1)), P)]
        F = [(i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j) for i in range(nx) for j in range(nz)]
        m.add('stone-earth', tkit.Geo(np.array(P), np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64)))
    return m


def green(ways, taken):
    """(what grows and lies along the ways, what of it is the ground's own)"""
    m, floor = tkit.Model('west-green'), tkit.Model('west-floor')
    r = tkit.rng('west-green')
    line = np.array([(p[0], p[2]) for way in ways.values() for p, _ in along(way, 1.2)])
    away = lambda x, z: float(np.min(np.hypot(line[:, 0] - x, line[:, 1] - z)))
    meadow(m, floor, r, taken, away)
    bushes(m, SHRUBS, 'field')
    litter(m, r)
    stones, tries = [[], []], 0
    while sum(map(len, stones)) < 120 and tries < 9000:
        tries += 1
        x, z = r.uniform(-61, 27), r.uniform(-32.5, 150)
        if not taken(x, z) and (z > 79 or z < -4.2):
            s = 0.04 + 0.17 * r.random() ** 2.8
            stones[int(2 * r.random())].append(place(x, -0.047, z, 45 * int(8 * r.random())) @ size(s, s * 0.72, s * 0.9))
    for k, at in enumerate(stones):
        lay(m, 'stone-tufa', made(('west-stone', k), lambda k=k: flora.rough(ball(1.0, (0, 0.28, 0), 2), 0.42, 1.25, k + 3)), at)
    return m, floor


# -- the keeper's small things, in the fold

def small(flock, basket_at=(-42.95, 18.75), stool_at=(-40.95, 16.55, 25), perch=(-40.1, 10.7, 24), lamp_at=(-48.6, 13.6)):
    """The pups' basket, which after hours is a nest with the eggs still to come; the keeper's stool and pail; two bales by the way in; a lamp on a post in
    the middle; and a ring of twigs for each hatchling."""
    m = tkit.Model('west-small')
    r = tkit.rng('west-small')
    B = place(basket_at[0], 0, basket_at[1], 120) @ size(1.0, 1.0, 0.86)
    basket(m, B @ shift(0, -0.02, 0), 0.40, 0.21, handle=False, rounds=7)
    m.add('stone-cloth-blue', geo(flora.rough(flora.rough(ball(0.36, (0, 0.105, 0), 3, (1, 0.24, 1.0)), 0.045, 6, 3), 0.012, 21, 2)).xf(B), 'day')
    m.add('stone-cloth-red', geo(tkit.move(tkit.turn(flora.rough(tkit.block(-0.20, 0.20, 0, 0.024, -0.05, 0.05, bevel=0.010), 0.010, 9, 2), 'y', 40), 0.15, 0.178, -0.12)).xf(B), 'day')
    by, S = {}, place(stool_at[0], 0, stool_at[1], stool_at[2])
    trades.stool(by, 0, S, 0.44)
    trades.lay(m, 'shell', by)
    trades.finished(m)
    bucket(m, S @ shift(0.42, -0.02, 0.10) @ size(1.05))
    m.add('stone-cloth-cream', geo(flora.rough(tkit.lathe([(0, 0.190), (0.142, 0.190), (0.142, 0.196), (0, 0.199)], 18), 0.003, 9, 1)).xf(S @ shift(0.42, -0.02, 0.10)), 'day')
    P = place(perch[0], 0, perch[1], perch[2])
    fold.bales(m, [P, P @ shift(0.04, 0.445, 0.02) @ rot('y', 9)])
    # the post: squared, stayed at its foot by stones, a knee carrying an arm, a hook, a coat somebody hung up
    L = place(lamp_at[0], 0, lamp_at[1], 20)
    m.add('stone-wood-worn', geo(join(tkit.loft([[(s * q, y, t * q) for s, t in ((1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6), (-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6))] for q, y in ((0.066, -0.2), (0.064, 1.2), (0.054, 2.86), (0.034, 2.93), (0.0, 2.95))]), tkit.block(-0.06, 0.66, 2.70, 2.775, -0.034, 0.034, bevel=0.010), tube([(0.045, 2.24, 0), (0.12, 2.48, 0), (0.36, 2.71, 0)], [0.027, 0.030, 0.027], 7))).xf(L))
    lay(m, 'stone-tufa', made('west-grit', lambda: flora.rough(ball(1.0, (0, 0.35, 0), 1, (1.0, 0.7, 0.85)), 0.35, 1.7, 2)), [L @ shift(0.14 * math.sin(1.1 * k), -0.04, 0.14 * math.cos(1.1 * k)) @ rot('y', 50 * k) @ size(0.060 + 0.022 * (k % 3)) for k in range(6)])
    m.add('stone-iron', geo(join(tube([(0.55, 2.70, 0), (0.55, 2.66, 0), (0.575, 2.63, 0), (0.55, 2.605, 0)], 0.006, 5), tube([(0, 1.62, 0.05), (0, 1.60, 0.12), (0, 1.63, 0.145)], 0.008, 5))).xf(L))
    fronts.lantern(m, L @ shift(0.55, 2.60, 0), 'night', 143.0, kind=2)
    wall.hung(m, 'stone-cloth-brown', L @ shift(0, 1.62, 0.055) @ size(0.86, 0.86, 1))
    # after hours: the nests
    def straws():
        """A nest of straw, laid round and trodden down: every stalk a blade of two faces, the outer ones sticking out."""
        q = np.random.default_rng(12)
        V, F = [], []
        for k in range(82):
            a, u = q.uniform(0, TAU), q.uniform(0, 1)
            far = 0.16 + 0.44 * u ** 0.7
            up = 0.040 + 0.085 * math.exp(-((far - 0.47) / 0.10) ** 2) + q.uniform(-0.012, 0.022)
            way = a + math.pi / 2 + q.normal(0, 0.45) + (0.5 if k % 3 else -0.5)
            t, long = np.array([math.cos(way), q.normal(0.02, 0.14), math.sin(way)]), q.uniform(0.11, 0.24)
            w = np.cross(t, [0, 1.0, 0]) * 0.0036 + np.array([0, 0.002, 0])
            p = np.array([far * math.cos(a), up, far * math.sin(a)])
            n = len(V)
            V += [tuple(p - t * long - w), tuple(p - t * long + w), tuple(p + t * long + np.array([0, -0.018, 0]))]
            F += [(n, n + 1, n + 2), (n, n + 2, n + 1)]
        F = np.array(F)
        return tkit.Geo(np.array(V), F.ravel(), np.full(len(F), 3))
    twig = made('west-nest', lambda: join(*[tube([((0.50 + 0.10 * r.random()) * math.cos(a + t), 0.03 + 0.07 * r.random(), (0.50 + 0.10 * r.random()) * math.sin(a + t)) for t in (0.0, 0.25, 0.5)], [0.010, 0.009, 0.004], 3) for a in np.linspace(0, TAU, 14)[:-1]]))
    bed = made('west-nest-bed', lambda: flora.rough(lathe([(0.0, 0.015), (0.28, 0.020), (0.42, 0.090), (0.50, 0.098), (0.565, 0.055), (0.59, -0.03)], 30), 0.022, 9, 5))
    straw = made('west-nest-straw', straws)
    at = [place(x, -0.02, z, yaw + 60) for k, (x, z, yaw) in enumerate(flock) if k not in (2, 3)]      # two of them sit higher
    # and where three of them sit at a visitor's eye (west.js UP has the same heights): a board across the trough, a perch by the way in
    P = place(-51.0 + 2.0 + 0.72 * math.cos(math.radians(30)), 0, 10.5 - 0.72 * math.sin(math.radians(30)), 30)
    m.add('stone-wood-worn', geo(join(*[flora.rough(tkit.block(x - 0.095, x + 0.095, 0.600, 0.634, -0.52 - e, 0.50 + e, bevel=0.006), 0.006, 9, k) for k, (x, e) in enumerate(((-0.10, 0.02), (0.10, -0.03)))])).xf(P), 'night')
    P = place(-39.05, 0, 16.65, 72)
    m.add('stone-wood-worn', geo(join(flora.rough(lathe([(0, -0.2), (0.062, -0.2), (0.056, 0.5), (0.052, 1.10), (0, 1.10)], 9), 0.010, 5.0, 8), flora.rough(tkit.block(-0.25, 0.25, 1.10, 1.14, -0.22, 0.24, bevel=0.010), 0.007, 7, 2),
                                      *[tube([(0, 0.80, 0.04 * s), (0, 0.96, 0.10 * s), (0, 1.11, 0.19 * s)], 0.018, 5) for s in (-1, 1)])).xf(P), 'night')
    lay(m, 'stone-hay', bed, at, 'night')
    lay(m, 'stone-hay', straw, [*at, *[M @ rot('y', a) for a in (137, 251, 304) for M in at], place(basket_at[0], -0.02, basket_at[1], 30) @ size(0.62, 1.0, 0.62)], 'night')
    lay(m, 'stone-bark', twig, at, 'night')
    # what they came out of: a piece or two of shell by each nest
    from polish.west import litter
    piece = made('west-shell-piece', lambda: litter.piece())
    lay(m, 'stone-cloth-cream', piece, [M @ rot('y', 71 * k) @ shift(0.40 + 0.05 * (k % 3), 0.075, 0) @ rot('x', 160 * (k % 2) + 12) @ size(0.9 + 0.12 * (k % 3)) for k, M in enumerate([*at, *at[::2], *at[1::2]])], 'night')
    egg = made('west-egg', lathe, [(0, 0), (0.045, 0.012), (0.074, 0.050), (0.083, 0.090), (0.076, 0.134), (0.054, 0.176), (0.026, 0.200), (0, 0.207)], 22)
    spot = made('west-egg-spot', lambda: lathe([(0, 0.004), (0.010, 0.003), (0.013, 0.0)], 8))
    N = place(basket_at[0], 0.030, basket_at[1], 0)
    for mat, x, z, tilt, yaw in (('stone-glaze-green', -0.08, -0.215, 12, 20), ('stone-glaze-honey', -0.225, 0.02, -20, 80), ('stone-glaze-blue', 0.03, 0.225, 16, 200)):
        E = N @ shift(x, 0, z) @ rot('y', yaw) @ rot('z', tilt)
        lay(m, mat, egg, [E], 'night')
        dots = []
        for k in range(11):
            a, y = 2.4 * k, 0.035 + 0.014 * k
            q = 0.083 * math.sqrt(max(0.05, 1 - ((y - 0.092) / 0.115) ** 2))
            dots.append(E @ rot('y', math.degrees(a)) @ shift(0, y, q - 0.001) @ rot('x', 90 - 60 * (y - 0.09) / 0.1) @ size(0.7 + 0.5 * (k % 3) / 2))
        lay(m, 'lit-cyan' if mat.endswith('blue') else 'stone-gold', spot, dots, 'night')
    m.light((-42.7, 1.9, 16.3), 'lit-wisp', 90.0, 0.2, 'night')    # what the lamp in the keeper's crook throws, from over their shoulder
    return m
