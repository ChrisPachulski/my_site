"""Measures a near person as they were just shaped and painted, before pack.py may write them: a line for each thing with its number and its limit, and FAILED (exit 1) if one is over.
FIGURE.json BODY.npz SHAPE.npz SHEETS are the files make-person.sh has made, GATE.json is what this writes; NEAR_LIBS is its folder of numba and scipy.
Each limit is a little over the furthest of the accepted eight, and each was seen to refuse a build that had the fault."""
###############
# imports
###############
import hashlib
import json
import math
import os
import struct
import sys
import zlib

sys.path.append(os.environ.get('NEAR_LIBS', ''))
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402
from scipy import ndimage as nd  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

###############
# what is looked at, and from where
###############
BODY = 13380                                                  # the corners of MakeHuman's own skin, which come first
EYES = (1.60, 1.15)                                           # metres over the ground: a grown visitor's and a child's
OFF, SIDES = (0.6, 0.9, 2.2), 8                               # metres from the neck; round it
TURN = 1.15                                                   # radians a head turns (figures.js), 0.62 of it in the head and 0.32 in the neck
WIDE, DOTS = 0.70, 360                                        # metres across a picture of the neck and breast, and its dots
# The first five are square millimetres, the largest spot seen from any place. YOUNG: of a child, who is half as broad; bits of skin stood out along the inside of a boy's neckline.
LIMITS = {'into the body, neck': 420, 'into the body, elsewhere': 1700, 'inside of the skin, neck': 270, 'inside of the skin, elsewhere': 520, 'skin through cloth, elsewhere': 190,
          'child, trunk on the colour sheet': 0, 'child, trunk on the relief sheet': 0, 'nose redder than the cheeks': 3.4, 'hair, triangles': 100000, 'lone tufts in a beard': 10, 'laces on the other leg': 0,
          'cloth through a bare arm, mm': 90, 'child, bare from neck to knee': 0, 'leather on an upper arm, cm2': 60, 'leather on the trunk, cm2': 1000, 'leather, m2': 0.9}      # belts and purses: 700 at most of the twelve signed
LEATHERN = {'talk-b': 7000, 'mouth-b': 6200}                 # who really wears that much, by name: the aprons of the smith, 6319 as signed, and the wheelwright, 5590
YOUNG = {'into the body, neck': 240, 'inside of the skin, neck': 85}
RING = 0.020                                                  # metres in from the free edge of a lining (a piece whose name begins so) where skin may lie over it: one square of his skin
DEEP = 0.010                                                  # metres under the body's own skin from which a look goes into it


###############
# functions
###############
@njit(cache=True)
def drawn(P: np.ndarray, T: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Nearest triangle at each dot and how far it is. P: dots across, dots down, one over the distance."""
    far, who = np.zeros((n, n)), np.full((n, n), -1)
    for t in range(len(T)):
        a, b, c = P[T[t, 0]], P[T[t, 1]], P[T[t, 2]]
        if a[2] <= 0 or b[2] <= 0 or c[2] <= 0:
            continue
        x0, x1 = max(0, int(math.ceil(min(a[0], b[0], c[0])))), min(n - 1, int(math.floor(max(a[0], b[0], c[0]))))
        y0, y1 = max(0, int(math.ceil(min(a[1], b[1], c[1])))), min(n - 1, int(math.floor(max(a[1], b[1], c[1]))))
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x0 > x1 or y0 > y1 or abs(d) < 1e-12:
            continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / d
                v = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / d
                w = 1 - u - v
                if u < 0 or v < 0 or w < 0:
                    continue
                z = u * a[2] + v * b[2] + w * c[2]
                if z > far[y, x]:
                    far[y, x], who[y, x] = z, t
    return 1 / np.maximum(far, 1e-9), who


@njit(cache=True)
def unfiltered(raw: np.ndarray, high: int, row: int, step: int) -> np.ndarray:
    """A PNG's rows without their filters."""
    out = np.zeros((high, row), np.uint8)
    for y in range(high):
        kind = raw[y * (row + 1)]
        for x in range(row):
            a = int(out[y, x - step]) if x >= step else 0
            b = int(out[y - 1, x]) if y else 0
            c = int(out[y - 1, x - step]) if y and x >= step else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            guess = 0 if kind == 0 else a if kind == 1 else b if kind == 2 else (a + b) // 2 if kind == 3 else (a if pa <= pb and pa <= pc else b if pb <= pc else c)
            out[y, x] = (int(raw[y * (row + 1) + 1 + x]) + guess) & 255
    return out


@njit(cache=True)
def crossed(P: np.ndarray, A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Where triangles A and B of corners P go through each other: the middle of each short line, and how long it is."""
    low, high = np.zeros((len(B), 3)), np.zeros((len(B), 3))
    for t in range(len(B)):
        for k in range(3):
            low[t, k], high[t, k] = min(P[B[t, 0], k], P[B[t, 1], k], P[B[t, 2], k]), max(P[B[t, 0], k], P[B[t, 1], k], P[B[t, 2], k])
    found = []
    ends = np.zeros((6, 3))
    for s in range(len(A)):
        a = [min(P[A[s, 0], k], P[A[s, 1], k], P[A[s, 2], k]) for k in range(3)]
        b = [max(P[A[s, 0], k], P[A[s, 1], k], P[A[s, 2], k]) for k in range(3)]
        for t in range(len(B)):
            if a[0] > high[t, 0] or b[0] < low[t, 0] or a[1] > high[t, 1] or b[1] < low[t, 1] or a[2] > high[t, 2] or b[2] < low[t, 2]:
                continue
            many = 0
            for one, other in ((A[s], B[t]), (B[t], A[s])):
                o = P[other[0]]
                u, v = P[other[1]] - o, P[other[2]] - o
                n = np.cross(u, v)
                for k in range(3):
                    p, e = P[one[k]], P[one[(k + 1) % 3]] - P[one[k]]
                    d = (e * n).sum()
                    if abs(d) < 1e-18:
                        continue
                    w = ((o - p) * n).sum() / d
                    if w < 0 or w > 1:
                        continue
                    q = p + e * w - o
                    nn = (n * n).sum()
                    x, y = (np.cross(q, v) * n).sum() / nn, (np.cross(u, q) * n).sum() / nn
                    if x >= 0 and y >= 0 and x + y <= 1 and many < 6:
                        ends[many] = q + o
                        many += 1
            if many > 1:
                long_ = 0.0
                for k in range(1, many):
                    long_ = max(long_, np.sqrt(((ends[k] - ends[0]) ** 2).sum()))
                m = (ends[0] + ends[1]) / 2
                found.append((m[0], m[1], m[2], long_))
    return np.array(found) if len(found) else np.zeros((0, 4))


def picture(path: str) -> np.ndarray:
    """An 8 or 16 bit PNG, height x width x 3, 0 to 255."""
    data, at, body = open(path, 'rb').read(), 8, b''
    while at < len(data):
        size, name = struct.unpack('>I4s', data[at:at + 8])
        part = data[at + 8:at + 8 + size]
        if name == b'IHDR':
            wide, high, depth, colour = struct.unpack('>IIBB', part[:10])
        body += part if name == b'IDAT' else b''
        at += size + 12
    many, whole = {0: 1, 2: 3, 6: 4}[colour], depth // 8
    flat = unfiltered(np.frombuffer(zlib.decompress(body), np.uint8), high, wide * many * whole, many * whole)
    return flat.reshape(high, wide, many, whole)[:, :, :3, 0].astype(float)


def tris(F: np.ndarray) -> np.ndarray:
    return F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])


def about(way: np.ndarray, at: np.ndarray, angle: float) -> np.ndarray:
    """A turn by angle round the line through at along way."""
    x, y, z = way / np.linalg.norm(way)
    c, s = math.cos(angle), math.sin(angle)
    R = np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
    return np.vstack([np.c_[R, at - R @ at], [0, 0, 0, 1]])


def posed(bones: list, pose: dict) -> np.ndarray:
    """Where each bone takes a corner from rest (figures.js: x, then y, then z, each about its own joint)."""
    out = []
    for name, up, at in bones:
        a = [math.radians(v) for v in pose.get(name, (0, 0, 0))]
        at = np.array(at, float)
        M = about(np.array([0, 0, 1.0]), at, a[2]) @ about(np.array([0, 1.0, 0]), at, a[1]) @ about(np.array([1.0, 0, 0]), at, a[0])
        out.append(M if up < 0 else out[up] @ M)
    return np.array(out)


def moved(V: np.ndarray, W: np.ndarray, B: np.ndarray) -> np.ndarray:
    M = np.einsum('ij,jkl->ikl', W / W.sum(1, keepdims=True), B)
    return (M[:, :3, :3] @ V[..., None])[..., 0] + M[:, :3, 3]


def risen(fig: dict, back: np.ndarray, angles: dict) -> float:
    """How far the cloth follows the right arm in this pose, 0 to 1.1 (one.js, risen(); near.js, follow())."""
    arm, chest = (next(i for i, (n, _, _) in enumerate(fig['bones']) if n == q) for q in ('forearm.R', 'chest'))
    turn = lambda B: float(np.arccos(np.clip((np.trace(np.linalg.inv(B[chest][:3, :3]) @ B[arm][:3, :3]) - 1) / 2, -1, 1)))      # noqa: E731
    most = turn(posed(fig['bones'], {**fig['pose'], **fig['act']}) @ back)
    return min(1.1, turn(posed(fig['bones'], angles) @ back) / most) if most > 0.02 else 0.0


def ring_of(piece: dict) -> np.ndarray:
    """Which triangles of a lining lie within RING of its free edge."""
    T = piece['T']
    _, back = np.unique(np.round(piece['V'], 5), axis=0, return_inverse=True)
    E = np.sort(np.stack([back.ravel()[T], np.roll(back.ravel()[T], -1, 1)], -1), -1).reshape(-1, 2)
    e, many = np.unique(E, axis=0, return_counts=True)
    edge = np.isin(back.ravel(), e[many == 1])
    if not edge.any():
        return np.zeros(len(T), bool)
    return cKDTree(piece['V'][edge]).query(piece['V'][T].mean(1))[0] < RING


def leather_of(pieces: dict, names: list) -> dict:
    """Leather on an upper arm and on the trunk, and all there is of it: the gates do not ask leather what they ask cloth, so a sleeve must not be called that."""
    arm, trunk, all_ = 0.0, 0.0, 0.0
    for p in pieces.values():
        if p['kind'] != 3:
            continue
        a = np.linalg.norm(np.cross(p['V'][p['T'][:, 1]] - p['V'][p['T'][:, 0]], p['V'][p['T'][:, 2]] - p['V'][p['T'][:, 0]]), axis=1) / 2
        on = p['W'][:, [names.index('upperarm.L'), names.index('upperarm.R')]].sum(1)[p['T']].mean(1) > 0.5
        on_trunk = p['W'][:, [names.index(n) for n in ('pelvis', 'spine', 'chest')]].sum(1)[p['T']].mean(1) > 0.5
        arm, trunk, all_ = arm + a[on].sum(), trunk + a[on_trunk].sum(), all_ + a.sum()
    return {'leather on an upper arm, cm2': float(arm * 1e4), 'leather on the trunk, cm2': float(trunk * 1e4), 'leather, m2': float(all_)}


def gives(d: dict, pieces: dict) -> np.ndarray:
    """What each corner goes besides at the end of what they do, before its bones turn it: the skin nothing."""
    return np.concatenate([np.zeros((len(d['skin.V']), 3)), *[p.get('give', np.zeros((len(p['V']), 3))) for p in pieces.values()]])


def seen_from(eye: np.ndarray, to: np.ndarray, wide: float, dots: int, V: np.ndarray) -> np.ndarray:
    """V on a picture wide metres across where to is."""
    ahead = (to - eye) / np.linalg.norm(to - eye)
    right = np.cross(ahead, [0, 1.0, 0])
    right /= np.linalg.norm(right)
    up = np.cross(right, ahead)
    d = V - eye
    z = d @ ahead
    k = dots / wide * np.linalg.norm(to - eye) / np.where(np.abs(z) < 1e-6, 1e-6, z)
    return np.stack([dots / 2 + d @ right * k, dots / 2 - d @ up * k, np.where(z > 0.02, 1 / np.where(np.abs(z) < 1e-6, 1e-6, z), -1)], 1)


def largest(on: np.ndarray, area: np.ndarray) -> float:
    """The largest spot of a picture, in square millimetres; single dots are no spot."""
    label, n = nd.label(on)
    return 0.0 if not n else float(max(nd.sum(area * 1e6, label, range(1, n + 1)) * (nd.sum(on, label, range(1, n + 1)) > 2)))


def lab(rgb: np.ndarray) -> np.ndarray:
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / [0.9505, 1, 1.089]
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def looked_through(body: dict, under: np.ndarray, d: dict, pieces: dict, fig: dict) -> dict:
    """Into the body, at the inside of the skin, and at skin that comes through cloth: the largest spot of each from any place, in square millimetres. under: the body as shape.py drew it in under the cloth."""
    names = [n for n, _, _ in fig['bones']]
    rest = np.linalg.inv(posed(fig['bones'], fig['pose']))
    turned = lambda yaw: {**fig['pose'], **{n: np.add(fig['pose'].get(n, (0, 0, 0)), (0, math.degrees(yaw * k), 0)) for n, k in (('neck', 0.32), ('head', 0.62))}}      # noqa: E731
    poses = {'rest': fig['pose'], 'left': turned(TURN), 'right': turned(-TURN), 'act': {**fig['pose'], **fig['act']}}
    V = np.concatenate([d['skin.V'], *[p['V'] for p in pieces.values()]])
    W = np.concatenate([d['skin.W'], *[p['W'] for p in pieces.values()]])
    off = np.cumsum([len(d['skin.V'])] + [len(p['V']) for p in pieces.values()])
    T = np.concatenate([d['skin.T'], *[p['T'] + o for p, o in zip(pieces.values(), off)]])
    of = np.concatenate([np.zeros(len(d['skin.T']), int), *[np.full(len(p['T']), i + 1) for i, p in enumerate(pieces.values())]])
    eyeball = np.concatenate([d['skin.kind'][d['skin.T'][:, 0]] == 6, np.zeros(len(T) - len(d['skin.T']), bool)])
    cloth = np.isin(of, [i + 1 for i, p in enumerate(pieces.values()) if p['cloth']])
    cloth &= ~np.concatenate([np.zeros(len(d['skin.T']), bool), *[ring_of(p) if n.startswith('lining') else np.zeros(len(p['T']), bool) for n, p in pieces.items()]])
    thin = np.isin(of, [i + 1 for i, n in enumerate(pieces) if n.startswith('lining')])[cloth]      # a lining may lie as close under the skin of an arm and its shoulder as it likes: it ends there
    sleeve = np.concatenate([d['skin.W'][:, [names.index('upperarm.L'), names.index('upperarm.R')]].sum(1)[d['skin.T']].mean(1) > 0.15, np.zeros(len(T) - len(d['skin.T']), bool)])
    BT = tris(body['F'])
    J = dict(zip([str(n) for n in body['jnames']], body['J']))
    to = J['neck01'] + [0, -0.02, 0]
    near_neck = np.linalg.norm(body['V'][:BODY] - to, axis=1) < 0.17
    out = {}
    for pose, angles in poses.items():
        B = posed(fig['bones'], angles) @ rest
        P, Q = moved(V + gives(d, pieces) * risen(fig, rest, angles), W, B), moved(under, body['W'][:BODY].astype(float), B)
        N, Nb = (np.cross(A[F[:, 1]] - A[F[:, 0]], A[F[:, 2]] - A[F[:, 0]]) for A, F in ((P, T), (Q, BT)))
        for high in EYES:
            for far in OFF:
                for side in range(SIDES):
                    a = 2 * math.pi * side / SIDES
                    eye = np.array([to[0] + far * math.sin(a), high, to[2] + far * math.cos(a)])
                    flat = lambda A: seen_from(eye, to, WIDE, DOTS, A)      # noqa: E731,B023
                    z, who = drawn(flat(P), T, DOTS)
                    zb, whob = drawn(flat(Q), BT, DOTS)
                    zc, whoc = drawn(flat(P), T[cloth], DOTS)
                    on, onb, onc = who >= 0, whob >= 0, whoc >= 0
                    front = on & ((N[who] * (eye - P[T[who, 0]])).sum(-1) > 0)
                    skin = on & (of[who] == 0) & ~eyeball[who]
                    face = (Nb[whob] * (eye - Q[BT[whob, 0]])).sum(-1) / np.maximum(np.linalg.norm(Nb[whob], axis=-1) * np.linalg.norm(eye - Q[BT[whob, 0]], axis=-1), 1e-12)
                    area = (np.where(on, z, zb) * WIDE / DOTS / np.linalg.norm(eye - to)) ** 2
                    hole = nd.binary_fill_holes(on) & ~on     # all round it he is drawn: the edge of a coarser elbow is no hole
                    into = onb & (face > 0.25) & (hole | (on & ~front & (z > zb + DEEP / np.maximum(face, 0.25)))) & ~(on & eyeball[who])
                    Nc = N[cloth][whoc]
                    shows = (Nc * (eye - P[T[cloth][whoc, 0]])).sum(-1) > 0
                    spots = {'into the body': into, 'inside of the skin': skin & ~front, 'skin through cloth': skin & front & onc & shows & (zc > z) & (zc < z + 0.006) & ~(thin[whoc] & sleeve[who])}
                    neck = near_neck[BT[whob, 0]] & onb
                    spots = {f'{name}, {place}': spot & there for name, spot in spots.items() for place, there in (('neck', neck), ('elsewhere', ~neck))}
                    for name, spot in spots.items():
                        size = largest(spot, area)
                        if size > out.get(name, (0, ''))[0]:
                            out[name] = (size, f'{pose}, eye at {high}, {far} m, {45 * side} degrees')
    return {f'{n}, {p}': out.get(f'{n}, {p}', (0.0, '')) for n in ('into the body', 'inside of the skin', 'skin through cloth') for p in ('neck', 'elsewhere')}


def through_a_limb(body: dict, d: dict, pieces: dict, names: list) -> dict:
    """Cloth that goes through a bare forearm or hand: how many millimetres of the line where they cross are seen at once, from any place, as they stand."""
    V = np.concatenate([d['skin.V'], *[p['V'] for p in pieces.values()]]).astype(float)
    off = np.cumsum([len(d['skin.V'])] + [len(p['V']) for p in pieces.values()])
    T = np.concatenate([d['skin.T'], *[p['T'] + o for p, o in zip(pieces.values(), off)]]).astype(np.int64)
    arm = [names.index(n) for n in ('forearm.L', 'hand.L', 'forearm.R', 'hand.R')]
    limb = (d['skin.W'][:, arm].sum(1) > 0.5)[d['skin.T']].all(1)
    cloth = [(p['T'][~ring_of(p)] if n.startswith('lining') else p['T']).astype(np.int64) + o for (n, p), o in zip(pieces.items(), off) if p['cloth'] and p['W'][:, arm].sum(1).mean() < 0.5]      # not a thread worn round the wrist
    lines = crossed(V, np.concatenate(cloth), d['skin.T'][limb].astype(np.int64))
    J = dict(zip([str(n) for n in body['jnames']], body['J']))
    to = (J['neck01'] + J['pelvis.L' if 'pelvis.L' in J else 'root']) / 2
    best = (0.0, '')
    for high in EYES:
        for far in OFF[1:]:
            for side in range(SIDES):
                a = 2 * math.pi * side / SIDES
                eye = np.array([to[0] + far * math.sin(a), high, to[2] + far * math.cos(a)])
                z, _ = drawn(seen_from(eye, to, 1.2, 600, V), T, 600)
                at = seen_from(eye, to, 1.2, 600, lines[:, :3])
                x, y = at[:, 0].round().astype(int), at[:, 1].round().astype(int)
                ok = (x > 0) & (x < 599) & (y > 0) & (y < 599) & (at[:, 2] > 0)
                shown = ok.copy()
                shown[ok] = 1 / at[ok, 2] < z[y[ok], x[ok]] + 0.003
                long_ = float(lines[shown, 3].sum() * 1000)
                best = (long_, f'rest, eye at {high}, {far} m, {45 * side} degrees') if long_ > best[0] else best
    return {'cloth through a bare arm, mm': best}


def regions(body: dict, V: np.ndarray, W: np.ndarray, names: list) -> dict:
    """Corners of the skin on the cheeks and the nose, by where MakeHuman's own corners are at rest."""
    R = body['rest'][:BODY]
    eye = (body['rest'][14598:14670].max(0) + body['rest'][14598:14670].min(0)) / 2
    k = eye[0] / 0.030
    front = R[(np.abs(R[:, 0]) < 0.02 * k) & (R[:, 1] > eye[1] - 0.10 * k)]
    nose = front[front[:, 2].argmax()]
    mouth = (body['rest'][15060:15128, 1].min() + body['rest'][14992:15060, 1].max()) / 2
    at = R[cKDTree(body['V'][:BODY]).query(V)[1]]
    head = W[:, names.index('head')] > 0.7
    x, y, z = np.abs(at[:, 0]) / k, at[:, 1], at[:, 2]
    return {'cheek': head & (x > 0.030) & (x < 0.052) & (y < eye[1] - 0.022 * k) & (y > mouth + 0.012 * k) & (z > eye[2] - 0.045 * k),
            'nose': head & (np.linalg.norm(at - nose, axis=1) < 0.013 * k)}


def face_of(body: dict, d: dict, sheet: np.ndarray, names: list) -> dict:
    """How much redder the nose is than the cheeks."""
    where = regions(body, d['skin.V'], d['skin.W'], names)
    n = len(sheet)
    at = (d['skin.uv'] * n).astype(int).clip(0, n - 1)
    soft = np.stack([nd.uniform_filter(sheet[..., c], 5) for c in range(3)], -1)
    colour = lab(soft[at[:, 1], at[:, 0]])
    plain = d['skin.kind'] == 0
    mean = {name: np.median(colour[on & plain], 0) for name, on in where.items()}
    return {'nose redder than the cheeks': float(mean['nose'][1] - mean['cheek'][1])}


def hair_of(d: dict) -> dict:
    """Triangles as near.js makes them, and dark flat tufts of a beard that stand alone: the third nearest is over 9 mm off."""
    table = json.loads(str(d['table']))['grown'] if 'table' in d else None
    sort, wide = d['hair.sort'].astype(int), np.round(d['hair.wide'] * 10000)
    kind, level = sort & 7, (sort >> 3) & 3
    thick = wide > np.where(kind == 2, np.where(level > 0, 60, 85), 55)
    many = None if table is None else int(sum((16 * g['flat'] * thick + 2 * g['hairs'] * g['steps'])[kind == k].sum() for k, g in enumerate(table)))
    chin = d['hair.root'][(kind == 0) & thick] if table and table[0]['flat'] else np.zeros((0, 3))
    far = cKDTree(chin).query(chin, k=4)[0][:, 3] * 1000 if len(chin) > 4 else np.zeros(1)
    return {'hair, triangles': many, 'lone tufts in a beard': int((far > 9).sum())}


def laces_of(body: dict, pieces: dict, names: list) -> int:
    """Corners of a sandal that lie nearer the other leg than their own."""
    leg = {s: body['V'][:BODY][body['W'][:BODY][:, [names.index('foot.' + s), names.index('shin.' + s)]].sum(1) > 0.5] for s in 'LR'}
    return sum(int((cKDTree(leg[s]).query(pieces['sandal' + s]['V'])[0] > cKDTree(leg[o]).query(pieces['sandal' + s]['V'])[0] + 0.002).sum()) for s, o in ('LR', 'RL'))


def trunk_of(body: dict, d: dict, sheets: str, names: list) -> dict:
    """How far from one tone and flat relief a child's trunk is, from a hand under the neck down, if any of it is sent."""
    i = cKDTree(body['V'][:BODY]).query(d['skin.V'])[1]
    W = body['W'][i]
    share = W[:, [names.index(n) for n in ('pelvis', 'spine', 'chest')]].sum(1)
    neck = body['rest'][:BODY][body['W'][:BODY][:, names.index('neck')] > 0.5][:, 1].min()
    T = d['skin.T'][((share > 0.5) & (body['rest'][i][:, 1] < neck - 0.085) & (d['skin.kind'] == 0))[d['skin.T']].all(1)]
    if not len(T):
        return {'child, trunk on the colour sheet': 0, 'child, trunk on the relief sheet': 0}
    q = np.random.default_rng(1).dirichlet([1, 1, 1], 400)
    at = np.einsum('tcx,qc->tqx', d['skin.uv'][T], q).reshape(-1, 2)
    spread = []
    for name in ('skin', 'skin-n'):
        A = picture(f'{sheets}/{name}.png')
        c = A[(at[:, 1] * len(A)).astype(int).clip(0, len(A) - 1), (at[:, 0] * A.shape[1]).astype(int).clip(0, A.shape[1] - 1)]
        spread.append(int(np.ptp(c, 0).max()))
    return {'child, trunk on the colour sheet': spread[0], 'child, trunk on the relief sheet': spread[1]}


def covered(body: dict, d: dict, pieces: dict, fig: dict) -> dict:
    """Bare skin of a child's trunk, hip or thigh above the knee that is drawn: the largest spot from any place, at rest and in what they do, in square millimetres."""
    names = [str(n) for n in body['names']]
    i = cKDTree(body['V'][:BODY]).query(d['skin.V'])[1]
    W, high_ = body['W'][i], body['rest'][i][:, 1]
    neck = body['rest'][:BODY][body['W'][:BODY][:, names.index('neck')] > 0.5][:, 1].min()
    at = dict(zip([str(n) for n in body['jnames']], body['straight']))
    trunk = (W[:, [names.index(n) for n in ('pelvis', 'spine', 'chest')]].sum(1) > 0.5) & (high_ < neck - 0.085)
    legs = (W[:, [names.index(n) for n in ('thigh.L', 'thigh.R')]].sum(1) > 0.5) & (high_ > max(at['lowerleg01.L'][1], at['lowerleg01.R'][1]) + 0.02)
    V = np.concatenate([d['skin.V'], *[p['V'] for p in pieces.values()]])
    Wall = np.concatenate([d['skin.W'], *[p['W'] for p in pieces.values()]])
    off = np.cumsum([len(d['skin.V'])] + [len(p['V']) for p in pieces.values()])
    T = np.concatenate([d['skin.T'], *[p['T'] + o for p, o in zip(pieces.values(), off)]])
    his = np.concatenate([((trunk | legs) & (d['skin.kind'] == 0))[d['skin.T']].all(1), np.zeros(len(T) - len(d['skin.T']), bool)])
    rest = np.linalg.inv(posed(fig['bones'], fig['pose']))
    to = dict(zip([str(n) for n in body['jnames']], body['J']))['root']
    best = (0.0, '')
    for pose, angles in {'rest': fig['pose'], 'act': {**fig['pose'], **fig['act']}}.items():
        P = moved(V + gives(d, pieces) * risen(fig, rest, angles), Wall, posed(fig['bones'], angles) @ rest)
        for high in EYES:
            for far in OFF[1:]:
                for side in range(SIDES):
                    a = 2 * math.pi * side / SIDES
                    eye = np.array([to[0] + far * math.sin(a), high, to[2] + far * math.cos(a)])
                    z, who = drawn(seen_from(eye, to, 1.3, 650, P), T, 650)
                    size = largest((who >= 0) & his[who], (z * 1.3 / 650 / np.linalg.norm(eye - to)) ** 2)
                    best = (size, f'{pose}, eye at {high}, {far} m, {45 * side} degrees') if size > best[0] else best
    return {'child, bare from neck to knee': best}


def measured(figure: str, body_: str, shape: str, sheets: str) -> dict:
    fig, body, s, d = json.load(open(figure)), dict(np.load(body_)), np.load(shape, allow_pickle=True), dict(np.load(sheets + '/dressed.npz', allow_pickle=True))
    names = [str(n) for n in body['names']]
    pieces = {n[:-2]: {k: s[n[:-1] + k] for k in ('V', 'T', 'W', 'uv')} | {'kind': int(np.bincount(s[n[:-1] + 'kind'].astype(int)).argmax()), 'cloth': (bool(np.isin(s[n[:-1] + 'kind'], (1, 2)).mean() > 0.5) or n.startswith('lining')) and n[:-2] not in ('cord', 'fringe')} for n in s.files if n.endswith('.V')}
    if 'give' in s.files:                                     # shape.py has it for the tunic and then the cords, one after another
        at = len(pieces['tunic']['V'])
        pieces['tunic']['give'] = s['give'][:at]
        if 'cord' in pieces:
            pieces['cord']['give'] = s['give'][at:at + len(pieces['cord']['V'])]
    return {**looked_through(body, (body['V'] - s['NB'] * s['sink'][:, None])[:BODY], d, pieces, fig), **through_a_limb(body, d, pieces, names),
            **({**covered(body, d, pieces, fig), **trunk_of(body, d, sheets, names)} if fig['person'].get('years', 30) < 18 else {}), **face_of(body, d, picture(sheets + '/skin.png'), names), **hair_of(d), 'laces on the other leg': laces_of(body, pieces, names), **leather_of(pieces, names)}


def judged(found: dict, limits: dict) -> list[tuple]:
    """Each thing measured that has a limit: its name, number, limit, whether it is over it, and where it was seen."""
    rows = [(n, *(v if isinstance(v, tuple) else (v, ''))) for n, v in found.items() if n in limits and v is not None]
    return [(n, round(v, 1), limits[n], v > limits[n], at) for n, v, at in rows]


###############
# run
###############
FILES, GATE = sys.argv[-5:-1], sys.argv[-1]
FOUND = measured(*FILES)
FIGURE = json.load(open(FILES[0]))
HAIR = FIGURE['person'].get('hair', {})
if HAIR.get('grey') and HAIR.get('temples'):
    print('WARNING "grey" and "temples" together: "grey" draws that share of the hairs darker, not lighter; only "temples" makes grey')
ROWS = judged(FOUND, LIMITS | (YOUNG if 'child, trunk on the colour sheet' in FOUND else {}) | ({'leather on the trunk, cm2': LEATHERN[FIGURE.get('who')]} if FIGURE.get('who') in LEATHERN else {}))
for name_, number, limit, over, where_ in ROWS:
    print(f'{"FAILED" if over else "ok":7}{name_:34}{number:>9}   limit {limit:<8}{where_}')
if os.environ.get('MEASURE'):
    print('no limit', {n: v for n, v in FOUND.items() if n not in LIMITS})
json.dump({'passed': not any(r[3] for r in ROWS), 'lines': {r[0]: [r[1], r[2]] for r in ROWS}, 'shape': hashlib.sha1(open(FILES[2], 'rb').read()).hexdigest()}, open(GATE, 'w'))
print('PASSED' if not any(r[3] for r in ROWS) else 'FAILED', 'check-person:', sum(r[3] for r in ROWS), 'of', len(ROWS), 'over their limit')
sys.exit(any(r[3] for r in ROWS))
