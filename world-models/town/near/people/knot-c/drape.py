# Her head cloth as it fell, over the tunic that fell before it, and the tunic held by her girdle and pressed in under both. After near-water's drape.py, without a jar.
#   python3.11 people/knot-c/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
import veil                                                  # noqa: E402  (first: it stands in for Blender)
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

import cloth                                                 # noqa: E402
import girdle                                                # noqa: E402
import wear                                                  # noqa: E402

plain = cloth.Sheet


class Soft(plain):
    """Worn thin and soft with washing: at veil.py's own stiffness it stands off her shoulders like a tent."""
    def __init__(self, *a, **k):
        super().__init__(*a, **{**k, 'weight': 0.21, 'bend': 0.6e-5})

    def run(self, *a, **k):
        return super().run(*a, **{**k, 'thick': 0.0105})      # where it folds over, its layers stay so far apart that they do not cross when there are fewer corners to them


def main(figure, body_, tunic, out):
    b = dict(np.load(body_))
    skin, names, E = b['V'][:13380], [str(n) for n in b['names']], wear.edges(b['F'])
    t = dict(np.load(tunic))
    t['X'] = t.get('loose', t['X'])                          # as it fell
    links = wear.edges(t['quads'])
    size = b['J'][[str(n) for n in b['jnames']].index('head')][1] / 1.60
    bare = (1 - b['W'][:13380][:, [names.index('head'), names.index('neck')]].sum(1)).clip(0, 1)
    X = wear.eased(t['X'], links, 8)
    X = girdle.held_up(X, t['ids'], float(t['h']), json.loads(str(t['cut']))['at'], links)
    t['X'] = X
    N, high = wear.normals(skin, wear.tris(b['F'])), np.zeros(len(skin))
    for i, q in enumerate(cKDTree(X).query_ball_point(skin, 0.060)):      # one closed skin to fall on: her body, as high as the tunic lies on it
        if q and bare[i] > 0 and skin[i, 1] > 0.60 * size:
            d = X[q] - skin[i]
            up = d @ N[i]
            up = up[(up > 0) & (np.linalg.norm(d - up[:, None] * N[i], axis=1) < 0.012)]
            high[i] = up.max() if len(up) else 0
    for _ in range(3):
        high = np.maximum(high, wear.eased(high[:, None], E, 4)[:, 0])
    print('TUNIC lies', np.percentile(high[high > 0], [50, 90, 100]).round(3))
    b['V'] = b['V'].copy()
    b['V'][:13380] += N * ((np.maximum(high, 0.006) - 0.022 * size) * bare)[:, None]
    slim = out.replace('.npz', '-on.npz')
    np.savez_compressed(slim, **b)
    cloth.Sheet = Soft
    veil.main(figure, slim, out)
    d = dict(np.load(out))
    e, up = wear.edges(d['Q']), np.zeros_like(d['P'])
    for _ in range(6):                                        # where her own shoulder still comes through the cloth, the cloth is lifted off it
        far, i = cKDTree(skin).query(d['P'] + up)
        go = np.where((far < 0.030) & (bare[i] > 0), np.maximum(0.008 - ((d['P'] + up - skin[i]) * N[i]).sum(1), 0), 0)
        up = wear.eased(up + N[i] * go[:, None], e, 2)
    d['P'] = d['P'] + up
    np.savez_compressed(out, **d)
    P, X, at = d['P'], t['X'], json.loads(str(t['cut']))['at']
    NP, mid = wear.normals(P, wear.tris(d['Q'])), (0.0, float(X[np.abs(X[:, 1] - at) < 0.02][:, 2].mean()))
    in_ = girdle.drawn(X, mid, at) - X
    for _ in range(8):
        far, i = cKDTree(P).query(X + in_)
        go = np.where((X[:, 1] > 0.80 * size) & (far < 0.050), np.maximum(((X + in_ - P[i]) * NP[i]).sum(1) + 0.006, 0), 0)
        in_ = wear.eased(in_ - NP[i] * go[:, None], links, 1)
    bodys = np.flatnonzero(bare > 0.5)
    for _ in range(8):                                        # and nowhere into her
        far, i = cKDTree(skin[bodys]).query(X + in_)
        i = bodys[i]
        out_ = np.where(far < 0.030, np.maximum(0.006 - ((X + in_ - skin[i]) * N[i]).sum(1), 0), 0)
        in_ = in_ + wear.eased(N[i] * out_[:, None], links, 1)
    print('IN HER', int((out_ > 0.004).sum()))
    print('PRESSED', int((np.linalg.norm(in_, axis=1) > 0.001).sum()), 'at most', np.linalg.norm(in_, axis=1).max().round(4), 'LIFTED at most', np.linalg.norm(up, axis=1).max().round(4))
    np.savez_compressed(tunic, **{**t, 'loose': X, 'X': X + in_, 'act': t['act'] + in_})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
