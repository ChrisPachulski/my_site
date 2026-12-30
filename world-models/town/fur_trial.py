# A trial, not the town's: today's Poppy as a furred dog's files, for src/world/village/fur.js.
#   blender --background --factory-startup --python fur_trial.py -- OUT
# Writes OUT/fur-poppy.glb (skin, cards) and OUT/{colour,normal,comb}.ppm, 1024 square; the form is told in fur.js.
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bpy                                                  # noqa: E402
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402
from mathutils.bvhtree import BVHTree                       # noqa: E402
import companions                                           # noqa: E402
import dachshunds as D                                      # noqa: E402
from heads import ease                                      # noqa: E402
from sculpt import F32, noise                               # noqa: E402

N_ = 1024
SHORT = 0.62                                                # of the lengths below: a smooth coat lies close, and longer it is a setter's
FULL = 0.020                                                # metres of hair at a full blue in the comb map
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)      # noqa: E731


def combed(P, bone, dog):
    """The way the hair lies (a vector a spot) and how long it is, in metres, of a dog of the breed's own size."""
    n, x, y, z = len(P), P[:, 0], P[:, 1], P[:, 2]
    way, long = np.tile([0.0, -0.25, -1.0], (n, 1)), np.full(n, 0.013)
    has = lambda *names: np.array([b.split('.')[0].split('~')[0] in names for b in bone])      # noqa: E731
    side = ease(0.02, 0.05, np.abs(x))
    trunk = has('body', 'chest')
    way[trunk, 1] = -0.15 - 0.55 * side[trunk]
    long[trunk] = 0.012 + 0.006 * ease(0.15, 0.20, z[trunk]) + 0.004 * ease(0.13, 0.09, y[trunk])      # the breast's and the belly's are longest
    k = has('neck')
    way[k], long[k] = [0, -0.73, -0.68], 0.015
    k = has('head')
    h = P - D.HEAD
    way[k] = np.stack([0.35 * np.sign(x) * side, -0.25 * side, -np.ones(n)], axis=1)[k]
    long[k] = (0.0035 + 0.0055 * ease(0.060, -0.010, h[:, 2]))[k]
    eye = np.min([np.linalg.norm(h - D.EYE * [s, 1, 1], axis=1) for s in (-1, 1)], axis=0)
    long[k] *= ease(0.0115, 0.0175, eye)[k] * ease(0.136, 0.126, h[:, 2])[k]
    k = has('ear')
    way[k], long[k] = [0, -1, -0.12], 0.011
    k = has('lids')
    long[k] = 0.0
    k = has('fore', 'hind', 'fore-low', 'hind-low')
    way[k], long[k] = [0, -1, -0.18], 0.009
    long[k & (z < -0.17) & (y > 0.08)] = 0.018               # the feathering behind the thighs
    k = has('fore-paw', 'hind-paw')
    way[k], long[k] = [0, -0.5, 1], 0.005
    k = has('tail', 'tail2')
    way[k], long[k] = [0, 0.1, -1], 0.014
    k = has('laid')
    if k.any():
        dx, dz, up = x - D.RING[0], z - D.RING[1], y - dog['sink']
        r = np.hypot(dx, dz)
        round__ = np.stack([-dz, -0.40 * ease(0.075, 0.150, r) * r, dx], axis=1) / np.maximum(r, 1e-6)[:, None]
        a = math.radians(-34)
        thigh = np.array([-math.sin(a), -0.35, -math.cos(a)])      # over the haunch it runs back along the thigh
        t = ease(0.095, 0.045, r)[:, None]
        way[k] = (round__ * (1 - t) + thigh * t)[k]
        long[k] = ((0.013 + 0.004 * ease(0.10, 0.14, r)) * (0.35 + 0.65 * ease(0.000, 0.022, up)))[k]
    return way, long * SHORT


def main(out):
    name = 'dachshund-3'
    dog = D.DOGS[name]
    size = dog['size']
    r, poses = companions.dachshund(name)
    order = list(r.bones)
    V, T, C, B, base = [], [], [], [], 0
    for bones, g, c in r.asked:
        t = np.asarray(g.L).reshape(-1, 3)
        V.append(np.asarray(g.V, dtype=float)); T.append(t + base); C.append(np.asarray(c, dtype=float).reshape(-1, 3, 3)); B += [str(b) for b in bones]
        base += len(g.V)
    V, T, C, B = np.concatenate(V), np.concatenate(T), np.concatenate(C), np.array(B)
    # corners at one spot of one bone are one corner: the skin is whole
    _, one = np.unique(np.concatenate([np.round(V * 20000).astype(int), np.array([order.index(b) for b in B])[:, None]], axis=1), axis=0, return_inverse=True)
    one = one.ravel()
    first = np.full(one.max() + 1, -1)
    first[one[::-1]] = np.arange(len(V))[::-1]
    V, B, T = V[first], B[first], one[T]
    keep = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    T, C = T[keep], C[keep]
    kind = np.where(B == 'laid', 0, np.where(np.isin(B, list(D.KEPT)), 1, 2))      # 0 the body it lies in, 1 what is there either way, 2 the body it stands in
    rank = np.argsort(kind[T].max(axis=1), kind='stable')
    T, C = T[rank], C[rank]
    face = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    NV = np.zeros_like(V)
    for k in range(3):
        np.add.at(NV, T[:, k], face)
    NV = unit(NV)
    print('SKIN', len(V), 'corners', len(T), 'triangles', np.bincount(kind[T].max(axis=1)).tolist())

    # laid out flat
    me = bpy.data.meshes.new('dog')
    me.from_pydata(V.tolist(), [], T.tolist())
    ob = bpy.data.objects.new('dog', me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(80), margin_method='FRACTION', island_margin=0.004, area_weight=0.9, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 3, 2)                               # Blender's: v goes up
    # each piece at its true size, turned to lie low, and laid in rows on the sheet
    island = {}

    def root(a):
        while island.setdefault(a, a) != a:
            island[a] = island[island[a]]
            a = island[a]
        return a
    for t, u_ in zip(T.tolist(), np.round(uv * 1e6).astype(int).tolist()):
        k = [(a, *b) for a, b in zip(t, u_)]
        island[root(k[0])] = root(k[1])
        island[root(k[1])] = root(k[2])
    names = {}
    of = np.array([names.setdefault(root((t[0], *u_[0])), len(names)) for t, u_ in zip(T.tolist(), np.round(uv * 1e6).astype(int).tolist())])
    real = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    drawn = np.abs(np.cross(np.pad(uv[:, 1] - uv[:, 0], ((0, 0), (0, 1))), np.pad(uv[:, 2] - uv[:, 0], ((0, 0), (0, 1))))[:, 2])
    boxes = []
    for i in range(len(names)):
        m = of == i
        q_ = uv[m] * math.sqrt(real[m].sum() / max(drawn[m].sum(), 1e-12))
        flat_ = q_.reshape(-1, 2)
        best = min(range(0, 180, 6), key=lambda d: np.ptp(flat_ @ [-math.sin(math.radians(d)), math.cos(math.radians(d))]) * (0.35 * np.ptp(flat_ @ [math.cos(math.radians(d)), math.sin(math.radians(d))]) + np.ptp(flat_ @ [-math.sin(math.radians(d)), math.cos(math.radians(d))])))
        c_, s_ = math.cos(math.radians(best)), math.sin(math.radians(best))
        q_ = q_ @ np.array([[c_, -s_], [s_, c_]])
        q_ -= q_.reshape(-1, 2).min(axis=0)
        boxes.append((m, q_, *q_.reshape(-1, 2).max(axis=0)))
    boxes.sort(key=lambda b_: -b_[3])

    def rows(k, put_=False):
        pad, x, y, tall = 3.0 / N_, 3.0 / N_, 3.0 / N_, 0.0
        for m, q_, w, h in boxes:
            if x + w * k + pad > 1:
                x, y, tall = pad, y + tall + pad, 0.0
            if x + w * k + pad > 1 or y + h * k + pad > 1:
                return False
            if put_:
                uv[m] = q_ * k + [x, y]
            x, tall = x + w * k + pad, max(tall, h * k)
        return True
    lo_, hi_ = 0.05, 20.0
    for _ in range(40):
        mid_ = (lo_ + hi_) / 2
        lo_, hi_ = (mid_, hi_) if rows(mid_) else (lo_, mid_)
    rows(lo_, True)
    print('ISLANDS', len(names))
    assert all(tuple(p.vertices) == tuple(t) for p, t in zip(me.polygons, T.tolist()))

    # how much light reaches a corner in the pose it is seen in
    ao = np.ones(len(V))
    q = np.random.default_rng(4)
    ray = unit(q.normal(size=(40, 3)))
    for pose, kinds, ground in (('lie', (0, 1), dog['sink'] * size), ('stand', (2,), 0.0)):
        W = np.array([np.array(m) for m in (r.matrices(poses[pose])[b] for b in order)])[[order.index(b) for b in B]]
        P = np.einsum('nij,nj->ni', W[:, :3, :3], V * size) + W[:, :3, 3]
        Q = np.einsum('nij,nj->ni', W[:, :3, :3], NV)
        there = np.isin(kind[T].max(axis=1), (0, 1) if pose == 'lie' else (1, 2))
        tree = BVHTree.FromPolygons(P.tolist(), T[there].tolist())
        for i in np.nonzero(np.isin(kind, kinds))[0]:
            got = 0.0
            o = P[i] + Q[i] * 0.004
            for v in ray:
                w = unit(v + Q[i] * 1.02)
                hit = tree.ray_cast(Vector(o), Vector(w), 0.22)[0] is not None
                got += 0.0 if hit else 0.45 if w[1] < 0 and (o[1] - ground) / max(-w[1], 1e-6) < 0.25 else 1.0
            ao[i] = got / len(ray)

    # the maps: every texel's spot on the skin
    G = np.zeros((N_, N_), dtype=int) - 1
    W3 = np.zeros((N_, N_, 3))
    px = uv * N_
    for i, t in enumerate(px):
        lo, hi = np.floor(t.min(axis=0) - 1).astype(int).clip(0, N_ - 1), np.ceil(t.max(axis=0) + 1).astype(int).clip(0, N_ - 1)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + 0.5, np.arange(lo[1], hi[1] + 1) + 0.5)
        e1, e2 = t[1] - t[0], t[2] - t[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        b1 = ((X - t[0, 0]) * e2[1] - (Y - t[0, 1]) * e2[0]) / det
        b2 = ((Y - t[0, 1]) * e1[0] - (X - t[0, 0]) * e1[1]) / det
        b0 = 1 - b1 - b2
        w = np.stack([b0, b1, b2], axis=-1)
        slack = 0.75 / max(1.0, math.sqrt(abs(det)))
        ok = w.min(axis=-1) > -slack
        yy, xx = Y.astype(int)[ok], X.astype(int)[ok]
        fresh = (G[yy, xx] < 0) | (w[ok].min(axis=-1) >= 0)
        G[yy[fresh], xx[fresh]], W3[yy[fresh], xx[fresh]] = i, w[ok][fresh]
    on = G >= 0
    print('MAP', round(on.mean(), 3), 'of the sheet is dog')
    g_, w_ = G[on], W3[on]
    at = lambda A: (A[T[g_]] * w_[..., None]).sum(axis=1)      # noqa: E731
    P, Nn = at(V), unit(at(NV))
    bone = B[T[g_, 0]]
    way, long = combed(P, bone, dog)
    way = unit(way - Nn * (way * Nn).sum(axis=1, keepdims=True))
    # its way on the sheet: along the sheet's own u and v, as a tangent-space normal map has them
    E1, E2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]
    tu, tv = (E1 * d2[:, 1:] - E2 * d1[:, 1:]) / det, (E2 * d1[:, :1] - E1 * d2[:, :1]) / det
    scale = float(np.median(np.linalg.norm(tu, axis=1))) * size
    flat = unit(np.stack([(way * unit(tu)[g_]).sum(axis=1), (way * unit(tv)[g_]).sum(axis=1)], axis=1))
    print('SHEET', round(scale, 3), 'm across;', round(scale / N_ * 1000, 2), 'mm a texel')
    dirs = np.zeros((N_, N_, 2)); dirs[on] = flat
    # locks: noise drawn out along the way the hair lies
    grain = q.random((N_, N_)) * 0.6 + np.kron(q.random((N_ // 2, N_ // 2)), np.ones((2, 2))) * 0.4
    yy, xx = np.nonzero(on)
    total = grain[on].copy()
    for s in (-1, 1):
        x_, y_ = xx + 0.5, yy + 0.5
        for _ in range(7):
            d = dirs[y_.astype(int).clip(0, N_ - 1), x_.astype(int).clip(0, N_ - 1)]
            x_, y_ = x_ + s * d[:, 0], y_ + s * d[:, 1]
            iy, ix = y_.astype(int).clip(0, N_ - 1), x_.astype(int).clip(0, N_ - 1)
            off = ~on[iy, ix]
            iy[off], ix[off] = yy[off], xx[off]
            total += grain[iy, ix]
    lock = (total - total.mean()) / total.std()
    # colour: the painter's, its hairs apart, and the sooty ones among them along the ridge
    col = (C[g_] * w_[..., None]).sum(axis=1)
    lay = bone == 'laid'
    ridge = np.where(lay, ease(-0.006, 0.050, 0.80 * (P[:, 1] - 0.162) + 0.60 * (np.hypot(P[:, 0] - D.RING[0], P[:, 2] - D.RING[1]) - D.OUT)), ease(0.170, 0.215, P[:, 1]) * ease(0.155, 0.065, P[:, 2]) * np.isin(bone, ['body', 'chest', 'chest~50', 'tail']))
    patch = ease(-0.25, 0.35, noise(P.astype(F32), 0.028, 5) + 0.5 * noise(P.astype(F32), 0.011, 8))
    soot = ridge * (0.25 + 0.75 * patch) * ease(-0.7, 0.9, -lock + 0.6 * patch)
    furry = ease(0.001, 0.005, long)[:, None]
    col = col * (1 + 0.085 * np.clip(lock, -2, 2)[:, None] * furry)
    col = col + (np.array([0.16, 0.10, 0.07]) - col) * (0.52 * soot)[:, None]
    colour, comb = np.zeros((N_, N_, 3)), np.zeros((N_, N_, 3))
    colour[on] = col
    comb[on] = np.concatenate([flat * 0.5 + 0.5, (long * size / FULL)[:, None]], axis=1)
    high = np.zeros((N_, N_)); high[on] = lock * furry[:, 0]
    # past each piece's edge what is nearest it, or its seams show
    left = on.copy()
    for _ in range(10):
        for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            to = np.roll(left, s, axis=a) & ~left
            for M in (colour, comb, high):
                M[to] = np.roll(M, s, axis=a)[to]
            left |= to
    mean = col.mean(axis=0)
    colour[~left], comb[~left] = mean, [0.5, 0.5, 0.0]
    gy, gx = np.gradient(high)
    normal = unit(np.stack([-gx * 0.22, -gy * 0.22, np.ones_like(high)], axis=-1)) * 0.5 + 0.5
    for file, M in (('colour', colour), ('normal', normal), ('comb', comb)):
        with open(os.path.join(out, file + '.ppm'), 'wb') as f:
            f.write(b'P6 %d %d 255\n' % (N_, N_) + (np.clip(M[::-1], 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())      # the first row is the top one

    # the skin's corners, apart where the sheet is cut
    way, long = combed(V, B, dog)
    way = unit(way - NV * (way * NV).sum(axis=1, keepdims=True))
    key = np.concatenate([T.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65535).astype(int)], axis=1)
    apart, index = np.unique(key, axis=0, return_inverse=True)
    index, i = index.ravel(), apart[:, 0]
    number = np.array([order.index(b) for b in B])
    count = np.bincount(kind[T].max(axis=1), minlength=3) * 3
    skin = {'p': V[i] * size, 'n': NV[i], 'uv': apart[:, 1:] / 65535, 'j': number[i], 'way': way[i], 'long': long[i] * size, 'ao': ao[i], 'index': index}

    # cards: ribbons of a few hairs where the outline is seen against something else
    area = np.linalg.norm(face, axis=1)
    mid = V[T].mean(axis=1)
    b0 = B[T[:, 0]]
    fn = unit(face)
    up = mid[:, 1] - dog['sink']
    rr = np.hypot(mid[:, 0] - D.RING[0], mid[:, 2] - D.RING[1])
    want = np.zeros(len(T))
    lie = b0 == 'laid'
    want[lie] = (0.55 + 1.6 * ease(0.100, 0.135, rr) + 0.8 * ease(0.075, 0.110, up))[lie] * (up > 0.008)[lie]
    want[np.char.startswith(b0, 'ear')] = 2.6
    want[np.char.startswith(b0, 'neck') | np.char.startswith(b0, 'chest')] = 1.6
    want[np.char.startswith(b0, 'tail')] = 5.0
    want[(np.char.startswith(b0, 'hind')) & (mid[:, 2] < -0.17) & (mid[:, 1] > 0.08)] = 4.0
    want[(b0 == 'chest') & (mid[:, 2] > 0.16)] = 4.0
    want[b0 == 'body'] = 1.0
    want[(b0 == 'head') & (mid[:, 2] - D.HEAD[2] < 0.03)] = 1.0
    cards = {k: [] for k in ('p', 'n', 'uv', 'j', 'way', 'long', 'ao', 'tip', 'index')}
    counts, made = [], 0
    for grp, many in ((0, 420), (1, 200), (2, 380)):
        w = want * area * (kind[T].max(axis=1) == grp)
        pick = q.choice(len(T), many, p=w / w.sum())
        u, v = q.random(many), q.random(many)
        u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
        s = np.stack([1 - u - v, u, v], axis=1)
        p, uvs = (V[T[pick]] * s[..., None]).sum(axis=1), (uv[pick] * s[..., None]).sum(axis=1)
        w_c, l_c = combed(p, B[T[pick, 0]], dog)
        w_c = unit(unit(w_c - fn[pick] * (w_c * fn[pick]).sum(axis=1, keepdims=True)) + q.normal(size=(many, 3)) * 0.16)
        l_c = np.maximum(l_c, 0.004) * q.uniform(0.9, 1.35, many)
        for k in range(many):
            for row in range(3):
                for side in (0, 1):
                    for key_, val in (('p', p[k] * size), ('n', fn[pick[k]]), ('uv', uvs[k]), ('j', number[T[pick[k], 0]]), ('way', w_c[k]), ('long', l_c[k] * size), ('ao', ao[T[pick[k], 0]]), ('tip', (side, row / 2))):
                        cards[key_].append(val)
            cards['index'] += [made + a for a in (0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5)]
            made += 6
        counts.append(many * 12)
    cards = {k: np.array(v) for k, v in cards.items()}

    # the file
    blob, views, access = b'', [], []

    def put(a, kind_, comp, target=34962, norm=False):
        nonlocal blob
        a = np.ascontiguousarray(a)
        blob += b'\0' * (-len(blob) % 4)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': target})
        blob += a.tobytes()
        one_ = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(a), 'type': kind_, **({'normalized': True} if norm else {})}
        if kind_ == 'VEC3' and comp == 5126:
            one_.update(min=a.min(axis=0).tolist(), max=a.max(axis=0).tolist())
        access.append(one_)
        return len(access) - 1

    def prim(m):
        n = len(m['p'])
        four = lambda a, w: np.concatenate([a, np.broadcast_to(np.asarray(w).reshape(-1, 1), (n, 1))], axis=1)      # noqa: E731
        i8 = lambda a: np.round(np.clip(a, -1, 1) * 127).astype(np.int8)      # noqa: E731
        attr = {
            'POSITION': put(m['p'].astype(np.float32), 'VEC3', 5126), 'NORMAL': put(i8(four(m['n'], 0)), 'VEC4', 5120, norm=True),
            'TEXCOORD_0': put(np.round(np.stack([m['uv'][:, 0], 1 - m['uv'][:, 1]], axis=1) * 65535).astype(np.uint16), 'VEC2', 5123, norm=True),
            'JOINTS_0': put(four(np.stack([m['j'], 0 * m['j'], 0 * m['j']], axis=1), 0).astype(np.uint8), 'VEC4', 5121),
            'WEIGHTS_0': put(np.tile(np.array([255, 0, 0, 0], dtype=np.uint8), (n, 1)), 'VEC4', 5121, norm=True),
            '_COMB': put(i8(four(m['way'], m['long'] / FULL)), 'VEC4', 5120, norm=True),
            'COLOR_0': put(np.round(np.tile(m['ao'][:, None], (1, 4)) * 255).astype(np.uint8), 'VEC4', 5121, norm=True),
        }
        if 'tip' in m:
            attr['TEXCOORD_1'] = put(m['tip'].astype(np.float32), 'VEC2', 5126)
        return {'attributes': attr, 'indices': put(m['index'].astype(np.uint16), 'SCALAR', 5123, 34963)}
    meshes = [{'name': 'skin', 'primitives': [prim(skin)]}, {'name': 'cards', 'primitives': [prim(cards)]}]
    extras = {'bones': order, 'sheet': scale, 'full': FULL, 'skin': count.tolist(), 'cards': counts}
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0, 1], 'extras': extras}], 'nodes': [{'mesh': 0, 'name': 'skin'}, {'mesh': 1, 'name': 'cards'}], 'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    head = json.dumps(doc, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    blob += b'\0' * (-len(blob) % 4)
    with open(os.path.join(out, 'fur-poppy.glb'), 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4E4F534A) + head + struct.pack('<II', len(blob), 0x004E4942) + blob)
    print('WROTE', len(blob), 'bytes;', len(skin['p']), 'corners;', count.tolist(), counts, 'ao', ao.mean().round(2))


main(sys.argv[sys.argv.index('--') + 1])
