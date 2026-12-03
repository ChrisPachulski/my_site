"""The stand for a stack of index boxes (station writing): a stone plinth on a recessed toe, two posts
at the back corners and the stone slab they carry, so the upper box rests on stone and the lower
box can slide out from under it. One model, both side walls. Local frame: on the floor, centred,
the boxes' label faces toward +z."""

###############
# Setup
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

PLINTH = 0.60           # writing.js STACK.plinth
SLAB_Y = PLINTH + 0.62  # the slab on the lower box (BOX.h)
SLAB_T = 0.05           # STACK.slab
HW, HD = 0.52, 0.23     # the stand, 2 cm past the boxes all round


###############
# The stand
def build(prop: kit.Prop) -> None:
    """Toe, plinth, posts and slab."""
    prop.add('stone-trim', kit.dice(kit.block(-HW + 0.025, HW - 0.025, -0.01, 0.08, -HD + 0.02, HD - 0.035, bevel=0.005), 0.15))
    prop.add('stone-trim', kit.dice(kit.block(-HW, HW, 0.075, PLINTH, -HD, HD, bevel=0.007), 0.12))
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.505, side * 0.526))
        prop.add('stone-trim', kit.dice(kit.block(x0, x1, PLINTH - 0.005, SLAB_Y + 0.005, -HD, -HD + 0.06, bevel=0.003), 0.15))
    prop.add('stone-trim', kit.dice(kit.block(-HW - 0.006, HW + 0.006, SLAB_Y, SLAB_Y + SLAB_T, -HD - 0.004, HD + 0.004, bevel=0.006), 0.15))


###############
# Build
kit.run('archive-stack', build, ['stone-trim'],
        views={'quarter': ((1.6, 1.6, 2.2), (0, 0.7, 0), 40), 'back': ((-1.4, 1.4, -1.8), (0, 0.7, 0), 40)},
        shade={'rays': 24, 'reach': 0.25, 'floor': 0.1})
