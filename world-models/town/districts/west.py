# The west and north: behind the taverns, the fold, round the back of the rotunda, and the wall with its walk.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'west'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/west.js's)
# What the things are is in west_things.py, and who the people are in west_cast.py; here is where they stand. src/world/village/districts/west.js has the same numbers.
import collections
import math
import sys

import numpy as np

import civic
import tkit
from districts import west_cast
from districts import west_things as things
from polish import west
from tkit import ball, geo, place, scatter

HOME = {'fold': 'west'}
if '--district' in sys.argv and sys.argv[sys.argv.index('--district') + 1] == 'west':
    west.install()                                                # before layout.town() asks for what it sets
STAIRS = [(-21.5, 150.35), (8.0, -32.4)]                          # each one's foot, by the gate and behind the rotunda: src/world/village/districts/west.js has the same
WALK = 6.52

# x, z, yaw of each thing: its front looks along +z at yaw 0, along +x at 90.
SPOTS = {
    'crane': (-9.0, -23.5, 100), 'scaffold': (-5.489, -15.082, 200), 'lodge': (-1.2, -31.4, 0), 'kit-cart': (4.7, -26.2, 205), 'works-board': (9.5, -27.0, 0),
    'blocks': (-15.4, -30.4, 14), 'sand': (-9.2, -30.7, 0), 'drums': (15.4, -25.0, 20), 'boards': (20.6, -27.6, 80),
    'drying': (-44.5, 60.0, 270), 'packing': (-39.7, 45.0, 270), 'well': (-43.4, 71.6, 20), 'coop': (-40.1, 52.2, 270),
    'hay-barn': (-55.6, -5.2, 28), 'vineyard': (-51.5, 114.0, 0), 'harvest': (-48.0, 88.0, 0),
}
BEDS = [(-53.4, 60.8, 90, 0), (-53.4, 64.3, 90, 2), (-53.4, 67.8, 90, 1), (-53.4, 71.3, 90, 0)]      # and its crop; the last two numbers of a bed's own size are 4.4 by 1.9
TOWERS = [(-62.2, 17.0, 90), (-62.2, 84.0, 90), (-30.0, -33.2, 0), (-51.5, 151.2, 180)]
CRESSETS = [('w', k) for k in (6, 24, 46, 69)] + [('n', k) for k in (6, 19, 32)] + [('s', k) for k in (18,)]      # which merlon each stands on
LAMPS = [(-62.2, z, 90) for z in (138.0, 120.0, 104.0, 58.0, 31.0, 4.0)] + [(x, -33.2, 0) for x in (23.4,)] + [(x, 151.2, 180) for x in (-24.4,)]
FIELD = [((-59.0, 99.3), (-47.2, 99.3)), ((-45.4, 101.0), (-45.4, 112.4)), ((-45.4, 115.2), (-45.4, 128.6)), ((-45.4, 128.9), (-57.6, 128.9))]      # the vines' wall, a gap in it on the path's side
HENS = [(-42.4, 52.0, 200, 1), (-42.9, 53.4, 60, 0), (-41.9, 50.4, 310, 1), (-43.6, 50.9, 130, 1), (-42.2, 54.6, 20, 0), (-41.6, 48.9, 250, 0)]

PEOPLE = {
    'shepherd': (-41.7, 17.3, 300), 'lookout': (-49.95, 150.25, 63), 'clerk': (10.95, -26.5, 285, (-0.59, 1.56, 0.47)), 'mason': (-3.6, -26.4, 24),
    'treader': (-10.083, -23.309, 100, 0.555), 'laundress': (-45.68, 59.05, 90),
    'ewe-graze': (-49.7, 17.7, 250), 'ewe-stand': (-53.3, 15.4, 75), 'pup-red': (-42.95, 18.75, 120), 'pup-black': (-42.30, 18.20, 215),
    'hatch-newt': (-49.7, 17.7, 250), 'hatch-ember': (-53.3, 15.4, 75), 'hatch-ram': (-48.376, 10.14, 30), 'hatch-hoopoe': (-39.05, 16.65, 72), 'hatch-lop': (-47.4, 20.0, 20),
    'hatch-moth': (-48.0, 12.2, 205), 'hatch-antler': (-43.15, 16.60, 48), 'hatch-quartz': (-40.1, 10.7, 80),
    'hatch-feeler': (-44.44, 12.48, 288),                             # alone in the nest by the way in, curled up
    'hatch-hatched': (-41.815, 17.48, 300),                           # half out of its egg, in the keeper's arm
}
FLOCK = [(-49.7, 17.7, 250), (-53.3, 15.4, 75), (-51.7, 12.9, 200), (-45.0, 10.2, 330), (-47.4, 20.0, 20), (-48.0, 12.2, 205), (-44.4, 12.6, 150)]


def merlon(run, k):
    """Where a merlon of civic.town_wall()'s is, and the way its walk lies."""
    if run == 'w':
        return place(-63.5, WALK + 0.28, 152 - (k + 0.5) * 186 / 84, 90)
    if run == 'n':
        return place(-63 + (k + 0.5) * 122 / 55, WALK + 0.28, -34.5, 0)
    return place(-63 + (k + 0.5) * 53.4 / 24, WALK + 0.28, 152.5, 180)


def rails():
    """The walk's rail, open at each tower and each stair's landing."""
    y = WALK - 0.45 + 0.45
    w, n, s = -62.16, -33.16, 151.16
    t = things.TOWER['w'] / 2
    return west.of('wall').rail([
        ((w, -33.1), (w, 17.0 - t), y), ((w, 17.0 + t), (w, 84.0 - t), y), ((w, 84.0 + t), (w, 151.1), y),
        ((-62.1, n), (-30.0 - t, n), y), ((-30.0 + t, n), (16.3, n), y), ((18.4, n), (55.9, n), y),
        ((-62.1, s), (-51.5 - t, s), y), ((-51.5 + t, s), (-13.25, s), y),
    ])


def flock_shade():
    """The still shadow of a flock that hardly moves: a body inside each fleece, for the district's shadow map."""
    m = tkit.Model('flock-shade')
    inside = geo(ball(0.11, (0, 0.58, -0.04), 2, (1.0, 1.0, 2.4)))
    m.add('stone-cloth-cream', scatter(inside, [place(x, 0, z, yaw) for x, z, yaw in FLOCK]), 'day')
    m.light((-42.07, 1.62, 17.20), 'lit-window', 0.7, 0.05, 'night')      # of what hangs in the goat's crook, by his cheek, without a halo; how strong it is is west.js's (lamps)
    return m


def taken(x, z):
    """Where nothing grows: under a thing, on a path, in a wall."""
    if x < -61.8 or z < -32.9 or z > 150.9 or math.hypot(x, z) < 16.9:
        return True
    if -38.9 < x < -26.4 and 37.4 < z < 75.0 or x > -27.6 and z > 13 and z < 91 or x > -26.9 and z >= 91:
        return True
    if any(math.hypot(x - sx, z - sz) < r for (sx, sz, _), r in ((SPOTS[k], q) for k, q in (('crane', 4.4), ('lodge', 0), ('sand', 1.9), ('drums', 2.2), ('boards', 2.0), ('blocks', 2.4), ('works-board', 1.0), ('kit-cart', 1.6), ('well', 1.9), ('packing', 1.8), ('coop', 1.5), ('drying', 0.6), ('hay-barn', 3.4), ('scaffold', 2.6)))):
        return True
    if any(abs(x - tx) < 3.5 and abs(z - tz) < 3.6 for tx, tz, _ in TOWERS) or abs(x + 1.2) < 4.2 and z < -29.6 or any(abs(x - bx) < 1.4 and abs(z - bz) < 1.6 + 0.9 for bx, bz, *_ in BEDS):
        return True
    return abs(x + 47) < 3.4 and abs(z - 2.5) < 2.9 or any(sx - 0.4 < x < sx + 10.8 and abs(z - sz) < 1.1 for sx, sz in STAIRS)


PATHS = {
    'north': [(-35.6, 11.5), (-31.5, 5.0), (-26.5, -3.5), (-21.5, -13.0), (-12.5, -18.9), (-2.0, -20.6), (7.0, -19.6), (15.0, -17.5), (21.5, -9.0), (26.0, 1.0)],
    'stair': [(0.6, -21.6), (2.4, -25.5), (4.0, -29.4), (6.4, -32.0)],
    'taverns': [(-36.5, 35.8), (-41.2, 40.0), (-41.8, 49.0), (-42.2, 56.0), (-42.4, 66.0), (-41.4, 75.0), (-43.0, 84.0), (-44.4, 95.0), (-42.0, 108.0), (-37.0, 124.0), (-30.0, 138.0), (-25.0, 148.4)],
}


# Where the earth is laid again in small cells to carry the shade of what stands on it: x, z, half across, half deep, yaw.
STANDS = [(-9.6, -24.9, 3.0, 4.6, 100), (-5.8, -16.2, 3.9, 1.7, 200), (-1.2, -31.0, 4.4, 1.9, 0), (4.4, -26.6, 1.6, 2.4, 205), (9.5, -26.8, 1.8, 0.9, 0), (-14.9, -30.0, 2.9, 1.5, 14), (-9.9, -30.3, 2.7, 1.7, 0), (16.2, -25.2, 2.3, 1.7, 20), (20.6, -27.6, 2.4, 1.3, 80), (-3.4, -25.7, 1.3, 1.2, 24), (3.6, -28.7, 0.8, 0.8, 0),
          (-55.0, -4.0, 4.6, 3.6, 28), (-46.9, 3.2, 4.0, 3.6, 15), (-49.0, 10.5, 2.0, 1.2, 30), (-52.4, 10.2, 1.5, 1.4, 0), (-40.1, 10.7, 1.1, 0.9, 24), (-41.0, 16.7, 1.0, 0.8, 25), (-42.95, 18.75, 0.9, 0.9, 0), (-48.6, 13.6, 0.7, 0.7, 0),
          (-46.6, 62.4, 1.5, 1.4, 270), (-39.8, 45.1, 2.7, 1.3, 270), (-39.4, 65.3, 2.5, 1.0, 270), (-39.36, 69.3, 1.2, 0.80, 270, 0.20), (-39.08, 41.1, 0.42, 0.42, 270, 0.17), (-43.4, 71.6, 1.9, 1.9, 0), (-40.4, 52.2, 1.8, 1.6, 270)] + [(x, z, 1.6, 2.9, 0) for x, z, *_ in BEDS] + [(x, z, 1.7, 1.7, 0) for x, z in ((-52, 52), (-48, 88), (-36, 118), (-44, 140), (-50, -12), (-40, -22), (-34, -2), (-58, 27), (-30, 100), (-52, 136))]


def whole(model):
    """A model's odd pieces joined, a material at a time: three alike of a dozen triangles would each be a part of the file and a draw of their own."""
    for key, geos in model.parts.items():
        laid = [g for g in geos if isinstance(g, tkit.Scattered)]
        model.parts[key] = laid + ([tkit.merge([g for g in geos if not isinstance(g, tkit.Scattered)])] if len(laid) < len(geos) else [])
    return model


# What is always seen together is drawn together: a group is one draw a material, however many things are in it.
TOGETHER = {**dict.fromkeys(('crane', 'scaffold', 'lodge', 'kit-cart', 'works-board', 'yard-stock'), 'yard'),
            **dict.fromkeys(('drying', 'packing', 'well', 'coop', 'taverns-back', 'kitchen'), 'west-back'),
            **dict.fromkeys(('wall-lamps', 'cressets-w', 'cressets-n', 'cressets-s', 'wall-towers'), 'wall-posts')}


# What stands here: (the name TOWN_WEST knows it by, which module of polish/west/ or west_things.py makes it, by what function, its place).
MADE = [
    ('crane', 'yard', 'crane'), ('scaffold', 'yard', 'scaffold'), ('lodge', 'yard', 'lodge'), ('kit-cart', 'yard', 'kit_cart'), ('works-board', 'yard', 'works_board'),
    ('drying', 'backs', 'drying'), ('packing', 'backs', 'packing'), ('well', 'backs', 'well'), ('coop', 'backs', 'coop'), ('hay-barn', 'backs', 'hay_barn'),
]


def own():
    at = lambda key: place(SPOTS[key][0], 0, SPOTS[key][1], SPOTS[key][2])
    out = []
    if west.wanted('wall-stair'):
        stair = civic.wall_stair()
        out += [(stair, place(x, 0, z), None, 'wall-stair-%d' % k) for k, (x, z) in enumerate(STAIRS)]
    for key, module, name in MADE:
        if west.wanted(key):
            out.append((getattr(west.of(module), name)(), at(key), None, key))
    if west.wanted('drying'):                                         # by night a mouse hangs out the washing, and stands on a box for it
        from districts import west_cast
        from polish import market
        box, (x, z, yaw) = tkit.Model('mouse-box'), PEOPLE['laundress']
        market.stood_on(box, np.eye(4), 0.53, west_cast.MOUSE_BOX - 0.002, 0.39, 'washing')
        out.append((box, place(x, 0, z, yaw), None, 'drying'))
    if west.wanted('lodge'):
        out.append((west.of('yard').lodge_day(), at('lodge'), None, 'lodge'))
    if west.wanted('stock'):
        yard_ = west.of('yard')
        out += [(model, at(key), None, 'yard-stock') for key, model in yard_.stock().items()]
        out += [(yard_.fire(), place(3.6, 0, -28.7), None, 'yard-stock'), (yard_.banker(), place(-3.6, 0, -26.4, 24), None, 'yard-stock')]
    if west.wanted('field'):
        backs = west.of('backs')
        out += [(backs.vineyard(5, 26.0, 2.3), at('vineyard'), None, 'vineyard'), (backs.harvest(), at('harvest'), None, 'harvest'), (backs.field_wall(FIELD), np.eye(4), None, 'vineyard')]
    if west.wanted('kitchen'):
        beds = [west.of('backs').kitchen_bed(crop=k) for k in range(3)]
        out += [(beds[crop], place(x, 0, z, 0), None, 'kitchen') for x, z, _, crop in BEDS]
    if west.wanted('taverns-back'):
        backs = west.of('backs')
        out += [(backs.woodpile(), place(-38.62, 0, 65.4, 270), None, 'taverns-back'), (backs.jars(), np.eye(4), None, 'taverns-back'), (backs.hens(HENS), np.eye(4), None, 'taverns-back'), (backs.back_wall(), np.eye(4), None, 'taverns-back')]
    if west.wanted('wall-posts'):
        wall = west.of('wall')
        core, basket, lamp = wall.core(), wall.cresset(), wall.wall_lamp()
        out += [(model, place(x, 0, z, yaw), None, 'wall-towers') for k, (x, z, yaw) in enumerate(TOWERS) for model in (core, wall.tower(k), wall.post_day())]
        out += [(basket, merlon(*c), None, 'cressets-' + c[0]) for c in CRESSETS]
        out += [(lamp, place(x, 3.35, z, yaw), None, 'wall-lamps') for x, z, yaw in LAMPS]
        out.append((rails(), np.eye(4), None, 'wall-rail'))
    if west.wanted('wall-dress'):
        out.append((west.of('wall').dress(), np.eye(4), None, 'wall-dress'))
    if west.wanted('fold-things'):
        out += [(west.of('ground').small(FLOCK), np.eye(4), None, 'west-small'), (flock_shade(), np.eye(4), None, 'west-small')]
    if west.wanted('drum'):
        out.append((west.of('rotunda').drum(), np.eye(4), None, 'drum-dress'))
    if west.wanted('green'):
        ground = west.of('ground')
        grown, floor = ground.green(PATHS, taken)
        out += [(grown, np.eye(4), None, 'west-green'), (floor, np.eye(4), None, 'ground'), (ground.paths(PATHS), np.eye(4), None, 'west-paths')]
    if west.wanted('shade'):
        out.append((west.of('ground').shaded(STANDS), np.eye(4), None, 'west-shade'))
    thrift, often = west.of('thrift').thrift, collections.Counter(id(model) for model, *_ in out)
    small = {}
    for model, M, _, _ in out:
        if id(model) not in small:
            alone = often[id(model)] == 1
            small[id(model)] = thrift(whole(model), M if alone else np.eye(4), alone)
    return [(small[id(model)], M, layer, TOGETHER.get(group, group)) for model, M, layer, group in out]


def cast(layer, only=None):
    return {} if layer == 'shell' else west_cast.cast(layer, PEOPLE, only)
