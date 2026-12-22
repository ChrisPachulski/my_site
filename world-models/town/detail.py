# What use and time have put on the forecourt: the site's own dressing, over the town's plan. Nothing here stands
# where a visitor walks (src/world/village/plan.js does not know of it): it hangs, climbs, is carved in relief, or
# is a tuft of grass. Each function gives a Model in the town's frame; export_site.py takes them all.
#
# What each is after is in the board of photographs this pass was built to: Pompeii's shop fronts and street shrines,
# Ostia's drainpipes, the Pantheon's frieze and porch, strings of lamps on a timbered front.
import math

import bpy  # noqa: F401
import numpy as np

import flora
import layout
import parts
import props
import tkit
from tkit import TAU, ball, block, geo, join, lathe, move, place, prism, scatter, shift, tube, turn

FRONTS = ('row-west', 'smithy', 'counting', 'bakery', 'schola')


def front_of(name):
    """(facade frame, width, bays): u from the front's left end as one faces it, y up, w out of the wall."""
    w, d, cx, cz, yaw, bays, _ = layout.HOUSES[name]
    return place(cx, 0, cz, yaw) @ shift(-w / 2, 0, d / 2), w, bays


def shops(m, name):
    """What hangs in a shop's arch, and its lamp after hours."""
    F, w, bays = front_of(name)
    bw = w / len(bays)
    r = tkit.rng(('shop', name))
    ham = geo(lathe([(0, -0.52), (0.07, -0.5), (0.115, -0.38), (0.09, -0.22), (0.035, -0.1), (0.02, 0.0), (0, 0.0)], 7))
    string = geo(join(*[ball(0.034, (0.028 * math.sin(k * 2.2), -0.05 - 0.04 * k, 0.028 * math.cos(k * 2.2)), 1, (1, 1.2, 1)) for k in range(10)]))
    hams, strings = [], []
    for i, bay in enumerate(bays):
        if bay['kind'] != 'arch':
            continue
        u, ow = bw * (i + 0.5), bay.get('w', min(bw - 1.1, 3.0))
        top = bay.get('spring', 2.15) + ow / 2
        shop = bay.get('shop', True)
        y = top - 0.42
        m.add('stone-timber-dark', geo(tube([(u - ow * 0.36, y, -0.62), (u + ow * 0.36, y, -0.62)], 0.025, 5)).xf(F))
        for k in range(6 if shop else 3):
            x = u - ow * 0.3 + ow * 0.6 * (k + 0.3 * r.random()) / (5 if shop else 2)
            (hams if (k + i) % 2 else strings).append(F @ place(x, y - 0.02, -0.62, r.random() * 360, 0.8 + 0.4 * r.random()))
        m.light((F @ np.array([u, 1.75, -1.25, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'night')
        m.light((F @ np.array([u, 1.75, -1.25, 1.0]))[:3], 'lit-window', 60.0, 0.1, 'day')
        lamp = lathe([(0, 0), (0.05, 0), (0.085, 0.03), (0.06, 0.06), (0, 0.06)], 8)
        m.add('stone-clay', geo(move(lamp, u + ow * 0.2, 0.98, -0.5)).xf(F))
        m.add('lit-fire', geo(tkit.cone(0.022, 0.09, (u + ow * 0.2 + 0.07, 1.03, -0.5), 5)).xf(F), 'night')
        if not shop:                                                    # a workroom: sacks and a bench at the back
            m.add('stone-timber', geo(join(block(u - ow / 2 + 0.1, u + ow / 2 - 1.3, 0.8, 0.88, -2.5, -1.95, bevel=0.01), *[block(x - 0.05, x + 0.05, 0, 0.8, -2.3, -2.15, bevel=0) for x in (u - ow / 2 + 0.25, u + ow / 2 - 1.5)])).xf(F))
            sack = lathe([(0, 0), (0.24, 0.0), (0.31, 0.12), (0.29, 0.34), (0.17, 0.5), (0.06, 0.56), (0.075, 0.6), (0.13, 0.68), (0, 0.64)], 11)
            flora.rough(sack, 0.09, 4.0, i)
            sack = geo(sack)
            m.add('stone-rope', [sack.at(u - ow / 2 + 0.42 + 0.56 * k, 0, -1.45 + 0.25 * k, 70 * k, 1 - 0.12 * k).xf(F) for k in range(2)])
            m.add('stone-clay', [geo(move(props.amphora_shape(0.62), u - ow / 2 + 0.4 + 0.34 * k, 0.88, -2.25)).xf(F) for k in range(3)])
    if hams:
        m.add('stone-cloth-brown', scatter(ham, hams))
        m.add('stone-rope', scatter(string, strings))


def drains(m, name):
    """Terracotta drainpipes down a front, in socketed lengths, held by iron straps."""
    F, w, bays = front_of(name)
    ground, bw = 4.3, w / len(bays)
    length = geo(lathe([(0.058, 0), (0.052, 0.62), (0.078, 0.62), (0.078, 0.72), (0.058, 0.72)], 8))
    strap = geo(block(-0.1, 0.1, 0, 0.035, 0.0, 0.17, bevel=0))
    at = [0.42, w - 0.42] + ([bw * 2, bw * 4] if len(bays) > 4 and name != 'schola' else [])
    m.add('stone-clay', scatter(length, [F @ place(u, 0.42 + 0.72 * k, 0.1) for u in at for k in range(int((ground - 0.5) / 0.72))]))
    m.add('stone-iron', scatter(strap, [F @ place(u, y, 0) for u in at for y in (1.2, 2.6, 3.7)]))


def street_shrine(m, name, u, y=1.75):
    """A painted niche to the street's own gods: a little temple front, two painted figures' worth of colour, a lamp on its sill."""
    F, _, _ = front_of(name)
    G = F @ shift(u, y, 0)
    m.add('stone-marble', geo(join(block(-0.46, 0.46, -0.1, 0, -0.02, 0.2, bevel=0.012), block(-0.4, -0.29, 0, 0.78, -0.02, 0.1, bevel=0.01), block(0.29, 0.4, 0, 0.78, -0.02, 0.1, bevel=0.01),
                                   block(-0.45, 0.45, 0.78, 0.88, -0.02, 0.14, bevel=0.01), prism([(-0.5, 0.88), (0.5, 0.88), (0, 1.14)], -0.02, 0.15, 'z', 0.01))).xf(G))
    m.add('stone-cloth-ochre', geo(block(-0.29, 0.29, 0, 0.78, -0.01, 0.015, bevel=0)).xf(G))
    m.add('stone-cloth-red', geo(join(block(-0.2, -0.09, 0.1, 0.5, 0.01, 0.025, bevel=0), block(0.09, 0.2, 0.1, 0.5, 0.01, 0.025, bevel=0), block(-0.29, 0.29, 0.62, 0.66, 0.01, 0.022, bevel=0))).xf(G))
    m.add('stone-leaf-box', geo(tube([(-0.26, 0.72, 0.03), (-0.12, 0.64, 0.05), (0, 0.7, 0.05), (0.12, 0.64, 0.05), (0.26, 0.72, 0.03)], 0.02, 4)).xf(G))
    m.add('stone-clay', geo(move(lathe([(0, 0), (0.05, 0), (0.08, 0.03), (0.05, 0.06), (0, 0.06)], 8), 0, 0, 0.12)).xf(G))
    m.add('lit-fire', geo(tkit.cone(0.02, 0.08, (0.05, 0.05, 0.12), 5)).xf(G), 'night')


def ivy(m, name, u0, u1, height, count, seed, mat='stone-leaf-box', lean=0.0):
    """A climber on a front between u0 and u1: a stem that forks, and leaves thickest along it."""
    F, _, _ = front_of(name)
    r = tkit.rng(('ivy', name, seed))
    stems = []
    for k in range(4):
        x, pts = u0 + (u1 - u0) * (0.2 + 0.2 * k), []
        for j in range(8):
            t = j / 7
            pts.append((x + lean * t + 0.22 * math.sin(4.0 * t + 1.7 * k) + (k - 1.5) * (u1 - u0) * 0.2 * t, height * t * (0.72 + 0.09 * k), 0.05))
        stems.append(pts)
        m.add('stone-bark', geo(tube(pts, [0.035 * (1 - 0.8 * i / 7) for i in range(8)], 5)).xf(F))
    mats = []
    for _ in range(count):
        pts = stems[int(r.random() * 4)]
        t = r.random() ** 0.62 * 6.99
        i = int(t)
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        p = a + (b - a) * (t - i) + np.array([r.gauss(0, 0.17 + 0.03 * t), r.gauss(0, 0.13), 0.03 + 0.09 * r.random()])
        if p[1] > 0.1:
            mats.append(F @ flora.outward(p, (r.gauss(0, 0.5), -0.25 + r.gauss(0, 0.5), 1.0), 0.12 + 0.09 * r.random(), r.random() * TAU))
    m.add(mat, scatter(flora.spray(4, 0.36, 1.2, 'ivy'), mats))


def sill_pots(m, name, ys, seed):
    """Pots on some of a Roman front's window sills."""
    F, w, bays = front_of(name)
    r = tkit.rng(('sills', name, seed))
    pot = geo(lathe([(0, 0), (0.07, 0), (0.1, 0.14), (0.11, 0.17), (0.085, 0.17), (0, 0.13)], 9))
    pots, leaves = [], []
    for i in range(len(bays)):
        for s in (-0.28, 0.02, 0.3):
            if r.random() < 0.45:
                p = F @ place(w * (i + 0.5) / len(bays) + s, ys, 0.02, r.random() * 360, 0.85 + 0.3 * r.random())
                pots.append(p)
                leaves += [p @ place(0, 0.13, 0, 120 * k, 0.24) for k in range(3)]
    if pots:
        m.add('stone-clay', scatter(pot, pots), 'day')
        m.add('stone-leaf-box', scatter(flora.spray(4, 0.36, 1.2, 'ivy'), leaves), 'day')


def lamp_string(m, a, b, sag, count):
    """A rope of small lamps between two points: they glow and light nothing (the lanterns do that)."""
    a, b = np.array(a), np.array(b)

    def at(t):
        return a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0])
    m.add('stone-rope', tube([tuple(at(i / 12)) for i in range(13)], 0.011, 3), 'night')
    bulb = geo(lathe([(0, -0.07), (0.022, -0.06), (0.03, -0.038), (0.014, 0.0), (0, 0.004)], 7))
    m.add('lit-lamp', scatter(bulb, [shift(*(at((i + 0.5) / count) - np.array([0, 0.02, 0]))) for i in range(count)]), 'night')


def strings(m, name, y=3.95, out=0.62):
    """Lamps strung bay to bay under a jetty."""
    F, w, bays = front_of(name)
    n = len(bays)
    for i in range(n):
        p, q = F @ np.array([w * i / n + 0.12, y, out, 1.0]), F @ np.array([w * (i + 1) / n - 0.12, y, out, 1.0])
        lamp_string(m, p[:3], q[:3], 0.34, max(6, int(w / n / 0.42)))
        for e in (w * i / n + 0.12, w * (i + 1) / n - 0.12):            # each end on a hook under the jetty
            m.add('stone-iron', geo(tube([(e, y - 0.02, out), (e, y + 0.42, out)], 0.012, 4)).xf(F), 'night')


def porch():
    """The portico's carving: swags and rosettes along the frieze, and a relief of a hero in a frame on the wall each side of the door."""
    m = tkit.Model('detail-porch')
    base, px = 0.45 + 9.6, 12.0
    swag = geo(join(tube([(-0.62, 0.2, 0.03), (-0.36, 0.02, 0.08), (0, -0.07, 0.1), (0.36, 0.02, 0.08), (0.62, 0.2, 0.03)], [0.035, 0.07, 0.09, 0.07, 0.035], 7),
                    tube([(-0.62, 0.2, 0.03), (-0.66, -0.12, 0.03)], [0.03, 0.045], 5)))
    rose = geo(join(turn(lathe([(0, 0), (0.17, 0), (0.15, 0.05), (0.07, 0.03), (0.05, 0.09), (0, 0.1)], 12), 'x', 90)))
    y, zf = base + 1.42, 30.8
    n = 15
    xs = [-px + 1.2 + (2 * px - 2.4) * i / n for i in range(n + 1)]
    m.add('stone-marble', scatter(swag, [place(x + (px - 1.2) / n, y, zf) for x in xs[:-1]]))
    m.add('stone-bronze', scatter(rose, [place(x, y + 0.2, zf) for x in xs]))
    for s in (-1, 1):
        side = [place(s * (px - 0.45), y, 19.8 + 1.45 * k, 90 * s) for k in range(8)]
        m.add('stone-marble', scatter(swag, side))
        m.add('stone-bronze', scatter(rose, [M @ shift(0.725, 0.2, 0) for M in side]))
    mod = geo(block(-0.09, 0.09, -0.12, 0.03, 0, 0.38, bevel=0))
    m.add('stone-marble', scatter(mod, [place(-px + 0.7 + (2 * px - 1.4) * i / 34, base + 2.37, 30.95) for i in range(35)]))
    for s in (-1, 1):
        G = place(s * 7.7, 0.45, 19.0)
        m.add('stone-marble', geo(join(block(-1.05, 1.05, 0.85, 1.05, 0, 0.24, bevel=0.02), block(-0.95, -0.72, 1.05, 4.1, 0, 0.17, bevel=0.02), block(0.72, 0.95, 1.05, 4.1, 0, 0.17, bevel=0.02),
                                       block(-1.05, 1.05, 4.1, 4.36, 0, 0.22, bevel=0.02), prism([(-1.12, 4.36), (1.12, 4.36), (0, 4.95)], 0, 0.24, 'z', 0.02))).xf(G))
        m.add('stone-dado', geo(block(-0.72, 0.72, 1.05, 4.1, 0, 0.03, bevel=0)).xf(G))
        body = join(tube([(0, 1.12, 0.03), (0.03, 1.9, 0.05), (0, 2.5, 0.06), (0, 2.95, 0.05), (0, 3.12, 0.05)], [0.34, 0.27, 0.27, 0.32, 0.12], 12), ball(0.17, (0, 3.36, 0.08), 2, (0.9, 1.15, 0.9)),
                    tube([(-0.3, 2.95, 0.07), (-0.44, 2.5, 0.12), (-0.3, 2.12, 0.2)], [0.09, 0.075, 0.055], 7), tube([(0.3, 2.95, 0.07), (0.5, 2.75, 0.12), (0.52, 3.25, 0.12)], [0.09, 0.075, 0.055], 7),
                    *[tube([(-0.26 + 0.13 * k, 2.9, 0.24 - 0.05 * abs(k - 2)), (-0.2 + 0.1 * k, 2.2, 0.28 - 0.04 * abs(k - 2)), (-0.3 + 0.15 * k, 1.14, 0.3 - 0.06 * abs(k - 2))], 0.035, 5) for k in range(5)])
        m.add('stone-marble', geo(body).xf(G))
        m.add('stone-bronze', geo(tube([(0.52, 1.15, 0.16), (0.52, 3.95, 0.16)], 0.02, 6)).xf(G))
    for s in (-1, 1):                                                   # a bronze lamp on chains between the inner columns
        G = place(s * 3.1, 0.45 + 5.2, 23.6)
        m.add('stone-bronze', geo(join(lathe([(0, 0.0), (0.1, 0.0), (0.34, 0.1), (0.42, 0.2), (0.38, 0.22), (0.12, 0.12), (0, 0.12)], 14), tube([(0, 0.12, 0), (0, 4.0, 0)], 0.018, 4),
                                        *[tube([(0.38 * math.sin(a), 0.2, 0.38 * math.cos(a)), (0, 1.0, 0)], 0.01, 3) for a in (0, TAU / 3, 2 * TAU / 3)])).xf(G))
        m.add('lit-lamp', scatter(geo(lathe([(0, 0), (0.026, 0.02), (0.022, 0.06), (0, 0.12)], 6)), [G @ place(0.38 * math.sin(TAU * k / 6 + 0.5), 0.2, 0.38 * math.cos(TAU * k / 6 + 0.5)) for k in range(6)]), 'night')
        m.light((G @ np.array([0, 0.1, 0, 1.0]))[:3], 'lit-lamp', 143.0, 0.2, 'night')
    return m


def basin():
    """The fountain's masks: a lion's head on each face of the basin, spouting."""
    m = tkit.Model('detail-basin')
    d = 3.55 * math.cos(TAU / 16) + 0.12
    mane = [prism([(-0.05, 0.08), (0.05, 0.08), (0.035, 0.2), (0.0, 0.255 - 0.03 * (k % 2)), (-0.035, 0.2)], -0.02, 0.035 + 0.02 * (k % 2), 'z') for k in range(13)]
    for k, lock in enumerate(mane):
        turn(lock, 'z', 360.0 * k / 13, (0, 0, 0))
    lion = geo(join(ball(0.135, (0, 0.01, 0.03), 2, (1, 1.12, 0.75)), ball(0.075, (0, -0.055, 0.125), 2, (1.15, 0.85, 0.9)), ball(0.028, (0, -0.01, 0.185), 1, (1.3, 0.8, 1)), block(-0.035, 0.035, -0.02, 0.09, 0.08, 0.15, bevel=0.01),
                    *[ball(0.034, (s * 0.062, 0.06, 0.1), 1, (1.3, 0.7, 1)) for s in (-1, 1)], *[ball(0.04, (s * 0.115, 0.12, 0.04), 1, (1, 1, 0.6)) for s in (-1, 1)], *mane))
    at = [place(0, 0, 55.0, 360.0 * k / 8) @ shift(0, 0.76, d) for k in range(8)]
    m.add('stone-travertine', scatter(lion, at))
    fall = geo(tube([(0, -0.06, 0.2), (0, -0.09, 0.32), (0, -0.2, 0.42), (0, -0.4, 0.48)], [0.018, 0.02, 0.018, 0.014], 5))
    m.add('lit-water', scatter(fall, at))
    return m


def weeds():
    """Grass where nobody treads: along the feet of the walls, round the fountain's lowest step, and over the open ground."""
    m = tkit.Model('detail-green')
    r = tkit.rng('weeds')
    tuft = flora.spray(5, 0.075, 0.75, 'grass')
    small, big = [], []
    for name in FRONTS:
        F, w, bays = front_of(name)
        for _ in range(int(w * 2.0)):
            u = r.random() * w
            if bays[int(u / w * len(bays))]['kind'] == 'arch' and r.random() < 0.8:
                continue
            small.append(F @ place(u, 0.0, 0.13 + 0.09 * r.random(), r.random() * 360, 0.09 + 0.15 * r.random()))
    for _ in range(46):
        a = r.random() * TAU
        small.append(place(5.02 * math.sin(a), 0, 55 + 5.02 * math.cos(a), r.random() * 360, 0.07 + 0.08 * r.random()))
    while len(big) < 760:
        x, z = r.uniform(-42, 42), r.uniform(14, 78)
        inside = abs(x) < 27.4 and z > 32.6 or abs(x) < 13.2 or abs(abs(x) - 32.4) < 5.6 and z > 32.4
        patch = math.sin(x * 0.31 + 1.0) + math.sin(z * 0.27 + 0.6 * x * 0.2) + 1.2 * r.random()
        if not inside and patch > 0.75:
            big.append(place(x, -0.05, z, r.random() * 360, (0.12 + 0.34 * r.random() ** 2) * (1.0 if patch > 1.2 else 0.7)))
    stones = []
    while len(stones) < 260:
        x, z = r.uniform(-42, 42), r.uniform(14, 78)
        if not (abs(x) < 27.4 and z > 32.6 or abs(x) < 13.2 or abs(abs(x) - 32.4) < 5.6 and z > 32.4):
            q = 0.03 + 0.10 * r.random() ** 3
            stones.append(place(x, -0.45, z, r.random() * 360) @ np.diag([q * 1.4, q * 0.8, q, 1.0]))
    m.add('stone-tufa', scatter(geo(ball(1.0, (0, 0.2, 0), 1)), stones))
    m.add('stone-leaf-olive', scatter(tuft, small + big))
    return m


def street(name, group):
    """One front's dressing."""
    m = tkit.Model('detail-' + group + '-' + name)
    shops(m, name)
    drains(m, name)
    if name != 'schola':
        strings(m, name)
        sill_pots(m, name, 4.3 + 0.18 + 0.95, 1)
    return m


def forecourt():
    """[(Model, group it is drawn with)]."""
    out = []
    for name in FRONTS:
        group = {'row-west': 'west', 'schola': 'south'}.get(name, 'east')
        m = street(name, group)
        if name == 'row-west':
            for u in (37.0 / 6 * 1, 37.0 / 6 * 3, 37.0 / 6 * 5):
                street_shrine(m, name, u)
            ivy(m, name, 34.9, 36.5, 6.6, 420, 1, lean=-0.5)
            ivy(m, name, 11.7, 13.0, 3.7, 240, 2)
        elif name == 'counting':
            ivy(m, name, 11.7, 13.0, 6.8, 400, 3, lean=-0.6)
        elif name == 'bakery':
            ivy(m, name, 12.5, 13.4, 5.6, 180, 4, lean=-0.4)
        elif name == 'schola':
            ivy(m, name, 0.7, 2.2, 3.6, 140, 5)
        out.append((m, group))
    out += [(porch(), 'porch'), (basin(), 'middle'), (weeds(), 'green')]
    return out
