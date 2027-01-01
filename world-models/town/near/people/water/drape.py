# Her head cloth as it lies with the jar set down on it: veil.py's fall, and the jar let down onto her shoulder while it falls.
#   python3.11 people/water/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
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
import jar                                                   # noqa: E402
import wear                                                  # noqa: E402

UNDER = 0.007                                                # how far over the tunic its foot stays: the cloth is between


def main(figure, body_, tunic, out):
    fig, b = json.load(open(figure)), dict(np.load(body_))
    skin = b['V'][:13380]
    names = [str(n) for n in b['names']]
    t = dict(np.load(tunic))
    t['X'] = t.get('loose', t['X'])                          # as it fell, before it was pressed under the cloth below
    X = wear.eased(t['X'], wear.edges(t['quads']), 8)
    # where the hem has turned up over her foot it is let down again: eased with what is round it
    E = wear.edges(t['quads'])
    curl = ((X[:, 1] < 0.16) & (np.abs(wear.normals(X, wear.tris(t['quads']))[:, 1]) > 0.55)).astype(float)
    near = cKDTree(X[curl > 0]).query(X)[0] if curl.any() else np.full(len(X), 9.0)
    much = (wear.smooth(near, 0.060, 0.015) * wear.smooth(X[:, 1], 0.24, 0.14))[:, None]
    for _ in range(60):
        X = X + much * (wear.eased(X, E, 1) - X)
    print('HEM turned up', int(curl.sum()), 'corners')
    M = jar.stands(fig, np.concatenate([skin, X]), UNDER)
    # it falls on one closed skin, her body as high as the tunic lies on it: the tunic's own folds have faces that look inward, and they flung it about.
    # veil.py makes the body thicker for a tunic it does not know; that much is taken off again
    size = b['J'][[str(n) for n in b['jnames']].index('head')][1] / 1.60
    bare = (1 - b['W'][:13380][:, [names.index('head'), names.index('neck')]].sum(1)).clip(0, 1)
    N, high = wear.normals(skin, wear.tris(b['F'])), np.zeros(len(skin))
    for i, q in enumerate(cKDTree(X).query_ball_point(skin, 0.060)):
        if q and bare[i] > 0 and skin[i, 1] > 0.60 * size:
            d = X[q] - skin[i]
            up = d @ N[i]
            up = up[(up > 0) & (np.linalg.norm(d - up[:, None] * N[i], axis=1) < 0.012)]
            high[i] = up.max() if len(up) else 0
    for _ in range(3):
        high = np.maximum(high, wear.eased(high[:, None], wear.edges(b['F']), 4)[:, 0])
    print('TUNIC lies', np.percentile(high[high > 0], [50, 90, 100]).round(3))
    b['V'] = b['V'].copy()
    b['V'][:13380] += N * ((np.maximum(high, 0.006) - 0.022 * size) * bare)[:, None]
    slim = out.replace('.npz', '-on.npz')
    np.savez_compressed(slim, **b)
    V, T, _, _ = jar.jar(24, 28)
    V = V @ M[:3, :3].T + M[:3, 3]
    head = b['W'][:13380, names.index('head')] > 0.6
    print('JAR to her head', round(float(cKDTree(skin[head]).query(V)[0].min()), 3))
    away = np.array([0.10, 0.30, 0.0])
    plain, seen = cloth.Sheet, [0]

    class Under(plain):
        def __init__(self, *a, **k):                         # worn thin and soft with washing: at veil.py's own stiffness it stood off her shoulder like a tent
            super().__init__(*a, **{**k, 'weight': 0.21, 'bend': 0.6e-5})

        def run(self, frames, collider, pins=None, **k):
            first = seen[0]
            seen[0] += 1

            def both(f):
                P, F = collider(f)
                t = {0: 0.0, 1: min(1.0, f / 80)}.get(first, 1.0)      # over her first, then down onto her, then it stays
                t = t * t * (3 - 2 * t)
                return np.concatenate([P, V + away * (1 - t)]), np.concatenate([F, T + len(P)])
            return super().run(frames, both, pins, **k)
    cloth.Sheet = Under
    veil.main(figure, slim, out)
    d = dict(np.load(out))
    # where her own shoulder still comes through the cloth, the cloth is lifted off it
    e, NS, up = wear.edges(d['Q']), N, np.zeros_like(d['P'])
    for _ in range(6):
        far, i = cKDTree(skin).query(d['P'] + up)
        go = np.where((far < 0.030) & (bare[i] > 0), np.maximum(0.008 - ((d['P'] + up - skin[i]) * NS[i]).sum(1), 0), 0)
        up = wear.eased(up + NS[i] * go[:, None], e, 2)
    print('LIFTED', int((np.linalg.norm(up, axis=1) > 0.001).sum()), 'at most', np.linalg.norm(up, axis=1).max().round(4))
    d['P'] = d['P'] + up
    np.savez_compressed(out, **d, jar=M)
    # the tunic is drawn in under her girdle, and where it still comes through the cloth it is pressed in under that
    P, N, X, at = d['P'], wear.normals(d['P'], wear.tris(d['Q'])), t['X'], json.loads(str(t['cut']))['at']
    mid = (0.0, float(X[np.abs(X[:, 1] - at) < 0.02][:, 2].mean()))
    hand = skin[b['W'][:13380][:, [names.index('hand.R'), names.index('forearm.R')]].sum(1) > 0.9]
    hers = b['W'][:13380][:, [names.index(n) for n in ('pelvis', 'spine', 'chest')]].sum(1) > 0.9
    trunk = skin[hers]
    lines = girdle.windings(X, mid, at, trunk)
    Y, much = X, wear.smooth(cKDTree(hand).query(X)[0], 0.075, 0.035)[:, None]      # a fold as deep as a pocket by her thumb: eased, or one saw into it
    for _ in range(50):
        Y = Y + much * (wear.eased(Y, E, 1) - Y)
    in_ = girdle.beneath(girdle.drawn(Y, mid, lines, t['rest'][:, 1] + fig['person']['clothes']['tunic']['belt']), hand, mid, 0.021) - X
    for _ in range(3):                                        # but not into her: what lay under her skin by the thumb was left out as unseen, and the tunic had a hole there
        far, i = cKDTree(trunk).query(X + in_)
        go = np.where((much[:, 0] > 0) & (X[:, 1] > at + 0.040) & (far < 0.040), np.maximum(0.003 - ((X + in_ - trunk[i]) * NS[hers][i]).sum(1), 0), 0)
        in_ = in_ + NS[hers][i] * go[:, None]
    in_ = np.where(np.linalg.norm(in_, axis=1, keepdims=True) > 0.001, in_, wear.eased(in_, wear.edges(t['quads']), 4))
    for _ in range(8):
        far, i = cKDTree(P).query(X + in_)
        go = np.where((X[:, 1] > 0.80 * size) & (far < 0.050), np.maximum(((X + in_ - P[i]) * N[i]).sum(1) + 0.006, 0), 0)
        in_ = wear.eased(in_ - N[i] * go[:, None], wear.edges(t['quads']), 2)
    low = P[P[:, 1] < 1.32 * size]                            # and behind her, down in the cloth's folds, by how far out it hangs
    in_ = girdle.beneath(X + in_, low, mid, 0.014) - X
    print('PRESSED', int((np.linalg.norm(in_, axis=1) > 0.001).sum()), 'at most', np.linalg.norm(in_, axis=1).max().round(4))
    np.savez_compressed(tunic, **{**t, 'loose': X, 'X': X + in_, 'act': t['act'] + in_})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
