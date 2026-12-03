"""An index box of the reading room (station writing): an open-topped card drawer, its front panel
(where the station's box label lies) a millimetre proud of the walls, a pack of index cards with
three tabbed dividers at the back, and room at the front for the fanned cards to rise from. One
model, four boxes. Local frame: the box's foot at y = 0, centred, the label face toward +z. Its one
material, stone-card, is painted the site's card colour (palette.ui.bgCard), as the stand-in is."""

###############
# Setup
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

W, H, D = 1.0, 0.62, 0.42                                   # writing.js BOX
WALL_TOP = 0.60                                             # the walls 2 cm under the front panel
DIVIDERS = ((-0.15, -0.40), (-0.08, -0.12), (-0.01, 0.16))  # (z, tab x) for each divider


###############
# The box
def build(prop: kit.Prop) -> None:
    """Front, sides, back, floor, the card pack and its dividers."""
    prop.add('stone-card', kit.dice(kit.block(-W / 2, W / 2, 0.0, H, D / 2 - 0.02, D / 2, bevel=0.004), 0.15))
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.484, side * 0.499))
        prop.add('stone-card', kit.dice(kit.block(x0, x1, 0.0, WALL_TOP, -D / 2 + 0.005, D / 2 - 0.015, bevel=0.003), 0.15))
    prop.add('stone-card', kit.dice(kit.block(-0.49, 0.49, 0.0, WALL_TOP - 0.005, -D / 2, -D / 2 + 0.015, bevel=0.003), 0.15))
    prop.add('stone-card', kit.block(-0.488, 0.488, 0.002, 0.016, -D / 2 + 0.01, D / 2 - 0.018, bevel=0.002))
    prop.add('stone-card', kit.dice(kit.block(-0.46, 0.46, 0.014, 0.50, -0.19, 0.04, bevel=0.003), 0.15))
    for z, tab in DIVIDERS:
        prop.add('stone-card', kit.block(-0.465, 0.465, 0.02, 0.51, z, z + 0.004, bevel=0.001))
        prop.add('stone-card', kit.block(tab - 0.07, tab + 0.07, 0.5, 0.545, z - 0.0005, z + 0.0045, bevel=0.001))


###############
# Build
kit.run('archive-box', build, ['stone-card'],
        views={'quarter': ((1.0, 1.3, 1.4), (0, 0.3, 0), 40), 'top': ((0.3, 1.8, 0.6), (0, 0.3, 0), 40)},
        shade={'rays': 24, 'reach': 0.2, 'floor': 0.05})
