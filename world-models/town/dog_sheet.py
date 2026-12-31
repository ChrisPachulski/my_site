"""The colours of a dog's approved pictures, laid on its cleaned skin: each picture's camera found from marked spots, the skin's own painting drawn to the picture by flow, the broad light divided out.
blender -b --factory-startup --python dog_sheet.py -- --mesh SKIN.npz --sheets SHEETS.json --pictures DIR --out PAINT.npz [--look DIR]
SHEETS: litres, wide (the width the spots were read at), strap (its colour), strap_wide (mm to either side that are not believed), spots (more places on the skin, in the sculpt's frame), blot ([middle, radius mm] of what no picture is believed about), views: picture, box, turn and lift (degrees, a first guess: 0 is from ahead, 90 from the dog's left), marks {name: [x, y]}. PAINT.npz: paint (as light), sure (0 to 1), a corner of SKIN.
"""
###############  what is asked  ###############
import argparse
import json
import math
import os
import sys

import bpy                                                                              # noqa: F401
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groom as g                                                                       # noqa: E402

AWAY = 1800.0                                                                           # mm from the camera to the dog
LUMA = np.array([0.30, 0.59, 0.11])


###############  pictures  ###############
def opened(path: str) -> np.ndarray:
    return oiio.ImageBuf(path).get_pixels(oiio.FLOAT)[..., :3].astype(np.float64)


def blurred(A: np.ndarray, s: float) -> np.ndarray:
    """A picture (or a stack of them) under a round soft window."""
    r = max(1, int(3 * s))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    out = A.astype(np.float64)
    for ax in (0, 1):
        P = np.pad(out, [(r, r) if i == ax else (0, 0) for i in range(A.ndim)], mode='edge')
        out = sum(w * np.take(P, np.arange(A.shape[ax]) + i, axis=ax) for i, w in enumerate(k))
    return out


def picked(A: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A at places between its pixels."""
    h, w = A.shape[:2]
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = y.astype(int), x.astype(int)
    a, b = y - i, x - j
    if A.ndim == 3:
        a, b = a[..., None], b[..., None]
    return (A[i, j] * (1 - b) + A[i, j + 1] * b) * (1 - a) + (A[i + 1, j] * (1 - b) + A[i + 1, j + 1] * b) * a


def halved(A: np.ndarray) -> np.ndarray:
    h, w = A.shape[0] // 2 * 2, A.shape[1] // 2 * 2
    B = A[:h, :w]
    return (B[::2, ::2] + B[1::2, ::2] + B[::2, 1::2] + B[1::2, 1::2]) / 4


###############  a camera from marked spots  ###############
def turned(a: float, b: float, c: float) -> np.ndarray:
    """Rows: the picture's right, its down, and the way to the camera, for a camera turned a and lifted b round the dog and rolled c."""
    to = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
    right = np.array([-math.sin(a), math.cos(a), 0])
    down = np.cross(right, to) * np.sign(np.cross(right, to)[2]) * -1
    return np.stack([right * math.cos(c) + down * math.sin(c), down * math.cos(c) - right * math.sin(c), to])


def seen(cam: np.ndarray, P: np.ndarray, mid: np.ndarray) -> tuple:
    """Where in the picture points are, and how near."""
    q = (P - mid) @ turned(*cam[:3]).T
    k = math.exp(cam[3]) / (1 - q[:, 2] / AWAY)
    return q[:, 0] * k + cam[4], q[:, 1] * k + cam[5], q[:, 2]


def found(P: np.ndarray, at: np.ndarray, turn: float, lift: float) -> tuple:
    """The camera that puts the spots P where they were marked, and how far off it leaves them, pixels."""
    mid = P.mean(axis=0)
    cam = np.array([math.radians(turn), math.radians(lift), 0.0, math.log(np.ptp(at, axis=0).max() / np.ptp(P, axis=0).max()), *at.mean(axis=0)])
    off = lambda c: np.concatenate([np.stack(seen(c, P, mid)[:2], axis=1).ravel() - at.ravel(), 600 * (c[:3] - [math.radians(turn), math.radians(lift), 0])])      # noqa: E731
    damp = 1.0
    for _ in range(200):
        r = off(cam)
        h = np.array([1e-4, 1e-4, 1e-4, 1e-4, 0.01, 0.01])
        J = np.stack([(off(cam + h * e) - r) / h[i] for i, e in enumerate(np.eye(6))], axis=1)
        A = J.T @ J
        new = cam - np.linalg.solve(A + damp * np.diag(np.diag(A)), J.T @ r)
        cam, damp = (new, damp * 0.5) if (off(new) ** 2).sum() < (r ** 2).sum() else (cam, damp * 3)
    r = off(cam)[:-3].reshape(-1, 2)
    return cam, mid, np.linalg.norm(r, axis=1)


###############  the skin as that camera sees it  ###############
def splatted(x: np.ndarray, y: np.ndarray, near: np.ndarray, shape: tuple) -> np.ndarray:
    """Which corner is foremost at each pixel, or -1."""
    I = np.full(shape, -1)
    order = np.argsort(near)
    for r in (1, 0):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                i, j = np.round(y[order]).astype(int) + dy, np.round(x[order]).astype(int) + dx
                ok = (i >= 0) & (j >= 0) & (i < shape[0]) & (j < shape[1])
                J = np.full(shape, -1)
                J[i[ok], j[ok]] = order[ok]
                better = (J >= 0) & ((I < 0) | (near[J] > near[I] + (0.0 if r else -0.4)))
                I[better] = J[better]
    return I


def flowed(A: np.ndarray, B: np.ndarray, on: np.ndarray, first: np.ndarray, levels: int, wide: float) -> np.ndarray:
    """For each pixel of A how far on B has the same: x, y. A and B are stacks of features; coarse to fine, by least squares under a soft window."""
    stack = [(A, B, on)]
    for _ in range(levels - 1):
        stack.append(tuple(halved(v) for v in stack[-1]))
    F = first
    for _ in range(levels - 1):
        F = halved(F) / 2
    for n, (a, b, m) in enumerate(reversed(stack)):
        if n:
            up = np.kron(F, np.ones((2, 2, 1))) * 2
            F = np.pad(up, ((0, max(0, a.shape[0] - up.shape[0])), (0, max(0, a.shape[1] - up.shape[1])), (0, 0)), mode='edge')[:a.shape[0], :a.shape[1]]
        Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype(float)
        a, b = blurred(a, 0.8), blurred(b, 0.8)
        for _ in range(10):
            c = picked(b, X + F[..., 0], Y + F[..., 1])
            gy, gx = np.gradient(c, axis=(0, 1))
            e = a - c
            w = m[..., None] / (0.02 + np.abs(e))                                       # what fits badly counts less
            s = [blurred((w * v).sum(axis=-1), wide) for v in (gx * gx, gx * gy, gy * gy, gx * e, gy * e)]
            k = 0.02 * float(np.mean(s[0] + s[2])) + 1e-6
            det = (s[0] + k) * (s[2] + k) - s[1] ** 2
            dF = np.stack([(s[3] * (s[2] + k) - s[4] * s[1]) / det, (s[4] * (s[0] + k) - s[3] * s[1]) / det], axis=-1)
            F = F + np.clip(dF, -1.5, 1.5)
            F = blurred(F * (m[..., None] + 1e-3), wide * 0.6) / blurred(m[..., None] + 1e-3, wide * 0.6)
    return F


###############  its light divided out  ###############
def unlit(C: np.ndarray, N: np.ndarray, w: np.ndarray, share: float) -> np.ndarray:
    """Colours without what of their brightness goes with the way the skin faces."""
    x, y, z = N.T
    A = np.stack([np.ones(len(N)), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], axis=1)
    lum = np.log(np.maximum(C @ LUMA, 0.004))
    keep = w.copy()
    for _ in range(4):
        k = np.linalg.solve((A * keep[:, None]).T @ A + np.diag([0] + [0.02 * keep.sum()] * 8), (A * keep[:, None]).T @ lum)
        keep = w / (1 + (np.abs(lum - A @ k) / 0.25) ** 2)
    fit = A[:, 1:] @ k[1:]
    fit = fit - (fit * w).sum() / w.sum()
    return C * np.exp(-share * np.clip(fit, -0.6, 0.5))[:, None]


###############  one dog  ###############
def main(args: argparse.Namespace) -> None:
    raw = g.read(args.mesh)
    asked_ = json.load(open(args.sheets))
    marks = json.loads(str(raw['marks']))
    s, M, _ = g.framed(raw, marks, asked_['litres'])
    M.update({k: (np.array(v, dtype=float) @ s['R'].T - s['base']) * s['size'] for k, v in asked_.get('spots', {}).items()})
    V, N = s['V'], g.one(g.smoothed(s['T'], s['N'], 6))
    broad = g.one(g.smoothed(s['T'], s['N'], 60))
    guide = raw['guide']
    strap = (raw['ring'] @ s['R'].T - s['base']) * s['size']
    way = np.linalg.svd(strap - strap.mean(axis=0), full_matrices=False)[2][2]
    way = way * np.sign(way @ (M['nose'] - M['withers']))
    by_strap = g.along(V, np.concatenate([strap, strap[:1]]))[0]
    band = g.linear(asked_['strap'])
    band = band / band.sum()
    total, sure = np.zeros((len(V), 3)), np.zeros(len(V))
    done, cams = None, {}
    for n, v in enumerate(asked_['views']):
        I = opened(os.path.join(args.pictures, v['picture']))
        k = I.shape[1] / asked_['wide']
        x0, y0, x1, y1 = (int(b * k) for b in v['box'])
        I = I[y0:y1, x0:x1]
        names = list(v['marks'])
        at = np.array([v['marks'][m] for m in names], dtype=float) * k - [x0, y0]
        cam, mid, off = found(np.array([M[m] for m in names]), at, v['turn'], v['lift'])
        px, py, near = seen(cam, V, mid)
        half = 2.0
        shape = (I.shape[0] // 2, I.shape[1] // 2)
        front = splatted(px / half, py / half, near, shape)
        on = front >= 0
        mine = np.zeros((*shape, 3))
        mine[on] = guide[front[on]]
        small = halved(I)[:shape[0], :shape[1]]
        lo, hi = small.min(axis=-1), small.max(axis=-1)
        ground = float(np.median(hi[:max(4, len(hi) // 40)]))
        theirs = blurred(((hi - lo > 0.10) | (hi < 0.60 * ground)).astype(float), 1.0)            # the ground is a light grey
        def features(C: np.ndarray, m: np.ndarray) -> np.ndarray:
            L = C @ LUMA
            flat = blurred(L * m, 14) / np.maximum(blurred(m, 14), 0.05)
            return np.stack([1.2 * m, 2.2 * (L - flat) * m, 1.0 * L * m, 1.5 * (C[..., 0] - C[..., 2]) * m], axis=-1)
        a, b = features(mine, on.astype(float)), features(small, theirs)
        room = blurred(on.astype(float), 8) > 0.02
        Yg, Xg = np.mgrid[:shape[0], :shape[1]].astype(float)
        here = np.stack(seen(cam, np.array([M[m] for m in names]), mid)[:2], axis=1)
        pull = np.exp(-((Xg[..., None] - here[:, 0] / half) ** 2 + (Yg[..., None] - here[:, 1] / half) ** 2) / (2 * 45.0 ** 2)) + 1e-9
        first = (pull @ ((at - here) / half)) / pull.sum(axis=-1)[..., None]             # begun from the marked spots
        F = flowed(a, b, room.astype(float), first, 4, 7.0)
        J = np.stack(np.gradient(blurred(F, 2.0), axis=(0, 1)))
        grown = (1 + J[1, ..., 0]) * (1 + J[0, ..., 1]) - J[1, ..., 1] * J[0, ..., 0]
        bent = g.ease(0.25, 0.55, grown) * g.ease(3.2, 2.0, grown)                       # where the picture would be drawn out or squeezed it is not believed
        d = picked(F, px / half, py / half)
        X, Y = px + d[:, 0] * half, py + d[:, 1] * half
        C = g.linear_(np.clip(picked(blurred(I, 0.7), X, Y), 0, 1))
        inside = picked(blurred(theirs, 2.0), X / half, Y / half)
        i, j = np.round(py / half).astype(int).clip(0, shape[0] - 1), np.round(px / half).astype(int).clip(0, shape[1] - 1)
        ahead = np.where(front[i, j] >= 0, near[front[i, j]], 1e9)
        to = g.one(turned(*cam[:3])[2] * AWAY + mid - V)
        face = g.dot(N, to)
        hue = C / np.maximum(C.sum(axis=1, keepdims=True), 1e-3)
        w = (near > ahead - 2.5) * g.ease(0.12, 0.75, face) * g.ease(0.90, 0.995, inside) * v.get('worth', 1.0)
        strapped = (np.linalg.norm(hue - band, axis=1) < 0.13) & (C.max(axis=1) > 0.03) & (by_strap < 34)      # not the strap, which is blue
        w = w * picked(bent, px / half, py / half)
        for p, r in asked_.get('blot', []):
            w = w * g.ease(0.7 * r, r, np.linalg.norm(V - (np.array(p) @ s['R'].T - s['base']) * s['size'], axis=1))
        if 'part' in v:
            line = (V - strap.mean(axis=0)) @ way
            w = w * (g.ease(-2, 6, line) if v['part'] == 'head' else g.ease(2, -6, line))
        w = w * (g.smoothed(s['T'], strapped.astype(float)[:, None], 10, 0.6)[:, 0] < 0.03) * (by_strap > asked_.get('strap_wide', 5))  # nor what the strap's edge has tinged
        w = w * np.clip(g.smoothed(s['T'], (w > 0.02).astype(float)[:, None], 14, 0.6)[:, 0] * 2 - 0.95, 0, 1)                          # fading out before its own edge
        w = w * (px > 2) * (py > 2) * (px < I.shape[1] - 3) * (py < I.shape[0] - 3)
        C = unlit(C, broad, w, v.get('light', 0.5))
        gain = np.ones(3)
        if done is not None:
            both = (sure > 0.15) & (w > 0.15)
            if both.sum() > 500:
                gain = np.median(total[both] / sure[both][:, None], axis=0) / np.median(C[both], axis=0)
        C = C * gain
        sharp = w ** 3
        total += C * sharp[:, None]
        sure += sharp
        done = True
        R = turned(*cam[:3])
        aim = mid + R[0] * (I.shape[1] / 2 - cam[4]) / math.exp(cam[3]) + R[1] * (I.shape[0] / 2 - cam[5]) / math.exp(cam[3])
        cams[v.get('name', str(n))] = [*np.degrees(cam[:3]).tolist(), *aim.tolist(), I.shape[1] / math.exp(cam[3]), I.shape[0] / math.exp(cam[3]), AWAY]
        told = {'view': v.get('name', n), 'spots off px': dict(zip(names, off.round(0).tolist())), 'turn lift roll': np.degrees(cam[:3]).round(1).tolist(), 'px a mm': round(math.exp(cam[3]), 2), 'flow px, middle and most': [round(float(np.median(np.linalg.norm(d[w > 0.2], axis=1)) * half), 1), round(float(np.percentile(np.linalg.norm(d[w > 0.2], axis=1), 98) * half), 1)], 'gain': gain.round(2).tolist(), 'corners': int((w > 0.2).sum())}
        print('SHEET ' + json.dumps(told), flush=True)
        if args.look:
            drawn = picked(small, Xg + F[..., 0], Yg + F[..., 1]) * on[..., None]
            g.saved(os.path.join(args.look, 'sheet-%d.jpg' % n), np.concatenate([mine, drawn, small * 0.5 + mine * 0.5], axis=1))
    # what no picture shows on one side is taken from the other
    tree = KDTree(len(V))
    for i, p in enumerate(V):
        tree.insert(p, i)
    tree.balance()
    C = total / np.maximum(sure, 1e-6)[:, None]
    lack = np.nonzero(sure < 0.25)[0]
    twin = np.array([tree.find(Vector(p * [1, -1, 1]))[1] for p in V[lack]])
    m = g.ease(0.25, 0.02, sure[lack]) * np.minimum(sure[twin], 1)
    C[lack] = (C[lack] * sure[lack][:, None] + C[twin] * m[:, None]) / np.maximum(sure[lack] + m, 1e-6)[:, None]
    trust = np.clip(sure, 0, 1)
    trust[lack] = np.clip(sure[lack] + m, 0, 1)
    by = np.nonzero((np.linalg.norm(V - M['nose'], axis=1) < 34) & (raw['groups']['nose'] < 0.5))[0]                                   # the nose's black, laid beside the nose on one side only
    other = C[[tree.find(Vector(p * [1, -1, 1]))[1] for p in V[by]]]
    C[by] = np.where(((other @ LUMA) > 1.25 * (C[by] @ LUMA))[:, None], other, C[by])
    know = g.ease(0.01, 0.10, trust)
    A, B = C * know[:, None], know[:, None].copy()                                       # and what neither shows, from round it
    for _ in range(6):
        A, B = g.smoothed(s['T'], A, 40, 0.6), g.smoothed(s['T'], B, 40, 0.6)
    fill = A / np.maximum(B, 1e-5)
    C = np.where(B > 1e-4, C * know[:, None] + fill * (1 - know[:, None]), C)
    np.savez(args.out, paint=np.clip(C, 0.001, 1).astype(np.float32), sure=(know + (1 - know) * g.ease(0.0005, 0.01, B[:, 0]) * 0.8).astype(np.float32), cams=json.dumps(cams))
    if args.look:
        for name, turn, lift, at, k in (('front', 0, 5, M['nose'], 4.0), ('quarter', 38, 8, M['eye.L'], 4.0), ('other', -38, 8, M['eye.R'], 4.0), ('side', 90, 5, (M['withers'] + M['tailroot'] + M['nose']) / 3, 1.7), ('above', 90, 80, (M['withers'] + M['tailroot'] + M['nose']) / 3, 1.7)):
            x, y, near = seen(np.array([math.radians(turn), math.radians(lift), 0, math.log(k), 450, 400]), V, at)
            f = splatted(x, y, near, (800, 900))
            I = np.where(f[..., None] >= 0, g.written(np.clip(C, 0, 1))[f], 0.8)
            J = np.where(f[..., None] >= 0, know[f][..., None] * [1.0, 1, 1], 0.5)
            g.saved(os.path.join(args.look, 'paint-%s.jpg' % name), np.concatenate([I, J], axis=1) if name in ('quarter', 'side') else I)
    print('PAINT', json.dumps({'corners': len(V), 'seen %': round(float((sure > 0.02).mean() * 100), 1), 'with the other side %': round(float((trust > 0.02).mean() * 100), 1)}), flush=True)


def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    for k in ('mesh', 'sheets', 'pictures', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--look', default='')
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


if __name__ == '__main__':
    main(asked())
