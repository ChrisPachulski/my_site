# The body under the clothes of one who is drawn from close by: MakeHuman's base body (CC0) made what person.py says they are, turned by the town's own bones into the pose he holds, and saved for wear.py to dress.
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

import person                                                # noqa: E402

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
def grown(data, made):
    """MakeHuman's base in their shape, made: person.targets(): V in metres, faces, the sheet's corners (uv by face corner)."""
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
    for name, w in made:
        V = V + target(data, name) * w
    body = np.unique(np.concatenate(F))
    V *= 0.1
    return V, np.array(uv), F, FT, body


def fitted(V, body, rig, spot, weights, town, young=0.0):
    """The body in the size of its figure's bones: as large as puts its skull on the head's bone, and then its trunk let out or taken in so that hips and shoulders lie on theirs.
    Limbs go to their bones' lengths by themselves when it is posed.
    The town's shoulders are 40 to 60 mm higher than a body's, for its plain figures have no neck to speak of: flesh laid on them stood square and high. It goes a third of the way. V is changed in place, for spot() looks at it."""
    of = lambda b: spot(rig[b]['head'], V)                    # noqa: E731
    sole = V[body, 1].min()
    V[:, 1] -= sole
    V *= (town['head'][1] - 0.010) / of('head')[1]
    V[:, 1] += 0.010
    legs, arms = np.zeros(len(V)), np.zeros(len(V))
    for b, pairs in weights.items():
        kind = legs if b.startswith(('upperleg', 'lowerleg', 'foot', 'toe')) else arms if b.startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger')) else None
        if kind is not None and pairs:
            np.add.at(kind, [p[0] for p in pairs], [p[1] for p in pairs])
    hip, shoulder, head = of('upperleg01.L')[1], of('upperarm01.L'), of('head')[1]
    at, to = [hip, shoulder[1], head, head + 1], [town['thigh.L'][1], shoulder[1] + 0.33 * (town['upperarm.L'][1] - shoulder[1]), town['head'][1], town['head'][1] + 1]
    up = lambda y: np.interp(y, at, to) - np.clip(y, hip, None)      # noqa: E731
    dy = up(V[:, 1]) * (1 - legs - arms).clip(0, 1) + up(hip) * legs + up(shoulder[1]) * arms
    dy[V[:, 1] < hip] = up(hip)
    # and as broad at the shoulders, less so toward waist and neck, for a neck and a waist go by the body
    wide = 1 + 0.33 * (min(1.16, max(0.86, town['upperarm.L'][0] / shoulder[0])) - 1) - 0.10 * young      # the town's children have a small man's shoulders
    s = np.interp(V[:, 1], [hip, hip + 0.45 * (shoulder[1] - hip), shoulder[1], shoulder[1] + 0.6 * (head - shoulder[1])], [0, 0.35, 1, 0]) * (1 - arms)
    dx = V[:, 0] * (wide - 1) * s + np.sign(V[:, 0]) * shoulder[0] * (wide - 1) * arms
    print('FITTED: hip', round(hip, 3), 'to', at[0] and round(to[0], 3), 'shoulder', round(shoulder[1], 3), 'to', round(to[1], 3), 'broad', round(wide, 2))
    V[:, 1] += dy
    V[:, 0] += dx
    return V


# How the fingers bend: degrees at each joint from the palm on; finger1 is the thumb. These are the old man's, a fist round his roll and a hand that talks, and whoever says nothing has them.
HAND = {'L': {'finger1': (18, 26, 34), 'finger2': (58, 74, 46), 'finger3': (62, 78, 48), 'finger4': (66, 78, 48), 'finger5': (70, 76, 46)},
        'R': {'finger1': (4, 14, 18), 'finger2': (6, 14, 8), 'finger3': (24, 34, 20), 'finger4': (36, 44, 26), 'finger5': (42, 46, 28)}}
# "hands" in person.json, for either side or both: {"L": "flat", "R": {"grip": 0.034, "finger1": [10, 20, 20]}}.
#   a name      fist and talk (the old man's left and right), loose (hanging, or laid on a hip), flat (laid against something)
#   "grip"      closed round a handle so many metres thick, the thumb over it     "like"   one of the names, for the fingers that are not said
#   "up"        metres the whole hand is higher than the town's bones hold it, the forearm going along: a palm laid on stone is thicker than the plain figure's
#   "wrist"     degrees the hand is bent at the wrist from how the town's bones have it: toward its back, toward the thumb's side, and round its own length, the thumb toward the palm
#   "fingerN"   its three joints, and if there is a fourth number, how many degrees it is spread toward the thumb's side (below 0: away from it)
HANDS = {'fist': HAND['L'], 'talk': HAND['R'],
         'loose': {'finger1': (6, 14, 14), 'finger2': (14, 22, 12), 'finger3': (18, 26, 14), 'finger4': (22, 30, 16), 'finger5': (26, 32, 18)},
         'flat': {'finger1': (0, 4, 6), 'finger2': (3, 5, 3, 3), 'finger3': (3, 5, 3), 'finger4': (4, 6, 3, -2), 'finger5': (5, 7, 4, -5)}}


def fingers(who, s, H, E):
    """{finger: its joints' degrees, and its spread} for their hand s; a thumb that closes over something has for each bone where it points instead: toward the fingers, out of the palm, to the thumb's side.
    H, E: where each bone begins and ends, at rest."""
    said = who.get('hands', {}).get(s)
    if said is None:
        return HAND[s]
    if isinstance(said, str):
        return HANDS[said]
    out = dict(HANDS[said['like']] if 'like' in said else HAND[s])
    if 'grip' in said:                                        # a finger's bones lie as chords about the handle, half a finger off it
        long = lambda b: float(np.linalg.norm(E[f'{b}.{s}'] - H[f'{b}.{s}']))      # noqa: E731
        for f in ('finger2', 'finger3', 'finger4', 'finger5'):
            a, b, c = [long(f'{f}-{j}') for j in (1, 2, 3)]
            half = [math.atan(k / 2 / (said['grip'] / 2 + 0.20 * a)) / RAD for k in (a, b, c)]
            out[f] = (min(88.0, half[0] + 22), min(105.0, half[0] + half[1]), min(75.0, half[1] + half[2]))
        far = 0.4 + 0.6 * said['grip'] / 0.034 * 0.045 / long('finger2-1')
        out['finger1'] = [(0.55, 0.50 * far, 0.45), (0.50, 0.70 * far, -0.30), (0.45, 0.02, -0.90)]
    known = {'grip', 'like', 'up', 'wrist', *HAND[s]}
    if set(said) - known:
        raise SystemExit(f'hands {s}: {sorted(set(said) - known)} is not one of {sorted(known)}')
    out.update({f: tuple(v) for f, v in said.items() if f in HAND[s]})
    return out


def posed(data, fig, act=0.0, clear=0.0, share=1.0):
    """His body in his pose: (V, corners' own bones' weights over the town's bones, parts' 4x4). clear: how far his arms are held from his sides besides, in degrees, for the clothes to be let down over him; share: how much of
    the pose he has, 0 for one who stands straight."""
    fig = {**fig, 'pose': {b: [v * share for v in a] for b, a in fig['pose'].items()}}
    who = fig['person']
    V, uv, F, FT, body = grown(data, tuple(person.targets(who)))
    V = V.copy()
    high = V[body, 1].max() - V[body, 1].min()
    V = V * (who.get('height', 1.80) / high)
    V[:, 1] += 0.010 - V[body, 1].min()                        # on a sandal's sole
    rig = json.load(open(os.path.join(data, 'rigs', 'standard', 'rig.default.json')))
    cubes = json.load(open(os.path.join(data, 'mesh_metadata', 'basemesh_vertex_groups.json')))

    def spot(e, A=None):
        A = V if A is None else A
        if e['strategy'] == 'CUBE':
            a, b = cubes[e['cube_name']][0]
            return A[a:b + 1].mean(axis=0)
        return A[e['vertex_index']] if e['strategy'] == 'VERTEX' else A[e['vertex_indices']].mean(axis=0)
    if who.get('fit', True):
        V = fitted(V, body, rig, spot, json.load(open(os.path.join(data, 'rigs', 'standard', 'weights.default.json')))['weights'], {b[0]: np.array(b[2], float) for b in fig['bones']}, person.childlike(who))
    sole = V[body, 1].min()
    H = {b: spot(v['head']) for b, v in rig.items()}
    E = {b: spot(v['tail']) for b, v in rig.items()}
    W = json.load(open(os.path.join(data, 'rigs', 'standard', 'weights.default.json')))['weights']
    town, T = {b[0]: np.array(b[2], float) for b in fig['bones']}, town_bones(fig, act)
    if who.get('fit', True):                                  # the arm hangs from where this body has its shoulder; it still turns about the town's
        for s in 'LR':
            town['upperarm.' + s] = np.array([*H['upperarm01.' + s][:2], town['upperarm.' + s][2]])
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
        rise = who.get('hands', {}).get(s)
        rise = rise.get('up', 0) * share if isinstance(rise, dict) and not clear else 0
        if rise:
            elbow, wrist, to = (F0 @ [*b, 1])[:3], (hand @ [*Wr, 1])[:3], np.array([0, rise, 0])
            long = np.eye(4)
            d3 = unit(wrist - elbow)
            long[:3, :3] = np.eye(3) + (np.linalg.norm(wrist + to - elbow) / np.linalg.norm(wrist - elbow) - 1) * np.outer(d3, d3)
            long[:3, 3] = elbow - long[:3, :3] @ elbow
            fore = at(between(wrist - elbow, wrist + to - elbow), elbow) @ long @ fore
            hand = hand.copy()
            hand[:3, 3] += to
        bent = who.get('hands', {}).get(s)
        if isinstance(bent, dict) and 'wrist' in bent:
            long_, wide_ = unit(H['finger3-1.' + s] - Wr), unit(H['finger2-1.' + s] - H['finger5-1.' + s])
            back, aside, turn = [v * RAD * share for v in bent['wrist']]
            hand = hand @ at(about(np.cross(long_, wide_), aside) @ about(wide_, far * back) @ about(long_, far * turn), Wr)      # one hand is the other's mirror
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
        for f, joints in fingers(who, s, H, E).items():
            G = hand
            if np.ndim(joints) == 2:
                out_ = unit(np.cross(along, across))
                out_, turn = -out_ if out_[1] > 0 else out_, np.eye(3)
                for j, d in enumerate(joints):
                    b_ = '%s-%d.%s' % (f, j + 1, s)
                    step = between(turn @ (E[b_] - H[b_]), np.array(d) @ [along, out_, across])
                    G = G @ at(turn.T @ step @ turn, H[b_])
                    turn = step @ turn
                    M[b_], own[b_] = G, 'hand.' + s
                continue
            if len(joints) > 3:                                # spread, in the palm's own plane, before it bends
                flat = unit(np.cross(along, across))
                G = G @ at(about(flat, -joints[3] * RAD), H[f'{f}-1.{s}'])
            for j, deg in enumerate(joints[:3]):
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
        low = np.array([c[0], A_[1] - sole + 0.010, c[2]])   # an ankle is where the foot has it, over a sandal's sole
        foot = T['foot.' + s] @ at(np.eye(3), A_, low)
        # where the pose leaves it: the lowest of its sole over the ground, and how far its toes are turned up
        tread = [p[0] for p in W['foot.' + s] if p[1] > 0.9]
        off, tip = (V[tread] @ foot[:3, :3].T + foot[:3, 3])[:, 1].min() - 0.010, math.degrees(math.asin(-foot[1, 2]))
        if who.get('feet', 'down' if who.get('fit', True) else 'posed') == 'down' and share == 1 and abs(off) < 0.06 and abs(tip) < 15:
            ankle = (foot @ [*A_, 1])[:3]
            foot = at(between(foot[:3, :3] @ [0, 0, 1], foot[:3, :3] @ [0, 0, 1] * [1, 0, 1]) @ foot[:3, :3], A_, ankle)      # flat, whatever a bent knee did to it
            down = np.array([0, (V[tread] @ foot[:3, :3].T + foot[:3, 3])[:, 1].min() - 0.010 + 0.006 * min(1.0, H['head'][1] / 1.6), 0])      # flesh gives: a foot that only touches has light under it
            foot[:3, 3] -= down
            knee = (T['shin.' + s] @ [*b, 1])[:3]
            d_, g_ = unit(ankle - knee), np.linalg.norm(ankle - down - knee) / np.linalg.norm(ankle - knee)
            sl = np.eye(4)
            sl[:3, :3] = np.eye(3) + (g_ - 1) * np.outer(d_, d_)
            sl[:3, 3] = knee - sl[:3, :3] @ knee
            for n in ('01.', '02.'):                          # the shin reaches after it from the knee
                M['lowerleg' + n + s] = at(between(ankle - knee, ankle - down - knee), knee) @ sl @ M['lowerleg' + n + s]
        if share == 1 and not act and not clear:
            print('FOOT', s, 'posed', round(off * 1000, 1), 'mm over the ground, toes up', round(tip, 1), 'degrees; now', round(((V[tread] @ foot[:3, :3].T + foot[:3, 3])[:, 1].min() - 0.010) * 1000, 1))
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
    s = posed(data, fig, share=0)                             # and where their joints are when they stand straight: measures.py
    held, then = town_bones(fig), town_bones(fig, 1.0)        # and what turns each bone from the pose to the other end of what they do: skin.py
    np.savez_compressed(out, act=np.stack([then[n] @ np.linalg.inv(held[n]) for n in b['names']]), straight=np.array([(s['bones'][n] @ [*s['head'][n], 1])[:3] for n in b['bones']]), V=b['V'], rest=b['rest'], W=b['W'], F=F, FT=FT, uv=b['uv'], names=b['names'], jnames=list(b['bones']), J=np.array([(b['bones'][n] @ [*b['head'][n], 1])[:3] for n in b['bones']]), JM=np.array([b['bones'][n] for n in b['bones']]))
    print('BODY', b['V'][:13380].min(axis=0).round(3), b['V'][:13380].max(axis=0).round(3))
    if look:
        import show
        show.shots([dict(V=b['V'], F=F, uv=(b['uv'], FT), image=os.environ.get('SKIN'), color=(0.7, 0.5, 0.4))], look)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
