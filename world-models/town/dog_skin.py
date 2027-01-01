"""A made sculpt of a dog, cleaned for the groom: its shape kept, its two sides of the face made one, the collar off, real sockets and nostrils cut, and what is nose, lip or nail marked.
blender -b --factory-startup --python dog_skin.py -- --mesh DOG.glb --marks MARKS.json --out SKIN.npz [--litres 5.0]
SKIN.npz is read by groom.py --mesh; it is in the sculpt's own frame, so a low skin made of the same sculpt lies on it. MARKS as in groom.py, and there: collar (the strap's colour, as #rrggbb), smooth ([middle, radius mm] of what the tool got wrong), soft (the same, of edges too hard), claws (false: the painting's dark feet are coat), nosed (keep the sculpt's nose; how many mm its leather reaches past the pattern's), mouth (from the middle of the lip to its left corner), eye.L where the ball should show.
"""
###############  what is asked  ###############
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
import openvdb
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groom as g                                                                       # noqa: E402

F32 = np.float32
KNOWN = ('collar', 'smooth', 'soft', 'mouth', 'nosed', 'claws')
HEAD_STEP, BODY_STEP = 0.45, 1.0                                                                             # mm of grid
NOSE = 1.0                                                                                                   # how much larger than the pattern's
SIZE = {'nose': NOSE}
BAND = 7.0                                                                                                   # mm from the skin that distances are known
EYE = {'r': 10.2, 'wide': 8.2, 'up': 5.8, 'down': 5.6, 'slant': 9.0, 'lid': 0.7, 'turn': 32.0, 'lift': 6.0}  # the ball, half the opening, degrees its outer corner is higher, the lid's thickness, the way it faces


###############  small sums  ###############
def smin(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    e = np.maximum(k - np.abs(a - b), 0) / max(k, 1e-6)
    return np.minimum(a, b) - e * e * k * 0.25


def egg(P: np.ndarray, c: np.ndarray, r: tuple, axes: np.ndarray) -> np.ndarray:
    """How far points are outside an egg whose half axes lie along the rows of axes."""
    axes = axes / g.dot(axes[0], axes[0])                                                # rows longer than 1 make it larger
    q = (P - c) @ axes.T
    a = np.sqrt(((q / r) ** 2).sum(axis=1))
    return np.linalg.norm(axes[0]) ** -1 * a * (a - 1) / np.maximum(np.sqrt(((q / np.square(r)) ** 2).sum(axis=1)), 1e-6)


def bar(P: np.ndarray, pts: list, radii: list) -> np.ndarray:
    out = np.full(len(P), 1e3)
    for a, b, p, q in zip(pts, pts[1:], radii, radii[1:]):
        ab = b - a
        t = np.clip((P - a) @ ab / max(float(ab @ ab), 1e-9), 0, 1)
        out = np.minimum(out, np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (p + (q - p) * t))
    return out


###############  mending the sculpt's own mesh  ###############
def textured(path: str) -> np.ndarray:
    """The sculpt's painting, rows from the bottom, as written colours."""
    I = max((i for i in bpy.data.images if i.size[0]), key=lambda i: i.size[0])
    A = np.zeros(I.size[0] * I.size[1] * 4, dtype=F32)
    I.pixels.foreach_get(A)
    return A.reshape(I.size[1], I.size[0], 4)[..., :3]


def colours(s: dict, I: np.ndarray) -> np.ndarray:
    """The painting's colour at each corner, the mean over its triangles."""
    h, w = I.shape[:2]
    c = np.zeros((len(s['V']), 3))
    n = np.zeros(len(s['V']))
    mid = s['uv'].mean(axis=1, keepdims=True)
    for k in range(3):
        for pull in (0.15, 0.45):                                                       # a little inside the triangle, off the pieces' edges
            u = s['uv'][:, k] * (1 - pull) + mid[:, 0] * pull
            x, y = (u[:, 0] * w).astype(int).clip(0, w - 1), (u[:, 1] * h).astype(int).clip(0, h - 1)
            np.add.at(c, s['T'][:, k], I[y, x])
            np.add.at(n, s['T'][:, k], 1)
    return c / np.maximum(n, 1)[:, None]


def filled(V: np.ndarray, T: np.ndarray, free: np.ndarray) -> np.ndarray:
    """The free corners laid anew as the smoothest skin that goes on from what is round them."""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = np.unique(np.sort(E, axis=1), axis=0)
    near = [[] for _ in range(len(V))]
    for a, b in E.tolist():
        near[a].append(b)
        near[b].append(a)
    f = np.nonzero(free)[0]
    rows = sorted(set(f.tolist()) | {j for i in f for j in near[i]})
    col = {v: i for i, v in enumerate(f.tolist())}
    A, B = np.zeros((len(rows), len(f))), np.zeros((len(rows), 3))
    for r, i in enumerate(rows):
        for j, w in [(i, 1.0)] + [(j, -1.0 / len(near[i])) for j in near[i]]:
            if j in col:
                A[r, col[j]] += w
            else:
                B[r] -= w * V[j]
    out = V.copy()
    out[f] = np.linalg.lstsq(A, B, rcond=None)[0]
    return out


def eased(V: np.ndarray, T: np.ndarray, times: int) -> np.ndarray:
    """The tool's facets and torn edges smoothed, without the shape drawing in."""
    for _ in range(times):
        V = g.smoothed(T, V, 1, 0.50)
        V = g.smoothed(T, V, 1, -0.53)
    return V


def finer(V: np.ndarray, T: np.ndarray, levels: int) -> tuple:
    me = bpy.data.meshes.new('finer')
    me.from_pydata(V.tolist(), [], T.tolist())
    o = bpy.data.objects.new('finer', me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('finer', 'SUBSURF')
    m.levels = m.render_levels = levels
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    P, Q = np.zeros(len(out.vertices) * 3), np.zeros(len(out.loops), dtype=np.int32)
    out.vertices.foreach_get('co', P)
    out.loops.foreach_get('vertex_index', Q)
    bpy.data.objects.remove(o)
    return P.reshape(-1, 3), Q.reshape(-1, 4)


def mirrored(V: np.ndarray, T: np.ndarray, face: np.ndarray, tree: BVHTree) -> tuple:
    """The turn and shift that lay the left side's mirror image on the right side, for points as rows: P @ R.T + t. And how far off the two are after, mm."""
    P, N = V[face & (V[:, 1] > 4)], g.normals(V, T)[face & (V[:, 1] > 4)]
    R, t = np.diag([1.0, -1, 1]), np.zeros(3)
    for i in range(25):
        Q, M = P @ R.T + t, N @ R.T
        hit = [tree.find_nearest(Vector(q)) for q in Q]
        at, n, d = np.array([h[0] for h in hit]), np.array([h[1] for h in hit]), np.array([h[3] for h in hit])
        ok = (g.dot(n, M) > 0.6) & (d < np.percentile(d, 80))
        J = np.concatenate([np.cross(Q[ok], n[ok]), n[ok]], axis=1)
        x = np.linalg.lstsq(J, g.dot(n[ok], at[ok] - Q[ok]), rcond=None)[0]
        a = np.linalg.norm(x[:3])
        k = x[:3] / max(a, 1e-12)
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        r = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
        R, t = r @ R, r @ t + x[3:]
    return R, t, float(np.median(d))


###############  distances on a grid, and back to a skin  ###############
def gridded(V: np.ndarray, Q: np.ndarray, lo: np.ndarray, hi: np.ndarray, step: float) -> np.ndarray:
    shape = tuple(np.ceil((hi - lo) / step).astype(int) + 1)
    f = openvdb.FloatGrid.createLevelSetFromPolygons((V - lo) / step, quads=Q.astype(np.uint32), transform=openvdb.createLinearTransform(1.0), halfWidth=BAND / step)
    D = np.full(shape, BAND / step, dtype=F32)
    f.copyToArray(D, ijk=(0, 0, 0))
    return D * step


def sampled(D: np.ndarray, lo: np.ndarray, step: float, P: np.ndarray) -> np.ndarray:
    q = np.clip((P - lo) / step, 0, np.array(D.shape) - 1.001)
    i = q.astype(np.int32)
    f = (q - i).astype(F32)
    out = np.zeros(len(P), dtype=F32)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                out += w * D[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]
    return out


def boxed(D: np.ndarray, lo: np.ndarray, step: float, c: np.ndarray, r: float) -> tuple:
    """The part of a grid within r of c, and its points."""
    a = np.clip(np.floor((c - r - lo) / step).astype(int), 0, D.shape)
    b = np.clip(np.ceil((c + r - lo) / step).astype(int) + 1, 0, D.shape)
    cut = tuple(slice(i, j) for i, j in zip(a, b))
    P = np.stack(np.meshgrid(*(lo[i] + np.arange(a[i], b[i]) * step for i in range(3)), indexing='ij'), axis=-1).reshape(-1, 3)
    return cut, P


def skinned(D: np.ndarray, lo: np.ndarray, step: float) -> tuple:
    f = openvdb.FloatGrid(BAND)
    f.copyFromArray(D.astype(np.float64))
    V, Q = f.convertToQuads(isovalue=0.0)
    V, Q = np.asarray(V, dtype=float) * step + lo, np.asarray(Q, dtype=np.int64)
    m = V[Q].mean(axis=1) - V.mean(axis=0)
    return V, Q if (m * np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]])).sum() > 0 else Q[:, ::-1]


def kept(V: np.ndarray, Q: np.ndarray, keep: np.ndarray) -> tuple:
    """The biggest piece of what is kept."""
    Q = Q[keep[Q].all(axis=1)]
    lab = np.arange(len(V))
    E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]])
        new = lab.copy()
        np.minimum.at(new, E[:, 0], m)
        np.minimum.at(new, E[:, 1], m)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    ids, n = np.unique(lab[np.unique(Q)], return_counts=True)
    Q = Q[lab[Q[:, 0]] == ids[n.argmax()]]
    used, at = np.unique(Q, return_inverse=True)
    return V[used], at.reshape(-1, 4)


###############  sockets and nose  ###############
def socket(M: dict, tree: BVHTree) -> dict:
    """Her left eye's ball, set so that it stands as far out as the skin laid over the eye, and the ways across, up and out."""
    look = g.looks(M, {'eye': EYE}, '.L')
    x, y = g.across(look)
    s = math.radians(EYE['slant'])
    hit = tree.ray_cast(Vector(M['eye.L'] + look * 25), Vector(-look), 60)[0]
    c = np.array(hit) - look * (EYE['r'] - 0.2)
    outer = x if x[1] > 0 else -x
    return {'c': c, 'look': look, 'x': outer * math.cos(s) + y * math.sin(s), 'y': y * math.cos(s) - outer * math.sin(s)}


def eyed(D: np.ndarray, lo: np.ndarray, step: float, e: dict) -> None:
    """Lids laid over the ball, opened as an almond, and the ball's room cut out behind them; in place."""
    cut, P = boxed(D, lo, step, e['c'], EYE['r'] + 14)
    d, q = D[cut].ravel(), P - e['c']
    far = np.linalg.norm(q, axis=1)
    u, v, w = q @ e['x'], q @ e['y'], q @ e['look']
    a, b = ((EYE['wide'] ** 2 + h * h) / (2 * h) for h in (EYE['up'], EYE['down']))
    slit = np.maximum(np.sqrt(u * u + (v + a - EYE['up']) ** 2) - a, np.sqrt(u * u + (v - b + EYE['down']) ** 2) - b)
    d = -smin(-d, np.maximum(slit - 1.2, np.maximum(EYE['r'] + EYE['lid'] - far, 2.0 - w)), 6.0)       # no skin thicker than a lid near the opening
    d = smin(d, far - (EYE['r'] + EYE['lid']), 6.0)
    d = -smin(-d, np.maximum(slit, 2.0 - w), 1.3)
    d = -smin(-d, far - (EYE['r'] + 0.10), 0.0)
    D[cut] = d.reshape(D[cut].shape)


def nosed(D: np.ndarray, lo: np.ndarray, step: float, M: dict, plane: tuple, own: bool = False) -> np.ndarray:
    """A nose with wings, a column and nostrils, round the pad the sculpt has; in place. Where the sculpt's own nose is kept, only its nostrils are deepened. Gives how far each grid spot is outside it."""
    ahead = g.one((M['nose'] - M['occiput']) * [1, 1, 0]) * SIZE['nose']
    side, up = np.cross([0, 0, 1.0], ahead), np.array([0, 0, 1.0]) * SIZE['nose']
    tip = M['nose'] - (g.dot(M['nose'], plane[0]) - plane[1]) * plane[0]
    A = np.stack([ahead, side, up])
    cut, P = boxed(D, lo, step, tip - ahead * 8, 30)
    at = lambda x, y, z: tip + ahead * x + side * y + up * z                                                                                                                             # noqa: E731
    lean = lambda deg: np.stack([ahead * math.cos(math.radians(deg)) + up * math.sin(math.radians(deg)), side, up * math.cos(math.radians(deg)) - ahead * math.sin(math.radians(deg))])  # noqa: E731
    n = egg(P, at(-10.0, 0, 0.6), (10.2, 9.6, 6.6), lean(-8))
    for s in (1, -1):
        n = smin(n, egg(P, at(-9.2, 6.2 * s, -1.4), (8.4, 5.0, 6.6), A), 3.0)
    n = smin(n, egg(P, at(-9.0, 0, -5.4), (8.0, 6.6, 6.0), lean(12)), 3.0)
    n = -smin(-n, -((P - at(-1.6, 0, 0)) @ g.one(ahead - up * 0.16)), 3.0)               # its front is flat, and leans back below
    d = D[cut].ravel() if own else smin(D[cut].ravel(), n, 1.6)
    if own:
        at = lambda x, y, z: tip + ahead * (x + 2.0) + side * y * 1.12 + up * (z - 2.6)       # noqa: E731
    for s in (1, -1):
        d = -smin(-d, bar(P, [at(1.5, 4.6 * s, -1.6), at(-3.0, 5.0 * s, -1.6), at(-9.0, 4.7 * s, -1.0), at(-14, 4.0 * s, -0.6)], [1.9, 2.0, 1.8, 1.2]), 0.9)
        d = -smin(-d, bar(P, [at(-1.4, 4.4 * s, -1.9), at(-4.4, 7.8 * s, -2.6), at(-8.0, 9.3 * s, -3.6)], [2.1, 1.6, 0.8]), 0.7)
        d = -smin(-d, bar(P, [at(-0.5, 6.0 * s, -2.8), at(-3.5, 9.4 * s, -4.4), at(-9.0, 12.4 * s, -5.2)], [1.1, 0.9, 0.6]), 0.6)
    if not own:
        d = -smin(-d, bar(P, [at(1.0, 0, 0.0), at(-0.6, 0, -6.0), at(-3.0, 0, -13.0)], [0.35, 0.5, 0.6]), 0.9)
    D[cut] = d.reshape(D[cut].shape)
    return tip


def nose_far(P: np.ndarray, M: dict, tip: np.ndarray) -> np.ndarray:
    """How far each spot is outside the nose's leather."""
    ahead = g.one((M['nose'] - M['occiput']) * [1, 1, 0]) * SIZE['nose']
    side, up = np.cross([0, 0, 1.0], ahead), np.array([0, 0, 1.0]) * SIZE['nose']
    A = np.stack([ahead, side, up])
    at = lambda x, y, z: tip + ahead * x + side * y + up * z                              # noqa: E731
    a, c, s = (math.radians(v) for v in (-8, 12, 0))
    lean = lambda r: np.stack([ahead * math.cos(r) + up * math.sin(r), side, up * math.cos(r) - ahead * math.sin(r)])      # noqa: E731
    n = egg(P, at(-10.0, 0, 0.6), (10.2, 9.6, 6.6), lean(a))
    for w in (1, -1):
        n = smin(n, egg(P, at(-9.2, 6.2 * w, -1.4), (8.4, 5.0, 6.6), A), 3.0)
    return smin(n, egg(P, at(-9.0, 0, -5.4), (8.0, 6.6, 6.0), lean(c)), 3.0)


###############  one sculpt through all of it  ###############
def widthwise(marks: dict, raw: np.ndarray) -> dict:
    """Marks told as [null, y, z] get their x from the sculpt: the middle of what is there on her left."""
    out = {}
    for k, v in marks.items():
        if isinstance(v, list) and len(v) == 3 and v[0] is None:
            near = raw[(np.linalg.norm(raw[:, 1:] - v[1:], axis=1) < 0.05) & (raw[:, 0] > 0.02)]
            v = [float((near[:, 0].min() + near[:, 0].max()) / 2), *v[1:]]
        out[k] = v
    return out


def main(args: argparse.Namespace) -> None:
    np.seterr(invalid='ignore', divide='ignore')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    raw = g.read(args.mesh)
    marks = widthwise(json.load(open(args.marks)), raw['V'])
    grown = (args.litres / 5.0) ** (1 / 3)                                               # what is told in mm here is told for five litres
    EYE.update({k: EYE[k] * grown for k in ('r', 'wide', 'up', 'down')})
    SIZE['nose'] = NOSE * grown
    s, M, told = g.framed(raw, {k: v for k, v in marks.items() if k not in KNOWN}, args.litres)
    into = lambda p: (np.array(p, dtype=float) @ s['R'].T - s['base']) * s['size']        # noqa: E731
    I = textured(args.mesh)
    C = colours(s, I)
    V, T = s['V'], s['T']
    face = np.linalg.norm(M['nose'] - M['occiput'])

    # the strap, by where its middle was marked and by its colour
    want = np.array([int(marks['collar'][i:i + 2], 16) / 255 for i in (1, 3, 5)])
    hue = lambda c: c / np.maximum(c.sum(axis=-1, keepdims=True), 0.15)                  # noqa: E731
    near = (np.linalg.norm(hue(C) - hue(want), axis=1) < 0.09) & (C.max(axis=1) > 0.55 * want.max()) & (V[:, 0] < M['jaw'][0]) & (V[:, 0] > M['withers'][0] - 0.05 * face) & (V[:, 2] > 0.45 * M['withers'][2])
    mid = np.median(V[near], axis=0)
    way = np.linalg.svd(V[near] - V[near].mean(axis=0), full_matrices=False)[2][2]
    way = way * np.sign(way @ (M['nose'] - M['withers']))
    near &= np.abs((V - mid) @ way) < 14
    mid = V[near].mean(axis=0)
    x, y = g.across(way)
    turn = np.arctan2((V[near] - mid) @ y, (V[near] - mid) @ x)
    ring = np.array([np.median(V[near][np.abs(np.angle(np.exp(1j * (turn - a)))) < 0.30], axis=0) for a in np.arange(40) * 2 * math.pi / 40])
    there = ~np.isnan(ring[:, 0])                                                         # a narrow strap leaves gaps
    ring = np.stack([np.interp(np.arange(40), np.arange(40)[there], ring[there, i], period=40) for i in range(3)], axis=1)
    strap = near | (g.along(V, np.concatenate([ring, ring[:1]]))[0] < 7.5)
    free = g.smoothed(T, strap.astype(float)[:, None], 2, 0.7)[:, 0] > 0.10
    for p, r in marks['smooth']:
        for sg in (1, -1):
            free |= np.linalg.norm(V - into(p) * [1, sg, 1], axis=1) < r
    for e in ('.L', '.R'):
        free |= np.linalg.norm(V - M['eye' + e], axis=1) < 12.5
    V = filled(V, T, free)
    V = eased(V, T, 3)
    print('MENDED', int(free.sum()), 'of', len(V), 'corners laid anew; strap', int(strap.sum()), flush=True)

    for p, r in marks.get('soft', []):
        near = np.maximum.reduce([g.ease(r, 0.4 * r, np.linalg.norm(V - into(p) * [1, sg, 1], axis=1)) for sg in (1, -1)])[:, None]
        V = V + (g.smoothed(T, V, 9, 0.5) - V) * near
    P, Q = finer(V, T, 2)
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    tree = BVHTree.FromPolygons(P.tolist(), F.tolist())
    ears = min(M['earroot.L'][0], M['earroot.R'][0])
    isface = (V[:, 0] > ears + 0.10 * face) & (V[:, 2] > M['jaw'][2] - 0.10 * face)
    R, t, apart = mirrored(V, T, isface, tree)
    n = g.one(np.linalg.svd(R - np.eye(3))[0][:, 0])                                     # the plane between her two sides: n . p = h
    n = n * np.sign(n[1])
    h = float(n @ t) / 2
    print('SIDES agree within %.2f mm; the plane between them leans %.1f degrees, %.1f mm off' % (apart, math.degrees(math.acos(min(1.0, abs(n[1])))), h), flush=True)

    # across the neck, under the strap: the fine head and the coarser body
    mid = ring.mean(axis=0)
    lo, hi = P.min(axis=0) - 6, P.max(axis=0) + 6
    B = gridded(P, Q, lo, hi, BODY_STEP)
    Vb, Qb = kept(*(lambda a, b: (a, b, (a - mid) @ way < 0.8))(*skinned(B, lo, BODY_STEP)))
    up = P[(P - mid) @ way > -8]
    lo, hi = up.min(axis=0) - 6, up.max(axis=0) + 10
    D = gridded(P, Q, lo, hi, HEAD_STEP)
    X = [lo[i] + np.arange(D.shape[i]) * HEAD_STEP for i in range(3)]
    i0 = int((ears + 0.02 * face - lo[0]) / HEAD_STEP)
    G = np.stack(np.meshgrid(X[0][i0:], X[1], X[2], indexing='ij'), axis=-1).reshape(-1, 3)
    side = G @ n - h
    w = g.ease(3, -3, side) * g.ease(ears + 0.06 * face, ears + 0.18 * face, G[:, 0])
    m = w > 0
    d = D[i0:].ravel()
    d[m] = d[m] * (1 - w[m]) + w[m] * sampled(D, lo, HEAD_STEP, (G[m] - t) @ np.linalg.inv(R).T)
    D[i0:] = d.reshape(D[i0:].shape)
    e = socket(M, tree)
    eyed(D, lo, HEAD_STEP, e)
    f = {'c': e['c'] @ R.T + t, **{k: e[k] @ R.T for k in ('look', 'x', 'y')}}
    eyed(D, lo, HEAD_STEP, f)
    if marks.get('nosed'):                                                               # the sculpt's own nose is good: mm its leather reaches past the pattern's
        tip = nosed(D, lo, HEAD_STEP, M, (n, h), True)
    else:
        tip = nosed(D, lo, HEAD_STEP, M, (n, h))
    Vh, Qh = kept(*(lambda a, b: (a, b, (a - mid) @ way > -0.8))(*skinned(D, lo, HEAD_STEP)))
    V2, Q2 = np.concatenate([Vb, Vh]), np.concatenate([Qb, Qh + len(Vb)])
    T2 = np.concatenate([Q2[:, [0, 1, 2]], Q2[:, [0, 2, 3]]])

    # what is what, on the new skin; and the painting's colours, for a guide
    old = BVHTree.FromPolygons(s['V'].tolist(), T.tolist())
    guide = np.zeros((len(V2), 3))
    C = np.where(strap[:, None], np.nan, C)
    C = np.where(np.isnan(C), np.nanmedian(C, axis=0), C)
    for i, p in enumerate(V2):
        _, _, j, _ = old.find_nearest(Vector(p))
        guide[i] = C[T[j]].mean(axis=0)
    guide = g.smoothed(T2, guide, 14, 0.6)
    leather = g.ease(1.0, 0.25, nose_far(V2, M, tip) - float(marks.get('nosed') or 0))
    line = into(marks['mouth'])
    fold = np.maximum(*(g.dot(g.smoothed(T2, V2, k, 0.6) - V2, g.normals(V2, T2)) * f for k, f in ((24, 1.0), (90, 0.45))))      # how far each corner lies in a fold of a mm or two, or of a few
    off = np.minimum(g.along(V2, line)[0], g.along(V2, line @ R.T + t)[0])
    lips = g.ease(0.04, 0.10, g.smoothed(T2, fold[:, None], 3, 0.6)[:, 0]) * g.ease(8.0, 5.0, off)
    lip = []
    for p in line:                                                                       # the marked line, drawn to the bottom of the fold it is by
        k = np.nonzero(np.linalg.norm(V2 - p, axis=1) < 5.0)[0]
        lip.append(V2[k[np.argmax(fold[k] - 0.02 * np.linalg.norm(V2[k] - p, axis=1))]] if len(k) else p)
    lip = np.array(lip)
    ridge = np.minimum(g.along(V2, lip)[0], g.along(V2, lip @ R.T + t)[0])
    lips = np.clip(2.4 * g.smoothed(T2, lips[:, None], 7, 0.6)[:, 0], 0, 1)
    lips = np.maximum(lips, g.ease(1.5, 0.6, ridge))
    print('LIPS', int((lips > 0.5).sum()), 'corners', np.percentile(fold[off < 6], [1, 50, 90, 99]).round(2).tolist(), flush=True)
    foot = (V2[:, 2] < 0.06 * np.linalg.norm(M['withers'] - M['tailroot']))
    down = g.ease(-0.35, -0.6, g.normals(V2, T2)[:, 2])                                  # the soles, which are dark too
    nail = foot * g.ease(0.30, 0.20, guide.max(axis=1)) * (1 - down)
    if marks.get('claws') is False:                                                      # on a dark dog what is dark is no nail
        nail, guide_ = 0 * nail, 0 * guide
    else:
        guide_ = guide
    pads = foot * g.ease(0.40, 0.25, guide_.max(axis=1)) * down
    gone = np.array([old.find_nearest(Vector(p))[3] for p in V2[(V2[:, 0] > ears) & (leather < 0.01)][::40]])
    print('KEPT the head within mm of the sculpt, middle, 95 of 100:', np.percentile(gone, [50, 95]).round(2).tolist(), flush=True)
    size = lambda A: (A / s['size'] + s['base']) @ s['R']                                 # noqa: E731
    np.savez(args.out, V=size(V2), T=T2, g_nose=leather, g_lips=lips, g_nails=nail, g_pads=pads, guide=guide, ring=size(ring), marks=json.dumps(
        {**{k: v for k, v in marks.items() if k not in KNOWN}, 'eye.L': size(e['c'] + e['look'] * EYE['r']).tolist(), 'eye.R': size(f['c'] + f['look'] * EYE['r']).tolist(), 'nose': size(tip).tolist()}),
        balls=np.array([[*size(b['c']), EYE['r'] / s['size']] for b in (e, f)]), looks=np.array([b['look'] @ s['R'] for b in (e, f)]))
    print('SKIN', len(V2), 'corners', len(Q2), 'faces;', json.dumps(told), flush=True)


def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--mesh', required=True)
    p.add_argument('--marks', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--litres', type=float, default=5.0)
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


if __name__ == '__main__':
    main(asked())
