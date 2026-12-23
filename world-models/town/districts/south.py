# The south: the street from the forecourt to the gate, its houses, the walled garden, the dovecote.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'south'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/south.js's)
HOME = {name: 'south' for name in ('domus', 'insula-w', 'insula-e', 'house-se', 'garden', 'dovecote', 'gate', 'cart')}


def own():
    return []


def cast(layer):
    return {}
