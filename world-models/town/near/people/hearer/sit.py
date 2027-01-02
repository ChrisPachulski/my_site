# The hearer's tunic, let down over him as he stands and sits down: tunic.py's own, but the bench comes in under him as his thighs come up, and sweeps the cloth behind him forward, as one who sits down does with a hand.
#   python3.11 people/hearer/sit.py -- MAKEHUMAN FIGURE.json OUT.npz MESH_MM      run from near/, as tunic.py is
# His feet stay at the height of his hips less his legs, as in the town's own figures: it is the ground that comes up. Heights here are over y 0 of his frame, "lift" in FIGURE.json under the town's.
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import tunic                                                 # noqa: E402
import numpy as np                                           # noqa: E402

from solid import box                                        # noqa: E402

at = sys.argv.index('--')
fig = json.load(open(sys.argv[at + 2]))
# the slab of polish/square.py's bench as it stands in the town (layout.py): its middle, half its length and breadth, its under and upper side
PLACE, HALF, HIGH = (-7.5, 55.0), (0.91, 0.22), (0.42, 0.526)
ROUND, GAP = 0.030, 0.020                                               # its edge; what the cloth has between the stone and his flesh, which the stone flattens
IN, UP = 50, 26                                                         # how many frames it takes to come in, and then to rise against him
FROM = 30 + round(0.6 * fig['person']['clothes']['tunic']['lowered'])   # the frame in which it starts: his thighs are up
BACK, UNDER = 0.55, 0.060                                               # from how far behind, and how far under its place

(x, z), lift = fig['at'], fig['lift']
left, ahead = -(PLACE[1] - z), PLACE[0] - x                  # he looks along the town's x
V0, T0 = box((left - HALF[0], HIGH[0] - lift, ahead - HALF[1]), (left + HALF[0], HIGH[1] - lift, ahead + HALF[1]), ROUND)
TOP, EDGE = HIGH[1] - lift, ahead + HALF[1]
plain = tunic.cloth.Sheet


def pressed(V, off):
    """His flesh, flat where the stone is under it: no lower than its top, and round its edge."""
    past = np.clip(V[:, 2] - (EDGE + off[2] - ROUND), 0, None)
    floor = TOP + off[1] + GAP - (ROUND - np.sqrt(np.clip(ROUND ** 2 - past ** 2, 0, None)))
    on = (past < ROUND) & (V[:, 2] > ahead - HALF[1] + off[2]) & (V[:, 1] > HIGH[0] - lift + off[1])
    V = V.copy()
    V[on, 1] = np.maximum(V[on, 1], floor[on])
    return V


class Seated(plain):
    """A sheet that falls on the bench as well as on him."""
    gone = 0

    def run(self, frames, collider, *a, **k):
        begun = self.gone
        self.gone += frames

        def both(f):
            V, T = collider(f)
            f += begun
            off = np.array([0, -UNDER * (1 - float(tunic.smooth(f, FROM + IN, FROM + IN + UP))), -BACK * (1 - float(tunic.smooth(f, FROM, FROM + IN)))])
            return np.concatenate([pressed(V, off), V0 + off]), np.concatenate([T, T0 + len(V)])
        return super().run(frames, both, *a, **k)


tunic.cloth.Sheet = Seated
print('BENCH top', round(TOP, 3), 'from', V0.min(0).round(3), 'to', V0.max(0).round(3))
tunic.main(*sys.argv[at + 1:])
if sys.argv[at + 4] != '0':
    done = dict(np.load(sys.argv[at + 3], allow_pickle=True))
    np.savez_compressed(sys.argv[at + 3], **{**done, 'stone': V0, 'faces': T0})
