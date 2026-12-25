# The builders' yard behind the rotunda: the crane, the scaffold, the masons' lodge, the cart of tools, the works board, what the yard has in,
# the brazier and the banker a mason cuts at. Each function gives a tkit.Model in its own frame, front toward +z; districts/west.py places it.
import math

import numpy as np

import props
import tkit
from districts import west_things as things
from tkit import block, geo, lathe, scatter

crane, scaffold, lodge, kit_cart, works_board, stock = things.crane, things.scaffold, things.lodge, things.kit_cart, things.works_board, things.stock


def fire():
    return props.torch()


def banker():
    """What a mason cuts at, and the chips round it. The mason's own chisel rests on it: its top stays at 0.915."""
    m = tkit.Model('banker')
    m.add('stone-timber-dark', geo(lathe([(0, 0), (0.36, 0), (0.33, 0.1), (0.32, 0.5), (0.34, 0.56), (0, 0.56)], 14)).xf(tkit.shift(-0.02, 0, 0.62)))
    m.add('stone-marble', geo(tkit.bev(block(-0.36, 0.34, 0.56, 0.915, 0.36, 0.86, bevel=0), 0.012)))
    return m
