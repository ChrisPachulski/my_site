# The mail slot (station contact, src/world/stations/contact.js): the bay's subject, a wide stone
# plate standing proud of the back wall with the throat cut into it, a hood over the throat, a dark
# liner at the throat's back and the violet light lying on the throat's floor, lit from underneath
# as the site's panels are. The email under the slot and every word stay the station's canvas.
#
# Frame: the wall's face at z = 0 (the plate stands out to +z), x = 0 the slot's centre, y the true
# height above the floor. The station places it at (SLOT_X, 0, BACK).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

SLOT_Y = 1.05                                               # the throat's centre height
PW, P0, P1 = 2.9, 0.63, 1.35                                # the plate: width, bottom, top
DEPTH = 0.1                                                 # the plate's face, out from the wall
TW, TH = 2.3, 0.13                                          # the throat's opening
BACKING = 0.035                                             # the throat's back, out from the wall


def build(prop):
    t0, t1 = SLOT_Y - TH / 2, SLOT_Y + TH / 2

    # The plate, sunk 1 cm into the wall, its face chamfered, the throat cut 6.5 cm into it.
    plate = kit.block(-PW / 2, PW / 2, P0, P1, -0.01, DEPTH, bevel=0.008)
    plate = kit.carve(plate, kit.block(-TW / 2, TW / 2, t0, t1, BACKING, DEPTH + 0.05, bevel=0))
    prop.add('stone-trim', kit.dice(plate, 0.12))

    # The hood: a bar over the throat standing 5.5 cm proud of the plate, its underside 3 mm down
    # into the opening so no face lies on the throat's ceiling.
    prop.add('stone-trim', kit.dice(kit.block(-TW / 2 - 0.05, TW / 2 + 0.05, t1 - 0.003, t1 + 0.035, DEPTH - 0.04, DEPTH + 0.055, bevel=0.005), 0.15))

    # The liner at the throat's back, 5 mm proud of it and short of its sides, top and floor.
    prop.add('stone-seam', kit.block(-TW / 2 + 0.004, TW / 2 - 0.004, t0 + 0.002, t1 - 0.002, BACKING - 0.01, BACKING + 0.005, bevel=0))

    # The light on the throat's floor, toward the front, sunk 2 mm into it.
    prop.add('lit-violet', kit.block(-TW / 2 + 0.03, TW / 2 - 0.03, t0 - 0.002, t0 + 0.012, DEPTH - 0.035, DEPTH - 0.012, bevel=0))


if __name__ == '__main__':
    kit.run('mailslot', build, ['stone-trim', 'stone-seam', 'lit-violet'],
            views={'close': ((0.1, 2.05, 4.0), (0.1, 1.05, 0), 30), 'low': ((1.2, 1.0, 1.2), (0, 1.05, 0), 40)},
            shade={'rays': 24, 'reach': 0.2, 'floor': 0.0, 'ground': False})
