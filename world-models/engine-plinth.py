# The engine's plinth (station engine, src/world/stations/engine.js): a stone plinth on a recessed
# toe with the room's violet hairline at its foot, a cornice-like top that overhangs its front, a
# proud frame round each of the three etched plates, the dag plate's tilted stone rest at its
# front edge, the bed the stages stand on, and the conduit they share on its two end brackets.
# The plates' words, the stages (engine-stage.py) and the vitrine (engine-case.py) are separate.
#
# Drawn about the plinth's centre line (the station places it at z = -2.05): the front face at
# z = 0.65, the top at y = 0.8, the bed's upper face at y = 0.85.
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

W, D, H = 4.6, 1.3, 0.8                                     # the plinth
FRONT = D / 2                                               # its front face (the plates lie 2 mm proud of it)
CASE_Z, CASE_D = -0.17, 0.95                                # the vitrine's centre and depth
BED = 0.05                                                  # the bed's thickness
CONDUIT = (0.96, -0.3, 0.03)                                # the conduit: y, z, radius
DAG = (0.6, 30.0)                                           # the dag plate's foot (z) and lean back (degrees)


def build(prop):
    prop.add('stone-seam', kit.dice(kit.block(-W / 2 + 0.1, W / 2 - 0.1, -0.01, 0.105, -D / 2 + 0.08, D / 2 - 0.08, bevel=0.006), 0.15))
    prop.add('stone-seam', kit.dice(kit.block(-W / 2 + 0.03, W / 2 - 0.03, 0.1, H - 0.06, -D / 2 + 0.02, FRONT, bevel=0.005), 0.15))
    prop.add('stone-seam', kit.dice(kit.block(-W / 2, W / 2, H - 0.065, H, -D / 2, FRONT + 0.025, bevel=0.007), 0.15))
    prop.add('lit-violet', kit.block(-W / 2 + 0.04, W / 2 - 0.04, 0.104, 0.11, FRONT - 0.0015, FRONT + 0.0015, bevel=0))

    # A frame round each etched plate (1.28 x 0.42, centred at y 0.46), 7 mm proud of the face.
    for i in (-1, 0, 1):
        x = i * 1.42
        ring = kit.block(x - 0.665, x + 0.665, 0.235, 0.685, FRONT - 0.004, FRONT + 0.007, bevel=0.003)
        ring = kit.carve(ring, kit.block(x - 0.641, x + 0.641, 0.249, 0.671, FRONT - 0.1, FRONT + 0.1, bevel=0))
        prop.add('stone-trim', ring)

    # The dag plate's rest: a thick slab leaning back 30 degrees, its face where the plate's sign
    # lies (the station's dag group: x across, y up the plate, z out of it), cut flat into the top.
    foot, lean = DAG
    rest = kit.block(-1.7, 1.7, -0.06, 0.225, -0.13, 0.0, bevel=0.005)
    kit.move(kit.turn(rest, 'x', -lean), 0, H, foot)
    rest = kit.carve(rest, kit.block(-3, 3, H - 0.01, 2, -2, 2, bevel=0), keep='INTERSECT')
    prop.add('stone-seam', kit.dice(rest, 0.15))

    # The bed, and the conduit on a bracket at each end.
    prop.add('stone-seam', kit.dice(kit.block(-2.14, 2.14, H - 0.005, H + BED, CASE_Z - CASE_D / 2 + 0.06, CASE_Z + CASE_D / 2 - 0.06, bevel=0.005), 0.15))
    y, z, r = CONDUIT
    pipe = kit.turn(kit.cylinder(r, 3.82, segments=24, bevel=0.003), 'z', 90)
    prop.add('stone-trim', kit.move(pipe, 0, y, z))
    for sx in (-1, 1):
        x = sx * 1.93
        prop.add('stone-trim', kit.block(x - 0.022, x + 0.022, H + BED - 0.005, y - 0.01, z - 0.025, z + 0.025, bevel=0.003))
        clamp = kit.turn(kit.cylinder(r + 0.009, 0.034, segments=24, bevel=0.002), 'z', 90)
        prop.add('stone-trim', kit.move(clamp, x, y, z))


if __name__ == '__main__':
    kit.run('engine-plinth', build, ['stone-seam', 'stone-trim', 'lit-violet'],
            views={'close': ((0, 1.78, 2.45), (0, 1.0, -0.1), 54), 'quarter': ((3.6, 1.8, 3.2), (0, 0.6, 0), 40)},
            shade={'rays': 24, 'reach': 0.3, 'floor': 0.1})
