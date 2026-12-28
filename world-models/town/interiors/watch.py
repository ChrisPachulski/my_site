# The watch: the east tower of the south gate (rooms.py 'watch'), the room of the post "My Computers Talk Behind My Back". One machine there does nothing but watch the
# other four, and so does this tower. In its middle stands a signal lamp with four barrels, a lid on each, laid on the four towers of the town's wall; behind it hangs the
# town itself in relief, with a light in each of those. On the north wall two slates with a glass pipe between them, and the key that has to go down before a line has
# really been sent; on the south wall a tower that is asleep, a cap pulled over its battlements, and two keys that are cut alike; by the door the watch's log.
#
#   blender --background --python watch.py -- day|night FOLDER        (scripts/build-interior.mjs runs it)
#
# Every place in it is in the site's frame, metres, y from the room's own floor; src/world/village/interiors/plan.js has the same stands as solids. The shell is
# towerkit.py's, which the customs desk across the passage has too. What is written, the beams and the flames are the site's (watch.js).
import math
import os
import sys

import bmesh  # noqa: F401
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import layout                                                 # noqa: E402
import sculpt as S                                            # noqa: E402
import tkit                                                   # noqa: E402
from tkit import TAU, ball, block, cylinder, geo, lathe, loft, place, prism, rot, run_moulding, shift, tube, turn      # noqa: E402
from interiors.room import Room                               # noqa: E402
from interiors.rooms import ROOMS                             # noqa: E402
from interiors.scan import cast                               # noqa: E402
from interiors.shapes import jug, ring                        # noqa: E402
from interiors.things import turned                           # noqa: E402
from interiors.towerkit import Kit, spot, toward, upright, ways      # noqa: E402

MODE, FOLDER = sys.argv[sys.argv.index('--') + 1:][:2]
DAY = MODE == 'day'
room = Room('watch', MODE)
kit = Kit(room, ROOMS['watch'])
FIRE, SKY, DOOR = 0, 1, 2                                      # the light map's three: the signal lamp; what falls down the shaft, and after hours the small lamps; the door and the slit
at, rng, framed = place, kit.rng, kit.framed
LAMP = (5.75, 152.0)                                           # the signal lamp's middle
BRASS, OAK = 'watch-brass', 'watch-oak'


def rivet(r, h=0.6, seg=7):
    """A rivet's head on a flat piece, its top toward +z, in a few triangles."""
    return upright(lathe([(r, 0), (r * 0.74, r * h * 0.72), (0, r * h)], seg))


# -- the town on the wall

SCALE, TOWN = 0.0125, (60.0, -66.0)                            # one to eighty; the town's z at the map's middle, and the x at its foot
HIGH, WIDE = 126 * SCALE, 196 * SCALE
FOOT = 0.93                                                    # the map's lower edge
MAP = kit.far_wall(152.0)
TOWERS = ((-30.0, -33.2), (-62.2, 17.0), (-62.2, 84.0), (-51.5, 151.2))      # where the wall's four stand (districts/west_things.py), from the left


def on_map(x, z, y=0.0):
    """A spot of the town on the map: along the wall, up it, and out from it."""
    return (z - TOWN[0]) * SCALE, FOOT + (x - TOWN[1]) * SCALE, 0.052 + y * SCALE


def town_map():
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, MAP @ M, **k)      # noqa: E731
    put('watch-map', block(-WIDE / 2, WIDE / 2, FOOT, FOOT + HIGH, 0.0, 0.052, bevel=0), mapped=True, only=[(-1, 0, 0)])
    framed(MAP @ shift(0, FOOT + HIGH / 2, 0), WIDE, HIGH, OAK, 0.075, 0.095, dice=0.5)
    framed(MAP @ shift(0, FOOT + HIGH / 2, 0.052), WIDE - 0.03, HIGH - 0.03, 'gilt', 0.015, 0.016)
    P = lambda x, z, y=0.0, yaw=0.0: shift(*on_map(x, z, y)) @ rot('z', yaw)      # noqa: E731      its +z out of the wall, its +x to the south
    for name, (w, d, cx, cz, yaw, _, more) in layout.HOUSES.items():
        # along the south is x here, along the east y: a house that looks east or west has its front along z
        long_, deep = (w, d) if yaw % 180 else (d, w)
        a, b, h = long_ * SCALE / 2, deep * SCALE / 2, (9.0 if more.get('floors') else 6.6) * SCALE
        Q, r = P(cx, cz), rng(name)
        put('watch-house', block(-a, a, -b, b, -0.01, h, bevel=0), Q, tone=0.25 + 0.6 * r.random(), dice=0.12)
        o, e, up = 0.010, -0.002, h + min(a, b) * 0.72      # its eaves stand out, its gables do not: the next house is a hand's breadth on
        if a > b:
            roof = [[(q * (a + e), -b - o, h - 0.004), (q * (a + e), 0, up), (q * (a + e), b + o, h - 0.004)] for q in (-1, 1)]
        else:
            roof = [[(-a - o, q * (b + e), h - 0.004), (0, q * (b + e), up), (a + o, q * (b + e), h - 0.004)] for q in (-1, 1)]
        put('watch-tile', loft(roof), Q, tone=0.3 + 0.5 * r.random(), dice=0.09)
        n = max(2, int(max(a, b) / 0.020))
        for k in range(1, n):                                    # the ridges of its tiles
            u = -max(a, b) + 2 * max(a, b) * k / n
            for s in (-1, 1):
                line = [(u, s * (b + o), h), (u, 0, up + 0.001)] if a > b else [(s * (a + o), u, h), (0, u, up + 0.001)]
                put('watch-tile', tube(line, 0.0026, 3, caps=False), Q, tone=0.15)
    # The Workshop: its drum and dome, its porch.
    Q = P(0, 0)
    dome = [(0.0, 0.272), (0.040, 0.270), (0.040, 0.262), (0.095, 0.248), (0.140, 0.222), (0.172, 0.186), (0.180, 0.180), (0.180, 0.172), (0.190, 0.168), (0.190, 0.158), (0.199, 0.156), (0.199, 0.112), (0.206, 0.110), (0.206, 0.102), (0.199, 0.100), (0.199, 0.0)]
    put('statuary', upright(lathe(dome[::-1], 36)), Q, tone=0.6)
    put('statuary', [block(0.17, 0.245, -0.145, 0.145, 0, 0.165, bevel=0.002), block(0.375, 0.40, -0.16, 0.16, 0, 0.010, bevel=0.002)], Q, tone=0.5)
    put('statuary', [upright(cylinder(0.0062, 0.112, (0, 0.066, 0), 8, 0)).xf(shift(0.372, -0.135 + 0.27 * k / 7, 0)) for k in range(8)], Q, tone=0.7)
    put('watch-tile', loft([[(0.235, -0.150, 0.125), (0.235, 0, 0.180), (0.235, 0.150, 0.125)], [(0.385, -0.150, 0.125), (0.385, 0, 0.180), (0.385, 0.150, 0.125)]]), Q, tone=0.5)
    put('gilt', upright(lathe([(0, 0.004), (0.012, 0.004), (0.014, 0.0), (0, 0.0)], 14)), Q @ shift(0.387, 0, 0.142) @ rot('y', 90))
    # The fountain, the shrine, the dovecote, the odeon, the garden, stalls and trees.
    put('statuary', upright(lathe([(0.062, 0), (0.060, 0.010), (0.050, 0.010), (0.048, 0.006), (0, 0.006)], 24)), P(0, 55), tone=0.6)
    put('watch-blue', upright(lathe([(0.049, 0.0075), (0, 0.0078)], 20)), P(0, 55), tone=0.8)
    put('statuary', [block(-0.045, 0.045, -0.055, 0.055, 0, 0.022, bevel=0.002), block(-0.004, 0.038, -0.045, 0.045, 0.02, 0.085, bevel=0.002)], P(16, 91), tone=0.6)
    put('watch-tile', loft([[(x, -0.052, 0.085), (x, 0, 0.118), (x, 0.052, 0.085)] for x in (-0.045, 0.045)]), P(16, 91), tone=0.4)
    put('watch-house', upright(lathe([(0.042, 0), (0.042, 0.105), (0, 0.105)], 16)), P(-9.6, 143), tone=0.8)
    put('watch-tile', upright(lathe([(0.052, 0.100), (0.050, 0.108), (0, 0.158)], 16)), P(-9.6, 143), tone=0.5)
    for k in range(5):
        r0 = 0.062 + 0.020 * k
        arc = [(math.cos(t), math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 15)]
        put('statuary', loft([[(r0 * s, r0 * c, 0), (r0 * s, r0 * c, 0.012 * (k + 1)), ((r0 + 0.020) * s, (r0 + 0.020) * c, 0.012 * (k + 1)), ((r0 + 0.020) * s, (r0 + 0.020) * c, 0)] for c, s in arc]), P(43, 14), tone=0.5 + 0.06 * (k % 2))
    put('statuary', block(-0.080, 0.080, -0.030, -0.012, 0, 0.060, bevel=0.002), P(41, 14), tone=0.6)
    gx, gz = 10 * SCALE, 9.5 * SCALE
    put('watch-house', [block(-gz, gz, s * gx - 0.004, s * gx + 0.004, 0, 0.030, bevel=0) for s in (-1, 1)] + [block(s * gz - 0.004, s * gz + 0.004, -gx, gx, 0, 0.030, bevel=0) for s in (-1, 1)], P(15.7, 128), tone=0.7)
    for x, z, _, cloth in layout.STALLS:
        put('cloth' if 'red' in cloth else 'domus-cream' if 'cream' in cloth else 'watch-blue', loft([[(x, -0.018, 0.022), (x, 0, 0.040), (x, 0.018, 0.022)] for x in (-0.018, 0.018)]), P(x, z))
    r = rng('trees')
    for kind, spots in layout.TREES.items():
        for x, z in spots:
            if math.hypot(x - 42, z - 100) < 12:                     # the compass is painted there
                continue
            if kind == 'cypress':
                g = lathe([(0.0, 0.0), (0.0125, 0.012), (0.0145, 0.045), (0.009, 0.095), (0, 0.125)], 7)
            else:
                g = lathe([(0.005, 0.0), (0.005, 0.034), (0.030, 0.040), (0.036, 0.056), (0.022, 0.074), (0, 0.080)] if kind == 'pine' else [(0.004, 0.0), (0.006, 0.018), (0.026, 0.028), (0.027, 0.044), (0.014, 0.056), (0, 0.058)], 9)
            put('watch-tree', upright(g), P(x, z) @ np.diag([0.8 + 0.3 * r.random()] * 3 + [1.0]), tone=0.2 + 0.7 * r.random())
    # The wall round it with its walk, the aqueduct down the east; the gate, and the wall's four towers, each with its glass.
    w0, w1, n0, n1 = -62.2, 57.0, -34.0, 152.0
    for a, b in (((w0, n0), (w0, n1)), ((w0, n0), (w1, n0)), ((w0, n1), (-9.8, n1)), ((9.8, n1), (w1, n1))):
        (ua, va, _), (ub, vb, _) = on_map(*a), on_map(*b)
        up = abs(vb - va) > abs(ub - ua)
        put('watch-house', block(ua - 0.013 * up, ub + 0.013 * up, va - 0.013 * (not up), vb + 0.013 * (not up), 0.045, 0.052 + 0.070, bevel=0), tone=0.45, dice=0.2)
        n = int(max(abs(vb - va), abs(ub - ua)) / 0.041)
        merlon = geo(block(-0.0100, 0.0100, -0.0035, 0.0035, 0, 0.012, bevel=0))
        for k in range(n):
            f = (k + 0.5) / n
            u, v = ua + (ub - ua) * f, va + (vb - va) * f
            side = (-1 if up else 1) if a[0] == w0 and b[0] == w0 or a[1] == n1 else -1
            put('watch-house', merlon, shift(u, v, 0.122) @ rot('z', 90 * up) @ shift(0, (0.0095 if up and a[0] == w0 else 0.0095 * side), 0), tone=0.5)
    ua, va, _ = on_map(57.4, n0)
    ub = on_map(57.4, n1)[0]
    for k in range(27):
        u = ua + (ub - ua) * k / 26
        put('statuary', block(u - 0.010, u + 0.010, va - 0.011, va + 0.011, 0.045, 0.150, bevel=0), tone=0.35)
    put('statuary', block(ua, ub, va - 0.015, va + 0.015, 0.150, 0.178, bevel=0.002), tone=0.5, dice=0.2)
    put('watch-blue', block(ua, ub, va - 0.007, va + 0.007, 0.1782, 0.1786, bevel=0), only=[(-1, 0, 0)])
    crown = lambda w, h: [block(-w, w, -w, w, -0.01, h, bevel=0.002), block(-w - 0.005, w + 0.005, -w - 0.005, w + 0.005, h, h + 0.009, bevel=0.002)] + [block(sx * w - 0.007, sx * w + 0.007, sy * w - 0.007, sy * w + 0.007, h + 0.008, h + 0.022, bevel=0) for sx in (-1, 1) for sy in (-1, 1)]      # noqa: E731
    for s in (-1, 1):
        put('watch-house', crown(0.043, 0.145), P(6.2 * s, 152), tone=0.75)
    put('watch-house', block(-0.030, 0.030, -0.04, 0.04, 0.075, 0.118, bevel=0.002), P(0, 152), tone=0.6)
    lights = []
    for k, (x, z) in enumerate([*TOWERS, (6.2, 152)]):
        h = 0.145 if k < 4 else 0.150
        if k < 4:
            put('watch-house', crown(0.040, h), P(x, z), tone=0.9)
        put(BRASS, upright(lathe([(0.027, 0), (0.029, 0.007), (0.023, 0.012), (0, 0.012)], 20)), P(x, z) @ shift(0, 0, h + 0.006))
        put('watch-glass', upright(lathe([(0.021, 0.012), (0.023, 0.020), (0.019, 0.032), (0.010, 0.040), (0, 0.042)], 20)), P(x, z) @ shift(0, 0, h + 0.006), tone=(k + 0.5) / 8)
        lights += spot(MAP @ P(x, z), 0, 0, h + 0.030)
    room.spot('towers', lights)
    # Under it a sloping shelf, with a plate for each of the four: who it is.
    put(OAK, prism([(0.0, 0.795), (0.21, 0.795), (0.215, 0.812), (0.060, 0.862), (0.0, 0.862)][::-1], -WIDE / 2 - 0.075, WIDE / 2 + 0.075, 'x', bevel=0.004), grain='x', dice=0.25)
    put(OAK, [prism([(0, 0), (0.17, 0), (0.15, -0.04), (0.04, -0.20), (0, -0.27)][::1], s * 0.95 - 0.028, s * 0.95 + 0.028, 'x', bevel=0.006) for s in (-1, 0, 1)], shift(0, 0.795, 0))
    plates = []
    for k, (x, z) in enumerate(TOWERS):
        u = max(-0.98, min(0.98, (-1.06, -0.40, 0.30, 0.98)[k]))
        T = MAP @ shift(u, 0.836, 0.1375) @ rot('x', -72.1)
        room.add(BRASS, block(-0.205, 0.205, -0.066, 0.066, 0.0, 0.006, bevel=0.002), T, tone=0.5, dice=0.15)
        room.add('watch-ink', block(-0.196, 0.196, -0.057, 0.057, 0.0058, 0.0080, bevel=0), T, dice=0.2, soft=True)
        for s in (-1, 1):
            room.add('ironworn', rivet(0.0045), T @ shift(s * 0.187, 0, 0.0080))
        plates += ways(T @ shift(0, 0, 0.0092))
    room.spot('plates', plates)


# -- the signal lamp

BORE = 0.045
MOUTH = 0.37                                                   # how far from its middle a barrel ends


def barrels():
    """The four barrels: (where each ends, its frame with +y down the beam). Two high and two low, or they would not stand beside each other."""
    out = []
    for k, (x, z) in enumerate(TOWERS):
        aim = np.array(spot(MAP @ shift(*on_map(x, z)), 0, 0, 0.17))
        hub = np.array([LAMP[0], 1.44 if k % 2 == 0 else 1.225, LAMP[1]])
        out.append((toward(hub, aim), aim))
    return out


def signal_lamp():
    C = at(LAMP[0], 0, LAMP[1])
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, C @ M, **k)      # noqa: E731
    put('stone', lathe([(0, 0), (0.395, 0.0), (0.395, 0.070), (0.380, 0.085), (0.335, 0.085), (0.335, 0.150), (0.318, 0.165), (0, 0.165)], 40), dice=0.2)
    put(BRASS, lathe([(0, 0.165), (0.250, 0.165), (0.256, 0.185), (0.236, 0.205), (0.190, 0.225), (0.120, 0.250), (0.080, 0.290), (0.066, 0.330), (0.082, 0.345), (0.082, 0.362), (0.060, 0.376), (0.050, 0.440), (0.058, 0.560), (0.074, 0.640), (0.066, 0.690), (0.048, 0.715), (0.064, 0.735), (0.064, 0.752), (0.050, 0.765), (0.070, 0.800), (0.150, 0.850), (0.262, 0.872), (0, 0.872)], 28))
    FOOT_Y, FOOT_R = (0.205, 0.225, 0.250, 0.290, 0.330, 0.440, 0.560, 0.640, 0.690), (0.236, 0.190, 0.120, 0.080, 0.066, 0.050, 0.058, 0.074, 0.066)
    for k in range(8):                                             # leaves round its foot and its belly
        a = 45 * k
        leaf = lambda rows: loft([[(-w, y, math.sqrt((r_ + 0.0012) ** 2 - w * w)), (0, y, r_ + 0.0012 + 0.42 * w), (w, y, math.sqrt((r_ + 0.0012) ** 2 - w * w))] for y, w in rows for r_ in [float(np.interp(y, FOOT_Y, FOOT_R))]])      # noqa: E731      on the brass, no edge of it in it
        put('gilt', leaf(((0.206, 0.012), (0.225, 0.031), (0.250, 0.030), (0.290, 0.015), (0.330, 0.0015))), rot('y', a), soft=True)
        put('gilt', leaf(((0.460, 0.003), (0.560, 0.017), (0.640, 0.020), (0.690, 0.002))), rot('y', a + 22), soft=True)
    # Its table: a ring marked off like a compass, which the lamp turns on.
    put(OAK, lathe([(0, 0.868), (0.285, 0.868), (0.298, 0.880), (0.298, 0.906), (0.288, 0.916), (0, 0.916)], 44), grain='x')
    put(BRASS, lathe([(0.300, 0.884), (0.306, 0.888), (0.306, 0.902), (0.300, 0.906)], 44))
    put('gilt', lathe([(0.276, 0.9165), (0.276, 0.9195), (0.218, 0.9195), (0.218, 0.9165)], 44), tone=0.35)
    for k in range(48):
        put('watch-ink', block(-0.0014, 0.0014, 0.9196, 0.9204, 0.245 if k % 4 else 0.230, 0.272, bevel=0), rot('y', 7.5 * k), only=[(0, 1, 0)])
    # The lamp: a drum on three feet, a hood with vents, a chimney; toward the door a round pane with the flame behind it.
    for k in range(3):
        put(BRASS, tube(S.curve([(0.105, 1.045, 0), (0.150, 1.020, 0), (0.158, 0.965, 0), (0.190, 0.930, 0)], 4), 0.0115, 9), rot('y', 120 * k + 60))
        put(BRASS, geo(ball(0.019, (0.193, 0.932, 0), 2, (1.2, 0.7, 1))), rot('y', 120 * k + 60))
    put('watch-drum', lathe([(0, 1.035), (0.128, 1.035), (0.150, 1.055), (0.152, 1.075)], 40))
    put('watch-drum', lathe([(0.147, 1.075), (0.147, 1.585)], 40), dice=0.14)
    put('watch-drum', lathe([(0.152, 1.585), (0.156, 1.600), (0.150, 1.625), (0.118, 1.665), (0.072, 1.690), (0.062, 1.705), (0.062, 1.785)], 40), soft=True)
    for y in (1.075, 1.325, 1.585):
        put(BRASS, lathe([(0.146, y - 0.013), (0.156, y - 0.012), (0.159, y), (0.156, y + 0.012), (0.146, y + 0.013)], 40))
    put(BRASS, lathe([(0.060, 1.785), (0.074, 1.790), (0.078, 1.802), (0.060, 1.812), (0.052, 1.812)], 28))
    for k in range(10):                                            # its vents, and rivets round its bands
        put('soot', upright(lathe([(0.0135, 0.0015), (0, 0.0025)], 14)), rot('y', 36 * k) @ shift(0, 1.648, 0.1335) @ rot('x', -40), soft=True)
        put(BRASS, geo(turn(ring(0.0135, 0.0030, 13, 3), 'x', 90)), rot('y', 36 * k) @ shift(0, 1.648, 0.1335) @ rot('x', -40))
    for y in (1.087, 1.573):
        for k in range(20):
            put(BRASS, rivet(0.0050), rot('y', 18 * k + 9) @ shift(0, y + (0.012 if y < 1.3 else -0.012), 0.1472))
    put('soot', lathe([(0.052, 1.812), (0.050, 1.76), (0, 1.76)], 24))
    put(BRASS, tube(S.curve([(0, 1.60, 0.150), (0, 1.80, 0.165), (0, 1.955, 0.105), (0, 1.995, 0), (0, 1.955, -0.105), (0, 1.80, -0.165), (0, 1.60, -0.150)], 5), 0.0075, 8), rot('y', 90))
    for s in (-1, 1):                                              # the lugs its handle turns in
        put(BRASS, turn(lathe([(0, -0.013), (0.015, -0.010), (0.017, 0.0), (0.015, 0.010), (0, 0.013)], 14), 'z', 90), shift(s * 0.152, 1.603, 0))
    put(OAK, turn(lathe([(0, -0.055), (0.013, -0.055), (0.017, -0.030), (0.0175, 0.030), (0.013, 0.055), (0, 0.055)], 16), 'x', 90), shift(0, 1.995, 0) @ rot('y', 90), grain='z')
    W = C @ shift(0, 1.325, 0) @ rot('y', 270)                      # the pane: z out toward the door
    room.add(BRASS, upright(lathe([(0.066, 0.135), (0.092, 0.135), (0.094, 0.152), (0.086, 0.166), (0.074, 0.166), (0.066, 0.156)], 32)), W)
    room.add('watch-glass', upright(lathe([(0.070, 0.150), (0.052, 0.163), (0.028, 0.170), (0, 0.172)], 28)), W, tone=5.5 / 8, ghost=True)
    for k in range(6):
        room.add(BRASS, rivet(0.0054, 0.6, 8), W @ shift(0.0805 * math.cos(TAU * k / 6), 0.0805 * math.sin(TAU * k / 6), 0.166))
    put(BRASS, [lathe([(0, -0.052), (0.032, -0.048), (0.052, -0.020), (0.052, 0.020), (0.032, 0.048), (0.010, 0.054), (0.010, 0.066), (0, 0.068)], 24)], shift(-0.03, 1.13, 0.215))      # what it burns, and the pipe
    put('copper', tube(S.curve([(-0.03, 1.13, 0.165), (-0.02, 1.115, 0.150), (0, 1.11, 0.140)], 4), 0.007, 7))
    # Its barrels, each drawn out in three lengths; a lens in its mouth, and a lid.
    mouths = []
    for k, (B, aim) in enumerate(barrels()):
        tubes = lathe([(0.052, 0.120), (0.060, 0.135), (0.060, 0.150), (0.0535, 0.155), (0.0535, 0.225), (0.058, 0.227), (0.058, 0.240), (0.0490, 0.243), (0.0490, 0.305), (0.0535, 0.307), (0.0535, 0.320), (0.0455, 0.323), (0.0455, 0.345), (0.0555, 0.349), (0.0585, 0.358), (0.0585, MOUTH), (0.0490, MOUTH), (0.0460, 0.360)], 24)
        room.add(BRASS, tubes, B)
        room.add('watch-glass', lathe([(0.0470, 0.360), (0.034, 0.3685), (0.018, 0.3735), (0, 0.375)], 14), B, tone=6.5 / 8, ghost=True)
        name = 'lid%d' % k
        H = B @ shift(0, MOUTH + 0.004, 0.066)                       # hinged over its mouth
        up = 1 if B[1, 2] > 0 else -1                                # whichever way its own +z has come out, the hinge is on top
        H = B @ shift(0, MOUTH + 0.004, 0.066 * up)
        room.pivot(name, spot(H))
        room.add(BRASS, lathe([(0, 0.0125), (0.030, 0.011), (0.050, 0.0075), (0.0595, 0.004), (0.0595, 0.0), (0, 0.0)], 24), B @ shift(0, MOUTH + 0.002, 0), to=name, lit_at=(-0.02, 0.06, 0))
        room.add('gilt', lathe([(0, 0.026), (0.006, 0.025), (0.0095, 0.019), (0.005, 0.011), (0, 0.011)], 9), B @ shift(0, MOUTH + 0.004, 0), to=name, lit_at=(-0.02, 0.06, 0))
        room.add(BRASS, geo(turn(cylinder(0.0055, 0.040, (0, 0, 0), 8, 0), 'z', 90)), H, to=name)
        room.add(BRASS, [block(s * 0.013 - 0.004, s * 0.013 + 0.004, -0.020, 0.006, min(0, -up * 0.016), max(0, -up * 0.016), bevel=0.0015) for s in (-1, 1)], H)
        mouths += [*spot(B, 0, MOUTH + 0.01, 0), *aim]
    room.spot('mouths', mouths)
    room.point(FIRE, (LAMP[0], 1.96, LAMP[1]), 34 if DAY else 62, 0.05)      # out of its chimney, up at the vault
    room.point(FIRE, (LAMP[0] - 0.30, 1.33, LAMP[1]), 15 if DAY else 34, 0.06)      # by its pane, toward the door
    room.area(FIRE, (LAMP[0] + 0.45, 1.42, LAMP[1]), (kit.far, 1.55, LAMP[1]), 0.10, 0.75, 42 if DAY else 80)      # and what gets past its lids, on the town


# -- the tower that is asleep

EYES, APART, BALL = 1.135, 0.165, 0.074                         # how high its eyes are, how far each is from its middle, and how large


def sleeper():
    T = kit.south(5.2)
    r = rng('sleeper')
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, T @ M, **k)      # noqa: E731
    put('stone', block(-0.42, 0.42, 0, 0.10, 0, 0.64, bevel=0.016), grain='x', dice=0.25)
    put('stone', block(-0.395, 0.395, 0.10, 0.155, 0, 0.61, bevel=0.014), grain='x', dice=0.25)
    y, face_ = 0.155, lambda y: 0.570 - 0.030 * (y - 0.155)       # it leans back a little as it goes up
    for k in range(9):
        h = 0.148 + 0.022 * r.random()
        w, z = 0.365 - 0.018 * k / 9, face_(y)
        holes = [(-0.125, 0.125)] if y < 0.60 else [(-APART - 0.075, -APART + 0.075), (APART - 0.075, APART + 0.075)] if y + h > EYES - 0.06 and y < EYES + 0.075 else []
        cuts = [-w, *[c for a, b in holes for c in (a, b)], w]
        for a, b in zip(cuts, cuts[1:]):
            if any(abs(a - p) < 1e-6 for p, _ in holes):
                put('stone', block(a, b, y, y + h - 0.006, 0, z - 0.10, bevel=0), dice=0.2, tone=0.2)
                continue
            split = [a, b] if b - a < 0.30 else [a, a + (b - a) * (0.38 + 0.24 * r.random()), b]
            for p, q in zip(split, split[1:]):
                put('stone', block(p + 0.003, q - 0.003, y, y + h - 0.006, 0, z + 0.008 * r.random(), bevel=0.010), grain='x', dice=0.20)
        y += h
    top, z = y, face_(y)
    for a, b in ((0.155, 0.70), (0.70, 1.02), (1.02, top)):        # what is behind its joints
        put('soot', block(-0.335, 0.335, a, b, 0, face_(b) - (0.125 if a < 0.2 or a > 1.0 else 0.03), bevel=0))
    put('stone', geo(run_moulding([(0, 0), (0.015, 0), (0.040, 0.035), (0.050, 0.055), (0.050, 0.085), (0, 0.085)], (-0.40, z - 0.01), (0.40, z - 0.01), -1)).xf(shift(0, top - 0.01, 0)), grain='x', dice=0.2)
    put('stone', block(-0.39, 0.39, top - 0.01, top + 0.075, 0, z, bevel=0.008), grain='x', dice=0.25)
    for x in (-0.32, -0.107, 0.107, 0.32):
        put('stone', block(x - 0.065, x + 0.065, top + 0.075, top + 0.205, z - 0.09, z + 0.030, bevel=0.012), dice=0.1)
    for s in (-1, 1):                                             # and round its corners
        put('stone', block(*sorted((s * 0.30, s * 0.385)), top + 0.075, top + 0.205, 0.12, 0.25, bevel=0.012))
    # Its eyes: two round windows with a lid to each, a hood of cut stones over them.
    ez = face_(EYES) - 0.040
    room.pivot('eyes', spot(T, 0, EYES, ez))
    room.pivot('lids', spot(T, 0, EYES, ez))
    for s in (-1, 1):
        E = T @ shift(s * APART, EYES, ez)
        room.add('soot', upright(lathe([(0.098, 0.01), (0, 0.0)], 20)), E @ shift(0, 0, -0.045))
        room.add('watch-eye', upright(lathe([(BALL * math.sin(t), BALL * math.cos(t)) for t in np.linspace(math.pi / 2, 0.0001, 8)], 24)), E, to='eyes', lit_at=(0, 0, -0.25))
        room.add('watch-eye', upright(lathe([(BALL * 0.965, 0.006), (0, 0.006)], 20)), E, to='eyes', lit_at=(0, 0, -0.25))      # behind it, or the dark shows in the hairs between its faces
        shell = lambda q, r0, a0, a1: [[(r0 * math.cos(b), r0 * math.sin(b) * math.cos(a), r0 * math.sin(b) * math.sin(a)) for b in np.linspace(0.02, math.pi - 0.02, 15)] for a in np.linspace(a0, a1, q)]      # noqa: E731      a patch of a ball about x, from the top (a 0) round the front
        out, in_ = shell(10, BALL + 0.012, -0.25, 2.30)[:], [row[::2] for row in shell(10, BALL + 0.004, -0.25, 2.30)]
        room.add('copper', geo(loft([o + i[::-1] for o, i in zip(out, in_)])), E, to='lids', lit_at=(0, 0, -0.25), soft=True, tone=0.4)
        edge = shell(1, BALL + 0.010, 2.30, 2.30)[0]
        room.add(BRASS, tube(edge, 0.0052, 7), E, to='lids', lit_at=(0, 0, -0.25))
        for j in range(3, 12, 2):                                 # rivets along the lid's edge
            p = shell(1, BALL + 0.012, 2.12, 2.12)[0][j]
            room.add(BRASS, rivet(0.0052), E @ toward(p, tuple(2 * v for v in p)) @ rot('x', -90), to='lids', lit_at=(0, 0, -0.25))
        n = 7
        for k in range(n):
            t0, t1 = math.pi * (k + 0.03) / n, math.pi * (k + 0.97) / n
            rings = [[(q * math.cos(t), q * math.sin(t), zz) for q, zz in ((0.090, 0.02), (0.090, 0.066), (0.132, 0.076), (0.140, 0.02))] for t in (t0, (t0 + t1) / 2, t1)]
            room.add('stone', tkit.bev(loft(rings), 0.005), E)
        room.add('stone', block(-0.118, 0.118, -0.122, -0.088, 0.0, 0.074, bevel=0.009), E, grain='x', dice=0.09)
    # A nose: a spout, as a tower has to throw off the rain. Under it a small door, and on it the knocker.
    put('stone', tkit.bev(loft([[(-w, y_, 0.50), (-w * 0.72, y_, z_), (w * 0.72, y_, z_), (w, y_, 0.50)] for y_, w, z_ in ((1.13, 0.026, 0.560), (1.06, 0.034, 0.592), (0.975, 0.060, 0.648), (0.950, 0.062, 0.640), (0.925, 0.044, 0.585))]), 0.008), tone=0.5, grain='x')
    for s in (-1, 1):                                              # and the stones under its eyes
        put('stone', block(*sorted((s * (APART - 0.074), s * (APART + 0.074))), 0.878, EYES - 0.125, 0.30, face_(0.95) - 0.004, bevel=0.007), grain='x', dice=0.09)
    dz = face_(0.35)
    arch = [(0.125 * math.cos(t), 0.545 + 0.125 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
    for k in range(4):
        a, b = -0.125 + 0.0625 * k + 0.0015, -0.125 + 0.0625 * (k + 1) - 0.0015
        h = lambda x: 0.545 + math.sqrt(max(0.0, 0.125 ** 2 - x * x))      # noqa: E731
        put(OAK, prism([(a, 0.158), (b, 0.158), (b, h(b)), ((a + b) / 2, h((a + b) / 2)), (a, h(a))], dz - 0.085, dz - 0.050 + 0.003 * (k % 2), 'z', bevel=0.004), tone=0.2 + 0.2 * k)
    for yy in (0.27, 0.52):
        put('iron', block(-0.120, 0.120, yy - 0.014, yy + 0.014, dz - 0.050, dz - 0.043, bevel=0.002))
        put('ironworn', [upright(lathe([(0.0075, 0), (0.0055, 0.004), (0, 0.006)], 10)).xf(shift(-0.094 + 0.0625 * k, yy, dz - 0.043)) for k in range(4)])
    n = 9
    for k in range(n):
        t0, t1 = math.pi * (k + 0.03) / n, math.pi * (k + 0.97) / n
        rings = [[(q * math.cos(t), 0.545 + q * math.sin(t), zz) for q, zz in ((0.128, dz - 0.09), (0.128, dz + 0.012), (0.182, dz + 0.018), (0.186, dz - 0.04))] for t in (t0, (t0 + t1) / 2, t1)]
        put('stone', tkit.bev(loft(rings), 0.005))
    put(BRASS, upright(lathe([(0.040, 0), (0.041, 0.005), (0.030, 0.012), (0.014, 0.016), (0.012, 0.034), (0, 0.036)], 26)), shift(0, 0.475, dz - 0.047))
    put('gilt', upright(lathe([(0.022, 0), (0.020, 0.008), (0, 0.010)], 18)), shift(0, 0.372, dz - 0.048))
    room.pivot('knocker', spot(T, 0, 0.475, dz - 0.021))
    loop = [(0.052 * math.sin(a) * (1 - 0.22 * math.cos(a)), -0.052 + 0.052 * math.cos(a), 0.006) for a in np.linspace(0.32, TAU - 0.32, 21)]
    room.add(BRASS, tube(loop, [0.0055 + 0.0040 * math.sin(math.pi * j / 20) for j in range(21)], 9), T @ shift(0, 0.475, dz - 0.021), to='knocker')
    room.add(BRASS, geo(ball(0.0125, (0, -0.104, 0.004), 2)), T @ shift(0, 0.475, dz - 0.021), to='knocker')
    # The cap over its battlements: wool, in folds, its end fallen over with a ball on it.
    line = S.curve([(-0.02, top + 0.10, 0.27), (-0.015, top + 0.27, 0.275), (0.05, top + 0.42, 0.28), (0.20, top + 0.46, 0.30), (0.335, top + 0.34, 0.33), (0.385, top + 0.17, 0.35)], 5)
    wide = S.along([0.300, 0.268, 0.190, 0.110, 0.062, 0.030], len(line))
    rows = []
    for j, (p, q) in enumerate(zip(line, wide)):
        p = np.array(p)
        d = np.array(line[min(j + 1, len(line) - 1)]) - np.array(line[max(j - 1, 0)])
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1.0))
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        full = min(1.0, max(0.0, (j - 1) / 5))                       # tucked in behind the battlements, and full over them
        p[2] -= 0.045 * (1 - full)
        rows.append([tuple(p + u * q * math.cos(a) * (0.80 + 0.36 * full) * (1 + 0.035 * math.sin(3 * a + j * 0.7)) + v * q * math.sin(a) * (0.54 + 0.34 * full) * (1 + 0.05 * math.sin(4 * a + 1.1 * j)) + d * 0.016 * math.sin(5 * a + 0.5 * j)) for a in (TAU * i / 24 for i in range(22))])
    put('watch-cap', loft(rows), tone=0.5, soft=True)
    cuff = lambda t: [(math.cos(t) * w * 0.82, top + 0.10 + yy + 0.010 * math.sin(5 * t), 0.225 + math.sin(t) * w * 0.60) for w, yy in ((0.300, -0.035), (0.328, -0.028), (0.336, 0.010), (0.328, 0.045), (0.300, 0.052))]      # noqa: E731
    put('domus-wool', loft([cuff(TAU * j / 34) for j in range(34)], loop=True), tone=0.6)
    bob = ball(0.052, (0, 0, 0), 2)
    for v in bob.verts:
        v.co *= 1 + 0.10 * (r.random() - 0.5) * 2
    put('domus-wool', bob, shift(0.392, top + 0.125, 0.352), tone=0.7)
    # What tells how long it takes: a dial of eleven marks on the wall beside it, one hand.
    Q = T @ shift(0.755, 1.47, 0)
    room.add(OAK, upright(lathe([(0.176, 0), (0.180, 0.012), (0.174, 0.028), (0.160, 0.034), (0.150, 0.024)], 44)), Q)
    room.add('tenementenamel', upright(lathe([(0.152, 0.022), (0, 0.026)], 36)), Q, tone=0.6)
    room.spot('dial', ways(Q @ shift(0, 0, 0.0275)))
    room.pivot('hand', spot(Q, 0, 0, 0.034))
    room.add('iron', prism([(-0.004, -0.030), (0.004, -0.030), (0.0055, 0.060), (0.0115, 0.074), (0, 0.112), (-0.0115, 0.074), (-0.0055, 0.060)], 0, 0.003, 'z', bevel=0), Q @ shift(0, 0, 0.034), to='hand')
    room.add(BRASS, upright(lathe([(0.012, 0), (0.010, 0.007), (0, 0.009)], 18)), Q @ shift(0, 0, 0.034), to='hand')
    room.add('watch-ink', block(-0.17, 0.17, -0.052, 0.052, 0.0, 0.012, bevel=0.003), Q @ shift(0, -0.300, 0), dice=0.1)
    framed(Q @ shift(0, -0.300, 0), 0.34, 0.104, BRASS, 0.010, 0.016)
    room.spot('asleep', ways(Q @ shift(0, -0.300, 0.0125)))


# -- a line sent from here to there

def slates():
    D = kit.north(5.95)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, D @ M, **k)      # noqa: E731
    W, H, DEEP = 1.02, 0.86, 0.52
    put(OAK, block(-W - 0.03, W + 0.03, H - 0.040, H, 0, DEEP + 0.04, bevel=0.011), grain='x', dice=0.3)
    put(OAK, geo(run_moulding([(0, 0), (0.010, 0), (0.026, 0.022), (0.026, 0.036), (0, 0.036)], (-W, DEEP), (W, DEEP), -1)).xf(shift(0, H - 0.076, 0)), grain='x')
    put(OAK, block(-W + 0.03, W - 0.03, H - 0.21, H - 0.04, DEEP - 0.030, DEEP - 0.008, bevel=0.004), grain='x', dice=0.3)
    for s in (-1, 1):                                              # two drawers
        framed(D @ shift(s * 0.48, H - 0.125, DEEP - 0.008), 0.62, 0.080, 'watch-pear', 0.012, 0.009)
        put('watch-pear', block(s * 0.48 - 0.30, s * 0.48 + 0.30, H - 0.162, H - 0.088, DEEP - 0.010, DEEP + 0.002, bevel=0.003), grain='x', dice=0.2)
        for q in (-0.17, 0.17):
            put(BRASS, tube(S.curve([(s * 0.48 + q - 0.034, H - 0.115, DEEP), (s * 0.48 + q - 0.030, H - 0.132, DEEP + 0.018), (s * 0.48 + q + 0.030, H - 0.132, DEEP + 0.018), (s * 0.48 + q + 0.034, H - 0.115, DEEP)], 4), 0.0038, 7))
        for z in (0.045, DEEP - 0.045):
            put(OAK, turned(H - 0.04, 0.036, 18), shift(s * (W - 0.05), 0, z))
        put(OAK, block(s * (W - 0.05) - 0.014, s * (W - 0.05) + 0.014, 0.13, 0.165, 0.045, DEEP - 0.045, bevel=0.006), grain='z')
    put(OAK, block(-W + 0.05, W - 0.05, 0.13, 0.160, DEEP / 2 - 0.10, DEEP / 2 + 0.10, bevel=0.006), grain='x', dice=0.3)
    q = rng('under')                                               # and on the shelf under it, what has been sent: rolls in a crate, a coil of line
    put('deal', [block(-0.72, -0.18, 0.162, 0.32, z, z + 0.014, bevel=0.003) for z in (0.16, 0.36)] + [block(x, x + 0.014, 0.162, 0.32, 0.174, 0.36, bevel=0.003) for x in (-0.72, -0.194)], grain='x')
    for k in range(9):
        x, yy, a = -0.66 + 0.058 * k, 0.205 + 0.045 * (k % 2) + 0.03 * q.random(), 10 * (q.random() - 0.5)
        put('parch', turn(lathe([(0, -0.13), (0.014, -0.13), (0.0235, -0.128), (0.0235, 0.128), (0.014, 0.13), (0, 0.13)], 10), 'x', 90), shift(x, yy + 0.05, 0.27 + 0.02 * q.random()) @ rot('y', a), tone=q.random())
    for k in range(6):
        put('rope', geo(ring(0.115 - 0.004 * (k % 3), 0.0140, 18, 4)), shift(0.42 + 0.006 * math.sin(k * 2.1), 0.176 + 0.0245 * k, DEEP / 2 + 0.006 * math.cos(k * 1.7)), tone=0.3 + 0.05 * k)
    # The two slates, each in its frame on a brass easel.
    for name, s in (('here', -1), ('there', 1)):
        P = D @ shift(s * 0.625, H + 0.30, 0.185) @ rot('x', -13)
        room.add('watch-slate', block(-0.300, 0.300, -0.205, 0.205, 0.004, 0.018, bevel=0), P, dice=0.10)
        framed(P, 0.59, 0.40, 'watch-pear', 0.040, 0.034, dice=0.25)
        for sx in (-1, 1):
            for sy in (-1, 1):
                room.add(BRASS, upright(lathe([(0.0085, 0), (0.007, 0.004), (0, 0.006)], 12)), P @ shift(sx * 0.315, sy * 0.219, 0.034))
        room.spot(name, ways(P @ shift(0, 0, 0.0195)))
        put(BRASS, [tube([(s * 0.625 + q_ * 0.18, H + 0.004, 0.265), (s * 0.625 + q_ * 0.18, H + 0.055, 0.248)], 0.008, 8) for q_ in (-1, 1)] + [block(s * 0.625 - 0.24, s * 0.625 + 0.24, H + 0.046, H + 0.062, 0.212, 0.282, bevel=0.004)], grain='x')
        put(BRASS, tube([(s * 0.625, H + 0.30, 0.150), (s * 0.625, H + 0.006, 0.040)], 0.007, 7))
    # Between them the pipe: glass (the site's), in brass collars, up from the one and down to the other; and the capsule that goes through it.
    line = S.curve([(-0.625, H + 0.560, 0.115), (-0.615, H + 0.700, 0.120), (-0.46, H + 0.825, 0.125), (0, H + 0.865, 0.130), (0.46, H + 0.825, 0.125), (0.615, H + 0.700, 0.120), (0.625, H + 0.560, 0.115)], 7)
    room.spot('pipe', [v for p in line for v in spot(D @ shift(*p))])
    for j in (0, 6, 14, 21, 28, 36, len(line) - 1):
        a, b = np.array(line[max(0, j - 1)]), np.array(line[min(len(line) - 1, j + 1)])
        put(BRASS, lathe([(0.0305, -0.012), (0.036, -0.012), (0.038, 0.0), (0.036, 0.012), (0.0305, 0.012)], 16), toward(np.array(line[j]), np.array(line[j]) + (b - a)))
    for s in (-1, 1):                                              # what each end of it stands in
        put(BRASS, lathe([(0.064, 0), (0.066, 0.010), (0.045, 0.034), (0.036, 0.075), (0.031, 0.080)], 26), shift(s * 0.625, H + 0.492, 0.115))
        put('iron', tube([(s * 0.46, H + 0.825, 0.125), (s * 0.46, H + 0.825, 0.0)], 0.0065, 7))
        put(BRASS, upright(lathe([(0.026, 0), (0.024, 0.006), (0.010, 0.012), (0, 0.012)], 18)), shift(s * 0.46, H + 0.825, 0.0))
    room.pivot('capsule', spot(D, *line[0]))
    room.add('watch-red', lathe([(0, -0.044), (0.012, -0.042), (0.021, -0.032), (0.022, 0.0), (0.021, 0.032), (0.012, 0.042), (0, 0.044)], 20), D @ shift(*line[0]), to='capsule', lit_at=(0, 0, 0.10))
    room.add(BRASS, [geo(lathe([(0.0215, y - 0.004), (0.0245, y - 0.003), (0.0245, y + 0.003), (0.0215, y + 0.004)], 20)) for y in (-0.026, 0.026)], D @ shift(*line[0]), to='capsule', lit_at=(0, 0, 0.10))
    # In the middle the key: a lever with a broad button, that goes down on a post; and before it the small lamp that says "working".
    K = D @ shift(0, H, 0.30)
    room.add('watch-pear', block(-0.110, 0.110, 0, 0.030, -0.150, 0.130, bevel=0.007), K, grain='z', dice=0.1)
    room.add(BRASS, [block(s * 0.034 - 0.006, s * 0.034 + 0.006, 0.030, 0.105, -0.050, -0.010, bevel=0.003) for s in (-1, 1)] + [geo(turn(cylinder(0.006, 0.090, (0, 0, 0), 12, 0), 'z', 90)).xf(shift(0, 0.088, -0.030))], K)
    room.add(BRASS, lathe([(0.030, 0.030), (0.030, 0.036), (0.018, 0.040), (0.012, 0.046), (0, 0.047)], 20), K @ shift(0, 0, 0.075))
    room.pivot('enter', spot(K, 0, 0.088, -0.030))
    N = K @ shift(0, 0.088, -0.030)
    room.add(BRASS, block(-0.0115, 0.0115, -0.008, 0.008, -0.105, 0.120, bevel=0.003), N, to='enter', grain='z')
    room.add(BRASS, geo(turn(lathe([(0, -0.018), (0.019, -0.016), (0.021, 0.0), (0.019, 0.016), (0, 0.018)], 18), 'x', 90)), N @ shift(0, 0, -0.112), to='enter')
    room.add('watch-red', lathe([(0, 0.0), (0.041, 0.0), (0.044, 0.005), (0.044, 0.016), (0.038, 0.022), (0, 0.0235)], 30), N @ shift(0, 0.006, 0.112), to='enter')
    room.add(BRASS, lathe([(0, -0.030), (0.009, -0.030), (0.009, 0.006), (0, 0.006)], 12), N @ shift(0, 0, 0.105), to='enter')
    room.spot('entered', [*spot(N, 0, 0.0300, 0.112), *(float(v) for v in N[:3, 0]), *(float(-v) for v in N[:3, 2])])
    room.add(BRASS, [lathe([(0, 0), (0.034, 0), (0.036, 0.006), (0.014, 0.014), (0.009, 0.030), (0.009, 0.255), (0.020, 0.262), (0.027, 0.272), (0, 0.272)], 24)], K @ shift(0, 0.0, -0.205))
    room.add('watch-glass', lathe([(0.0235, 0.272), (0.033, 0.292), (0.0345, 0.315), (0.026, 0.342), (0.010, 0.357), (0, 0.359)], 24), K @ shift(0, 0.0, -0.205), tone=7.5 / 8)
    room.add(BRASS, [tube([(0.036 * math.cos(a), 0.275, 0.036 * math.sin(a)), (0.040 * math.cos(a), 0.315, 0.040 * math.sin(a)), (0.012 * math.cos(a), 0.364, 0.012 * math.sin(a))], 0.0026, 5) for a in (TAU * k / 5 for k in range(5))] + [geo(ball(0.009, (0, 0.369, 0), 2))], K @ shift(0, 0.0, -0.205))
    room.spot('working', spot(K, 0, 0.315, -0.205))
    # Chalk, the rag it is wiped with, a lamp.
    for k, (x, z, a) in enumerate(((-0.30, 0.43, 20), (-0.265, 0.445, 64), (0.31, 0.44, -30))):
        put('marble', turn(lathe([(0, 0), (0.0055, 0.0), (0.0062, 0.004), (0.0058, 0.060 - 0.012 * k), (0.003, 0.064 - 0.012 * k), (0, 0.064 - 0.012 * k)], 10), 'z', 90), at(x, H + 0.0065, z, a), tone=0.9)
    rag = []
    for z, y, fold in ((-0.150, 0.003, 0.0), (-0.060, 0.0045, 0.3), (0.020, 0.0035, 0.2), (0.047, 0.0005, 0.1), (0.058, -0.016, 0.3), (0.062, -0.070, 0.8), (0.060, -0.142, 1.0)):      # one cloth, lying on the desk and over its edge
        rag.append([(-0.095 + 0.19 * i / 18 + 0.10 * (0.05 - z) * (z < 0.05), y + (0.0045 * fold * (1 + math.sin(0.75 * i + 1.0)) if y > 0 else 0.010 * fold * math.sin(0.35 * i)), z + (0.0 if y > 0 else 0.013 * fold * (1 + math.sin(0.75 * i + 1.0)))) for i in range(19)])
    put('domus-blue', loft([r_ + [(x, y - 0.0028, z - 0.0028) for x, y, z in r_][::-1] for r_ in rag]), shift(0.84, H + 0.0005, DEEP), tone=0.5, soft=True)
    kit.oil(D @ place(-0.90, H, 0.40, 205), 1.6, 1.0, 0.05, BRASS)


# -- two names

def keys():
    B = kit.south(7.5)
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, B @ M, **k)      # noqa: E731
    y0, y1, w = 1.06, 1.92, 0.50
    put('watch-baize', block(-w, w, y0, y1, 0, 0.018, bevel=0), dice=0.12, tone=0.5)
    framed(B @ shift(0, (y0 + y1) / 2, 0), 2 * w, y1 - y0, OAK, 0.062, 0.060, dice=0.4)
    put(OAK, geo(run_moulding([(0, 0), (0.02, 0), (0.060, 0.030), (0.080, 0.048), (0.080, 0.068), (0, 0.068)], (-w - 0.065, 0.055), (w + 0.065, 0.055), -1)).xf(shift(0, y1 + 0.060, 0)), grain='x')
    put(BRASS, tube([(-0.40, 1.735, 0.046), (0.40, 1.735, 0.046)], 0.0060, 10))      # the rail they hang on
    put(BRASS, [geo(ball(0.0125, (s * 0.405, 1.735, 0.046), 2)) for s in (-1, 1)] + [tube([(s * 0.34, 1.735, 0.046), (s * 0.34, 1.735, 0.016)], 0.0050, 8) for s in (-1, 1)])
    bits = [(0.0, 0.030), (0.016, 0.062), (0.030, 0.040), (0.046, 0.078), (0.062, 0.052), (0.078, 0.070), (0.094, 0.034)]      # how far each tooth stands out: the same on both
    for name, x, z, mat in (('one', -0.255, 0.046, 'ironworn'), ('two', 0.255, 0.066, BRASS)):
        room.pivot(name, spot(B, x, 1.735, z))
        K = B @ shift(x, 1.735, z)
        add = lambda g, M=np.eye(4), K=K, name=name, mat=mat: room.add(mat, g, K @ M, to=name, tone=0.5, lit_at=(0, 0, -0.06))      # noqa: E731
        add(geo(turn(ring(0.0115, 0.0035, 20, 7), 'x', 90)), shift(0, -0.008, 0))
        for a in (90, 210, 330):                                   # its bow: three rounds
            add(geo(turn(ring(0.0310, 0.0072, 26, 8), 'x', 90)), shift(0.0335 * math.cos(math.radians(a)), -0.072 + 0.0335 * math.sin(math.radians(a)), 0))
        add(geo(ball(0.0125, (0, -0.072, 0), 2)))
        add(lathe([(0, -0.475), (0.008, -0.475), (0.0135, -0.470), (0.0135, -0.180), (0.0185, -0.172), (0.0185, -0.162), (0.0125, -0.156), (0.0215, -0.146), (0.0215, -0.136), (0.0125, -0.128), (0.0105, -0.098), (0, -0.098)], 20))
        edge = [(0.010, -0.458)] + [p for j, (d, out) in enumerate(bits) for p in ((0.010 + out, -0.458 + d), (0.010 + out, -0.458 + d + 0.0155))] + [(0.010, -0.3485)]
        add(prism(edge, -0.0052, 0.0052, 'z', bevel=0.0016))
        add(geo(ball(0.0075, (0, -0.482, 0), 2)))
    for s, name in ((-1, 'tag-one'), (1, 'tag-two')):              # a tag over each
        P = B @ shift(s * 0.255, 1.835, 0.019)
        room.add(BRASS, block(-0.135, 0.135, -0.036, 0.036, 0, 0.005, bevel=0.0018), P, tone=0.5)
        room.add('ironworn', [rivet(0.0044, 0.6, 8).xf(shift(q * 0.121, 0, 0.005)) for q in (-1, 1)], P)
        room.spot(name, ways(P @ shift(0, 0, 0.0060)))
    room.spot('same', ways(B @ shift(0, 1.135, 0.0190)))
    room.spot('keys', spot(B, 0, 1.5, 0.5))
    put(OAK, block(-0.40, 0.40, 0.955, 0.985, 0, 0.16, bevel=0.008), grain='x', dice=0.2)
    put(OAK, [prism([(0, 0), (0.13, 0), (0.11, -0.03), (0.03, -0.12), (0, -0.16)], s * 0.30 - 0.018, s * 0.30 + 0.018, 'x', bevel=0.005) for s in (-1, 1)], shift(0, 0.955, 0))
    kit.oil(B @ place(-0.27, 0.985, 0.095, 60), 1.5, 0.92, 0.05, BRASS)
    put('domus-red', geo(lathe([(0, 0), (0.030, 0), (0.033, 0.005), (0.031, 0.011), (0.020, 0.013), (0, 0.012)], 24)), shift(0.05, 0.985, 0.09))
    put('watch-pear', lathe([(0, 0), (0.021, 0), (0.021, 0.012), (0.010, 0.020), (0.009, 0.045), (0.017, 0.062), (0.017, 0.078), (0, 0.086)], 18), shift(0.16, 0.985, 0.085))


# -- the log, and who is who

def log():
    L = at(3.56, 0, 153.90, 108)                                 # toward whoever stands in the room
    put = lambda mat, g, M=np.eye(4), **k: room.add(mat, g, L @ M, **k)      # noqa: E731
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        put(OAK, tube(S.curve([(0.225 * c, 0.022, 0.225 * s), (0.160 * c, 0.055, 0.160 * s), (0.085 * c, 0.095, 0.085 * s), (0.035 * c, 0.20, 0.035 * s)], 4), [0.024, 0.023, 0.022, 0.021, 0.020, 0.020, 0.020, 0.020, 0.020, 0.020, 0.020, 0.020, 0.020][:13], 9))
        put(BRASS, geo(ball(0.025, (0.228 * c, 0.021, 0.228 * s), 2, (1, 0.8, 1))))
    put(OAK, lathe([(0, 0.10), (0.050, 0.10), (0.056, 0.13), (0.040, 0.16), (0.032, 0.22), (0.044, 0.34), (0.050, 0.44), (0.034, 0.54), (0.030, 0.58), (0.048, 0.605), (0.048, 0.625), (0.030, 0.645), (0.030, 0.74), (0.060, 0.80), (0, 0.80)], 24))
    B = L @ shift(0, 0.885, 0.01) @ rot('x', 24)
    room.add(OAK, prism([(-0.215, 0.002), (0.215, 0.002), (0.10, -0.055), (-0.10, -0.055)][::-1], -0.24, 0.24, 'x', bevel=0.006), B, grain='x', dice=0.2)
    kit.book(B, 'watch-blue', OAK)
    put(BRASS, tube(S.curve([(0.03, 0.70, -0.03), (0.26, 0.76, -0.10), (0.375, 0.90, -0.135), (0.375, 1.02, -0.140)], 5), 0.0075, 8))
    kit.candle(L @ shift(0.375, 1.015, -0.140), 1.5, 0.10, 0.0125, BRASS)
    # Over it the five of them, a line each.
    R = kit.door_wall(153.55, 1.80)
    room.add('watch-ink', block(-0.50, 0.50, -0.31, 0.31, 0, 0.020, bevel=0), R, dice=0.15)
    framed(R, 1.0, 0.62, OAK, 0.050, 0.045, dice=0.3)
    framed(R @ shift(0, 0, 0.018), 0.97, 0.59, 'gilt', 0.013, 0.012)
    room.spot('roster', ways(R @ shift(0, 0, 0.0215)))


# -- either side of the map

BUST_Z, STAND, OUT = 153.98, 1.30, 0.152                       # where on the wall he stands, how high his bracket's top is over the floor, and how far his axis is from the wall


def portrait():
    """On a bracket at the map's right: Miltiades in his helmet, the museum's scan of a cast (scan.py, ../SOURCES.md). The herm is squared to the wall; his head is turned toward the door by itself."""
    M = kit.far_wall(BUST_Z)
    put = lambda g, **k: room.add('pavon', g, M, **k)      # noqa: E731
    square = lambda rows: loft([[(sx * w, y, z) for sx, z in ((-1, -0.01), (1, -0.01), (1, d), (-1, d))] for y, w, d in rows])      # noqa: E731
    put(tkit.bev(square([(STAND - 0.040, 0.185, 0.330), (STAND, 0.185, 0.330)]), 0.005), grain='x', dice=0.13)
    put(square([(STAND - 0.090, 0.145, 0.270), (STAND - 0.082, 0.148, 0.275), (STAND - 0.070, 0.155, 0.285), (STAND - 0.056, 0.169, 0.305), (STAND - 0.047, 0.174, 0.313), (STAND - 0.040, 0.175, 0.314)]), grain='x', dice=0.16)
    put(tkit.bev(square([(STAND - 0.200, 0.143, 0.266), (STAND - 0.090, 0.143, 0.266)]), 0.004), grain='x', dice=0.20)
    curve = [(STAND - 0.200 - 0.190 * t, 0.136 - 0.050 * t, 0.030 + 0.226 * (1 - t) ** 1.7 + 0.012 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)]
    put(square(curve[::-1]), grain='x')
    put(tkit.bev(square([(STAND - 0.412, 0.098, 0.050), (STAND - 0.390, 0.098, 0.050)]), 0.004), grain='x')
    G = kit.far_wall(BUST_Z, STAND) @ shift(0, 0, OUT)
    room.pivot('bust', spot(G))
    skin = cast('miltiades')
    T = skin.L.reshape(-1, 3)
    C = skin.V[T]
    F = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])
    eyes = np.array([(x, 1.6, z, 1.0) for x in np.linspace(3.45, 8.09, 9) for z in np.linspace(149.7, 154.34, 12)]) @ np.linalg.inv(G).T
    seen = (np.einsum('ijk,ik->ij', eyes[None, :, :3] - C.mean(axis=1)[:, None], F) > 0).any(axis=1)          # not what of his back looks away from every spot a visitor may stand on
    room.add('imago', S.Skin(skin.V, T[seen], skin.N.reshape(-1, 3, 3)[seen].reshape(-1, 3), skin.K.reshape(-1, 3)[seen].ravel(), None, 'stone'), G, to='bust', lit_at=(0, 0.02, 0))      # imago and not statuary, which the map's white buildings wear: the site lays his surface on one paint
    room.close = ['bust']
    room.area(SKY, (kit.far - 1.05, STAND + 1.05, BUST_Z - 1.0), spot(G, 0, 0.30, 0.05), 0.30, 0.30, 1.3 if DAY else 0.9, spread=36)      # what falls slantwise from the shaft: lit from in front only, a face is flat
    room.spot('name', ways(M @ shift(0, STAND - 0.145, 0.2668)))


def painting():
    """At the map's left the wall has a real old painting let into it, which the site lays there (watch.js). Here is its lamp, on a small shelf round the corner."""
    B = kit.north(7.66, 1.60)
    room.add(OAK, block(-0.15, 0.15, 0, 0.022, 0, 0.135, bevel=0.005), B, grain='x', dice=0.2)
    room.add(OAK, prism([(0, 0), (0.105, 0), (0.085, -0.022), (0.022, -0.095), (0, -0.125)], -0.014, 0.014, 'x', bevel=0.004), B)
    kit.oil(B @ place(0.0, 0.022, 0.092, -20), 0.36 if DAY else 1.5, 0.92, 0.05, BRASS)
    room.spot('caption', ways(kit.far_wall(150.025, 0.703) @ shift(0, 0, 0.004)))


# -- the jar

def corner():
    """A tall jar of signal flags, rolled; an arm of iron over it, with a lantern by day, and after hours somebody small that sleeps by day."""
    U = at(4.50, 0, 149.72)
    r = rng('flags')
    room.add('watch-jar', lathe([(0, 0), (0.150, 0), (0.160, 0.012), (0.165, 0.030), (0.215, 0.180), (0.245, 0.330), (0.238, 0.450), (0.190, 0.560), (0.150, 0.610), (0.146, 0.640), (0.168, 0.662), (0.170, 0.676), (0.160, 0.684), (0.138, 0.660), (0.132, 0.60), (0, 0.52)], 40), U, tone=0.4)
    for y, q in ((0.30, 0.243), (0.36, 0.2455)):
        room.add('gilt', lathe([(q - 0.004, y - 0.006), (q + 0.003, y - 0.004), (q + 0.003, y + 0.004), (q - 0.004, y + 0.006)], 40), U)
    dyes = ['watch-red', 'domus-cream', 'watch-blue', 'gold', 'domus-green', 'watch-red', 'domus-cream']
    for k, dye in enumerate(dyes):
        a = TAU * k / len(dyes) + 0.3
        foot, long = np.array([0.035 * math.cos(a), 0.12, 0.035 * math.sin(a)]), 1.12 + 0.34 * r.random()
        lean = np.array([math.cos(a) * (0.074 if math.cos(a) < 0 else 0.060), 0, math.sin(a) * (0.074 if math.sin(a) > 0 else 0.060)])
        tip = foot + np.array([lean[0], 0.55, lean[2]]) * long / 0.62
        F = U @ toward(foot, tip)
        n = float(np.linalg.norm(tip - foot))
        room.add('watch-pear', lathe([(0, n - 0.10), (0.0095, n - 0.10), (0.0095, n - 0.05), (0, n - 0.05)], 8), F, soft=True)      # below that it is in its cloth
        room.add(BRASS, lathe([(0.0095, n - 0.055), (0.013, n - 0.050), (0.008, n - 0.036), (0.014, n - 0.018), (0, n + 0.004)], 14), F)
        roll = [[(q * math.cos(t + 1.3 * y), y, q * math.sin(t + 1.3 * y)) for t, q in ((TAU * i / 15, 0.0175 + 0.0075 * i / 15 + 0.0012 * math.sin(2 * TAU * i / 15 + 14 * y + k) - 0.002 * (j in (2, 4))) for i in range(16))] for j, y in enumerate((0.36, 0.62, n - 0.43, n - 0.32, n - 0.20, n - 0.066))]      # wound round its pole, the loose edge along it, and down into the jar
        room.add(dye, loft(roll), F, tone=0.35 + 0.4 * r.random())
        room.add('rope', [geo(ring(0.0243, 0.0032, 10, 3)).xf(shift(0, y, 0)) for y in (n - 0.43, n - 0.20)], F)
    A = kit.north(4.40, 2.12)
    room.add('iron', [block(-0.022, 0.022, -0.13, 0.13, 0, 0.012, bevel=0.003), tube(S.curve([(0, -0.09, 0.012), (0, -0.05, 0.14), (0, 0.045, 0.27)], 5), 0.0075, 7), tube([(0, 0.055, 0.010), (0, 0.055, 0.40), (0, 0.070, 0.42)], 0.0085, 8), tube(S.curve([(0, 0.055, 0.27), (0, 0.035, 0.335), (0, -0.008, 0.325), (0, -0.002, 0.295)], 4), 0.0055, 6)], A)
    room.add(BRASS, [upright(lathe([(0.0080, 0), (0.0065, 0.005), (0, 0.007)], 10)).xf(shift(0, y, 0.012)) for y in (-0.105, 0.105)], A)
    H = A @ shift(0, 0.040, 0.375)
    if DAY:
        room.add(BRASS, [geo(turn(ring(0.022, 0.0035, 18, 6), 'x', 90)).xf(shift(0, -0.012, 0)), lathe([(0, -0.030), (0.010, -0.034), (0.026, -0.052), (0.062, -0.078), (0.068, -0.090), (0.060, -0.094), (0, -0.094)], 26), lathe([(0, -0.290), (0.050, -0.290), (0.064, -0.282), (0.064, -0.268), (0, -0.266)], 26)], H)
        room.add(BRASS, [tube([(0.057 * math.cos(a), -0.092, 0.057 * math.sin(a)), (0.057 * math.cos(a), -0.270, 0.057 * math.sin(a))], 0.0038, 6) for a in (TAU * k / 6 for k in range(6))], H)
        room.add('wax', lathe([(0, -0.266), (0.019, -0.266), (0.018, -0.190), (0.010, -0.184), (0, -0.186)], 14), H)
        return
    room.pivot('bat', spot(H, 0, 0.010, 0))
    f = S.blend(0.014, S.ell((0, -0.125, 0.004), (0.036, 0.062, 0.034)), S.ell((0, -0.080, 0.0), (0.028, 0.040, 0.026)), S.ell((0, -0.205, 0.012), (0.029, 0.030, 0.029)), S.ell((0, -0.212, 0.036), (0.015, 0.013, 0.019)))
    ears = [S.within(S.ell((s * 0.024, -0.246, 0.006), (0.018, 0.034, 0.011), (0, 0, s * 20)), S.carve(S.ell((s * 0.024, -0.246, 0.006), (0.03, 0.05, 0.03)), S.ell((s * 0.025, -0.250, 0.019), (0.013, 0.028, 0.012), (0, 0, s * 20)), 0.002)) for s in (-1, 1)]
    level, S.LEVEL = S.LEVEL, 1.0
    room.add('watch-fur', S.mould(S.blend(0.006, f, *ears), 0.0058, 850, None, 'skin', lambda P: np.clip(0.35 + 4.0 * (P[:, 2] - 0.0) + 0.35 * (P[:, 1] < -0.19), 0, 1)), H, to='bat', lit_at=(0, 0, 0))
    S.LEVEL = level
    for s in (-1, 1):                                              # wrapped in its wings: a sheet on three long fingers
        rows = []
        for j, yy in enumerate(np.linspace(-0.030, -0.215, 6)):
            t = j / 5
            half = 0.046 + 0.020 * math.sin(math.pi * min(1, t * 1.15)) - 0.022 * t ** 3
            rows.append([(s * half * math.sin(a), yy - 0.012 * abs(math.sin(2.0 * a)) * t, half * math.cos(a) * 1.02) for a in np.linspace(0.16 + 0.35 * t ** 2, 2.75, 9)])
        room.add('watch-wing', [geo(loft(rows if q else [row[::-1] for row in rows], caps=False, ring_closed=False)) for q in (0, 1)], H, to='bat', tone=0.4, soft=True)
        for i in (1, 3, 5):
            room.add('watch-fur', tube([rows[j][i] for j in range(6)], [0.0034, 0.0031, 0.0028, 0.0025, 0.0020, 0.0012], 5), H, to='bat', tone=0.2)
        room.add('watch-fur', tube([(s * 0.013, -0.050, 0), (s * 0.012, -0.012, 0.002), (s * 0.012, 0.012, 0.010), (s * 0.012, 0.016, -0.006)], [0.007, 0.0045, 0.0035, 0.0015], 6), H, to='bat', tone=0.2)
        room.add('eye', geo(ball(0.0046, (s * 0.0135, -0.207, 0.0390), 2)), H, to='bat')


kit.fabric('watch-wall', 'watch-floor', 'watch-vault', 'watch-view')
(kit.by_day if DAY else kit.by_night)(SKY, DOOR)
town_map()
signal_lamp()
sleeper()
slates()
keys()
log()
corner()
portrait()
painting()
kit.lamps(SKY, 3.6 if DAY else 15)
room.write(FOLDER)
