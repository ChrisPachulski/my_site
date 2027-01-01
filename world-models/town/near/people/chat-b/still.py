# As she holds the coin out the blouse over her girdle was lifted, and one saw what is crushed under it, as shards; and behind her shoulder two corners stood out of the cloth. Here her sleeve alone goes with her arm:
# below it the blouse stays as it hangs at rest, and where the cloth was still crushed or torn out, the way it goes is made even between what is round it. Only the way she moves is changed, not the cloth at rest.
#   python3.11 people/chat-b/still.py -- TUNIC.npz      run from near/. Once: the file then says "still". drape.py ends with it.
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

FROM, TO = 0.25, 0.36                                       # metres of cloth from the shoulder: her sleeve ends at the first
RINGS, ROUNDS, FEW = 4, 9, 30                               # corners freed round a spoiled one; how often; so few left are single threads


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


def stilled(path: str) -> None:
    t = dict(np.load(path, allow_pickle=True))
    if 'still' in t:
        print('STILL already')
        return
    X, Q = t['X'], t['quads']
    E = np.unique(np.sort(np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0)
    was = t['act'] - X
    held = was * (1 - smooth(-t['rest'][:, 1], FROM, TO))[:, None]
    go, free, first = held, np.zeros(len(X), bool), int(spoiled(X, was, E).sum())
    for _ in range(ROUNDS):
        bad = spoiled(X, go, E)
        if bad.sum() < FEW:
            break
        for _ in range(RINGS):
            bad[E[bad[E].any(1)].ravel()] = True
        free |= bad
        go = between(held, free, E)
    print('STILL: spoiled', first, 'corners, now', int(spoiled(X, go, E).sum()), 'made even', int(free.sum()), 'largest change', round(float(np.linalg.norm(go - was, axis=1).max()), 3))
    np.savez_compressed(path, **{**t, 'act': X + go, 'still': np.array(TO)})


if __name__ == '__main__':
    stilled(sys.argv[sys.argv.index('--') + 1])
