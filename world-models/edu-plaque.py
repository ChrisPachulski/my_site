# An education plaque's mount (station education, src/world/stations/education.js, used once per
# entry): a dark stone back panel let into the bay's back wall, a two-step stone frame round a
# recessed plaque slab, and a sill stepped down to the wall with the room's violet hairline under
# its lip. The words (hash, title, school, year, note) stay the station's canvas-textured face, which
# lies 1 mm proud of the slab inside the frame. No count lives here: the station places one per
# entry in content.resume.education.
#
# The station's measures: the bay's back wall is z = 0 here (z = -3.5 in the bay), the plaque
# 0.84 x 0.92 with its foot at y = 1.12, plaques 0.95 apart centre to centre. +z faces the room.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

PW, PH = 0.84, 0.92                                         # the plaque, as the station draws its face
PY = 1.12                                                   # the plaque's foot
FACE = 0.045                                                # the slab's front: the station's face goes 1 mm before it
OPEN = 0.006                                                # the opening's clearance round the slab


def build(prop):
    top = PY + PH
    # The back panel, sunk 1 cm into the wall and into the sill.
    prop.add('stone-seam', kit.dice(kit.block(-0.455, 0.455, PY - 0.085, top + 0.075, -0.01, 0.025, bevel=0.006), 0.12))

    # The frame in two steps, each a slab with the opening carved through it: the outer step low,
    # the inner one standing proud of it, so the edge reads as cut stone and the slab sits back
    # in a shadow line.
    hole = kit.block(-PW / 2 - OPEN, PW / 2 + OPEN, PY - OPEN, top + OPEN, -0.05, 0.2, bevel=0)
    outer = kit.carve(kit.block(-0.448, 0.448, PY - 0.05, top + 0.05, 0.02, 0.05, bevel=0.005), kit.copy(hole))
    prop.add('stone-trim', kit.dice(outer, 0.12))
    inner = kit.carve(kit.block(-0.439, 0.439, PY - 0.024, top + 0.024, 0.02, 0.064, bevel=0.004), hole)
    prop.add('stone-trim', inner)

    # The plaque slab, set back 2 cm behind the inner step.
    prop.add('stone-trim', kit.dice(kit.block(-PW / 2, PW / 2, PY, top, 0.02, FACE, bevel=0.003), 0.12))

    # The sill in two steps down to the wall, and the violet hairline under its lip.
    prop.add('stone-trim', kit.dice(kit.block(-0.462, 0.462, PY - 0.105, PY - 0.075, -0.01, 0.1, bevel=0.006), 0.12))
    prop.add('stone-seam', kit.dice(kit.block(-0.42, 0.42, PY - 0.15, PY - 0.1, -0.01, 0.058, bevel=0.005), 0.12))
    prop.add('lit-violet', kit.block(-0.44, 0.44, PY - 0.111, PY - 0.104, 0.084, 0.091, bevel=0))


if __name__ == '__main__':
    kit.run('edu-plaque', build, ['stone-trim', 'stone-seam', 'lit-violet'],
            views={'front': ((0, 1.58, 1.5), (0, 1.5, 0), 45), 'quarter': ((1.0, 1.2, 1.1), (0, 1.45, 0), 40), 'under': ((0.5, 0.6, 0.7), (0, 1.0, 0), 45)},
            shade={'rays': 24, 'reach': 0.15, 'floor': 0.05})
