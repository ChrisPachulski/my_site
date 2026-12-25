# The east: behind the forges and the bakery, the odeon, the aqueduct along the town's edge.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'east'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/east.js's)
import civic
import tkit
from districts import east_cast, east_stage, east_water, east_yards
from polish.east import kit

HOME = {'aqueduct': 'east', 'odeon': 'laid'}                             # the plan's odeon is laid by east_stage.py, with what polish/east/odeon.py makes of it


def channel_light():
    """The water's light after hours, along the channel's lip toward the town: the piazza sees it over the roofs."""
    m = tkit.Model('channel-light')
    m.add('lit-water', tkit.block(56.88, 57.2, 10.98, 11.16, -34.0, 152.0, bevel=0))
    return m


def low_walls():
    """civic.py's low walls under the arches, their stones merged: laid, each had one shade for the whole of it, and its foot in the ground made that black."""
    m = civic.arch_walls()
    m.parts['shell', 'stone-tufa'] = [tkit.geo(tkit.dice(tkit.block(-2.25, 2.25, -0.02, 1.05, -0.24, 0.24, bevel=0), 2.3)).xf(tkit.shift(-93 + 6.2 * (i + 0.5), 0, 0)) for i in range(30)]
    return m


def own():
    out = [
        (low_walls(), tkit.place(57.4, 0, 59.0, 90), None, 'arch-walls'),
        (channel_light(), tkit.shift(0, 0, 0), 'night', 'aqueduct'),
        *east_stage.all_(), *east_water.all_(), *east_yards.all_(),
    ]
    kit.spared([m for m, *_ in out])
    return kit.on_lattice(kit.unhidden(out))


def cast(layer, only=None):
    return east_cast.cast(layer, only)
