# A dog that lies, from a body made lying: a skin of its own, which takes the place of the standing one (dog_body.py) while the dog lies.
#   blender --background --factory-startup --python dog_lie.py -- NAME SOURCE.glb OUT [EYED.glb]
# EYED: the standing skin with its eyes' rims modelled, open and shut (_SHUT): an awake one's sockets are as those. It needs OUT/<name>-skin.npz too, dog_body.py's.
# Writes OUT/<name>-lying-skin.glb and .npz: at true size, all that bears it on the ground, cut for a sheet of its own along where it lies, and with the few bones that still move:
#   laid      all of it; the breath in its ribs is an offset (_SIT, as far as it goes)
#   head, ear.L, ear.R, tail, lids
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402

import dog_body as made                                     # noqa: E402
from dog_body import DOGS as STANDS, SIZE, ease, edges, filled, load, mean_of, mean_smooth, normals, packed, put_glb, smooth, soft, strapped, stretch, thinned, tidied, tree, unit, unwelded, unwrapped, volume, way      # noqa: E402

BONES = ['laid', 'head', 'ear.L', 'ear.R', 'tail', 'lids']
# In metres, in the source's own frame at true size, its lowest spot on the ground and its middle at nought.
# scale: metres to one of its units, by the head of the standing one laid on this one's; nose, look, up: the head's place and frame; sooth: lumps, each a spot and how far round it;
# bears: what is on the ground, each a spot (across, ahead) and how far round it; paws: where toes are, the same way; turn, shift: from there to where the standing one's middle is;
# skin: what is taken off whole, and the skin drawn over the place; cushion: what it was made lying on (across, ahead, its top, its radius); jaw: what the cushion hid of it is the standing one's: how large that is taken, its nose's place, look and up; eye: of one awake, in the head's frame from the nose;
# neck: how it is raised for a chin on somebody's back (bent());
# mend: a fold smoothed when all is laid out, a spot and how far round it; spikes: single corners that stand out; heels: rounded, across, ahead and how far; point: how far along the tail it begins to taper, and half as thick as it is there
# toes: how dear they are when it is thinned; slit: the tail and the legs are cut open along their undersides; tail: from where to where its end moves; breath: the middle of the ribs; lids: how far they are shut, in the shape itself for one asleep; looks: its head turns to who comes
DOGS = {
    'poppy': {
        'scale': 0.183, 'nose': (-0.0381, 0.0266, 0.1328), 'look': (0.56, -0.39, 0.73), 'up': (-0.11, 0.84, 0.53), 'under_wide': 0.0125, 'tris': 5000, 'litres': 5.0, 'lids': 96,
        'paws': ((0.012, 0.074, 0.030), (-0.010, 0.040, 0.026), (-0.022, 0.056, 0.022)),
        'sooth': [((-0.0413, 0.0560, 0.0834), 0.013), ((-0.0903, 0.0466, 0.1148), 0.011)],
        'bears': {'chin': (-0.055, 0.118, 0.020), 'forearm': (-0.100, 0.018, 0.022), 'ribs': (-0.050, -0.070, 0.035), 'haunch': (0.095, -0.040, 0.035), 'hind foot': (0.020, 0.074, 0.022), 'tail': (0.095, 0.070, 0.022)},
        'turn': 90, 'shift': (0.040, -0.040), 'tail': ((0.120, 0.022, 0.058), (0.055, 0.016, 0.078)), 'breath': (-0.045, 0.075, -0.060), 'round': 0.052,
    },
    'ruby': {
        'scale': 0.340, 'nose': (0.0052, 0.1893, 0.3120), 'look': (0.05, -0.04, 1.0), 'up': (0.0, 1.0, 0.04), 'under_wide': 0.0180, 'tris': 5000, 'eye': (0.0290, 0.0345, -0.0650), 'lids': 0, 'looks': True, 'point': (0.034, 0.0105), 'heels': [(-0.046, -0.126, 0.024), (0.055, -0.117, 0.024)],
        'paws': ((-0.047, 0.247, 0.034), (0.037, 0.240, 0.034), (-0.081, -0.037, 0.030), (0.078, -0.031, 0.030)),
        'skin': [((-0.0044, 0.0668, 0.2070), 0.008)],
        'sooth': [((s * x, y, z), 0.014) for s in (1, -1) for x, y, z in ((0.0476, 0.1359, 0.1193), (0.0370, 0.1460, 0.1035), (0.0264, 0.1553, 0.0880))],
        'bears': {'forepaw R': (-0.047, 0.247, 0.022), 'forepaw L': (0.037, 0.240, 0.022), 'elbow R': (-0.062, 0.140, 0.024), 'elbow L': (0.060, 0.135, 0.024), 'belly': (0.000, 0.045, 0.030), 'hind paw R': (-0.081, -0.037, 0.022),
                  'hind paw L': (0.078, -0.031, 0.022), 'hock R': (-0.059, -0.118, 0.022), 'hock L': (0.067, -0.116, 0.022), 'tail': (-0.055, -0.275, 0.030)},
        'toes': 0.60, 'slit': True, 'turn': 0, 'shift': (0.0, -0.045), 'tail': ((-0.004, 0.028, -0.2106), (-0.081, 0.007, -0.310)), 'breath': (0.0, 0.090, 0.020),
    },
    'moose': {
        'scale': 0.405, 'nose': (0.0010, 0.1100, 0.3430), 'look': (0.0, 0.06, 1.0), 'up': (0.0, 1.0, -0.06), 'under_wide': 0.0130, 'tris': 5000, 'eye': (0.0240, 0.0310, -0.0780), 'lids': 50, 'mend': [((-0.0310, 0.1385, 0.2650), 0.013), ((0.0060, 0.1140, 0.2240), 0.011)], 'spikes': [(0.0041, 0.1310, 0.3094)],
        'cushion': (0.000, 0.2780, 0.092, 0.128), 'jaw': (1.05, (0.0013, 0.1050, 0.3430), (-0.031, 0.091, 0.995), (0.002, 0.996, -0.091)),
        'paws': ((-0.117, 0.228, 0.036), (0.117, 0.226, 0.036), (-0.0965, -0.114, 0.034), (0.0988, -0.107, 0.034)),
        'skin': [((0.0050, 0.0870, 0.3290), 0.014), ((0.0376, 0.0488, -0.2284), 0.009), ((-0.0358, 0.0488, -0.2282), 0.009)], 'sooth': [],
        'bears': {'forepaw R': (-0.117, 0.228, 0.024), 'forepaw L': (0.117, 0.226, 0.024), 'elbow R': (-0.071, 0.096, 0.026), 'elbow L': (0.073, 0.084, 0.026), 'breast': (0.000, 0.110, 0.030), 'belly': (-0.006, -0.035, 0.030),
                  'hind paw R': (-0.0965, -0.114, 0.024), 'hind paw L': (0.0988, -0.107, 0.024), 'hock R': (-0.0745, -0.189, 0.024), 'hock L': (0.0665, -0.190, 0.024), 'tail': (0.010, -0.340, 0.030)},
        'toes': 0.60, 'slit': True, 'neck': ((0.0, 0.075, 0.080), (0.0, 0.125, 0.215), 24, 23.5), 'turn': 0, 'shift': (0.0, -0.010), 'tail': ((0.009, 0.034, -0.274), (0.010, 0.007, -0.367)), 'breath': (0.0, 0.090, -0.020),
    },
}


def patches(on, hang):
    """What hangs together among the triangles that are on, the largest last."""
    left, got = set(np.nonzero(on)[0].tolist()), []
    while left:
        st = [left.pop()]
        one = list(st)
        while st:
            for j in hang.get(st.pop(), []):
                if j in left:
                    left.discard(j); st.append(j); one.append(j)
        got.append(one)
    return sorted(got, key=len)


def beside(T):
    """For each triangle those it shares an edge with."""
    by, hang = {}, {}
    for i, t in enumerate(T.tolist()):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            by.setdefault((min(a, b), max(a, b)), []).append(i)
    for v in by.values():
        if len(v) == 2:
            hang.setdefault(v[0], []).append(v[1]); hang.setdefault(v[1], []).append(v[0])
    return hang


def finer(V, T, taken, size):
    """A patch's triangles split until no edge inside it is longer than size. taken: the edges round about it."""
    T = [tuple(t) for t in T]
    for _ in range(24):
        by = {}
        for i, t in enumerate(T):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                by.setdefault((min(a, b), max(a, b)), []).append(i)
        long = sorted(((-float(np.linalg.norm(V[a] - V[b])), a, b) for (a, b), f in by.items() if len(f) == 2 and (a, b) not in taken))
        done, more = set(), []
        for l, a, b in long:
            f = by[(a, b)]
            if -l < size or f[0] in done or f[1] in done:
                continue
            done |= set(f)
            m = len(V) + len(more)
            more.append((V[a] + V[b]) / 2)
            for i in f:
                k = next(k for k in range(3) if T[i][k] not in (a, b))
                c, p, q = T[i][k], T[i][(k + 1) % 3], T[i][(k + 2) % 3]
                T[i] = (c, p, m)
                T.append((c, m, q))
        if not more:
            break
        V = np.concatenate([V, more])
        T = [tuple(t) for t in made.tidied(V, np.array(T), 3, taken).tolist()]
    return V, np.array(T)


def uncushioned(V, T, tone, at, jaw):
    """Without the cushion it was made on, at (across, ahead, its top, its radius): what lay on it closed by a skin that goes on as the edge does, and at the chin by the
    jaw it has standing (jaw: that head's skin, its nose, and its frame, here). Gives (corners, triangles, tone)."""
    x, z, top, wide = at
    F, mid = normals(V, T)[1], V[T].mean(axis=1)
    out = mid[:, [0, 2]] - [x, z]
    r = np.linalg.norm(out, axis=1)
    side = (F[:, [0, 2]] * unit(out)).sum(axis=1)
    pale = np.ptp(tone, axis=1) < 0.17 * tone.max(axis=1)
    y = mid[:, 1]
    pale |= (mid[:, 2] < z) & (np.abs(mid[:, 0] - x) < 0.055)       # behind, where it had grown into the throat, by its shape alone: no dog's skin looks that way there
    on = (r < wide) & (((F[:, 1] > 0.3) & (y > top * 0.6) & (y < top * 1.08) & pale) | ((side > 0.35) & (r > wide * 0.62) & (y < top * 0.95) & (pale | (y < top * 0.35))) | ((F[:, 1] < -0.4) & (y < top * 0.3) & (r < wide * 0.90)))
    hang = beside(T)
    for _ in range(10):
        k = np.array([sum(on[j] for j in hang[i]) for i in range(len(T))])
        on = np.where(k >= 2, True, np.where(k <= 0, False, on))
    off = np.zeros(len(T), dtype=bool)
    off[patches(on, hang)[-1]] = True
    for _ in range(1):                                             # and the torn edge where the two had grown together
        near = np.isin(T, np.unique(T[off])).any(axis=1)
        off |= near
    keep = np.zeros(len(T), dtype=bool)
    keep[patches(~off, hang)[-1]] = True
    print('CUSHION', int(off.sum()), 'triangles, and', int((~off & ~keep).sum()), 'loose')
    T, tone = T[keep], tone[keep]
    for _ in range(12):                                            # no teeth along the edge, and no corner that it passes twice
        half = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
        known = {tuple(e) for e in half.tolist()}
        open_ = np.array([e for e in half.tolist() if (e[1], e[0]) not in known])
        rim, times = np.unique(open_, return_counts=True)
        bad = (np.isin(T, rim).sum(axis=1) == 3) | np.isin(T, rim[times > 2]).any(axis=1)
        if not bad.any():
            break
        T, tone = T[~bad], tone[~bad]
        keep = np.zeros(len(T), dtype=bool)
        keep[patches(~keep, beside(T))[-1]] = True
        T, tone = T[keep], tone[keep]
    rings, n_ = made.loop_of(T), len(T)
    print('HOLES', [len(r_) for r_ in rings])
    W, new = V, []
    for ring in rings:                                             # a fan each, then finer
        new += [(a, b, len(W)) for a, b in zip(ring, ring[1:] + ring[:1])]
        W = np.concatenate([W, V[ring].mean(axis=0)[None]])
    if new[0][:2] in {tuple(e) for e in np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]).tolist()}:
        new = [(b, a, c) for a, b, c in new]
    W, new = finer(W, new, {tuple(e) for e in edges(T).tolist()}, 0.0052)
    U = np.concatenate([T, new])
    first, new = T, U[n_:]
    if volume(W, U) < 0:
        U = U[:, ::-1]
    used = np.unique(U)
    back = np.full(len(W), -1); back[used] = np.arange(len(used))
    W, U = W[used], back[U]
    free = np.zeros(len(W), dtype=bool)
    free[U[len(first):]] = True
    free[U[:len(first)]] = False
    E = edges(U)
    W = filled(W, E, free)
    # the chin
    (S, ST, tip, H) = jaw
    deep = np.where(free, 9, 0)                                    # how far in from the edge
    for _ in range(9):
        np.minimum.at(deep, E[:, 0], deep[E[:, 1]] + 1); np.minimum.at(deep, E[:, 1], deep[E[:, 0]] + 1)
    q, skin, held = (W - tip) @ H, tree(S, ST), np.zeros(len(W), dtype=bool)
    for i in np.nonzero(free & (deep > 2) & (q[:, 2] < -0.006) & (q[:, 2] > -0.092) & (np.abs(q[:, 0]) < 0.040))[0]:
        o = tip + H @ np.array([0, -0.006, min(q[i, 2], -0.014)])  # from inside the muzzle, out through it
        d = W[i] - o
        d = d - H[:, 1] * max(0.0, d @ H[:, 1]) - H[:, 1] * 0.004
        hit = skin.ray_cast(Vector(o), Vector(unit(d)), 0.05)[0]
        if hit:
            W[i], held[i] = hit[:], True
    print('CHIN', int(held.sum()), 'of', int(free.sum()), 'corners on the standing one')
    W = filled(W, E, free & ~held)
    W = W + (mean_smooth(W, E, 6) - W) * soft(free | (np.bincount(E.ravel(), np.concatenate([free[E[:, 1]][:, None], free[E[:, 0]][:, None]], axis=1).ravel().astype(float), len(W)) > 0), E, 2)[:, None] * 0.8
    times = np.unique(np.sort(np.concatenate([U[:, [0, 1]], U[:, [1, 2]], U[:, [2, 0]]]), axis=1), axis=0, return_counts=True)[1]
    assert (times == 2).all(), 'edges with other than two faces: %d' % (times != 2).sum()
    print('CLOSED with', int(free.sum()), 'corners, open rings', len(made.loop_of(U)), '%.2f litres' % (volume(W, U) * 1000))
    brown = np.median(tone, axis=0)
    return W, U, np.concatenate([tone[:len(first)], np.tile(brown, (len(new), 1))])


def bent(V, E, ring, up, spec):
    """The neck raised, for one whose chin lies on somebody: about the withers by so many degrees up, and the head by so many down again at the skull's root.
    spec: (withers, skull's root, up, down). Gives (corners, a way to take a spot, or a direction, of the head along)."""
    a, b, more, less = np.array(spec[0]), np.array(spec[1]), math.radians(spec[2]), math.radians(spec[3])
    q = (V - ring) @ up
    head, still = (q > 0.030) & (V[:, 1] > 0.060), (V[:, 2] < a[2] - 0.030) | ((V[:, 1] < 0.056) & (q < 0.20))
    w = np.where(head, 1.0, 0.0)
    for _ in range(900):                                            # as even as it goes from the one to the other
        w = np.where(head, 1.0, np.where(still, 0.0, mean_of(w[:, None], E, len(w))[:, 0]))

    def turned(P, pivot, by, free=False):
        c, s = np.cos(by), np.sin(by)
        d = P if free else P - pivot
        return np.stack([d[..., 0], d[..., 1] * c + d[..., 2] * s, d[..., 2] * c - d[..., 1] * s], axis=-1) + (0 if free else pivot)
    k = ease(0.020, 0.085, q) * w

    def along(P, free=False, w=1.0, k=1.0):
        return turned(turned(P, a, more * w, free), turned(b, a, more), -less * k, free)
    return along(V, False, w, k), along, w


def rimmed(W, balls, eyed, stands, shut):
    """The sockets of one that is awake (the last corners of W, as made.socketed() put them there) as the standing one has them about its own eyeballs, shut or open."""
    b = open(eyed, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    ex = json.loads(b[20:20 + n])['scenes'][0]['extras']
    from dog_pack import opened                                     # it takes DOGS from here's neighbour, and nothing back
    a = opened(eyed)[0]['skin'][0]
    d = np.load(stands)
    count = 54 * len(balls)
    P = np.zeros((len(d['V']), 3))
    P[d['corner']] = a['POSITION'] + (a['_SHUT'] if shut else 0)

    def frame(look):
        x = unit(np.cross([0, 1, 0], look))
        return np.stack([x, np.cross(look, x), look], axis=1)
    W = W.copy()
    for i, (mine, his) in enumerate(zip(balls, ex['eyes'])):
        Q, at = P[len(P) - count + 54 * i:][:54], len(W) - count + 54 * i
        A, B = frame(np.array(his['look'])), frame(mine['look'])
        W[at:at + 54] = mine['at'] + (Q - his['at']) @ A @ B.T * (mine['r'] / his['r'])
        if shut:
            mine['at'] = mine['at'] - mine['look'] * ex['back']
    print('RIMS', 'shut to %.2f' % ex['open'] if shut else 'open')
    return W


def pointed(W, a, b, start, thick, end=0.0042):
    """The tail from start metres past a on, drawn out along its own middle to a round point: thick and end are half as thick as it is at the one and at the other."""
    u, L = unit(b - a), float(np.linalg.norm(b - a))
    t = (W - a) @ u
    on = (np.linalg.norm(W - a - np.clip(t, 0, 1.3 * L)[:, None] * u, axis=1) < 0.030) & (t > 0.015)
    c = [np.polyfit(t[on], W[on, k], 3) for k in range(3)]
    mid = np.stack([np.polyval(p, t[on]) for p in c], axis=1)
    out = W[on] - mid
    out -= (out @ u)[:, None] * u
    s, last = t[on], t[on].max()
    want = thick + (end - thick) * np.clip((s - start) / (last - 0.004 - start), 0, 1)
    want = want * np.sqrt(np.clip(1 - (np.maximum(s - (last - end), 0) / end) ** 2, 0.12, 1))
    k = ease(start - 0.010, start + 0.014, s)[:, None]
    mid[:, 1] = np.maximum(mid[:, 1], want * 0.9)                   # on the ground, not in it
    P = W.copy()
    P[on] = W[on] * (1 - k) + (mid + unit(out) * want[:, None]) * k
    print('TAIL %d corners, half as thick as %.1f mm, then %.1f at its end' % (on.sum(), thick * 1000, end * 1000))
    return P


def main(name, source, out, eyed=None):
    own, stands = DOGS[name], STANDS[name]
    V, T, uv, px = load(source)
    V = V * own['scale']
    first = V[0].copy()
    V[:, 1] -= V[:, 1].min()
    V[:, [0, 2]] -= (V[:, [0, 2]].min(axis=0) + V[:, [0, 2]].max(axis=0)) / 2
    t0 = V[0] - first                                              # R0 and t0: from the source to here
    print('SIZE', np.ptp(V, axis=0).round(3), '%.2f litres' % (volume(V, T) * 1000))
    h, w = px.shape[:2]
    spots = np.concatenate([uv.mean(axis=1, keepdims=True), 0.5 * uv + 0.5 * uv.mean(axis=1, keepdims=True)], axis=1)
    tone = px[(spots[..., 1] * h).astype(int).clip(0, h - 1), (spots[..., 0] * w).astype(int).clip(0, w - 1)].mean(axis=1)
    if 'cushion' in own:
        k, tip, look, up = own['jaw']
        S, ST, _, _ = load(os.path.join(os.path.dirname(source), name + '-rodin.glb'))
        S, _ = made.stood(S, ST)
        left = unit(np.cross(up, look))
        frame = np.stack([left, np.cross(unit(np.array(look)), left), unit(np.array(look))], axis=1)
        S = (S - S[S[:, 2].argmax()]) * (k * (stands['litres'] / SIZE) ** (1 / 3)) @ frame.T + tip
        V, T, tone = uncushioned(V, T, tone, own['cushion'], (S, ST, np.array(tip), frame))
    n_ = len(tone)
    V, T = unwelded(V, T)
    tone = np.concatenate([tone, np.tile(tone.mean(axis=0), (len(T) - n_, 1))])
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
    round_ = math.sqrt(a[2] + a[0] ** 2 + a[1] ** 2)
    print('CIRCLE %.1f mm' % (round_ * 1000))
    far = lambda P: ((P - c) @ n, np.linalg.norm(P - c - ((P - c) @ n)[:, None] * n, axis=1))      # noqa: E731
    print('STRAP', int(band.sum()), 'faces at', c.round(4), 'way', n.round(3), 'round', np.percentile(far(mid[band])[1], [5, 95]).round(3))
    q, r = far(V)
    under = (np.abs(q) < own['under_wide']) & (r < 0.085)
    V = filled(V, E, under)
    V = smooth(V, E, np.where(under, 1.0, 0.0), 4)
    for p, wide in own.get('skin', []):
        lump = np.linalg.norm(V - np.array(p), axis=1) < wide
        print('SKINNED', p, int(lump.sum()), 'corners')
        V = filled(V, E, lump)
    if 'eye' in own:
        spots = [nose + H @ (np.array(own['eye']) * [s, 1, 1]) for s in (1, -1)]
        spots = made.onto(tree(V, T), spots)
        for p in spots:                                            # a painted ball
            V = filled(V, E, np.linalg.norm(V - p, axis=1) < 0.0090)
            V = V + (mean_smooth(V, E, 5) - V) * soft(np.linalg.norm(V - p, axis=1) < 0.013, E, 2)[:, None]
    for p, wide in own['sooth']:
        lump = np.linalg.norm(V - np.array(p), axis=1) < wide
        V = V + (mean_smooth(V, E, 14) - V) * soft(lump, E, 3)[:, None]
    shape = V.copy()
    # the weave out of it: the head stays where it is, the rest within half a millimetre
    neck = far(V)[0]
    V = smooth(V, E, np.ones(len(V)), 10)
    off, most = V - shape, 0.00022 + 0.00028 * ease(0.026, 0.010, neck)
    for x_, z_, wide in own['paws'] if 'toes' in own else ():      # nor do its toes go
        most = np.minimum(most, 0.00012 + 0.0004 * ease(wide * 0.8, wide * 1.2, np.linalg.norm(V[:, [0, 2]] - [x_, z_], axis=1)))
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
        t0 = turn(t0) - [0, drop, 0]
    print('TILTED to', up.round(3), 'LOW mm', {k: round(float(V[i, 1] * 1000), 1) for k, i in low(V).items()}, 'lowest %.1f' % (V[:, 1].min() * 1000))
    for _ in range(12):
        for k, i in low(V).items():
            V[:, 1] -= V[i, 1] * np.exp(-(np.linalg.norm(V - V[i], axis=1) / 0.032) ** 2) * 0.7
        V[:, 1] = np.where(V[:, 1] < 0, V[:, 1] * 0.3, V[:, 1])
    print('LET DOWN', {k: round(float(V[i, 1] * 1000), 1) for k, i in low(V).items()}, 'lowest %.1f' % (V[:, 1].min() * 1000))
    if 'neck' in own:
        flat_ = V
        V, along, w = bent(V, E, c, n, own['neck'])
        near = float(w[(np.abs(far(flat_)[0]) < 0.006) & (far(flat_)[1] < 0.085)].mean())
        c, n, nose, H = along(c, False, near, 0.0), along(n, True, near, 0.0), along(nose), along(H.T, True).T
        print('NECK raised: the chin %.1f mm up, the strap goes %.2f of the way' % (V[(np.abs(V[:, 0]) < 0.02) & (V[:, 2] > nose[2] - 0.08) & (V[:, 1] > 0.05), 1].min() * 1000, near))
    whole = V.copy(), T

    # fewer triangles, the head and what is thin dearer
    y, back = V[:, 1], inhead(V)
    dface = np.linalg.norm(back - [0, 0, -0.045], axis=1)
    N = normals(V, T)[0]
    dear = (0.30 if 'toes' in own else 0.36) + 0.30 * ease(0.150, 0.080, dface) + 0.30 * ease(0.062, 0.050, dface)
    dear = np.maximum(dear, own.get('toes', 0) * 0.75 * ease(0.040, 0.046, np.abs(back[:, 0])) * (back[:, 2] < -0.05) * (far(V)[0] > 0.0))      # the ears
    for x_, z_, wide in own['paws']:
        dear = np.maximum(dear, own.get('toes', 0.62) * ease(wide, wide * 0.8, np.linalg.norm(V[:, [0, 2]] - [x_, z_], axis=1)) * ease(0.050, 0.040, y))
        if 'toes' in own:
            dear = np.maximum(dear, ease(0.028, 0.024, np.linalg.norm(V[:, [0, 2]] - [x_, z_ + 0.010], axis=1)) * ease(0.050, 0.045, y))
    dear = dear - 0.30 * ease(-0.6, -0.9, N[:, 1]) * ease(0.012, 0.004, y)      # what is on the ground nobody sees
    W, U = thinned(V, T, dear, own['tris'])
    U = tidied(W, U)
    balls = []
    if 'eye' in own:
        big = (stands['litres'] / SIZE) ** (1 / 3)
        wide, high, ball = (v * big for v in stands['eye'])
        cap = tree(*whole)
        vn = normals(*whole)[0]
        eyes = made.onto(cap, [nose + H @ (np.array(own['eye']) * [s, 1, 1]) for s in (1, -1)])
        looks = [unit(vn[np.linalg.norm(whole[0] - p, axis=1) < 0.010].mean(axis=0)) for p in eyes]
        for p, l in zip(eyes, looks):
            W, U = made.socketed(W, U, cap, p, l, wide, high)
            balls.append({'at': p - l * ball * 0.80, 'r': ball, 'look': l})
        used = np.unique(U)
        back = np.full(len(W), -1); back[used] = np.arange(len(used))
        W, U = W[used], back[U]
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
    hang = beside(U)
    down = (F[:, 1] < -0.55) & (mids[:, 1] < 0.020) & (far(mids)[0] < -0.004) & (kind == 0)
    for _ in range(6):
        k = np.array([sum(down[j] for j in hang.get(i, [])) for i in range(len(U))])
        down = np.where(k >= 2, True, np.where(k <= 1, False, down)) & (kind == 0) & (far(mids)[0] < -0.004)
    base = np.zeros(len(U), dtype=bool)
    base[patches(down, hang)[-1]] = True
    for p in patches(~base, hang):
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
        add(way(W, E, d, min(neck, key=lambda j: min(np.linalg.norm(W[j] - W[k]) for k in ear)), ear))  # noqa: B023
    if own.get('slit'):                                                                                 # and along under the tail
        end = np.array(own['tail'][1]) + 1.2 * (np.array(own['tail'][1]) - np.array(own['tail'][0]))
        add(way(W, E, unseen, at(end), rim))
        for x_, z_, wide in own['paws']:                                            # and the legs along theirs
            pad = np.nonzero(np.linalg.norm(W[:, [0, 2]] - [x_, z_ + 0.012], axis=1) < 0.014)[0]
            add(way(W, E, unseen, int(pad[W[pad, 1].argmin()]), rim))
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
    if eyed and balls:                                             # after the sheet is laid: that stays as it is
        W = rimmed(W, balls, eyed, os.path.join(out, name + '-skin.npz'), own['lids'] > 0)
        N, F, area = normals(W, U)
    E = edges(U)
    for p, wide in own.get('mend', []):                            # where the new jaw folds over the old cheek
        lump = soft(np.linalg.norm(W - np.array(p), axis=1) < wide, E, 1)[:, None]
        for _ in range(30):
            W = W + (mean_of(W, E, len(W)) - W) * 0.5 * lump
        N, F, area = normals(W, U)
    for p in own.get('spikes', []):
        i = np.linalg.norm(W - np.array(p), axis=1).argmin()
        near = np.concatenate([E[E[:, 0] == i, 1], E[E[:, 1] == i, 0]])
        print('SPIKE %.1f mm' % (np.linalg.norm(W[i] - W[near].mean(axis=0)) * 1000), W[i].round(4))
        W[i] = W[near].mean(axis=0)
    for x_, z_, wide in own.get('heels', []):
        k = (ease(wide, wide * 0.6, np.linalg.norm(W[:, [0, 2]] - [x_, z_], axis=1)) * (W[:, 1] < 0.040))[:, None]
        for _ in range(5):
            W = W + (mean_of(W, E, len(W)) - W) * 0.45 * k
    if 'point' in own:
        W = pointed(W, *(np.array(v) for v in own['tail']), *own['point'])
    N, F, area = normals(W, U)
    # where each corner was before the neck was raised: there the source has its colour
    was_ = W.copy()
    if 'neck' in own:
        for i, p in enumerate(W):
            spot, _, t, _ = cap.find_nearest(Vector(p))
            A_ = np.stack(whole[0][T[t]], axis=1)
            b_ = np.linalg.lstsq(np.concatenate([A_, np.ones((1, 3))]), np.append(np.array(spot), 1.0), rcond=None)[0]
            was_[i] = p - np.array(spot) + np.stack(flat_[T[t]], axis=1) @ b_
    head = (far(W)[0] > 0.012) & (np.min([np.linalg.norm(W - e['at'], axis=1) for e in balls] or [np.ones(len(W))], axis=0) > 0.020)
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
    long = np.minimum(long, 0.0045 + 0.0037 * ease(0.012, 0.060, np.linalg.norm(W - np.array(own['tail'][1]), axis=1)))      # the tail ends in a point
    for x_, z_, wide in own['paws']:
        long = np.minimum(long, 0.0034 + 0.0048 * ease(wide * 0.8, wide * 1.2, np.linalg.norm(W[:, [0, 2]] - [x_, z_], axis=1) + 2 * np.maximum(W[:, 1] - 0.035, 0)))
    bare = ease(-0.0125, -0.0095, q[:, 2]) * ease(-0.012, -0.009, q[:, 1]) * on_head
    long *= 1 - bare

    # the few bones: how much of a corner goes with each
    J = {'laid': np.zeros(3), 'head': c + n * 0.012, 'lids': nose + H @ np.array([0, 0.030, -0.062])}
    if balls:
        J['lids'] = np.mean([e['at'] for e in balls], axis=0)
    K = {k: np.zeros(n_) for k in BONES}
    for side, m, s in (('ear.L', flap[0], 1), ('ear.R', flap[1], -1)):
        rest = np.nonzero(~m & (np.abs(q[:, 0]) < 0.09))[0]
        from_ = np.array([np.linalg.norm(W[rest] - p, axis=1).min() for p in W[m]])
        K[side][m] = ease(0.004, 0.026, from_)
        root = np.nonzero(m)[0][from_ < 0.006]
        J[side] = W[root[W[root, 1] > np.percentile(W[root, 1], 60)]].mean(axis=0)
    a, b = (np.array(v) for v in own['tail'])
    t = ((W - a) @ (b - a)) / ((b - a) @ (b - a))
    K['tail'] = ease(0.0, 0.8, t) * (np.linalg.norm(W - a - np.clip(t, 0, 1.3)[:, None] * (b - a), axis=1) < np.where(t > 0.12, 0.055, 0.020))      # it bends off its line toward the end
    J['tail'] = a
    if own.get('looks'):
        K['head'] = ease(0.0, 0.050, up_) * (1 - K['ear.L'] - K['ear.R'])
    K['laid'] = 1 - sum(K[k] for k in BONES[1:])
    breath = N * (0.0018 * np.exp(-(np.linalg.norm(W - own['breath'], axis=1) / 0.065) ** 2) * ease(0.004, 0.030, W[:, 1]))[:, None]

    # the strap, where it is to be seen
    P, Q = strapped(W, U, c, n, stands['strap_wide'])
    r = P - c - ((P - c) @ n)[:, None] * n
    size = np.linalg.norm(r, axis=1)
    P = P - r * (1 - np.minimum(1, own.get('round', round_ * 1.15) / size))[:, None]

    # it lies on the skin all round, and no skin comes through it
    plain = ~(flap[0] | flap[1])
    hide = tree(W, U[plain[U].all(axis=1)])
    lifted = 0
    for i, p in enumerate(P):
        spot, out_, _, _ = hide.find_nearest(Vector(p))
        high = (p - np.array(spot)) @ np.array(out_)
        if high < 0.0016:
            P[i], lifted = np.array(spot) + np.array(out_) * 0.0016, lifted + 1
    leather, tucked = tree(P, Q), 0
    for i in np.nonzero(plain & (np.abs(far(W)[0]) < stands['strap_wide'] / 2 + 0.001) & (far(W)[1] < 0.090))[0]:
        spot, _, _, away = leather.find_nearest(Vector(W[i]))
        high = (W[i] - np.array(spot)) @ N[i]
        if away < 0.006 and high > -0.0012:
            W[i], tucked = W[i] - N[i] * min(high + 0.0012, 0.0030), tucked + 1
    print('STRAP lifted at', lifted, 'corners, the skin let in at', tucked)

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
    extras = {'eyes': [{'at': put(e['at']).round(5).tolist(), 'r': round(e['r'], 5), 'look': (G @ e['look']).round(4).tolist()} for e in balls], 'sheet': sheet, 'closer': {'head': made.HEAD, 'ears inside': made.EARS, 'what it lies on': 0.5}, 'collar': {'at': c.round(5).tolist(), 'way': n.round(4).tolist()}}
    put_glb(os.path.join(out, name + '-lying-skin.glb'), {'skin': skin, 'collar': collar}, extras)
    m = len(P)
    ride = 1.0 if own.get('looks') else 0.0
    put_glb(os.path.join(out, name + '-lying-moved.glb'), {
        'skin': {**skin, 'JOINTS_0': j[i].astype(np.uint8), 'WEIGHTS_0': w[i].astype(np.uint8), '_SIT': f4(breath[i]), '_SITN': f4(N[i]), '_WAY': f4(np.concatenate([lie, long[:, None]], axis=1)[i]), '_WAS': f4(put(was_)[i])},
        'collar': {**collar, 'JOINTS_0': np.tile(np.array([0, 1, 0, 0], dtype=np.uint8), (m, 1)), 'WEIGHTS_0': np.tile(np.array([255 - 90 * ride, 90 * ride, 0, 0]).astype(np.uint8), (m, 1)), '_SIT': f4(P * 0), '_SITN': collar['NORMAL']},
    }, {**extras, 'bones': [[b, {'laid': -1, 'head': 0, 'tail': 0}.get(b, 1), J[b].round(5).tolist()] for b in BONES], 'nose': nose.round(5).tolist(), 'head': H.round(4).tolist(), 'under': own['under_wide'],
        'source': {'scale': own['scale'], 'turn': (G @ R0).round(5).tolist(), 'shift': put(t0).round(5).tolist()}, 'poses': {'bed': [round(float(v), 4) for v in (*(lo + hi) / 2, *(hi - lo) / 2)], 'lids': own['lids'], 'top': round(float(W[:, 1].max()), 4)}})
    print('BED', ((lo + hi) / 2).round(3), ((hi - lo) / 2).round(3), 'TOP %.3f' % W[:, 1].max(), {b: int((K[b] > 0.02).sum()) for b in BONES}, {b: J[b].round(3).tolist() for b in BONES})
    np.savez(os.path.join(out, name + '-lying-skin.npz'), V=W, T=U, uv=flat, of=of, eye=nose, nose=nose, ring=c, ring_way=n, H=H, cut=np.array(sorted(cut)), sheet=sheet, kind=kind, long=long, way=lie, strap=P, strap_t=Q,
             paint=np.stack([0.35 + 0.6 * K['tail'] + 0.3 * lie[:, 0], 0.5 + 0.3 * lie[:, 1] + 0 * long, 0.5 + 0.3 * lie[:, 2] + 0.5 * (K['ear.L'] + K['ear.R'])], axis=1).clip(0, 1))


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
