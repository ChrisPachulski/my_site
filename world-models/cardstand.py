# The card stand (station contact, src/world/stations/contact.js): the compact showcase card's
# stand beside the slot, a stone foot, a shaft and a ledge across the card's whole width with a
# groove the card stands in, and the violet hairline under the ledge's lip. The card itself, both
# faces, stays the station's canvas-textured slab.
#
# Frame: the stand's centre on the floor, the card's plane at z = 0 running along x, the visitor at
# +z. The station places it at the card's foot and turns it with the card.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

LEDGE = 0.93                                                # the ledge's top
GROOVE = 0.9                                                # the groove's floor; the card's foot is at 0.914
LW, LD = 1.1, 0.22                                          # the ledge: the card is 0.96 wide, 0.02 thick
SW, SD = 0.36, 0.26                                         # the shaft


def build(prop):
    # The foot, sunk 1 cm into the floor.
    prop.add('stone-trim', kit.dice(kit.block(-0.3, 0.3, -0.01, 0.06, -0.22, 0.22, bevel=0.008), 0.15))

    # The shaft, a step in from the foot and 1 cm into it, and 1 cm up into the ledge.
    prop.add('stone-trim', kit.dice(kit.block(-SW / 2, SW / 2, 0.05, LEDGE - 0.09, -SD / 2, SD / 2, bevel=0.006), 0.12))

    # The ledge with the card's groove, 2.5 cm wide, a little longer than the card.
    ledge = kit.block(-LW / 2, LW / 2, LEDGE - 0.1, LEDGE, -LD / 2, LD / 2, bevel=0.006)
    ledge = kit.carve(ledge, kit.block(-0.5, 0.5, GROOVE, LEDGE + 0.05, -0.0125, 0.0125, bevel=0))
    prop.add('stone-trim', kit.dice(ledge, 0.12))

    # The violet hairline round the ledge, 6 mm high and 1.5 mm proud, 1.5 cm under its top.
    prop.add('lit-violet', kit.block(-LW / 2 - 0.0015, LW / 2 + 0.0015, LEDGE - 0.021, LEDGE - 0.015, -LD / 2 - 0.0015, LD / 2 + 0.0015, bevel=0))


if __name__ == '__main__':
    kit.run('cardstand', build, ['stone-trim', 'lit-violet'],
            views={'front': ((0.6, 1.3, 2.4), (0, 0.6, 0), 40), 'top': ((0.4, 2.0, 0.8), (0, 0.9, 0), 40)},
            shade={'rays': 24, 'reach': 0.2, 'floor': 0.08})
