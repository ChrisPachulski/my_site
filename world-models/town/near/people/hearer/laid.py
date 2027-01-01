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
limb = b['W'][:, [names.index(n + s) for n in ('thigh.', 'shin.', 'upperarm.', 'forearm.') for s in 'LR']].sum(1) > 0.5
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
    tree, was = cKDTree(V[limb]), X.copy()
    for _ in range(8):
        far, i = tree.query(X)
        n = N[limb][i]
        d = ((X - V[limb][i]) * n).sum(1)
        need = np.where((far < 0.030) & (d > -0.020), np.maximum(OFF - d, 0), 0) * free
        X += eased(n * need[:, None], 2)
    far, i = tree.query(X)
    left = np.where(far < 0.030, OFF - ((X - V[limb][i]) * N[limb][i]).sum(1), 0) * free
    go = np.linalg.norm(X - was, axis=1)
    print('HELD OFF', k, int((go > 1e-3).sum()), 'corners, at most', round(1000 * go.max(), 1), 'mm; still nearer than half of it', int((left > OFF / 2).sum()))
    t[k] = X
t['laid'] = True
np.savez_compressed(out, **t)
