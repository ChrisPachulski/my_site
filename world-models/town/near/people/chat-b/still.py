# As she holds the coin out the blouse over her girdle was lifted, and one saw what is crushed under it, as shards; and behind her shoulder two corners stood out of the cloth. Here her sleeve alone goes with her arm:
# below it the blouse stays as it hangs at rest, and where the cloth was still crushed or torn out, the way it goes is made even between what is round it. Only the way she moves is changed, not the cloth at rest.
#   python3.11 people/chat-b/still.py -- TUNIC.npz BODY.npz      run from near/. Once: the file then says "still". drape.py ends with it.
import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

FROM, TO = 0.25, 0.36                  # metres of cloth from the shoulder: her sleeve ends at the first
CLOSE, AWAY, SOFT = 0.050, 0.130, 100  # metres from her right forearm in act, where the cloth made way for it as it fell: there it goes so still; and how softly the one goes over into the other
LOW, HIGH = 0.050, 0.110               # metres over the girdle at rest: under the first it is still whatever her arm does, for the crushed cloth lies there
SIDE, FRONT = 0.055, 0.100             # but only at her side: this far before her middle the blouse reaches up to her forearm and has to make way
OVER, NEAR = 0.0045, 0.025             # metres: so far over the skin of her breast and arms it lies, as own.py lifts it at rest; what is further under is not looked at
RINGS, ROUNDS, FEW = 4, 9, 30          # corners freed round a spoiled one; how often; so few left are single threads


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spoiled(X, go, E):
    """Corners between which the cloth is far shorter or far longer in act than at rest."""
    a, b = [np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) for P in (X, X + go)]
    bad = np.zeros(len(X), bool)
    bad[E[(b < 0.55 * a - 0.0005) | (b > 1.6 * a + 0.002)].ravel()] = True
    return bad


def between(go, free, E):
    """The way of the free corners, as even as it can be between the others'."""
    n = len(go)
    L = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr()
    L = sparse.diags(np.asarray(L.sum(1)).ravel()) - L
    i, k, out = np.flatnonzero(free), np.flatnonzero(~free), go.copy()
    out[i] = spsolve(L[i][:, i].tocsc() + sparse.eye(len(i), format='csc') * 1e-9, -(L[i][:, k] @ go[k]))
    return out


def eased(D, E, times, k=0.35):
    n = np.maximum(np.bincount(E.ravel(), minlength=len(D)), 1)[:, None]
    for _ in range(times):
        s = np.zeros_like(D)
        np.add.at(s, E[:, 0], D[E[:, 1]])
        np.add.at(s, E[:, 1], D[E[:, 0]])
        D = D + k * (s / n - D)
    return D


def acting(path: str) -> tuple:
    """Her skin as she holds the coin out, which way it faces, which of it is breast or arm, and which her right forearm."""
    b = np.load(path)
    V, W, F, names = b['V'][:13380], b['W'][:13380].astype(float), b['F'], [str(n) for n in b['names']]
    F = F[(F < 13380).all(1)]
    M = np.einsum('ij,jkl->ikl', W / W.sum(1, keepdims=True), b['act'])
    A = (M[:, :3, :3] @ V[..., None])[..., 0] + M[:, :3, 3]
    N, n = np.zeros_like(A), np.cross(A[F[:, 2]] - A[F[:, 0]], A[F[:, 3]] - A[F[:, 1]])
    for k in range(4):
        np.add.at(N, F[:, k], n)
    share = lambda *who: W[:, [names.index(q) for q in who]].sum(1)      # noqa: E731
    return A, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12), share('chest', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R') > 0.9, share('forearm.R', 'hand.R') > 0.5


def stilled(path: str, body: str) -> None:
    t = dict(np.load(path, allow_pickle=True))
    if 'still' in t:
        print('STILL already')
        return
    X, Q = t['X'], t['quads']
    E = np.unique(np.sort(np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0)
    was = t['act'] - X
    A, N, hers, arm = acting(body)
    off = np.maximum(smooth(X[:, 1] - json.loads(str(t['cut']))['at'], HIGH, LOW)[:, None] * smooth(X[:, 2], FRONT, SIDE)[:, None], eased(smooth(cKDTree(A[arm]).query(t['act'])[0], CLOSE, AWAY)[:, None], E, SOFT))
    held = was * (1 - smooth(-t['rest'][:, 1], FROM, TO)[:, None] * off)
    go, free, first = held, np.zeros(len(X), bool), int(spoiled(X, was, E).sum())
    for _ in range(ROUNDS):
        bad = spoiled(X, go, E)
        if bad.sum() < FEW:
            break
        for _ in range(RINGS):
            bad[E[bad[E].any(1)].ravel()] = True
        free |= bad
        go = between(held, free, E)
    A, N = A[hers], N[hers]
    bare, lifts = cKDTree(A), []
    for _ in range(4):
        far, i = bare.query(X + go)
        lift = np.where(far < NEAR, np.maximum(OVER - ((X + go - A[i]) * N[i]).sum(1), 0), 0)
        go = go + eased(N[i] * lift[:, None], E, 1)
        lifts.append(int((lift > 0.001).sum()))
    print('LIFTED off her skin in act', lifts)
    print('STILL: spoiled', first, 'corners, now', int(spoiled(X, go, E).sum()), 'made even', int(free.sum()), 'largest change', round(float(np.linalg.norm(go - was, axis=1).max()), 3))
    np.savez_compressed(path, **{**t, 'act': X + go, 'still': np.array(TO)})


if __name__ == '__main__':
    stilled(*sys.argv[sys.argv.index('--') + 1:])
