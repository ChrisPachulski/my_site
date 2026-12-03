"""The end of a vault rack (station projects): the last 5 cm of its ledge with the underside step,
and a low stepped stone cheek at the rack's end, a bookend for that category's cards. Symmetric in x,
so the station places one at each end of every rack. Frame as vault-rack.py: y = 0 the ledge top,
z = 0 the vault panel's face."""

###############
# Setup
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

HALF = 0.025                  # the rack's 5 cm past its outer bays
DEPTH = 0.26                  # LEDGE.d
THICK = 0.13                  # LEDGE.h
STEP_H, STEP_D = 0.022, 0.19  # as vault-rack.py


###############
# The end
def build(prop: kit.Prop) -> None:
    """The ledge's end, its step, and the two-step cheek above it."""
    prop.add('stone-trim', kit.block(-HALF, HALF, -THICK, 0.0, -0.01, DEPTH, bevel=0.006))
    prop.add('stone-trim', kit.block(-HALF + 0.0015, HALF - 0.0015, -THICK - STEP_H, -THICK + 0.002, -0.01, STEP_D, bevel=0.004))
    prop.add('stone-trim', kit.block(-0.02, 0.02, -0.003, 0.14, -0.01, 0.20, bevel=0.005))
    prop.add('stone-trim', kit.block(-0.017, 0.017, 0.13, 0.21, -0.01, 0.10, bevel=0.004))


###############
# Build
kit.run('vault-rack-end', build, ['stone-trim'],
        views={'quarter': ((0.6, 0.45, 0.8), (0, 0.1, 0.1), 40)},
        shade={'rays': 24, 'reach': 0.2, 'floor': 0, 'ground': False})
