# Somebody in a plain tunic, and a veil if they have one, sandals on their feet: what a body, a skin or a head of hair is looked at in before anybody has made its clothes. Nobody is
# drawn without: there is no way through this file to a body on its own.
#   blender --background --factory-startup --python plain.py -- MAKEHUMAN SKINS FIGURE.json BODY.npz OUT
# Writes OUT/shape.npz, OUT/sheets/ (cloth, cloth-n, skin, skin-n, dressed.npz) for pack.py, as shape.py and paint.py do for the ones whose clothes are their own.
#   person.json: "plain": {"cloth": "#b9ab8d", "hem": 0.5, "sleeve": 0.8, "veil": "#7d6a55"}     hem: how far from knee to ankle; sleeve: how far from shoulder to elbow
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import bpy                                                   # noqa: E402
import numpy as np                                           # noqa: E402
from scipy.sparse import coo_matrix                          # noqa: E402
from scipy.sparse.csgraph import connected_components        # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import wear                                                  # noqa: E402
from paint import PX, grain, rgb, saved                      # noqa: E402
from shape import DROP, SHEET, SIDE, TABBY, lent, sandal     # noqa: E402
from wear import Piece, TAU, joined, smooth, unit            # noqa: E402

FRONT, BACK, VEIL = 0.50, 1.52, 1.80                         # where on the sheet the tunic's front and back have their middle, and how far down the veil begins


def solid(parts, step, times):
    """One skin round closed shapes that run through one another, smoothed: corners and squares."""
    V, F, n = [], [], 0
    for v, f in parts:
        V.append(v)
        F += [tuple(int(i) + n for i in q) for q in f]
        n += len(v)
    me = bpy.data.meshes.new('solid')
    me.from_pydata([tuple(p) for p in np.concatenate(V)], [], F)
    ob = bpy.data.objects.new('solid', me)
    bpy.context.scene.collection.objects.link(ob)
    r = ob.modifiers.new('r', 'REMESH')
    r.mode, r.voxel_size, r.adaptivity = 'VOXEL', step, 0
    s = ob.modifiers.new('s', 'SMOOTH')
    s.factor, s.iterations = 0.5, times
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = e.to_mesh()
    P, I = np.zeros(len(out.vertices) * 3), np.zeros(len(out.loops), int)      # noqa: E741
    out.vertices.foreach_get('co', P)
    out.loops.foreach_get('vertex_index', I)
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    return P.reshape(-1, 3), I.reshape(-1, 4)


def loft(rings):
    """Rings of as many corners each, one above the other, shut at both ends."""
    m, k = len(rings[0]), len(rings)
    I = np.arange(m * k).reshape(k, m)                        # noqa: E741
    F = [(I[i, j], I[i, (j + 1) % m], I[i + 1, (j + 1) % m], I[i + 1, j]) for i in range(k - 1) for j in range(m)]
    V = np.concatenate([*rings, [rings[0].mean(0), rings[-1].mean(0)]])
    F += [(m * k, I[0, (j + 1) % m], I[0, j]) for j in range(m)] + [(m * k + 1, I[-1, j], I[-1, (j + 1) % m]) for j in range(m)]
    return V, F


def tube(a, b, ra, rb, sides=24):
    way = unit(b - a)
    u = unit(np.cross(way, [0.2, 0.1, 1.0]))
    v = np.cross(way, u)
    th = np.linspace(0, TAU, sides + 1)[:-1]
    ring = np.outer(np.cos(th), u) + np.outer(np.sin(th), v)
    return loft([a + (b - a) * t + ring * (ra + (rb - ra) * t) for t in np.linspace(0, 1, 9)])


def largest(P, Q):
    i, j = Q.ravel(), np.roll(Q, -1, 1).ravel()
    lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(P), len(P))), directed=False)[1]
    keep = lab[Q[:, 0]] == np.bincount(lab[Q[:, 0]]).argmax()
    ids, back = np.unique(Q[keep], return_inverse=True)
    return P[ids], back.reshape(-1, 4)


def trimmed(P, Q, times=14):
    """Its open edges, which were cut along the squares, drawn even."""
    E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    k, n = np.unique(np.sort(E, 1), axis=0, return_counts=True)
    E = k[n == 1]
    for _ in range(3):                                        # squares that hang on by a corner or an edge go first
        lone = np.isin(np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1), -1) @ [len(P), 1], E @ [len(P), 1]).sum(1) > 1
        P, Q = largest(P, Q[~lone])
        k, n = np.unique(np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1), axis=0, return_counts=True)
        E = k[n == 1]
    P, ids = P.copy(), np.unique(E)
    for _ in range(times):
        s, m = np.zeros_like(P), np.zeros(len(P))
        for a, b in (E.T, E.T[::-1]):
            np.add.at(s, a, P[b])
            np.add.at(m, a, 1)
        P[ids] = 0.4 * P[ids] + 0.6 * s[ids] / m[ids][:, None]
    return P, Q


def hung(V, on, levels, size, room, less=0.0009):
    """Rings of a cloth that hangs from what is widest above it: at each level a round that bends nowhere inward, room metres off the body."""
    th = np.linspace(0, TAU, 73)[:-1]
    U, X = np.stack([np.sin(th), np.cos(th)], 1), np.stack([np.cos(th), -np.sin(th)], 1)
    out, last = [], None
    for y in levels:
        near = 0.022 * size
        while (on & (np.abs(V[:, 1] - y) < near)).sum() < 16:
            near *= 1.4
        p = V[on & (np.abs(V[:, 1] - y) < near)][:, [0, 2]]
        c = (p.max(0) + p.min(0)) / 2
        if last is not None:
            c = 0.7 * last[0] + 0.3 * c
        r = ((p - c) @ U.T).max(0) + room
        if last is not None:
            r = np.maximum(r, last[1] - less * size)
        last = (c, r)
        k = np.exp(-(np.arange(-6, 7) / 2.5) ** 2)
        s = np.convolve(np.pad(r, 6, 'wrap'), k / k.sum(), 'valid')
        turn = (np.roll(s, -1) - np.roll(s, 1)) / (2 * TAU / 72)      # how far the line that touches it there has slid along: without it a flat shape came out pinched in the middle
        out.append((c, c + U * s[:, None] + X * turn[:, None], U))
    return out


def tunic(b, share, J, size, how):
    """The tunic's one skin, neck and hem and sleeves cut open."""
    V, F = b['V'][:13380], b['F']
    N = wear.normals(V, wear.tris(F))
    arms = share('upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R', 'hand.L', 'hand.R')[:13380]
    trunk = arms < 0.35
    hip, knee, ankle = [(J[k + '.L'] + J[k + '.R']) / 2 for k in ('upperleg01', 'lowerleg01', 'foot')]
    hem = knee[1] + (ankle[1] - knee[1]) * how.get('hem', 0.5)
    pit = min(J['upperarm01.L'][1], J['upperarm01.R'][1]) - 0.085 * size      # from under the arms down it hangs, and goes by nothing it hangs over
    th = np.linspace(0, TAU, 73)[:-1]
    rings = []
    q = np.random.default_rng(5)
    a_, b_ = q.random(3) * TAU, q.random(3)
    levels = np.arange(pit + 0.055 * size, hem - 0.03 * size, -0.012 * size)
    for y, (c, xz, U) in zip(levels, hung(V, trunk, levels, size, 0.022 * size)):
        t = float(smooth(y, pit, hem))
        fold = sum(w * np.sin(k * th + a + 1.6 * t) for k, a, w in zip((7, 11, 16), a_, 0.5 + 0.5 * b_)) / 3
        xz = xz + U * (size * (0.012 * t + 0.017 * t * fold))[:, None]
        xz = c + (xz - c) * (1 - 0.26 * float(smooth(y, pit - 0.005 * size, pit + 0.055 * size)))      # and goes in under the shoulders' piece without a ledge
        rings.append(np.stack([xz[:, 0], np.full(72, y), xz[:, 1]], 1))
    inside = smooth(V[:, 1], pit + 0.05 * size, pit - 0.01 * size) * (arms < 0.35)      # below that only the cloth is seen, never what is in it
    form = V + N * (size * (0.013 - 0.003 * arms - 0.050 * inside))[:, None]
    for s in 'LR':                                            # forearms and hands go in at the elbow: one held before the belly was cut out of the cloth there
        E = J['lowerarm01.' + s]
        far = smooth(share('forearm.' + s, 'hand.' + s)[:13380], 0.35, 0.65)[:, None]
        form = form + (E + (form - E) * 0.04 - form) * far
    parts = [(form, F), loft(rings)]
    ends = {}
    for s in 'LR':
        S, E = J['upperarm01.' + s], J['lowerarm01.' + s]
        ends[s] = (S, E, how.get('sleeve', 0.8))
        parts.append(tube(S + (E - S) * 0.32, S + (E - S) * 1.0, 0.050 * size, 0.064 * size))
    P, Q = solid(parts, 0.0075 * size, 16)
    i, j = Q.ravel(), np.roll(Q, -1, 1).ravel()
    A = coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), shape=(len(P), len(P))).tocsr()
    many = np.asarray(A.sum(1))
    soft = (smooth(P[:, 1], pit - 0.05 * size, pit) * smooth(P[:, 1], pit + 0.11 * size, pit + 0.06 * size) * 0.6 * smooth(arms[cKDTree(V).query(P)[1]], 0.30, 0.10))[:, None]
    for _ in range(110):                                      # where the hanging part begins no ledge is left
        P = P + soft * (A @ P / many - P)
    mid = P[Q].mean(1)
    bare = np.zeros(len(mid), bool)
    for s, (S, E, far) in ends.items():
        own = (mid - S) @ (E - S) / ((E - S) @ (E - S))
        off = np.linalg.norm(mid - S - own[:, None] * (E - S), axis=1)
        bare |= (own > far) & (own < 1.4) & (off < 0.085 * size) & (cKDTree(np.concatenate(rings)).query(mid)[0] > 0.020 * size)
    neck = J['neck01'] + np.array([0, -0.004, 0.012]) * size
    up = unit(np.array([0, 0.90, 0.36]))
    bare |= ((mid - neck) @ up > 0) & (np.linalg.norm((mid - neck)[:, [0, 2]], axis=1) < 0.115 * size)
    bare |= (mid[:, 1] < hem) | (mid[:, 1] > J['head'][1] - 0.01)
    P, Q = trimmed(*largest(P, Q[~bare]))
    print('TUNIC', len(Q), 'squares, hem at', round(hem, 3), 'knee', round(knee[1], 3), 'neck', round(neck[1], 3))
    if hem > knee[1]:
        raise SystemExit('Error: a tunic ends below the knee')
    return P, Q


def veil(b, share, J, size, m):
    """A cloth over the head and down on the shoulders, open for the face."""
    V, F = b['V'][:13380], b['F']
    N = wear.normals(V, wear.tris(F))
    eye = m['eye']
    c = J['head'][2] - 0.01 * size
    on = share('head', 'neck')[:13380] > 0.3
    levels = np.arange(eye + 0.055 * size, J['neck01'][1] - 0.055 * size, -0.010 * size)
    rings = []
    for y, (c_, xz, U) in zip(levels, hung(V, on, levels, size, 0.020 * size, 0.0)):
        t = float(smooth(y, eye, levels[-1]))
        th = np.linspace(0, TAU, 73)[:-1]
        xz = xz + U * (size * t * (0.030 + 0.007 * np.sin(9 * th + 1) + 0.005 * np.sin(14 * th)))[:, None]
        rings.append(np.stack([xz[:, 0], np.full(72, y), xz[:, 1]], 1))
    P, Q = solid([(V + N * (0.023 * size), F), loft(rings)], 0.0065 * size, 16)
    mid = P[Q].mean(1)
    A = b['JM'][list(b['jnames']).index('head')][:3, :3]
    A = A / np.linalg.norm(A[:, 0])
    world, mid = mid, (mid - J['head']) @ A + J['head'] * [0, 1, 1]      # the face may look another way than the breast
    aside = np.linalg.norm((world - J['neck01'])[:, [0, 2]], axis=1)
    front = mid[:, 2] > c + 0.020 * size
    wide = 0.068 * size + 0.10 * np.maximum(0, m['chin'] - mid[:, 1])
    top = eye + 0.052 * size - 7.0 * mid[:, 0] ** 2 / size
    face = front & (np.abs(mid[:, 0]) < wide) & (mid[:, 1] < top)
    low = J['neck01'][1] - 0.040 * size - 0.18 * np.abs(world[:, 0]) - 0.03 * size * (world[:, 2] < c)
    P, Q = trimmed(*largest(P, Q[~(face | (world[:, 1] < low) | (aside > 0.150 * size))]), 20)
    print('VEIL', len(Q), 'squares')
    return P, Q


def sewn(P, Q, many, uv, b, share, allowed, spread=8):
    """It in light triangles with its places on the sheet, its bones and its rims."""
    k, n = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0, return_counts=True)
    dear = np.zeros(len(P), bool)
    dear[np.unique(k[n == 1])] = True                         # its hems keep their corners
    p, t, u, N = wear.thin(P, Q, uv, many, dear)
    piece = Piece(p, t, u, N, lent(p, None, b['V'], b['W'].astype(float), allowed, spread), TABBY)
    _, spot = np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    e = np.sort(np.concatenate([spot.ravel()[t[:, [0, 1]]], spot.ravel()[t[:, [1, 2]]], spot.ravel()[t[:, [2, 0]]]]), 1)
    k, n = np.unique(e, axis=0, return_counts=True)
    rim = np.isin(spot.ravel(), k[n == 1])                    # its real edges, not where front and back meet on the sheet
    return wear.rimmed(piece, lambda _: rim, TABBY)


def main(data, skins, figure, body_, out):
    fig = json.load(open(figure))
    who = fig['person']
    how = who.get('plain', {})
    b = dict(np.load(body_))
    names, W = [str(n) for n in b['names']], b['W'].astype(float)
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    V, F = b['V'], b['F']
    size = J['head'][1] / 1.60
    import skin as skin_
    m0 = skin_.landmarks(b['rest'])
    M = b['JM'][list(b['jnames']).index('head')]
    lift = lambda p: (M[:3, :3] @ p + M[:3, 3])[1]            # noqa: E731
    m = {k: lift(np.asarray(m0[k])) for k in ('eye', 'chin', 'crown')}
    P, Q = tunic(b, share, J, size, how)
    n = wear.normals(P, wear.tris(Q))[Q].mean(1)[:, 2] >= 0
    flat = np.where(n[:, None, None], np.stack([FRONT + P[Q][..., 0], 1.72 - P[Q][..., 1]], -1), np.stack([BACK - P[Q][..., 0], 1.72 - P[Q][..., 1]], -1))
    skin = np.arange(len(V)) < 13380
    pieces = {'tunic': sewn(P, Q, 9000, flat, b, share, skin)}
    if how.get('veil'):
        P2, Q2 = veil(b, share, J, size, m)
        n = wear.normals(P2, wear.tris(Q2))[Q2].mean(1)[:, 2] >= 0
        top = P2[:, 1].max()
        flat = np.where(n[:, None, None], np.stack([FRONT + P2[Q2][..., 0], VEIL + top - P2[Q2][..., 1]], -1), np.stack([BACK - P2[Q2][..., 0], VEIL + top - P2[Q2][..., 1]], -1))
        pieces['mantle'] = sewn(P2, Q2, 5000, flat, b, share, skin & (share('head', 'neck', 'chest') > 0.9))
        p = pieces['mantle']                                  # round the face it goes with the head, wherever that turns; on the shoulders it lies still
        t = smooth(p.V[:, 1], J['neck01'][1] + 0.01 * size, m['chin'] + 0.01 * size)[:, None]
        p.W = p.W * (1 - t) + np.eye(len(names))[names.index('head')] * t
    bvh0 = [V[:13380], F]
    for s in 'LR':
        foot = V[skin & (share('foot.' + s, 'shin.' + s) > 0.5) & (V[:, 1] < 0.25 * size)]
        ten = foot[foot[:, 1] < 0.04 * size]
        way = np.linalg.svd(ten[:, [0, 2]] - ten[:, [0, 2]].mean(0), full_matrices=False)[2][0]
        yaw = math.atan2(way[0], way[1]) if way[1] > 0 else math.atan2(-way[0], -way[1])
        k = np.ptp(ten @ [math.sin(yaw), 0, math.cos(yaw)]) / 0.262      # sandal() knows a grown man's foot
        p = sandal(wear.tree((bvh0[0] / k, bvh0[1])), foot / k, yaw, np.eye(len(names))[names.index('foot.' + s)])
        p.V = p.V * k
        p.uv[:, 1] += DROP
        pieces['sandal' + s] = p
    all_ = wear.tree((V[:13380], F), *[(p.V, p.T) for p in pieces.values()])
    for nm, p in pieces.items():
        p.open = np.maximum(wear.sky(all_, p.V, p.N, 40, 0.4, 0.006), 0.24 if nm.startswith('sandal') else 0.05)
    # their skin where it shows, and a little way in under every edge
    NB = wear.normals(V, wear.tris(F))
    cloth = wear.tree(*[(pieces[k].V, pieces[k].T) for k in ('tunic', 'mantle') if k in pieces])
    under = np.array([cloth.ray_cast(wear.Vector(p + q * 0.001), wear.Vector(q), 0.10 * size)[0] is not None for p, q in zip(V[:13380], NB[:13380])])
    see = np.zeros(len(V), bool)
    see[:13380] = ~under
    see |= (share('head') > 0.5) & (b['rest'][:, 2] > m0['ear'][2] - 0.01)      # and all of the face, which turns in its veil
    trunk = share('chest', 'spine', 'pelvis', 'thigh.L', 'thigh.R') > 0.5
    see &= ~trunk | (V[:, 1] > J['neck01'][1] - 0.05 * size)
    for _ in range(3):
        see[F[see[F].any(1)]] = True
    keep = see[F].all(1)
    print('SKIN squares', int(keep.sum()), 'of', len(F))
    sb = wear.sky(all_, V[:13380], NB[:13380], 40, 0.4, 0.004)
    sb = np.concatenate([sb, np.ones(len(V) - len(sb))])
    sheets = out + '/sheets'
    os.makedirs(sheets, exist_ok=True)
    rows = {f'{n_}.{k}': getattr(p, k) for n_, p in pieces.items() for k in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')}
    s = dict(names=np.array(names), skin=F[keep], skinT=b['FT'][keep], sb=sb, NB=NB, sink=np.zeros(len(V)), **rows)
    np.savez_compressed(out + '/shape.npz', **s)
    # the sheet: undyed wool, the veil's own colour under it, leather in the right-hand column
    h, w = int(PX * SHEET[1] / SHEET[0]), PX
    cloud = grain((h, w), (30, 60), (90, 12), seed=3)
    col = rgb(how.get('cloth', '#b9ab8d')) * (1 + 0.045 * cloud + 0.02 * grain((h, w), 1.0, seed=4))[..., None]
    px = PX / SHEET[0]
    if how.get('veil'):
        r = slice(int((VEIL - 0.04) * px), None)
        col[r] = rgb(how['veil']) * (1 + 0.05 * cloud[r] + 0.02 * grain(col[r].shape[:2], 1.0, seed=5))[..., None]
    r = (slice(None), slice(int(SIDE * px), None))
    col[r] = rgb('#5a3a24') * (1 + 0.08 * grain(col[r].shape[:2], (2, 14), seed=6))[..., None]
    if os.environ.get('GREY'):
        col[:] = rgb('#a5a5a5')
    saved(col, sheets + '/cloth.png')
    saved(np.dstack([np.full((h // 2, w // 2), 0.5)] * 2 + [np.ones((h // 2, w // 2))]), sheets + '/cloth-n.png')
    skin_.main(data, skins, b, s, sheets, who)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
