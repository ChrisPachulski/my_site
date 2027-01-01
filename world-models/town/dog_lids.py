"""Eyes seated in a low skin by its own corners: the socket's three rings of corners moved to a level almond with a thin rim on the ball, and one more shape in which the upper rim has come down to the lower.
blender -b --factory-startup --python dog_lids.py -- --skin SKIN.glb --out EYED.glb [--open 0.0] [--marks dog_marks/DOG-standing.json]
SKIN.glb: node "skin", open sockets, scene extras eyes: at, r, look. EYED.glb: the same corners in the same order and UVs, with POSITION and NORMAL as they are to be, _SHUT and _SHUTN (an offset in metres, and the normals with it), and in its extras moved (which corners), rims (the edge of each eye, metres), back (metres the balls go in when shut).
--open: how much of the eye is left open in that shape. --marks: pad (x, y and half its width, mm), thin (what is left of its width), corners (hollows or spikes to even out: x, y, z, and how far round, 12 if not said).
"""
###############  what is asked  ###############
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

F32 = np.float32
ALMOND = {'wide': 0.80, 'up': 0.50, 'down': 0.57, 'slant': 2.0, 'line': -0.36}          # half the opening, in the ball's radius; degrees its outer corner is higher; how low the shut line hangs
BACK = 0.0022                                                                           # metres


###############  files  ###############
def opened(path: str) -> tuple:
    """{node: (attributes, triangles)} and the scene's extras."""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    doc, blob = json.loads(b[20:20 + n]), b[28 + n:]

    def take(i: int) -> np.ndarray:
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        kind = {5126: F32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(blob, kind, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
    out = {}
    for m in doc['meshes']:
        p = m['primitives'][0]
        out[m['name']] = ({k: take(i) for k, i in p['attributes'].items()}, take(p['indices']).reshape(-1, 3).astype(int))
    return out, doc['scenes'][0].get('extras', {})


def closed(path: str, parts: dict, extras: dict) -> None:
    blob, views, access, meshes = b'', [], [], []

    def put(x: np.ndarray, kind: str, comp: int, target: int) -> int:
        nonlocal blob
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': x.nbytes, 'target': target})
        blob += x.tobytes()
        access.append({'bufferView': len(views) - 1, 'componentType': comp, 'count': len(x), 'type': kind, **({'min': x.min(axis=0).tolist(), 'max': x.max(axis=0).tolist()} if kind == 'VEC3' else {})})
        return len(access) - 1
    for name, (a, T) in parts.items():
        at = {k: put(np.ascontiguousarray(v, dtype=F32), 'VEC%d' % v.shape[1], 5126, 34962) for k, v in a.items()}
        meshes.append({'name': name, 'primitives': [{'attributes': at, 'indices': put(np.ascontiguousarray(T.ravel(), dtype=np.uint32), 'SCALAR', 5125, 34963)}]})
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(meshes))), 'extras': extras}], 'nodes': [{'name': m['name'], 'mesh': i} for i, m in enumerate(meshes)],
           'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    j = json.dumps(doc).encode()
    j += b' ' * (-len(j) % 4)
    blob += b'\0' * (-len(blob) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)


###############  small sums  ###############
def one(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def ease(a: float, b: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def frame(e: dict) -> dict:
    """A ball in mm: its middle, its radius, the way it looks, the ways to its outer corner and up."""
    c, look = np.array(e['at']) * 1000, one(np.array(e['look'], dtype=float))
    x = one(np.cross([0, 1.0, 0], look))
    x = x * np.sign(x[2]) * -1                                                          # to the outer corner, which is the hinder one
    up = one(np.cross(look, x))
    up = up * np.sign(up[1])
    s = math.radians(ALMOND['slant'])
    return {'c': c, 'r': e['r'] * 1000, 'look': look, 'x': x * math.cos(s) + up * math.sin(s), 'y': up * math.cos(s) - x * math.sin(s), 'side': np.sign(c[0])}


def edge(u: np.ndarray, high: float) -> np.ndarray:
    """The height of a lid over the line between the corners, at u."""
    return high * np.maximum(1 - (np.abs(u) / ALMOND['wide']) ** 2.1, 0) ** 0.80


def placed(e: dict, u: np.ndarray, v: np.ndarray, high: np.ndarray) -> np.ndarray:
    """Spots over the ball, u and v across it as it is looked into, high mm over it."""
    w = np.sqrt(np.maximum(1 - u * u - v * v, 0.0))
    return e['c'] + one(e['x'] * u[:, None] + e['y'] * v[:, None] + e['look'] * w[:, None]) * (e['r'] + high)[:, None]


def welded(V: np.ndarray, T: np.ndarray) -> tuple:
    """Corners at one spot made one: their places, which each corner is, the triangles, who is whose neighbour, and which are on an open edge."""
    _, first, inv = np.unique(np.round(V, 2), axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    F = inv[T]
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    E, n = np.unique(E, axis=0, return_counts=True)
    near = [set() for _ in first]
    for a, b in E:
        near[a].add(int(b))
        near[b].add(int(a))
    return V[first], inv, F, near, set(E[n == 1].ravel().tolist())


def normals(V: np.ndarray, F: np.ndarray) -> np.ndarray:
    N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return one(np.stack([np.bincount(F.ravel(), np.repeat(N[:, i], 3), len(V)) for i in range(3)], axis=1))


###############  one eye  ###############
def seated(e: dict, W: np.ndarray, near: list, open_: set, gape: float) -> tuple:
    """Where the corners about an eye go, open and shut: {corner: place} twice; and its rim, the way round."""
    rings = [[i for i in open_ if np.linalg.norm(W[i] - e['c']) < 2.5 * e['r']]]
    seen = set(rings[0])
    for _ in range(4):
        rings.append(sorted({j for i in rings[-1] for j in near[i]} - seen))
        seen |= set(rings[-1])
    flat = lambda i: ((W[i] - e['c']) @ e['x'] / e['r'], (W[i] - e['c']) @ e['y'] / e['r'])      # noqa: E731
    free, wide = {}, {}
    order = sorted(rings[2], key=lambda i: math.atan2(flat(i)[1], flat(i)[0]))           # the outer of the three is the rim
    up, down, line = ALMOND['up'], ALMOND['down'], ALMOND['line']
    for k, i in enumerate(order):
        turn = k * 2 * math.pi / len(order) + math.atan2(flat(order[0])[1], flat(order[0])[0])
        inner = min((j for j in near[i] if j in rings[1]), key=lambda j: np.linalg.norm(W[j] - W[i]))
        deep = min((j for j in near[inner] if j in rings[0]), key=lambda j: np.linalg.norm(W[j] - W[inner]))
        u = ALMOND['wide'] * math.cos(turn)
        top = math.sin(turn) >= 0
        v = float(edge(np.array(u), up if top else -down))
        shut = float(edge(np.array(u), line))
        half = shut + (v - shut) * gape if top else shut + (v - shut) * (0.35 if gape < 0.05 else 1.0)
        shut = half if top or gape > 0.05 else shut
        s = 1 if top else -1
        for j, grow, high, tuck, deep_ in ((i, 1.035, 0.55, 0.020, 0.62), (inner, 0.985, 0.06, 0.000, 0.30), (deep, 1.06, -0.90, 0.070, -0.60)):
            free[j] = placed(e, np.array([u * grow]), np.array([v * grow]), np.array([high]))[0]
            wide[j] = placed(e, np.array([u * (1.03 if j == i else grow)]), np.array([shut + s * tuck]), np.array([deep_]))[0]
    for n, ring in ((3, rings[3]), (4, rings[4])):                                       # the skin about it clears the ball, and follows the lid less the farther it is
        for j in ring:
            u, v = flat(j)
            q = W[j] - e['c']
            high = np.linalg.norm(q) - e['r']
            out = e['c'] + one(q) * (e['r'] + max(high, 1.3 if n == 3 else 0.8)) if q @ e['look'] > 0 else W[j]
            free[j] = out
            far = math.hypot(max(0.0, abs(u) - 0.5), max(0.0, abs(v) - 0.6)) * e['r']
            pull = float(ease(8.0, 1.0, np.array(far))) * (1 - gape) * (0.46 if v > 0 else -0.10)
            wide[j] = out - e['y'] * pull * e['r'] * 0.8 + e['look'] * abs(pull) * 1.6 if q @ e['look'] > 0 else out
    return free, wide, order


def mended(W: np.ndarray, near: list, marks: dict) -> np.ndarray:
    """The corners with the nose pad drawn in about its own middle, none of its length lost, and the hollows at the ends of the mouth filled."""
    W = W.copy()
    if marks.get('thin'):
        x, y, half = marks['pad']
        far = np.hypot(W[:, 0] - x, W[:, 1] - y) / half
        w = ease(2.0, 1.1, far) * ease(marks['nose'][2] - 40, marks['nose'][2] - 18, W[:, 2])
        W[:, :2] = np.array([x, y]) + (W[:, :2] - [x, y]) * (1 - (1 - marks['thin']) * w)[:, None]
    for c in marks.get('corners', []):
        r = c[3] if len(c) > 3 else 12.0
        w = 0.7 * ease(r, r / 3, np.linalg.norm(W - c[:3], axis=1))
        some = np.nonzero(w > 0)[0]
        for _ in range(10 if len(some) else 0):
            W[some] += (np.array([W[list(near[i])].mean(axis=0) for i in some]) - W[some]) * w[some, None]
    return W


def main(args: argparse.Namespace) -> None:
    parts, ex = opened(args.skin)
    a, T = parts['skin']
    V = a['POSITION'].astype(float) * 1000
    W, inv, F, near, open_ = welded(V, T)
    was, W = W, mended(W, near, json.load(open(args.marks)) if args.marks else {})
    A, B, rims, told = W.copy(), W.copy(), [], {}
    for e in map(frame, ex['eyes']):
        free, wide, order = seated(e, W, near, open_, args.open)
        for j, p in free.items():
            A[j] = p
        for j, p in wide.items():
            B[j] = p
        rims.append(order)
        ball = lambda P: np.linalg.norm(P - e['c'], axis=1) - e['r']                     # noqa: B023, E731
        told['left' if e['side'] > 0 else 'right'] = {'rim corners': len(order), 'corners moved': len(free), 'farthest, mm': round(max(float(np.linalg.norm(p - W[j])) for j, p in free.items()), 1), 'rim over the ball, mm': np.percentile(ball(A[order]), [0, 100]).round(2).tolist()}
    moved = np.linalg.norm(A - was, axis=1) > 1e-6
    shut = np.linalg.norm(B - A, axis=1) > 1e-6
    NA, NB = normals(A, F), normals(B, F)
    N = np.where((moved | np.isin(np.arange(len(W)), F[(moved[F]).any(axis=1)]))[inv][:, None], NA[inv], a['NORMAL'])
    touched = np.isin(np.arange(len(W)), F[shut[F].any(axis=1)])[inv]
    out = {k: v for k, v in a.items()}
    keep = ~moved[inv]
    out['POSITION'] = np.where(keep[:, None], a['POSITION'], A[inv] / 1000)
    out['NORMAL'] = N
    out['_SHUT'] = np.where(shut[inv][:, None], (B - A)[inv] / 1000, 0)
    out['_SHUTN'] = np.where(touched[:, None], NB[inv], N)
    closed(args.out, {**parts, 'skin': (out, T)}, {**ex, 'moved': np.nonzero(moved[inv])[0].tolist(), 'rims': [(A[r] / 1000).round(5).tolist() for r in rims], 'back': BACK, 'open': args.open})
    print('EYES ' + os.path.basename(args.skin) + ' ' + json.dumps(told), flush=True)


def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    for k in ('skin', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--open', type=float, default=0.0)
    p.add_argument('--marks', default='')
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


if __name__ == '__main__':
    main(asked())
