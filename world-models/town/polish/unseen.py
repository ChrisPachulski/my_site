"""Takes out of the people what nobody can see of them: skin and cloth that lie under other cloth, the roots of fur and hair, the backs of eyes, the inside of a closed hand.

    bared(cast)   cast is what a cast() gives, {id: (rig, 4x4, pose, lift, more)}; the rigs lose those triangles; {id: (before, after)}

A triangle stays if a ray from it gets out, from either side, in any pose of its own figure or of anybody who borrows from that one (forecourt.py like()):
of a lent body the lender's head, tail and what is left off (less) hide nothing, of a lent head nothing but the head does.
"""
####################################################################################################
# Imports and measures
####################################################################################################

import math

import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from sculpt import Skin

RAYS = 14                                                            # from each side of a triangle, a pose
MARGIN = 0.020                                                       # metres at 1.72 m: how much is kept under the edge of what covers it, below the head
FLESH = ('skin', 'fur', 'scale')
SEWN = ('chest', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R')      # the site cuts and sews the cloth there itself (figures.js, tailored())
RUNS = ('hooper', 'chaser')

####################################################################################################
# Poses and lenders
####################################################################################################


def moods(name: str, pose: dict, act: dict) -> list[dict]:
    """The poses somebody is seen in: at work and between, the head round to a visitor, the legs in a stride, the arms swinging. Degrees."""
    seated = min(pose.get('thigh.L', (0, 0, 0))[0], pose.get('thigh.R', (0, 0, 0))[0]) < -40
    leg, knee = (0, 0) if seated else (42, 85) if name.startswith(RUNS) else (26, 45)
    full = {**pose, **act}
    half = {b: tuple((np.array(pose.get(b, (0, 0, 0)), dtype=float) + np.array(full[b], dtype=float)) / 2) for b in full}
    out = []
    for base, yaw, nod, step, swing in ((pose, 0, 0, 0, 0), (full, 41, 8, 0, 0), (half, -41, -8, 0, 6), (pose, -41, 12, 1, 22), (full, 41, -14, -1, -22), (pose, 20, 0, -0.5, -12), (half, -20, 4, 0.5, 12), (full, 0, 14, 0, 0)):
        add = {
            'head': (nod, yaw, 0), 'neck': (nod * 0.3, yaw * 0.5, 0), 'upperarm.L': (swing, 0, abs(swing) * 0.4), 'upperarm.R': (-swing, 0, -abs(swing) * 0.4),
            'thigh.L': (-leg * step, 0, 0), 'thigh.R': (leg * step, 0, 0), 'shin.L': (knee * max(0, step), 0, 0), 'shin.R': (knee * max(0, -step), 0, 0),
        }
        out.append({b: tuple(np.array(base.get(b, (0, 0, 0)), dtype=float) + np.array(add.get(b, (0, 0, 0)), dtype=float)) for b in {**base, **add}})
    for base, yaw, pitch in ((pose, 0, -32), (pose, 41, 4), (full, -41, 4), (half, 41, -16), (pose, -41, -32), (full, 0, 26)):      # looking up from the work: the back's own bend is given back
        bent = sum(np.array(base.get(b, (0, 0, 0)), dtype=float) for b in ('spine', 'chest'))
        out.append({**base, 'head': (pitch - bent[0], yaw - bent[1], 0), 'neck': tuple(np.array(base.get('neck', (0, 0, 0)), dtype=float) + (0, yaw * 0.5, 0))})
    return out


def mirrored(pose: dict) -> dict:
    """The same pose with left and right changed over."""
    other = {'.L': '.R', '.R': '.L'}
    return {b[:-2] + other[b[-2:]] if b[-2:] in other else b: (v[0], -v[1], -v[2]) for b, v in pose.items()}


def middle(ramp: list) -> str:
    """The colour a cloth is known by (figures.js, lent())."""
    return ramp[min(1, len(ramp) - 1)][0]


def views(id_: str, cast: dict) -> list[tuple]:
    """[(which parts are there, the poses)]: the figure itself, and each who has something of it."""
    rig, _, pose, _, more = cast[id_]
    n = range(len(rig.parts))
    out = [([True for _ in n], moods(id_, pose, more.get('act') or {}) * 3)]
    for other, (_, _, theirs, _, has) in cast.items():
        like = has.get('like')
        if not like:
            continue
        less = like.get('less', [])
        if like.get('body') == id_:
            there = [b != 'head' and not b.startswith('tail') and middle(g.ramp) not in less and not ('arms' in less and b.startswith(('upperarm', 'forearm', 'hand'))) and not ('feet' in less and b.startswith(('shin', 'foot'))) and not (b.startswith('hand') and g.finish not in FLESH) for b, _, g in rig.parts]
            out.append((there, moods(other, theirs, has.get('act') or {})))
            if like.get('palm'):                                     # its right hand is that one's left as well
                out.append((there, [mirrored(q) for q in moods(other, theirs, has.get('act') or {})]))
        if like.get('whole') == id_:
            out.append(([b.split('.')[0] not in less for b, _, _ in rig.parts], moods(other, theirs, has.get('act') or {})))
        if like.get('head') == id_:
            out.append(([b == 'head' or b.startswith('tail') or (b == 'pelvis' and g.finish == 'skin') for b, _, g in rig.parts], [pose] * 8))
        if like.get('limbs') == id_:
            out.append(([b.startswith(('upperarm', 'forearm', 'hand', 'shin', 'foot')) and g.finish in (*FLESH, 'hide') for b, _, g in rig.parts], moods(other, theirs, has.get('act') or {})))
    return out


####################################################################################################
# Rays
####################################################################################################


def escaping(tree: BVHTree, P: np.ndarray, N: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Whether some ray from each spot, off either side of its face, meets nothing."""
    out = np.zeros(len(P), dtype=bool)
    ways = rng.normal(size=(len(P), 2 * RAYS, 3))
    ways /= np.linalg.norm(ways, axis=2, keepdims=True)
    side = np.where(np.arange(2 * RAYS) % 2 == 0, 1.0, -1.0)
    off = np.einsum('ijk,ik->ij', ways, N)
    ways *= (np.sign(off) * side)[:, :, None]
    starts = P[:, None] + N[:, None] * (0.0002 * side)[None, :, None]
    for i, (some, to) in enumerate(zip(starts.tolist(), ways.tolist())):
        out[i] = any(tree.ray_cast(p, d)[0] is None for p, d in zip(some, to))
    return out


def seen_of(rig, cases: list[tuple], rng: np.random.Generator) -> np.ndarray:
    """One truth to a triangle, the parts' one after the other: somebody can see it."""
    sizes = [len(g.L) // 3 for _, _, g in rig.parts]
    part = np.repeat(np.arange(len(sizes)), sizes)
    seen = np.zeros(len(part), dtype=bool)
    for there, poses in cases:
        on = np.array(there)[part]
        for pose in poses:
            W = {b: np.array(m) for b, m in rig.matrices(pose).items()}
            C = np.concatenate([(g.V[g.L] @ W[b][:3, :3].T + W[b][:3, 3]).reshape(-1, 3, 3) for b, _, g in rig.parts])
            solid = C[on]
            tree = BVHTree.FromPolygons(solid.reshape(-1, 3).tolist(), np.arange(len(solid) * 3).reshape(-1, 3).tolist(), all_triangles=True)
            ask = np.nonzero(on & ~seen)[0]
            if not len(ask):
                break
            a = rng.dirichlet((1.0, 1.0, 1.0), len(ask))
            N = np.cross(C[ask, 1] - C[ask, 0], C[ask, 2] - C[ask, 0])
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            seen[ask] = escaping(tree, np.einsum('ij,ijk->ik', a, C[ask]), N, rng)
    return seen


def margin(rig, seen: np.ndarray, size: float) -> np.ndarray:
    """seen, and round it what lies under the edge of a hem, a collar, a sleeve or a plate; what is held and the cloth the site sews are left whole."""
    keep, at, near = seen.copy(), 0, []
    for _, _, g in rig.parts:
        n = len(g.L) // 3
        near.append(g.V[g.L].reshape(-1, 3, 3)[seen[at:at + n]].reshape(-1, 3))
        at += n
    V = np.unique(np.round(np.concatenate(near), 4), axis=0)
    tree = KDTree(len(V))
    for i, v in enumerate(V.tolist()):
        tree.insert(v, i)
    tree.balance()
    at = 0
    for bone, _, g in rig.parts:
        n = len(g.L) // 3
        mine = slice(at, at + n)
        at += n
        if g.finish == 'lit' or (g.finish == 'weave' and bone in SEWN) or (bone.startswith('hand') and g.finish not in FLESH):
            keep[mine] = True
        elif bone != 'head' and not bone.startswith('hand'):
            C = g.V[g.L].reshape(-1, 3, 3)
            far = [all(tree.find(p)[2] > MARGIN * size for p in (*c, np.mean(c, axis=0).tolist())) for c in C[~seen[mine]].tolist()]
            keep[mine] |= np.isin(np.arange(n), np.nonzero(~seen[mine])[0][~np.array(far, dtype=bool)])
    return keep


####################################################################################################
# The people of a file
####################################################################################################


def bared(cast: dict) -> dict:
    """Everybody of a cast who has a body, without what nobody sees; {id: (triangles before, after)}."""
    kept, out = {}, {}
    for id_, (rig, *_) in cast.items():
        if not {'neck', 'upperarm.L', 'thigh.L'} <= set(rig.bones) or rig.tris() < 1000 or not all(isinstance(g, Skin) for _, _, g in rig.parts):
            continue
        size = rig.bones['pelvis'][1][1] / 0.98
        kept[id_] = margin(rig, seen_of(rig, views(id_, cast), np.random.default_rng(7)), size)
    for id_, keep in kept.items():
        rig, at, parts = cast[id_][0], 0, []
        out[id_] = (rig.tris(), int(keep.sum()))
        for bone, material, g in rig.parts:
            n = len(g.L) // 3
            mine = keep[at:at + n]
            at += n
            if mine.any():
                corners = np.repeat(mine, 3)
                parts.append((bone, material, Skin(g.V, g.L.reshape(-1, 3)[mine], g.N[corners], g.K[corners], g.ramp, g.finish)))
        rig.parts[:] = parts
        print('UNSEEN %s: %d of %d triangles left out (%.0f%%)' % (id_, out[id_][0] - out[id_][1], out[id_][0], 100 * (1 - out[id_][1] / out[id_][0])), flush=True)
    return out
