# The stone parts of one skills vessel (station skills; placed six times): a stepped foot with a
# metal collar the glass stands in, and a metal cap ring round the glass's rim. The glass tube and
# the liquid stay code-built in the station (glass is transparent, the liquid a lit gradient).
#
# Drawn about the vessel's axis with the bench top at y = 0: the liquid's floor is y = 0.05, the
# glass (radius 0.12) runs from y = 0.045 to 1.345.
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

R = 0.12                                                    # the glass's radius


def build(prop):
    foot = kit.lathe([(0, -0.006), (0.168, -0.006), (0.168, 0.016), (0.161, 0.022), (0.152, 0.022), (0.152, 0.038),
                      (0.146, 0.044), (0, 0.044)], segments=48)
    prop.add('stone-seam', foot)
    collar = kit.lathe([(0.1225, 0.04), (0.136, 0.04), (0.136, 0.072), (0.132, 0.077), (0.1225, 0.077), (0.1225, 0.04)], segments=48)
    prop.add('stone-trim', collar)
    floor = kit.lathe([(0, 0.04), (0.123, 0.04), (0.123, 0.048), (0, 0.048)], segments=48)
    prop.add('stone-trim', floor)
    cap = kit.lathe([(0.1225, 1.33), (0.134, 1.33), (0.134, 1.352), (0.1225, 1.352), (0.1225, 1.33)], segments=48)
    prop.add('stone-trim', cap)


if __name__ == '__main__':
    kit.run('skills-vessel', build, ['stone-seam', 'stone-trim'],
            views={'quarter': ((0.6, 0.6, 0.9), (0, 0.25, 0), 40)},
            shade={'rays': 24, 'reach': 0.08, 'floor': 0.02})
