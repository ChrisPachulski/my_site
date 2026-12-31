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

import clay                                                  # noqa: E402
import jar                                                   # noqa: E402
import wear                                                  # noqa: E402
from paint import PX, opened, saved                          # noqa: E402
from shape import SHEET, SIDE                                # noqa: E402

CLAY = 7                                                     # near.js: its gloss is in the picture
AT, SIZE = (SIDE + 0.015, 0.020), (0.770, 1.290)             # its place on the cloths' sheet, metres: it lies on its side there, the way round it goes down the sheet


def main(figure, body_, veil_, shape_, sheets):
    b, s = np.load(body_), dict(np.load(shape_))
    M = np.load(veil_)['jar']
    names = [str(n) for n in b['names']]
    V, T, uv, N = jar.jar()
    p = wear.Piece(V @ M[:3, :3].T + M[:3, 3], T, np.array(AT) + uv[:, ::-1] * SIZE, N @ M[:3, :3].T, np.tile(np.eye(len(names))[names.index('chest')], (len(V), 1)), CLAY)
    mine = [n for n in ('tunic', 'mantle', 'sandalL', 'sandalR') if n + '.V' in s]
    all_ = wear.tree((b['V'][:13380], b['F']), (p.V, p.T), *[(s[n + '.V'], s[n + '.T']) for n in mine])
    p.open = np.maximum(wear.sky(all_, p.V, p.N, 40, 0.4, 0.004), 0.05)
    for n in mine[:2]:
        s[n + '.open'] = np.maximum(wear.sky(all_, s[n + '.V'], s[n + '.N'], 40, 0.4, 0.006), 0.05)
    s.update({f'roll.{k}': getattr(p, k) for k in ('V', 'T', 'uv', 'N', 'W', 'kind', 'open')})
    np.savez_compressed(shape_, **s)
    k = PX / SHEET[0]
    h, w = round(SIZE[0] * k), round(SIZE[1] * k)
    c, high, gloss, (across, down) = clay.painted(w, h)
    near = 8                                                  # it goes on round its seam a little way on both sides, and past its ends, or the leather beside it shows as a line
    wide = np.pad(high, ((near, near), (0, 0)), 'edge')
    wide = np.pad(wide, ((0, 0), (near, near)), 'wrap')
    gy, gx = np.gradient(wide)
    gx = gx / np.pad(np.broadcast_to(across, (h, 1)), ((near, near), (0, 0)), 'edge')
    gy = gy / np.pad(np.broadcast_to(down, (h, 1)), ((near, near), (0, 0)), 'edge')
    pad = lambda A: np.pad(np.pad(A, ((near, near), (0, 0), (0, 0)), 'edge'), ((0, 0), (near, near), (0, 0)), 'wrap')      # noqa: E731
    lean = np.dstack([0.5 - 0.5 * gy.clip(-0.8, 0.8), 0.5 - 0.5 * gx.clip(-0.8, 0.8), pad(gloss[..., None])[..., 0]])
    col = opened(sheets + '/cloth.png')[..., :3]
    y0, x0 = round(AT[1] * k) - near, round(AT[0] * k) - near
    r = (slice(y0, y0 + w + 2 * near), slice(x0, x0 + h + 2 * near))
    col[r] = pad(c).transpose(1, 0, 2)
    saved(col, sheets + '/cloth.png')
    n = np.dstack([np.full(col.shape[:2], 0.5)] * 2 + [np.ones(col.shape[:2])])
    n[r] = lean.transpose(1, 0, 2)
    saved(n, sheets + '/cloth-n.png')
    print('JAR', len(p.T), 'triangles')


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
