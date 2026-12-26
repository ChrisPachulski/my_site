# The plan: where everything stands. The Workshop's centre is the origin, south is +z, and the
# wall encloses x -63..59, z -34..152: the storyboard's 122 by 186 m.
#
#   town()      every model with where it goes: [(model, 4x4, only)], only being None, 'day' or 'night'
#   CAMERAS     the twenty boards' cameras, by board number
#
# Positions were taken off the approved plan (boards/15-plan) at 8.3 px to the metre.
import math

import bpy  # noqa: F401
import numpy as np

import buildings
import civic
import flora
import places
import props
import tkit
from tkit import place

FLOOR = 0.45                                                   # the Workshop's floor above the piazza

A = {'kind': 'arch'}
A0 = {'kind': 'arch', 'shop': False}
D = {'kind': 'door'}
Wd = {'kind': 'window'}
B = {'kind': 'blank'}

# name: (w, d, centre x, centre z, yaw, front bays, options)
HOUSES = {
    'row-west':   (37.0, 12.0, -32.6, 56.2, 90, [A, A, A, A, A, A], dict(awnings=range(6), plaster='stone-plaster-ochre', dormers=4, chimneys=3)),
    'smithy':     (14.0, 12.0, 32.6, 44.0, 270, [Wd, dict(A0, w=3.4, spring=2.3), B], dict(plaster='stone-plaster-rose', dormers=2, chimneys=1, day_roof='hip', unlit=(2,))),
    'counting':   (13.2, 12.0, 32.6, 58.4, 270, [Wd, dict(A0, w=3.2), Wd], dict(plaster='stone-plaster', dormers=2, chimneys=1)),
    'bakery':     (13.6, 12.0, 32.6, 72.2, 270, [A, D, A0], dict(plaster='stone-plaster-ochre', dormers=2, chimneys=2, awnings=(0,), awning_mat='stone-cloth-cream')),      # its third arch is walked through (interiors/rooms.py)
    'schola':     (21.2, 14.0, -16.0, 87.6, 180, [Wd, Wd, dict(A0, w=2.4, spring=2.2), Wd, Wd], dict(plaster='stone-plaster', dormers=3, chimneys=1, lanterns=False, jet=0.0, day_roof='gable_x', day_pitch=20)),
    'domus':      (17.0, 16.0, -12.3, 110.5, 90, [A, Wd, {'kind': 'round'}, Wd, A], dict(plaster='stone-plaster-ochre', floors=2, dormers=3, chimneys=2, awnings=(0,), night_floors=1)),
    'insula-w':   (15.0, 14.0, -11.3, 128.5, 90, [A, A, D, A], dict(plaster='stone-plaster-rose', floors=2, dormers=2, chimneys=1, night_floors=1, awnings=(1,), awning_mat='stone-cloth-cream')),
    'insula-e':   (15.0, 14.0, 11.3, 108.4, 270, [D, A, A, A], dict(plaster='stone-plaster-rose', floors=2, dormers=2, chimneys=2, awnings=(1, 2, 3), night_floors=1)),
    'house-se':   (11.0, 11.0, 9.8, 144.6, 270, [D, dict(A0, w=1.25, spring=2.1)], dict(plaster='stone-plaster-ochre', dormers=1, chimneys=1)),       # its second arch no wider than the gate's tower leaves it
}

TREES = {
    'pine':    [(-40, -22), (30, -24), (-34, -2), (40, -6), (-58, 27), (53.5, 33), (-30, 100), (40, 116), (-52, 150 - 14)],
    'cypress': [(-23.6, 24.5), (-21.2, 30.4), (24.6, 24.5), (21.2, 30.4), (-60, 40), (-60, 70), (-60, 100), (-60, 130), (50, 78), (50, 100), (24.4, 119.8), (24.4, 136.2), (7.0, 136.2), (-60, 6)],
    'olive':   [(-52, 52), (-19.5, 27), (20, 27.5), (44, 51.5), (-48, 88), (-36, 118), (-44, 140), (46, 134), (36, 146), (-50, -12), (48, -20)],
}
OUTSIDE = {
    'pine':    [(-90, 20), (-110, 90), (85, 60), (100, 140), (-20, -70), (40, -80), (-80, 170), (30, 200), (-40, 215), (120, 10), (-130, -30), (90, 190)],
    'cypress': [(-80, 60), (-76, 120), (78, 20), (82, 110), (12, 176), (-12, 190), (14, 205), (-100, 0), (70, -50), (-30, -60)],
}
OLD_OLIVE = (7.9, 81.8)
STALLS = [(-15.4, 44.6, 200, 'stone-cloth-cream'), (-14.6, 65.4, 160, 'stone-cloth-red'), (14.6, 66.4, 20, 'stone-cloth-violet')]
LINES = [96.0, 103.5, 112.0, 123.0, 133.0]                # across the cardo: laundry by day, lamps after hours


def face(yaw, cx, cz, half_depth, u, out=0.0, y=0.0):
    """A point u metres to the viewer's right of a house's front centre and out metres before it."""
    a = yaw * tkit.RAD
    return (cx + math.sin(a) * (half_depth + out) + math.cos(a) * u, y, cz + math.cos(a) * (half_depth + out) - math.sin(a) * u)


_cache = {}
_placed = {}


def once(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def town():
    out = []

    def put(model, M=None, only=None):
        M = np.eye(4) if M is None else M
        out.append((model, M, only))
        _placed[id(model)] = M
        return model

    put(once('rotunda', civic.rotunda), place(0, FLOOR, 0))
    put(once('ground', civic.ground))
    put(once('line', civic.graph_line))
    put(once('fountain', civic.fountain), place(0, 0, 55.0))
    put(once('wall', civic.town_wall))
    put(once('gate', civic.gate), place(0, 0, 152.0))
    put(once('aqueduct', civic.aqueduct), place(57.4, 0, 59.0, 90))
    put(once('hills', civic.hills))

    for name, (w, d, cx, cz, yaw, front, opt) in HOUSES.items():
        put(once(name, lambda: buildings.house(name, w, d, front, **opt)), place(cx, 0, cz, yaw))
    w, d, cx, cz, yaw = HOUSES['schola'][:5]
    put(once('porch', lambda: places.schola_porch(w, d, 4.3)), place(cx, 0, cz, yaw))
    put(once('shrine', places.shrine), place(16.0, 0, 89.0, 180))
    put(once('odeon', places.odeon), place(46.5, 0, 14.0, 90))
    put(once('fold', places.fold), place(-47.0, 0, 14.0, 0))
    put(once('garden', places.garden), place(15.7, 0, 128.0, 0))
    put(once('dovecote', places.dovecote), place(-9.6, 0, 143.0, 90))

    # the trades' gear before their doors
    put(once('forge', props.forge), place(*face(270, 32.6, 44.0, 6.0, 4.6, 1.3), 270))
    put(once('mensa', props.counting_table), place(*face(270, 32.6, 58.4, 6.0, -5.0, 2.4), 270))      # north of its house's arch, which is walked through (interiors/rooms.py)
    put(once('oven', props.oven), place(*face(270, 32.6, 72.2, 6.0, -5.6, 2.2), 270))
    put(once('tavern-table', lambda: props.table_set(1.5, 0.9, 3, 'tavern')), place(-23.6, 0, 47.4, 90))
    put(once('tavern-table2', lambda: props.table_set(1.3, 0.8, 2, 'tavern2')), place(-23.9, 0, 60.5, 80))
    for sign, hname, u in (('amphora', 'row-west', -7.4), ('amphora', 'row-west', 5.3), ('hammer', 'smithy', -2.35), ('coin', 'counting', -2.25), ('loaf', 'bakery', 2.4), ('amphora', 'insula-e', 2.0), ('amphora', 'insula-w', -2.0)):
        w, d, cx, cz, yaw = HOUSES[hname][:5]
        put(once('sign-' + sign, lambda: props.hanging_sign(sign)), place(*face(yaw, cx, cz, d / 2, u, 0.0, 2.95 if hname == 'row-west' else 3.5), yaw))      # the row's hang on its piers, under the awnings
    for k, (x, z, yaw, cloth) in enumerate(STALLS):
        put(once('stall%d' % k, lambda: props.stall(k, cloth)), place(x, 0, z, yaw))
    put(once('cart', props.cart), place(-1.2, 0, 118.0, 180))
    for k, z in enumerate(LINES):
        put(once('line%d' % k, lambda: props.line_across(9.6, seed=k, sag=0.55 + 0.1 * (k % 3))), place(0, 6.6 + 0.5 * (k % 2), z, (k * 37) % 13 - 6))
    for k, (x, z) in enumerate(((-22, 36.5), (22, 36.5), (-22, 75.4), (22.6, 79.0))):      # the last beside the bakery's way in, which is walked through
        put(once('brazier', props.torch), place(x, 0, z))
    for k, (x, z, yaw) in enumerate(((-7.5, 55, 90), (7.5, 55, 270), (0, 47.3, 0), (0, 62.7, 180))):
        put(once('bench', props.bench), place(x, 0, z, yaw))
    spots = [(-25.6, 71.6 - 6.17 * k - 2.4, 3, k) for k in range(6)] + [(25.8, 49.5, 2, 9), (25.8, 65.0, 3, 10), (-5.0, 97.0, 2, 11), (5.0, 99.6, 3, 12), (4.9, 117.2, 1, 13), (-5.0, 137.0, 2, 14), (-25.4, 79.0, 3, 15)]
    for x, z, n, seed in spots:
        put(once('amph%d' % seed, lambda: props.amphorae(n, seed)), place(x, 0.0 if abs(x) > 6 else 0.14, z))
    for k, (x, z) in enumerate(((-4.9, 104.5), (-4.9, 116.5), (5.0, 112.0), (-4.9, 124.0), (5.0, 139.5), (-13.0, 80.0), (-19.0, 80.0), (26.0, 39.5), (26.0, 53.0), (-26.0, 39.0))):
        put(once('pot%d' % (k % 4), lambda: props.pot_plant(k % 4, 0.4 + 0.1 * (k % 3))), place(x, 0.14 if abs(x) < 6 else 0.0, z))

    # what grows
    r = tkit.rng('trees')
    for kind, fn, hs in (('pine', flora.stone_pine, (10, 13)), ('cypress', flora.cypress, (8, 12)), ('olive', flora.olive, (4.6, 6))):
        for k, (x, z) in enumerate(TREES[kind]):
            h = hs[0] + (hs[1] - hs[0]) * r.random()
            v = k % 3
            put(once('%s%d' % (kind, v), lambda: fn((hs[0] + hs[1]) / 2, v)), place(x, 0, z, r.random() * 360, h / ((hs[0] + hs[1]) / 2)))
        for k, (x, z) in enumerate(OUTSIDE.get(kind, [])):
            v = k % 3
            put(once('%s%d' % (kind, v), lambda: fn((hs[0] + hs[1]) / 2, v)), place(x, -0.5, z, r.random() * 360, 1.0 + 0.4 * r.random()))
    old = once('old-olive', lambda: flora.olive(7.5, 'old', old=True))
    put(old, place(OLD_OLIVE[0], 0, OLD_OLIVE[1], 40))
    return out


def old_olive_boughs():
    """Where lanterns hang in the old olive (the town's frame)."""
    old = once('old-olive', lambda: flora.olive(7.5, 'old', old=True))
    M = place(OLD_OLIVE[0], 0, OLD_OLIVE[1], 40)
    return [tuple((M @ np.array([x, y, z, 1.0]))[:3]) for x, y, z, _ in old.anchors.values()]


def M_of(key):
    """Where a model built under key was (last) placed."""
    return _placed[id(_cache[key])]


def where(key, anchor):
    """An anchor of a placed model in the town's frame: (x, y, z, yaw)."""
    m = _cache[key]
    M = np.array(M_of(key))
    x, y, z, yaw = m.anchors[anchor]
    p = M @ np.array([x, y, z, 1.0])
    base = math.degrees(math.atan2(M[0][2], M[2][2]))
    return (p[0], p[1], p[2], yaw + base)


E = 1.62                                                        # a visitor's eye
CAMERAS = {
    '01-aerial':           {'pos': (88, 82, 192), 'look': (-4, 0, 66), 'fov': 36},
    '02-from-the-room':    {'pos': (0, E + FLOOR, 7.6), 'look': (0, E + FLOOR + 0.25, 55), 'fov': 50},
    '03-threshold':        {'pos': (0, E + FLOOR, 25.6), 'look': (0, E + 0.2, 56), 'fov': 62},
    '04-look-back':        {'pos': (-5.6, E, 63.6), 'look': (-0.6, 9.4, 26), 'fov': 62},
    '05-west-row':         {'pos': (-15.6, E, 58.2), 'look': (-27.5, 3.0, 43.5), 'fov': 58},
    '06-smithy':           {'pos': (17.6, E, 49.8), 'look': (27.2, 2.9, 41.6), 'fov': 56},
    '07-counting-house':   {'pos': (20.6, E + 0.1, 61.9), 'look': (25.4, 1.05, 58.2), 'fov': 56},
    '08-south-side':       {'pos': (1.4, E, 63.0), 'look': (0.0, 3.4, 110), 'fov': 64},
    '09-cardo':            {'pos': (1.0, E, 98.5), 'look': (0.0, 3.3, 140), 'fov': 62},
    '10-fold':             {'pos': (-33.4, E + 0.3, 25.2), 'look': (-46.5, 0.9, 12.5), 'fov': 56},
    '11-odeon':            {'pos': (54.8, 4.6, 20.4), 'look': (39.5, 2.2, 12.4), 'fov': 58},
    '12-garden':           {'pos': (1.9, E + 0.1, 128.3), 'look': (16, 1.45, 127.8), 'fov': 62},
    '13-companion':        {'pos': (-2.5, 0.66, 38.7), 'look': (0.9, 1.5, 33.0), 'fov': 48},
    '14-dome':             {'pos': (-22.4, E, 40.6), 'look': (-2.5, 13.6, 13), 'fov': 60},
    '15-plan':             {'pos': (-2, 400, 59.01), 'look': (-2, 0, 59), 'ortho': 196, 'roll': 0, 'size': (1300, 1800)},
    '16-library-shrine':   {'pos': (-8.6, E, 69.6), 'look': (-17.6, 2.9, 79.4), 'fov': 60},
    '17-gate':             {'pos': (1.2, E, 136.6), 'look': (-0.4, 4.6, 152), 'fov': 62},
    '18-follow':           {'pos': (0.6, E, 89.2), 'look': (0.2, 2.6, 130), 'fov': 60},
    '19-flight':           {'pos': (0.0, E, 50.0), 'look': (0.0, 20, 27), 'fov': 66},
    '20-oculus':           {'pos': (0.0, E + FLOOR, 2.2), 'look': (0.0, 17.5, -0.2), 'fov': 66},
}
