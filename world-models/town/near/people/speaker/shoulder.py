"""The fold beside the poet's neck laid down on his shoulder: as the toga fell, it stood there like a folded board, as high as his chin.
All cloth over his left shoulder is brought nearer to it, the higher the more; what lay over something still lies over it, so no layer goes through another.
python3.11 people/speaker/shoulder.py -- BODY.npz TUNIC.npz TOGA.npz, the tunic as it fell, uncut; the toga is written over"""
###############
# imports
###############
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

###############
# how it is done
###############
# the spots of the map of how high he is, metres, and how far under the joint of his arm his shoulder ends
CELL, UNDER = 0.010, 0.052
# on his left only: from here on, and whole from there on
LEFT = (0.02, 0.07)
# the cloth's first millimetres keep their height; 95 of them become 31
SOFT = 0.016
# the row from which the toga is thrown over, as in under.py
THROWN = 200
# two corners of the throw are two layers of it from so many rows or columns apart, if they stand so near beside each other; and so far under the other lies the lower one, metres
APART, BESIDE, DEEPER = 4, 0.006, 0.005


###############
# laid down
###############
def heights(P: np.ndarray, lowest: float) -> np.ndarray:
    """How high his shoulder is over each spot of the ground, 0.6 m to each side; beside it, as high as where it ends."""
    n = round(1.2 / CELL)
    top = np.full((n, n), -1.0)
    i, j = [np.clip(((P[:, c] + 0.6) / CELL).astype(int), 0, n - 1) for c in (0, 2)]
    np.maximum.at(top, (i, j), P[:, 1])
    top = nd.grey_closing(top, 5)
    near = nd.distance_transform_edt(top < lowest, return_distances=False, return_indices=True)
    return nd.gaussian_filter(top[tuple(near)], 2.0)


def beneath(P: np.ndarray, fell: np.ndarray, on: np.ndarray) -> np.ndarray:
    """The throw lies in folds over itself on the shoulder, and evened out one looked through the other in a little hook: what fell under something lies clearly under it again."""
    row, col = np.indices(on.shape)
    row, col, where = row[on], col[on], np.nonzero(on.ravel())[0]
    Q, was, go = P.reshape(-1, 3)[where], fell[on], np.zeros(on.size)
    i, j = cKDTree(Q[:, [0, 2]]).query_pairs(BESIDE, output_type='ndarray').T
    two = np.maximum(np.abs(row[i] - row[j]), np.abs(col[i] - col[j])) > APART
    i, j = i[two], j[two]
    # i is the one that fell lower
    i, j = np.where(was[i] < was[j], i, j), np.where(was[i] < was[j], j, i)
    gap = Q[j, 1] - Q[i, 1]
    tight = (gap < DEEPER) & (gap > -DEEPER)
    np.maximum.at(go, where[i[tight]], (DEEPER - gap)[tight])
    go = go.reshape(on.shape)
    for _ in range(4):
        q = np.pad(go, 1, 'edge')
        go = np.maximum(go, 0.8 * (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
    print('FOLDS laid under each other', int((go > 0.001).sum()), 'corners, at most', go.max().round(3))
    return P - go[..., None] * [0, 1.0, 0]


def shoulder(body_: str, tunic_: str, toga_: str) -> None:
    """Lays the fold down."""
    b, t, g = np.load(body_), np.load(tunic_), dict(np.load(toga_))
    names = [str(n) for n in b['names']]
    trunk = b['W'][:13380][:, [names.index(n) for n in ('head', 'neck')]].sum(1) < 0.3
    top = heights(np.concatenate([b['V'][:13380][trunk], t['X'][t['X'][:, 0] > 0.0]]), b['J'][[str(n) for n in b['jnames']].index('upperarm01.L')][1] - UNDER)
    X = g['X']
    over = X[:, 1] - nd.map_coordinates(top, [(X[:, c] + 0.6) / CELL - 0.5 for c in (0, 2)], order=1, mode='nearest')
    k = np.clip((X[:, 0] - LEFT[0]) / (LEFT[1] - LEFT[0]), 0, 1)
    k = k * k * (3 - 2 * k)
    now = np.where(over > 0, SOFT * np.log1p(np.maximum(over, 0) / SOFT), over)
    on = (over > 0.010) & (k > 0.5)
    print('FOLD', int(on.sum()), 'corners stood', [round(float(q) * 1000) for q in np.percentile(over[on], (50, 90, 100))], 'mm over him, lie', [round(float(q) * 1000) for q in np.percentile(now[on], (50, 90, 100))], 'mm; highest', round(float((X[:, 1] + (now - over) * k)[on].max()), 3))
    g['X'] = X + np.outer((now - over) * k, [0, 1.0, 0])
    # EVEN: so many rounds the throw is evened out where it lies on the shoulder, for a fold squeezed flat may leave a three-cornered flap
    grid = g['true'][THROWN:]
    P, much = g['X'][grid], 0.5 * (k * np.clip(over / 0.02, 0, 1))[grid][..., None]
    for _ in range(int(os.environ.get('EVEN', 0))):
        q = np.pad(P, ((1, 1), (1, 1), (0, 0)), 'edge')
        P = P * (1 - much) + much * (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4
    if int(os.environ.get('EVEN', 0)):
        P = beneath(P, X[grid][..., 1], ((over > 0.004) & (k > 0.5))[grid])
    g['X'][grid] = P
    np.savez_compressed(toga_, **g)


###############
# run
###############
shoulder(*sys.argv[sys.argv.index('--') + 1:])
