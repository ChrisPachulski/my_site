# Her head cloth as it lies with the jar set down on it: veil.py's fall, and the jar let down onto her shoulder while it falls.
#   python3.11 people/water/drape.py -- FIGURE.json BODY.npz OUT.npz      run from near/, as veil.py is
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
import veil                                                  # noqa: E402  (first: it stands in for Blender)
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402
import jar                                                   # noqa: E402
import wear                                                  # noqa: E402

UNDER = 0.020                                                # tunic and cloth between her shoulder and its foot


def main(figure, body_, out):
    fig, b = json.load(open(figure)), dict(np.load(body_))
    skin = b['V'][:13380]
    clad = skin + wear.normals(skin, wear.tris(b['F'])) * 0.004
    M = jar.stands(fig, clad, UNDER)
    V, T, _, _ = jar.jar(24, 28)
    V = V @ M[:3, :3].T + M[:3, 3]
    head = b['W'][:13380, [str(n) for n in b['names']].index('head')] > 0.6
    from scipy.spatial import cKDTree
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
    veil.main(figure, body_, out)
    d = dict(np.load(out))
    np.savez_compressed(out, **d, jar=M)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
