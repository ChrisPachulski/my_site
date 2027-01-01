# What his mantle falls on: his tunic with the folds round his waist drawn smooth. In the tunic's own pleats over the belt, at his right front, two layers lie in one another, and whatever falls on that is drawn into
# it: fifteen mantles in sixteen tied themselves in a ball on one and the same spot. shape.py then presses the real folds in under the mantle.
# And a drum round his left fist that is there only while the mantle falls: it lay down over his hand and the purse's thongs else, and nobody saw what he holds.
#   python under.py TUNIC.npz BODY.npz OUT.npz [ROUNDS] [RADIUS]
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402


def drum(J, radius, n=40):
    """Round his left fist, closed at both ends, from just before the wrist to past his knuckles: its corners and four-cornered faces, seen from outside."""
    a = J['wrist.L']
    way = J['finger3-1.L'] - a
    way /= np.linalg.norm(way)
    s = np.cross([0, 1.0, 0], way)
    s /= np.linalg.norm(s)
    u = np.cross(way, s)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rows = [(0.012, 0.002), (0.012, 0.35 * radius), (0.012, 0.7 * radius), (0.014, radius), (0.050, radius), (0.090, radius), (0.125, radius), (0.127, 0.6 * radius), (0.127, 0.002)]
    V = np.concatenate([a + way * x + r * (np.cos(t)[:, None] * s + np.sin(t)[:, None] * u) for x, r in rows])
    I = np.arange(len(V)).reshape(len(rows), n)               # noqa: E741
    K = np.roll(I, -1, 1)
    return V, np.stack([I[:-1], K[:-1], K[1:], I[1:]], -1).reshape(-1, 4)


def main(tunic, body, out, rounds=400, radius=0.070):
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
    b = np.load(body)
    V, Q = drum(dict(zip([str(j) for j in b['jnames']], b['J'])), float(radius))
    f = V[Q]
    n_ = np.cross(f[:, 2] - f[:, 0], f[:, 3] - f[:, 1])
    if (n_ * (f.mean(1) - V.mean(0))).sum() < 0:
        Q = Q[:, ::-1]
    far = np.tile([-9.0, 0, 0], (len(V), 1))                  # as if it were of his right sleeve, which mantle.py does not measure him by
    t['rest'] = np.concatenate([t['rest'], far[:, :t['rest'].shape[1]]])
    t['quads'] = np.concatenate([q, Q + len(X)])
    t['X'] = np.concatenate([X, V])
    np.savez_compressed(out, **t)


if __name__ == '__main__':
    main(*sys.argv[1:])
