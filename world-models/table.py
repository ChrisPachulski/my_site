# The duelling table (station table, src/world/stations/table.js): a stone top with a recess the
# playmat lies in and the room's violet hairline round its edge, a shadow-line reveal under it, and a
# joined trestle base (two slab legs on feet, cleats under the top, a through stretcher) so it
# reads as furniture rather than a block. The playmat, the cards, the decks and every word stay
# the station's canvas-textured planes; this is only the stone.
#
# The station's measures: the playing surface (the recess floor, where the mat lies) at y = 0.68,
# the top 1.9 x 1.15, the mat 1.74 x 1.0. +z is the visitor's side.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

TOP = 0.68                                                  # the recess floor: the station's playing surface
RIM = TOP + 0.006                                           # the top's upper face, 6 mm above it
W, D = 1.9, 1.15                                            # the top
REC_W, REC_D = 1.78, 1.04                                   # the recess: the mat (1.74 x 1.0) and 2 cm round it
SLAB = 0.045                                                # the top's thickness at its edge
LEG_X = 0.66                                                # the legs' centres


def build(prop):
    # The top: a slab with its upper edges chamfered and the recess cut in its face.
    top = kit.block(-W / 2, W / 2, RIM - SLAB, RIM, -D / 2, D / 2, bevel=0.006)
    top = kit.carve(top, kit.block(-REC_W / 2, REC_W / 2, TOP, RIM + 0.02, -REC_D / 2, REC_D / 2, bevel=0))
    prop.add('stone-trim', kit.dice(top, 0.12))

    # The violet hairline round the top's edge, just under the chamfer, where the stand-in has it:
    # a band 6 mm high standing 1.5 mm proud of the edge all round.
    prop.add('lit-violet', kit.block(-W / 2 - 0.0015, W / 2 + 0.0015, RIM - 0.017, RIM - 0.011, -D / 2 - 0.0015, D / 2 + 0.0015, bevel=0.005))

    # The reveal under the top: a thinner slab set 3 cm in, a shadow line between top and base.
    under = RIM - SLAB
    prop.add('stone-seam', kit.dice(kit.block(-W / 2 + 0.03, W / 2 - 0.03, under - 0.026, under + 0.001, -D / 2 + 0.03, D / 2 - 0.03, bevel=0.003), 0.15))

    # The trestle: each leg a slab on a foot with a cleat under the top; the stretcher runs
    # through both legs and stands 3 cm proud of them, a through tenon.
    base = under - 0.026
    for side in (-1, 1):
        x = side * LEG_X
        prop.add('stone-seam', kit.dice(kit.block(x - 0.07, x + 0.07, -0.01, 0.055, -0.46, 0.46, bevel=0.008), 0.15))
        prop.add('stone-seam', kit.dice(kit.block(x - 0.04, x + 0.04, 0.05, base - 0.04, -0.28, 0.28, bevel=0.006), 0.12))
        prop.add('stone-seam', kit.dice(kit.block(x - 0.06, x + 0.06, base - 0.045, base + 0.002, -0.45, 0.45, bevel=0.005), 0.15))
    prop.add('stone-seam', kit.dice(kit.block(-LEG_X - 0.07, LEG_X + 0.07, 0.15, 0.23, -0.035, 0.035, bevel=0.005), 0.15))


if __name__ == '__main__':
    kit.run('table', build, ['stone-trim', 'stone-seam', 'lit-violet'],
            views={'walk': ((1.7, 1.7, 2.7), (-0.15, 0.5, -0.1), 50), 'close': ((-0.2, 1.24, 0.98), (-0.22, 0.68, -0.02), 54), 'low': ((2.2, 0.5, 1.6), (0, 0.35, 0), 40)},
            shade={'rays': 24, 'reach': 0.3, 'floor': 0.1})
