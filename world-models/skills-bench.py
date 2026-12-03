# The skills bench (station skills, src/world/stations/skills.js): a long stone bench whose top
# overhangs a body set back on a recessed toe, six shallow panels on its front under the six
# vessels, the room's violet hairline where body meets toe; the scale panel standing at the back
# of the top in a proud frame; and six sloped cradles at the front that the label plates rest on.
# The scale's ticks, the labels and the vessels are the station's (skills-vessel.py; glass and liquid in
# code); the label plates themselves stay code-built, since they lift.
#
# Drawn about the bench's centre line (the station places it at z = -2.0): the top's upper face
# at y = 0.78, the scale panel's face at z = -0.37, each label plate's frame at
# (x, 0.86, 0.25) turned 0.62 rad about x, its underside at y = -0.017 in that frame.
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

TOP = 0.78                                                  # the bench top's upper face
W, D = 4.4, 0.8                                             # the top
PITCH = 0.68                                                # vessel spacing
FACE_Z = -0.37                                              # the scale panel's face
PANEL_TOP = 0.83 + 1.2 + 0.2                                # the scale panel's top edge
PLATE = (0.86, 0.25, math.degrees(0.62))                    # a label plate's frame: y, z, slope


def xs():
    return [(i - 2.5) * PITCH for i in range(6)]


def build(prop):
    # Toe, body and the overhanging top; the shadow line under the top is the body's setback.
    prop.add('stone-seam', kit.dice(kit.block(-2.1, 2.1, -0.01, 0.125, -0.32, 0.32, bevel=0.006), 0.15))
    body = kit.block(-2.17, 2.17, 0.12, TOP - 0.05, -0.38, 0.37, bevel=0.005)
    for x in xs():
        body = kit.carve(body, kit.block(x - 0.28, x + 0.28, 0.21, 0.63, 0.362, 0.45, bevel=0))
    prop.add('stone-seam', kit.dice(body, 0.15))
    prop.add('stone-seam', kit.dice(kit.block(-W / 2, W / 2, TOP - 0.055, TOP, -D / 2, D / 2, bevel=0.007), 0.15))
    prop.add('lit-violet', kit.block(-2.16, 2.16, 0.128, 0.134, 0.3685, 0.3715, bevel=0))

    # The scale panel: a slab standing on the back of the top, its face where the scale is drawn,
    # in a frame 8 mm proud (a cap along the top, a stile at each end clear of the tick labels).
    prop.add('stone-seam', kit.dice(kit.block(-W / 2 + 0.002, W / 2 - 0.002, TOP - 0.01, PANEL_TOP, -0.42, FACE_Z, bevel=0.004), 0.15))
    prop.add('stone-trim', kit.block(-W / 2 - 0.006, W / 2 + 0.006, PANEL_TOP - 0.02, PANEL_TOP + 0.03, -0.43, FACE_Z + 0.008, bevel=0.004))
    for sx in (-1, 1):
        prop.add('stone-trim', kit.block(sx * 2.17 - 0.035, sx * 2.17 + 0.035, TOP - 0.005, PANEL_TOP - 0.015, -0.43, FACE_Z + 0.008, bevel=0.004))

    # The cradles: a sloped stone rest under each label plate, cut flat where it sinks into the top.
    y, z, slope = PLATE
    for x in xs():
        rest = kit.block(-0.25, 0.25, -0.24, -0.0175, -0.075, 0.095, bevel=0.004)
        kit.move(kit.turn(rest, 'x', slope), x, y, z)
        rest = kit.carve(rest, kit.block(x - 1, x + 1, TOP - 0.01, 2, -1, 1, bevel=0), keep='INTERSECT')
        prop.add('stone-seam', rest)


if __name__ == '__main__':
    kit.run('skills-bench', build, ['stone-seam', 'stone-trim', 'lit-violet'],
            views={'close': ((0, 1.72, 2.75), (0, 1.3, -0.1), 50), 'quarter': ((3.4, 1.8, 3.0), (0, 0.9, 0), 40)},
            shade={'rays': 24, 'reach': 0.3, 'floor': 0.1})
