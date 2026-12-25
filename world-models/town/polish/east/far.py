# Where few go: at the end of the flagged way, in the south wall's arch, a muse on a base with an altar before her; in the next arch the carter's wheels and
# jars; and in the north wall another muse, whom somebody still brings flowers. What stands there is made elsewhere and laid once more here.
import numpy as np

import tkit
from polish import square
from polish.east import kit, odeon, seats, water, yards
from tkit import geo, place, rot, shift

lay, size, made = kit.lay, kit.size, kit.made


def base():
    """A pedestal 0.92 high with a moulded foot and cap."""
    from polish.east.clock import moulded
    return kit.fine(geo(moulded(0.66, 0.60, 0.92)), 8.0)


def muse(m, M, seed):
    from districts import east_stage
    lay(m, 'stone-travertine', made('far-base', base), [M])
    lay(m, 'stone-marble', east_stage.once('muse', east_stage.muse), [M @ shift(0, 0.92, 0) @ rot('y', 14 - 30 * seed) @ size(1.18)])
    water.moss(m, [(M @ shift(0.30, 0.02, 0.28), 0.10, 0.05), (M @ shift(-0.33, 0.02, 0.20), 0.07, 0.04), (M @ shift(-0.28, 0.93, 0.24), 0.05, 0.03)], 'muse%d' % seed)
    kit.bracket(m, M @ shift(0, 0, -0.42), 1.05, 3.05, 0.62, 200.0)
    kit.footed(m, [(M[0, 3], M[2, 3], 0.36, 0.34, 0)])


def far():
    m = tkit.Model('east-far')
    S = place(41.4, -0.03, 150.72, 180)
    muse(m, S, 0)
    A = S @ shift(-0.10, 0, 1.05)
    for g, mat in zip(odeon.altar(), ('stone-marble', 'stone-leaf-box', 'stone-paint-red', 'stone-bronze')):
        lay(m, mat, g, [A @ size(1.35)])
    odeon.fire(m, A @ shift(0, 0.67, 0) @ size(1.3), 0.11, 0.22, ('night',), 9)
    glass, flame = seats.tealight()
    cups = [S @ shift(0.42 * np.sin(k * 1.1 - 1.6), 0, 0.72 + 0.16 * np.cos(2.0 * k)) for k in range(5)]
    lay(m, 'lit-phial-magenta', glass, cups[::2], 'night')
    lay(m, 'lit-phial-amber', glass, cups[1::2], 'night')
    lay(m, 'lit-ember', flame, cups, 'night')
    kit.footed(m, [(41.5, 149.67, 0.24, 0.24, 0)])
    W = place(34.3, -0.03, 151.10, 180)
    for x, out, tilt, spokes, lost in ((-1.25, 0.56, 14, 8, (3,)), (-0.55, 0.56, 19, 8, ()), (0.9, 0.42, 16, 8, (1, 2))):
        yards.wheel_at(m, W @ shift(x, 0, 0.22) @ rot('x', -tilt) @ shift(0, out, 0) @ rot('x', 90), spokes, 'stone-wood-grey', lost, out)
    yards.crate_at(m, W @ place(1.72, 0, 0.42, 12))
    for x, z, k, q in ((0.25, 0.42, 'gaul', 1.2), (0.02, 0.74, 'oil', 0.9)):
        square.set_jar(m, k, *(W @ np.array([x, 0, z, 1]))[[0, 2]], -0.07, q, 40 * x, shut='cloth')
    kit.bracket(m, W @ shift(0, 0, 0.0), 0.0, 3.05, 0.55, 160.0)
    kit.footed(m, [(34.3, 150.72, 1.9, 0.35, 0)])
    N = place(42.9, -0.03, -32.72, 0)
    muse(m, N, 1)
    return m
