# The bones of a dog whose skin dog_body.py made: where they are in it, how the skin goes with them, and how it stands, walks, sits and lies.
#   blender --background --factory-startup --python dog_move.py -- NAME DIR          reads DIR/<name>-skin.npz, writes DIR/<name>-moved.npz
# The bones are dachshunds.py's own, by name and order, so figures.js moves these as it moved the others.
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402

from dachshunds import DogRig                               # noqa: E402
from dog_body import DOGS as MADE, SIZE, ease, edges, mean_of, normals, put_glb, tree, unit, volume      # noqa: E402

# Joints, seen from the side, in metres at the size dog_body.py works at: (up, ahead). What is across is found in the skin. tail: how far from its tip its two joints are, along the skin.
DOGS = {
    'poppy': {
        'body': (0.180, -0.120), 'chest': (0.186, 0.000), 'neck': (0.180, 0.100), 'head': (0.262, 0.124), 'ear': (0.304, 0.137),
        'fore': (0.142, 0.098), 'fore-low': (0.090, 0.068), 'fore-paw': (0.027, 0.080),
        'hind': (0.158, -0.172), 'hind-low': (0.096, -0.150), 'hind-paw': (0.058, -0.212),
        'tail': (0.196, -0.200), 'tail2': (0.128, -0.229), 'tail_long': (0.150, 0.085), 'breast': 0.075, 'rump': (0.030, 0.112, -0.204), 'sit': (0.056, -0.128, 7),
        # the ring at the rump, the root bone, the ribs, the neck's joint and the head's: how far from its middle, how high, how far the back leans out, then how much further than the ring the way turns in, and up
        'curl': {'out': (0.090, 0.098, 0.102, 0.102, 0.100), 'up': (0.052, 0.056, 0.058, 0.058, 0.052), 'roll': (62, 58, 46, 26, 14), 'turn': (0, 0, 0, 8, 30), 'pitch': (0, 0, 0, -4, -5),
                 'legs': {'fore': 28, 'fore-low': -92, 'fore-paw': 40, 'hind': -46, 'hind-low': 80, 'hind-paw': -20}, 'under': {'fore.L': -26, 'fore.R': -8, 'hind.L': -16, 'hind.R': -4}, 'chin': 0.010, 'tail_from': 4, 'tail_out': (0.104, 0.126, 0.140), 'tail_up': (0.050, 0.020, 0.008)},
    },
    # couch: a dog that lies on its belly. low: how far its breastbone, its loin and its rump are over the ground; fore, hind: where the soles of its feet come, ahead, and how far out; chin: how high it is
    # laid, and how far the nose points down; tail: to which side it is laid; lids: how far they are shut
    'ruby': {
        'body': (0.158, -0.118), 'chest': (0.162, 0.000), 'neck': (0.156, 0.113), 'head': (0.233, 0.138), 'ear': (0.274, 0.150),
        'fore': (0.124, 0.096), 'fore-low': (0.076, 0.064), 'fore-paw': (0.025, 0.076),
        'hind': (0.138, -0.162), 'hind-low': (0.078, -0.143), 'hind-paw': (0.043, -0.200),
        'tail': (0.160, -0.182), 'tail2': (0.100, -0.216), 'tail_long': (0.150, 0.085), 'breast': 0.060, 'rump': (0.030, 0.092, -0.186), 'sit': (0.054, -0.125, 7),
        'couch': {'low': (0.003, 0.003, -0.006), 'fore': (0.150, 0.010), 'hind': (-0.152, 0.022), 'neck': -4, 'head': 4, 'tail': 42, 'lids': 0},
    },
    'moose': {
        'body': (0.168, -0.120), 'chest': (0.174, 0.000), 'neck': (0.168, 0.099), 'head': (0.249, 0.123), 'ear': (0.291, 0.136),
        'fore': (0.130, 0.088), 'fore-low': (0.080, 0.058), 'fore-paw': (0.026, 0.070),
        'hind': (0.150, -0.180), 'hind-low': (0.089, -0.158), 'hind-paw': (0.055, -0.215),
        'tail': (0.176, -0.198), 'tail2': (0.112, -0.226), 'tail_long': (0.150, 0.085), 'breast': 0.065, 'rump': (0.030, 0.104, -0.202), 'sit': (0.048, -0.138, 7),
        'couch': {'low': (0.003, 0.003, -0.008), 'fore': (0.140, 0.010), 'hind': (-0.170, 0.022), 'chin': (0.124, 5), 'neck': 34, 'head': -30, 'tail': -30, 'lids': 50},
    },
}
ORDER = ['body', 'chest', 'chest~50', 'neck', 'neck~50', 'neck~99', 'head', 'head~50', 'tail', 'tail2', *[n + '.' + s for s in 'RL' for n in ('ear', 'fore', 'fore-low', 'fore-low~50', 'fore-paw', 'hind', 'hind~33', 'hind~67', 'hind-low', 'hind-paw')], 'lids', 'laid']
UP = {'chest': 'body', 'neck': 'chest', 'head': 'neck', 'tail': 'body', 'tail2': 'tail', 'ear': 'head', 'fore': 'chest', 'fore-low': 'fore', 'fore-paw': 'fore-low', 'hind': 'body', 'hind-low': 'hind', 'hind-paw': 'hind-low', 'lids': 'head'}


class Body:
    """A skin, its joints, and for every corner how much it goes with each bone."""

    def __init__(self, name, path):
        d = dict(np.load(path))
        self.big = (MADE[name]['litres'] / SIZE) ** (1 / 3)
        for k in ('V', 'strap', 'eye', 'ring', 'nose'):
            d[k] = d[k] / self.big
        self.balls = [{**e, 'at': [v / self.big for v in e['at']], 'r': e['r'] / self.big} for e in json.loads(str(d['balls']))]
        self.name, self.V, self.T, self.d, self.own = name, d['V'], d['T'], d, DOGS[name]
        self.E = edges(self.T)
        self.N = normals(self.V, self.T)[0]
        self.J = self.joints()
        self.rig = DogRig(name)
        for b in ORDER:
            of, _, share = b.partition('~')
            root, _, side = of.partition('.')
            up = UP.get(root)
            up = None if up is None else up + '.' + side if side and up + '.' + side in ORDER else up
            self.rig.bone(b, up, tuple(float(v) for v in self.J.get(of, (0, 0, 0))))
        self.W = self.weights()

    def joints(self):
        """Every joint in the middle of what it is in."""
        bvh, own, out = tree(self.V, self.T), self.own, {}
        for n in ('body', 'chest', 'neck', 'head', 'tail', 'tail2'):
            out[n] = np.array([0, *own[n]])
        for n in ('ear', 'fore', 'fore-low', 'fore-paw', 'hind', 'hind-low', 'hind-paw'):
            y, z = own[n]
            for s, side in ((1, 'L'), (-1, 'R')):
                a = bvh.ray_cast(Vector((s * 0.3, y, z)), Vector((-s, 0, 0)))[0]
                skin = a[0] * s if a else 0.05
                b = bvh.ray_cast(Vector((s * 0.002, y, z)), Vector((s, 0, 0)))[0]
                in_ = b[0] * s if b and b[0] * s < skin - 0.004 else None
                x = (skin + in_) / 2 if in_ is not None and n in ('fore-low', 'fore-paw', 'hind-low', 'hind-paw') else skin - {'ear': 0.012, 'fore': 0.024, 'hind': 0.030}.get(n, 0.013)
                out[n + '.' + side] = np.array([s * x, y, z])
        out['lids'] = np.array(self.balls[0]['at']) * [0, 1, 1]                            # through the middle of both balls
        for n in ('fore', 'fore-low', 'fore-paw', 'hind', 'hind-low', 'hind-paw', 'ear'):  # the same both sides: poses are written once
            x = (out[n + '.L'][0] - out[n + '.R'][0]) / 2
            out[n + '.L'][0], out[n + '.R'][0] = x, -x
        return out

    def between(self, none, all_, soft=3):
        """A field over the skin, 0 where none, 1 where all_, and as even as it can be from one to the other."""
        V, T, n = self.V, self.T, len(self.V)
        if not hasattr(self, 'L'):
            A = np.zeros((n, n))
            for k in range(3):
                i, j, o = T[:, k], T[:, (k + 1) % 3], T[:, (k + 2) % 3]
                a, b = V[i] - V[o], V[j] - V[o]
                c = np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(np.cross(a, b), axis=1), 1e-12), 0.05, 5) / 2
                np.add.at(A, (i, j), -c); np.add.at(A, (j, i), -c)
            A[np.arange(n), np.arange(n)] = -A.sum(axis=1)
            self.L = A
        f = np.nonzero(~(none | all_))[0]
        x = all_.astype(float)
        x[f] = np.linalg.solve(self.L[np.ix_(f, f)] + 1e-9 * np.eye(len(f)), -self.L[np.ix_(f, np.nonzero(all_)[0])].sum(axis=1))
        for _ in range(soft):
            x = 0.5 * x + 0.5 * mean_of(x[:, None], self.E, n)[:, 0]
        return np.clip(x, 0, 1)

    def along(self, start):
        """How far each corner is from start's, along the edges."""
        import heapq
        near = [[] for _ in self.V]
        for (i, j), l in zip(self.E.tolist(), np.linalg.norm(self.V[self.E[:, 0]] - self.V[self.E[:, 1]], axis=1).tolist()):
            near[i].append((j, l)); near[j].append((i, l))
        best, heap = np.full(len(self.V), 9.0), [(0.0, start)]
        best[start] = 0
        while heap:
            d, i = heapq.heappop(heap)
            if d > best[i]:
                continue
            for j, l in near[i]:
                if d + l < best[j]:
                    best[j] = d + l
                    heapq.heappush(heap, (d + l, j))
        return best

    def weights(self):
        V, J, own = self.V, self.J, self.own
        x, y, z = V.T
        at = {b: i for i, b in enumerate(ORDER)}
        W = np.zeros((len(V), len(ORDER)))

        def chain(t, names):
            """t from 0 to 1 over names one after another: each corner between two of them."""
            out = np.zeros_like(W)
            q = np.clip(t, 0, 1) * (len(names) - 1)
            i = np.minimum(q.astype(int), len(names) - 2)
            for k, b in enumerate(names):
                out[:, at[b]] += np.where(i == k, 1 - (q - i), 0) + np.where(i == k - 1, q - i, 0)
            return out
        over = lambda a, b, t: a * (1 - t)[:, None] + b * t[:, None]      # noqa: E731
        ear = np.zeros(len(V), dtype=bool)
        ear[self.T[self.d['ear']].ravel()] = True

        # the trunk, the neck and the head
        spine = ease(-0.085, 0.060, z)
        W = chain(spine, ['body', 'chest~50', 'chest'])
        way = unit(J['head'] - J['neck'])
        up = (V - J['neck']) @ way
        nape = self.between((up < -0.030) | (z < 0.045), up > 0.036)
        W = over(W, chain(np.clip(2 * nape - 1, 0, 1), ['neck~50', 'neck']), np.clip(2 * nape, 0, 1))
        face = unit(np.array([0, 0.42, 0.91]))
        on = (V - J['head']) @ face
        head = self.between((on < -0.026) & ~ear, (on > 0.022) | ear)
        W = over(W, chain(np.clip(2 * head - 1, 0, 1), ['head~50', 'head']), np.clip(2 * head, 0, 1))

        # the ears, by their roots
        for s, side in ((1, 'L'), (-1, 'R')):
            mine = ear & (x * s > 0)
            near = mine.copy()
            for _ in range(3):                                      # its rim and the fold behind it too
                near[self.E[near[self.E[:, 0]], 1]] = True
                near[self.E[near[self.E[:, 1]], 0]] = True
            near &= np.abs(x) > 0.030
            t = self.between(~near, mine & (y < J['ear.L'][1] - 0.022), 4)
            W = over(W, chain(np.ones(len(V)), ['head', 'ear.' + side]), t)

        # the tail, by how far from its tip
        far = self.along(int(z.argmin()))
        long, half = own['tail_long']
        t = ease(long + 0.012, long - 0.030, far) * (z < -0.12)
        W = over(W, chain(ease(half + 0.022, half - 0.022, far), ['tail', 'tail2']), t)
        tail = far < long - 0.01

        # the legs
        for s, side in ((1, 'L'), (-1, 'R')):
            on_side = x * s > 0
            a, b, c = (J[n + '.' + side] for n in ('fore', 'fore-low', 'fore-paw'))
            leg = on_side & (z > 0.02) & (z < 0.14)
            none = ~on_side | (np.abs(x) < 0.012) | (y > a[1] + 0.052) | (z < b[2] - 0.062) | (z > a[2] + 0.052) | (up > 0.004)
            low = leg & (y < own['breast'] - 0.006) & (np.abs(x) > 0.024)
            t = self.between(none & ~low, low)
            d = unit(unit(b - a) + unit(c - b))
            fold = ease(-0.024, 0.022, (V - b) @ d)
            limb = chain(fold, ['fore.' + side, 'fore-low~50.' + side if 'fore-low~50.' + side in at else 'fore-low.' + side + '~50', 'fore-low.' + side])
            limb = over(limb, chain(np.ones(len(V)), ['fore-low.' + side, 'fore-paw.' + side]), ease(c[1] + 0.013, c[1] - 0.011, y))
            W = over(W, limb, ease(0.02, 0.98, t))
            a, b, c = (J[n + '.' + side] for n in ('hind', 'hind-low', 'hind-paw'))
            thigh = unit(b - a)
            down = (V - a) @ thigh
            none = ~on_side | (np.abs(x) < 0.007) | (y > a[1] + 0.045) | (z > b[2] + 0.085) | tail
            low = on_side & (z < -0.09) & ((down > 0.044) | (down > 0.022) & (np.abs(x) > a[0] * s * 0.95)) & (np.abs(x) > 0.016) & ~tail & (z < b[2] + 0.030)
            t = self.between(none & ~low, low)
            d = unit(unit(b - a) + unit(c - b))
            fold = ease(-0.022, 0.022, (V - b) @ d)
            limb = chain(fold, ['hind.' + side, 'hind-low.' + side])
            d = unit(unit(c - b) + np.array([0, -1, 0.2]))
            limb = over(limb, chain(np.ones(len(V)), ['hind-low.' + side, 'hind-paw.' + side]), ease(-0.013, 0.013, (V - c) @ d))
            limb[:, at['hind.' + side]], turned = 0, limb[:, at['hind.' + side]].copy()
            q = np.clip(t, 0, 1)
            hip = chain(q, ['body', 'hind.' + side + '~33', 'hind.' + side + '~67', 'hind.' + side])
            hip[:, at['body']], rest = 0, hip[:, at['body']].copy()
            W = W * (np.where(q > 0, rest * turned + (1 - turned) * (1 - q), 1))[:, None] + hip * turned[:, None] + limb * q[:, None]
        for _ in range(2):
            W = 0.6 * W + 0.4 * mean_of(W, self.E, len(V))
        least = np.sort(W, axis=1)[:, -4][:, None]
        W = np.where(W >= least, W, 0)
        return W / W.sum(axis=1, keepdims=True)

    def posed(self, pose, lift=0.0, V=None, W=None):
        M = self.rig.matrices(pose)
        M = np.stack([np.array(M[b]) for b in ORDER])
        V, W = self.V if V is None else V, self.W if W is None else W
        B = np.einsum('vb,bij->vij', W, M)
        return np.einsum('vij,vj->vi', B[:, :3, :3], V) + B[:, :3, 3] + [0, lift, 0]


def mended(body, P, hold, floor=True, times=60, full=0.985, goal=None):
    """The skin P, bent by its bones, brought as near as it goes to its own standing shape, every part of it only turned (as rigid as possible); hold: how much each corner stays where P has it.
    Creases open into folds, and it is filled from within until it has its flesh again (full: the share of it). Nothing goes under the ground."""
    V, T, n = body.V, body.T, len(body.V)
    body.between(np.arange(n) == 0, np.arange(n) == 1, 0)
    A = body.L
    i, j = np.nonzero(np.triu(A, 1))
    w = -A[i, j]
    e = V[i] - V[j]
    H = hold.copy()
    X, goal = P.copy(), P if goal is None else goal
    if floor:
        goal = np.stack([goal[:, 0], np.maximum(goal[:, 1], 0.0003), goal[:, 2]], axis=1)
    press, whole = 0.0, volume(V, T) * full
    under = np.zeros(n, dtype=bool)
    solver = None
    for turn in range(times):
        d = X[i] - X[j]
        S = np.zeros((n, 3, 3))
        o = (w[:, None] * e)[:, :, None] * d[:, None, :]
        np.add.at(S, i, o); np.add.at(S, j, o)
        U, _, Vt = np.linalg.svd(S)
        R = np.einsum('nji,nkj->nik', Vt, U)
        bad = np.linalg.det(R) < 0
        Vt[bad, 2] *= -1
        R = np.einsum('nji,nkj->nik', Vt, U)
        b = np.zeros((n, 3))
        t = w[:, None] * 0.5 * np.einsum('nij,nj->ni', R[i] + R[j], e)
        np.add.at(b, i, t); np.add.at(b, j, -t)
        now = floor & (X[:, 1] < 0.0004) | under
        if solver is None or (now != under).any():
            under = now
            solver = np.linalg.inv(A + np.diag(H + np.where(under, 6.0, 0)))
        b += H[:, None] * goal
        press = max(0.0, press + 10 * (1 - volume(X, T) / whole))
        f = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]) / 6
        for k in range(3):
            np.add.at(b, T[:, k], press * f)
        lay = X.copy(); lay[:, 1] = 0.0005
        b += np.where(under, 6.0, 0)[:, None] * lay
        X = solver @ b
    return X


def fixed(names):
    """The share of a bone goes behind its whole name: 'fore-low.L~50'."""
    out = []
    for n in names:
        stem, dot, side = n.partition('.')
        of, tilde, share = stem.partition('~')
        out.append(of + dot + side + tilde + share if dot and tilde else n)
    return out


ORDER = fixed(ORDER)


FOLD = 0.50                                                 # radians: the swing of a leg at a walk; it folds no further at a run


def solved(body, pose, lift, goals, free, free_lift=True, stiff=0.01):
    """The pose with the joints of free turned, and the root let up or down, until the spots of goals are where they are wanted: [(bone, spot at rest, where to, weight each way)]."""
    r = body.rig
    x = np.array([pose.get(b, (0, 0, 0))[k] for b, k in free] + ([lift * 1000] if free_lift else []), dtype=float)
    start = x.copy()

    def put(v):
        out = {b: list(a) for b, a in pose.items()}
        for (b, k), a in zip(free, v):
            out.setdefault(b, [0, 0, 0])[k] = float(a)
        return out

    def off(v):
        W = r.matrices(put(v))
        up = v[-1] / 1000 if free_lift else lift
        miss = [(((np.array(W[b]) @ np.array([*p, 1.0]))[:3] + [0, up, 0] - np.array(to)) * 300 * np.array(w)) for b, p, to, w in goals]
        return np.concatenate([*miss, (v - start) * stiff])
    lam, now = 1.0, off(x)
    for _ in range(120):
        A = np.stack([(off(x + d) - now) / 0.5 for d in np.eye(len(x)) * 0.5], axis=1)
        dx = np.clip(np.linalg.solve(A.T @ A + lam * 1e-3 * np.eye(len(x)), -A.T @ now), -12, 12)
        new = off(x + dx)
        x, now, lam = (x + dx, new, lam * 0.5) if new @ new < now @ now else (x, now, min(lam * 3, 1e6))
    print('  SOLVED miss mm', np.abs(now[:3 * len(goals)] / 0.3).max().round(1), 'joints', x.round(1).tolist())
    return {b: tuple(round(float(a), 2) for a in v) for b, v in put(x).items()}, float(x[-1] / 1000) if free_lift else lift


def soles(body, end, side):
    """Two spots under a paw, its heel's and its toes'."""
    V = body.V
    s = 1 if side == 'L' else -1
    m = (V[:, 0] * s > 0) & (V[:, 1] < 0.008) & ((V[:, 2] > 0) == (end == 'fore'))
    z = V[m][:, 2]
    x = V[m][:, 0].mean()
    return np.array([x, 0, np.percentile(z, 12)]), np.array([x, 0, np.percentile(z, 85)])


def stride(step, speed, stand, run, gait):
    """The walk as figures.js has it (beast()), at a moment of its step; gait: how much each of a leg's three joints folds as it comes forward, a share of its swing up to FOLD."""
    fast = min(max(0.25 + speed / 8, 0), 1)
    swing = 0.42 + 0.4 * min(max(speed / 6, 0), 1)
    t = min(max((fast - 0.55) / 0.35, 0), 1)
    bound = t * t * (3 - 2 * t)
    deg = math.degrees
    out = {b: [(1 - fast) * p + fast * q for p, q in zip(stand.get(b, (0, 0, 0)), run.get(b, (0, 0, 0)))] for b in {*stand, *run}}

    def more(b, a, k=0):
        out.setdefault(b, [0, 0, 0])[k] += deg(a)
    more('body', 0.04 * fast * math.sin(step * 2) + 0.16 * bound * math.sin(step))
    more('chest', -0.22 * bound * math.sin(step + 0.5)); more('chest', 0.05 * fast * math.sin(step) * (1 - bound), 1)
    for end, side, way in (('fore', 'L', 1), ('hind', 'R', 1), ('fore', 'R', -1), ('hind', 'L', -1)):
        beat = step + (math.pi * (1 - bound) if way < 0 else 0) + (bound * 2.4 if end == 'hind' else 0) + (0.35 * bound if side == 'R' else 0)
        more(end + '.' + side, swing * math.sin(beat))
        for joint, share in zip(('.', '-low.', '-paw.'), gait[end]):
            more(end + joint + side, min(swing, FOLD) * share * max(0, math.cos(beat)))
    return out


def folds(body, high=0.016, toes=14):
    """How a leg folds to pass over the ground: its paw so high at the middle of its way, its toes hanging a little. As shares of the swing at a walk, for stride()."""
    out, swing = {}, math.degrees(FOLD)
    for end, start in (('fore', (-60, 118, -45)), ('hind', (-16, 29, 1))):
        a, b = soles(body, end, 'L')
        l = b[2] - a[2]
        names = [end + n + 'L' for n in ('.', '-low.', '-paw.')]
        up = high + l * math.sin(math.radians(toes))
        pose, _ = solved(body, {n: (v, 0, 0) for n, v in zip(names, start)}, 0.0, [(names[2], a, (a[0], up, a[2] - 0.004), (0, 1, 0.5)), (names[2], b, (b[0], high, a[2] - 0.004 + l * math.cos(math.radians(toes))), (0, 1, 0))], [(n, 0) for n in names], free_lift=False, stiff=0.01)
        out[end] = [round(pose[n][0] / swing, 3) for n in names]
    return out


def poses(body, drop=0.0):
    J, own = body.J, body.own
    stand = {b: (0, 0, 0) for b in ('neck', 'head', 'tail', 'tail2', 'ear.L', 'ear.R', 'lids')}
    run = {'neck': (13, 0, 0), 'head': (-10, 0, 0), 'tail': (48, 0, 0), 'tail2': (24, 0, 0), 'ear.L': (18, 0, 12), 'ear.R': (18, 0, -12)}
    # sitting: the rump on the ground, the loin round, the forelegs straight under the shoulder, the hocks down and the hind feet flat beside the belly
    sit = {'body': (-34, 0, 0), 'chest': (20, 0, 0), 'tail': (70, 0, 0), 'tail2': (30, 0, 0)}
    lift = -0.075
    for side in 'LR':
        sit.update({'fore.' + side: (12, 0, 0), 'hind.' + side: (-44, 0, 0), 'hind-low.' + side: (62, 0, 0), 'hind-paw.' + side: (-14, 0, 0)})
    goals, free = [('body', (0, *own['rump'][1:]), (0, -0.004 - drop, 0), (0, 2.5, 0))], [('body', 0), ('chest', 0)]
    for side in 'LR':
        a, b = soles(body, 'fore', side)
        goals += [('fore-paw.' + side, a, (a[0], 0, own['sit'][0]), (0.3, 1, 0.8)), ('fore-paw.' + side, b, (b[0], 0, own['sit'][0] + b[2] - a[2]), (0.3, 1, 0))]
        a, b = soles(body, 'hind', side)
        s = np.sign(a[0])
        lean, l = math.radians(own['sit'][2]), b[2] - a[2]
        goals += [('hind-paw.' + side, a, (a[0] + s * 0.010, 0, own['sit'][1]), (0.3, 1, 0.8)), ('hind-paw.' + side, b, (b[0] + s * 0.016, l * math.sin(lean), own['sit'][1] + l * math.cos(lean)), (0.3, 1, 0.2))]
        free += [(n + '.' + side, 0) for n in ('fore', 'fore-low', 'fore-paw', 'hind', 'hind-low', 'hind-paw')] + [('hind.' + side, 2)]
    sit, lift = solved(body, sit, lift, goals, free, stiff=0.05)
    end = body.V[body.V[:, 2].argmin()]                             # and the tail along the ground behind
    goals = [('tail', J['tail2'], (0, 0.012, 0), (0, 1, 0)), ('tail2', end, (0.02, 0.005, 0), (1, 1, 0)), ('tail2', (J['tail2'] + end) / 2, (0.006, 0.007, 0), (1, 1, 0))]
    sit, _ = solved(body, sit, lift, goals, [('tail', 0), ('tail2', 0), ('tail2', 1)], free_lift=False, stiff=0.02)
    tilt = sit['body'][0] + sit['chest'][0]
    sit.update({'neck': (-16 - tilt, 0, 0), 'head': (14, 0, 0)})
    return {'stand': stand, 'run': run, 'sit': sit}, {'sit': lift}


def sat(body):
    """How much each corner of one that sits stays with its bones: the feet, the head and the breast do; the haunch, the flank and the root of the tail are the skin's own."""
    W, at = body.W, {b: i for i, b in enumerate(ORDER)}
    firm = sum(W[:, at[b]] for b in ORDER if b.split('~')[0].split('.')[0] in ('head', 'neck', 'ear', 'fore', 'fore-low', 'fore-paw', 'hind-paw', 'tail2', 'chest') and '~' not in b)
    knee = sum(W[:, at[b + s]] for b in ('hind.', 'hind-low.') for s in 'LR')
    return 0.004 + 1.5 * ease(0.5, 1.0, firm) + 0.06 * knee


def bend(pts, n=60):
    """A soft line through pts, evenly walked: (spots, how far along each is, its way)."""
    P = np.array(pts, dtype=float)
    k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = np.gradient(P, k, axis=0)
    out = []
    for t in np.linspace(0, k[-1], n * 4):
        i = min(int(np.searchsorted(k, t, side='right')) - 1, len(k) - 2)
        h = k[i + 1] - k[i]
        u = (t - k[i]) / h
        out.append((2 * u**3 - 3 * u**2 + 1) * P[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (3 * u**2 - 2 * u**3) * P[i + 1] + (u**3 - u**2) * h * m[i + 1])
    out = np.array(out)
    k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    s = np.linspace(0, k[-1], n)
    C = np.stack([np.interp(s, k, out[:, j]) for j in range(3)], axis=1)
    return C, s, unit(np.gradient(C, s, axis=0))


def curled(body):
    """One asleep in a ring, on its hip and its elbow, its nose at the root of its tail and the tail round its nose. Its spine is laid along the ring, its left side in."""
    V, W, J, own = body.V, body.W, body.J, body.own['curl']
    at = {b: i for i, b in enumerate(ORDER)}
    part = lambda *roots: sum(W[:, i] for b, i in at.items() if b.split('~')[0].split('.')[0] in roots)      # noqa: E731
    Q = body.posed({b + '.' + side: (a, 0, own['under'].get(b + '.' + side, 0)) for side in 'LR' for b, a in own['legs'].items()})

    def frames(T, U):
        T = unit(T)
        X = unit(np.cross(U, T))
        return np.stack([X, np.cross(T, X), T], axis=2)

    def look(s, S, A):
        return np.stack([np.interp(s, S, A[..., j]) for j in range(A.shape[-1])], axis=-1)
    # as it stands: the middle line from the rump up the neck to the head's joint
    C0, S, T0 = bend([(0, 0.158, -0.235), (0, 0.158, -0.120), (0, 0.147, -0.020), (0, 0.150, 0.050), J['neck'] + [0, 0.006, 0.004], J['head']])
    w = ease(S[-1] - 0.110, S[-1], S)[:, None]             # the head looks ahead, whatever way the neck goes up to it
    F0 = frames(T0 * (1 - w) + np.array([0, -0.10, 1.0]) * w, np.array([0, 1.0, 0]))
    # where each corner is on it: what is the head's or an ear's at its end, what is a leg's where the leg goes in
    near = np.linalg.norm(V[:, None] - C0[None], axis=2).argmin(axis=1)
    s = S[near]
    top = S[-1]
    trunk = ease(0.0, 0.9, part('chest', 'body', 'tail', 'tail2', 'neck'))
    head = part('head', 'ear', 'lids')
    s = s * (1 - head) + top * head
    of = lambda p: S[np.linalg.norm(C0 - p, axis=1).argmin()]      # noqa: E731
    for limb, root in ((part('fore', 'fore-low', 'fore-paw'), of(np.array([0, 0.15, J['fore.L'][2]- 0.010]))), (part('hind', 'hind-low', 'hind-paw'), of(np.array([0, 0.158, J['hind.L'][2] + 0.010])))):
        s = s * (1 - limb) + root * limb
    for _ in range(12):
        s = 0.5 * s + 0.5 * mean_of(s[:, None], body.E, len(V))[:, 0]
    s = np.where(head > 0.9, top, s)
    # the ring: a, degrees round it, is nought where the root bone is, and the root bone stays where it stood
    knots = np.array([S[0], of(np.array([0, 0.158, -0.120])), of(np.array([0, 0.150, 0.050])), of(J['neck']), top])
    row = lambda k: np.interp(S, knots, own[k])      # noqa: E731
    soft_ = lambda v: np.convolve(np.pad(v, 6, mode='edge'), np.ones(13) / 13, mode='valid')      # noqa: E731
    out, up, roll, turn, pitch = (soft_(row(k)) for k in ('out', 'up', 'roll', 'turn', 'pitch'))
    a = np.concatenate([[0], np.cumsum(np.diff(S) / ((out[1:] + out[:-1]) / 2))])
    a = np.degrees(a) - np.degrees(np.interp(knots[1], S, a))
    rad = np.radians
    mid = np.array([np.interp(knots[1], S, out), 0, J['body'][2]])

    def ring(a, out, up):
        return mid + np.stack([-out * np.cos(rad(a)), up, out * np.sin(rad(a))], axis=-1)

    def turned(a, turn, pitch, roll):
        h = rad(a + turn)
        T = np.stack([np.sin(h) * np.cos(rad(pitch)), np.sin(rad(pitch)), np.cos(h) * np.cos(rad(pitch))], axis=-1)
        O = np.stack([-np.cos(h), 0 * h, np.sin(h)], axis=-1)
        return frames(T, np.cos(rad(roll))[..., None] * np.array([0, 1.0, 0]) + np.sin(rad(roll))[..., None] * O)
    C1, F1 = ring(a, out, up), turned(a, turn, pitch, roll)

    def laid(Q, s, S, C0, F0, C1, F1):
        q = np.einsum('nji,nj->ni', look(s, S, F0.reshape(-1, 9)).reshape(-1, 3, 3), Q - look(s, S, C0))
        return np.einsum('nij,nj->ni', look(s, S, F1.reshape(-1, 9)).reshape(-1, 3, 3), q) + look(s, S, C1)
    P = laid(Q, s, S, C0, F0, C1, F1)
    chin = W[:, at['head']] > 0.97
    P[:, 1] += head * (own['chin'] - P[chin, 1].min())                    # the chin on the ground; the ears lie as they fall
    # the tail has a line of its own, on round the ring the other way
    tip = V[V[:, 2].argmin()]
    c0, z, t0 = bend([J['tail'], (0, 0.166, -0.222), (0, J['tail2'][1], J['tail2'][2]), (0, 0.085, -0.240), tip], 40)
    f0 = frames(t0, np.array([0, 0.3, -1.0]))
    n = np.linalg.norm(V[:, None] - c0[None], axis=2).argmin(axis=1)
    go = z / z[-1]
    r = np.interp(go, [0, 0.3, 1], own['tail_out'])
    b = a[0] + own['tail_from'] - np.degrees(np.concatenate([[0], np.cumsum(np.diff(z) / ((r[1:] + r[:-1]) / 2))]))
    c1 = ring(b, r, np.interp(go, [0, 0.35, 1], own['tail_up']))
    f1 = frames(np.gradient(c1, z, axis=0), np.array([0, 1.0, 0]))
    t = ease(0.35, 0.95, part('tail', 'tail2'))[:, None]
    P = P * (1 - t) + laid(V, z[n], z, c0, f0, c1, f1) * t
    hold = 0.006 + 1.5 * ease(0.6, 0.98, part('head', 'lids')) + 0.10 * ease(0.5, 1, part('hind-paw', 'fore-paw')) + 0.35 * t[:, 0] + 0.02 * trunk
    return P, hold, mid


def couched(body):
    """One that lies on its belly: breastbone and elbows down, the forearms ahead, the thighs folded beside it with the hocks on the ground. By its bones; then mended()."""
    J, own, V, W = body.J, body.own['couch'], body.V, body.W
    x, y, z = V.T
    line = np.abs(x) < 0.012
    breast = V[np.where(line & (z > 0.02) & (z < 0.09), y, 9).argmin()]
    loin = V[np.where(line & (z > -0.115) & (z < -0.085), y, 9).argmin()]
    pose = {'body': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (own['neck'], 0, 0), 'head': (own['head'], 0, 0), 'tail': (52, 0, 0), 'tail2': (28, 0, 0)}
    seat = np.array([0, *body.own['rump'][1:]])
    goals = [('chest', breast, (0, own['low'][0], 0), (0, 1, 0)), ('body', loin, (0, own['low'][1], 0), (0, 0.4, 0)), ('body', seat, (0, own['low'][2], 0), (0, 1, 0))]
    free = [('body', 0), ('chest', 0)]
    if 'chin' in own:                                               # laid on somebody
        high, tilt = own['chin']
        m = np.nonzero(line & (W[:, ORDER.index('head')] > 0.95) & (z > body.d['nose'][2] - 0.085) & (z < body.d['nose'][2] - 0.035))[0]
        jaw, nose = V[m[y[m].argmin()]], body.d['nose']
        goals += [('head', jaw, (0, high, 0), (0, 1, 0)), ('head', nose, (0, high + (nose[1] - jaw[1]) * math.cos(math.radians(tilt)) - (nose[2] - jaw[2]) * math.sin(math.radians(tilt)), 0), (0, 1, 0))]
        free += [('neck', 0), ('head', 0)]
    for side, s in (('L', 1), ('R', -1)):
        pose.update({'fore.' + side: (34, 0, s * 4), 'fore-low.' + side: (-96, 0, 0), 'fore-paw.' + side: (58, 0, 0), 'hind.' + side: (-58, 0, s * 14), 'hind-low.' + side: (94, 0, 0), 'hind-paw.' + side: (-92, 0, 0)})
        a, b = soles(body, 'fore', side)
        at, out = own['fore']
        goals += [('fore-paw.' + side, a, (a[0] + s * out, 0.001, at), (0.5, 1, 0.5)), ('fore-paw.' + side, b, (b[0] + s * out, 0.001, at + b[2] - a[2]), (0.5, 1, 0)), ('fore-low.' + side, J['fore-low.' + side], (J['fore-low.' + side][0] + s * out, 0.020, 0), (0.6, 1, 0))]
        a, b = soles(body, 'hind', side)
        at, out = own['hind']
        goals += [('hind-paw.' + side, b, (b[0] + s * out, 0.004, at + b[2] - a[2]), (0.5, 1, 0.5)), ('hind-paw.' + side, J['hind-paw.' + side], (J['hind-paw.' + side][0] + s * out, 0.017, 0), (0.5, 1, 0))]
        free += [(n + '.' + side, 0) for n in ('fore', 'fore-low', 'fore-paw', 'hind', 'hind-low', 'hind-paw')] + [('fore.' + side, 2), ('hind.' + side, 2)]
    pose, lift = solved(body, pose, -breast[1], goals, free, stiff=0.03)
    end = V[z.argmin()]
    s = own['tail']
    way = lambda far, up: J['tail'] * [0, 0, 1] + [far * math.sin(math.radians(s)), up, -far * math.cos(math.radians(s))]      # noqa: E731
    goals = [('tail', J['tail2'], way(0.066, 0.024), (1, 1, 0.4)), ('tail2', end, way(0.150, 0.006), (1, 1, 0.4)), ('tail2', (J['tail2'] + end) / 2, way(0.108, 0.009), (1, 1, 0))]
    pose, _ = solved(body, pose, lift, goals, [('tail', 0), ('tail', 1), ('tail2', 0), ('tail2', 1)], free_lift=False, stiff=0.01)
    pose['lids'] = (own['lids'], 0, 0)
    at = {b: i for i, b in enumerate(ORDER)}
    part = lambda *roots: sum(W[:, i] for b, i in at.items() if b.split('~')[0].split('.')[0] in roots)      # noqa: E731
    hold = 0.008 + 1.5 * ease(0.6, 0.98, part('head', 'lids', 'ear')) + 0.5 * ease(0.6, 1, part('fore-paw', 'hind-paw')) + 0.08 * part('fore-low', 'hind-low') + 0.03 * part('hind') + 0.35 * ease(0.5, 1, part('tail2')) + 0.03 * ease(0.120, 0.170, y)
    return body.posed(pose, lift), hold, pose, lift


def rigid(A, B):
    """The turn and the way that bring spots A onto B."""
    a, b = A.mean(axis=0), B.mean(axis=0)
    U, _, Vt = np.linalg.svd((A - a).T @ (B - b))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    return R, b - R @ a


def lying(body, X):
    """The bones of one that lies as X: its head to the hair where X has it, for its eyes go with that bone; the rest near, so that the way there is short."""
    W, V, J = body.W, body.V, body.J
    at = {b: i for i, b in enumerate(ORDER)}

    def spot(bone, p, much, least=0.6):
        m = W[:, at[bone]] > least
        R, t = rigid(V[m], X[m])
        return (bone, p, R @ p + t, (much,) * 3)
    h = J['head']
    goals = [spot('head', h + np.array(o), 3, 0.98) for o in ((0, 0, 0.12), (0.04, 0.03, 0), (-0.04, 0.03, 0), (0, -0.03, 0.03))]
    goals += [spot('chest', J['chest'] + np.array(o), 0.12) for o in ((0, 0, 0.06), (0.04, -0.03, 0.03), (-0.04, -0.03, 0.03))]
    goals += [spot('body', J['body'] + np.array(o), 0.12) for o in ((0, 0, -0.06), (0.03, 0, -0.03), (-0.03, 0, -0.03))]
    pose = {'body': (0, 0, -40), 'chest': (0, 60, 0), 'neck': (20, 40, 0), 'head': (-20, 40, 0), 'tail': (30, 0, 0), 'tail2': (10, 0, 0)}
    pose.update({b + '.' + side: (a, 0, 0) for side in 'LR' for b, a in body.own['curl']['legs'].items()})
    pose, lift = solved(body, pose, -0.10, goals, [(b, k) for b in ('body', 'chest', 'neck', 'head') for k in range(3)], stiff=0.02)
    free = [('tail', 0), ('tail', 1), ('tail2', 0), ('tail2', 1)] + [(n + '.' + s, k) for s in 'LR' for n, ks in (('fore', (0, 2)), ('fore-low', (0,)), ('fore-paw', (0,)), ('hind', (0, 2)), ('hind-low', (0,)), ('hind-paw', (0,)), ('ear', (0, 2))) for k in ks]
    goals = []
    for n in ('tail', 'tail2'):
        goals.append(spot(n, J[n] + [0, -0.05, -0.01], 0.5, 0.5))
    for s in 'LR':
        for n, o in (('fore-low', (0, -0.03, 0)), ('fore-paw', (0, -0.02, 0.02)), ('hind-low', (0, -0.02, -0.02)), ('hind-paw', (0, -0.04, 0.02)), ('ear', (0, -0.05, 0))):
            goals.append(spot(n + '.' + s, J[n + '.' + s] + np.array(o), 0.4, 0.5))
    pose, lift = solved(body, pose, lift, goals, free, free_lift=False, stiff=0.05)
    pose['lids'] = (96, 0, 0)
    return pose, lift


def shape(body, X, pose, lift, V=None, W=None, T=None):
    """X as an offset of each corner before its bones turn it, and its normal there. Gives (offsets, normals)."""
    V, W, T = (body.V, body.W, body.T) if V is None else (V, W, T)
    M = body.rig.matrices(pose)
    B = np.einsum('vb,bij->vij', W, np.stack([np.array(M[b]) for b in ORDER]))
    back = np.linalg.inv(B[:, :3, :3])
    tight = np.linalg.svd(B[:, :3, :3], compute_uv=False)[:, 2]
    rest = np.einsum('vij,vj->vi', back, X - [0, lift, 0] - B[:, :3, 3])
    print('  SHAPE offset mm, half %.1f, most %.1f; the bones press a corner to %.2f at the least' % (np.median(np.linalg.norm(rest - V, axis=1)) * 1000, np.linalg.norm(rest - V, axis=1).max() * 1000, tight.min()))
    return rest - V, unit(np.einsum('vij,vj->vi', back, normals(X, T)[0]))


def carried(body, P, X):
    """Spots P that lay on the standing skin, where the skin X has taken them."""
    bvh = tree(body.V, body.T)
    out, who = [], []

    def frame(t, V):
        a, b, c = V[body.T[t]]
        n = unit(np.cross(b - a, c - a)); u = unit(b - a)
        return (a + b + c) / 3, np.stack([u, np.cross(n, u), n], axis=1)
    for p in P:
        _, _, t, _ = bvh.find_nearest(Vector(p))
        o, F = frame(t, body.V)
        o1, F1 = frame(t, X)
        out.append(o1 + F1 @ F.T @ (p - o)); who.append(t)
    return np.array(out), np.array(who)


def bearing(body):
    """What bears a resting dog: for each part its corners. Gives (of one that sits, of one that lies on its belly)."""
    V, W, at = body.V, body.W, {b: i for i, b in enumerate(ORDER)}
    x, y, z = V.T
    of = lambda *roots: sum(W[:, i] for b, i in at.items() if b.split('~')[0].split('.')[0] in roots)      # noqa: E731
    sits, lies = {}, {}
    for s, side in ((1, 'L'), (-1, 'R')):
        sits['rump ' + side] = np.nonzero((x * s > 0.012) & (z < -0.15) & (y > body.J['hind-low.L'][1] - 0.016) & (W[:, at['tail']] < 0.3))[0]
        lies['elbow ' + side] = np.nonzero((x * s > 0.02) & (of('fore', 'fore-low') > 0.5) & (z > 0))[0]
        lies['rump ' + side] = sits['rump ' + side]
        lies['hock ' + side] = np.nonzero((x * s > 0.02) & (z < -0.12) & (of('hind-low', 'hind-paw') > 0.5))[0]
    lies['belly'] = np.nonzero((np.abs(x) < 0.03) & (z < -0.03) & (z > -0.12) & (y < body.J['body'][1]))[0]
    return sits, lies


def set_down(body, X, hold, spots, goal=None):
    """X with the lowest spot of each of those parts on the ground, what is round it going along."""
    goal = (X if goal is None else goal).copy()
    for _ in range(6):
        up = {n: X[m, 1].min() for n, m in spots.items()}
        if max(up.values()) < 0.0015:
            break
        for n, m in spots.items():
            low = m[X[m, 1].argmin()]
            if up[n] > 0.001:
                near = np.exp(-(np.linalg.norm(body.V - body.V[low], axis=1) / 0.020) ** 2)
                goal = goal + near[:, None] * (X - [0, up[n], 0] - goal)
                hold = np.maximum(hold, 2.5 * near)
        X = mended(body, X, hold, goal=goal)
    print('  SET DOWN', {n: round(float(X[m, 1].min() * 1000), 1) for n, m in spots.items()})
    return X


def grounded(body, sit, lie):
    """Stops the build when what bears a resting dog is off the ground, or anything is under it. In mm."""
    V, W, at = body.V, body.W, {b: i for i, b in enumerate(ORDER)}
    x, y, z = V.T
    on = lambda *b: np.max([W[:, at[n]] for n in b], axis=0) > 0.5      # noqa: E731
    off = {}
    for s, side in ((1, 'L'), (-1, 'R')):
        off['sits, forepaw ' + side] = sit[on('fore-paw.' + side)][:, 1].min()
        off['sits, hind foot ' + side] = sit[on('hind-paw.' + side)][:, 1].min()
        off['sits, rump ' + side] = sit[(x * s > 0.012) & (z < -0.15) & (y > body.J['hind-low.L'][1] - 0.016) & (W[:, at['tail']] < 0.3)][:, 1].min()
    if lie is not None:
        if 'couch' in body.own:
            off.update({'lies, ' + n: lie[m][:, 1].min() for n, m in bearing(body)[1].items()})
            off.update({'lies, paw ' + side: lie[on('fore-paw.' + side)][:, 1].min() for side in 'LR'}, **{'lies, breastbone': lie[(np.abs(x) < 0.02) & (z > 0.02) & (z < 0.09)][:, 1].min()})
        else:
            off['lies, elbow'] = lie[(x < 0) & on('chest', 'fore.R')][:, 1].min()
            off['lies, ribs'] = lie[on('chest~50')][:, 1].min()
            off['lies, haunch'] = lie[(x < 0) & (z < -0.12) & (y > 0.08)][:, 1].min()
    off = {n: v * 1000 for n, v in off.items()}
    low = {'sits, lowest': sit[:, 1].min() * 1000, **({} if lie is None else {'lies, lowest': lie[:, 1].min() * 1000})}
    print('GROUND', body.name, {n: round(float(v), 1) for n, v in {**off, **low}.items()})
    bad = [n for n, v in off.items() if v > (3.0 if n.startswith('lies') else 4.0)] + [n for n, v in low.items() if v < -3.0]
    if bad:
        raise SystemExit(body.name + ' does not rest on the ground: ' + '; '.join('%s %.1f mm' % (n, {**off, **low}[n]) for n in bad))


def main(name, where):
    body = Body(name, os.path.join(where, name + '-skin.npz'))
    used = (body.W > 0.002).sum(axis=1)
    print('BONES', len(ORDER), 'weights a corner, most', used.max(), 'least sum', body.W.sum(axis=1).min().round(3), {b: int((body.W[:, i] > 0.02).sum()) for i, b in enumerate(ORDER)})
    x, y, z = body.V.T
    buttock = [np.nonzero((x * s > 0.012) & (z < -0.15) & (y > body.J['hind-low.L'][1] - 0.016) & (body.W[:, ORDER.index('tail')] < 0.3))[0] for s in (1, -1)]
    drop = 0.0
    for _ in range(5):                                              # as low as it takes for the rump to be on the ground
        P, down = poses(body, drop)
        sat0 = body.posed(P['sit'], down['sit'])
        seat = mended(body, sat0, sat(body))
        gap = np.mean([seat[m, 1].min() for m in buttock])
        print('  RUMP %.1f mm up' % (gap * 1000))
        if gap < 0.003:
            break
        drop += gap
    gait = folds(body)
    out = {'stand': body.posed(P['stand'])}
    for k, speed in (('walk', 0.9), ('trot', 2.0), ('run', 5.0)):
        for i, a in enumerate(np.arange(8) * math.pi / 4):
            out['%s%d' % (k, i)] = body.posed(stride(a, speed, P['stand'], P['run'], gait))
    sits, lies = bearing(body)
    out['sit0'], out['sit'] = sat0, seat if max(seat[m, 1].min() for m in sits.values()) < 0.003 else set_down(body, seat, sat(body), sits, sat0)
    print('MENDED sit, moved %.1f mm at the most, %.2f litres (standing %.2f)' % (np.linalg.norm(out['sit'] - out['sit0'], axis=1).max() * 1000, volume(out['sit'], body.T) * 1000, volume(body.V, body.T) * 1000))
    if 'couch' in body.own:
        out['lie0'], hold, P['lie'], down['lie'] = couched(body)
        out['lie'] = set_down(body, mended(body, out['lie0'], hold), hold, lies, out['lie0'])
        print('MENDED lie, %.2f litres, lowest %.1f mm' % (volume(out['lie'], body.T) * 1000, out['lie'][:, 1].min() * 1000))
    if 'curl' in body.own:
        out['lie0'], hold, mid = curled(body)
        out['lie'] = mended(body, out['lie0'], hold)
        print('MENDED lie, %.2f litres, lowest %.1f mm' % (volume(out['lie'], body.T) * 1000, out['lie'][:, 1].min() * 1000))
    low = {k: float(min(v[:, 1].min() for n, v in out.items() if n[:-1] == k)) for k in ('walk', 'trot', 'run')}
    rise = max(0.0, -low['walk'])                                   # it goes that much higher on its legs, or its paws went into the ground
    print('GAIT', gait, 'lowest mm', {k: round(v * 1000, 1) for k, v in low.items()})
    held = {'sit': (P['sit'], down['sit'], out['sit'])}
    if 'lie' in out:
        if 'curl' in body.own:
            P['lie'], down['lie'] = lying(body, out['lie'])
        held['lie'] = (P['lie'], down['lie'], out['lie'])
    d, offsets = body.d, {}
    strap, st = d['strap'], d['strap_t']
    who = body.T[carried(body, strap, body.V)[1]]
    SW = body.W[who].mean(axis=1)
    SW = np.where(SW >= np.sort(SW, axis=1)[:, -4][:, None], SW, 0); SW /= SW.sum(axis=1, keepdims=True)
    for k, (pose, lift, X) in held.items():
        offsets[k] = (shape(body, X, pose, lift), shape(body, carried(body, strap, X)[0], pose, lift, strap, SW, st))
        out[k] = body.posed(pose, lift, body.V + offsets[k][0][0])       # as the site will have it
    # half the way from one to the other
    mix = lambda a, b, t: {n: [(1 - t) * p + t * q for p, q in zip(a.get(n, (0, 0, 0)), b.get(n, (0, 0, 0)))] for n in {*a, *b}}      # noqa: E731
    for k in held:
        for t in (0.35, 0.7):
            out['%s-%02d' % (k, t * 100)] = body.posed(mix(P['stand'], P[k], t), down[k] * t, body.V + offsets[k][0][0] * t)
    grounded(body, out['sit'], out.get('lie'))
    # where it lies, for its shade: the middle and half the width and length; how fast its legs go round, radians a metre: as far as a paw on the ground is carried back
    lo, hi = (out['lie'] if 'lie' in out else out['stand'])[:, [0, 2]].min(axis=0), (out['lie'] if 'lie' in out else out['stand'])[:, [0, 2]].max(axis=0)
    bed = [round(float(v), 4) for v in (*(lo + hi) / 2, *(hi - lo) / 2)]
    leg = body.J['fore.L'][1]
    pace = round(math.pi / (2 * leg * math.sin(FOLD)) / (1 - 0.55 * 0.375), 2)
    print('BED', bed, 'PACE', pace, 'TOP', round(float(body.V[:, 1].max()), 3))

    def four(W):
        j = np.argsort(-W, axis=1)[:, :4]
        w = np.round(np.take_along_axis(W, j, axis=1) * 255)
        w[:, 0] += 255 - w.sum(axis=1)
        return j.astype(np.uint8), w.astype(np.uint8)
    c, f, big = d['corner'], np.float32, body.big
    j, w = four(body.W)
    skin = {'POSITION': (body.V[c] * big).astype(f), 'NORMAL': body.N[c].astype(f), 'TEXCOORD_0': d['sheet_at'].astype(f), 'JOINTS_0': j[c], 'WEIGHTS_0': w[c], 'indices': d['index']}
    j, w = four(SW)
    collar = {'POSITION': (strap * big).astype(f), 'NORMAL': normals(strap, st)[0].astype(f), 'JOINTS_0': j, 'WEIGHTS_0': w, 'indices': st}
    for k, ((o, n), (so, sn)) in offsets.items():
        skin.update({'_' + k.upper(): (o[c] * big).astype(f), '_' + k.upper() + 'N': n[c].astype(f)})
        collar.update({'_' + k.upper(): (so * big).astype(f), '_' + k.upper() + 'N': sn.astype(f)})
    parent = lambda b: ORDER.index(body.rig.bones[b][0]) if body.rig.bones[b][0] else -1      # noqa: E731
    put_glb(os.path.join(where, name + '-moved.glb'), {'skin': skin, 'collar': collar}, {
        'bones': [[b, parent(b), [round(float(v) * big, 5) for v in body.rig.bones[b][1]]] for b in ORDER],
        'poses': {**{k: {b: [round(float(v), 2) for v in a] for b, a in p.items()} for k, p in P.items()}, 'down': {k: round(v * big, 5) for k, v in down.items()}, 'gait': {**gait, 'most': FOLD, 'rise': round(rise * big, 4)}, 'bed': [round(v * big, 4) for v in bed], 'stride': round(pace / big, 2), 'top': round(float(body.V[:, 1].max()) * big, 4)},
        'eyes': [{'at': [round(v * big, 5) for v in e['at']], 'r': round(e['r'] * big, 5), 'look': e['look']} for e in body.balls], 'sheet': float(d['sheet']), 'collar': {'at': (d['ring'] * big).round(5).tolist(), 'way': d['ring_way'].round(4).tolist()}})
    C = np.array([[.80, .35, .30], [.35, .65, .85], [.45, .80, .45], [.90, .75, .35], [.65, .45, .80], [.95, .60, .70], [.45, .75, .75], [.70, .70, .70]])
    paint = body.W @ np.array([C[i * 5 % 8] * (0.75 + 0.25 * (i % 3) / 2) for i in range(len(ORDER))])
    np.savez(os.path.join(where, name + '-moved.npz'), V=body.V, T=body.T, W=body.W, paint=paint, eye=body.d['eye'], joints=np.array([body.J.get(b.partition('~')[0], (0, 0, 0)) for b in ORDER]), **out)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    main(a[0], a[1])
