# The west and north: behind the taverns, the fold, round the back of the rotunda, and the wall with its walk.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'west'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/west.js's)
import civic
import tkit

HOME = {'fold': 'west'}
STAIRS = [(-21.5, 150.35), (8.0, -32.4)]                          # each one's foot, by the gate and behind the rotunda: src/world/village/districts/west.js has the same


def own():
    stair = civic.wall_stair()
    return [(stair, tkit.place(x, 0, z), None, 'wall-stair-%d' % k) for k, (x, z) in enumerate(STAIRS)]


def cast(layer):
    return {}
