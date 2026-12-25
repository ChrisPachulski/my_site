# The west and north: behind the taverns, the fold, round the back of the rotunda, and the wall with its walk.
#
# This file is the district's own: what it adds to the plan (layout.py says where the storyboard's things stand), its detail and
# its figures. export_site.py asks it for:
#   HOME       {model name: 'west'}: the plan's models that are this district's wherever their middle is
#   own()      [(Model, 4x4, layer or None, group)]: what stands here that the plan has not: detail goes here. A group is what is drawn,
#              and left out of a frame, together: one a house, or a few metres of small things
#   cast(lay)  {figure id: what forecourt.cast() gives for one}: who stands here in a register (the ids are districts/west.js's)
# What the things are is in west_things.py, and who the people are in west_cast.py; here is where they stand. src/world/village/districts/west.js has the same numbers.
import math
import sys

import numpy as np

import civic
import flora
import layout
import parts
import props
import tkit
from districts import west_cast
from districts import west_things as things
from polish import west
from tkit import TAU, ball, block, geo, lathe, move, place, scatter, tube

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
    'hatch-stretch': (-49.7, 17.7, 100), 'hatch-pounce': (-53.3, 15.4, 75),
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
    return things.handrail([
        ((w, -33.1), (w, 17.0 - t), y), ((w, 17.0 + t), (w, 84.0 - t), y), ((w, 84.0 + t), (w, 151.1), y),
        ((-62.1, n), (-30.0 - t, n), y), ((-30.0 + t, n), (16.3, n), y), ((18.4, n), (55.9, n), y),
        ((-62.1, s), (-51.5 - t, s), y), ((-51.5 + t, s), (-13.25, s), y),
    ])


def yard():
    """The pups' basket, the keeper's stool and pail, the two bales by the way in and the lamp on its pole."""
    m = tkit.Model('west-small')
    B = place(-42.95, 0, 18.75, 120)
    side = [(q, y) for j in range(4) for q, y in ((0.345 + 0.017 * j, 0.005 + 0.046 * j), (0.372 + 0.017 * j, 0.028 + 0.046 * j))]      # wound in rush rope, coil on coil
    m.add('stone-rope', geo(lathe([(0, 0), *side, (0.40, 0.19), (0.365, 0.19), (0.31, 0.03), (0, 0.03)], 22)).xf(B @ np.diag([1.0, 1.0, 0.86, 1.0])), 'day')
    m.add('stone-cloth-blue', geo(flora.rough(ball(0.31, (0, 0.05, 0), 2, (1, 0.2, 0.86)), 0.02, 7, 3)).xf(B), 'day')
    stool = place(-40.95, 0, 16.55, 25)                                 # the keeper's stool, and the pail by it
    m.add('stone-timber', geo(tkit.join(tkit.cylinder(0.17, 0.045, (0, 0.40, 0), 12), *[tube([(0.10 * math.sin(a), 0.39, 0.10 * math.cos(a)), (0.17 * math.sin(a), 0, 0.17 * math.cos(a))], 0.02, 5) for a in (0.3, 2.4, 4.5)])).xf(stool))
    m.add('stone-timber-dark', geo(lathe([(0, 0), (0.12, 0), (0.15, 0.24), (0.135, 0.24), (0.11, 0.03), (0, 0.03)], 12)).xf(stool @ tkit.shift(0.42, 0, 0.1)))
    perch = place(-40.1, 0, 10.7, 24)                                   # two bales by the way in, where a hatchling sits after hours
    things.straw(m, scatter(things.bale(), [perch @ place(0.04 * k, 0.45 * k, 0, 6 * k) for k in range(2)]))
    pole = place(-48.6, 0, 13.6, 20)                                    # a lamp on a pole in the middle of the fold, and what the keeper's own throws
    m.add('stone-timber', geo(tube([(0, -0.2, 0), (0.03, 1.4, 0), (0, 2.6, 0), (0.12, 2.86, 0), (0.42, 2.9, 0)], [0.05, 0.045, 0.036, 0.032, 0.026], 6)).xf(pole))
    lamp = tkit.Model('pole-lamp')
    parts.lantern(lamp, place(0.4, 2.86, 0), 'night', 143.0)
    m.take(lamp, pole)
    return m


def crook_light():
    """What the lamp in the keeper's crook throws round them after hours: over their shoulder, so it does not bleach them."""
    m = tkit.Model('crook-light')
    m.light((-42.7, 1.9, 16.3), 'lit-wisp', 90.0, 0.2, 'night')
    return m


def nests():
    """After hours each hatchling has its ring of twigs, and where the pups' basket is by day there is one with the eggs still to come."""
    m = tkit.Model('nests')
    r = tkit.rng('nests')
    ring = geo(flora.rough(lathe([(0.0, 0.012), (0.36, 0.015), (0.42, 0.09), (0.47, 0.115), (0.55, 0.06), (0.60, -0.02)], 15), 0.05, 13, 5))
    wound = lambda a, y, q, long: [(q * math.cos(a + t), y + 0.05 * math.sin(3 * t + a), q * math.sin(a + t)) for t in (0.0, long / 2, long)]
    stalks = geo(tkit.join(*[tube(wound(TAU * r.random(), 0.05 + 0.09 * r.random(), 0.40 + 0.18 * r.random(), 0.6 + 0.5 * r.random()), 0.012, 3) for _ in range(26)]))
    at = [place(x, 0, z, yaw + 60, 1.0) for x, z, yaw in FLOCK] + [place(-42.95, 0, 18.75, 30, 0.8)]
    m.add('stone-bark', scatter(ring, at), 'night')
    m.add('stone-timber', scatter(stalks, at), 'night')
    egg = geo(lathe([(0, 0), (0.055, 0.02), (0.085, 0.085), (0.070, 0.155), (0.034, 0.200), (0, 0.212)], 12))
    for mat, at_ in (('stone-scale-teal', [(0.02, 0.10, 8), (-0.11, -0.06, -14)]), ('stone-fur-fox', [(0.12, -0.07, 12)])):
        m.add(mat, scatter(egg, [place(-42.95 + x, 0.03, 18.75 + z, 40 * x) @ tkit.rot('z', tilt) for x, z, tilt in at_]), 'night')
    return m


def flock_shade():
    """The still shadow of a flock that hardly moves: a body inside each fleece, for the district's shadow map."""
    m = tkit.Model('flock-shade')
    inside = geo(ball(0.11, (0, 0.58, -0.04), 2, (1.0, 1.0, 2.4)))
    m.add('stone-cloth-cream', scatter(inside, [place(x, 0, z, yaw) for x, z, yaw in FLOCK]), 'day')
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


def green():
    """Grass in drifts, stones, low scrub, and straw and chaff where the beasts are, over the ground detail.py leaves bare."""
    m = tkit.Model('west-green')
    r = tkit.rng('west-green')
    line = [np.array(p) for way in PATHS.values() for a, b in zip(way, way[1:]) for p in [np.array(a) + (np.array(b) - np.array(a)) * t for t in np.linspace(0, 1, max(2, int(math.dist(a, b) / 1.2)))]]
    line = np.array(line)
    away = lambda x, z: float(np.min(np.hypot(line[:, 0] - x, line[:, 1] - z)))
    blades, stones = [], []

    def tuft(x, z, k=1.0):
        blades.append(things.coarse(r, x, -0.047, z, 0.78 * k, squash=(0.42, 0.55, 0.8)[int(3 * r.random() ** 1.6)], step=30))
    fresh = lambda x, z: z > 79 or z < -4.2                             # detail.py has sown between these
    tries = 0
    while len(blades) < 390 and tries < 40000:
        tries += 1
        x, z = r.uniform(-61, 27), r.uniform(-32.5, 150)
        if taken(x, z) or not fresh(x, z) and r.random() < 0.86:
            continue
        d = away(x, z)
        drift = 0.5 * math.sin(x * 0.31 + 1.0) + 0.5 * math.sin(z * 0.27 + 0.12 * x) + 0.35 * math.sin(x * 0.9 - z * 0.7)
        if d < 0.85 or drift + 1.4 * r.random() < (0.25 if d < 1.7 else 0.8):
            continue
        for _ in range(1 + int(2.6 * r.random())):
            tuft(x + 0.5 * r.gauss(0, 0.6), z + 0.5 * r.gauss(0, 0.6))
    for _ in range(150):                                                # along the wall's foot, and round the things that stand still
        x, z = (-61.75 + 0.4 * r.random(), r.uniform(84, 150)) if r.random() < 0.6 else (r.uniform(-60, 27), -32.85 + 0.35 * r.random())
        if not any(abs(x - tx) < 3.6 and abs(z - tz) < 3.6 for tx, tz, _ in TOWERS) and not (-5.2 < x < 2.8 and z < -29) and not (7.4 < x < 18.8 and z < -31):
            tuft(x, z, 1.25)
    for x, z, n, wide in ((-15.4, -30.4, 9, 2.2), (15.4, -25.0, 8, 1.9), (20.6, -27.6, 8, 2.0), (-43.4, 71.6, 7, 1.8), (-39.6, 47.6, 4, 0.7), (6.8, -16.6, 5, 2.2), (-55.6, -5.2, 12, 4.1), (9.5, -27.0, 4, 1.4), (-44.5, 56.2, 4, 0.8), (-44.5, 63.8, 4, 0.8), (-48.0, 88.0, 7, 2.6)):
        for k in range(n):
            a = r.random() * TAU
            tuft(x + wide * math.sin(a), z + wide * math.cos(a), 0.8)
    m.add('stone-blade-grass', scatter(flora.card(1.0), blades))
    while len(stones) < 215:
        x, z = r.uniform(-61, 27), r.uniform(-32.5, 150)
        if not taken(x, z) and fresh(x, z):
            stones.append(things.coarse(r, x, -0.047, z, (0.03, 0.045, 0.08, 0.16)[int(4 * r.random() ** 1.7)], squash=0.7, step=45))
    m.add('stone-tufa', scatter(geo(ball(1.0, (0, 0.2, 0), 1)), stones))
    shrubs, ways = [], things.sprays('scrub', (0.42, 0.55, 0.68), 0.45, 24)
    for k, (x, z) in enumerate(((-57.5, 92), (-37.6, 98.5), (-39.4, 82.5), (-58.4, 134), (-46.5, 146), (-33.5, 129), (-31.5, 112), (-24.5, -29.8), (-44.5, -28), (-55.5, -24), (24.4, -30.8), (-29.5, -9), (24.5, -14), (-40.4, 77.4), (-58.8, 77.5), (-37, 146.5))):
        s = 0.46 + 0.36 * r.random()
        lumps = [(x + s * 0.8 * math.sin(2.1 * j + k), s * (0.5 + 0.15 * j), z + s * 0.8 * math.cos(2.1 * j + k), s * (0.75 + 0.2 * r.random()), 0.85) for j in range(3)]
        shrubs += [things.leafed(ways, r, *M[:3, 3]) for M in flora.foliage(lumps, 34, 0.52, ('west-scrub', k), n=1).mats]
    m.add('stone-sprig-box', scatter(flora.card(n=1), shrubs))
    straw = []
    for cx, cz, wide, n in ((-47, 14, 7.4, 80), (-55.0, -3.4, 2.8, 48), (-47.0, 5.4, 1.4, 26), (-40.9, 52.2, 1.5, 24), (-39.9, 45.6, 1.4, 14)):
        for _ in range(n):
            a, d = r.random() * TAU, wide * r.random() ** (0.5 if n > 100 else 0.8)
            straw.append(things.coarse(r, cx + d * math.sin(a), 0.0, cz + d * math.cos(a), 1.0, step=20) @ np.diag([0.008, 0.006, 0.09, 1.0]))
    m.add('stone-bread', scatter(geo(tube([(0, 0.6, -1.0), (0, 1.6, 0.0), (0, 0.6, 1.0)], 1.0, 3)), straw))
    return m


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
        tower, basket, lamp = wall.tower(), wall.cresset(), wall.wall_lamp()
        out += [(tower, place(x, 0, z, yaw), None, 'wall-towers') for x, z, yaw in TOWERS]
        out += [(basket, merlon(*c), None, 'cressets-' + c[0]) for c in CRESSETS]
        out += [(lamp, place(x, 3.35, z, yaw), None, 'wall-lamps') for x, z, yaw in LAMPS]
        out.append((rails(), np.eye(4), None, 'wall-rail'))
    if west.wanted('fold-things'):
        out += [(yard(), np.eye(4), None, 'west-small'), (flock_shade(), np.eye(4), None, 'west-small'), (nests(), np.eye(4), None, 'west-small'), (crook_light(), np.eye(4), None, 'west-small')]
    if west.wanted('drum'):
        out.append((west.of('rotunda').drum(), np.eye(4), None, 'drum-dress'))
    if west.wanted('green'):
        out.append((green(), np.eye(4), None, 'west-green'))
        out += [(things.flags(way, name), np.eye(4), None, 'west-paths') for name, way in PATHS.items()]
    return [(whole(model), M, layer, TOGETHER.get(group, group)) for model, M, layer, group in out]


def cast(layer):
    return {} if layer == 'shell' else west_cast.cast(layer, PEOPLE)
