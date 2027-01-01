# What his mantle falls on: his tunic with the folds round his waist drawn smooth. In the tunic's own pleats over the belt, at his right front, two layers lie in one another, and whatever falls on that is drawn into
# it: fifteen mantles in sixteen tied themselves in a ball on one and the same spot. shape.py then presses the real folds in under the mantle.
#   python under.py TUNIC.npz OUT.npz [ROUNDS]
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402


def main(tunic, out, rounds=80):
    t = dict(np.load(tunic))
    X, q = t['X'].copy(), t['quads']
    e = np.unique(np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1), axis=0)
    e = e[np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) < 0.03]
    n = np.maximum(np.bincount(e.ravel(), minlength=len(X)), 1)[:, None]
    y = X[:, 1]
    much = (np.clip((y - 0.84) / 0.08, 0, 1) * np.clip((1.16 - y) / 0.08, 0, 1))[:, None]
    for _ in range(int(rounds)):
        s = np.zeros_like(X)
        np.add.at(s, e[:, 0], X[e[:, 1]])
        np.add.at(s, e[:, 1], X[e[:, 0]])
        X += (s / n - X) * 0.6 * much
    print('UNDER moved at most', np.linalg.norm(X - t['X'], axis=1).max().round(4))
    t['X'] = X
    np.savez_compressed(out, **t)


if __name__ == '__main__':
    main(*sys.argv[1:])
