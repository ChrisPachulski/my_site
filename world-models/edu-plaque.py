# An education plaque's mount (station education, src/world/stations/education.js, used once per entry): a dark marble
# panel let into the bay's back wall, a moulded marble frame round the plaque with a bronze rosette on each mitre, and a
# moulded sill on two small consoles with the room's violet hairline under its lip. The words are the station's
# face, 1 mm before the slab inside the frame. No count lives here: the station places one per entry.
#
# The station's measures: the wall is z = 0, the plaque 0.84 x 0.92 with its foot at y = 1.12, plaques 0.95 apart
# centre to centre, so nothing is wider than 0.94. +z faces the room.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

PW, PH, PY = 0.84, 0.92, 1.12                               # the plaque
FACE = 0.045                                                # the slab's front
MID = (0, PY + PH / 2, 0)


def build(prop):
    prop.fold('main', 'x')
    top = PY + PH
    prop.add('dark', kit.block(-0.466, 0.466, PY - 0.075, top + 0.050, -0.01, 0.022, bevel=0.005), dice_to=0.3)
    prop.add('marble', kit.block(-PW / 2 - 0.01, PW / 2 + 0.01, PY - 0.01, top + 0.01, 0.01, FACE, bevel=0), dice_to=0.3)
    prop.add('marble', kit.ring(kit.prof((0.003, 0.040), (0.003, 0.056), ('v', 0.014, 0.066), (0.018, 0.066), (0.018, 0.058), ('h', 0.034, 0.042), (0.038, 0.042), (0.038, 0.018)), PW, PH, plane='xy', at=MID, back=-0.014))
    for x in (-1, 1):
        for y in (-1, 1):
            prop.add('bronze', kit.boss(0.0125, 0.009, (x * (PW / 2 + 0.017), PY + PH / 2 + y * (PH / 2 + 0.017), 0.064), 'z', n=12, waist=1))
    sill = [(-0.008, PY - 0.138), (0.040, PY - 0.138), (0.046, PY - 0.130), (0.052, PY - 0.116), (0.070, PY - 0.102), (0.086, PY - 0.100), (0.100, PY - 0.096), (0.104, PY - 0.086), (0.104, PY - 0.074), (0.098, PY - 0.068), (-0.008, PY - 0.066)]
    prop.add('marble', kit.prism(sill, 0.930, bevel=0.002, axis='x'), dice_to=0.3)
    prop.add('lit-violet', kit.block(-0.44, 0.44, PY - 0.111, PY - 0.104, 0.080, 0.088, bevel=0))
    for s in (-1, 1):
        scroll = [(-0.008, PY - 0.245), (0.014, PY - 0.245), (0.022, PY - 0.234), (0.020, PY - 0.222), (0.026, PY - 0.196), (0.040, PY - 0.172), (0.052, PY - 0.160), (0.052, PY - 0.146), (0.044, PY - 0.136), (-0.008, PY - 0.136)]
        prop.add('marble', kit.move(kit.prism(scroll, 0.050, bevel=0.003, axis='x'), x=s * 0.330))


if __name__ == '__main__':
    kit.run('edu-plaque', build,
            views={'quarter': ((0.8, 1.2, 1.3), (0, 1.5, 0), 45), 'under': ((0.6, 0.7, 0.6), (0.2, 1.05, 0), 45)},
            shade={'reach': 0.12, 'ground': None})
