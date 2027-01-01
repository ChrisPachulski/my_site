# The reader's cloak: mantle.py's own, but the open book he holds is there as it falls, so its folds go between the book and him and not through the sheet.
#   python3.11 people/reader/cloak.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz MESH_MM      run from near/, as mantle.py is
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import mantle                                                # noqa: E402
import numpy as np                                           # noqa: E402

from solid import box                                        # noqa: E402

TALL, SPARE, DEEP = 0.236, 0.022, 0.024                      # the sheet from edge to edge (own.py), how far the rolls go beyond the middles of his fists, and half the book's depth
COMES, FROM, MANY = 0.30, 45, 80                             # it comes up to him from before him: how far, from which frame, in how many
unit = lambda v: v / np.linalg.norm(v)                       # noqa: E731


def book(J):
    """(V, triangles) of a slab where his book will be."""
    fist = {s: np.mean([J[f'finger{f}-2.{s}'] for f in (2, 3, 4, 5)], 0) for s in 'LR'}
    up = unit(sum(unit(J['finger2-2.' + s] - J['finger5-2.' + s]) for s in 'LR'))
    side = fist['L'] - fist['R']
    side = unit(side - up * (side @ up))
    half = np.array([np.linalg.norm(fist['L'] - fist['R']) / 2 + SPARE, TALL / 2, DEEP])
    V, T = box(-half, half, 0.012)
    print('BOOK stands', up.round(2), 'middle', ((fist['L'] + fist['R']) / 2).round(3), 'half', half.round(3))
    return (fist['L'] + fist['R']) / 2 + V @ np.stack([side, up, np.cross(side, up)]), T


b = np.load(sys.argv[sys.argv.index('--') + 2])
V0, T0 = book(dict(zip([str(j) for j in b['jnames']], b['J'])))
plain = mantle.cloth.Sheet


class Besides(plain):
    """A sheet that falls on the book as well as on him."""
    gone = 0

    def run(self, frames, collider, *a, **k):
        begun = self.gone
        self.gone += frames

        def both(f):
            V, T = collider(f)
            off = COMES * (1 - float(mantle.smooth(begun + f, FROM, FROM + MANY)))
            return np.concatenate([V, V0 + [0, 0, off]]), np.concatenate([T, T0 + len(V)])
        return super().run(frames, both, *a, **k)


mantle.cloth.Sheet = Besides
mantle.main(*sys.argv[sys.argv.index('--') + 1:])
