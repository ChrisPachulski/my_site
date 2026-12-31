# The body under the clothes of one who is drawn from close by (talk-a, the old man by the fountain): MakeHuman's base body (CC0) made old and lean,
# turned by the town's own bones into the pose he holds, and saved for wear.py to dress.
#   blender --background --factory-startup --python body.py -- MAKEHUMAN FIGURE.json OUT.npz [LOOK.png]
# MAKEHUMAN: mpfb's src/mpfb/data folder; FIGURE.json: his bones, pose and act, as town-day.glb has them.
# All of it in the town's axes: metres, y up, z the way he faces, x his left.
import functools
import gzip
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                           # noqa: E402

RAD = math.pi / 180


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def about(axis, a):
    """A turn by a about axis, 3x3."""
    x, y, z = unit(axis)
    c, s, k = math.cos(a), math.sin(a), 1 - math.cos(a)
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def between(a, b):
    """The least turn that takes a to b."""
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    s, d = np.linalg.norm(c), float(a @ b)
    return np.eye(3) if s < 1e-9 else about(c, math.atan2(s, d))


def bent(deg):
    """figures.js's turn: x first, then y, then z."""
    x, y, z = [d * RAD for d in deg]
    return about((0, 0, 1), z) @ about((0, 1, 0), y) @ about((1, 0, 0), x)


def at(R, p=(0, 0, 0), q=None):
    """R about p, and p then to q."""
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = np.asarray(p if q is None else q, float) - R @ np.asarray(p, float)
    return M


def town_bones(fig, act=0.0):
    """{bone: 4x4 from where it is at rest to where it is in his pose}, act: how far toward the other end of what he does."""
    G, out = [], {}
    for name, up, head in fig['bones']:
        a = np.array(fig['pose'].get(name, (0, 0, 0)), float)
        if act and name in fig['act']:
            a = a + (np.array(fig['act'][name], float) - a) * act
        local = at(bent(a), head)
        G.append(local if up < 0 else G[up] @ local)
        out[name] = G[-1]
    return out


def target(data, path):
    V = np.zeros((19158, 3))
    with gzip.open(os.path.join(data, 'targets', path + '.target.gz'), 'rt') as f:
        for line in f:
            p = line.split()
            if len(p) == 4 and p[0] != '#':
                V[int(p[0])] = [float(v) for v in p[1:]]
    return V


@functools.lru_cache
def grown(data):
    """MakeHuman's base in his shape: V in metres, faces, the sheet's corners (uv by face corner)."""
    V, uv, F, FT, on = [], [], [], [], False
    for line in open(os.path.join(data, '3dobjs', 'base.obj')):
        p = line.split()
        if not p:
            continue
        if p[0] == 'v':
            V.append([float(v) for v in p[1:4]])
        elif p[0] == 'vt':
            uv.append([float(v) for v in p[1:3]])
        elif p[0] == 'g':
            on = p[1] == 'body'
        elif p[0] == 'f' and on:
            q = [c.split('/') for c in p[1:]]
            F.append([int(c[0]) - 1 for c in q])
            FT.append([int(c[1]) - 1 for c in q])
    V = np.array(V)
    lean = [('macrodetails/caucasian-male-old', 1.0), ('macrodetails/universal-male-old-averagemuscle-averageweight', 0.45), ('macrodetails/universal-male-old-averagemuscle-minweight', 0.55),
            ('macrodetails/height/male-old-averagemuscle-averageweight-maxheight', 0.25), ('macrodetails/proportions/male-old-averagemuscle-averageweight-idealproportions', 0.35),
            ('head/head-age-incr', 0.9), ('head/head-rectangular', 0.25), ('nose/nose-hump-incr', 0.55), ('nose/nose-scale-vert-incr', 0.25), ('nose/nose-point-down', 0.35), ('cheek/l-cheek-bones-incr', 0.5), ('cheek/r-cheek-bones-incr', 0.5),
            ('cheek/l-cheek-volume-decr', 0.55), ('cheek/r-cheek-volume-decr', 0.55), ('eyes/l-eye-bag-incr', 0.55), ('eyes/r-eye-bag-incr', 0.55), ('eyes/l-eye-eyefold-down', 0.45), ('eyes/r-eye-eyefold-down', 0.45),
            ('mouth/mouth-upperlip-volume-decr', 0.4), ('mouth/mouth-lowerlip-volume-decr', 0.2), ('forehead/forehead-temple-decr', 0.35), ('mouth/mouth-laugh-lines-in', 0.4), ('ears/l-ear-scale-incr', 0.35), ('ears/r-ear-scale-incr', 0.35)]
    for name, w in lean:
        V = V + target(data, name) * w
    body = np.unique(np.concatenate(F))
    V *= 0.1
    return V, np.array(uv), F, FT, body


# How the fingers bend: degrees at each joint from the palm on; the thumb's three; and how far each finger is spread.
HAND = {'L': {'finger1': (18, 26, 34), 'finger2': (58, 74, 46), 'finger3': (62, 78, 48), 'finger4': (66, 78, 48), 'finger5': (70, 76, 46)},
        'R': {'finger1': (4, 14, 18), 'finger2': (6, 14, 8), 'finger3': (24, 34, 20), 'finger4': (36, 44, 26), 'finger5': (42, 46, 28)}}


def posed(data, fig, act=0.0, clear=0.0, share=1.0):
    """His body in his pose: (V, corners' own bones' weights over the town's bones, parts' 4x4). clear: how far his arms are held from his sides besides, in degrees, for the clothes to be let down over him; share: how much of
    the pose he has, 0 for one who stands straight."""
    fig = {**fig, 'pose': {b: [v * share for v in a] for b, a in fig['pose'].items()}}
    V, uv, F, FT, body = grown(data)
    V = V.copy()
    high = V[body, 1].max() - V[body, 1].min()
    k = 1.80 / high
    V = V * k
    V[:, 1] += 0.010 - V[body, 1].min()                        # on a sandal's sole
    rig = json.load(open(os.path.join(data, 'rigs', 'standard', 'rig.default.json')))
    cubes = json.load(open(os.path.join(data, 'mesh_metadata', 'basemesh_vertex_groups.json')))

    def spot(e):
        if e['strategy'] == 'CUBE':
            a, b = cubes[e['cube_name']][0]
            return V[a:b + 1].mean(axis=0)
        return V[e['vertex_index']] if e['strategy'] == 'VERTEX' else V[e['vertex_indices']].mean(axis=0)
    H = {b: spot(v['head']) for b, v in rig.items()}
    E = {b: spot(v['tail']) for b, v in rig.items()}
    W = json.load(open(os.path.join(data, 'rigs', 'standard', 'weights.default.json')))['weights']
    town, T = {b[0]: np.array(b[2], float) for b in fig['bones']}, town_bones(fig, act)
    M, own = {}, {}                                          # each of its bones: how it goes, and which of the town's it goes with
    V[:, 2] += town['pelvis'][2] - 0.0

    trunk = [('root', 'pelvis'), ('pelvis.L', 'pelvis'), ('pelvis.R', 'pelvis'), ('spine05', 'spine'), ('spine04', 'spine'), ('spine03', 'chest'), ('spine02', 'chest'), ('spine01', 'chest'), ('breast.L', 'chest'), ('breast.R', 'chest'), ('neck01', 'neck'), ('neck02', 'neck'), ('neck03', 'neck~head')]
    for b, t in trunk:
        a, _, c = t.partition('~')
        M[b], own[b] = (T[a] + T[c]) / 2 if c else T[a], t
    up = {b: town[b] for b in town}
    lift = np.array([0, up['upperarm.L'][1] - H['upperarm01.L'][1], 0])
    for s in 'LR':
        far = 1 if s == 'L' else -1
        # the shoulder's root goes with the breast, the arm with the arm
        M['clavicle.' + s] = T['chest'] @ at(np.eye(3), (0, 0, 0), lift * 0.4)
        M['shoulder01.' + s] = T['chest'] @ at(about((0, 0, 1), far * -8 * RAD), H['shoulder01.' + s], H['shoulder01.' + s] + lift * 0.8)
        own['clavicle.' + s] = own['shoulder01.' + s] = 'chest'
        S, L_, Wr = H['upperarm01.' + s], H['lowerarm01.' + s], H['wrist.' + s]
        a, b, c = up['upperarm.' + s], up['forearm.' + s], up['hand.' + s]
        out = at(about((0, 0, 1), far * clear * RAD), a)
        A = at(between(L_ - S, b - a), S, a)
        A1 = A.copy()
        A1[:3, 3] += (b - (A @ [*L_, 1])[:3]) * 0
        go = np.linalg.norm(b - a) / np.linalg.norm(L_ - S)
        d = unit(L_ - S)
        slide = np.eye(4)
        slide[:3, :3] = np.eye(3) + (go - 1) * np.outer(d, d)
        slide[:3, 3] = S - slide[:3, :3] @ S
        up_ = T['upperarm.' + s] @ out @ at(between(L_ - S, b - a), S, a) @ slide
        d2 = unit(Wr - L_)
        go2 = np.linalg.norm(c - b) / np.linalg.norm(Wr - L_)
        slide2 = np.eye(4)
        slide2[:3, :3] = np.eye(3) + (go2 - 1) * np.outer(d2, d2)
        slide2[:3, 3] = L_ - slide2[:3, :3] @ L_
        first = between(L_ - S, b - a)
        turn2 = between(first @ (Wr - L_), c - b) @ first
        F0 = T['forearm.' + s].copy()
        if clear:                                            # what the shoulder turned takes the rest with it
            F0 = T['upperarm.' + s] @ out @ np.linalg.inv(T['upperarm.' + s]) @ F0
        fore = F0 @ at(turn2, L_, b) @ slide2
        Hd = F0 @ np.linalg.inv(T['forearm.' + s]) @ T['hand.' + s]
        hand = Hd @ at(turn2, Wr, c)
        for b_ in ('upperarm01.', 'upperarm02.'):
            M[b_ + s], own[b_ + s] = up_, 'upperarm.' + s
        M['lowerarm01.' + s], own['lowerarm01.' + s] = fore, 'forearm.' + s
        # the lower half of the forearm has a third of what the hand is turned about it
        R = hand[:3, :3] @ np.linalg.inv(turn2) @ np.linalg.inv(F0[:3, :3])
        ax = unit(F0[:3, :3] @ (c - b))
        tw = 2 * math.atan2(0.5 * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) @ ax, 0.5 * (1 + np.trace(R)))
        mid = (F0 @ [*b, 1])[:3]
        M['lowerarm02.' + s], own['lowerarm02.' + s] = at(about(ax, tw * 0.5), mid) @ fore, 'forearm.' + s
        M['wrist.' + s], own['wrist.' + s] = hand, 'hand.' + s
        # the palm's own frame, at rest: along the middle finger, across the knuckles, and out of the palm
        along = unit(H['finger3-1.' + s] - H['wrist.' + s])
        across = unit(H['finger2-1.' + s] - H['finger5-1.' + s])
        for n in range(1, 5):
            M['metacarpal%d.%s' % (n, s)], own['metacarpal%d.%s' % (n, s)] = hand, 'hand.' + s
        for f, joints in HAND[s].items():
            G = hand
            for j, deg in enumerate(joints):
                b_ = '%s-%d.%s' % (f, j + 1, s)
                if f == 'finger1':
                    way = unit(E[b_] - H[b_])
                    axis = unit(np.cross(way, np.cross(along, across)))      # it closes over the palm
                    axis = -axis if np.cross(axis, way) @ across > 0 else axis
                else:
                    axis = across if s == 'L' else -across
                    axis = axis * (1 if s == 'L' else -1)
                    n_ = np.cross(along, across) * (1 if s == 'L' else -1)
                    palm = -n_ if n_[1] > 0 else n_                        # at rest the palms look down and in
                    axis = unit(np.cross(unit(E[b_] - H[b_]), palm))
                G = G @ at(about(axis, deg * RAD), H[b_])
                M[b_], own[b_] = G, 'hand.' + s
        S, K, A_ = H['upperleg01.' + s], H['lowerleg01.' + s], H['foot.' + s]
        a, b, c = up['thigh.' + s], up['shin.' + s], up['foot.' + s]

        def leg(p, q, a_, b_, bone):
            d_, g_ = unit(q - p), np.linalg.norm(b_ - a_) / np.linalg.norm(q - p)
            sl = np.eye(4)
            sl[:3, :3] = np.eye(3) + (g_ - 1) * np.outer(d_, d_)
            sl[:3, 3] = p - sl[:3, :3] @ p
            return T[bone] @ at(between(q - p, b_ - a_), p, a_) @ sl
        for n in ('01.', '02.'):
            M['upperleg' + n + s], own['upperleg' + n + s] = leg(S, K, a, b, 'thigh.' + s), 'thigh.' + s
            M['lowerleg' + n + s], own['lowerleg' + n + s] = leg(K, A_, b, c, 'shin.' + s), 'shin.' + s
        low = np.array([c[0], A_[1], c[2]])                 # a man's ankle is where his foot has it
        foot = T['foot.' + s] @ at(np.eye(3), A_, low)
        for b_ in rig:
            if b_ == 'foot.' + s or (b_.startswith('toe') and b_.endswith('.' + s)):
                M[b_], own[b_] = foot, 'foot.' + s
    # the skull, a little larger or smaller than the body's, to be the size the town gave him
    size = 1.0
    hd = T['head'] @ at(np.eye(3) * size, H['head'], H['head'] + np.array([0, town['head'][1] - H['head'][1], 0]) * 0.35)
    for b in rig:
        if b not in M:
            M[b], own[b] = hd, 'head'
    names = [b[0] for b in fig['bones']]
    out, total = np.zeros((len(V), 4)), np.zeros(len(V))
    mine = np.zeros((len(V), len(names)), np.float32)
    P = np.concatenate([V, np.ones((len(V), 1))], axis=1)
    for b, pairs in W.items():
        if not pairs:
            continue
        i, w = np.array([p[0] for p in pairs], int), np.array([p[1] for p in pairs], float)
        out[i] += (P[i] @ M[b].T) * w[:, None]
        total[i] += w
        for t in own[b].split('~'):
            mine[i, names.index(t)] += w / len(own[b].split('~'))
    ok = total > 1e-6
    out[ok] /= total[ok][:, None]
    mine[ok] /= total[ok][:, None]
    out[~ok] = P[~ok] @ T['head'].T                            # nothing of his that is seen
    return dict(V=out[:, :3], rest=V, W=mine, F=F, FT=FT, uv=uv, body=body, names=names, bones=M, head=H, tail=E)


def main(data, figure, out, look=None):
    fig = json.load(open(figure))
    b = posed(data, fig)
    F, FT = np.array(b['F']), np.array(b['FT'])
    np.savez_compressed(out, V=b['V'], rest=b['rest'], W=b['W'], F=F, FT=FT, uv=b['uv'], names=b['names'], jnames=list(b['bones']), J=np.array([(b['bones'][n] @ [*b['head'][n], 1])[:3] for n in b['bones']]), JM=np.array([b['bones'][n] for n in b['bones']]))
    print('BODY', b['V'][:13380].min(axis=0).round(3), b['V'][:13380].max(axis=0).round(3))
    if look:
        import show
        show.shots([dict(V=b['V'], F=F, uv=(b['uv'], FT), image=os.environ.get('SKIN'), color=(0.7, 0.5, 0.4))], look)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
