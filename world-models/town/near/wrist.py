# A left hand that had gone straight through a mantle as it fell, out under the mantle's edge. He does what anyone does: lets the arm hang, where nothing of the cloth is in its way, takes the edge over it and lifts
# it again. Only the cloth round that arm moves; the rest is held as it fell. First made for the schoolmaster (people/knot-a/wrist.py, which he keeps).
#   in people/WHO/fall.sh:   plainly wrist $O/mantle.npz $O/body.npz $O/tunic.npz $O/FELL.npz $O/mantle.npz '{"at": [2.05, 0.86], "down": 57}'      a mantle of toga.py's kind, with idl; not in Blender (veil.py says why)
import json
import os
import sys
from unittest.mock import MagicMock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
for blenders in ('bpy', 'mathutils', 'mathutils.bvhtree'):
    sys.modules.setdefault(blenders, MagicMock())
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402
from mantle import cloth_unit, smooth                        # noqa: E402
from shape import held as held_                              # noqa: E402

# The schoolmaster's own numbers, for whoever says no others. at: where on the flat cloth the arm had gone through; free: how far round it the cloth is let go, all of it and then none; mid, half: the piece of the round
# edge that is taken over the arm; down: degrees the forearm is let down; far: so far down the forearm the edge is laid; holds: whether there is a book roll in the fist.
HOW = dict(at=[2.05, 0.86], free=[0.42, 0.56], mid=2.09, half=0.055, down=57, far=0.66, holds=True)
FILL, TAKE, LIFT, REST = 14, 24, 60, 50                      # frames: the arm takes up its room, the edge is brought over it, it is lifted, and the cloth comes to rest


def about(axis, a):
    """A turn by a about axis, 3x3."""
    x, y, z = axis
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def main(body_, tunic_, toga_, out, how='{}'):
    said = json.loads(how)
    if set(said) - set(HOW):
        raise SystemExit('Error: wrist.py knows nothing of ' + ', '.join(sorted(set(said) - set(HOW))))
    AT, FREE, MID, HALF, DOWN, FAR, HOLDS = [{**HOW, **said}[k] for k in ('at', 'free', 'mid', 'half', 'down', 'far', 'holds')]
    b, t, g = [np.load(p) for p in (body_, tunic_, toga_)]
    names, W, V = [str(n) for n in b['names']], b['W'], b['V'][:13380]
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    E, Wr, tip = J['lowerarm01.L'], J['wrist.L'], J['finger3-3.L']
    ids, idl, rest, h, quads = g['ids'], g['idl'], g['rest'], float(g['h']), g['quads']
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
    part = np.concatenate([(much[Fs] > 0.5).any(1).astype(int), np.full(len(FR), 2)])
    Fs, Vs, much = np.concatenate([Fs, FR + len(Vs)]), np.concatenate([Vs, tube]), np.concatenate([much, np.ones(len(tube))])
    if not HOLDS:                                             # drawn in to a point of his fist, where it is in nobody's way
        Vs[-len(tube):], core = c, np.tile(c, (len(tube), 1))
    print('ARM', int((part == 1).sum()), 'triangles')

    # the nearest spot of the arm's own line, elbow, wrist, knuckle, to draw it thin round
    def line(P):
        best, spot = np.full(len(P), 9.0), np.zeros_like(P)
        for p, q in ((E, Wr), (Wr, tip)):
            k = np.clip(((P - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)[:, None]
            s = p + k * (q - p)
            d = np.linalg.norm(P - s, axis=1)
            spot[d < best], best = s[d < best], np.minimum(d, best)
        return spot
    axis_, way = np.concatenate([line(Vs[:-len(tube)]), core]), cloth_unit(Wr - E)
    hinge = cloth_unit(np.cross([0, -1.0, 0], way))  # to turn about it by more lifts the forearm
    side = hinge * np.sign(hinge[0])                 # outward, to his left

    def turned(f):
        """(how far down the arm is, degrees; how thick it is) at frame f."""
        up = float(smooth(f, FILL + TAKE, FILL + TAKE + LIFT))
        return DOWN * (1 - up), 0.15 + 0.85 * float(smooth(f, 0, FILL))

    def collider(f):
        deg, thick = turned(f)
        P = axis_ + (Vs - axis_) * (1 - (1 - thick) * much)[:, None]
        a = np.radians(-deg) * much
        v = P - E
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        return E + v * c + np.cross(hinge, v) * s + hinge * (v @ hinge)[:, None] * (1 - c), Fs

    def held(f, u):
        """Where the edge's piece is over the arm: an arch across it."""
        R = about(hinge, np.radians(-turned(f)[0]))
        w, top = R @ way, np.cross(hinge, R @ way)
        top = top if top @ [0, 1.0, 0.3] > 0 else -top
        r = 0.050
        a = (u - MID) / r
        return E + w * FAR * np.linalg.norm(Wr - E) + r * (np.sin(a)[:, None] * side + np.cos(a)[:, None] * top)

    s0 = g['X'].copy()
    pair = lambda p, q: np.stack([p.ravel(), q.ravel()], 1)      # noqa: E731
    links, across, runs = [], [], []
    for I in (ids, idl):                                      # noqa: E741
        links += [pair(I[:-1], I[1:]), pair(I[:, :-1], I[:, 1:])]
        across += [pair(I[:-1, :-1], I[1:, 1:]), pair(I[1:, :-1], I[:-1, 1:])]
        runs += [np.stack([p.ravel(), q.ravel(), r.ravel()], 1) for p, q, r in ((I[:-2], I[1:-1], I[2:]), (I[:, :-2], I[:, 1:-1], I[:, 2:]))]
    s = cloth.Sheet(s0, rest, np.concatenate(links), np.concatenate(runs), np.concatenate(across), h, weight=0.24, bend=float(os.environ.get('BEND', 7e-5)), skew=1.1e-2)
    s.L = np.linalg.norm(rest[s.S[:, 0]] - rest[s.S[:, 1]], axis=1)
    far = np.where(rest[:, 2] > 0.5, 9, np.hypot(rest[:, 0] - AT[0], rest[:, 1] - AT[1]))
    still = np.flatnonzero(far > FREE[0])
    firm = 0.35 * smooth(far[still], *FREE)
    col = np.flatnonzero(np.abs(np.arange(len(ids)) * h - MID) <= HALF)
    edge = ids[col][:, -3:]
    u = np.repeat(col * h, 3)
    back = np.tile(np.array([2, 1, 0]) * h, len(col))         # its second and third row lie a little higher up the arm
    edge = edge.ravel()
    print('EDGE', len(edge), 'corners, free', int((far < FREE[0]).sum()), 'of', len(far))

    def pins(f):
        k = float(smooth(f, FILL * 0.5, FILL + TAKE))
        to = held(f, u) - back[:, None] * (about(hinge, np.radians(-turned(f)[0])) @ way)
        over = np.array([0, 0.0, 0.11]) * np.sin(np.pi * k)   # before the hand, not through it
        goal = s0[edge] * (1 - k) + to * k + over
        let = 1 - float(smooth(f, FILL + TAKE + LIFT, FILL + TAKE + LIFT + 12))
        return np.concatenate([still, edge]), np.concatenate([s0[still], goal]), np.concatenate([firm, np.full(len(edge), 0.25 * let)])

    heeds = [np.ones(len(s0), bool)] * 3
    lifted = FILL + TAKE + LIFT
    s.run(lifted, collider, pins, lift=0.006, mu=0.4, say=10, steps=30, damp=0.997, parts=(part, heeds))
    s.run(REST, lambda f: collider(f + lifted), lambda f: pins(f + lifted), lift=0.006, mu=0.55, say=10, steps=30, damp=0.985, parts=(part, heeds))
    print('MOVED', round(float(np.linalg.norm(s.X - s0, axis=1).max()), 3), 'held ones at most', round(float(np.linalg.norm((s.X - s0)[far > FREE[1]], axis=1).max()), 4))
    np.savez_compressed(out, **{**{k: g[k] for k in g.files}, 'X': s.X, 'fell': g['fell'] if 'fell' in g.files else s0})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
