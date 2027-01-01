# A tunic: two lengths of wool sewn at the shoulders and the sides, let down over him with his arms out, belted, and left to hang as he takes up his pose.
#   python3.11 tunic.py -- MAKEHUMAN FIGURE.json OUT.npz MESH_MM      not in Blender; make-cloths.sh runs it, look.py draws it;     its measures: measures.py and person.json's "clothes"; what they lean on: solid.py
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])                     # numba and scipy
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import body                                                  # noqa: E402
import cloth                                                 # noqa: E402
from measures import measures                                # noqa: E402
from solid import rests                                      # noqa: E402


def smooth(x, a=0.0, b=1.0):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cut(h, c):
    """The tunic's corners as it lies flat, front over back: (rest, ids[side][row, column] or -1, columns, rows)."""
    nx, body_, ny, deep, slit = round(c['sleeve'] / h), round(c['half'] / h), round(c['long'] / h), round(c['deep'] / h), round(c['slit'] / h)
    ids = np.full((2, ny + 1, 2 * nx + 1), -1, int)
    rest = []
    for side in (0, 1):
        for j in range(ny + 1):
            wide = nx if j <= deep else body_
            for i in range(-wide, wide + 1):
                seam = (j == 0 and abs(i) >= slit) or (j == deep and abs(i) >= body_) or (j >= deep and abs(i) == body_)
                if side and seam:
                    ids[1, j, i + nx] = ids[0, j, i + nx]
                    continue
                ids[side, j, i + nx] = len(rest)
                rest.append((i * h, -j * h, 0.0 if seam else (0.5 if side == 0 else -0.5)))
    return np.array(rest), ids, nx, ny


def sewn(ids):
    """Its threads: neighbours, squares' diagonals, three in a row along each, and the squares themselves with which side each is of."""
    links, runs, across, quads, of = set(), [], set(), [], []
    for side in (0, 1):
        I = ids[side]                                        # noqa: E741
        a, b = I[:, :-1], I[:, 1:]
        ok = (a >= 0) & (b >= 0)
        links |= set(map(tuple, np.sort(np.stack([a[ok], b[ok]], 1), 1).tolist()))
        a, b = I[:-1], I[1:]
        ok = (a >= 0) & (b >= 0)
        links |= set(map(tuple, np.sort(np.stack([a[ok], b[ok]], 1), 1).tolist()))
        a, b, c = I[:, :-2], I[:, 1:-1], I[:, 2:]
        ok = (a >= 0) & (b >= 0) & (c >= 0)
        runs.append(np.stack([a[ok], b[ok], c[ok]], 1))
        a, b, c = I[:-2], I[1:-1], I[2:]
        ok = (a >= 0) & (b >= 0) & (c >= 0)
        runs.append(np.stack([a[ok], b[ok], c[ok]], 1))
        q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1)
        ok = (q >= 0).all(-1)
        q = q[ok]
        across |= set(map(tuple, np.sort(q[:, [0, 2]], 1).tolist())) | set(map(tuple, np.sort(q[:, [1, 3]], 1).tolist()))
        quads.append(q if side == 0 else q[:, ::-1])
        of.append(np.full(len(q), side))
    # over the shoulder and round the sides
    F, K = ids
    top = [(F[1, i], F[0, i], K[1, i]) for i in range(F.shape[1]) if F[0, i] >= 0 and F[0, i] == K[0, i]]
    ends = [(F[j, i + s], F[j, i], K[j, i + s]) for j in range(F.shape[0]) for i, s in [(np.flatnonzero(F[j] >= 0)[0], 1), (np.flatnonzero(F[j] >= 0)[-1], -1)] if F[j, i] == K[j, i] and j > 0]
    runs.append(np.array(top + ends))
    return np.array(sorted(links)), np.concatenate(runs), np.array(sorted(across)), np.concatenate(quads), np.concatenate(of)


def round_(V, trunk, y, tall=0.035, m=180):
    """How far his skin is from his middle at height y, m ways round from the front to his left; and the middle."""
    near = np.abs(V[:, 1] - y) < tall
    near &= trunk
    P = V[near][:, [0, 2]]
    mid = (P.max(0) + P.min(0)) / 2
    a, r = np.arctan2(P[:, 0] - mid[0], P[:, 1] - mid[1]), np.linalg.norm(P - mid, axis=1)
    g = np.linspace(-math.pi, math.pi, m, endpoint=False)
    o = np.argsort(a)
    far = np.interp(g, a[o], r[o], period=2 * math.pi)
    k = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2)
    return g, np.convolve(np.concatenate([far[-12:], far, far[:12]]), k / k.sum(), 'valid'), mid


def pierced(B, F, on, X, quads):
    """How many of the cloth's squares his arms go through: none, if each comes out at the end of its sleeve."""
    arm, cut_ = B[F[on[F].all(1)]], X[np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])]
    ma, mc = arm.mean(1), cut_.mean(1)
    ra, rc = np.linalg.norm(arm - ma[:, None], axis=2).max(1), np.linalg.norm(cut_ - mc[:, None], axis=2).max(1)
    near = cKDTree(mc).query_ball_point(ma, ra + rc.max())
    i, j = np.repeat(np.arange(len(arm)), [len(n) for n in near]), np.concatenate([np.asarray(n, int) for n in near])

    def through(P, T):
        """Does an edge of the one go through the other?"""
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        hit = np.zeros(len(P), bool)
        for k in range(3):
            o, d = P[:, k], P[:, (k + 1) % 3] - P[:, k]
            p = np.cross(d, e2)
            det = (e1 * p).sum(1)
            f = 1 / np.where(np.abs(det) < 1e-16, np.inf, det)
            s = o - T[:, 0]
            u, q = (s * p).sum(1) * f, np.cross(s, e1)
            v, t = (d * q).sum(1) * f, (e2 * q).sum(1) * f
            hit |= (f != 0) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)
        return hit
    return len(np.unique(j[through(arm[i], cut_[j]) | through(cut_[j], arm[i])] % len(quads)))


def apart(asked, F, faces, W, names, many):
    """"apart": true in person.json's "clothes", for whoever holds an arm against the breast: once the cloth is down it meets each arm, the rest of him and what he leans on one by one (cloth.py's parts), and
    comes out of the fold between them. Not sooner: on its way down a sleeve met so slips up the arm. None: all as one."""
    if not asked:
        return None
    arm = [W[F][..., [names.index(b + n) for b in ('upperarm.', 'forearm.', 'hand.')]].sum(-1).mean(1) > 0.5 for n in 'RL']
    return np.concatenate([np.where(arm[0], 1, np.where(arm[1], 2, 0)), np.full(len(faces), 3)]), np.ones((4, many), bool)


def main(data, figure, out, mm):      # mm 0: only say the way his arms go
    h = float(mm) / 1000
    fig = json.load(open(figure))
    keys = 13
    # he bends his arms while they are out from his sides, and lets them down after: the other way round a hand took the cloth with it
    poses = [body.posed(data, fig, clear=100 * (1 - float(smooth(t, 0.35, 1))), share=float(smooth(t, 0, 0.6))) for t in np.linspace(0, 1, keys)]
    F = cloth.tris(np.array(poses[-1]['F']))
    names = poses[0]['names']
    trunk = poses[0]['W'][:, [names.index(b) for b in ('pelvis', 'spine', 'chest')]].sum(axis=1) > 0.95      # no hand of his that is near
    trunk[13380:] = False
    at = [p['V'] for p in poses]
    spot = lambda p, b: (p['bones'][b] @ [*p['head'][b], 1])[:3].round(2).tolist()      # noqa: E731
    for i, p in enumerate(poses):
        print('PATH', i, *[spot(p, b) for b in ('upperarm01.R', 'lowerarm01.R', 'wrist.R', 'lowerarm01.L', 'wrist.L')])
    J, straight = [{b: (p['bones'][b] @ [*p['head'][b], 1])[:3] for b in ('upperarm01.L', 'upperarm01.R', 'upperleg01.L', 'upperleg01.R', 'lowerarm01.L', 'neck01')} for p in (poses[-1], body.posed(data, fig, share=0))]
    size, broad, c, _ = measures(fig['person'], J, straight)
    stone, faces, off = rests(fig['person'])
    round_him = np.concatenate([F, faces + len(at[0])])       # he and what he leans on
    print('MEASURES', round(size, 4), round(broad, 4), {k: round(v, 4) for k, v in c.items()})
    HALF, SLEEVE, DEEP, SLIT, AT, NECK = (c[k] for k in ('half', 'sleeve', 'deep', 'slit', 'at', 'neck'))      # noqa: N806
    fine = min(1.0, size)                                     # a child's cloth is woven finer by as much as they are smaller, or an arm goes between two threads
    h *= fine
    begin, long, cinch = 26, int(c['lowered']), 24
    if mm == '0':
        return

    def collider(f):
        k = np.clip((f - begin) / long, 0, 1) * (keys - 1)
        i = min(int(k), keys - 2)
        return np.concatenate([at[i] + (at[i + 1] - at[i]) * (k - i), stone + off * (1 - float(smooth(f / begin)))]), round_him
    rest, ids, nx, ny = cut(h, c)
    links, runs, across, quads, of = sewn(ids)
    low = at[0]
    top = max(low[(np.abs(low[:, 0]) > 0.16 * broad) & (np.abs(low[:, 0]) < 0.24 * broad), 1].max(), 1.47 * size) + 0.012
    X = rest.copy()
    X[:, 1] += top
    thin = smooth(np.minimum(np.where(np.abs(rest[:, 0]) > HALF, DEEP + rest[:, 1], HALF - np.abs(rest[:, 0])), 9), 0, 0.10)
    over = smooth(-rest[:, 1], 0, 0.10)
    X[:, 2] = np.sign(rest[:, 2]) * (0.155 * broad * np.minimum(thin, 1) * np.where(np.abs(rest[:, 0]) < SLIT, np.maximum(over, 0.55), over)) + 0.012
    # its sleeves begin round his arms, wherever those are: a sleeve laid beside one hung beside it ever after
    ARM = {n: poses[0]['W'][:, [names.index(b + n) for b in ('upperarm.', 'forearm.', 'hand.')]].sum(axis=1) > 0.5 for n in 'RL'}
    for n, g in (('R', -1), ('L', 1)):
        ARM[n][13380:] = False
        A = low[ARM[n] & (low[:, 0] * g > 0.19 * broad)]     # the forearm too: by the elbow the upper arm has only its underside, and the hem began within the arm
        xs = np.arange(0.20 * broad, SLEEVE + 0.03, 0.015)
        near = [A[np.abs(A[:, 0] * g - x) < 0.02] for x in xs]
        mid, tall, half = np.array([[(a[:, 2].max() + a[:, 2].min()) / 2, a[:, 1].max(), (a[:, 2].max() - a[:, 2].min()) / 2] for a in near if len(a)]).T
        xs = xs[[len(a) > 0 for a in near]]
        ax = X[:, 0] * g
        k = smooth(ax, 0.14 * broad, 0.22 * broad)
        X[:, 1] += k * (np.interp(ax, xs, tall) + 0.016 - top)
        full = smooth(-rest[:, 1], 0, 0.035) * np.where(ax > HALF, smooth(DEEP + rest[:, 1], 0, 0.05), 1)
        X[:, 2] = X[:, 2] * (1 - k) + k * (np.interp(ax, xs, mid) + np.sign(rest[:, 2]) * (np.interp(ax, xs, half) + 0.014) * full)
        print('SLEEVE', n, 'arm at', xs[[0, -1]].round(2), 'middle', mid[[0, -1]].round(3), 'top', tall[[0, -1]].round(3), 'elbow', (poses[0]['bones']['lowerarm01.' + n] @ [*poses[0]['head']['lowerarm01.' + n], 1])[:3].round(3), 'pierced', pierced(low, F, ARM[n], X, quads))
    print('TUNIC', len(X), 'corners', len(quads), 'squares')
    parts = apart(fig['person'].get('clothes', {}).get('apart'), F, faces, poses[0]['W'], names, len(rest))
    s = cloth.Sheet(X, rest, links, runs, across, h, weight=0.24, bend=float(os.environ.get('BEND', 1.2e-5)), skew=9e-3)
    # the belt: three threads round him drawn in to his waist, their slack in small pleats, no two alike
    rows = [round(c['belt'] / h) + k for k in range(-round(0.012 / h), round(0.012 / h) + 1)]
    less = lambda i: -round(0.035 / h * math.cos(math.pi * i * h / (2 * HALF)) ** 2)      # noqa: E731    how much nearer the shoulder it is tied in front
    ring = [np.concatenate([[ids[0, j + less(i), nx + i] for i in range(-round(HALF / h), round(HALF / h) + 1)], ids[1, j, nx - round(HALF / h) + 1:nx + round(HALF / h)][::-1]]) for j in rows]
    m = len(ring[0])
    u = np.arange(m) / m
    q = np.random.default_rng(11)
    drift = sum(q.uniform(0.4, 1) * np.sin(2 * math.pi * (k * u + q.random())) / k for k in (2, 3, 5, 7)) * 0.022
    phase = 40 * (u + sum(q.uniform(0.5, 1) * np.sin(2 * math.pi * (k * u + q.random())) / k for k in (3, 4, 9)) * 0.045)
    fold = 0.5 - 0.5 * np.cos(2 * math.pi * phase)
    deep = 0.0030 + 0.0170 * (0.5 + 0.5 * np.sin(2 * math.pi * (5 * u + 0.3))) * (0.65 + 0.6 * np.interp(u, np.linspace(0, 1, 34), q.random(34)))
    turn = 2 * math.pi * (u + drift) - 2 * math.pi * HALF / (4 * HALF)      # from his right side over the front to his left and round
    # the ends of the slit, and a hand's breadth of the seam beyond each, drawn in to his neck before he moves
    reach = [round(SLIT / h) + k for k in range(round(0.10 * broad / h) + 1)]
    ends = np.array([ids[0, 0, nx + g * i] for g in (-1, 1) for i in reach])
    skin = np.flatnonzero(trunk | (poses[0]['W'][:, names.index('neck')] > 0.3))
    skin = skin[skin < 13380]
    aim = []
    for g in (-1, 1):
        for k in range(len(reach)):
            near = skin[np.abs(low[skin, 0] - g * (NECK + k * h * 0.6)) < 0.007]
            aim.append(near[low[near, 1].argmax()])
    pin = np.concatenate([*ring, ends])
    # and the middle of its edge led to the pit of his throat, behind to his nape, and let go there
    SIDE = range(-round(0.032 * broad / h), round(0.032 * broad / h) + 1, 2)      # noqa: N806
    NAPES = range(-round(0.056 * broad / h), round(0.056 * broad / h) + 1, 2)      # noqa: N806
    downs = [round(d * size / h) for d in (0, 0.055, 0.11, 0.165, 0.22)]
    mid = np.array([ids[0, j, nx + i] for j in downs for i in SIDE] + [ids[1, 0, nx + i] for i in NAPES])
    behind = skin[(np.abs(low[skin, 0]) < 0.075 * broad) & (low[skin, 2] < 0)]
    front, back = [skin[(np.abs(low[skin, 0]) < 0.012) & ((low[skin, 2] > 0.02) if side == 0 else (low[skin, 2] < 0))] for side in (0, 1)]
    lead = np.array([front[np.abs(low[front, 1] - c['throat'] + j * h * 0.70).argmin()] for j in downs for _ in SIDE] + [behind[np.hypot(low[behind, 0] - i * h, low[behind, 1] - c['nape'] - 0.020 * (i * h / NECK) ** 2).argmin()] for i in NAPES])
    away = np.array([[i * h * 0.85, 0.40 * (i * h) ** 2 / 0.05, 0.008 - 0.9 * (i * h) ** 2 / 0.09] for _ in downs for i in SIDE] + [[0, 0, -0.008] for _ in NAPES])
    print('LED', low[lead[::len(SIDE)]].round(3).tolist())
    start = {'ends': s.X[ends].copy(), 'mid': s.X[mid].copy()}

    def belt(f):
        t = f - begin - long
        if f % 12 == 0 and f <= begin + long + cinch and f not in start:
            start[f] = [pierced(collider(f)[0], F, ARM[n], s.X, quads) for n in 'RL']
            print('ARMS', f, *start[f], flush=True)
        V, _ = collider(f)
        k = float(smooth(f / 22))
        held = start['ends'] * (1 - k) + (V[aim] + np.array([[0, 0.006 + 0.007 * (i % 4 // 2) * (i > 2), 0.004] for _ in (-1, 1) for i in range(len(reach))])) * k
        k = float(smooth(f / 40))
        led = start['mid'] * (1 - k) + (V[lead] + away) * k
        hold = 0.25 - 0.20 * float(smooth(t, cinch, cinch + 30))
        if t < 0:
            return np.concatenate([pin, mid]), np.concatenate([np.zeros((len(pin) - len(ends), 3)), held, led]), np.concatenate([np.zeros(len(pin) - len(ends)), np.full(len(ends), 0.6), np.full(len(mid), hold)])
        if 'X' not in start:
            start['X'] = s.X[pin[:-len(ends)]].copy()
        g, r, axis = round_(V[:len(trunk)], trunk, AT)
        goal = []
        for j in rows:
            a = (turn + math.pi) % (2 * math.pi) - math.pi
            rr = np.interp(a, np.append(g, math.pi), np.append(r, r[0])) + 0.006 + deep * fold
            goal.append(np.stack([axis[0] + np.sin(a) * rr, AT - (j - rows[len(rows) // 2]) * h * 0.95 - 0.012 * np.cos(a), axis[1] + np.cos(a) * rr], 1))
        k = float(smooth(t / cinch))
        return np.concatenate([pin, mid]), np.concatenate([start['X'] * (1 - k) + np.concatenate(goal) * k, held, led]), np.concatenate([np.full(len(start['X']), 0.35 if k < 1 else 1.0), np.full(len(ends), 0.6), np.full(len(mid), hold)])
    # the parts of it that lie on his shoulders hold on, or it slides to one side as he lifts an arm
    grip = 0.08 + 0.47 * smooth(np.hypot(np.maximum(np.abs(rest[:, 0]) - SLIT, 0), rest[:, 1]), 0.05, 0.16)      # about the neck it slides
    s.run(begin + long + cinch, collider, belt, lift=0.0045 * fine, mu=grip, say=15, steps=30)
    after = begin + long + cinch
    s.run(140, lambda f: collider(f + after), lambda f: belt(f + after), lift=0.0045 * fine, mu=0.55, say=15, steps=30, damp=0.994, parts=parts)
    # and as it hangs at the other end of what he does with his right hand as he talks: near.js goes between the two
    X = s.X.copy()
    told = body.posed(data, fig, act=1.0)['V']
    if parts:                                                 # his skin as the page moves it: a shoulder that is part arm, part breast lies up to 2 cm elsewhere there
        held, then = body.town_bones(fig), body.town_bones(fig, 1.0)
        go = np.stack([then[b[0]] @ np.linalg.inv(held[b[0]]) for b in fig['bones']])
        told = np.einsum('ij,jkl,il->ik', poses[-1]['W'], go, np.c_[at[-1], np.ones(len(at[-1]))])[:, :3]
    rise = lambda f: at[-1] + (told - at[-1]) * float(smooth(f / 45))      # noqa: E731
    pinned = belt(9999)
    s.run(110, lambda f: (np.concatenate([rise(f), stone]), round_him), lambda f: pinned, lift=0.0045 * fine, mu=0.45, say=15, steps=30, damp=0.998, parts=parts)
    done, s.X = s.X, X
    for n in 'RL':
        print('PIERCED', n, pierced(at[-1], F, ARM[n], X, quads), 'and as he talks', pierced(told, F, ARM[n], done, quads))
    np.savez_compressed(out, act=done, X=s.X, rest=rest, quads=quads, of=of, ids=ids, nx=nx, h=h, pin=pin, cut=json.dumps(c), stone=stone, faces=faces)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
