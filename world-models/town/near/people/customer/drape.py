# Her head cloth: the young woman's with the basket (people/chat-b/drape.py), of linen worn so thin and soft that it follows her head: as that one fell it stood off her cheeks like a board.
#   python3.11 people/customer/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
import os
import runpy
import sys

sys.dont_write_bytecode = True
PEOPLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(PEOPLE))
import veil                                                  # noqa: E402, F401  (first: it stands in for Blender)

import cloth                                                 # noqa: E402
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

OVER, NEAR, ROUNDS = 0.0085, 0.050, 16                       # metres the sleeve lies off her arm; how deep in it cloth is looked for; how often
ROUND, BEYOND = 0.090, 0.150                                 # metres from her elbow: so far all of it, and from there on none, for over her shoulder the head cloth lies on it and has no room


class Soft(cloth.Sheet):
    def __init__(self, *a, **k):
        super().__init__(*a, **{**k, 'weight': 0.21, 'bend': 0.6e-6})


cloth.Sheet = Soft
runpy.run_path(os.path.join(PEOPLE, 'chat-b', 'drape.py'), run_name='__main__')


import still                                                 # noqa: E402  (that one's folder is on the path now)


def loosed(tunic: str, body: str) -> None:
    """Her left sleeve brought off her arm, as she stands and as she holds the coin out: her head cloth is the smaller, and a fold pressed into the arm behind, which the other's covers, lay open."""
    t, b = dict(np.load(tunic, allow_pickle=True)), np.load(body)
    names, E = [str(n) for n in b['names']], np.unique(np.sort(np.concatenate([t['quads'][:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0)
    on = b['W'][:13380][:, [names.index(n) for n in ('upperarm.L', 'forearm.L')]].sum(1) > 0.9
    A, N, _, _ = still.acting(body)
    elbow = b['J'][[str(n) for n in b['jnames']].index('lowerarm01.L')]
    much = 1 - still.smooth(np.linalg.norm(b['V'][:13380] - elbow, axis=1), ROUND, BEYOND)[on]
    V, F = b['V'][:13380].astype(float), b['F'][(b['F'] < 13380).all(1)]
    R, n = np.zeros_like(V), np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    for k in range(4):
        np.add.at(R, F[:, k], n)
    R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-12)
    for key, skin, out in (('X', V[on], R[on]), ('act', A[on], N[on])):
        P, tree = t[key].astype(float), cKDTree(skin)
        for _ in range(ROUNDS):
            far, i = tree.query(P)
            go = np.where(far < NEAR, np.maximum(OVER - ((P - skin[i]) * out[i]).sum(1), 0) * much[i], 0)
            P = P + still.eased(out[i] * go[:, None], E, 1)
        print('LOOSED', key, int((np.linalg.norm(P - t[key], axis=1) > 0.001).sum()), 'corners, at most', np.linalg.norm(P - t[key], axis=1).max().round(4), 'left', int((go > 0.004).sum()))
        t[key] = P
    np.savez_compressed(tunic, **t)


if __name__ == '__main__':
    loosed(sys.argv[-2], sys.argv[-3])
