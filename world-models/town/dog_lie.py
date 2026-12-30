# A dog that lies, from a body made lying: a skin of its own, which takes the place of the standing one (dog_body.py) while the dog lies.
#   blender --background --factory-startup --python dog_lie.py -- NAME SOURCE.glb OUT
# Writes OUT/<name>-lying-skin.glb and .npz: at true size, all that bears it on the ground, cut for a sheet of its own along where it lies, and with the few bones that still move:
#   laid      all of it; the breath in its ribs is an offset (_SIT, as far as it goes)
#   head, ear.L, ear.R, tail, lids
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402

import dog_body as made                                     # noqa: E402
from dog_body import DOGS as STANDS, SIZE, ease, edges, filled, load, mean_smooth, normals, packed, put_glb, smooth, soft, strapped, stretch, thinned, tidied, tree, unit, unwelded, unwrapped, volume, way      # noqa: E402

BONES = ['laid', 'head', 'ear.L', 'ear.R', 'tail', 'lids']
# In metres, in the source's own frame at true size, its lowest spot on the ground and its middle at nought.
# scale: metres to one of its units, by the head of the standing one laid on this one's; nose, look, up: the head's place and frame; sooth: lumps, each a spot and how far round it;
# bears: what is on the ground, each a spot (across, ahead) and how far round it; paws: where toes are, the same way; turn, shift: from there to where the standing one's middle is;
# tail: from where to where its end moves; breath: the middle of the ribs; lids: how far they are shut, in the shape itself for one asleep; looks: its head turns to who comes
DOGS = {
    'poppy': {
        'scale': 0.183, 'nose': (-0.0381, 0.0266, 0.1328), 'look': (0.56, -0.39, 0.73), 'up': (-0.11, 0.84, 0.53), 'under_wide': 0.0125, 'tris': 5000, 'litres': 5.0, 'lids': 96,
        'paws': ((0.012, 0.074, 0.030), (-0.010, 0.040, 0.026), (-0.022, 0.056, 0.022)),
        'sooth': [((-0.0413, 0.0560, 0.0834), 0.013), ((-0.0903, 0.0466, 0.1148), 0.011)],
        'bears': {'chin': (-0.055, 0.118, 0.020), 'forearm': (-0.100, 0.018, 0.022), 'ribs': (-0.050, -0.070, 0.035), 'haunch': (0.095, -0.040, 0.035), 'hind foot': (0.020, 0.074, 0.022), 'tail': (0.095, 0.070, 0.022)},
        'turn': 90, 'shift': (0.040, -0.040), 'tail': ((0.120, 0.022, 0.058), (0.055, 0.016, 0.078)), 'breath': (-0.045, 0.075, -0.060),
    },
}


def main(name, source, out):
    own, stands = DOGS[name], STANDS[name]
    V, T, uv, px = load(source)
    V = V * own['scale']
    V[:, 1] -= V[:, 1].min()
    V[:, [0, 2]] -= (V[:, [0, 2]].min(axis=0) + V[:, [0, 2]].max(axis=0)) / 2
    print('SIZE', np.ptp(V, axis=0).round(3), '%.2f litres' % (volume(V, T) * 1000))
    h, w = px.shape[:2]
    spots = np.concatenate([uv.mean(axis=1, keepdims=True), 0.5 * uv + 0.5 * uv.mean(axis=1, keepdims=True)], axis=1)
    tone = px[(spots[..., 1] * h).astype(int).clip(0, h - 1), (spots[..., 0] * w).astype(int).clip(0, w - 1)].mean(axis=1)
    V, T = unwelded(V, T)
    tone = np.concatenate([tone, np.tile(tone.mean(axis=0), (len(T) - len(tone), 1))])
    E = edges(T)
    nose, look = np.array(own['nose']), unit(np.array(own['look']))
    left = unit(np.cross(own['up'], look))
    H = np.stack([left, np.cross(look, left), look], axis=1)       # the head's frame: to its left, up, ahead
    inhead = lambda P: (P - nose) @ H                              # noqa: E731

    # the strap: its plane, and the skin under it as if it had not been there
    mid, area = V[T].mean(axis=1), normals(V, T)[2]
    q = inhead(mid)
    band = stands['strap'](tone) & (q[:, 2] < -0.07) & (np.linalg.norm(q, axis=1) < 0.26)
    c = np.median(mid[band], axis=0)
    for _ in range(8):
        P = mid[band]
        n = np.linalg.svd(P - c, full_matrices=False)[2][2]
        n = n * np.sign(n @ (nose - c))
        band = band & (np.abs((mid - c) @ n) < 0.010)
        c = np.average(mid[band], axis=0, weights=area[band])
    x = unit(np.cross(n, [0.31, 0.2, 0.93])); y = np.cross(n, x)      # only an arc of it is seen: its middle is the circle's
    P = np.stack([(mid[band] - c) @ x, (mid[band] - c) @ y], axis=1)
    a = np.linalg.lstsq(np.concatenate([2 * P, np.ones((len(P), 1))], axis=1), (P ** 2).sum(axis=1), rcond=None)[0]
    c = c + a[0] * x + a[1] * y
    print('CIRCLE %.1f mm' % (math.sqrt(a[2] + a[0] ** 2 + a[1] ** 2) * 1000))
    far = lambda P: ((P - c) @ n, np.linalg.norm(P - c - ((P - c) @ n)[:, None] * n, axis=1))      # noqa: E731
    print('STRAP', int(band.sum()), 'faces at', c.round(4), 'way', n.round(3), 'round', np.percentile(far(mid[band])[1], [5, 95]).round(3))
    q, r = far(V)
    under = (np.abs(q) < own['under_wide']) & (r < 0.085)
    V = filled(V, E, under)
    V = smooth(V, E, np.where(under, 1.0, 0.0), 4)
    for p, wide in own['sooth']:
        lump = np.linalg.norm(V - np.array(p), axis=1) < wide
        V = V + (mean_smooth(V, E, 14) - V) * soft(lump, E, 3)[:, None]
    shape = V.copy()
    # the weave out of it: the head stays where it is, the rest within half a millimetre
    neck = far(V)[0]
    V = smooth(V, E, np.ones(len(V)), 10)
    off, most = V - shape, 0.00022 + 0.00028 * ease(0.026, 0.010, neck)
    V = shape + off * np.minimum(1, most / np.maximum(np.linalg.norm(off, axis=1), 1e-9))[:, None]

    # on the ground: level by what bears it, and what is still off it let down
    def low(V):
        out = {}
        for k, (x, z, wide) in own['bears'].items():
            m = np.nonzero(np.linalg.norm(V[:, [0, 2]] - [x, z], axis=1) < wide)[0]
            out[k] = m[V[m, 1].argmin()]
        return out
    print('LOW mm', {k: round(float(V[i, 1] * 1000), 1) for k, i in low(V).items()})
    R0 = np.eye(3)
    for _ in range(4):
        P = V[list(low(V).values())]
        a, b, _ = np.linalg.lstsq(np.stack([P[:, 0], P[:, 2], np.ones(len(P))], axis=1), P[:, 1], rcond=None)[0]
        up = unit(np.array([-a, 1, -b]))
        x = unit(np.cross(up, [0, 0, 1.0]))
        R = np.stack([x, up, np.cross(x, up)])
        turn = lambda P: P @ R.T                                   # noqa: E731, B023
        V, c, n, nose, H, R0 = turn(V), turn(c), turn(n), turn(nose), turn(H.T).T, R @ R0
        drop = np.median(V[list(low(V).values()), 1])
        V[:, 1] -= drop; c[1] -= drop; nose[1] -= drop
    print('TILTED to', up.round(3), 'LOW mm', {k: round(float(V[i, 1] * 1000), 1) for k, i in low(V).items()}, 'lowest %.1f' % (V[:, 1].min() * 1000))
    for _ in range(12):
        for k, i in low(V).items():
            V[:, 1] -= V[i, 1] * np.exp(-(np.linalg.norm(V - V[i], axis=1) / 0.032) ** 2) * 0.7
        V[:, 1] = np.where(V[:, 1] < 0, V[:, 1] * 0.3, V[:, 1])
    print('LET DOWN', {k: round(float(V[i, 1] * 1000), 1) for k, i in low(V).items()}, 'lowest %.1f' % (V[:, 1].min() * 1000))
    whole = V.copy(), T

    # fewer triangles, the head and what is thin dearer
    y, back = V[:, 1], inhead(V)
    dface = np.linalg.norm(back - [0, 0, -0.045], axis=1)
    N = normals(V, T)[0]
    dear = 0.36 + 0.30 * ease(0.150, 0.080, dface) + 0.30 * ease(0.062, 0.050, dface)
    for x_, z_, wide in own['paws']:
        dear = np.maximum(dear, 0.62 * ease(wide, wide * 0.8, np.linalg.norm(V[:, [0, 2]] - [x_, z_], axis=1)) * ease(0.050, 0.040, y))
    dear = dear - 0.30 * ease(-0.6, -0.9, N[:, 1]) * ease(0.012, 0.004, y)      # what is on the ground nobody sees
    W, U = thinned(V, T, dear, own['tris'])
    U = tidied(W, U)
    N, F, area = normals(W, U)

    # the hide
    E = edges(U)
    d = np.linalg.norm(W[E[:, 0]] - W[E[:, 1]], axis=1)
    mid, en = W[E].mean(axis=1), unit(N[E].mean(axis=1))
    at = lambda p: int(np.linalg.norm(W - p, axis=1).argmin())     # noqa: E731
    bvh, cut = tree(W, U), set()
    unseen = d * (1 + 6 * (1 + en[:, 1]) ** 2 + 12 * ease(0.004, 0.030, mid[:, 1]))      # the way under it

    def add(path):
        for i, j in zip(path, path[1:]):
            cut.add((min(i, j), max(i, j)))
        return path

    def ringed(p, up, reach, tight=0.0015):
        """Round a limb, where the plane through p cuts it."""
        level = d * (1 + (np.abs((mid - p) @ up) / tight) ** 1.5) + 9.0 * (np.linalg.norm(mid - p, axis=1) > reach)
        x = unit(np.cross(up, [0.31, 0.2, 0.93])); y = np.cross(up, x)
        ring = [at(np.array(bvh.ray_cast(Vector(p), Vector(v), reach)[0])) for v in (x, y, -x, -y)]
        path = []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            path += add(way(W, E, level, a, [b]))
        return path
    neck = ringed(c, n, 0.130)                                       # below, where the throat lies on the breast, it goes round both
    mids = W[U].mean(axis=1)
    q = inhead(mids)
    kind, thin, by = made.eared(W, U, F, bvh, (np.abs(q[:, 0]) > 0.022) & (q[:, 1] > -0.110) & (q[:, 2] < -0.060) & (far(mids)[0] > -0.03) & (np.linalg.norm(q, axis=1) < 0.21), np.sign(q[:, 0]), H[:, 0])
    # what it lies on: a piece of its own
    hang = {}
    for e, v in by.items():
        if len(v) == 2:
            hang.setdefault(v[0], []).append(v[1]); hang.setdefault(v[1], []).append(v[0])
    down = (F[:, 1] < -0.55) & (mids[:, 1] < 0.020) & (far(mids)[0] < -0.004) & (kind == 0)

    def patches(on):
        left_, got = set(np.nonzero(on)[0].tolist()), []
        while left_:
            st = [left_.pop()]
            one = list(st)
            while st:
                for j in hang[st.pop()]:
                    if j in left_:
                        left_.discard(j); st.append(j); one.append(j)
            got.append(one)
        return sorted(got, key=len)
    for _ in range(6):
        k = np.array([sum(down[j] for j in hang[i]) for i in range(len(U))])
        down = np.where(k >= 2, True, np.where(k <= 1, False, down)) & (kind == 0) & (far(mids)[0] < -0.004)
    base = np.zeros(len(U), dtype=bool)
    base[patches(down)[-1]] = True
    for p in patches(~base):
        if len(p) < 40:
            base[p] = True
    kind = np.where(base, 3, kind)
    for e, v in by.items():
        if len(v) == 2 and kind[v[0]] != kind[v[1]]:
            cut.add(e)
    rim = {j for e, v in by.items() if len(v) == 2 and (kind[v[0]] == 3) != (kind[v[1]] == 3) for j in e}
    add(way(W, E, unseen, min(neck, key=lambda i: W[i, 1]), rim))                   # from the strap down to it
    lip = at(nose + H @ np.array([0, -0.017, -0.010]))
    add(way(W, E, unseen, lip, neck))                                               # and along under the jaw
    for i in (1, -1):                                                               # and from each ear, so that the head opens
        ear = {j for e, v in by.items() if len(v) == 2 and (kind[v[0]] in (1, 2)) != (kind[v[1]] in (1, 2)) for j in e if inhead(W[j]) @ [i, 0, 0] > 0}
        add(way(W, E, d, min(neck, key=lambda j: min(np.linalg.norm(W[j] - W[k]) for k in ear)), ear))      # noqa: B023
    for p, up, reach in own.get('rings', []):
        ringed(np.array(p), unit(np.array(up, dtype=float)), reach, 0.004)
    flat = unwrapped(W, U, cut)
    over = far(mids)[0] > 0
    dense = lambda m: (made.EARS if (kind[m] == 1).mean() > 0.5 else made.HEAD) if over[m].mean() > 0.5 else 0.5 if (kind[m] == 3).mean() > 0.5 else 1.0      # noqa: E731
    flat, sheet, of = packed(W, U, flat, dense)
    all_ = range(of.max() + 1)
    S = np.concatenate([stretch(W, U[of == i], flat[of == i])[0] for i in all_])
    turned = sum(min(o.sum(), (~o).sum()) for o in (stretch(W, U[of == i], flat[of == i])[1] for i in all_))
    print('SHEET %.3f m wide; mm a texel at 1024: body %.2f, head %.2f; pieces %s; turned over %d; one on another %.4f; stretch 5%%, half, 95%%: %s, %s' % (
        sheet, sheet / 1.024, sheet / 1.024 / made.HEAD, np.bincount(of).tolist(), turned, made.overlap(flat, 1400), np.percentile(S[:, 1], [5, 50, 95]).round(2), np.percentile(S[:, 0], [5, 50, 95]).round(2)))
    cap = tree(*whole)
    off = np.array([cap.find_nearest(Vector(p))[3] for p in W]) * 1000
    print('OFF the cleaned source mm: half %.2f, 95%% %.2f, most %.2f' % tuple(np.percentile(off, [50, 95, 100])))
    print('SKIN %d corners, %d triangles, %.2f litres, lowest %.1f mm' % (len(W), len(U), volume(W, U) * 1000, W[:, 1].min() * 1000))
    head = far(W)[0] > 0.012
    print('HEAD off the cleaned source mm: 95%% %.2f, most %.2f' % tuple(np.percentile(off[head], [95, 100])))

    # the hair: away from the nose, along the skin; how long by where it is
    n_ = len(W)
    E = edges(U)
    l = np.linalg.norm(W[E[:, 0]] - W[E[:, 1]], axis=1)
    A, B, L = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]]), np.concatenate([l, l])
    gone = np.where(np.arange(n_) == np.linalg.norm(W - nose, axis=1).argmin(), 0.0, 9.0)
    for _ in range(300):
        was = gone.copy()
        np.minimum.at(gone, B, gone[A] + L)
        if (was == gone).all():
            break
    gone = made.mean_smooth(gone[:, None], E, 12)[:, 0]
    a, b, c_ = W[U[:, 0]], W[U[:, 1]], W[U[:, 2]]
    fn = np.cross(b - a, c_ - a)
    slope = (np.cross(fn, c_ - b) * gone[U[:, :1]] + np.cross(fn, a - c_) * gone[U[:, 1:2]] + np.cross(fn, b - a) * gone[U[:, 2:]]) / np.maximum((fn ** 2).sum(axis=1), 1e-16)[:, None]
    lie = np.zeros((n_, 3))
    for k in range(3):
        np.add.at(lie, U[:, k], unit(slope) * area[:, None])
    for _ in range(6):
        lie = unit(lie - N * (lie * N).sum(axis=1, keepdims=True))
        lie = 0.5 * lie + 0.5 * made.mean_of(lie, E, n_)
    lie = unit(lie - N * (lie * N).sum(axis=1, keepdims=True) + 1e-9)
    q, up_ = inhead(W), far(W)[0]
    ear = [np.array([(kind[f] in (1, 2)) and np.sign(inhead(mids[f])[0]) == s for f in range(len(U))]) for s in (1, -1)]
    flap = [np.isin(np.arange(n_), U[e]) for e in ear]
    on_head = ease(0.004, 0.030, up_)
    long = 0.0082 * (1 - on_head) + on_head * 0.0050 * (1 - 0.55 * ease(-0.080, -0.030, q[:, 2]))
    long = np.where(flap[0] | flap[1], 0.0070, long)
    for x_, z_, wide in own['paws']:
        long = np.minimum(long, 0.0034 + 0.0048 * ease(wide * 0.8, wide * 1.2, np.linalg.norm(W[:, [0, 2]] - [x_, z_], axis=1) + 2 * np.maximum(W[:, 1] - 0.035, 0)))
    bare = ease(-0.0125, -0.0095, q[:, 2]) * ease(-0.012, -0.009, q[:, 1]) * on_head
    long *= 1 - bare

    # the few bones: how much of a corner goes with each
    J = {'laid': np.zeros(3), 'head': c + n * 0.012, 'lids': nose + H @ np.array([0, 0.030, -0.062])}
    K = {k: np.zeros(n_) for k in BONES}
    for side, m, s in (('ear.L', flap[0], 1), ('ear.R', flap[1], -1)):
        rest = np.nonzero(~m & (np.abs(q[:, 0]) < 0.09))[0]
        from_ = np.array([np.linalg.norm(W[rest] - p, axis=1).min() for p in W[m]])
        K[side][m] = ease(0.004, 0.026, from_)
        root = np.nonzero(m)[0][from_ < 0.006]
        J[side] = W[root[W[root, 1] > np.percentile(W[root, 1], 60)]].mean(axis=0)
    a, b = (np.array(v) for v in own['tail'])
    t = ((W - a) @ (b - a)) / ((b - a) @ (b - a))
    K['tail'] = ease(0.0, 0.8, t) * (np.linalg.norm(W - a - np.clip(t, 0, 1.3)[:, None] * (b - a), axis=1) < 0.020)
    J['tail'] = a
    if own.get('looks'):
        K['head'] = ease(0.0, 0.050, up_) * (1 - K['ear.L'] - K['ear.R'])
    K['laid'] = 1 - sum(K[k] for k in BONES[1:])
    breath = N * (0.0018 * np.exp(-(np.linalg.norm(W - own['breath'], axis=1) / 0.065) ** 2) * ease(0.004, 0.030, W[:, 1]))[:, None]

    # the strap, where it is to be seen
    P, Q = strapped(W, U, c, n, stands['strap_wide'])
    r = P - c - ((P - c) @ n)[:, None] * n
    size = np.linalg.norm(r, axis=1)
    P = P - r * (1 - np.minimum(1, own.get('round', 0.052) / size))[:, None]

    # to where the standing one's middle is
    t = math.radians(own['turn'])
    G = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    move = np.array([own['shift'][0], 0, own['shift'][1]])
    put = lambda X: X @ G.T + move                                                  # noqa: E731
    W, P, c, nose = put(W), put(P), put(c), put(nose)
    N, lie, breath, n, H = N @ G.T, lie @ G.T, breath @ G.T, G @ n, G @ H
    J = {k: put(v) if k != 'laid' else v for k, v in J.items()}
    lo, hi = W[:, [0, 2]].min(axis=0), W[:, [0, 2]].max(axis=0)
    key = np.concatenate([U.reshape(-1, 1), np.round(flat.reshape(-1, 2) * 65535).astype(int)], axis=1)
    apart, index = np.unique(key, axis=0, return_inverse=True)
    i = apart[:, 0]
    f4 = lambda a: a.astype(np.float32)                                             # noqa: E731
    k = np.stack([K[b] for b in BONES], axis=1)
    j = np.argsort(-k, axis=1)[:, :4]
    w = np.round(np.take_along_axis(k, j, axis=1) * 255)
    w[:, 0] += 255 - w.sum(axis=1)
    uv_ = np.stack([apart[:, 1] / 65535, 1 - apart[:, 2] / 65535], axis=1)
    skin = {'POSITION': f4(W[i]), 'NORMAL': f4(N[i]), 'TEXCOORD_0': f4(uv_), 'indices': index.ravel()}
    collar = {'POSITION': f4(P), 'NORMAL': f4(normals(P, Q)[0]), 'indices': Q}
    extras = {'eyes': [], 'sheet': sheet, 'closer': {'head': made.HEAD, 'ears inside': made.EARS, 'what it lies on': 0.5}, 'collar': {'at': c.round(5).tolist(), 'way': n.round(4).tolist()}}
    put_glb(os.path.join(out, name + '-lying-skin.glb'), {'skin': skin, 'collar': collar}, extras)
    m = len(P)
    ride = 1.0 if own.get('looks') else 0.0
    put_glb(os.path.join(out, name + '-lying-moved.glb'), {
        'skin': {**skin, 'JOINTS_0': j[i].astype(np.uint8), 'WEIGHTS_0': w[i].astype(np.uint8), '_SIT': f4(breath[i]), '_SITN': f4(N[i]), '_WAY': f4(np.concatenate([lie, long[:, None]], axis=1)[i])},
        'collar': {**collar, 'JOINTS_0': np.tile(np.array([0, 1, 0, 0], dtype=np.uint8), (m, 1)), 'WEIGHTS_0': np.tile(np.array([255 - 90 * ride, 90 * ride, 0, 0]).astype(np.uint8), (m, 1)), '_SIT': f4(P * 0), '_SITN': collar['NORMAL']},
    }, {**extras, 'bones': [[b, {'laid': -1, 'head': 0, 'tail': 0}.get(b, 1), J[b].round(5).tolist()] for b in BONES], 'nose': nose.round(5).tolist(), 'head': H.round(4).tolist(), 'under': own['under_wide'],
        'source': {'scale': own['scale'], 'turn': (G @ R0).round(5).tolist()}, 'poses': {'bed': [round(float(v), 4) for v in (*(lo + hi) / 2, *(hi - lo) / 2)], 'lids': own['lids'], 'top': round(float(W[:, 1].max()), 4)}})
    print('BED', ((lo + hi) / 2).round(3), ((hi - lo) / 2).round(3), 'TOP %.3f' % W[:, 1].max(), {b: int((K[b] > 0.02).sum()) for b in BONES}, {b: J[b].round(3).tolist() for b in BONES})
    np.savez(os.path.join(out, name + '-lying-skin.npz'), V=W, T=U, uv=flat, of=of, eye=nose, nose=nose, ring=c, ring_way=n, H=H, cut=np.array(sorted(cut)), sheet=sheet, kind=kind, long=long, way=lie, strap=P, strap_t=Q,
             paint=np.stack([0.35 + 0.6 * K['tail'] + 0.3 * lie[:, 0], 0.5 + 0.3 * lie[:, 1] + 0 * long, 0.5 + 0.3 * lie[:, 2] + 0.5 * (K['ear.L'] + K['ear.R'])], axis=1).clip(0, 1))


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
