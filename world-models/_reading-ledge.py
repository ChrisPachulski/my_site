"""A ledge of the reading room (station writing, src/world/stations/writing.js): the stone shelf four
covers stand on, a stop rail at each cover's foot, a stepped underside the warm reading strip tucks
in front of, and a stepped corbel at each end. One model, both ledges. Local frame: y = 0 the ledge
top, z = 0 the dark panel's face, +z out."""

###############
# Setup
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

HALF = 2.455                                    # four covers 1.15 with 0.05 gaps, plus 0.08 each end (writing.js)
DEPTH, THICK = 0.17, 0.06                       # LEDGE.d, LEDGE.t
COVERS = (-1.8, -0.6, 0.6, 1.8)                 # the covers' centres
RAIL_H, RAIL_Z0, RAIL_Z1 = 0.012, 0.112, 0.126  # in front of a cover's foot (its front at z 0.1025)
CORBEL_X = 2.42


###############
# The ledge
def corbel(x: float) -> list:
    """A two-step corbel under the ledge, centred on x."""
    return [kit.block(x - 0.03, x + 0.03, -0.14, -0.058, -0.01, 0.15, bevel=0.004),
            kit.block(x - 0.026, x + 0.026, -0.25, -0.138, -0.01, 0.09, bevel=0.004)]


def build(prop: kit.Prop) -> None:
    """The shelf, its underside step, the rails and the end corbels."""
    prop.add('stone-trim', kit.dice(kit.block(-HALF, HALF, -THICK, 0.0, -0.01, DEPTH, bevel=0.006), 0.15))
    prop.add('stone-trim', kit.dice(kit.block(-2.4, 2.4, -0.082, -0.058, -0.01, 0.10, bevel=0.004), 0.15))
    for x in COVERS:
        prop.add('stone-trim', kit.block(x - 0.55, x + 0.55, -0.003, RAIL_H, RAIL_Z0, RAIL_Z1, bevel=0.003))
    for side in (-1, 1):
        for piece in corbel(side * CORBEL_X):
            prop.add('stone-trim', piece)


###############
# Build
kit.run('reading-ledge', build, ['stone-trim'],
        views={'front': ((1.2, 0.3, 2.4), (1.4, -0.05, 0), 40), 'end': ((3.2, -0.5, 1.2), (2.2, -0.1, 0), 40)},
        shade={'rays': 24, 'reach': 0.2, 'floor': 0, 'ground': False})
