# The hearer's tunic let down on to the stone: sit.py keeps his flesh a finger's breadth over the bench, for the cloth to have room there as he sits down, and round his seat one saw into that gap.
# And it is held a little off his knees, thighs and upper arms, over which it is drawn tight: with the few corners it is sent with he came through it there.
#   python3.11 people/hearer/laid.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/; what has been let down already is only held off
import json
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

HIGH, THIN, TIGHT, EDGE = 0.090, 0.04, 2.2, 0.035            # how far up it is felt; the cloth's own thickness of that; how soon it ends; how far before the bench's front edge it fades
OFF = 0.0115                                                 # metres between his skin and the cloth

figure, body, tunic, out = sys.argv[sys.argv.index('--') + 1:]
lift = json.load(open(figure))['lift']
t, b = dict(np.load(tunic, allow_pickle=True)), np.load(body)
top, front, back = t['stone'][:, 1].max(), t['stone'][:, 2].max(), t['stone'][:, 2].min()
V, F, names = b['V'], b['F'], [str(n) for n in b['names']]
T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
N = np.zeros_like(V)
for k in range(3):
    np.add.at(N, T[:, k], np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]))
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
limb = b['W'][:, [names.index(n + s) for n in ('thigh.', 'shin.', 'upperarm.', 'forearm.') for s in 'LR']].sum(1)
off = np.where(limb > 0.5, OFF, 0.005)                       # his shoulders' tops too, by less
limb = (limb > 0.5) | (b['W'][:, names.index('chest')] > 0.5)
limb[13380:] = False
Q = t['quads']
E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
many = np.maximum(np.bincount(E.ravel(), minlength=len(t['X'])), 1)[:, None]


def eased(A, times):
    for _ in range(times):
        s = np.zeros_like(A)
        np.add.at(s, E[:, 0], A[E[:, 1]])
        np.add.at(s, E[:, 1], A[E[:, 0]])
        A = 0.5 * A + 0.5 * s / many
    return A



def through(X):
    """The corners of every square that goes through another one of the cloth, from his breast up."""
    C = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    C = C[X[C][:, :, 1].min(1) > top + 0.25]                  # the shoulders: the pleats under his belt are to lie on one another
    mid, flat = X[C].mean(1), t['rest'][C].mean(1)
    pairs = cKDTree(mid).query_pairs(0.011, output_type='ndarray')
    far = np.abs(flat[pairs[:, 0]] - flat[pairs[:, 1]])
    pairs = pairs[(np.hypot(far[:, 0], far[:, 1]) > 0.030) | (far[:, 2] > 0.5)]
    pairs, bad = np.concatenate([pairs, pairs[:, ::-1]]), []
    A, B = X[C[pairs[:, 0]]], X[C[pairs[:, 1]]]
    e1, e2 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]
    hit = np.zeros(len(pairs), bool)
    for q in range(3):
        o, d = A[:, q], A[:, (q + 1) % 3] - A[:, q]
        p = np.cross(d, e2)
        det = (e1 * p).sum(1)
        f = 1 / np.where(np.abs(det) < 1e-16, np.inf, det)
        s = o - B[:, 0]
        u, r = (s * p).sum(1) * f, np.cross(s, e1)
        v, w = (d * r).sum(1) * f, (e2 * r).sum(1) * f
        hit |= (f != 0) & (u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w <= 1)
    bad = np.unique(C[pairs[hit]])
    return bad


for k in ('X', 'act'):
    X = t[k].copy()
    if 'laid' not in t:
        s = np.clip((X[:, 1] - top) / HIGH, 0, 1)
        on = np.clip((front - X[:, 2]) / EDGE, 0, 1) * (X[:, 2] > back) * (X[:, 1] > top - 0.004)
        low = top + HIGH * (THIN + (1 - THIN) * s ** TIGHT)
        go = on * np.where(s < 1, np.minimum(low - X[:, 1], 0), 0)
        X[:, 1] += go
        print('LAID', k, int((go < -1e-3).sum()), 'corners, at most', round(-1000 * go.min(), 1), 'mm; stone at', round(top + lift, 3), 'over the ground')
    free = 1 - np.clip((front + 0.01 - X[:, 2]) / 0.02, 0, 1) * np.clip((top + 0.06 - X[:, 1]) / 0.03, 0, 1)      # not where he sits on it
    # on top of each shoulder, where his raised arm pushes the cloth together, a fold stood open like a pocket: drawn flat
    a, d = np.abs(t['rest'][:, 0]), -t['rest'][:, 1]
    flat = (np.clip((a - 0.125) / 0.04, 0, 1) * np.clip((0.33 - a) / 0.05, 0, 1) * np.clip((0.150 - d) / 0.06, 0, 1))[:, None] * ('laid' not in t or 'flat' not in t)
    was = X.copy()
    for _ in range(260):
        X += flat * (eased(X, 1) - X)
    print('FLAT', k, 'at most', round(1000 * np.linalg.norm(X - was, axis=1).max(), 1), 'mm')
    tree, was = cKDTree(V[limb]), X.copy()
    for _ in range(8):
        far, i = tree.query(X)
        n = N[limb][i]
        d = ((X - V[limb][i]) * n).sum(1)
        need = np.where((far < 0.030) & (d > -0.020), np.maximum(off[limb][i] - d, 0), 0) * free
        X += eased(n * need[:, None], 2)
    begun, first = through(X), X.copy()
    for go in range(8):                                       # a fold that goes through another is smoothed until it does not
        bad = through(X)
        if not len(bad):
            break
        much = (np.clip((0.030 - cKDTree(X[bad]).query(X)[0]) / 0.020, 0, 1) * np.clip((np.abs(t['rest'][:, 0]) - 0.17) / 0.05, 0, 1))[:, None]      # not at his neck, or it gapes
        for _ in range(8):
            X += much * (eased(X, 1) - X)
        go_ = X - first
        X = first + go_ * np.minimum(1, 0.018 / np.maximum(np.linalg.norm(go_, axis=1, keepdims=True), 1e-9))
    print('FOLDS through folds', len(begun), 'corners, left', len(through(X)), 'after', go, [X[q].round(2).tolist() for q in begun[::max(1, len(begun) // 6)]])
    far, i = tree.query(X)
    left = np.where(far < 0.030, off[limb][i] - ((X - V[limb][i]) * N[limb][i]).sum(1), 0) * free
    go = np.linalg.norm(X - was, axis=1)
    print('HELD OFF', k, int((go > 1e-3).sum()), 'corners, at most', round(1000 * go.max(), 1), 'mm; still nearer than half of it', int((left > OFF / 2).sum()))
    t[k] = X
t['laid'] = t['flat'] = True
np.savez_compressed(out, **t)
