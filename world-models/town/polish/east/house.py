# The players' house: a tiled lean-to against the odeon's back wall, the store under its low eave, and its door in the south gable, straight ahead of
# whoever comes up the paved path. In the town's frame: x X0 to X1 (the odeon's back wall), z Z0 to Z1. What is inside is interiors/odeon.py's; the door
# is cut and hung by interiors/hollow.py from what interiors/rooms.py says, with door_leaves() below.
import math

import numpy as np

import parts
import tkit
from interiors import hollow
from polish import market, square, walls
from polish.east import kit, odeon, store
from tkit import TAU, block, geo, join, lathe, place, prism, rot, shift, turn

lay, size, made = kit.lay, kit.size, kit.made
X0, X1, Z0, Z1 = 32.4, 37.25, 7.6, 18.6
EAVE, FALL, OVER = 3.20, 0.268, 0.30                                              # the wall's top on the low side, how far it rises a metre toward the odeon, how far the roof stands out
FLOOR = 0.14                                                                      # the room's floor, and the slab before its door
MID, HALF, HEAD = 35.2, 0.80, 2.30                                                # the door: its middle, half its width, its head over the floor (interiors/rooms.py 'odeon')
SOUTH, WEST, NORTH = shift(0, 0, Z1), place(X0, 0, 0, 270), place(0, 0, Z0, 180)  # the walls' frames, +z out of each: x is x; x is z; x is -x
PITCH = math.degrees(math.atan(FALL))


def top(x):
    """The wall's top at an x."""
    return EAVE + FALL * (x - X0)


def under_roof(g, side):
    """A gable's piece less what is over the roof's line. side: 1 where its x is the town's, -1 where it is turned about."""
    n = np.array([-side * FALL, 1.0, 0.0])
    return hollow.clip(g, ((side * X0, EAVE, 0.0), n / np.linalg.norm(n)))


def foot(m, F, a, b, seed):
    """The stones the wall stands on, from a to b along it: of uneven length, their upper edge worn."""
    r, at, out = tkit.rng(('house-foot', seed)), a, []
    n = max(1, round((b - a) / 0.95))
    share = np.array([0.7 + 0.6 * r.random() for _ in range(n)])
    for w in share / share.sum() * (b - a):
        out.append(geo(block(at + 0.004, at + w - 0.004, -0.1, 0.56 + 0.016 * r.random(), -0.05, 0.075 + 0.012 * r.random(), bevel=0.016)).xf(F))
        at += w
    m.add('stone-travertine', out)


def shell(m):
    """Its walls: plaster over brick, a brick pier at each corner and between the bays, as the odeon's own back has them."""
    ways = [{'u': MID, 'w': 2 * HALF, 'y0': -0.1, 'y1': FLOOR + HEAD, 'arch': False}]
    south = under_roof(geo(parts.wall(X1 - X0, -0.1, top(X1) + 0.1, 0.5, ways, u0=X0)), 1)
    m.add('stone-plaster', geo(tkit.dice(tkit.to_bm(south), 1.2)).xf(SOUTH))
    north = under_roof(geo(block(-X1, -X0, -0.1, top(X1) + 0.1, -0.3, 0, bevel=0)), -1)
    m.add('stone-plaster', geo(tkit.dice(tkit.to_bm(north), 1.6)).xf(NORTH))
    m.add('stone-plaster', geo(tkit.dice(block(Z0, Z1, -0.1, EAVE, -0.3, 0, bevel=0), 1.4)).xf(WEST))
    piers = [(WEST, z - 0.21, z + 0.21, EAVE - 0.10) for z in (Z0 + 0.21, 13.30, 15.86, Z1 - 0.21)]
    piers += [(NORTH, -x - 0.21, -x + 0.21, top(x - 0.21) - 0.10) for x in (X0 + 0.21, 34.9)]
    piers += [(SOUTH, X0, X0 + 0.42, top(X0) - 0.08)]
    m.add('stone-brick', [geo(tkit.dice(block(a, b, 0.52, y, -0.02, 0.085, bevel=0), 0.9)).xf(F) for F, a, b, y in piers])
    m.add('stone-travertine', [geo(block(a - 0.03, b + 0.03, 2.62, 2.76, -0.02, 0.125, bevel=0.012)).xf(F) for F, a, b, _ in piers])
    foot(m, WEST, Z0 - 0.07, Z1 + 0.07, 'west')
    foot(m, NORTH, -X1, -X0, 'north')
    foot(m, SOUTH, X0, MID - HALF - 0.19, 'south')
    foot(m, SOUTH, MID + HALF + 0.19, X1, 'south-east')


def tiled(m):
    """Its roof: two kinds of tile by turns over boards on rafters, whose ends show under the eave; a board along each gable, the purlins' ends under it."""
    a, b = Z0 - OVER, Z1 + OVER
    R = place(X0 - OVER, top(X0 - OVER) + 0.06, 0, 270) @ rot('x', PITCH)      # along the eave, off the slope, down it
    long = (X1 - X0 + OVER) / math.cos(math.radians(PITCH))
    m.add('stone-timber-dark', geo(tkit.dice(block(a + 0.04, b - 0.04, -0.045, -0.004, -long, 0.0, bevel=0), 1.6)).xf(R))
    n = 18
    m.add('stone-timber', [geo(market.sawn((u, -0.10, -0.62), (u, -0.10, -0.02), 0.085, 0.11, 0.010)).xf(R) for u in np.linspace(a + 0.2, b - 0.2, n)])
    m.add('stone-timber', [geo(market.sawn((u, -0.07, -long + 0.05), (u, -0.07, 0.03), 0.055, 0.20, 0.010)).xf(R) for u in (a + 0.03, b - 0.03)])
    m.add('stone-timber', [geo(market.sawn((u0, -0.16, -v), (u1, -0.16, -v), 0.14, 0.15, 0.014)).xf(R) for v in (0.42, 2.0, 3.6) for u0, u1 in ((a + 0.07, Z0 + 0.1), (Z1 - 0.1, b - 0.07))])
    store.roof_protos()
    r = tkit.rng('house-roof')
    wide, course = (b - a) / 22, 0.60
    rows = int(math.ceil((long - 0.05) / course))
    at = lambda v, k: R @ shift(v, 0.0, 0.06 - course * k - 0.68) @ rot('y', 1.6 * (r.random() - 0.5)) @ size(1.31, 1.2, 1.38)      # noqa: E731
    lay(m, 'stone-clay', store.roof_protos()[0], [at(a + wide * (i + 0.5), k) for i in range(22) for k in range(rows)])
    lay(m, 'stone-clay', store.roof_protos()[1], [at(a + wide * i, k) for i in range(23) for k in range(rows)])
    # The light in it: a glazed box let into the tiles, by day for the sun that shows the plays, after hours green with them.
    L = R @ shift(14.77, 0.0, -1.74)
    m.add('stone-timber', [geo(block(*q, bevel=0.012)).xf(L) for q in ((-0.62, 0.62, 0.0, 0.30, 0.38, 0.46), (-0.62, 0.62, 0.0, 0.30, -0.46, -0.38), (-0.62, -0.54, 0.0, 0.295, -0.38, 0.38), (0.54, 0.62, 0.0, 0.295, -0.38, 0.38))])
    m.add('stone-lead', [geo(block(*q, bevel=0.004)).xf(L) for q in (*[(x - 0.014, x + 0.014, 0.262, 0.292, -0.38, 0.38) for x in (-0.27, 0.0, 0.27)], (-0.54, 0.54, 0.262, 0.290, -0.012, 0.012), (-0.72, 0.72, 0.075, 0.10, 0.46, 0.62))])
    m.add('lit-phial-green', geo(block(-0.54, 0.54, 0.250, 0.270, -0.38, 0.38, bevel=0)).xf(L))


def way_in(m):
    """The door's stone, the slab before it, the hood over it, and what a player finds beside it."""
    J = SOUTH @ shift(MID, FLOOR, 0)
    m.add('stone-travertine', [geo(block(s * (HALF + 0.09) - 0.095, s * (HALF + 0.09) + 0.095, -0.2, HEAD, -0.06, 0.085, bevel=0.014)).xf(J) for s in (-1, 1)])
    m.add('stone-travertine', geo(block(-HALF - 0.27, HALF + 0.27, HEAD, HEAD + 0.24, -0.06, 0.110, bevel=0.016)).xf(J))
    m.add('stone-marble', geo(block(-HALF - 0.32, HALF + 0.32, HEAD + 0.24, HEAD + 0.31, -0.04, 0.17, bevel=0.018)).xf(J))
    lay(m, 'stone-travertine', walls.dished(2.44, FLOOR + 0.096, 1.0, 0.016), [SOUTH @ shift(MID, -0.10, 0)])
    store.mat_(m, SOUTH @ place(MID, FLOOR, 0.64, 2))
    store.hood(m, SOUTH @ shift(0, 0.34, 0), MID)
    kit.bracket(m, SOUTH, 36.74, 2.86, 0.46, 130.0)
    store.bills(m, SOUTH @ shift(36.72, 1.62, 0.0))
    # The house's sign: one large button.
    B = SOUTH @ shift(33.42, 1.98, 0)
    fine = lambda g: kit.fine(g, 12.0)                                    # noqa: E731
    m.add('stone-timber', fine(geo(turn(lathe([(0.0, 0.0), (0.44, 0.0), (0.455, 0.012), (0.450, 0.040), (0.42, 0.050), (0.0, 0.050)], 40), 'x', 90)).xf(B)))
    m.add('stone-gold', fine(geo(turn(lathe([(0.330, 0.046), (0.345, 0.075), (0.375, 0.090), (0.405, 0.075), (0.415, 0.046)], 40), 'x', 90)).xf(B)))
    m.add('lit-phial-green', fine(geo(turn(lathe([(0.335, 0.050), (0.330, 0.080), (0.295, 0.105), (0.20, 0.122), (0.0, 0.130)], 40), 'x', 90)).xf(B)))
    m.add('stone-gold', geo(prism([(-0.085, -0.140), (0.155, 0.0), (-0.085, 0.140)], 0.110, 0.148, 'z', 0.012)).xf(B))
    lay(m, 'stone-bronze', walls.nail(0.016, 0.012), [B @ shift(0.432 * math.cos(a), 0.432 * math.sin(a), 0.046) for a in (TAU * k / 12 for k in range(12))])


def side(m):
    """The long low wall south of the store: a painted panel with a mask, and a barred window onto the room's dark, a bench under it."""
    store.bench(m, WEST @ shift(17.15, 0, 0.32))
    kit.footed(m, [(X0 - 0.32, 17.15, 0.12, 0.44, 0)])
    odeon.field(m, WEST, 13.72, 15.44, 0.98, 2.44, 'stone-fresco-black', 'mask')
    w, y0, y1, u = 0.86, 1.42, 2.34, 17.15
    m.add('stone-travertine', [geo(block(*q, bevel=0.012)).xf(WEST) for q in ((u - w / 2 - 0.12, u + w / 2 + 0.12, y0 - 0.12, y0, -0.02, 0.14), (u - w / 2 - 0.10, u + w / 2 + 0.10, y1, y1 + 0.13, -0.02, 0.09), *[(u + s * (w / 2 + 0.05) - 0.05, u + s * (w / 2 + 0.05) + 0.05, y0, y1, -0.02, 0.06) for s in (-1, 1)])])
    m.add('lit-window', geo(block(u - w / 2, u + w / 2, y0, y1, -0.02, 0.010, bevel=0)).xf(WEST))
    m.add('stone-iron', [geo(tkit.cylinder(0.013, y1 - y0, (u - w / 2 + w * (k + 0.5) / 5, (y0 + y1) / 2, 0.040), 8)).xf(WEST) for k in range(5)] + [geo(block(u - w / 2, u + w / 2, y - 0.014, y + 0.014, 0.030, 0.050, bevel=0)).xf(WEST) for y in (y0 + 0.24, y1 - 0.24)])


def house():
    m = tkit.Model('players-house')
    shell(m)
    tiled(m)
    way_in(m)
    side(m)
    return m


# -- its door

def leaf(s):
    """One leaf as {stuff: [shape]}: x from the way in's middle, its hinge at s * HALF, y over the floor, z out. A frame of planed oak, three fields
    painted green in gilt beads, a round boss in the upper one, two straps, a ring."""
    r, out = tkit.rng(('house-leaf', s)), {}
    e0, e1, y0, y1 = 0.003, HALF - 0.003, 0.045, HEAD - 0.010                    # from the hinge to where the two meet
    at = lambda a, b: tuple(sorted((s * (HALF - a), s * (HALF - b))))           # noqa: E731

    def add(mat, *geos):
        out.setdefault('stone-' + mat, []).extend(geos)
    add('timber-dark', geo(block(*at(e0, e1), y0, y1, -0.060, -0.036, bevel=0)))
    rails = [y0, y0 + 0.17, 0.80, 0.91, 1.56, 1.67, y1 - 0.13, y1]
    add('timber', *[geo(block(*at(a, b), y0, y1, -0.040, 0.0, bevel=0.007)) for a, b in ((e0, 0.105), (e1 - 0.105, e1))], *[geo(block(*at(0.105, e1 - 0.105), rails[i], rails[i + 1], -0.040, -0.003, bevel=0.006)) for i in (0, 2, 4, 6)])
    x0, x1 = at(0.105, e1 - 0.105)
    for a, b in ((rails[1], rails[2]), (rails[3], rails[4]), (rails[5], rails[6])):
        add('paint-green', geo(tkit.loft([[(x0 + q, a + q, z), (x1 - q, a + q, z), (x1 - q, b - q, z), (x0 + q, b - q, z)] for q, z in ((0, -0.034), (0.024, -0.030), (0.060, -0.014), (0.068, -0.012))])))
        c, w, h = (x0 + x1) / 2, (x1 - x0) / 2 - 0.013, (b - a) / 2 - 0.013
        add('gold', geo(tkit.loft([[(c + sx * (w + o), (a + b) / 2 + sy * (h + o), z) for o, z in ((0.010, -0.034), (0.0, -0.016), (-0.010, -0.034))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], loop=True)))
    B = shift((x0 + x1) / 2, (rails[5] + rails[6]) / 2, -0.013)
    add('gold', geo(turn(lathe([(0.108, 0.0), (0.112, 0.012), (0.098, 0.022), (0.084, 0.012)], 24), 'x', 90)).xf(B))
    add('paint-red', geo(turn(lathe([(0.086, 0.010), (0.070, 0.024), (0.0, 0.032)], 20), 'x', 90)).xf(B))
    strap = [(0.0, 0.034), (0.10, 0.034), (0.40, 0.022), (0.47, 0.018), (0.50, 0.040), (0.545, 0.050), (0.58, 0.032), (0.565, 0.016), (0.64, 0.0)]
    for y in (y0 + 0.085, y1 - 0.065):
        pts = [(x, h) for x, h in strap] + [(x, -h) for x, h in strap[-2::-1]]
        pts = [(s * (HALF - 0.006 - x), y + h) for x, h in pts]
        add('iron', hollow.plate(pts if s > 0 else pts[::-1], -0.004, 0.010, 0.003, back=False))
        add('iron', *[hollow.nail(s * (HALF - 0.006 - x), y, 0.009, 0.013) for x in (0.05, 0.22, 0.40, 0.535)], geo(tkit.cylinder(0.016, 0.12, (s * (HALF - 0.004), y, -0.045), 8)))
    add('bronze', *[hollow.nail(s * (HALF - x), y + 0.004 * r.random(), -0.001, 0.015) for x in (0.055, e1 - 0.052) for y in np.linspace(0.36, 1.98, 7) if abs(y - 1.17) > 0.12 or x < 0.4])
    px, py = s * (HALF - e1 + 0.056), 1.17
    ring = [(px + 0.058 * math.sin(a), py - 0.052 + 0.058 * math.cos(a), 0.022 + 0.010 * math.cos(a)) for a in (TAU * k / 18 for k in range(18))]
    add('bronze', geo(turn(lathe([(0.044, 0.0), (0.046, 0.006), (0.030, 0.014), (0.016, 0.030), (0.0, 0.034)], 20), 'x', 90)).xf(shift(px, py, -0.002)), hollow.hoop(ring, (px, py - 0.052, 0.022), 0.0075))
    if s < 0:                                                            # a strip nailed over the joint, no light comes through
        add('timber', geo(block(-0.034, 0.030, y0 + 0.01, y1 - 0.01, -0.076, -0.060, bevel=0)))
        add('gold', geo(prism([(-0.020, y0 + 0.02), (0.014, y0 + 0.02), (0.014, y1 - 0.02), (-0.020, y1 - 0.02)], -0.002, 0.012, 'z', 0.004)))
    return out


def door_leaves():
    """The two of them for interiors/hollow.py: the leaf at the lower x first."""
    M = SOUTH @ shift(MID, FLOOR, -0.385)
    return [(k, 'shell', mat, tkit.merge(geos), M) for k, s in ((0, -1), (1, 1)) for mat, geos in leaf(s).items()]
