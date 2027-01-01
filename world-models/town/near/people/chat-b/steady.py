# As she holds the coin out, the blouse over her girdle was crushed under her arm and came apart in shreds: there it now keeps the folds it has at rest. drape.py ends with it.
#   python3.11 people/chat-b/steady.py -- TUNIC.npz      run from near/
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import numpy as np                                           # noqa: E402

FROM, TO = 0.32, 0.50                                       # metres of cloth from the shoulder: above, it goes with her arm as it fell; below, where it is tied, it stays
ROUNDS = 25


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def eased(X, Q, times, k=0.35):
    """wear.eased(), which wants Blender."""
    E = np.unique(np.sort(np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0)
    n = np.maximum(np.bincount(E.ravel(), minlength=len(X)), 1)[:, None]
    for _ in range(times):
        s = np.zeros_like(X)
        np.add.at(s, E[:, 0], X[E[:, 1]])
        np.add.at(s, E[:, 1], X[E[:, 0]])
        X = X + k * (s / n - X)
    return X


def steadied(path: str) -> None:
    """Her trunk is still while her arm moves, so the cloth that is tied to it is too, and what is between goes part of the way."""
    t = dict(np.load(path, allow_pickle=True))
    X, held = t['X'], smooth(-t['rest'][:, 1], FROM, TO)[:, None]
    go = t['act'] - X
    even = eased(go, t['quads'], ROUNDS)
    left = (go + (even - go) * smooth(held, 0.0, 0.3)) * (1 - held)
    t['act'] = X + left
    print('STEADIED', int((held > 0.5).sum()), 'corners, by up to', round(float(np.linalg.norm(left - go, axis=1).max()), 3))
    np.savez_compressed(path, **t)


if __name__ == '__main__':
    steadied(sys.argv[sys.argv.index('--') + 1])
