# Between the fall of his tunic and that of his mantle (fall.sh calls it, and may be run again: what fell is kept beside it).
#   python under.py TUNIC.npz BODY.npz FELL.npz UNDER.npz HELD.npz
# TUNIC is written again with its right sleeve and breast clear of him, FELL is what it was. UNDER is what the mantle falls on: in the tunic's own pleats over the belt, at his right front, two layers lie in one another,
# and whatever falls on that is drawn into it: sixteen mantles in sixteen tied themselves in a ball on one and the same spot. So there it is drawn smooth, and shape.py presses the real folds in under the mantle.
# HELD is his body with a shorter forearm, for mantle.py alone, which gathers the cloth at the wrist: it hung before his fist, and nobody saw what he holds.
import os
import shutil
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

CLEAR, REACH = 0.010, 0.032                                  # metres: so far the nearest layer goes out, and so far off none does
SHORT = float(os.environ.get('SHORT', 0.68))                 # of his forearm


def smooth(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def normals(V, F):
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    n, f = np.zeros_like(V), np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], f)
    return unit(n)


def cleared(X, V, F, limb, much, say):
    """A tunic clear of his arm, shoulder and breast: it is sent with a corner in eight and cuts across what is round. All its layers go out, the nearest most, so that none goes through another."""
    free = np.flatnonzero(much > 0)
    d, i = cKDTree(V[limb]).query(X[free], k=6)
    a = 1 / (d + 1e-3)
    a /= a.sum(1, keepdims=True)
    way = unit((normals(V, F)[limb][i] * a[..., None]).sum(1))
    off = ((X[free] - (V[limb][i] * a[..., None]).sum(1)) * way).sum(1)
    go = CLEAR * np.clip(1 - off / REACH, 0, 1.6) * smooth(d[:, 0], 0.050, 0.030) * much[free]
    X = X.copy()
    X[free] += way * go[:, None]
    print('CLEAR', say, int((go > 0.001).sum()), 'corners, at most', round(float(go.max()) * 1000, 1), 'mm')
    return X


def main(tunic, body, fell, under, held, rounds=400):
    b = dict(np.load(body))
    names = [str(n) for n in b['names']]
    V, W, F = b['V'][:13380], b['W'][:13380].astype(float), b['F'][b['F'].max(1) < 13380]
    shutil.copyfile(tunic, fell)
    t = dict(np.load(tunic))
    size = V[:, 1].max() / 1.75
    limb = np.flatnonzero(W[:, [names.index(n) for n in ('upperarm.R', 'forearm.R', 'chest')]].sum(1) > 0.5)
    much = smooth(t['X'][:, 0], 0.02, -0.02) * smooth(t['X'][:, 1], 1.10 * size, 1.14 * size)
    then = np.einsum('ij,jkl,il->ik', W, b['act'][:, :3].astype(float), np.c_[V, np.ones(len(V))])      # himself at the other end of what he does
    t['X'], t['act'] = cleared(t['X'], V, F, limb, much, 'as he stands'), cleared(t['act'], then, F, limb, much, 'as he talks')
    np.savez_compressed(tunic, **t)

    X, q = t['X'].copy(), t['quads']
    e = np.unique(np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1), axis=0)
    e = e[np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) < 0.03]
    n, y = np.maximum(np.bincount(e.ravel(), minlength=len(X)), 1)[:, None], X[:, 1]
    waist = (np.clip((y - 0.84) / 0.08, 0, 1) * np.clip((1.16 - y) / 0.08, 0, 1))[:, None]
    for _ in range(int(rounds)):
        s = np.zeros_like(X)
        np.add.at(s, e[:, 0], X[e[:, 1]])
        np.add.at(s, e[:, 1], X[e[:, 0]])
        X += (s / n - X) * 0.6 * waist
    print('UNDER moved at most', np.linalg.norm(X - t['X'], axis=1).max().round(4))
    np.savez_compressed(under, **{**t, 'X': X})

    at = [str(j) for j in b['jnames']]
    elbow, wrist = at.index('lowerarm01.L'), at.index('wrist.L')
    b['J'] = b['J'].copy()
    b['J'][wrist] = b['J'][elbow] + (b['J'][wrist] - b['J'][elbow]) * SHORT
    np.savez_compressed(held, **b)


if __name__ == '__main__':
    main(*sys.argv[1:])
