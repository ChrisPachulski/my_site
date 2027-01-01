# Somebody's own skin, eyes and hair, for paint.py and plain.py: MakeHuman's skins with the shaven scalp painted out, the lines of their years pressed in, laid out again without what
# the clothes cover; and where each lock grows. The old man's beard and fringe are here, everybody else's hair is in hair.py.
#   person.json: "skin": [["young_caucasian_female", 0.6], ["young_african_female", 0.4]]   how much of which of MakeHuman's; "eyes": "#5d7480"; "sun": 0 to 1; "years" says the rest
#   "gaze": 1.0   metres before them where their two eyes meet; side by side into the distance if it is not said        "ring": 0.3   how dark the iris is at its edge, 0 to 1, 0.70 if it is not said
#   "iris": 0.265   how large the iris is on the eye's round, 0.300 if it is not said        "lid": 0.25   how dark the eye is under the upper lid, 0.12 if it is not said
#   "reads": {"down": 28, "aside": 7}   who has a book before them: how many degrees the lines lie under where the head points, and half a line; their eyes then move (reads.js)
import json
import math
import os

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

from mathutils import Vector

import hair as hairs
import person
import wear
from limbs import BROWN, limbs
from limbs import feet as trodden
from paint import SKIN_PX, frames, grain, laid, opened, rgb, saved, spread      # noqa: F401
from shape import own as own_of
from wear import smooth, unit

EYE_AT = (0.950, 0.950, 0.045)                               # the eye's round on the sheet, and half its size


SEAM, DIM = 0.030, 0.08                                     # metres over which two tones meet on the neck; and the light that skin has however deep it lies under cloth: with none at all it was black


def evened_(sheet, G, B, R, F, FT, new, tri, W, names):
    """Where two pieces of the sheet meet on the neck and under the ears each comes to the tone half way between them, over 30 mm: they are painted apart, and there was an edge. Changes sheet."""
    px, near = len(sheet), W[:, [names.index('head'), names.index('neck')]].sum(1) > 0.5
    part = connected(FT, len(new))
    ends = np.unique(np.stack([F.ravel(), FT.ravel()], 1), axis=0)
    ends = ends[near[ends[:, 0]]]
    kinds = np.unique(np.stack([ends[:, 0], part[ends[:, 1]]], 1), axis=0)
    v, many = np.unique(kinds[:, 0], return_counts=True)      # corners that two pieces have; one piece that meets itself was painted as one
    ends = ends[np.isin(ends[:, 0], v[many > 1])]
    if not len(ends):
        return
    here = G >= 0
    on_ = nd.gaussian_filter(here.astype(float), 5.0)
    soft = np.stack([nd.gaussian_filter(np.where(here, sheet[..., c], 0), 5.0) for c in range(3)], -1) / np.maximum(on_, 1e-6)[..., None]
    at = (new[ends[:, 1]] * px).astype(int).clip(0, px - 1)
    own = soft[at[:, 1], at[:, 0]]
    _, who = np.unique(ends[:, 0], return_inverse=True)
    who = who.ravel()
    mean = np.stack([np.bincount(who, own[:, c]) for c in range(3)], 1) / np.bincount(who)[:, None]
    off = mean[who] - own
    P, mine = (R[tri[G[here]]] * B[here][..., None]).sum(1), part[wear.tris(FT)[G[here], 0]]
    add = np.zeros((int(here.sum()), 3))
    for k in np.unique(part[ends[:, 1]]):
        a, q = part[ends[:, 1]] == k, np.flatnonzero(mine == k)
        far, i = cKDTree(R[ends[a, 0]]).query(P[q], k=min(6, int(a.sum())), distance_upper_bound=SEAM)
        far, i = far.reshape(len(q), -1), i.reshape(len(q), -1)
        w = np.where(np.isfinite(far), 1 / (np.where(np.isfinite(far), far, 1) + 0.002) ** 2, 0)
        d = (off[a][np.where(np.isfinite(far), i, 0)] * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None]
        add[q] = d * (1 - smooth(far.min(1), 0.0, SEAM))[:, None]
    sheet[here] = np.clip(sheet[here] + add, 0, 1)
    print('SEAM', len(np.unique(who)), 'corners, as much as', round(float(np.abs(off).max()), 3), 'of one tone off')


def connected(FT, n):
    link = coo_matrix((np.ones(len(FT) * 3), (np.repeat(FT[:, 0], 3), FT[:, 1:].ravel())), shape=(n, n))
    return connected_components(link, directed=False)[1]


def unfolded(R, V, F, times=40):
    """The body as it stands, V, without the folds a bent joint makes in it: both it and the body at rest, R, are smoothed, and what the smoothing took from the one at rest is put
    back on the other, each bit turned as its skin has turned (animators call it a delta mush)."""
    on = np.unique(F)
    to = np.full(len(R), -1)
    to[on] = np.arange(len(on))
    Q = to[F]
    link, tri = wear.edges(Q), wear.tris(Q)
    beside = np.zeros(len(on), int)
    beside[link[:, 0]], beside[link[:, 1]] = link[:, 1], link[:, 0]

    def frame(P):
        n = wear.normals(P, tri)
        t = P[beside] - P
        t = unit(t - n * (t * n).sum(1, keepdims=True))
        return np.stack([n, t, np.cross(n, t)], 1)
    a, b = wear.eased(R[on], link, times), wear.eased(V[on], link, times)
    own = np.einsum('kij,kj->ki', frame(a), R[on] - a)
    out = V.copy()
    out[on] = b + np.einsum('kij,ki->kj', frame(b), own)
    return out


def unturned(V, F, near, say=''):
    """V with every bit of skin near a bent joint that still lies inside out eased with what is round it, until none does."""
    V, tri = V.copy(), wear.tris(F)
    link = wear.edges(F)
    A = coo_matrix((np.ones(2 * len(link)), (np.r_[link[:, 0], link[:, 1]], np.r_[link[:, 1], link[:, 0]])), shape=(len(V), len(V))).tocsr()
    many = np.maximum(np.asarray(A.sum(1)), 1)
    for go in range(200):
        face = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
        usual = wear.normals(V, tri)
        for _ in range(6):
            usual = unit(usual + A @ usual / many)
        lean = (unit(face) * usual[tri].mean(1)).sum(1)
        odd = (lean < 0.30) & near[tri].all(1)
        if not odd.any():
            break
        on = np.zeros(len(V))
        on[tri[odd]] = 1
        for _ in range(3):
            on = np.maximum(on, 0.8 * (A @ on > 0) * (near > 0))
        V += 0.5 * on[:, None] * (A @ V / many - V)
    print('TURNED IN' + say, int(odd.sum()), 'left after', go)
    return V


def pliable(V, F, W, act, near):
    """V so that no skin near a bent joint lies inside out at the other end of what they do either, where an elbow may be bent further: what it is eased by there is taken back to the pose, to and fro."""
    B = np.einsum('ij,jkl->ikl', W, act)
    was = V
    for _ in range(4):
        then = (B[:, :3, :3] @ V[..., None])[..., 0] + B[:, :3, 3]
        moved = unturned(then, F, near, ' as they move') - then
        if np.abs(moved).max() < 1e-5:
            break
        V = unturned(V + np.linalg.solve(B[:, :3, :3], moved[..., None])[..., 0], F, near)
    print('EASED for what they do, at most', round(float(np.linalg.norm(V - was, axis=1).max() * 1000), 1), 'mm')
    return V


BROW_AT = np.linspace(0.010, 0.050, 9)


def ridge(b, eye):
    """How high the edge of the brow's bone is over the middle of the eye, at BROW_AT from the middle of the face out (both, one under the other): where the face, seen from the side, turns in toward the
    eye, under what stands out furthest between the lid and the forehead. Both sides' mean, drawn as one even bow."""
    k = eye[0] / 0.032                                       # a child's face is smaller
    out = []
    for sg in (-1, 1):
        on = b[(b[:, 0] * sg > -0.012 * k) & (b[:, 0] * sg < 0.064 * k) & (b[:, 1] > eye[1] - 0.006 * k) & (b[:, 1] < eye[1] + 0.062 * k) & (b[:, 2] > eye[2] - 0.030 * k)]
        face = LinearNDInterpolator(np.stack([on[:, 0] * sg, on[:, 1]], 1), on[:, 2])
        up = np.linspace(0.009, 0.044, 71) * k
        for x_ in BROW_AT * k:
            z_ = face(np.full(71, x_), eye[1] + up)
            ok = np.isfinite(z_)
            if ok.sum() < 40:
                out.append(np.nan)
                continue
            u, v = up[ok], nd.gaussian_filter1d(z_[ok], 3)
            far = (v - v[0]) * (u[-1] - u[0]) - (u - u[0]) * (v[-1] - v[0])      # how far it stands out before the line from the lid to the forehead
            i = far.argmax()
            under = np.gradient(v, u)[:i + 1].argmax()       # where it goes in to the eye most steeply
            out.append(0.40 * u[i] + 0.60 * u[under])
    high = np.nanmean(np.array(out).reshape(2, -1), 0)
    good = np.isfinite(high)
    bow = np.polyval(np.polyfit(BROW_AT[good], high[good], 2), BROW_AT)
    return np.stack([BROW_AT, bow.mean() + 0.45 * (bow - bow.mean())])      # the socket is rounder than what grows over it


def landmarks(R):
    b = R[:13380]
    e = R[14598:14670]
    eye = (e.max(0) + e.min(0)) / 2
    front = b[(np.abs(b[:, 0]) < 0.02) & (b[:, 1] > eye[1] - 0.10)]
    nose = front[front[:, 2].argmax()]
    mouth = np.array([0.0, (R[15060:15128, 1].min() + R[14992:15060, 1].max()) / 2, 0.0])      # where his teeth meet
    mouth[2] = b[(np.abs(b[:, 0]) < 0.012) & (np.abs(b[:, 1] - mouth[1]) < 0.01)][:, 2].max()
    under = b[(np.abs(b[:, 0]) < 0.012) & (b[:, 2] > mouth[2] - 0.028) & (b[:, 1] < mouth[1]) & (b[:, 1] > mouth[1] - 0.08)]
    chin = under[under[:, 1].argmin()]
    head = b[b[:, 1] > mouth[1]]
    ear = head[head[:, 0] > head[:, 0].max() - 0.010].mean(0)
    crown = head[head[:, 1].argmax()]
    return dict(brow=ridge(b, eye), eye=eye, r=float((e.max(0) - e.min(0)).max() / 2), nose=nose, mouth=mouth, chin=chin, ear=ear, crown=crown)


def mixed(skins, who):
    """MakeHuman's pictures of skin, laid one over another in their shares: all are on the one sheet of its body."""
    if os.path.isfile(skins):
        return opened(skins)
    total, out = sum(w for _, w in who['skin']), 0
    for name, w in who['skin']:
        folder = os.path.join(skins, name)
        file = next(f for f in sorted(os.listdir(folder)) if f.endswith('.png') and 'diffuse' in f)
        out = out + opened(os.path.join(folder, file)) * w / total
    return out


def shut(R, F, m, uneven=0.0):
    """MakeHuman's lips stand a little apart, and one saw a dark slit on the side away from the sun and a pale one on the other: everybody's mouth looked crooked. They are brought
    together. (how far each corner goes, far(x, y, z): how far a spot of the face is from the line between them). uneven: metres that their left corner is higher than the right."""
    n, mouth = 13380, m['mouth']
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    k, many = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    k, many = k[k[:, 0] != k[:, 1]], many[k[:, 0] != k[:, 1]]
    rim = np.unique(k[many == 1])
    rim = rim[(np.abs(R[rim, 0]) < 0.040) & (np.abs(R[rim, 1] - mouth[1]) < 0.016) & (R[rim, 2] > mouth[2] - 0.050)]
    ends = R[rim[[R[rim, 0].argmin(), R[rim, 0].argmax()]]]
    half = (ends[1, 0] - ends[0, 0]) / 2
    inside = rim[np.abs(R[rim, 0]) < 0.75 * half]
    mids = np.interp(R[inside, 0], ends[:, 0], ends[:, 1])
    # the rim is one round: its two arcs between the corners are the two lips'
    arcs = k[many == 1]
    arcs = arcs[np.isin(arcs, inside).all(1)]
    lab = connected(np.concatenate([arcs, arcs[:, :1], arcs[:, :1]], 1), n)
    groups = [inside[lab[inside] == g] for g in np.unique(lab[inside])]
    groups = sorted((g for g in groups if len(g) > 3), key=lambda g: R[g, 1].mean())
    if len(groups) < 2:
        raise SystemExit(f'Error: the lips were not found: {len(groups)} arcs, {len(rim)} corners, {np.round(mids[:3], 4)}')
    web = coo_matrix((np.linalg.norm(R[k[:, 0]] - R[k[:, 1]], axis=1), (k[:, 0], k[:, 1])), shape=(len(R), len(R))).tocsr()
    low, high = (dijkstra(web, directed=False, indices=g, min_only=True, limit=0.05)[:n] for g in (groups[0], groups[-1]))
    lower, upper = (low < high) & (low < 0.020), (high < low) & (high < 0.020)
    lower, upper = [q & (R[:n, 2] > mouth[2] - 0.050) for q in (lower, upper)]
    xs, ys = np.linspace(-0.985 * half, 0.985 * half, 33), np.arange(-0.016, 0.0161, 0.0002)
    go, x = np.zeros_like(R), R[:n, 0]
    first = None
    for turn in range(4):
        seen = wear.tree(((R + go)[:n], F))
        gap, line, face_ = np.zeros(len(xs)), np.zeros(len(xs)), np.zeros(len(xs))
        for i, q in enumerate(xs):                            # how deep the face is from before it, down across the mouth: the lips are the two heights beside the slit
            mid = np.interp(q, ends[:, 0], ends[:, 1])
            deep = np.array([(lambda hit: hit.z if hit else -1.0)(seen.ray_cast(Vector((q, mid + y_, mouth[2] + 0.05)), Vector((0, 0, -1)))[0]) for y_ in ys])
            pit = np.flatnonzero(np.abs(ys) < 0.008) if first is None else np.flatnonzero(np.abs(ys + mid - first[i]) < 0.0012)      # once shut the groove under them is the deeper
            pit = pit[deep[pit].argmin()]
            tall = min(deep[pit:pit + 40].max(), deep[max(0, pit - 40):pit + 1].max()) - 0.0022
            face_[i] = tall + 0.0022
            if deep[pit] >= tall:
                line[i] = mid + ys[pit]
                continue
            up_, down = pit + np.argmax(deep[pit:] >= tall), pit - np.argmax(deep[pit::-1] >= tall)
            gap[i], line[i] = ys[up_] - ys[down], mid + (ys[up_] + ys[down]) / 2
        gap, line, face_ = (np.convolve(np.pad(q, 2, 'edge'), np.ones(5) / 5, 'valid') for q in (gap, line, face_))
        if first is None:                                     # one even curve from corner to corner: at the ends the groove beside them may lie deeper
            sure = np.r_[np.full(1, 8.0), smooth(np.abs(xs), 0.95 * half, 0.80 * half) + 0.02, np.full(1, 8.0)]
            first = np.polyval(np.polyfit(np.r_[ends[0, 0], xs, ends[1, 0]], np.r_[ends[0, 1], nd.median_filter(line, 5, mode='nearest'), ends[1, 1]], 4, w=sure), xs)
        line = first
        print('LIPS apart', (gap * 1000).round(2)[::4].tolist(), 'mm; from corner to corner', round(2 * half * 1000, 1))
        if turn == 3 or gap.max() < 0.0003:
            break
        y, z = (R + go)[:n, 1], R[:n, 2]
        near = smooth(np.abs(y - np.interp(x, xs, line)), 0.013, 0.004) * smooth(z, mouth[2] - 0.050, mouth[2] - 0.030) * smooth(np.abs(x), 1.08 * half, 0.96 * half)
        folded = smooth(z, np.interp(x, xs, face_) - 0.0025, np.interp(x, xs, face_) - 0.0060)      # what is folded in goes along and further in, or it comes out through the other lip
        if turn == 0:
            go[:n, 2] -= 0.0045 * near * folded * (lower | upper)
        go[:n, 1] += near * (np.interp(x, xs, gap) / 2 + 0.0001) * (lower.astype(float) - upper)
    y, z = R[:n, 1], R[:n, 2]
    lean = smooth(np.hypot(x / (1.5 * half), (y - mouth[1]) / 0.022), 1.0, 0.5) * smooth(z, mouth[2] - 0.050, mouth[2] - 0.030) * np.clip(x / half, -1, 1) * uneven / 2
    go[:n, 1] += lean

    def far(x_, y_, z_):
        """How far from the line between the lips, and how far within the mouth, 0 to 1."""
        within = smooth(np.interp(x_, xs, face_) - z_, 0.0022, 0.0042) * smooth(np.abs(y_ - np.interp(x_, xs, line)), 0.0045, 0.0030) * smooth(np.abs(x_), 1.02 * half, 0.90 * half) * (z_ > mouth[2] - 0.045)
        return np.hypot(y_ - np.interp(x_, xs, line + np.clip(xs / half, -1, 1) * uneven / 2), np.maximum(np.abs(x_) - 0.985 * half, 0)) + 9 * (z_ < mouth[2] - 0.045), within
    return go, far


def lidded(R, F, m):
    """How far each corner goes for the lids to lie over the ball, whatever a face or its years did to them: a low lid or a bag under it let the ball through as a dark spot."""
    go, seen = np.zeros_like(R), np.unique(F)
    out = wear.normals(R, wear.tris(F))[seen]
    for sg in (1, -1):
        d = R[seen] - m['eye'] * [sg, 1, 1]
        far = np.linalg.norm(d, axis=1)
        a = np.arccos(np.clip(d[:, 2] / np.maximum(far, 1e-9), -1, 1))
        ball = m['r'] * 0.985 + 0.0007 * np.exp(-(a / math.radians(28)) ** 4) + 0.0011      # as it is made below, and the lid's own thickness
        # only the lid's outside and its edge: its lining stays where it is, or the two lie in one
        faces = (out * d).sum(1) / np.maximum(far, 1e-9)
        on = (a < math.radians(88)) & (far < ball) & (far > 0.60 * m['r']) & (faces > -0.10)
        go[seen[on]] = (d / np.maximum(far, 1e-9)[:, None] * (ball - far)[:, None])[on]
        print('LIDS', 'L' if sg > 0 else 'R', int(on.sum()), 'corners out, at most', round(float((ball - far)[on].max() * 1000) if on.any() else 0.0, 2), 'mm')
    return go


def covered(R, V, N, W, names, s, J, young):
    """How much of each corner is under the clothes and no concern of anybody's, 0 to 1. What lies within 35 mm of bare skin is let be, for cloth moves; of a child nothing of the trunk is kept from a hand's
    breadth under the neck down, covered or not."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    size = J['head'][1] / 1.60
    cloths = [n[:-2] for n in s if n.endswith('.V') and n[:-2] not in ('cord', 'fringe') and np.isin(s[n[:-2] + '.kind'], (1, 2)).mean() > 0.5]
    over = wear.tree(*[(s[n + '.V'], s[n + '.T']) for n in cloths])
    trunk = share('pelvis', 'spine', 'chest', 'thigh.L', 'thigh.R', 'upperarm.L', 'upperarm.R') > 0.5
    under = np.zeros(len(V), bool)
    for i in np.flatnonzero(trunk[:13380]):
        under[i] = over.ray_cast(Vector(V[i] + N[i] * -0.004), Vector(N[i]), 0.14 * size)[0] is not None
    bare = np.zeros(len(V), bool)
    bare[:13380] = ~under[:13380]
    much = np.zeros(len(V))
    much[under] = smooth(cKDTree(V[bare]).query(V[under])[0], 0.015 * size, 0.035 * size)
    if young:
        body = smooth(share('pelvis', 'spine', 'chest', 'thigh.L', 'thigh.R'), 0.05, 0.35)
        neck = R[:13380][share('neck')[:13380] > 0.5][:, 1].min()
        much = np.maximum(much, body * smooth(R[:, 1], neck - 0.055, neck - 0.085))
    return much


def jawed(R, m, much):
    """A child's jaw stands clear of its neck: what is under it goes up a little behind its edge, and the neck below the ears goes in. How far each corner goes."""
    ear, chin = m['ear'], m['chin']
    x, y, z = R[:13380].T
    along = np.clip((chin[2] - 0.008 - z) / (chin[2] - 0.008 - ear[2]), 0, 1)
    edge = chin[1] + (ear[1] - 0.034 - chin[1]) * along ** 1.4      # how high the jaw's edge is, from the chin back to under the ear
    behind = smooth(edge - y, -0.004, 0.006) * smooth(edge - y, 0.050, 0.022) * smooth(z, chin[2] - 0.004, chin[2] - 0.016) * smooth(z, ear[2] - 0.045, ear[2] - 0.015)
    go = np.zeros_like(R)
    go[:13380, 1] = 0.0065 * much * behind * smooth(np.abs(x), 0.052, 0.034)
    go[:13380, 0] = -0.11 * much * x * smooth(edge - y, 0.000, 0.016) * smooth(edge - y, 0.085, 0.040) * smooth(z, chin[2] - 0.010, chin[2] - 0.035)
    return go


def evened(col, on, much, good, fine, tiny):
    """Skin without the blotches and folds of the photograph it is from: what is broad in its colour stays. much: how far, 0 to 1; good: the spots its colour is taken from."""
    shape, a = on.shape, np.zeros(on.shape)
    a[on] = good
    out = np.empty_like(col)
    weigh = np.maximum(nd.gaussian_filter(a, 40), 1e-4)
    for c in range(3):
        q = np.zeros(shape)
        q[on] = col[:, c] * good
        out[:, c] = (nd.gaussian_filter(q, 40) / weigh)[on]
    much = (much * smooth(weigh[on], 0.02, 0.2))[:, None]
    return col * (1 - much) + out * (1 + 0.018 * fine + 0.016 * tiny)[:, None] * much


def smiled(x, y, z, m, cloud):
    """The fold from the wing of the nose to past the corner of the mouth, and the short one under that."""
    nose, mouth = m['nose'], m['mouth']
    t = np.clip((nose[1] + 0.002 - y) / (nose[1] - mouth[1] + 0.010), 0, 1)
    d = np.abs(x) - (0.019 + 0.017 * t ** 0.8)
    fold = (0.55 * np.exp(-(d / 0.0012) ** 2) + 0.45 * np.exp(-(d / 0.0040) ** 2)) * smooth(y, nose[1] + 0.004, nose[1] - 0.004) * smooth(y, mouth[1] - 0.012, mouth[1] - 0.002)
    t = np.clip((mouth[1] - 0.004 - y) / 0.020, 0, 1)
    d = np.abs(x) - (0.029 + 0.004 * t)
    fold = np.maximum(fold, 0.6 * np.exp(-(d / 0.0014) ** 2) * smooth(y, mouth[1] - 0.004, mouth[1] - 0.009) * smooth(y, mouth[1] - 0.026, mouth[1] - 0.016))
    return fold * smooth(z, mouth[2] - 0.045, mouth[2] - 0.030) * (0.75 + 0.25 * smooth(cloud, -0.8, 0.8))


def main(data, image, b, s, out, who=None):
    # aged: 0 for the young, 1 for the old man this was first made for; less: how much smaller than a grown one this head is, for all the measures below are a grown one's
    his = who is None or 'targets' in who
    who = who or {}
    aged = 1.0 if his else max(0.0, person.lined(who) - 1)
    grown_ = 1.0 if his else min(1.0, person.lined(who))
    b = dict(b)
    less = 1.0
    if not his:
        m_ = landmarks(b['rest'])
        less = float(m_['eye'][0] / 0.030 + (m_['crown'][1] - m_['eye'][1]) / 0.114) / 2
        b['rest'] = b['rest'] / less
    back = np.diag([less, less, less, 1.0])                            # from there back to their own size
    F, FT = s['skin'], s['skinT']
    lab = connected(FT, len(b['uv']))[FT[:, 0]]                # the mouth's inside and the eyes' are nobody's to see
    dim = (s['sb'][F].mean(1) < 0.16) & (b['W'][F][..., list(b['names']).index('head')].mean(1) > 0.5)      # only in his head: a covered forearm is dim too, and his hand is on it
    keep = np.array([dim[lab == i].mean() < 0.6 for i in range(lab.max() + 1)])[lab]
    print('UNSEEN', int((~keep).sum()))
    F, FT = F[keep], FT[keep]
    R, V, N, W, uv = b['rest'], b['V'], s['NB'], b['W'].astype(float), b['uv'].copy()
    V = V - N * s['sink'][:, None]
    # a wrist or an elbow bent this far folds through itself: there the skin is eased until it lies flat again
    bent = np.zeros(len(V))
    for name_, at_ in zip(b['jnames'], b['J']):
        if str(name_).startswith(('wrist', 'lowerarm01')):
            r_ = (0.062, 0.036) if str(name_).startswith('wrist') else (0.075, 0.048)
            bent = np.maximum(bent, smooth(np.linalg.norm(V - at_, axis=1), *r_))
    V = np.where(bent[:, None] > 0, V + (unfolded(R, V, F) - V) * bent[:, None], V)
    if not his:
        V = pliable(unturned(V, F, bent > 0), F, W, b['act'], bent > 0)
    names = list(b['names'])
    if not his:
        moved, parted = shut(R, F, landmarks(R), who.get('uneven', 0.0))
        moved = moved + jawed(R, landmarks(R), 1 - grown_)
        moved = moved + lidded(R + moved, F, landmarks(R))
        R = R + moved
        V = V + moved @ b['JM'][[str(q) for q in b['jnames']].index('head')][:3, :3].T * less
        N = np.where((np.abs(moved).max(1) > 1e-5)[:, None], wear.normals(V, wear.tris(F)), N)
    uv[:, 1] = 1 - uv[:, 1]
    m = landmarks(R)
    print('SCALE', round(less, 3), 'aged', round(aged, 2), {k: np.round(v, 3).tolist() for k, v in m.items()})
    style = who.get('hair', {})
    crop = (lambda x_, y_, z_: hairs.scalp(x_, y_, z_, m, style.get('line', 0.0)) * (style.get('style') != 'none') * hairs.unparted(x_, y_, z_, m, style)) if not his else (lambda x_, y_, z_: fringe(x_, y_, z_, m))
    eye, nose, mouth, chin, ear, crown = (m[k] for k in ('eye', 'nose', 'mouth', 'chin', 'ear', 'crown'))
    T3, U3 = wear.tris(F), wear.tris(FT)
    head = W[:, names.index('head')]

    # -- his skin on its own sheet, every texel knowing where on him it is
    img = mixed(image, who)
    n = img.shape[0]
    corner = np.arange(len(T3) * 3).reshape(-1, 3)
    G, B = laid(uv[U3].reshape(-1, 2), corner, n, n, 2.0)
    on = G >= 0
    g, w = G[on], B[on]
    at = lambda A: (A[T3[g]] * w.reshape(-1, 3, *[1] * (A.ndim - 1))).sum(1)      # noqa: E731
    P, NN, ish = at(R), unit(at(N)), at(head)
    x, y, z = P.T
    col = img[on].copy()
    cloud, fine, tiny = [grain((n, n), *q, seed=i)[on] for i, q in enumerate(((60, 30), (9, 4), (1.2,)), 31)]
    if not his:                                               # what a photograph has of somebody's cheeks is not theirs
        near_lip = np.hypot(np.abs(x) / 0.030, (y - mouth[1]) / 0.0125) + 9 * smooth(z, mouth[2] - 0.030, mouth[2] - 0.045)
        cheek = np.exp(-(((np.abs(x) - 0.047) / 0.026) ** 2 + ((y - nose[1] + 0.012) / 0.034) ** 2) ** 2) * smooth(z, ear[2] + 0.005, ear[2] + 0.03) * smooth(eye[1] - y, 0.012, 0.022)
        around = smooth(eye[1] - y, 0.016, 0.028) * smooth(y, chin[1] - 0.045, chin[1] - 0.015) * smooth(z, ear[2] - 0.01, ear[2] + 0.02) * (1 - np.exp(-((x / 0.017) ** 2 + ((y - nose[1]) / 0.014) ** 2) ** 2))
        even_ = np.maximum(cheek * (0.35 + 0.62 * min(1.0, 2 * aged)), around * max(1 - grown_, 0.95 * min(1.0, 2 * aged))) * smooth(near_lip, 1.0, 1.5) * smooth(ish, 0.3, 0.7)
        col = evened(col, on, even_, (near_lip > 1.15) & (np.hypot((np.abs(x) - eye[0]) / 0.024, (y - eye[1]) / 0.013) > 1), fine, tiny)
    # bald: what was shaven has the brow's skin
    brow = (np.abs(x) < 0.035) & (y > eye[1] + 0.028) & (y < eye[1] + 0.048) & (z > eye[2] - 0.02)
    tone = np.median(col[brow], axis=0)
    face = smooth(z, ear[2] + 0.022, ear[2] + 0.048) * smooth(y, eye[1] + 0.062, eye[1] + 0.040)
    low = smooth(y, ear[1] - 0.075, ear[1] - 0.115)                                 # the nape under the hair
    lobe = np.exp(-(((np.abs(x) - ear[0]) / 0.016) ** 2 + ((y - ear[1]) / 0.040) ** 2 + ((z - ear[2]) / 0.030) ** 2)) > 0.30
    bare = np.clip(1 - np.maximum(np.maximum(face, low), lobe), 0, 1) * smooth(ish, 0.3, 0.7)
    fill = tone * (1 + 0.035 * cloud + 0.030 * fine + 0.012 * tiny)[:, None] * (1 - 0.05 * smooth(cloud, 0, 1.5)[:, None] * [0, 1, 1])
    spots = smooth(grain((n, n), 4.5, 2.5, seed=40)[on] + 0.5 * cloud, 1.5, 2.6) * smooth(y, eye[1] + 0.01, eye[1] + 0.06)
    fill = fill * (1 - 0.24 * aged * spots[:, None] * [0.6, 1.0, 1.15])
    col = col * (1 - bare[:, None]) + fill * bare[:, None]
    # out of doors all his life: browner and redder, the crown, the nose, the ears and the cheeks most, less under the brow and the chin
    col = col * ([0.75, 0.75, 0.74] if his else np.array([1.0, 0.97, 0.93]) * (0.90 - 0.14 * who.get('sun', 0.5)))
    col = col * (1 - 0.20 * aged) + 0.20 * aged * (col @ [0.35, 0.5, 0.15])[:, None]      # paler blood than a young man's
    ball = lambda c, r: np.exp(-(((np.abs(x) - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2))      # noqa: E731
    red = 0.75 * ball((0, nose[1], nose[2]), (0.018, 0.018, 0.022)) + 0.55 * ball((0.040, nose[1] + 0.005, nose[2] - 0.035), (0.020, 0.020, 0.03)) + 0.5 * lobe + 0.20 * smooth(y, eye[1] + 0.05, crown[1])
    hands = at(W[:, [names.index(q) for q in ('hand.L', 'hand.R')]].sum(1))
    nape = smooth(z, ear[2] + 0.01, ear[2] - 0.03) * smooth(y, ear[1] - 0.03, ear[1] - 0.06) * smooth(ish + at(W[:, names.index('neck')]), 0.2, 0.6)
    col *= 1 - nape[:, None] * (0.25 * who.get('sun', 0.5) * (1 - aged) + aged) * [0.10, 0.24, 0.30] * (1 + 0.25 * np.clip(cloud, -1, 1))[:, None]      # burnt for sixty summers
    feet = at(W[:, [names.index(q) for q in ('foot.L', 'foot.R')]].sum(1))
    red = np.clip(red + 0.22 * hands, 0, 1) * ((0.55 + 0.45 * aged) if his else 0.55) * (0.75 + 0.25 * smooth(fine, -1, 1))
    col *= 1 - red[:, None] * np.array([0.02, 0.13, 0.13])
    veins = smooth(np.abs(grain((n, n), 5, seed=41)[on]), 0.10, 0.02) * (ball((0.034, nose[1] + 0.004, nose[2] - 0.028), (0.016, 0.014, 0.03)) + ball((0, nose[1], nose[2]), (0.014, 0.012, 0.02)))
    col *= 1 - 0.16 * aged * veins[:, None] * [0.3, 1.0, 0.9]
    dusty = feet * smooth(P[:, 1], 0.12, 0.01) * (0.35 + 0.65 * smooth(fine + cloud, -1, 1.2))
    col = col * (1 - 0.50 * dusty[:, None]) + rgb('#8d7758') * 0.50 * dusty[:, None]

    # -- what is pressed into it, metres
    lum = np.zeros((n, n))
    lum[on] = img[on] @ [0.3, 0.6, 0.1]
    fuzzy = lambda s_: nd.gaussian_filter(lum, s_) / np.maximum(nd.gaussian_filter(on.astype(float), s_), 1e-3)      # noqa: E731
    lines = ((lum - fuzzy(5)) / np.maximum(fuzzy(5), 0.1))[on] * (1 - bare)
    high = 0.0042 * np.clip(nd.gaussian_filter(np.where(on, lum - fuzzy(5), 0), 0.8)[on], -0.10, 0.06) * (1 - bare)
    before = smooth(z, eye[2] - 0.03, eye[2] - 0.005)
    wob = 0.0022 * np.sin(x * 95 + 0.6) + 0.0014 * np.sin(x * 190 + 2.0)
    crease = np.zeros(len(x))
    for i, (h, deep) in enumerate(((0.0290, 0.55), (0.0385, 0.95), (0.0480, 1.0), (0.0575, 0.70), (0.0655, 0.35))):
        d = y - (eye[1] + h - 1.6 * x ** 2 * (1 + 0.4 * i) + wob * (1 if i % 2 else -0.7))
        crease = np.maximum(crease, deep * (0.65 * np.exp(-(d / 0.0011) ** 2) + 0.35 * np.exp(-(d / 0.0030) ** 2)) * smooth(np.abs(x), 0.050 - 0.004 * i, 0.020) * (0.55 + 0.45 * smooth(np.sin(x * 130 + i * 2.1), -0.9, 0.2)))
    for sg in (-1, 1):
        crease = np.maximum(crease, (0.55 if sg < 0 else 0.75) * np.exp(-((x - sg * (0.0060 + 0.16 * (y - eye[1] - 0.018)) - 0.0010 * np.sin(y * 260 + sg)) / 0.0017) ** 2) * smooth(y, eye[1] + 0.008, eye[1] + 0.016) * smooth(y, eye[1] + 0.038, eye[1] + 0.026))
    crease *= before
    behind = smooth(z, ear[2] - 0.005, ear[2] - 0.035)
    for i, h in enumerate((0.056, 0.074, 0.097)):              # across the nape, and slanting ones between
        d = y - (ear[1] - h + 1.2 * x ** 2 + 0.0018 * np.sin(x * 70 + i) + 0.0010 * cloud)
        crease = np.maximum(crease, (0.7 * np.exp(-(d / 0.0014) ** 2) + 0.4 * np.exp(-(d / 0.0045) ** 2)) * behind * (0.5 + 0.5 * smooth(cloud, -0.8, 0.8)))
    q = np.stack([np.abs(x) - eye[0] - 0.017, y - eye[1] + 0.002], 1)
    far, a = np.hypot(*q.T), np.arctan2(q[:, 1], np.maximum(q[:, 0], 1e-5))
    crow = np.maximum(0, np.cos(a * 8.0 + 0.5 + 26 * far + 0.5 * np.sin(far * 420))) ** 7 * smooth(far, 0.004, 0.009) * smooth(far, 0.022, 0.009) * (q[:, 0] > 0) * smooth(z, ear[2] + 0.02, ear[2] + 0.05)
    crease = np.maximum(crease, 0.75 * crow)
    neck = smooth(y, chin[1] - 0.004, chin[1] - 0.020) * smooth(y, chin[1] - 0.17, chin[1] - 0.12)
    for i, h in enumerate((0.036, 0.061, 0.090)):
        d = y - (chin[1] - h + 0.30 * (z - eye[2]) + 0.0016 * np.sin(x * 60 + i * 2) + 0.0010 * cloud)
        crease = np.maximum(crease, (0.45 * np.exp(-(d / 0.0013) ** 2) + 0.35 * np.exp(-(d / 0.0040) ** 2)) * (0.45 + 0.55 * smooth(cloud, -0.8, 0.8)) * neck * smooth(z, ear[2] - 0.03, ear[2] + 0.01))
    if not his:                                               # a picture's small dark places are no pits, in a child least of all; and what the old man frowned into his brow is his
        high *= 0.12 - 0.05 * (1 - grown_)
        high *= 1 - even_
        crease = np.maximum(crease, 0.8 * smiled(x, y, z, m, cloud))
        crease *= aged * (1 - 0.65 * smooth(y, eye[1] + 0.004, eye[1] + 0.016) * before) * (0.75 if person.sex(who) < 0.5 else 1)
    high -= 0.00070 * crease
    lined = [np.exp(-(grain((n, n), s_, seed=43 + i_)[on] / 0.16) ** 2) for i_, s_ in enumerate(((1.4, 7.0), (7.0, 1.4), (2.2, 2.2)))]      # fine lines everywhere, as thin old skin has
    if not his:
        lined = [q_ * (1 - even_) for q_ in lined]
        off_, within = parted(x, y, z)
        lipline = np.exp(-(off_ / 0.0032) ** 2)              # the upper lip's shade on the lower, too fine for the shadow's map: no light of its own there
        red_ = (np.hypot(np.abs(x) / 0.016, (y - mouth[1]) / 0.008) < 1) & (off_ > 0.0020) & (off_ < 0.0060) & (within < 0.1)
        pale = 0.85 * smooth(off_, 0.0042, 0.0022) * smooth(np.abs(x), 0.030, 0.024)      # the inner lip is paler in the photograph, and now it is the lip's edge
        col = col * (1 - pale[:, None]) + 0.86 * np.median(col[red_], axis=0) * (1 + 0.02 * fine)[:, None] * pale[:, None]
        high -= 0.00020 * np.exp(-(off_ / 0.0008) ** 2)
        col *= (1 - 0.50 * np.exp(-(off_ / 0.0008) ** 2)[:, None] * [0.92, 1.0, 1.0]) * (1 - 0.86 * within[:, None])
    high -= 0.00010 * (0.15 + 0.85 * aged) * np.max(lined, axis=0) * smooth(ish, 0.3, 0.8)
    col *= 1 - 0.055 * aged * (np.max(lined, axis=0) * smooth(ish, 0.3, 0.8))[:, None]
    high += 0.00012 * (0.35 + 0.65 * aged) * grain((n, n), (2.5, 6), (6, 2.5), seed=42)[on] * (1 if his else 1 - 0.90 * even_)
    col *= (1 - 0.17 * crease)[:, None] ** [0.8, 1.0, 1.05]
    # lashes and the lids' edge; and the shade of hair not yet grown out on the lip, the cheeks and round the back
    lid = np.exp(-(((np.abs(x) - eye[0]) / 0.0165) ** 2 + ((y - eye[1]) / 0.0075) ** 2) ** 2) * smooth(z, eye[2] - 0.004, eye[2] + 0.004)
    col *= 1 - 0.16 * lid[:, None] * [0.7, 1.0, 1.0]
    grey = np.maximum(beard(x, y, z, m), 0.85 * fringe(x, y, z, m)) if his else np.max([0.45 * beard(x, y, z, m) * (style.get('beard') == 'stubble'), hairs.shaded(x, y, z, m) * (style.get('beard') == 'full'), 1.35 * crop(x, y, z), 0.85 * hairs.browed(x, y, z, m, style.get('brows', 1.0), style.get('tilt', 0.0))], axis=0) * smooth(ish, 0.3, 0.7)
    if not his and style.get('ears'):
        grey = np.maximum(grey, 1.35 * hairs.skulled(x, y, z, m, style.get('line', 0.0)) * smooth(ish, 0.3, 0.7))
    root = rgb('#85796b') if his else 0.55 * rgb(style.get('colour', '#3a2618')) + 0.10 * tone      # under hair one sees its roots
    dots = smooth(tiny + 0.4 * fine, -0.4, 1.0)
    dark = (0.62 * grey * ((0.5 + 0.5 * dots) if his else (0.88 + 0.12 * dots))).clip(0, 0.90)[:, None]
    col = col * (1 - dark) + root * dark
    shine = 0.36 + 0.24 * smooth(y, eye[1] + 0.02, crown[1] - 0.02) * smooth(ish, 0.4, 0.8) + 0.24 * ball((0, nose[1], nose[2]), (0.014, 0.016, 0.02)) - 0.18 * grey - 0.25 * dusty
    lips = ball((0, mouth[1], mouth[2]), (0.024, 0.0075, 0.02))
    shine += 0.10 * lips
    if not his:
        shine *= 1 - np.maximum(within, lipline)
    C, H, S = np.zeros((n, n, 3)), np.zeros((n, n)), np.zeros((n, n))
    C[on], H[on], S[on] = col, high, np.clip(shine, 0, 1)
    spread(C, on, 6)
    spread(H, on, 6)
    spread(S, on, 6)

    # -- laid out again: only what is seen, the head the largest
    hide = None
    if not his:                                               # what is one even tone in the end wants no room of its own: a strip of it from arm to arm across the breast made the whole sheet coarser
        places = {str(n_): np.asarray(j_) for n_, j_ in zip(b['jnames'], b['J'])}
        hide = covered(R, V, N, W, names, s, places, who.get('years', 30) < 18)
        flat_ = (hide[F] > 0.999).all(1)
        ids, to = np.unique(FT[flat_], return_inverse=True)
        FT = FT.copy()
        FT[flat_] = len(uv) + to.reshape(-1, 4)
        uv = np.concatenate([uv, uv[ids]])
        plain_ = set(np.unique(connected(FT, len(uv))[FT[flat_][:, 0]])) if flat_.any() else set()
    part = connected(FT, len(uv))[FT[:, 0]]
    share = lambda f, *q: W[f][:, [names.index(i) for i in q]].sum(1).mean()      # noqa: E731
    boxes = []
    for i in np.unique(part):
        f = np.unique(F[part == i])
        t = np.unique(FT[part == i])
        size = 0.08 if hide is not None and i in plain_ else 1.0 if share(f, 'head') > 0.4 else 1.1 if share(f, 'hand.L', 'hand.R') > 0.5 else 0.68 if share(f, 'foot.L', 'foot.R') > 0.5 else 0.95 if share(f, 'forearm.L', 'forearm.R') > 0.2 else 0.6
        boxes.append([i, uv[t].min(0) * n - 2, uv[t].max(0) * n + 2, size, (part == i).sum()])
        print('ISLAND', i, boxes[-1][4], np.round(boxes[-1][2] - boxes[-1][1]).tolist(), size)
    px = SKIN_PX
    k = 1.6
    while True:                                               # shelves, the tallest first, turned on their side where that is lower
        spots, X, Y, high_, ok = {}, 2, 2, 0, True
        for i, a_, b_, size, _ in sorted(boxes, key=lambda q: -max(q[2] - q[1]) * q[3]):
            wh = (b_ - a_) * size * k + 4
            turn = wh[1] > wh[0] and wh[1] > 0.5 * px
            ww, hh = (wh[1], wh[0]) if turn else wh
            if X + ww > px - 2:
                X, Y, high_ = 2, Y + high_, 0
            if X + ww > px - 2 or Y + hh > px - 2 - (0.1 * px if X + ww > 0.9 * px else 0):
                ok = False
                break
            spots[i] = (X, Y, turn, size * k, a_)
            X, high_ = X + ww, max(high_, hh)
        if ok:
            break
        k *= 0.97
    print('LAID at', round(k, 3))
    new = np.zeros_like(uv)
    sheet, hs, ss, full = np.zeros((px, px, 3)), np.zeros((px, px)), np.full((px, px), 0.4), np.zeros((px, px), bool)
    for i, a_, b_, size, _ in boxes:
        x0, y0, turn, kk, _ = spots[i]
        t = np.unique(FT[part == i])
        q = (uv[t] * n - a_) * kk + 2
        new[t] = (q[:, ::-1] if turn else q) + [x0, y0]
        wh = np.ceil((b_ - a_) * kk + 4).astype(int)
        yy, xx = np.mgrid[0:wh[1], 0:wh[0]]
        u_, v_ = (xx + 0.5 - 2) / kk + a_[0] - 0.5, (yy + 0.5 - 2) / kk + a_[1] - 0.5
        soft = 0.42 / kk if kk < 1 else 0
        take = lambda A: nd.map_coordinates(nd.gaussian_filter(A, soft) if soft else A, [v_, u_], order=1, mode='nearest')      # noqa: E731
        c = np.stack([take(C[..., j]) for j in range(3)] + [take(H), take(S), take(on.astype(float))], -1)
        if turn:
            c = c.transpose(1, 0, 2)
        r = (slice(int(y0), int(y0) + c.shape[0]), slice(int(x0), int(x0) + c.shape[1]))
        c = c[:sheet[r].shape[0], :sheet[r].shape[1]]
        sheet[r], hs[r], ss[r], full[r] = c[..., :3], c[..., 3] * 1.0, c[..., 4], c[..., 5] > 0.02
    new /= px
    # past every edge the nearest skin goes on, for thinning lets a triangle lean out over it, and there it was black; far out one even tone, which weighs nothing
    off, by = nd.distance_transform_edt(~full, return_indices=True)
    even = sheet[full].mean(0)
    past = smooth(off, 48, 90)[..., None]
    sheet[:] = np.where(full[..., None], sheet, sheet[by[0], by[1]] * (1 - past) + even * past)
    # relief on the new sheet: how many metres a texel is, by the triangles
    tri, tt = wear.tris(F), wear.tris(FT)
    G, B = laid(new[tt].reshape(-1, 2), np.arange(len(tt) * 3).reshape(-1, 3), px, px, 2.0)
    g_ = np.where(G >= 0, G, 0)
    area = np.linalg.norm(np.cross(R[tri[:, 1]] - R[tri[:, 0]], R[tri[:, 2]] - R[tri[:, 0]]), axis=1)
    d1, d2 = new[tt[:, 1]] - new[tt[:, 0]], new[tt[:, 2]] - new[tt[:, 0]]
    step = np.sqrt(area / np.maximum(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]), 1e-12)) / px
    step = np.clip(step, 1e-5, 0.01)[g_]
    # his arms and hands, on the finished sheet: the photograph has little of them
    here = G >= 0
    spot_ = lambda A: (A[tri[G[here]]] * B[here][..., None]).sum(1)      # noqa: E731
    J = {str(n_): (np.linalg.inv(np.vstack([M_[:3], [0, 0, 0, 1]])) @ np.append(j_, 1))[:3] / less for n_, j_, M_ in zip(b['jnames'], b['J'], b['JM'])}
    more, tint, spotted, dull = limbs(spot_(R), unit(spot_(wear.normals(R, tri))), spot_(W), names, J, here)
    more, tint, spotted = more * (0.12 + 0.18 * grown_ * person.sex(who) + (0.88 - 0.18 * grown_ * person.sex(who)) * aged), 1 + (tint - 1) * (0.30 + 0.70 * aged), spotted * aged
    hs[here] += more
    sheet[here] = sheet[here] * tint * (1 - 0.42 * spotted[:, None]) + BROWN * 0.42 * spotted[:, None]
    ss[here] -= dull
    more, tint, dull = trodden(spot_(R), unit(spot_(wear.normals(R, tri))), spot_(W), names, J, here)
    more, tint = more * (0.35 + 0.65 * aged), 1 + (tint - 1) * (0.55 + 0.45 * aged)
    hs[here] += more
    sheet[here] = sheet[here] * tint
    ss[here] -= dull
    theirs = own_of(str(s.get('who', '')))
    if callable(getattr(theirs, 'skin', None)):               # marks of their own (shape.py's first lines)
        more, tint, laid_, much, dull = theirs.skin(spot_(R), unit(spot_(wear.normals(R, tri))), spot_(W), names, J, here)
        hs[here] += more
        sheet[here] = sheet[here] * tint * (1 - much[:, None]) + laid_ * much[:, None]
        ss[here] = np.clip(ss[here] - dull, 0, 1)
    if not his:
        evened_(sheet, G, B, R, F, FT, new, tri, W, names)
    gy, gx = np.gradient(hs)
    lean = np.stack([-gx / step, -gy / step], -1).clip(-0.8, 0.8)
    lean[G < 0] = 0
    if not his:                                               # what the clothes cover is one even tone on the sheet, which anybody can open: nothing of a body under its clothes is sent
        much = np.zeros((px, px))
        much[here] = np.clip(spot_(hide[:, None])[:, 0], 0, 1)
        near_ = np.zeros((px, px), bool)
        near_[here] = (much[here] < 0.02) & (spot_(W)[:, [names.index(q) for q in ('neck', 'chest', 'upperarm.L', 'upperarm.R')]].sum(1) > 0.5)
        tone = np.median(sheet[near_ if near_.sum() > 500 else here & (much < 0.02)], 0)
        sheet = sheet * (1 - much[..., None]) + tone * much[..., None]
        ss, lean = ss * (1 - much) + 0.35 * much, lean * (1 - much[..., None])
        out_ = ~here                                          # and what goes on past its edges
        _, by = nd.distance_transform_edt(out_, return_indices=True)
        past = np.maximum(smooth(nd.distance_transform_edt(out_), 48, 90), much[by[0], by[1]])[..., None]
        sheet = np.where(out_[..., None], sheet[by[0], by[1]] * (1 - past) + tone * past, sheet)
        print('COVERED', round(float((much[here] > 0.5).mean()), 3), 'of the skin that is sent is one tone')
        if who.get('years', 30) < 18:                         # of a child this has to be so, or nothing is written
            deep = np.zeros((px, px), bool)
            deep[here] = (spot_(W)[:, [names.index(q) for q in ('pelvis', 'spine', 'chest', 'thigh.L', 'thigh.R')]].sum(1) > 0.55) & (spot_(R)[:, 1] < R[:13380][W[:13380, names.index('neck')] > 0.5][:, 1].min() - 0.090)
            rough_ = float(np.ptp(sheet[deep], 0).max()) if deep.any() else 0.0
            print('CHILD: skin of the trunk on the sheet', int(deep.sum()), 'texels, which differ by', round(rough_, 4))
            if rough_ > 0.02:
                raise SystemExit('Error: skin under a child\'s clothes is on the sheet')
    # the eye: white with its vessels, a grey-blue ring of fibres with a dark rim, the hole
    ex, ey, half = EYE_AT
    r = (slice(int((ey - half) * px), int((ey + half) * px)), slice(int((ex - half) * px), int((ex + half) * px)))
    yy, xx = np.mgrid[r]
    q = np.stack([(xx + 0.5) / px - ex, (yy + 0.5) / px - ey], -1) / half
    d, a = np.hypot(q[..., 0], q[..., 1]), np.arctan2(q[..., 1], q[..., 0])
    iris = who.get('iris', 0.300)                              # of the round, whose edge is 105 degrees off the middle
    # both eyes are this one round, one of them its mirror: nearer the nose on it is inward for both
    if 'gaze' in who:
        toward = math.degrees(math.atan2(eye[0] * less, who['gaze'])) / 105
        q = q + [toward, 0]
    d_, a_ = np.hypot(q[..., 0], q[..., 1]), np.arctan2(q[..., 1], q[..., 0])
    white = rgb('#a8988c') * (1 - 0.20 * smooth(d, 0.45, 0.8)[..., None] * [0.2, 1.0, 1.0]) * (1 - 0.10 * smooth(np.sin(a * 13 + 3 * np.sin(d * 14)), 0.93, 1.0) * smooth(d, 0.36, 0.5))[..., None]
    fib = 0.5 + 0.5 * np.sin(a_ * 46 + 2 * np.sin(a_ * 7)) * smooth(d_, 0.07, 0.16)
    ir = rgb(who.get('eyes', '#5d7480')) * (0.62 + 0.55 * fib)[..., None] * (1 - who.get('ring', 0.70) * smooth(d_, iris * 0.80, iris * 0.98)[..., None]) + rgb('#9a7a4a') * (0.30 * np.exp(-((d_ - 0.13) / 0.035) ** 2))[..., None]
    eyes = np.where((d_ < iris)[..., None], ir, white)
    blend = smooth(d_, iris * 0.93, iris * 1.07)[..., None]
    eyes = np.where((np.abs(d_ - iris) < iris * 0.07)[..., None], ir * (1 - blend) + white * blend, eyes)
    eyes = eyes * (1 - 0.96 * smooth(d_, 0.115, 0.095)[..., None])
    # what the lids do to it: where they stand over the ball, seen from before him; the upper one's shade, and the wet line along the lower
    ray = wear.tree((R[:13380], F))
    th_, front = np.minimum(d, 1) * math.radians(105), wear.unit(np.array([0.0, -0.03, 1.0]))
    right_ = wear.unit(np.cross([0, 1.0, 0], front))
    up_ = np.cross(front, right_)
    ball_ = eye + (front * np.cos(th_)[..., None] + (right_ * np.cos(a)[..., None] - up_ * np.sin(a)[..., None]) * np.sin(th_)[..., None]) * m['r']
    seen = np.array([ray.ray_cast(wear.Vector(p_), wear.Vector(front), 0.04)[0] is None for p_ in ball_.reshape(-1, 3)]).reshape(d.shape) & (d < 0.75)
    mm = math.radians(105) * m['r'] * 1000 / (half * px)
    under_, over_ = np.zeros(d.shape), np.zeros(d.shape)
    for j_ in range(1, len(seen)):
        under_[j_] = np.where(seen[j_], under_[j_ - 1] + mm, 0)
        over_[-1 - j_] = np.where(seen[-1 - j_], over_[-j_] + mm, 0)
    print('EYE seen', int(seen.sum()), 'of', seen.size, 'open', round(float(under_.max()), 1), 'mm')
    under_, over_ = nd.gaussian_filter(under_, 1.2), nd.gaussian_filter(over_, 1.0)
    lid_ = 1 - 0.78 * np.exp(-under_ / 1.5) - who.get('lid', 0.12) * np.exp(-under_ / 4)
    bare_ = eyes                                              # of who reads the eyes go to and fro under the lids (near.js): there the lids' shade is the corners', not the sheet's
    eyes = eyes * lid_[..., None]
    rim = np.exp(-(over_ / 0.55) ** 2)[..., None]
    eyes = eyes * (1 - 0.65 * rim) + rgb('#9c5f50') * 0.65 * rim
    wet = np.exp(-((over_ - 0.75) / 0.28) ** 2) * smooth(under_, 1.0, 3.0) * (0.6 + 0.4 * smooth(np.sin(q[..., 0] * 40), -0.6, 0.6))
    eyes = eyes * (1 - 0.55 * wet[..., None]) + rgb('#e9ded6') * 0.55 * wet[..., None]
    book = who.get('reads')                                   # {"down": degrees the lines lie under where the head points, "aside": half a line}
    sheet[r], ss[r], lean[r] = bare_ if book else eyes, 0.93, 0
    saved(sheet, out + '/skin.png')
    saved(np.dstack([0.5 + 0.5 * lean, ss]), out + '/skin-n.png')

    # -- corners: one for each place on the sheet
    P2, Q2, U2 = wear.rounded(V, F, new, FT)
    T2 = np.concatenate([Q2[:, [0, 1, 2]], Q2[:, [0, 2, 3]]])
    N2 = wear.normals(P2, T2)
    old = np.unique(F)
    far, i = cKDTree(V[old]).query(P2, k=4)
    # where a hand lies on the face the nearest corners are of both, and bits of the chin went with the hand when the head came up: there it is asked who was nearest at rest
    face_, hand_ = [W[old][i][..., [names.index(q) for q in w]].sum(2).max(1) > 0.5 for w in (('head', 'neck'), ('forearm.L', 'forearm.R', 'hand.L', 'hand.R'))]
    both_ = face_ & hand_
    if both_.any():
        both_ = cKDTree(P2[both_]).query(P2)[0] < 0.030
        far[both_], i[both_] = cKDTree(R[old]).query(wear.rounded(R, F, new, FT)[0][both_], k=4)
        print('TOUCHING', int(both_.sum()), 'corners of face and hand')
    a = 1 / (far + 1e-4)
    a /= a.sum(1, keepdims=True)
    W2, S2 = (W[old][i] * a[..., None]).sum(1), (s['sb'][old][i] * a).sum(1)
    drawn_ = np.unique(Q2)                                    # only corners a triangle has: one that has none faces nowhere, and where one was the nearest a shin had a blue wedge that faced the sky
    near = cKDTree(P2[drawn_])
    main_ = lambda *q: W2[Q2][..., [names.index(i) for i in q]].sum((1, 2)) / 4      # noqa: E731
    head_, hands_, feet_ = main_('head') > 0.5, main_('hand.L', 'hand.R', 'forearm.L', 'forearm.R') > 0.5, main_('foot.L', 'foot.R') > 0.5
    parts = []
    legs_ = ~(head_ | hands_ | feet_) & (main_('shin.L', 'shin.R', 'thigh.L', 'thigh.R') > 0.5) & (not his)      # bare to the knee they want triangles of their own, or light breaks along the few long ones
    for on_, many in ((head_, 5400), (hands_, 4700), (feet_, 2500), (legs_, int(0.9 * legs_.sum())), (~(head_ | hands_ | feet_ | legs_), 1500)):
        if not on_.any():
            continue
        fv = np.unique(Q2[on_])
        shared = np.zeros(len(P2), bool)                      # where it meets the next part its corners are kept, the same for both: no gap, and no flap laid over another
        shared[np.intersect1d(fv, np.unique(Q2[~on_]))] = True
        to = np.zeros(len(P2), int)
        to[fv] = np.arange(len(fv))
        p, t, u_, n_ = wear.thin(P2[fv], to[Q2[on_]], U2[on_], many, shared[fv])
        if his:
            i = drawn_[near.query(p)[1]]
        else:                                                 # a lid is thin: of what lies there its lining may be nearer than its outside, and has its light from the other side
            off_, i = near.query(p, k=8)
            i = drawn_[i[np.arange(len(p)), (off_ + 0.003 * (1 - (N2[drawn_[i]] * n_[:, None]).sum(2))).argmin(1)]]
        if (np.linalg.norm(N2[i], axis=1) < 0.5).any():
            raise SystemExit('Error: skin that faces nowhere')
        parts.append(wear.Piece(p, t, u_, N2[i], W2[i], 0, np.clip(S2[i], 0 if his else DIM, 1)))
    skin_ = wear.joined(parts)
    M = np.vstack([b['JM'][list(b['jnames']).index('head')][:3], [0, 0, 0, 1]]) @ back      # M goes on from the grown head's size
    own = np.tile(np.eye(len(names))[names.index('head')], (1, 1))
    skull = wear.tree((V[:13380], F))
    pieces = [skin_]
    for sg in (1, -1):
        c = np.array([sg * eye[0], eye[1], eye[2]])
        rows, sides = (25, 48) if book else (11, 20)
        th = np.radians(np.linspace(0, 105, rows))
        ph = np.linspace(0, 2 * math.pi, sides + 1)
        look = wear.unit(np.array([0.0, -0.03, 1.0]))
        right = wear.unit(np.cross([0, 1.0, 0], look))
        up = np.cross(look, right)
        D = np.stack([look * math.cos(t) + (right * math.cos(p) - up * math.sin(p)) * math.sin(t) for t in th for p in ph])
        rr = m['r'] * 0.985 + 0.0007 * np.exp(-(np.repeat(th, sides + 1) / math.radians(28)) ** 4)
        q = c + D * rr[:, None]
        uv_ = np.stack([[ex + half * t / th[-1] * math.cos(p) * sg, ey + half * t / th[-1] * math.sin(p)] for t in th for p in ph])
        I = np.arange(rows * (sides + 1)).reshape(rows, -1)   # noqa: E741
        A, B_, C_, D_ = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
        T = np.concatenate([np.stack([A, B_, C_], 1), np.stack([A, C_, D_], 1)])
        area_ = np.linalg.norm(np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]), axis=1)
        T = T[area_ > 1e-10]
        f = np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]])
        over = (f * D[T].sum(1)).sum(1) < 0
        T[over] = T[over][:, ::-1]
        q, D = np.c_[q, np.ones(len(q))] @ M[:3].T, D @ M[:3, :3].T / less
        o = wear.sky(skull, q, D, 48, 0.06, 0.0004)
        light = np.clip(0.30 + 0.9 * o, 0, 1)
        if book:
            light = light * nd.map_coordinates(lid_, [(uv_[:, 1] * px - r[0].start - 0.5), (uv_[:, 0] * px - r[1].start - 0.5)], order=1, mode='nearest')
        pieces.append(wear.Piece(q, T, uv_, D, np.tile(own, (len(q), 1)), 6, light))
    whole = wear.joined(pieces)
    hair_ = locks(R, V, N, F, M, m) if his else hairs.guides(R, F, M, m, who)
    hair_['who'] = np.full(len(hair_['root']), names.index('head'))
    J_ = dict(zip([str(j) for j in b['jnames']], b['J']))
    arms_ = 1.0 if his else style.get('arms', person.sex(who) * 0.8 + 0.15) * grown_
    for more_ in [lashes(R, data, F, M, m, names)] + ([armed(R, V, N, F, W, names, J, J_, arms_)] if arms_ > 0.05 else []):
        hair_ = {q_: np.concatenate([hair_[q_], more_[q_]]) for q_ in hair_}
    print('GUIDES', np.bincount(hair_['sort'].astype(int)).tolist())
    extra = {} if his else dict(table=json.dumps(dict(grown=hairs.table(who), dye=hairs.dyes(who))))
    if book:
        mids = [(M[:3] @ [sg * eye[0], eye[1], eye[2], 1]).round(5).tolist() for sg in (1, -1)]
        extra['eyes'] = json.dumps(dict(mid=mids, frame=[(M[:3, :3] @ v / less).round(5).tolist() for v in (right, up, look)], at=[ex, ey, half], **book))
    np.savez_compressed(out + '/dressed.npz', names=names, **extra, **{'skin.' + q: getattr(whole, q) for q in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')}, **{'hair.' + q: v for q, v in hair_.items()})
    print('SKIN', len(whole.V), 'corners', len(whole.T), 'triangles; locks', len(hair_['root']))


def beard(x, y, z, m):
    """Where his beard grows, 0 to 1."""
    ear, mouth, nose, chin = m['ear'], m['mouth'], m['nose'], m['chin']
    ax = np.abs(x)
    t = np.clip((z - ear[2] - 0.012) / (mouth[2] - 0.020 - ear[2] - 0.012), 0, 1)
    top = (ear[1] + 0.004) * (1 - t) ** 1.6 + (mouth[1] + 0.006) * (1 - (1 - t) ** 1.6)      # the cheek's line, hollow
    grown = smooth(y, top + 0.012, top - 0.007) * smooth(z, ear[2] + 0.010, ear[2] + 0.019) * smooth(y, chin[1] - 0.040, chin[1] - 0.022)
    lip = smooth(np.abs(y - mouth[1] - 0.0105 + 0.25 * np.maximum(0, ax - 0.014)), 0.0085, 0.0060) * smooth(ax, 0.036, 0.029) * smooth(z, mouth[2] - 0.035, mouth[2] - 0.022)
    open_ = smooth(np.hypot(ax / 0.0290, (y - mouth[1] + 0.001) / 0.0082), 1.65, 0.95) * smooth(z, mouth[2] - 0.03, mouth[2] - 0.02)
    under = smooth(np.hypot((ax - 0.0165) / 0.0085, (y - mouth[1] + 0.0125) / 0.0055), 1.0, 0.7) * 0.6      # and hardly any beside the tuft under the lip
    return np.clip(np.maximum(grown, lip) * (1 - open_) * (1 - under), 0, 1)


def fringe(x, y, z, m):
    """And his hair: from ear to ear round the back."""
    ear, eye = m['ear'], m['eye']
    ax = np.abs(x)
    top = eye[1] + 0.034 + 0.010 * smooth(z, ear[2] - 0.03, ear[2] - 0.09)
    k = smooth(y, top + 0.018, top - 0.012) * smooth(z, ear[2] + 0.030, ear[2] + 0.016) * smooth(y, ear[1] - 0.062, ear[1] - 0.045)
    k = k * np.where(z > ear[2] + 0.002, smooth(y, ear[1] - 0.012, ear[1] + 0.002), 1)
    pinna = (((ax - ear[0]) / 0.013) ** 2 < 1) & (((y - ear[1]) / 0.038) ** 2 + ((z - ear[2]) / 0.026) ** 2 < 1)
    return k * ~pinna


def locks(R, V, N, F, M, m):
    """Each lock by three points, how wide it is, which way its flat lies, and what sort it is: 0 beard, 1 moustache, 2 fringe, 3 brow."""
    q = np.random.default_rng(77)
    T = wear.tris(F)
    T = T[(R[T][..., 1] > m['chin'][1] - 0.06).all(1)]
    A = np.linalg.norm(np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]), axis=1) / 2
    pick = q.choice(len(T), 90000, p=A / A.sum())
    a, b = q.random((2, len(pick)))
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    w = np.stack([1 - a - b, a, b], 1)
    NR = wear.normals(R[:13380], wear.tris(F))
    P, D = (R[T[pick]] * w[..., None]).sum(1), unit((NR[T[pick]] * w[..., None]).sum(1))
    x, y, z = P.T
    sg = np.sign(x)
    mouth, nose, chin, eye, ear = m['mouth'], m['nose'], m['chin'], m['eye'], m['ear']
    is_lip = (y > mouth[1] + 0.002) & (np.abs(x) < 0.036) & (z > mouth[2] - 0.035)
    t = np.clip((np.abs(x) - 0.012) / 0.036, 0, 1)
    arch = eye[1] + 0.0205 + 0.0055 * np.sin(2.3 * t) - 0.0075 * t ** 3
    brow = np.exp(-((y - arch) / 0.0034) ** 2) * (np.abs(x) > 0.010) * (np.abs(x) < 0.049) * (z > eye[2] - 0.02)
    dens = [beard(x, y, z, m) * ~is_lip, beard(x, y, z, m) * is_lip, fringe(x, y, z, m), brow]
    many = [620, 170, 400, 130]
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up')}
    for sort, (d, n) in enumerate(zip(dens, many)):
        i = np.flatnonzero(d > q.random(len(d)) * 1.0 + 0.02)
        # evenly: of what fell there, those that keep furthest from each other
        chosen = [i[0]]
        far = np.linalg.norm(P[i] - P[i[0]], axis=1)
        for _ in range(min(n, len(i)) - 1):
            j = far.argmax()
            chosen.append(i[j])
            far = np.minimum(far, np.linalg.norm(P[i] - P[i[j]], axis=1))
        c = np.array(chosen)
        p, u, s_ = P[c], D[c], sg[c]
        k = len(c)
        r = lambda lo, hi: q.uniform(lo, hi, k)[:, None]      # noqa: E731
        o = np.ones(k)
        if sort == 0:
            way = np.stack([0.25 * p[:, 0] / 0.05, -1.0 * o, 0.30 * smooth(p[:, 2], ear[2], mouth[2])], 1)
            tall = 0.020 + 0.022 * smooth(p[:, 1], mouth[1] + 0.01, chin[1] + 0.005) * smooth(np.abs(p[:, 0]), 0.055, 0.015)
            long, lift, wide, curl = tall[:, None] * r(0.8, 1.25), r(0.15, 0.40), r(0.0075, 0.0110), r(-0.6, 0.6)
        elif sort == 1:
            way = np.stack([s_ * (0.35 + 0.9 * smooth(np.abs(p[:, 0]), 0, 0.02)), -1.0 * o, 0.25 * o], 1)
            long, lift, wide, curl = r(0.012, 0.019), r(0.22, 0.42), r(0.0050, 0.0075), r(-0.4, 0.4)
        elif sort == 2:
            way = np.stack([0 * o, -1.0 * o, -0.75 * smooth(p[:, 2], ear[2] - 0.07, ear[2])], 1)
            long, lift, wide, curl = r(0.024, 0.040), r(0.12, 0.40), r(0.0095, 0.0140), r(-0.6, 0.6)
        else:
            tt = np.clip((np.abs(p[:, 0]) - 0.012) / 0.036, 0, 1)
            way = np.stack([s_ * (0.55 + 0.6 * tt), 0.75 - 1.15 * tt, 0.2 * o], 1)
            long, lift, wide, curl = r(0.0085, 0.0165), r(0.20, 0.75), r(0.0022, 0.0034), r(-0.8, 0.8)      # an old man's, wiry
        thick = 0.45 + 0.55 * smooth(d[c], 0.15, 0.85)[:, None]      # short and thin where it begins
        long, wide = long * thick, wide * (0.5 + 0.5 * thick)
        way = way + 0.20 * q.standard_normal((k, 3))
        way = unit(way - u * np.minimum((way * u).sum(1, keepdims=True), 0))      # along the skin, or straight off it where that looks down, under the chin
        across = unit(np.cross(u, way) + [1e-3, 0, 0])
        lifted = unit(way + u * lift)
        root = p - u * 0.0012
        mid = root + lifted * long * 0.5 + u * long * 0.10 + across * curl * long * 0.25
        tip = root + unit(way + u * lift * 0.55 + np.array([0, -0.35, 0]) * (sort != 3)) * long + across * curl * long * 0.10
        for name, v in (('root', root), ('mid', mid), ('tip', tip)):
            out[name].append(np.c_[v, o] @ M[:3].T)
        twist = r(-0.6, 0.6)
        out['side'].append(unit(across + u * twist) @ M[:3, :3].T)
        out['up'].append(u @ M[:3, :3].T)
        out['wide'].append(wide[:, 0])
        out['sort'].append(np.full(k, sort))
    return {k: np.concatenate(v) for k, v in out.items()}


def lashes(R, data, F, M, m, names):
    """One guide for each little group of lashes, from the lids' own edge as MakeHuman's lash strips have it."""
    q = np.random.default_rng(78)
    group, sets, corners = '', {}, 0
    for line in open(data + '/data/3dobjs/base.obj'):
        if line.startswith('g '):
            group = line.split()[1]
        elif line.startswith('f ') and 'eyelashes' in group:
            sets.setdefault(group, set()).update(int(t.split('/')[0]) - 1 for t in line.split()[1:])
        corners += line.startswith('v ')
    skin_ = cKDTree(R[np.unique(F)])
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up', 'who')}
    for ids in sets.values():
        i = np.array(sorted(ids))
        for upper in (True, False):
            on = i[(R[i, 1] > R[i, 1].mean()) == upper]
            far = skin_.query(R[on])[0]
            root, tip = on[far <= np.median(far)], on[far > np.median(far)]
            if len(root) < 3 or len(tip) < 3:
                continue
            a, b = [R[k[np.argsort(R[k, 0])]] for k in (root, tip)]
            n = 26 if upper else 13
            t = (np.arange(n) + q.uniform(-0.35, 0.35, n)).clip(0, n - 1) / (n - 1)
            pick = lambda A: np.stack([np.interp(t, np.linspace(0, 1, len(A)), A[:, c]) for c in range(3)], 1)      # noqa: E731
            p, e = pick(a), pick(b)
            way = unit(e - p + 0.0014 * q.standard_normal((n, 3)) + [0, -0.0015 if upper else 0, 0.0015])
            long = (q.uniform(0.0040, 0.0060, n) if upper else q.uniform(0.0022, 0.0034, n))[:, None]
            lift = np.array([0, 1.0 if upper else -1.0, 0])
            mid = p + way * long * 0.55 - lift * long * 0.08
            end = p + unit(way + (0.22 if upper else 0.05) * lift) * long
            for name, v in (('root', p), ('mid', mid), ('tip', end)):
                out[name].append(np.c_[v, np.ones(n)] @ M[:3].T)
            across = unit(np.cross(way, [0, 0, 1.0]) + [1e-3, 0, 0])
            out['side'].append(across @ M[:3, :3].T)
            out['up'].append(unit(np.array([[0, 0.2, 1.0]]).repeat(n, 0)) @ M[:3, :3].T)
            out['wide'].append(np.full(n, 0.0006))
            out['sort'].append(np.full(n, 4))
            out['who'].append(np.full(n, names.index('head')))
    return {k: np.concatenate(v) for k, v in out.items()}


def armed(R, V, N, F, W, names, J, J_, much=1.0):
    """The hair of his forearms, to the wrist and thinly over the back of the hand, lying toward the little finger. Rooted where he stands now, each going with the bone it is most on."""
    q = np.random.default_rng(79)
    T = wear.tris(F)
    NR = wear.normals(R[:13380], T)
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up', 'who')}
    for s, n in (('L', int(170 * much)), ('R', int(560 * much))):
        i = [names.index(k + s) for k in ('upperarm.', 'forearm.', 'hand.')]
        mine = T[(W[T][..., i[1:]].sum(-1) > 0.6).all(1)]
        A = np.linalg.norm(np.cross(R[mine[:, 1]] - R[mine[:, 0]], R[mine[:, 2]] - R[mine[:, 0]]), axis=1)
        t = mine[q.choice(len(mine), 9000, p=A / A.sum())]
        w = q.dirichlet([1, 1, 1], len(t))
        at = lambda M_: (M_[t] * w[..., None]).sum(1)      # noqa: E731
        p, u, bone = at(R), unit(at(NR)), at(W)[:, i]
        wrist, E, K = J['wrist.' + s], J['lowerarm01.' + s], [J[f'finger{k}-1.{s}'] for k in (2, 3, 5)]
        ahead = unit(K[1] - wrist)
        back = unit(np.cross(K[0] - K[2], ahead))
        back = back * -np.sign(back @ (J['finger3-3.' + s] - K[1]))
        v = (p - wrist) @ ahead
        long = np.linalg.norm(K[1] - wrist)
        dense = np.where(v > 0, 0.30 * smooth(v, long * 0.95, long * 0.5) * smooth(u @ back, 0.35, 0.8), 0.30 + 0.70 * smooth(u @ back, -0.6, 0.5))
        dense = dense * smooth(np.linalg.norm(p - E, axis=1), 0.02, 0.07)
        c = np.flatnonzero(dense > q.random(len(dense)))[:n]
        k = len(c)
        P, U = at(V)[c], unit(at(N))[c]
        fore, hand_ = unit(J_['wrist.' + s] - J_['lowerarm01.' + s]), unit(J_[f'finger3-1.{s}'] - J_['wrist.' + s])
        little = unit(J_[f'finger5-1.{s}'] - J_[f'finger2-1.{s}'])
        way = np.where((v[c] > 0)[:, None], hand_, fore) + little * q.uniform(0.35, 0.95, k)[:, None] + 0.25 * q.standard_normal((k, 3))
        way = unit(way - U * (way * U).sum(1, keepdims=True))
        tall = (q.uniform(0.008, 0.017, k) * np.where(v[c] > 0, 0.65, 1))[:, None]
        across = unit(np.cross(U, way))
        root = P - U * 0.0003
        bend = q.uniform(-0.35, 0.35, k)[:, None]
        out['root'].append(root)
        out['mid'].append(root + unit(way + 0.42 * U) * tall * 0.5 + across * bend * tall * 0.3)
        out['tip'].append(root + unit(way + 0.16 * U) * tall)
        out['side'].append(across)
        out['up'].append(U)
        out['wide'].append(np.full(k, 0.0040))
        out['sort'].append(np.full(k, 5))
        out['who'].append(np.array(i)[bone[c].argmax(1)])
    return {k: np.concatenate(v) for k, v in out.items()}
