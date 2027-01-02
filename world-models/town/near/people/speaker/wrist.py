"""The poet's left hand out under the round edge of the toga, after the schoolmaster's (people/knot-a/wrist.py): as it fell, the forearm had gone straight through the cloth.
He lets the arm hang, where nothing of the toga is in its way, takes the edge over it and lifts it again. Only the cloth round that arm moves; the rest is held as it fell.
python3.11 people/speaker/wrist.py -- BODY.npz TUNIC.npz TOGA.npz OUT.npz, the tunic as it fell, uncut"""
###############
# imports
###############
import os
import sys
from unittest.mock import MagicMock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.append(os.environ['NEAR_LIBS'])
for blenders in ('bpy', 'mathutils', 'mathutils.bvhtree'):
    sys.modules.setdefault(blenders, MagicMock())
import numpy as np

import cloth
from mantle import cloth_unit, smooth
from shape import held as held_

###############
# how it is done
###############
# where on the flat cloth the arm had gone through, and how far round it the cloth is let go
AT, FREE = (2.29, 0.825), (0.56, 0.72)
# the piece of the round edge that is taken over the arm
MID, HALF = 2.40, 0.055
# degrees the forearm is let down
DOWN = 57
# so far down the forearm the edge is laid
FAR = 0.66
# frames: the arm takes up its room, the edge is brought over it, it is lifted, and the cloth comes to rest
FILL, TAKE, LIFT, REST = 14, 32, 60, 50


###############
# the arm let down, and lifted
###############
def about(axis: np.ndarray, a: float) -> np.ndarray:
    """A turn by a about axis, 3x3."""
    x, y, z = axis
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def wrist(body_: str, tunic_: str, toga_: str, out: str) -> None:
    """Takes the edge over the arm and writes the toga as it lies then."""
    b, t, g = [np.load(p) for p in (body_, tunic_, toga_)]
    names, W, V = [str(n) for n in b['names']], b['W'], b['V'][:13380]
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    E, Wr, tip = J['lowerarm01.L'], J['wrist.L'], J['finger3-3.L']
    # a smaller man has a smaller toga: the poet's shoulder is 1.412 m high
    size = J['upperarm01.L'][1] / 1.412
    at, middle = [np.multiply([float(q) for q in os.environ[k].split(',')] if k in os.environ else q, size) for k, q in (('AT', AT), ('MID', (MID,)))]
    middle = float(middle[0])
    ids, rest, h = g['true'], g['rest'].copy(), float(g['h'])
    lap = np.arange(ids.size, len(rest))
    # its first end, which lies smaller on the sheet: here at its own size
    idl = lap.reshape(-1, int((np.diff(rest[lap, 0]) == 0).argmin()) + 1)
    rest[lap] = np.stack([*[q.ravel() * h for q in np.indices(idl.shape)], np.ones(len(lap))], 1)
    F = cloth.tris(b['F'])
    X, FX = t['X'], cloth.tris(t['quads'])
    share = W[:13380][:, [names.index(n) for n in ('forearm.L', 'hand.L')]].sum(1)
    body = np.arange(0, 13380, 3)
    own = np.array([body[np.linalg.norm(V[body] - p, axis=1).argmin()] for p in X])
    Vs, Fs, much = np.concatenate([V, X]), np.concatenate([F, FX + 13380]), np.concatenate([share, share[own]])
    # and the book roll in his fist
    c, a, _ = held_(J, 'L')
    c = c + a * 0.035
    x = cloth_unit(np.cross(a, [0.2, 0.1, 1.0]))
    y, rows, n = np.cross(a, x), np.linspace(-0.155, 0.155, 25), 12
    turn = np.arange(n) * 2 * np.pi / n
    core = np.repeat(c + rows[:, None] * a, n, 0)
    tube = core + 0.020 * np.tile(np.cos(turn)[:, None] * x + np.sin(turn)[:, None] * y, (len(rows), 1))
    i = np.arange(len(tube)).reshape(len(rows), n)
    p, q = i[:-1], np.roll(i, -1, 1)[:-1]
    r, s = np.roll(i, -1, 1)[1:], i[1:]
    FR = np.concatenate([np.stack([k.ravel() for k in o], 1) for o in ((p, q, r), (p, r, s))])
    if (np.cross(tube[FR[:, 1]] - tube[FR[:, 0]], tube[FR[:, 2]] - tube[FR[:, 0]]) * (tube - core)[FR[:, 0]]).sum() < 0:
        FR = FR[:, ::-1]
    if os.environ.get('ROLL') == '0':
        tube, core, FR = tube[:0], core[:0], FR[:0]
    part = np.concatenate([(much[Fs] > 0.5).any(1).astype(int), np.full(len(FR), 2)])
    bare = len(Vs)
    Fs, Vs, much = np.concatenate([Fs, FR + len(Vs)]), np.concatenate([Vs, tube]), np.concatenate([much, np.ones(len(tube))])
    print('ARM', int((part == 1).sum()), 'triangles')

    # the nearest spot of the arm's own line, elbow, wrist, knuckle, to draw it thin round
    def line(P: np.ndarray) -> np.ndarray:
        best, spot = np.full(len(P), 9.0), np.zeros_like(P)
        for p, q in ((E, Wr), (Wr, tip)):
            k = np.clip(((P - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)[:, None]
            s = p + k * (q - p)
            d = np.linalg.norm(P - s, axis=1)
            spot[d < best], best = s[d < best], np.minimum(d, best)
        return spot
    axis_, way = np.concatenate([line(Vs[:bare]), core]), cloth_unit(Wr - E)
    # to turn about it by more lifts the forearm
    hinge = cloth_unit(np.cross([0, -1.0, 0], way))
    # outward, to his left
    side = hinge * np.sign(hinge[0])

    def turned(f: float) -> tuple[float, float]:
        """(how far down the arm is, degrees; how thick it is) at frame f."""
        up = float(smooth(f, FILL + TAKE, FILL + TAKE + LIFT))
        return DOWN * (1 - up), 0.15 + 0.85 * float(smooth(f, 0, FILL))

    def collider(f: float) -> tuple[np.ndarray, np.ndarray]:
        """Him, with that arm where it is at frame f."""
        deg, thick = turned(f)
        P = axis_ + (Vs - axis_) * (1 - (1 - thick) * much)[:, None]
        a = np.radians(-deg) * much
        v = P - E
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        return E + v * c + np.cross(hinge, v) * s + hinge * (v @ hinge)[:, None] * (1 - c), Fs

    def held(f: float, u: np.ndarray) -> np.ndarray:
        """Where the edge's piece is over the arm: an arch across it."""
        R = about(hinge, np.radians(-turned(f)[0]))
        w, top = R @ way, np.cross(hinge, R @ way)
        top = top if top @ [0, 1.0, 0.3] > 0 else -top
        r = 0.050
        a = (u - middle) / r
        return E + w * FAR * np.linalg.norm(Wr - E) + r * (np.sin(a)[:, None] * side + np.cos(a)[:, None] * top)

    s0 = g['X'].copy()
    pair = lambda p, q: np.stack([p.ravel(), q.ravel()], 1)
    links, across, runs = [], [], []
    for I in (ids, idl):
        links += [pair(I[:-1], I[1:]), pair(I[:, :-1], I[:, 1:])]
        across += [pair(I[:-1, :-1], I[1:, 1:]), pair(I[1:, :-1], I[:-1, 1:])]
        runs += [np.stack([p.ravel(), q.ravel(), r.ravel()], 1) for p, q, r in ((I[:-2], I[1:-1], I[2:]), (I[:, :-2], I[:, 1:-1], I[:, 2:]))]
    s = cloth.Sheet(s0, rest, np.concatenate(links), np.concatenate(runs), np.concatenate(across), h, weight=0.24, bend=float(os.environ.get('BEND', 7e-5)), skew=1.1e-2)
    s.L = np.linalg.norm(rest[s.S[:, 0]] - rest[s.S[:, 1]], axis=1)
    far = np.where(rest[:, 2] > 0.5, 9, np.hypot(rest[:, 0] - at[0], rest[:, 1] - at[1]))
    still = np.flatnonzero(far > FREE[0])
    firm = 0.35 * smooth(far[still], *FREE)
    col = np.flatnonzero(np.abs(np.arange(len(ids)) * h - middle) <= HALF)
    edge = ids[col][:, -3:]
    u = np.repeat(col * h, 3)
    # its second and third row lie a little higher up the arm
    back = np.tile(np.array([2, 1, 0]) * h, len(col))
    edge = edge.ravel()
    print('EDGE', len(edge), 'corners, free', int((far < FREE[0]).sum()), 'of', len(far))

    def pins(f: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """What is held at frame f, where and how firmly."""
        k = float(smooth(f, FILL * 0.5, FILL + TAKE))
        to = held(f, u) - back[:, None] * (about(hinge, np.radians(-turned(f)[0])) @ way)
        # before the hand, not through it
        over = np.array([0, 0.0, 0.11]) * np.sin(np.pi * k)
        goal = s0[edge] * (1 - k) + to * k + over
        let = 1 - float(smooth(f, FILL + TAKE + LIFT, FILL + TAKE + LIFT + 12))
        return np.concatenate([still, edge]), np.concatenate([s0[still], goal]), np.concatenate([firm, np.full(len(edge), 0.25 * let)])

    heeds = [np.ones(len(s0), bool)] * 3
    lifted = FILL + TAKE + LIFT
    s.run(lifted, collider, pins, lift=0.006, mu=0.4, say=10, steps=30, damp=0.997, parts=(part, heeds))
    s.run(REST, lambda f: collider(f + lifted), lambda f: pins(f + lifted), lift=0.006, mu=0.55, say=10, steps=30, damp=0.985, parts=(part, heeds))
    print('MOVED', round(float(np.linalg.norm(s.X - s0, axis=1).max()), 3), 'held ones at most', round(float(np.linalg.norm((s.X - s0)[far > FREE[1]], axis=1).max()), 4))
    np.savez_compressed(out, **{**{k: g[k] for k in g.files}, 'X': s.X, 'fell': g['fell'] if 'fell' in g.files else s0})


###############
# run
###############
wrist(*sys.argv[sys.argv.index('--') + 1:])