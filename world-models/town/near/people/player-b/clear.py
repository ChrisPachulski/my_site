# The tunic held off the edge of the stool it fell on: with the few corners it is sent with, the stool's own corner came through it. For both players, after laid.py.
#   python3.11 people/player-b/clear.py -- TUNIC.npz OUT.npz [FELL.npz X Y Z ROUND]      run from near/; stool.py has written the stool into it. With the tunic as it fell and a
#       place (metres), the cloth round that place stays as it fell: laid.py had drawn a sleeve that moves out to four times its length, and the arm came through it
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

AWAY, OVER, RIM = 0.010, 0.007, 0.050                        # metres beside it and above it; how far in from its edge that is done

tunic, out, *place = sys.argv[sys.argv.index('--') + 1:]
fell, place = (np.load(place[0], allow_pickle=True), np.array(place[1:], float)) if place else (None, None)
t = dict(np.load(tunic, allow_pickle=True))
S, Q = t['stone'], t['quads']
top, low = S[:, 1].max(), S[:, 1].min()
way, far = np.arctan2(S[:, 0], S[:, 2]), np.hypot(S[:, 0], S[:, 2])
step = np.linspace(-np.pi, np.pi, 73)
edge = np.array([far[np.abs((way - a + np.pi) % (2 * np.pi) - np.pi) < 0.05].max() for a in step])
E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
many = np.maximum(np.bincount(E.ravel(), minlength=len(t['X'])), 1)[:, None]


def eased(A):
    s = np.zeros_like(A)
    np.add.at(s, E[:, 0], A[E[:, 1]])
    np.add.at(s, E[:, 1], A[E[:, 0]])
    return 0.5 * A + 0.5 * s / many


for k in ('X', 'act'):
    X = t[k].copy()
    for turn in range(6):
        r = np.hypot(X[:, 0], X[:, 2])
        rim = np.interp(np.arctan2(X[:, 0], X[:, 2]), step, edge)
        near = (r > rim - RIM) & (r < rim + AWAY) & (X[:, 1] > low - AWAY) & (X[:, 1] < top + OVER)
        beside, go = near & (X[:, 1] < top - 0.004), np.zeros_like(X)
        go[beside] = X[beside] * [1, 0, 1] * ((rim + AWAY) / r - 1)[beside][:, None]
        go[near & ~beside, 1] = top + OVER - X[near & ~beside, 1]
        if turn == 0:
            print('CLEAR', k, int(near.sum()), 'corners, at most', round(1000 * float(np.linalg.norm(go, axis=1).max()), 1), 'mm')
        soft = eased(eased(go)) if turn < 5 else go           # the cloth beside them goes along
        X += np.where(near[:, None], go, soft)
    if fell is not None:                                                # from the middle of it half way out wholly, and less and less to its rim
        w = np.clip(2 - 2 * np.linalg.norm(t['X'] - place[:3], axis=1) / place[3], 0, 1)[:, None] if k == 'X' else w
        d = w * (fell[k] - X)
        print('AS IT FELL', k, int((w > 0).sum()), 'corners, moved at most', round(1000 * float(np.linalg.norm(d, axis=1).max()), 1), 'mm')
        X += d
    t[k] = X
np.savez_compressed(out, **t)
