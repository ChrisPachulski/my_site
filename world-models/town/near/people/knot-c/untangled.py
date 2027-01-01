# Her two cloths taken out of themselves where a fold of theirs went through another as they fell (apart.py), before shape.py thins them: seen from near such a place has teeth.
#   blender --background --factory-startup --python people/knot-c/untangled.py -- TUNIC.npz VEIL.npz      writes both again
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

import wear                                                  # noqa: E402
from apart import apart                                      # noqa: E402


def main(tunic, veil):
    t, v = dict(np.load(tunic)), dict(np.load(veil))
    P = apart(v['P'], wear.tris(v['Q']), np.column_stack([v['on'], np.zeros(len(v['on']))]), rounds=250, step=0.004, say='veil')
    np.savez_compressed(veil, **{**v, 'P': P})
    X = wear.eased(t['X'], wear.edges(t['quads']), 10)       # as shape.py will have it
    off = apart(X, wear.tris(t['quads']), t['rest'] * [1, 1, 5.0], rounds=200, step=0.003, say='tunic') - X
    np.savez_compressed(tunic, **{**t, 'X': t['X'] + off, 'act': t['act'] + off})


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
