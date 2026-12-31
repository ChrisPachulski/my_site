# The jar put to her clothes: takes what plain.py has written and writes it again with the jar in it.
#   blender --background --factory-startup --python people/water/things.py -- FIGURE.json BODY.npz VEIL.npz SHAPE.npz SHEETS      run from near/
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

import jar                                                   # noqa: E402
import wear                                                  # noqa: E402
from paint import PX, grain, opened, rgb, saved              # noqa: E402
from shape import ROLL, SHEET, SIDE                          # noqa: E402

AT, SIZE = (SIDE + 0.005, 0.010), (0.790, 0.560)             # its place on the cloths' sheet, metres


def main(figure, body_, veil_, shape_, sheets):
    b, s = np.load(body_), dict(np.load(shape_))
    M = np.load(veil_)['jar']
    names = [str(n) for n in b['names']]
    V, T, uv, N = jar.jar()
    p = wear.Piece(V @ M[:3, :3].T + M[:3, 3], T, np.array(AT) + uv * SIZE, N @ M[:3, :3].T, np.tile(np.eye(len(names))[names.index('chest')], (len(V), 1)), ROLL)
    mine = [n for n in ('tunic', 'mantle', 'sandalL', 'sandalR') if n + '.V' in s]
    all_ = wear.tree((b['V'][:13380], b['F']), (p.V, p.T), *[(s[n + '.V'], s[n + '.T']) for n in mine])
    p.open = np.maximum(wear.sky(all_, p.V, p.N, 40, 0.4, 0.004), 0.05)
    for n in mine[:2]:
        s[n + '.open'] = np.maximum(wear.sky(all_, s[n + '.V'], s[n + '.N'], 40, 0.4, 0.006), 0.05)
    s.update({f'roll.{k}': getattr(p, k) for k in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')})
    np.savez_compressed(shape_, **s)
    col = opened(sheets + '/cloth.png')[..., :3]
    k = PX / SHEET[0]
    r = tuple(slice(int(a * k), int((a + z) * k) + 1) for a, z in zip(AT[::-1], SIZE[::-1]))
    col[r] = rgb('#a5a5a5' if os.environ.get('GREY') else '#b5714a') * (1 + 0.05 * grain(col[r].shape[:2], 1.0, seed=9))[..., None]
    saved(col, sheets + '/cloth.png')
    print('JAR', len(p.T), 'triangles')


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
