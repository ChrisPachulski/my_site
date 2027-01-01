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
    g['X'][grid] = P
    np.savez_compressed(toga_, **g)


###############
# run
###############
shoulder(*sys.argv[sys.argv.index('--') + 1:])
