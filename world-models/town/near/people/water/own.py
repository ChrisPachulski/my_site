# What she has of her own: the jar on her shoulder, the head cloth it stands on, a red girdle; and their paint, with the water that has run out of the jar. And the marks on her skin.
import json

import numpy as np
from scipy.spatial import cKDTree

import girdle
import jar
import plain
import skin as skin_
import wear
import wool
from shape import lent
from wear import smooth

CLAY = 7                                                     # near.js: its gloss is in the picture


def pieces(b, J, share, X, Q, folder, size):
    names, W, V = [str(n) for n in b['names']], b['W'].astype(float), b['V']
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    f, fell = np.load(folder + '/veil.npz'), np.load(folder + '/tunic.npz')
    at, loose = json.loads(str(fell['cut']))['at'], fell['loose']
    M, body = f['jar'], np.arange(len(V)) < 13380
    # where the folds of her left sleeve lie on one another they are held 8 mm apart: made light they came through each other in slivers
    sleeve = np.flatnonzero((X[:, 0] > 0.13 * size) & (X[:, 1] > at + 0.10 * size))
    skin_n = wear.normals(V, wear.tris(b['F']))
    for go in range(6):
        layers, n_ = wear.tree((X, Q)), wear.normals(X, wear.tris(Q))
        near = lambda i, s: 0.008 - (layers.ray_cast(wear.Vector(X[i] + n_[i] * 0.001 * s), wear.Vector(n_[i] * s), 0.008)[3] or 0.008)      # noqa: E731, B023      how much too near the next one is, before it and behind
        much = np.array([near(i, -1) - near(i, 1) for i in sleeve])
        in_ = np.zeros_like(X)
        in_[sleeve] = n_[sleeve] * much[:, None] * 0.5
        X += wear.eased(in_, wear.edges(Q), 2)                 # shape.py goes on with these corners
        d, i = cKDTree(V[body]).query(X[sleeve])               # and not into her arm
        out = np.maximum(0.005 - ((X[sleeve] - V[i]) * skin_n[i]).sum(1), 0) * (d < 0.020)
        X[sleeve] += skin_n[i] * out[:, None]
        print('SLEEVE', go, int((np.abs(much) > 0.002).sum()), 'corners too near')
    v, t, uv, n = jar.jar()
    pot = wear.Piece(v @ M[:3, :3].T + M[:3, 3], t, np.array(wool.JAR[:2]) + uv * wool.JAR[2:], n @ M[:3, :3].T, np.tile(row('chest'), (len(v), 1)), CLAY)
    # the head cloth goes with the head round the face, and with the breast where the jar holds it
    A = b['JM'][list(b['jnames']).index('head')]
    eye = (A[:3, :3] @ np.asarray(skin_.landmarks(b['rest'])['eye']) + A[:3, 3])[1]
    veil = plain.sewn(f['P'], f['Q'], 8000, (f['on'] + wool.VEIL)[f['Q']], b, share, body & (share('head', 'neck', 'chest', 'upperarm.R') > 0.9))
    off = cKDTree(V[body & (share('head') > 0.5)]).query(veil.V)[0]
    go = smooth(veil.V[:, 1], J['neck01'][1] - 0.12 * size, eye + 0.03 * size) * smooth(off, 0.34 * size, 0.02 * size) * smooth(np.linalg.norm(veil.V - M[:3, 3], axis=1), 0.05, 0.16)
    go = go * smooth(cKDTree(np.concatenate([V[body & (share('chest', 'upperarm.L', 'upperarm.R') > 0.5)], X])).query(veil.V)[0], 0.015, 0.090)      # and with her shoulders where it lies on them
    veil.W = veil.W * (1 - go[:, None]) + row('head') * go[:, None]
    # the girdle goes with the waist, its ends with the hips
    mid = np.array([0.0, float(loose[np.abs(loose[:, 1] - at) < 0.02][:, 2].mean())])
    tie = girdle.girdle(X, Q, girdle.windings(loose, mid, at, V[body & (share('pelvis', 'spine', 'chest') > 0.9)]), mid)
    tie.V = girdle.beneath(tie.V, V[body & (share('hand.R', 'forearm.R') > 0.9)], mid, 0.009)
    N = wear.normals(f['P'], wear.tris(f['Q']))               # behind her it lies under the head cloth
    for _ in range(6):
        far, i = cKDTree(f['P']).query(tie.V)
        tie.V = tie.V - N[i] * np.where(far < 0.070, np.maximum(((tie.V - f['P'][i]) * N[i]).sum(1) + 0.008, 0), 0)[:, None]
    hang = smooth(tie.V[:, 1], at - 0.03, at - 0.09)[:, None]
    tie.W = lent(tie.V, None, V, W, body & (share('pelvis', 'spine', 'chest') > 0.95), 12) * (1 - hang) + row('pelvis') * hang
    # what is well under the head cloth nobody sees, and as she moves it came through
    over, way = wear.tree((f['P'], f['Q'])), tie.V - [mid[0], 0, mid[1]]
    way = wear.unit(way * [1, 0, 1])
    lies = np.array([over.ray_cast(wear.Vector(p - q * 0.02), wear.Vector(q), 0.20)[0] is not None for p, q in zip(tie.V, way)])
    rim = np.array(cKDTree(tie.V[~lies]).query(tie.V)[0]) < 0.030
    tie.T = tie.T[(~lies | rim)[tie.T].any(1)]
    return {'veil': veil, 'girdle': tie, 'jar': pot}


paint, skin = wool.paint, wool.skin
