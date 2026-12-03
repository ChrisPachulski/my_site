"""One bay of a vault rack (station projects, src/world/stations/projects.js): the stone ledge one
card stands on, the stop rail at the card's foot and a stepped underside. The station instances it,
bays abutting, between two vault-rack-end pieces; the rack's label, its violet hairline and the cards
stay the station's own. Local frame: y = 0 the ledge top, z = 0 the vault panel's face, +z out."""

###############
# Setup
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

BAY = 0.56                                     # card 0.5 plus the 0.06 gap between cards (projects.js CARD, GAP)
DEPTH = 0.26                                   # LEDGE.d
THICK = 0.13                                   # LEDGE.h: the rack label covers this front face
STEP_H, STEP_D = 0.022, 0.19                   # the underside step; it stays 1 cm clear of a lifted card below
RAIL_H, RAIL_Z0, RAIL_Z1 = 0.012, 0.135, 0.15  # the stop rail, in front of the card's foot (card front at z 0.125)


###############
# The bay
def build(prop: kit.Prop) -> None:
    """The ledge, its underside step and the card's stop rail."""
    half = BAY / 2
    prop.add('stone-trim', kit.dice(kit.block(-half, half, -THICK, 0.0, -0.01, DEPTH, bevel=0.006), 0.13))
    prop.add('stone-trim', kit.block(-half + 0.0015, half - 0.0015, -THICK - STEP_H, -THICK + 0.002, -0.01, STEP_D, bevel=0.004))
    prop.add('stone-trim', kit.block(-0.265, 0.265, -0.003, RAIL_H, RAIL_Z0, RAIL_Z1, bevel=0.003))


###############
# Build
kit.run('vault-rack', build, ['stone-trim'],
        views={'front': ((0.5, 0.25, 1.1), (0, -0.05, 0.1), 40), 'under': ((0.6, -0.6, 0.9), (0, -0.1, 0.1), 40)},
        shade={'rays': 24, 'reach': 0.2, 'floor': 0, 'ground': False})
