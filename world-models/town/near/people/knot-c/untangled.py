# Her two cloths taken out of themselves where a fold of theirs went through another as they fell (apart.py), before shape.py thins them: seen from near such a place has teeth.
# And the tunic pressed in behind her hands and forearms, which were elsewhere when it fell: a finger and the right wrist came through its pouch.
#   blender --background --factory-startup --python people/knot-c/untangled.py -- BODY.npz TUNIC.npz VEIL.npz      writes both cloths again
import json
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

SOFT = 0.020                                                 # metres before an arm in which the layers of a pouch are drawn together


def pressed(X, links, arms, free):
    """Nothing of the cloth is before an arm or a hand that lies before it: seen from the middle of her, 8 mm behind it, and evenly in round there. free: which corners may be moved; a sleeve is not."""
    mid = np.array([0, float(X[np.abs(X[:, 1] - 1.0) < 0.05][:, 2].mean())])
    out = lambda P: P[:, [0, 2]] - mid                       # noqa: E731
    round_ = lambda P: np.column_stack([np.arctan2(*out(P).T) * 0.20, P[:, 1]])      # noqa: E731      a place on a drum of her girth
    far, reach = np.linalg.norm(out(X), axis=1), np.linalg.norm(out(arms), axis=1)
    near = cKDTree(round_(arms)).query_ball_point(round_(X), 0.010)
    most = np.array([reach[i].min() if i else 9.0 for i in near]) - 0.008
    over = np.maximum(far - most + SOFT, 0) * (far < most + 0.110) * free
    want = -(over - SOFT * (1 - np.exp(-over / SOFT)))       # what lay behind something lies behind it still: its layers come closer, none goes past another
    in_ = want.copy()
    for _ in range(25):                                       # and the cloth round about goes in with it
        in_ = np.minimum(wear.eased(in_[:, None], links, 1)[:, 0] * free, want)
    print('PRESSED BY HER ARMS', int((in_ < -0.001).sum()), 'at most', round(float(-in_.min()), 4))
    way = out(X) / np.maximum(far, 1e-6)[:, None]
    return np.column_stack([way[:, 0] * in_, 0 * in_, way[:, 1] * in_])


def main(body, tunic, veil):
    b, t, v = np.load(body), dict(np.load(tunic)), dict(np.load(veil))
    names = [str(n) for n in b['names']]
    P = apart(v['P'], wear.tris(v['Q']), np.column_stack([v['on'], np.zeros(len(v['on']))]), rounds=250, step=0.004, say='veil')
    np.savez_compressed(veil, **{**v, 'P': P})
    links, who = wear.edges(t['quads']), b['W'][:13380]
    on = who[:, [names.index(n + s) for n in ('hand.', 'forearm.') for s in 'LR']].sum(1) > 0.6
    F = b['F'][(b['F'] < 13380).all(1)]
    Q = b['V'][F[on[F].all(1)]]
    g = np.linspace(0, 1, 5)
    arms = np.concatenate([(Q[:, 0] * (1 - p) + Q[:, 1] * p) * (1 - q) + (Q[:, 3] * (1 - p) + Q[:, 2] * p) * q for p in g for q in g])      # closer set than its own corners, which are as far apart as the cloth is fine
    free = -t['rest'][:, 1] > json.loads(str(t['cut']))['deep'] + 0.02
    X = wear.eased(t['X'], links, 10)                        # as shape.py will have it
    Y = X + pressed(X, links, arms, free)
    off = apart(Y, wear.tris(t['quads']), t['rest'] * [1, 1, 5.0], rounds=200, step=0.003, say='tunic') - X
    np.savez_compressed(tunic, **{**t, 'X': t['X'] + off, 'act': t['act'] + off})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
