# The south: the street from the forecourt to the gate, its houses, the walled garden, the dovecote.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'south'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/south.js's)
# The street, the gate and the dovecote are dressed by south_street.py, the garden is planted by south_garden.py, and south_people.py
# makes who is met there. polish/south/ takes the place of most of the first two: its modules say what of them is GONE.
from polish import south as makers

from . import south_garden, south_people, south_street

HOME = {name: 'south' for name in ('domus', 'insula-w', 'insula-e', 'house-se', 'garden', 'dovecote', 'gate', 'cart')}

if makers.building():
    makers.install()


def own():
    makers.ready()
    using = makers.using()
    gone = {name for module in using for name in module.GONE}
    first = [entry for coat in (south_street, south_garden) if not (getattr(coat, 'NAMES', None) or {''}) <= gone for entry in coat.own() if entry[0].name not in gone]
    return first + [entry for module in using for entry in module.own()]


def cast(layer, only=None):
    return south_people.cast(layer, only)
