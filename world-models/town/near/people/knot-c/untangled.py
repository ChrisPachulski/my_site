# Her two cloths taken out of themselves where a fold of theirs went through another as they fell (apart.py), before shape.py thins them: seen from near such a place has teeth.
# And the tunic pressed in behind her hands, which fell on it before they were cupped under the loaf: a finger came through its pouch.
#   blender --background --factory-startup --python people/knot-c/untangled.py -- BODY.npz TUNIC.npz VEIL.npz      writes both cloths again
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import wear                                                  # noqa: E402
from apart import apart                                      # noqa: E402


def pressed(X, links, hands):
    """Nothing of the cloth's front is before a hand that lies before it: 5 mm behind it, and evenly in round there."""
    tree, in_ = cKDTree(hands[:, :2]), np.zeros(len(X))
    for _ in range(12):
        z = X[:, 2] + in_
        near = tree.query_ball_point(X[:, :2], 0.011)
        most = np.array([hands[i, 2].min() if i else 9.0 for i in near]) - 0.005
        go = np.where((z > 0.05) & (z > most) & (z < most + 0.060), most - z, 0)
        in_ = wear.eased((in_ + go)[:, None], links, 2)[:, 0]
    print('PRESSED BY HER HANDS', int((in_ < -0.001).sum()), 'at most', round(float(-in_.min()), 4), 'left', round(float(-go.min()), 4))
    return np.outer(in_, [0, 0, 1])


def main(body, tunic, veil):
    b, t, v = np.load(body), dict(np.load(tunic)), dict(np.load(veil))
    names = [str(n) for n in b['names']]
    P = apart(v['P'], wear.tris(v['Q']), np.column_stack([v['on'], np.zeros(len(v['on']))]), rounds=250, step=0.004, say='veil')
    np.savez_compressed(veil, **{**v, 'P': P})
    links, hands = wear.edges(t['quads']), b['V'][:13380][b['W'][:13380][:, [names.index('hand.L'), names.index('hand.R')]].sum(1) > 0.4]
    X = wear.eased(t['X'], links, 10)                        # as shape.py will have it
    Y = X + pressed(X, links, hands)
    off = apart(Y, wear.tris(t['quads']), t['rest'] * [1, 1, 5.0], rounds=200, step=0.003, say='tunic') - X
    np.savez_compressed(tunic, **{**t, 'X': t['X'] + off, 'act': t['act'] + off})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
