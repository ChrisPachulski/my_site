# Behind the taverns and in the field: the washing, the packing, the well, the hen house and its hens, the woodpile, the empty jars, the taverns'
# back wall, the kitchen beds, the hay barn, the olives coming in, the vines and their wall. Each function gives a tkit.Model in its own frame,
# front toward +z, or (where it says so) in the town's; districts/west.py places it.
import numpy as np

import tkit
from districts import west_things as things
from tkit import place, scatter

drying, packing, well, coop, hay_barn, vineyard, harvest, field_wall = things.drying, things.packing, things.well, things.coop, things.hay_barn, things.vineyard, things.harvest, things.field_wall
kitchen_bed, woodpile, jars = things.kitchen_bed, things.woodpile, things.jars


def hens(at):
    """The hens, in the town's frame: at is [(x, z, yaw, pose)]."""
    m = tkit.Model('hens')
    for pose in (0, 1):
        stand = [place(x, 0, z, yaw, 1.0 + 0.12 * (k % 2)) for k, (x, z, yaw, p) in enumerate(at) if p == pose]
        body, comb, foot = things.hen(pose)
        m.add('stone-fur-tan' if pose else 'stone-cloth-cream', scatter(body, stand), 'day')
        m.add('stone-fruit-red', scatter(comb, stand), 'day')
        m.add('stone-beak', scatter(foot, stand), 'day')
    return m


def back_wall():
    """What hangs and leans on the taverns' back wall (its face at x = -38.62, z 39 to 74), in the town's frame."""
    return tkit.Model('back-wall')
