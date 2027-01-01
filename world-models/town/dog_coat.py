"""The coat of a low skin from the painting on the sculpt it was made of: broad colours from there, drawn out along the hair.
Lying: blender -b --factory-startup --python dog_coat.py -- --skin LYING-skin.glb --sculpt LYING-rodin.glb --marks dog_marks/DOG-lying.json --as STANDING-colour.png --much 1 --out DIR/DOG-lying
Standing: the same with --over DIR/DOG, the maps groom.py made, and --eyed EYED.glb of dog_lids.py; only their colour is made anew, and keeps its fine hairs, its rims, its nose and lips.
A lying dog that is awake: --eyed as above, and --stands STANDING-eyed.glb --nose X Y Z (its nose, mm), so that the head has the standing one's colours.
Marks, mm in the skin's own frame (y up): nose, leather (how far round it the bare nose may reach), lids (a line of spots for each shut eye), toes, strap (its colour, which is no coat), like (the dog in groom.py).
--was MOVED.glb: the same skin with _WAS, where each corner was before its neck was bent. --size: texels a side of a lying dog's maps.
Marks may also have: mouth (its corners: the lips are then a thin brown line), warm (how much of the grey goes out of a red coat's head), ears (where they are, to be a shade deeper), dust (how much of the grey about the mouth stays, 0 to 1), even (places to calm: x, y, z, how far round), plain (pale specks to paint over, the same way), tan (marks to paint, the same way).
--as: a colour map whose middle tone this one takes, --much of the way, so that a dog does not change colour as she gets up.
A lying dog's hair lies away from the nose along the skin, by the heat method: over the back, down the legs, out to the tail's tip.
"""
###############  what is asked  ###############
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groom as g                                                                       # noqa: E402
from dog_lids import opened, welded                                                     # noqa: E402

SHEET = g.SHEET
LONG = ([0, 14, 55, 120, 200], [1.6, 1.9, 2.8, 4.6, 6.4])                               # mm from the nose along the skin, mm of hair
REST = {'colour': [0.5, 0.35, 0.25], 'normal': [0.5, 0.5, 1.0], 'comb': [0.5, 0.5, 0.0]}


###############  the sculpt on the skin  ###############
def sculpted(path: str) -> dict:
    """The sculpt with y up: corners, triangles, a triangle's uv, its painting."""
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()
    o = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
    me = o.data
    me.calc_loop_triangles()
    P = np.array([o.matrix_world @ v.co for v in me.vertices])
    uv = np.array([d.uv for d in me.uv_layers.active.data])
    I = max((i for i in bpy.data.images if i.size[0]), key=lambda i: i.size[0])
    A = np.zeros(I.size[0] * I.size[1] * 4, dtype=np.float32)
    I.pixels.foreach_get(A)
    return {'V': np.stack([P[:, 0], P[:, 2], -P[:, 1]], axis=1), 'T': np.array([t.vertices for t in me.loop_triangles]), 'uv': uv[np.array([t.loops for t in me.loop_triangles])], 'I': A.reshape(I.size[1], I.size[0], 4)[..., :3].astype(float)}


def turned(x: np.ndarray, y: np.ndarray) -> tuple:
    """The size, turn and shift that bring spots x nearest to their fellows y: A, t."""
    a, b = x - x.mean(axis=0), y - y.mean(axis=0)
    U, S, W = np.linalg.svd(b.T @ a)
    E = np.array([1, 1, np.sign(np.linalg.det(U @ W))])
    A = (S * E).sum() / (a * a).sum() * (U * E) @ W
    return A, y.mean(axis=0) - A @ x.mean(axis=0)


def closer(some: np.ndarray, tree: BVHTree, A: np.ndarray, t: np.ndarray, keep: float, times: int) -> tuple:
    """A and t bettered step by step, keep of a hundred spots counting; and how far off the spots then are: middle, 99 of 100, most."""
    for _ in range(times):
        hit = [tree.find_nearest(Vector(q)) for q in some @ A.T + t]
        to, d = np.array([h[0] for h in hit]), np.array([h[3] for h in hit])
        ok = d <= np.percentile(d, keep)
        A, t = turned(some[ok], to[ok])
    return A, t, np.percentile(d, [50, 99, 100]) / np.cbrt(np.linalg.det(A))


def seen_on(P: np.ndarray, N: np.ndarray, tree: BVHTree, S: dict) -> tuple:
    """The painting of S at the spot of it nearest to each P, and how far that is."""
    C, far = np.zeros((len(P), 3)), np.zeros(len(P))
    h, wide = S['I'].shape[:2]
    for i, (p, n) in enumerate(zip(P, N)):
        q, f, j, d = tree.find_nearest(Vector(p))
        if f.dot(Vector(n)) < -0.2:                                                     # the other side of an ear
            hit = tree.ray_cast(Vector(p + n * 3), Vector(-n), 8)
            if hit[0] is not None and hit[1].dot(Vector(n)) > 0:
                q, f, j, d = hit
        A = S['V'][S['T'][j]]
        e, k, r = A[1] - A[0], A[2] - A[0], np.array(q) - A[0]
        ee, ek, kk, re, rk = e @ e, e @ k, k @ k, r @ e, r @ k
        det = max(ee * kk - ek * ek, 1e-12)
        b, c = np.clip((kk * re - ek * rk) / det, 0.02, 0.96), np.clip((ee * rk - ek * re) / det, 0.02, 0.96)
        x = S['uv'][j][0] * max(1 - b - c, 0) + S['uv'][j][1] * b + S['uv'][j][2] * c
        C[i], far[i] = S['I'][min(int(x[1] * h), h - 1), min(int(x[0] * wide), wide - 1)], np.linalg.norm(np.array(q) - p)
    return C, far


def laid(V: np.ndarray, T: np.ndarray, R: np.ndarray, F: np.ndarray, ahead: np.ndarray, hinge: np.ndarray) -> tuple:
    """R brought onto V by size, turn and shift, tried from twelve sides; once for the body, and once for the head (ahead: which corners of V are ahead of the strap) if its neck was bent since; and how far V lies from them, mm: middle, 99 of 100, most."""
    volume = lambda V, T: abs(np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() / 6)      # noqa: E731
    tree, some = BVHTree.FromPolygons(R.tolist(), F.tolist()), V[np.random.default_rng(1).choice(len(V), 700, False)]
    best = None
    for yaw in np.radians(np.arange(0, 360, 30)):
        c, s = math.cos(yaw), math.sin(yaw)
        A = (volume(R, F) / volume(V, T)) ** (1 / 3) * np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        t = R.mean(axis=0) - A @ V.mean(axis=0)
        A, t, off = closer(some, tree, A, t, 90, 40)
        if best is None or off[0] < best[0][0]:
            best = (off, A, t)
    off, A, t = best
    if off[0] < 0.5:
        R = (R - t) @ np.linalg.inv(A).T
        return R, R, [off.round(2).tolist()]
    out, told, rng = [], [], np.random.default_rng(2)
    for part in (~ahead, ahead):                                                        # the body first, and the head from where the body then lies
        own, tries = V[np.nonzero(part)[0]], []
        own = own[rng.choice(len(own), min(len(own), 700), False)]
        for tilt in np.radians([0] if part is not ahead else np.arange(-50, 51, 10)):
            c, s = math.cos(tilt), math.sin(tilt)
            Q = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])                            # the head nods about the neck's own end
            a, b = A @ Q, A @ (hinge - Q @ hinge) + t
            for keep in (50, 75):
                a, b, o = closer(own, tree, a, b, keep, 40)
            tries.append((o[0], a, b, o))
        _, a, b, o = min(tries, key=lambda x: x[0])
        if part is not ahead:
            A, t = a, b
        out.append((R - b) @ np.linalg.inv(a).T)
        told.append(o.round(2).tolist())
    return out[0], out[1], told


###############  the way the hair lies  ###############
def away(V: np.ndarray, F: np.ndarray, start: np.ndarray, near: list) -> tuple:
    """At each corner the way straight on from the start along the skin, and how far it is by then, mm."""
    n = len(V)
    a, b, c = (V[F[:, i]] for i in range(3))
    N = np.cross(b - a, c - a)
    twice = np.maximum(np.linalg.norm(N, axis=1), 1e-9)
    N = N / twice[:, None]
    L, M = np.zeros((n, n)), np.zeros(n)
    for i in range(3):
        p, q, r = F[:, i], F[:, (i + 1) % 3], F[:, (i + 2) % 3]
        cot = np.clip(((V[p] - V[r]) * (V[q] - V[r])).sum(axis=1) / twice, 0.02, 20) / 2
        np.add.at(L, (p, q), -cot)
        np.add.at(L, (q, p), -cot)
        np.add.at(L, (p, p), cot)
        np.add.at(L, (q, q), cot)
        np.add.at(M, p, twice / 6)
    h = np.mean(np.linalg.norm(b - a, axis=1))
    hot = np.exp(-(np.linalg.norm(V - start, axis=1) / 5.0) ** 2) * M
    u = np.linalg.solve(np.diag(M) + 6 * h * h * L, hot)
    u = np.log(np.maximum(u, 1e-300))                                                   # the same way, and no loss far off
    G = sum(u[F[:, i]][:, None] * np.cross(N, V[F[:, (i + 2) % 3]] - V[F[:, (i + 1) % 3]]) for i in range(3)) / twice[:, None]
    X = -g.one(G)
    div = np.zeros(n)
    for i in range(3):
        p, q, r = F[:, i], F[:, (i + 1) % 3], F[:, (i + 2) % 3]
        e, f = V[q] - V[p], V[r] - V[p]
        ce = np.clip(((V[p] - V[r]) * (V[q] - V[r])).sum(axis=1) / twice, 0.02, 20)
        cf = np.clip(((V[p] - V[q]) * (V[r] - V[q])).sum(axis=1) / twice, 0.02, 20)
        np.add.at(div, p, (ce * (e * X).sum(axis=1) + cf * (f * X).sum(axis=1)) / 2)
    far = np.linalg.solve(L + np.eye(n) * 1e-9 * M.mean(), -div)
    way = np.zeros((n, 3))
    for i in range(3):
        np.add.at(way, F[:, i], X * twice[:, None])
    out = np.zeros((n, 3))
    np.add.at(out, F.ravel(), np.repeat(N * twice[:, None], 3, axis=0))
    out = g.one(out)
    for _ in range(6):
        way = way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        way = np.array([way[i] + way[list(j)].mean(axis=0) if j else way[i] for i, j in enumerate(near)])
        way -= out * (way * out).sum(axis=1, keepdims=True)
    return g.one(way), far - far[np.argmin(np.linalg.norm(V - start, axis=1))]


def beside(P: np.ndarray, line: np.ndarray) -> np.ndarray:
    """mm from a line of spots."""
    L = np.concatenate([a + (b - a) * np.linspace(0, 1, 24)[:, None] for a, b in zip(line, line[1:])])
    return np.linalg.norm(P[:, None] - L[None], axis=2).min(axis=1)


def written_map(path: str) -> np.ndarray:
    """A map as its file has it, rows going up."""
    return np.array(bpy.data.images.load(path).pixels[:]).reshape(SHEET, SHEET, 4)[..., :3]


def shrunk(I: np.ndarray, size: int) -> np.ndarray:
    """A map at fewer texels a side, each the mean of what it covers."""
    if size == len(I):
        return I
    k = len(I) / size
    M = np.array([[max(0.0, min((i + 1) * k, j + 1) - max(i * k, j)) / k for j in range(len(I))] for i in range(size)])
    return np.einsum('ai,ijc,bj->abc', M, I, M, optimize=True)


def light(A: np.ndarray) -> np.ndarray:
    return np.where(A <= 0.04045, A / 12.92, ((A + 0.055) / 1.055) ** 2.4)


def broad(P: np.ndarray, A: np.ndarray, size: float) -> np.ndarray:
    """Values at spots without anything finer than size mm, over seams and all."""
    lo = P.min(axis=0) - 2 * size
    n = ((P.max(axis=0) - lo) / size).astype(int) + 4
    q = (P - lo) / size
    i, f = np.floor(q).astype(int), q - np.floor(q)
    corner = [((x, y, z), np.where(x, f[:, 0], 1 - f[:, 0]) * np.where(y, f[:, 1], 1 - f[:, 1]) * np.where(z, f[:, 2], 1 - f[:, 2])) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    at = [(((i[:, 0] + x) * n[1] + i[:, 1] + y) * n[2] + i[:, 2] + z, w) for (x, y, z), w in corner]
    sums, many = np.zeros((n.prod(), A.shape[1])), np.zeros(n.prod())
    for k, w in at:
        many += np.bincount(k, w, n.prod())
        for c in range(A.shape[1]):
            sums[:, c] += np.bincount(k, w * A[:, c], n.prod())
    sums = sums / np.maximum(many, 1e-9)[:, None]
    return sum(sums[k] * w[:, None] for k, w in at)


###############  the maps  ###############
def main(args: argparse.Namespace) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    (a, T), rng = opened(args.skin)[0]['skin'], np.random.default_rng(7)
    marks = json.load(open(args.marks))
    dog = g.DOGS[marks['like']]
    V, uv = a['POSITION'].astype(float) * 1000, a['TEXCOORD_0'].astype(float)
    low = {'V': V, 'T': T, 'uv': np.stack([uv[T][..., 0], 1 - uv[T][..., 1]], axis=-1), 'N': g.one(a['NORMAL'].astype(float))}
    S = sculpted(args.sculpt)
    ex = opened(args.skin)[1]
    ahead = lambda P: ((P - np.array(ex['collar']['at']) * 1000) @ np.array(ex['collar']['way']) > 0) & (P[:, 1] > marks['nose'][1] - 70)  # noqa: E731
    Vs = opened(args.was)[0]['skin'][0]['_WAS'].astype(float) * 1000 if args.was else V                                                    # each corner's place in the sculpt's own stance
    S['V'], over_head, off = laid(Vs, T, S['V'], S['T'], ahead(V), np.array(ex['collar']['at']) * 1000)
    W, inv, F, near, _ = welded(V, T)
    way_, far_ = away(W, F, np.array(marks['nose']), [sorted(j) for j in near])

    m = g.sheeted(low)
    on = m['tri'] >= 0
    t, w = m['tri'][on], m['w'][on]
    w = w / w.sum(axis=1, keepdims=True)
    at = lambda A: (A[T[t]] * w[..., None]).sum(axis=1)                                  # noqa: E731
    P, N = at(V), g.one(at(low['N']))
    way, far = at(way_[inv]), (far_[inv][T[t]] * w).sum(axis=1)
    way = g.one(way - N * g.dot(way, N)[:, None])
    flat = g.one(np.stack([g.dot(way, m['u'][t]), g.dot(way, m['v'][t])], axis=1))
    dirs = np.zeros((SHEET, SHEET, 2))
    dirs[on] = flat
    if args.over:
        had = {k: written_map(args.over + '-' + k + '.png') for k in REST}
        flat = g.one(had['comb'][on][:, :2] * 2 - 1)
        dirs[on] = flat
        way = g.one(m['u'][t] * flat[:, :1] + m['v'][t] * flat[:, 1:])
    mm = m['mm'][t]
    over = g.crossed(P, way, dirs, on, mm)

    front, Ps = ahead(P), at(Vs)
    C = np.zeros((len(P), 3))
    for part, R in ((~front, S['V']), (front, over_head)):
        C[part] = seen_on(Ps[part], N[part], BVHTree.FromPolygons(R.tolist(), S['T'].tolist()), {**S, 'V': R})[0]
    C = light(C)

    blue = g.linear(marks['strap'])                                                     # what is strap, or has its colour cast on it, is filled from the coat beside it
    hide = np.array([0.35, 0.13, 0.05]) if 'coat' not in dog else g.linear(dog['coat'][0])
    of = lambda A: A / np.maximum(A.sum(axis=-1, keepdims=True), 1e-6)                  # noqa: E731
    lean = ((of(C) - of(hide)) @ (of(blue) - of(hide))) / ((of(blue) - of(hide)) ** 2).sum()
    tip = np.linalg.norm(P - marks['nose'], axis=1)
    toe = np.min([np.linalg.norm(P - q, axis=1) for q in marks['toes']], axis=0)
    ring = opened(args.skin)[0].get('collar')
    by = np.full(len(P), 99.0)
    if ring:
        from mathutils.kdtree import KDTree
        kd = KDTree(len(ring[0]['POSITION']))
        for i, q in enumerate(ring[0]['POSITION'].astype(float) * 1000):
            kd.insert(q, i)
        kd.balance()
        by = np.array([kd.find(p)[2] for p in P])
    under = (by < (9 if 'coat' not in dog else 14)) | ((lean > 0.35) & (by < 24))
    grid = np.zeros((SHEET, SHEET), dtype=bool)
    grid[on] = under
    good = np.nonzero(~under & (by < 34))[0]
    good = good[rng.permutation(len(good))[:2500]]
    for part in np.array_split(np.nonzero(under)[0], 40):
        if len(part) and len(good):
            k = np.exp(-(np.linalg.norm(P[part][:, None] - P[good][None], axis=2) / 6.0) ** 2) + 1e-15
            C[part] = (k @ C[good]) / k.sum(axis=1, keepdims=True)

    leather = g.ease(1.10, 0.75, tip / marks['leather']) * g.ease(0.110, 0.060, broad(P, C, 2.5) @ [0.3, 0.6, 0.1])
    steps = np.clip(4.0 / mm, 2, 16)
    soft = np.zeros((SHEET, SHEET))
    drawn = np.zeros_like(C)
    for i in range(3):                                                                  # the painting's weave goes as it is drawn out along the hair
        soft[on] = C[:, i]
        drawn[:, i] = g.drawn(soft, dirs, on, steps, over)
    C = drawn + (C - drawn) * np.maximum(leather, 0.0)[:, None]
    stand = written_map(getattr(args, 'as')).reshape(-1, 3)
    stand = light(stand[np.abs(stand - REST['colour']).max(axis=1) > 0.004])
    red = lambda A: A[(A[:, 0] > 1.4 * A[:, 1]) & (A[:, 0] > 0.10)] if marks['like'] == 'poppy' else A   # noqa: E731
    gain = np.median(red(stand), axis=0) / np.median(red(C), axis=0)
    C = C * (1 + (gain - 1) * args.much)
    if marks['like'] == 'poppy':                                                        # no violet in the shades of a red coat
        C[:, 2] = np.minimum(C[:, 2], 0.62 * C[:, 1])
    if args.over:
        old, wet = light(had['colour'][on]), 1 - had['normal'][on][:, 2]
        (now, ex), lum = opened(args.eyed), lambda A: A @ [0.3, 0.6, 0.1]                # noqa: E731
        eyed = [{'c': np.array(e['at']) * 1000, 'r': e['r'] * 1000, 'look': g.one(np.array(e['look'])), 'rim': np.array(r) * 1000, 'clean': dog.get('clean', 6.0)} for e, r in zip(ex['eyes'], ex['rims'])]
        to_eye = np.min([np.linalg.norm(P - e['c'], axis=1) for e in eyed], axis=0)
        if 'coat' in dog:                                                               # painted shine on a dark coat is no colour of it; the brow's spots and the skin beside the nose are the photographs'
            _, lo, hi, _ = dog['coat']
            sat = 1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4)
            base = g.linear(dog['coat'][0])
            red = g.ease(1.25, 1.6, old[:, 0] / np.maximum(old[:, 1], 1e-4) / (base[0] / base[1])) * g.ease(120, 150, tip) * g.ease(0.10, 0.05, lum(broad(P, old, 6.0)))
            plain = old + (base * np.minimum(lum(old) / lum(base), 1.15)[:, None] - old) * red[:, None]      # a speck of the strap's red is no hair
            C = C + (plain - C) * (0.9 * g.ease(hi, lo, sat) * g.ease(0.30, 0.10, lum(C)) * g.ease(60, 95, tip))[:, None]
            C = C + (old - C) * (g.ease(0.035, 0.07, lum(broad(P, old, 1.5))) * g.ease(40, 32, to_eye) * (P[:, 1] > eyed[0]['c'][1] + 6))[:, None]
            C = C + (old - C) * (marks.get('beside', 0.0) * g.ease(48, 22, tip))[:, None]
            C[:, 2] = np.minimum(C[:, 2], np.maximum(0.62 * C[:, 1], np.minimum(C[:, 0], C[:, 1]) * 1.0))
        C = g.lidded(C, at(now['skin'][0]['POSITION'].astype(float) * 1000), eyed, dog)[0]
        fine = np.clip((old @ [0.3, 0.6, 0.1]) / np.maximum(broad(P, old, args.fine) @ [0.3, 0.6, 0.1], 1e-4), 0.55, 1.6)
        fine = 1 + (fine - 1) * g.ease(6.0, 14.0, by)
        if marks.get('dust'):                                                           # grey about the mouth: what is said of it stays, over tan
            sat = 1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4)
            tan = np.median(C[(tip > 40) & (tip < 90) & (sat > 0.5) & (lum(C) > 0.07)], axis=0)
            grey = g.ease(0.66, 0.42, sat) * g.ease(0.05, 0.12, lum(C)) * g.ease(85, 65, tip) * g.ease(0.5, 0.1, wet)
            C += (tan * (lum(C) / lum(tan))[:, None] ** 0.15 - C) * (grey * np.clip(1 - marks['dust'] - 0.15 * g.noise(P, 5.0, 81), 0, 1))[:, None]
        for q in marks.get('even', []):                                                 # patches where two pictures met: only the broad colour of the place stays
            w = g.ease(q[3], 0.6 * q[3], np.linalg.norm(P - q[:3], axis=1)) * g.ease(0.3, 0.05, wet)
            C += (broad(P, C, 15.0) - C) * w[:, None]
            fine = 1 + (fine - 1) * (1 - 0.8 * w)
        for q in marks.get('plain', []):                                                # pale specks on a dark coat: the coat's own colour, but for its tan marks
            sat = 1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4)
            w = g.ease(q[3], 0.55 * q[3], np.linalg.norm(P - q[:3], axis=1)) * g.ease(0.3, 0.05, wet)
            w = w * (1 - broad(P, (g.ease(0.64, 0.74, sat) * g.ease(0.06, 0.09, lum(C)) * (P[:, 1] > eyed[0]['c'][1] + 6))[:, None], 3.0)[:, 0])
            C += (base * np.clip(lum(C) / lum(base), 0.7, 1.35)[:, None] ** 0.6 - C) * w[:, None]
            fine = 1 + (fine - 1) * (1 - 0.7 * w)
        C = C * fine[:, None] ** 0.8
        wet_too = wet
        if marks.get('ears'):                                                           # a shade deeper than the coat: how far out they begin, how low they hang, from where to where along the head
            out, low_, hind, fore = marks['ears']
            C = C * (1 - np.array([0.30, 0.38, 0.40]) * (g.ease(out, out + 7, np.abs(P[:, 0])) * g.ease(low_, low_ + 12, P[:, 1]) * g.ease(hind, hind + 12, P[:, 2]) * g.ease(fore, fore - 12, P[:, 2]))[:, None])
        if marks.get('warm'):                                                           # a red coat has no grey and no green in it
            sat = 1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4)
            tan = np.median(C[(tip > 40) & (tip < 110) & (sat > 0.7) & (lum(C) > 0.12)], axis=0)
            w = marks['warm'] * g.ease(0.76, 0.60, sat) * g.ease(0.03, 0.09, lum(C)) * g.ease(150, 120, tip) * g.ease(0.3, 0.05, wet * (tip < 32))
            C += (tan * (lum(C) / lum(tan))[:, None] ** 0.8 - C) * w[:, None]
        soft = np.zeros(len(P))
        if marks.get('mouth'):                                                          # no black lips: the sculpt's own soft mouth, and in it a thin brown line that ends before the corner
            lips = g.ease(0.02, 0.10, wet) * g.ease(18, 24, tip) * g.ease(eyed[0]['r'] + 6, eyed[0]['r'] + 12, to_eye)
            soft = lips
            wet_too = wet * (1 - lips)
            corner = np.min([np.linalg.norm(P - q, axis=1) for q in marks['mouth']], axis=0)
            line = lips * g.ease(0.50, 0.69, wet) * g.ease(3.0, 16.0, corner)
            C += (np.maximum(C, 0.45 * broad(P, C, 9.0)) - C) * lips[:, None]           # nor any black the sculpt had there
            C += (np.array([0.060, 0.026, 0.014]) - C) * (0.60 * line)[:, None]
        for c in marks.get('corners', []):                                              # the lips end where the mouth's hollow was
            d = np.linalg.norm(P - c, axis=1)
            ring = np.nonzero((d > 8) & (d < 14) & (wet < 0.1))[0]
            ring = ring[lum(C[ring]) > 0.6 * np.median(lum(C[ring]))][::3]
            fix = np.nonzero(d < 10)[0]
            k = np.exp(-(np.linalg.norm(P[fix][:, None] - P[ring][None], axis=2) / 5.0) ** 2) + 1e-12
            C[fix] += ((k @ C[ring]) / k.sum(axis=1, keepdims=True) - C[fix]) * g.ease(9.5, 6.0, d[fix])[:, None]
            wet_too = wet_too * g.ease(5.5, 9.0, d)
        C = C + (old - C) * g.ease(0.12, 0.5, wet_too)[:, None]
        if 'coat' in dog:                                                               # below the head the dark of the coat has one colour, whatever the strap's fill left there
            dark = g.ease(0.075, 0.035, lum(C)) * g.ease(120, 160, tip)
            C += (base * (lum(C) / lum(base))[:, None] - C) * (0.8 * dark)[:, None]
        x, y, half = marks['pad']
        u, v = (P[:, 0] - x) / half, (P[:, 1] - y) / half
        pad = g.ease(0.25, 0.6, wet) * g.ease(1.25, 1.05, np.hypot(u, v)) * g.ease(-0.15, 0.25, N[:, 2] + 0.4 * np.abs(N[:, 0])) * (tip < 2.2 * half)
        size = marks['nostrils']
        hole = np.zeros(len(P))
        if size:                                                                        # a comma each: a round hole, and from it a slit out and down to the side
            a = np.abs(u)
            round_ = np.hypot((a - 0.43) / 0.17, (v + 0.20) / 0.15) / size
            t_ = np.clip((a - 0.43) / 0.50, 0, 1)
            slit = np.abs(v + 0.24 + 0.16 * t_ - 0.10 * t_ ** 3) / (size * (0.105 - 0.065 * t_)) + 9 * ((a < 0.40) | (a > 0.94))
            hole = pad * np.maximum(g.ease(1.15, 0.80, round_), 0.9 * g.ease(1.3, 0.7, slit))
        cut = pad * g.ease(0.055, 0.015, np.abs(u)) * g.ease(0.15, -0.10, v)
        C = C * (1 - 0.30 * pad * g.ease(0.2, 0.9, g.noise(P, 1.1, 71)))[:, None]
        C = C + (np.array([0.0035, 0.0022, 0.0020]) - C) * np.maximum(0.93 * hole, 0.65 * cut)[:, None]
        high = np.zeros((SHEET, SHEET))                                                 # mm: the leather's grain, the middle groove, the holes
        high[on] = pad * (0.10 * g.noise(P, 1.1, 71) + 0.05 * g.noise(P, 2.3, 72)) - 0.45 * cut - 0.6 * hole
        gy, gx = np.gradient(g.grown(high, on, 3)[0])
        was = had['normal'][on][:, :2] * 2 - 1
        bend = np.clip(was - np.stack([gx[on] / mm, gy[on] / mm], axis=1), -0.9, 0.9)
        for name, v_ in (('colour', g.written(np.clip(C, 0.001, 1))), ('normal', np.column_stack([bend * 0.5 + 0.5, 1 - np.maximum(wet_too, 0) * (1 - 0.6 * hole)]))):
            I = np.zeros((SHEET, SHEET, 3))
            I[on] = v_
            I, left = g.grown(I, on, 12)
            I[~left] = REST[name]
            g.saved(args.out + '-' + name + '.png', I[::-1])
        comb = had['comb']                                                              # and short hair over it
        comb[on] = np.column_stack([comb[on][:, :2], np.maximum(comb[on][:, 2], soft * 1.6 / g.FULL)])
        I, left = g.grown(comb, on, 12)
        I[~left] = REST['comb']
        g.saved(args.out + '-comb.png', I[::-1])
        print('STANDING ' + json.dumps({'skin off the sculpt, mm: middle, 99 of 100, most': off, 'colour taken times': gain.round(2).tolist()}), flush=True)
        return
    dye = lambda C, to, w: C + (to - C) * np.clip(w, 0, 1)[:, None]                      # noqa: E731

    rim, own, wet_ = np.zeros(len(P)), np.zeros(len(P)), np.zeros(len(P))
    if 'coat' in dog:                                                                   # painted shine is no colour of a dark coat
        base, lo, hi, _ = dog['coat']
        lum, base, sat = C @ [0.3, 0.6, 0.1], g.linear(base), 1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4)
        dull = np.maximum(g.ease(hi, lo, sat) * g.ease(0.30, 0.10, lum), g.ease(0.06, 0.03, lum) * 0.8)
        C = dye(C, base * np.clip(0.80 + 0.30 * np.log(np.maximum(lum, 1e-3) / np.median(lum)), 0.6, 1.3)[:, None], 0.9 * dull)
    for q in marks.get('tan', []):                                                      # his marks where the sculpt had no coat: x, y, z, how far round
        lum = C @ [0.3, 0.6, 0.1]
        paws = (1 - C.min(axis=1) / np.maximum(C.max(axis=1), 1e-4) > 0.65) & (lum > 0.10) & (P[:, 1] < marks['nose'][1] - 70)
        d = np.linalg.norm((P - q[:3]) * [1.0, 1.35, 1.0] + [0, 0.35, 0] * np.abs(P[:, :1] - q[0]), axis=1) + 9 * g.noise(P, 17.0, 91) + 4 * g.noise(P, 6.0, 92)
        up = light(written_map(getattr(args, 'as')).reshape(-1, 3))
        bright = up[(up[:, 2] < 0.35 * up[:, 0]) & (up @ [0.3, 0.6, 0.1] > 0.12)]
        C = dye(C, 0.35 * np.median(C[paws], axis=0) + 0.65 * np.median(bright, axis=0), 0.80 * g.ease(q[3] + 10, q[3] - 22, d))
    if args.stands:                                                                     # its head has the colours of the standing one, laid on it by the eyes and the nose
        (up, ux), I = opened(args.stands), written_map(getattr(args, 'as'))
        a, F_ = up['skin']
        U = a['POSITION'].astype(float) * 1000
        uv_ = a['TEXCOORD_0'].astype(float)[F_]
        A, b = turned(*[np.array([*[np.array(e['at']) * 1000 for e in sorted(x['eyes'], key=lambda e: e['at'][0])], q]) for x, q in ((ex, marks['nose']), (ux, args.nose))])
        tree_ = BVHTree.FromPolygons(U.tolist(), F_.tolist())
        face = np.nonzero(ahead(V) & (np.linalg.norm(V - marks['nose'], axis=1) < 135))[0]
        A, b, o = closer(V[face], tree_, A, b, 65, 40)
        off = off + [{'the standing head': o.round(2).tolist()}]
        k = np.cbrt(np.linalg.det(A))
        some = np.nonzero(front)[0]
        Q, M_ = P[some] @ A.T + b, g.one(N[some] @ A.T)
        T_ = {'V': U, 'T': F_, 'uv': np.stack([uv_[..., 0], 1 - uv_[..., 1]], axis=-1)}
        head, gap = seen_on(Q, M_, tree_, {**T_, 'I': I})
        n_, _ = seen_on(Q, M_, tree_, {**T_, 'I': written_map(getattr(args, 'as').replace('-colour', '-normal'))})
        share = g.ease(9.0, 4.0, gap / k)
        own[some] = np.clip(broad(P[some], share[:, None], 7.0)[:, 0] * 1.6 - 0.5, 0, 1)
        own *= g.ease(12, 24, by)
        C[some] += (light(head) - C[some]) * own[some][:, None]
        wet_[some] = (1 - n_[:, 2]) * own[some]
    if args.eyed:
        now, ex_ = opened(args.eyed)
        eyed = [{'c': np.array(e['at']) * 1000, 'r': e['r'] * 1000, 'look': g.one(np.array(e['look'])), 'rim': np.array(r) * 1000, 'clean': 9.0} for e, r in zip(ex_['eyes'], ex_['rims'])]
        near_eye = np.min([np.linalg.norm(P - e['c'], axis=1) - e['r'] for e in eyed], axis=0)
        wet_ *= g.ease(4, 9, near_eye)
        C, rim = g.lidded(C, at(now['skin'][0]['POSITION'].astype(float) * 1000), eyed, dog)
        leather = leather * (1 - own)
    for line in marks['lids']:
        d = beside(P, np.array(line))
        out = np.nonzero((d > 6.5) & (d < 11))[0][::4]
        fix = np.nonzero(d < 7)[0]
        k = np.exp(-(np.linalg.norm(P[fix][:, None] - P[out][None], axis=2) / 5.0) ** 2) + 1e-12
        mean = (k @ C[out]) / k.sum(axis=1, keepdims=True)
        C[fix] += (mean - C[fix]) * (0.75 * g.ease(7.0, 3.0, d[fix]))[:, None]
        C = dye(C, g.linear(dog['lids']), 0.55 * g.ease(3.6, 0.6, d))
        rim = np.maximum(rim, g.ease(1.15, 0.45, d))

    grain = np.zeros((SHEET, SHEET))
    grain[on] = g.noise(P, 0.9, 51) * 0.6 + g.noise(P, 1.7, 52) * 0.4
    lock = g.drawn(grain, dirs, on, np.clip(4.5 / mm, 3, 20), over)
    lock = np.clip((lock - lock.mean()) / lock.std(), -2.5, 2.5)
    bare = np.maximum.reduce([leather, rim, g.ease(0.15, 0.5, wet_)])
    long = np.interp(far, *LONG)
    tail = np.linalg.norm(P - P[np.argmax(far)], axis=1)
    long = np.where(tail < 24, np.minimum(long, 1.4 + 0.20 * tail), long)               # else the tail ends ragged
    long = np.where(toe < 22, np.minimum(long, 2.2 + 0.15 * toe), long) * (1 - bare)
    furry = g.ease(0.8, 3.5, long) * (1 - bare)
    C = C * (1 + 0.045 * lock * furry * (1 - own))[:, None]
    C = dye(dye(C, g.linear(dog['nose']), 0.93 * leather), g.linear(dog['rim']), rim)
    high = np.zeros((SHEET, SHEET))
    high[on] = lock * furry
    gy, gx = np.gradient(g.grown(high, on, 3)[0])
    normal = g.one(np.stack([-gx[on] * 0.085 / mm, -gy[on] * 0.085 / mm, np.ones(len(P))], axis=1))
    wet = np.maximum.reduce([0.8 * rim, 0.7 * leather, wet_])
    maps = {'colour': g.written(np.clip(C, 0.001, 1)), 'normal': np.column_stack([normal[:, :2] * 0.5 + 0.5, 1 - wet]), 'comb': np.column_stack([flat * 0.5 + 0.5, np.clip(long * (by > 7) / g.FULL, 0, 1)])}
    for name, v in maps.items():
        I = np.zeros((SHEET, SHEET, 3))
        I[on] = v
        I, left = g.grown(I, on, 12)
        I[~left] = REST[name]
        g.saved(args.out + '-' + name + '.png', shrunk(I, args.size)[::-1])
    print('LYING ' + json.dumps({'skin off the sculpt, mm: middle, 99 of 100, most': off, 'tail ends at': P[np.argmax(far)].round().tolist(), 'mm a texel': np.percentile(mm, [5, 50, 95]).round(2).tolist(), 'colour taken times': gain.round(2).tolist(), 'of the coat under the strap %': round(float(under.mean() * 100), 1),
                                 'nose to farthest hair, mm along the skin': round(float(far.max())), 'hair mm': np.percentile(long, [2, 50, 98]).round(1).tolist(), 'nose cm2': round(float((leather * mm * mm).sum() / 100), 1)}), flush=True)


def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    for k in ('skin', 'sculpt', 'marks', 'as', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--over', default='')
    p.add_argument('--eyed', default='')
    p.add_argument('--stands', default='')
    p.add_argument('--nose', type=float, nargs=3)
    p.add_argument('--much', type=float, default=0.45)
    p.add_argument('--size', type=int, default=SHEET)
    p.add_argument('--was', default='')
    p.add_argument('--fine', type=float, default=5.0)
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


if __name__ == '__main__':
    main(asked())
