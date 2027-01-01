# On the wheelwright's right the blouse of his tunic lay in the strap of his belt, a little before it here and a little behind it there, and its edge was ragged. There it goes in behind the strap, and
# the belt's upper edge is the line one sees; on his left, where it hangs well over the belt, it is left as it fell.
#   blender --background --factory-startup --python people/mouth-b/tucked.py -- TUNIC.npz APRON.npz OUT.npz      after the apron has fallen; done again it begins from the cloth as it fell
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                           # noqa: E402

import gear                                                  # noqa: E402
import wear                                                  # noqa: E402
from wear import smooth                                      # noqa: E402

SIDE = ((-222, -206), (-38, -52))                            # degrees round him from the front, his right below nought: from beside the left shoulder strap, over his back, to the apron; where it begins and is whole, at both ends
UNDER, SLOPE = 0.0015, 1.4                                   # metres behind what the strap is drawn round; and how fast the cloth may come out above and below it
WIDE = 0.235                                                 # no sleeve is so near his middle


def main(tunic_, apron_, out):
    t, a = dict(np.load(tunic_)), np.load(apron_)
    fell, act, tie, links = t.get('fell', t['X']), t.get('fell_act', t['act']), float(a['at']), wear.edges(t['quads'])
    seen = lambda X: wear.eased(X, links, 10)                # as shape.py has it before anything is made of it      # noqa: E731
    X = was = seen(fell)
    deg, far, mid = gear.girdle(np.concatenate([X[np.abs(X[:, 0]) < WIDE], a['X']]), tie)
    d, r = np.degrees(np.arctan2(X[:, 0] - mid[0], X[:, 2] - mid[1])), np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[1])
    edge = tie - 0.010 * np.cos(np.radians(d)) + 0.020       # the strap's upper edge, as gear.belt() lays it
    most = np.interp(d, deg, far, period=360) - UNDER + SLOPE * np.maximum(np.maximum(X[:, 1] - edge, edge - 0.040 - X[:, 1]), 0)
    turn = np.where(d > 90, d - 360, d)
    here = smooth(turn, *SIDE[0]) * smooth(turn, *SIDE[1]) * (np.abs(X[:, 0]) < WIDE) * (X[:, 1] < edge + 0.040) * (X[:, 1] > tie - 0.06)
    go = np.maximum(r - most, 0) * here
    X = X.copy()
    X[:, [0, 2]] -= (X[:, [0, 2]] - mid) * (go / r)[:, None]
    new = fell + X - was
    for _ in range(40):                                       # shape.py smooths the cloth: laid so that after that it lies where it should
        new += (X - seen(new)) * 0.8
    print('TUCKED', int((go > 0.001).sum()), 'corners, at most', go.max().round(4), 'and after the smoothing it is off by', np.linalg.norm(seen(new) - X, axis=1).max().round(4))
    np.savez_compressed(out, **{**t, 'X': new, 'act': act + new - fell, 'fell': fell, 'fell_act': act, 'girt': was[np.abs(was[:, 1] - tie) < 0.03]})      # girt: what his belt was drawn round, and it stays there


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
