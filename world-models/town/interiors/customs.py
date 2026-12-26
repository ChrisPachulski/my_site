# The west tower of the south gate (rooms.py 'customs'), plain.
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from tkit import block                                        # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.towerkit import Kit                            # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
room = Room('customs', MODE)
kit = Kit(room, ROOMS['customs'])
FIRE, SKY, DOOR = 0, 1, 2
kit.fabric('plaster', 'flag', 'brick', 'sky')
(kit.by_day if DAY else kit.by_night)(SKY, DOOR)


def furnish():
    room.add('walnut', block(-6.320, -5.480, 0, 0.85, 151.050, 152.950, bevel=0.01), dice=0.4)
    room.add('paper', block(-6.050, -5.650, 0.85, 0.88, 151.400, 152.000, bevel=0.01), dice=0.4)
    room.pivot('weight', (-5.85, 0.88, 151.6))
    room.add('bronze', block(-5.930, -5.770, 0.88, 1, 151.520, 151.680, bevel=0.01), dice=0.4, to='weight')
    room.add('iron', block(-6.000, -5.700, 0.85, 1.1, 152.500, 152.800, bevel=0.01), dice=0.4)
    room.pivot('stamp', (-5.85, 1.1, 152.65))
    room.add('bronze', block(-5.930, -5.770, 1.1, 1.45, 152.570, 152.730, bevel=0.01), dice=0.4, to='stamp')
    room.add('walnut', block(-8.400, -8.260, 0.95, 2.1, 150.900, 153.100, bevel=0.01), dice=0.4)
    room.pivot('peg', (-8.24, 1.3, 151.2))
    room.add('bronze', block(-8.270, -8.210, 1.3, 1.4, 151.170, 151.230, bevel=0.01), dice=0.4, to='peg')
    room.add('oak', block(-6.550, -4.650, 0, 0.8, 154.070, 154.630, bevel=0.01), dice=0.4)
    room.pivot('goods', (-5.9, 0.8, 154.35))
    room.add('clay', block(-6.100, -5.700, 0.8, 1, 154.200, 154.500, bevel=0.01), dice=0.4, to='goods')
    room.add('walnut', block(-7.000, -4.800, 0, 1, 149.370, 149.870, bevel=0.01), dice=0.4)
    room.pivot('parcel', (-5.9, 1, 149.65))
    room.add('parch', block(-6.050, -5.750, 1, 1.2, 149.530, 149.770, bevel=0.01), dice=0.4, to='parcel')
    room.add('oak', block(-7.000, -6.600, 0, 0.5, 151.800, 152.200, bevel=0.01), dice=0.4)
    room.point(FIRE, (-5.9, 1.7, 152.2), 140 if DAY else 220, 0.1)


furnish()
room.write(FOLDER)
