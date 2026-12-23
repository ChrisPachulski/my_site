# What stands on the odeon (places.py builds it): the masks and lamps in the stage's front, the muses in its niches, the dolphins at
# the ends of the seats, the doors' leaves and what is behind them, the masts over the back row, and the players' store
# against the back wall. All in the odeon's own frame: the orchestra's centre is the origin, the seats rise toward +z,
# the stage is across -z with its floor 1.15 up. MASK and rack() are used by the figures too.
import math

import numpy as np

import parts
import props
import sculpt
import tkit
from districts.east_parts import lanterns, once
from sculpt import blend, both, carve, curve, ell, mould, noise, path, slab, within
from tkit import TAU, ball, block, cone, geo, join, lathe, loft, move, place, prism, scatter, shift, tube, turn

SH, FRONT, WALL, BACK = 1.15, -4.5, -7.4, -9.25                          # the stage's floor, its front edge, the painted wall, the building's back
E1 = SH + 3.4


def mask(kind='comic'):
    """A player's mask, 0.42 high, looking toward +z off a wall at z = 0: a wide open mouth, hollow eyes, hair in corkscrews over the
    brow. The comic one grins under arched brows; the tragic one's brows rise to the middle and its mouth turns down."""
    glad = kind == 'comic'
    face = blend(0.05, ell((0, 0.02, 0.0), (0.135, 0.175, 0.105)), ell((0, -0.085, 0.022), (0.098, 0.085, 0.078)))
    if glad:
        face = blend(0.022, face, both(ell((0.068, -0.022, 0.082), (0.036, 0.029, 0.030))), path(curve([(-0.094, -0.030, 0.062), (-0.066, -0.105, 0.084), (0, -0.136, 0.094), (0.066, -0.105, 0.084), (0.094, -0.030, 0.062)], 6), 0.017))
        brows = both(path(curve([(0.016, 0.060, 0.106), (0.048, 0.094, 0.098), (0.098, 0.050, 0.058)], 5), 0.0135))
    else:
        face = blend(0.022, face, both(ell((0.066, -0.040, 0.070), (0.028, 0.040, 0.026))), path(curve([(-0.056, -0.128, 0.070), (-0.045, -0.072, 0.090), (0, -0.054, 0.099), (0.045, -0.072, 0.090), (0.056, -0.128, 0.070)], 6), 0.0145))
        brows = both(path(curve([(0.014, 0.106, 0.098), (0.050, 0.082, 0.098), (0.098, 0.040, 0.060)], 5), 0.0135))
    face = blend(0.012, face, brows, path([(0, 0.070, 0.098), (0, 0.030, 0.118), (0, -0.004, 0.134)], [0.0135, 0.0155, 0.021]), both(ell((0.018, -0.006, 0.118), (0.014, 0.012, 0.014))))
    eyes = both(ell((0.046, 0.040, 0.100), (0.026, 0.0165, 0.050), (0, 18, 12 if glad else -16)))
    face = carve(face, eyes, 0.006)
    if glad:
        mouth = blend(0.012, both(path(curve([(0.0, -0.092, 0.10), (0.044, -0.080, 0.095), (0.070, -0.044, 0.08)], 5), [0.030] * 5 + [0.024] * 5 + [0.010])), ell((0, -0.092, 0.09), (0.040, 0.027, 0.06)))
    else:
        mouth = blend(0.010, ell((0, -0.098, 0.09), (0.032, 0.030, 0.06)), both(path([(0.022, -0.096, 0.088), (0.044, -0.128, 0.078)], [0.022, 0.011])))
    face = carve(face, mouth, 0.007)
    locks = []
    for row, (count, y, z, rad) in enumerate(((9, 0.176, 0.050, 0.0235), (8, 0.208, 0.018, 0.026))):
        for k in range(count):
            a = (k - (count - 1) / 2) * (2.35 / (count - 1)) * 1.02
            x = 0.150 * math.sin(a)
            fall = 0.075 + 0.120 * abs(math.sin(a)) ** 2.2
            top = np.array([x * 0.72, y - 0.052 * (1 - math.cos(a)) * 1.6, z + 0.030 * math.cos(a)])
            end = np.array([x * 1.12, top[1] - fall, z + 0.048 * math.cos(a) + 0.006])
            locks.append(path([top, (top + end) / 2 + [x * 0.05, 0.006, 0.012], end], [rad, rad * 0.92, rad * 0.62]).shifted(lambda P, q=k: -0.0042 * np.sin(P[:, 1] * 190 + 3.0 * q + P[:, 0] * 90)))
    hair = blend(0.004, ell((0, 0.150, -0.010), (0.130, 0.066, 0.070)), *locks)
    whole = blend(0.006, face, hair)
    if glad:                                                            # the old slave's beard, in tight curls under the grin
        whole = blend(0.005, whole, *[ell((0.030 * k, -0.166 - 0.020 * (1 - (k / 2.6) ** 2), 0.062 - 0.006 * abs(k)), 0.0245) for k in (-2.4, -1.2, 0, 1.2, 2.4)])
    whole = within(whole, slab((-0.4, -0.4, -0.035), (0.4, 0.4, 0.4)))
    # painted, it is dark where it is cut through, red in the hair and beard; carved, only the edges of those cuts show
    dark = (lambda P: 0.0015 - eyes.d(P), 0.0), (lambda P: 0.0015 - mouth.d(P), 0.0)
    red = lambda P: 1.0 + 1.0 * np.clip(np.maximum(P[:, 1] - 0.112 + 0.9 * np.maximum(np.abs(P[:, 0]) - 0.05, 0) * 1.6, -0.150 - P[:, 1]) / 0.012, 0, 1)      # noqa: E731
    return mould(whole, 0.0056, 940 / sculpt.LEVEL, [('#1c110d', '#150d14'), ('#ead9bf', '#cfc0cc'), ('#8a3a22', '#7a3040')], 'plain', red, dark, eps=0.0045, dear=lambda P: np.clip(1.0 - np.minimum(np.abs(eyes.d(P)), np.abs(mouth.d(P))) / 0.014, 0.30 * (P[:, 2] > 0.02), 0.85))


MASK = lambda kind: once(kind, lambda: mask(kind))                      # noqa: E731


def dolphin():
    """A dolphin with its beak on the coping and its tail in the air, 0.8 high; it looks toward -z."""
    line = curve([(0, 0.105, -0.300), (0, 0.215, -0.190), (0, 0.300, -0.010), (0, 0.330, 0.170), (0, 0.410, 0.300), (0, 0.545, 0.375), (0, 0.660, 0.390)], 5)
    body = path(line, np.interp(np.linspace(0, 1, len(line)), [0, 0.12, 0.30, 0.45, 0.62, 0.82, 1.0], [0.084, 0.124, 0.160, 0.156, 0.122, 0.080, 0.050]).tolist(), ((1, 0, 0), 0.82))
    beak = blend(0.02, path([(0, 0.090, -0.330), (0, 0.050, -0.420), (0, 0.030, -0.475)], [0.050, 0.030, 0.018]), path([(0, 0.052, -0.310), (0, 0.016, -0.400), (0, 0.006, -0.440)], [0.040, 0.021, 0.013]))
    f = blend(0.035, body, beak, ell((0, 0.215, -0.250), (0.086, 0.076, 0.088)))
    fins = [path([(0, 0.440, 0.040), (0, 0.560, 0.085), (0, 0.610, 0.165)], [0.052, 0.030, 0.006], ((1, 0, 0), 0.35))]
    fins += [path([(s * 0.090, 0.200, -0.080), (s * 0.190, 0.135, -0.010), (s * 0.225, 0.085, 0.070)], [0.044, 0.028, 0.006], ((s * 0.5, 1, 0), 0.40)) for s in (-1, 1)]
    fins += [path(curve([(0, 0.650, 0.390), (s * 0.110, 0.755, 0.420), (s * 0.255, 0.770, 0.350)], 4), [0.046, 0.060, 0.070, 0.070, 0.064, 0.054, 0.040, 0.022, 0.006], ((0, 0.80, -0.60), 0.30)) for s in (-1, 1)]
    f = blend(0.018, f, *fins)
    eye = both(ell((0.070, 0.225, -0.262), (0.014, 0.018, 0.022)))
    ring = both(ell((0.066, 0.226, -0.262), (0.016, 0.034, 0.038)))
    f = blend(0.004, carve(blend(0.008, f, ring), both(ell((0.078, 0.225, -0.262), (0.012, 0.024, 0.027))), 0.004), eye)
    f = carve(f, both(path(curve([(0.044, 0.108, -0.290), (0.040, 0.062, -0.360), (0.020, 0.030, -0.440)], 4), 0.0060)), 0.008)      # its smile
    f = blend(0.02, f, slab((-0.17, -0.02, -0.40), (0.17, 0.040, 0.02), 0.012), path([(0, 0.02, -0.12), (0, 0.18, -0.10)], [0.110, 0.080]))
    return mould(f, 0.0125, 2200, eps=0.011)


def muse():
    """A draped woman of marble on a low plinth, 1.32 high, one hand at her cheek and a mask hanging from the other."""
    folds = lambda P, n, deep: deep * np.sin(np.arctan2(P[:, 0], P[:, 2]) * n + 2.2 * np.sin(P[:, 1] * 3.1) + 1.3 * noise(P, 0.13, 3))      # noqa: E731
    skirt = path([(0, 0.70, 0), (0.012, 0.45, 0.012), (0.006, 0.10, 0.016)], [0.118, 0.148, 0.172], ((0, 0, 1), 0.80)).shifted(lambda P: folds(P, 11, 0.0125) * np.clip((0.74 - P[:, 1]) / 0.3, 0, 1))
    knee = path([(0.055, 0.62, 0.035), (0.070, 0.38, 0.095), (0.062, 0.12, 0.060)], [0.070, 0.066, 0.058])
    trunk = blend(0.05, ell((0, 0.80, 0), (0.106, 0.130, 0.080)), ell((0.004, 0.955, 0.004), (0.112, 0.090, 0.074)), both(ell((0.047, 0.930, 0.056), (0.037, 0.036, 0.034))), path([(-0.118, 1.030, -0.004), (0.118, 1.024, -0.004)], 0.041))
    trunk = trunk.shifted(lambda P: 0.0050 * np.sin(P[:, 0] * 95 + P[:, 1] * 60 + 2 * noise(P, 0.06, 6)))
    wrap = path(curve([(0.128, 0.985, 0.020), (0.020, 0.860, 0.108), (-0.122, 0.735, 0.055), (-0.060, 0.690, -0.085), (0.095, 0.735, -0.070), (0.135, 0.800, 0.030)], 6), 0.030).shifted(lambda P: 0.0070 * np.sin(P[:, 1] * 150 + P[:, 0] * 60))
    fall = path([(0.150, 0.800, 0.030), (0.172, 0.560, 0.036), (0.160, 0.300, 0.030)], [0.030, 0.038, 0.024], ((0, 0, 1), 0.7)).shifted(lambda P: 0.0080 * np.sin(P[:, 0] * 190))
    raised = blend(0.012, path([(-0.130, 1.020, 0.0), (-0.172, 0.875, 0.066)], [0.036, 0.029]), path([(-0.172, 0.875, 0.066), (-0.078, 1.030, 0.098)], [0.028, 0.019]), ell((-0.064, 1.060, 0.094), (0.018, 0.033, 0.017)))
    low = blend(0.012, path([(0.132, 1.015, 0.0), (0.178, 0.870, 0.020)], [0.036, 0.029]), path([(0.178, 0.870, 0.020), (0.192, 0.715, 0.085)], [0.027, 0.019]), ell((0.193, 0.685, 0.093), (0.018, 0.030, 0.021)))
    head = blend(0.018, path([(0, 1.040, 0.0), (0, 1.115, 0.010)], [0.040, 0.036]), ell((0, 1.195, 0.014), (0.063, 0.082, 0.070)), ell((0, 1.158, 0.034), (0.042, 0.044, 0.044)))
    head = blend(0.006, head, path([(0, 1.216, 0.080), (0, 1.184, 0.096)], [0.0065, 0.0105]), ell((0, 1.157, 0.078), (0.018, 0.009, 0.010)))
    head = carve(head, both(ell((0.025, 1.205, 0.086), (0.015, 0.0085, 0.012))), 0.008)
    hair = blend(0.012, ell((0, 1.225, -0.010), (0.072, 0.066, 0.074)), ell((0, 1.215, -0.094), (0.036, 0.034, 0.034)), path(curve([(-0.066, 1.185, 0.030), (-0.040, 1.250, 0.062), (0, 1.266, 0.070), (0.040, 1.250, 0.062), (0.066, 1.185, 0.030)], 5), 0.017)).shifted(lambda P: 0.0038 * np.sin(np.arctan2(P[:, 0], P[:, 1] - 1.19) * 22))
    held = ell((0.198, 0.590, 0.110), (0.048, 0.064, 0.026))
    held = carve(held, blend(0.0, ell((0.198, 0.560, 0.136), (0.018, 0.014, 0.020)), ell((0.180, 0.606, 0.136), (0.011, 0.008, 0.02)), ell((0.216, 0.606, 0.136), (0.011, 0.008, 0.02))), 0.004)
    feet = both(ell((0.062, 0.062, 0.145), (0.030, 0.022, 0.050)))
    f = blend(0.012, blend(0.035, skirt, knee, trunk), wrap, fall, raised, low, blend(0.006, head, hair), held, feet, slab((-0.19, 0.0, -0.15), (0.19, 0.052, 0.17), 0.006))
    return mould(f, 0.0105, 2500, eps=0.008, dear=lambda P: np.clip((P[:, 1] - 1.05) / 0.08, 0, 1) * 0.85)


def footlight():
    """A bronze lamp with a scalloped shield behind it, which keeps its light on the stage: (bronze, flame)."""
    shield = [[(0.115 * math.sin(a) * k, 0.035 + 0.135 * math.cos(a) * k + 0.035 * k, 0.075 - 0.030 * k * k + 0.006 * math.cos(a * 9) * k) for a in np.linspace(-1.45, 1.45, 15)] for k in (0.0, 0.55, 1.0)]
    leaf = loft([[(x, y, z) for x, y, z in ring] + [(x, y, z + 0.012) for x, y, z in ring[::-1]] for ring in shield[1:]])
    bowl = lathe([(0, 0), (0.055, 0), (0.030, 0.022), (0.075, 0.048), (0.085, 0.062), (0.060, 0.056), (0, 0.050)], 12)
    return join(leaf, bowl), lathe([(0, 0.05), (0.022, 0.066), (0.030, 0.092), (0.020, 0.130), (0.006, 0.172), (0, 0.186)], 8)


def front():
    """Along the stage: four masks and three little altars in its niches, a row of lamps at its lip after hours."""
    m = tkit.Model('odeon-front')
    at = lambda k, y: shift(1.33 * (k - 3), y, FRONT - 0.30)             # noqa: E731
    m.add('stone-marble', scatter(MASK('comic'), [at(0, 0.555) @ np.diag([1.42, 1.42, 1.5, 1]), at(4, 0.555) @ np.diag([1.42, 1.42, 1.5, 1])]))
    m.add('stone-marble', scatter(MASK('tragic'), [at(2, 0.540) @ np.diag([1.42, 1.42, 1.5, 1]), at(6, 0.540) @ np.diag([1.42, 1.42, 1.5, 1])]))
    altar = join(lathe([(0, 0), (0.17, 0), (0.17, 0.03), (0.13, 0.06), (0.115, 0.10), (0.105, 0.34), (0.125, 0.38), (0.16, 0.40), (0.16, 0.44), (0.11, 0.46), (0, 0.44)], 14))
    swag = [tube([(0.112 * math.sin(a + d), 0.29 - 0.045 * math.cos(d * 2.4), 0.112 * math.cos(a + d)) for d in np.linspace(-0.62, 0.62, 5)], [0.010, 0.018, 0.022, 0.018, 0.010], 5) for a in (0, TAU / 4, -TAU / 4)]
    m.add('stone-marble', scatter(geo(join(altar, *swag)), [at(k, 0.16) @ shift(0, 0, 0.12) for k in (1, 3, 5)]))
    m.add('stone-bronze', scatter(geo(lathe([(0, 0.44), (0.06, 0.44), (0.12, 0.49), (0.13, 0.52), (0.10, 0.51), (0, 0.47)], 12)), [at(k, 0.16) @ shift(0, 0, 0.12) for k in (1, 3, 5)]))
    m.add('lit-blaze', scatter(props.flames(0.08, 0.24, 4, 'altar'), [at(k, 0.64) @ shift(0, 0, 0.12) for k in (1, 3, 5)]))
    for k in (1, 3, 5):
        x, y, z = (at(k, 0.80) @ np.array([0, 0, 0.42, 1.0]))[:3]
        m.light((x, y, z), 'lit-window', 60.0, 0.1, 'night')
        m.light((x, y, z), 'lit-window', 330.0, 0.1, 'day')
    m.light((-1.4, SH + 1.7, FRONT - 0.15), 'lit-lamp', 300.0, 0.1, 'night')      # the player's own: what the row of lamps throws up at whoever stands there
    lamp, flame = footlight()
    spots = [place(-5.9 + 11.8 * k / 8, SH + 0.03, FRONT - 0.20, 180) for k in range(9)]
    m.add('stone-bronze', scatter(geo(lamp), [s @ place(0, 0, 0, 180) for s in spots]))
    m.add('lit-violet', scatter(geo(flame), spots), 'night')
    return m


def costume():
    """A robe on its peg, gathered at the shoulders and spreading to its hem: 1.3 from its top at 0."""
    def grow():
        rings = []
        for y, wide, deep in ((0.0, 0.10, 0.02), (-0.06, 0.24, 0.05), (-0.55, 0.20, 0.06), (-1.30, 0.27, 0.09)):
            rings.append([(wide * math.sin(a) * (1 + 0.05 * math.cos(9 * a)), y, deep * math.cos(a) + 0.030 * math.sin(8 * a) * min(1.0, -2.5 * y)) for a in [TAU * k / 20 for k in range(20)]])
        return geo(loft(rings))
    return once('costume', grow)


def frons():
    """In the painted wall: a muse in each upper niche, the side doors' leaves half open, the middle one's curtain drawn back, and a lamp in the passage."""
    m = tkit.Model('odeon-frons')
    m.add('stone-marble', scatter(once('muse', muse), [place(x, E1 + 0.86, WALL - 0.24, yaw) for x, yaw in ((-4.0, 16), (0.0, -6), (4.0, -28))]))
    bosses = []
    for x in (-4.0, 4.0):
        for side in (-1, 1):
            leaf = [block(0, 0.73, 0.02, 2.47, -0.025, 0.025, bevel=0)]
            for y0, y1 in ((0.14, 0.78), (0.90, 1.54), (1.66, 2.34)):    # panels in frames, a boss at each corner
                leaf.append(block(0.10, 0.63, y0, y1, 0.02, 0.045, bevel=0.018))
            lf = join(*leaf)
            pull = join(tube([(0.62 + 0.045 * math.cos(a), 1.22 + 0.045 * math.sin(a), 0.055) for a in [TAU * k / 10 for k in range(11)]], 0.008, 5, caps=False))
            for part, mat in ((lf, 'stone-timber'), (pull, 'stone-bronze')):
                if side > 0:
                    tkit.mirror(part, 'x')
                turn(part, 'y', side * (64 if side * x > 0 else 74))
                m.add(mat, move(part, x + side * 0.75, SH, WALL - 0.30))
            hung = shift(x + side * 0.75, SH, WALL - 0.30) @ tkit.rot('y', side * (64 if side * x > 0 else 74)) @ np.diag([-side, 1.0, 1.0, 1.0])
            bosses += [hung @ shift(px, py, 0.026) for px in (0.05, 0.68) for py in (0.08, 0.84, 1.60, 2.40)]
    m.add('stone-bronze', scatter(geo(turn(lathe([(0, 0), (0.022, 0), (0.014, 0.014), (0, 0.018)], 7), 'x', 90)), bosses))
    for side in (-1, 1):                                                 # the curtain: gathered at each jamb by a cord
        rows = []
        for j, (y, wide, out) in enumerate(((SH + 2.62, 0.98, 0.0), (SH + 1.95, 0.80, 0.02), (SH + 1.30, 0.36, 0.05), (SH + 1.12, 0.30, 0.05), (SH + 0.70, 0.40, 0.05), (SH + 0.05, 0.46, 0.03))):
            line = [(side * (0.97 - wide * i / 12), y, WALL - 0.34 + out + (0.035 + 0.012 * (j == 0)) * math.sin(i * math.pi / 2)) for i in range(13)]
            rows.append(line + [(px, py, pz - 0.016) for px, py, pz in line[::-1]])
        m.add('stone-cloth-violet', loft(rows))
        m.add('stone-gold', tube([(side * 0.99, SH + 1.22, WALL - 0.33), (side * 0.80, SH + 1.17, WALL - 0.245), (side * 0.63, SH + 1.21, WALL - 0.33)], 0.018, 6))
    m.add('stone-gold', tube([(-0.98, SH + 2.66, WALL - 0.33), (0.98, SH + 2.66, WALL - 0.33)], 0.022, 6))
    # the painted scene hung in the passage: a round temple in a garden, in flat colours
    P = shift(0, SH, -8.86)
    flat = lambda mat, z, *shapes: m.add(mat, geo(join(*[prism(s, z, z + 0.008, 'z') for s in shapes])).xf(P))      # noqa: E731
    box_ = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]      # noqa: E731
    tall = lambda x, y, h, w: [(x, y), (x + w * 0.7, y + 0.10 * h), (x + w, y + 0.34 * h), (x + w * 0.55, y + 0.74 * h), (x, y + h), (x - w * 0.55, y + 0.74 * h), (x - w, y + 0.34 * h), (x - w * 0.7, y + 0.10 * h)]      # noqa: E731
    m.add('stone-cloth-teal', geo(block(-0.95, 0.95, 0.10, 2.70, -0.01, 0.0, bevel=0)).xf(P))
    flat('stone-cloth-cream', 0.0, [(-0.95, 1.10), (0.95, 1.10), (0.95, 1.52), (0.40, 1.62), (-0.30, 1.50), (-0.95, 1.66)])      # the light low in the sky
    flat('stone-cloth-blue', 0.008, [(-0.95, 0.9), (0.95, 0.9), (0.95, 1.30), (0.72, 1.44), (0.50, 1.26), (0.2, 1.36), (-0.2, 1.22), (-0.55, 1.46), (-0.80, 1.30), (-0.95, 1.38)])
    flat('stone-cloth-green', 0.016, [(-0.95, 0.10), (0.95, 0.10), (0.95, 0.98), (0.55, 1.04), (0.1, 0.94), (-0.4, 1.06), (-0.95, 0.96)])
    flat('stone-cloth-ochre', 0.024, [(-0.34, 0.10), (0.30, 0.10), (0.12, 0.44), (0.20, 0.64), (-0.14, 0.64), (-0.06, 0.42)])      # a path to its steps
    flat('stone-leaf-box', 0.024, tall(-0.72, 0.62, 1.30, 0.105), tall(-0.52, 0.72, 0.92, 0.080), tall(0.74, 0.60, 1.44, 0.115), tall(0.55, 0.74, 0.86, 0.075))
    flat('stone-cloth-cream', 0.032, box_(-0.44, 0.44, 0.62, 0.68), box_(-0.39, 0.39, 0.69, 0.75), *[box_(d - 0.026, d + 0.026, 0.76, 1.36) for d in (-0.33, -0.20, 0.20, 0.33)], box_(-0.38, 0.38, 1.37, 1.41), box_(-0.41, 0.41, 1.42, 1.50))
    flat('stone-cloth-brown', 0.026, box_(-0.31, 0.31, 0.75, 1.38))
    flat('stone-cloth-red', 0.034, [(-0.12, 0.76), (0.12, 0.76), (0.12, 1.20), (0.06, 1.28), (-0.06, 1.28), (-0.12, 1.20)], [(-0.43, 1.51), (0.43, 1.51), (0.34, 1.66), (0.20, 1.77), (0, 1.82), (-0.20, 1.77), (-0.34, 1.66)])
    flat('stone-gold', 0.036, [(-0.03, 1.82), (0.03, 1.82), (0.045, 1.88), (0, 1.96), (-0.045, 1.88)])
    m.add('stone-gold', geo(join(block(-1.0, 1.0, 2.68, 2.74, -0.02, 0.04, bevel=0.01), block(-1.0, 1.0, 0.04, 0.10, -0.02, 0.04, bevel=0.01))).xf(P))
    for x in (-3.55, 0.0, 3.55):                                         # a lamp on a chain in each length of the passage
        G = shift(x, SH + 2.35, -8.42)
        m.add('stone-bronze', geo(join(lathe([(0, 0), (0.05, 0), (0.12, 0.05), (0.13, 0.08), (0.08, 0.06), (0, 0.06)], 12), tube([(0, 0.06, 0), (0, 0.80, 0)], 0.008, 4))).xf(G))
        m.add('lit-fire', geo(cone(0.022, 0.09, (0.09, 0.07, 0.0), 6)).xf(G))
        for layer in ('day', 'night'):
            m.light((x, SH + 1.95, -8.40), 'lit-window', 60.0, 0.1, layer)
    for k, (x, mat) in enumerate(((-4.55, 'stone-cloth-ochre'), (-4.15, 'stone-cloth-red'), (3.42, 'stone-cloth-blue'), (4.62, 'stone-cloth-cream'))):      # costumes on pegs
        m.add(mat, scatter(costume(), [shift(x, SH + 1.88, -8.80 + d) @ np.diag([0.8, 0.84 + 0.08 * (k % 2), 1.0, 1.0]) for d in (0.0, 0.05)]))
    m.add('stone-fur-white', scatter(MASK('comic'), [shift(x, SH + 1.72, -8.88) @ np.diag([0.8, 0.8, 0.8, 1]) for x in (-3.72, 4.10)]))      # two at least to a list: it is then the one mask, laid
    # swags of box between the columns by day, a string of lamps after hours
    for a, b in ((-5.28, -2.74), (-1.16, 1.16), (2.74, 5.28)):
        pts = [(a + (b - a) * t, E1 + 0.42 - 0.52 * 4 * t * (1 - t), WALL + 0.80 - 0.10 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 13)]
        m.add('stone-leaf-box', tube(pts[::2], [0.03 + 0.045 * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)], 5), 'day')
        import flora
        r = tkit.rng(('swag', a))
        m.add('stone-sprig-box', scatter(flora.card(), [flora.outward((p[0] + r.gauss(0, 0.05), p[1] + r.gauss(0, 0.04), p[2] + 0.03), (r.gauss(0, 0.6), r.gauss(0, 0.5), 1.0), 0.27 + 0.08 * r.random(), r.random() * TAU) for p in pts]), 'day')
        for p in (pts[0], pts[-1]):
            m.add('stone-cloth-violet', join(ball(0.06, (p[0], p[1], p[2] + 0.02), 1, (1.3, 0.9, 0.7)), prism([(p[0] - 0.03, p[1]), (p[0] + 0.03, p[1]), (p[0] + 0.07, p[1] - 0.42), (p[0] - 0.05, p[1] - 0.42)], p[2] + 0.0, p[2] + 0.02, 'z')), 'day')
        import detail
        detail.lamp_string(m, pts[0], pts[-1], 0.44, 9)
    return m


def cavea():
    """On the seats' walls: a dolphin at each end, cushions left on the rows, and masts over the top row that carry pennants by day, lamps after hours."""
    import detail
    m = tkit.Model('odeon-cavea')
    d = once('dolphin', dolphin)
    m.add('stone-marble', scatter(d, [place(0, 0, 0, s * 91) @ shift(0, 0.985, 4.28) for s in (-1, 1)]))
    top, rb = 0.42 * 5 + 1.38, 4.2 + 0.95 * 5 + 0.36
    tips = []
    for k in range(7):
        a = (-78 + 26 * k) * tkit.RAD
        x, z = rb * math.sin(a), rb * math.cos(a)
        m.add('stone-timber', tube([(x, top - 0.05, z), (x, top + 2.55, z)], [0.052, 0.036], 7))
        m.add('stone-bronze', join(move(lathe([(0, 0), (0.10, 0), (0.10, 0.09), (0.065, 0.12), (0, 0.12)], 10), x, top - 0.01, z), ball(0.062, (x, top + 2.60, z), 1)))
        tips.append((x, top + 2.45, z))
        cloth = ('stone-cloth-violet', 'stone-cloth-cream')[k % 2]
        c, s = math.cos(a), -math.sin(a)                                 # along the wall
        rows = []
        for j in range(7):
            u = j / 6
            h = 0.52 * (1 - 0.86 * u)
            off = 0.07 * math.sin(u * 5.2 + k)
            p = (x + c * 0.95 * u + math.sin(a) * off, top + 2.22 - 0.12 * u * u, z + s * 0.95 * u + math.cos(a) * off)
            rows.append([(p[0], p[1] - h / 2, p[2]), (p[0], p[1] + h / 2, p[2]), (p[0] + 0.012 * math.sin(a), p[1] + h / 2, p[2] + 0.012 * math.cos(a)), (p[0] + 0.012 * math.sin(a), p[1] - h / 2, p[2] + 0.012 * math.cos(a))])
        m.add(cloth, loft(rows), 'day')
    for p, q in zip(tips, tips[1:]):
        m.add('stone-rope', tube([tuple(np.array(p) * (1 - t) + np.array(q) * t - np.array([0, 0.45 * 4 * t * (1 - t), 0])) for t in np.linspace(0, 1, 9)], 0.010, 3), 'day')
        detail.lamp_string(m, p, q, 0.45, 9)
    r = tkit.rng('cushions')
    pad = mould(blend(0.02, slab((-0.21, 0.0, -0.19), (0.21, 0.085, 0.19), 0.040), ell((0, 0.055, 0), (0.17, 0.052, 0.15))), 0.011, 260, eps=0.012)
    for k, mat in enumerate(('stone-cloth-red', 'stone-cloth-ochre', 'stone-cloth-blue', 'stone-cloth-violet', 'stone-cloth-green')):
        at = []
        for _ in range(4):
            tier, a = int(r.random() * 5), r.choice((-1, 1)) * (8 + 74 * r.random())
            if abs(abs(a) - 45) < 7:
                a += 12
            if min(abs(a + 20), abs(a + 65)) < 11 and tier < 3:          # somebody sits there
                tier += 2
            rr = 4.2 + 0.95 * tier + 0.48
            at.append(place(rr * math.sin(a * tkit.RAD), 0.42 * (tier + 1), rr * math.cos(a * tkit.RAD), a + 14 * (r.random() - 0.5)))
        m.add(mat, scatter(pad, at))
    for s in (-1, 1):                                                    # a lamp post each side of the stage, as the storyboard has them
        x, z = s * 6.95, -4.15
        m.add('stone-travertine', block(x - 0.24, x + 0.24, -0.1, 0.42, z - 0.24, z + 0.24, bevel=0.04))
        m.add('stone-timber', tube([(x, 0.40, z), (x, 4.55, z)], [0.07, 0.055], 8))
        m.add('stone-iron', join(tube([(x, 4.35, z), (x - s * 0.25, 4.62, z), (x - s * 0.52, 4.58, z), (x - s * 0.55, 4.45, z)], 0.017, 6), ball(0.07, (x, 4.60, z), 1), *[move(lathe([(0.062, 0), (0.078, 0), (0.078, 0.05), (0.062, 0.05)], 10), x, y, z) for y in (4.2,)]))
    lanterns(m, [shift(s * 6.40, 4.46, -4.15) @ np.diag([1.25, 1.25, 1.25, 1.0]) for s in (-1, 1)], 150.0)
    return m


def behind():
    """Against the back wall: the hood and lamp over the players' door, and the store: a tiled lean-to on posts, its racks full, a chest, a
    cart wheel, a ladder. The store runs from x 1.0 to 6.3 and 1.9 out from the wall."""
    m = tkit.Model('odeon-behind')
    B = place(0, 0, BACK, 180)
    u = 2.6                                                              # the door's middle, from the back
    m.add('stone-timber', geo(join(*[block(u + s * 0.92 - 0.06, u + s * 0.92 + 0.06, 2.42, 2.54, 0, 0.95, bevel=0.01) for s in (-1, 1)], *[tube([(u + s * 0.92, 1.85, 0.03), (u + s * 0.92, 2.42, 0.78)], 0.042, 6) for s in (-1, 1)], block(u - 1.08, u + 1.08, 2.54, 2.60, 0.0, 1.02, bevel=0))).xf(B))
    sub = tkit.Model('hood')
    parts.roof_tile(sub, u - 1.05, u + 1.05, 0.0, 1.0, 2.58, pitch=20, style='gable_x', over=0.10, layer='shell', seed='hood', antefix=False)
    m.take(sub, B)
    parts.bracket_lantern(m, B, u + 1.42, 2.62, 'night', out=0.62, watts=130.0)
    m.add('stone-travertine', geo(block(u - 1.0, u + 1.0, -0.1, 0.03, 0.1, 1.2, bevel=0.03)).xf(B))
    # the store: w out from the wall, v from its left as one faces it
    S = B @ shift(-6.3, 0, 0)
    W, D, H0, H1 = 5.3, 1.9, 2.35, 3.05
    posts = [0.10, 1.85, 3.60, 5.20]
    m.add('stone-timber', geo(join(*[block(v - 0.07, v + 0.07, 0.10, H0, D - 0.16, D - 0.02, bevel=0.012) for v in posts], block(-0.08, W + 0.08, H0 - 0.02, H0 + 0.14, D - 0.17, D - 0.01, bevel=0.012), block(-0.08, W + 0.08, H1 - 0.02, H1 + 0.12, 0.13, 0.25, bevel=0.01),
                                   *[tube([(v + s * 0.05, H0 - 0.45, D - 0.09), (v + s * 0.45, H0, D - 0.09)], 0.035, 5) for v in posts for s in (-1, 1) if 0 < v + s * 0.45 < W])).xf(S))
    m.add('stone-travertine', scatter(geo(block(-0.14, 0.14, -0.1, 0.12, -0.14, 0.14, bevel=0.025)), [S @ shift(v, 0, D - 0.09) for v in posts]))
    m.add('stone-paving-inset', geo(block(-0.05, W + 0.05, -0.1, 0.02, 0.1, D + 0.05, bevel=0)).xf(S))
    m.add('stone-timber-dark', geo(prism([(0.12, H1 + 0.10), (D + 0.25, H0 + 0.05), (D + 0.25, H0 + 0.10), (0.12, H1 + 0.16)], -0.15, W + 0.15, 'x')).xf(S))
    pitch = math.atan2(H1 - H0 + 0.05, D + 0.13)
    tile = geo(prism([(-0.19, 0.0), (0.19, 0.0), (0.19, 0.03), (0.16, 0.03), (0.15, 0.012), (-0.15, 0.012), (-0.16, 0.03), (-0.19, 0.03)], 0, 0.50, 'z'))
    cover = geo(tube([(0, 0.035, 0), (0, 0.028, 0.50)], [0.066, 0.080], 6))
    slope = lambda v, k: S @ shift(v, H1 + 0.165, 0.12) @ tkit.rot('x', math.degrees(pitch)) @ shift(0, 0, 0.44 * k)      # noqa: E731
    cols = 14
    m.add('stone-clay', scatter(tile, [slope(-0.12 + (W + 0.24) * (i + 0.5) / cols, k) for i in range(cols) for k in range(5)]))
    m.add('stone-clay', scatter(cover, [slope(-0.12 + (W + 0.24) * i / cols, k) for i in range(cols + 1) for k in range(5)]))
    # racks: uprights, four shelves, and what is on them
    a, b, deep = 0.12, 3.55, 0.52
    shelves = (0.42, 1.00, 1.58, 2.16)
    m.add('stone-timber', geo(join(*[block(v - 0.03, v + 0.03, 0.02, 2.55, 0.20, 0.20 + deep, bevel=0) for v in (a, 1.25, 2.40, b)], *[block(a, b, y - 0.035, y, 0.20, 0.20 + deep, bevel=0) for y in shelves])).xf(S))
    m.add('stone-room', geo(block(0.0, W, 0.02, H1, 0.13, 0.17, bevel=0)).xf(S))
    for kind, mat, at in (('comic', 'stone-fur-white', ((0.42, 1), (1.80, 2))), ('tragic', 'stone-cloth-ochre', ((0.82, 1), (2.66, 2))), ('comic', 'stone-clay', ((1.62, 1), (0.60, 2))), ('tragic', 'stone-cloth-cream', ((2.02, 1), (1.02, 2), (3.14, 2)))):
        m.add(mat, scatter(MASK(kind), [S @ place(v, shelves[row] + 0.235, 0.46, 22 * math.sin(7 * v), 0.94) @ tkit.rot('x', -8) for v, row in at]))
    fold_ = geo(block(-0.17, 0.17, 0, 0.07, -0.20, 0.20, bevel=0.02))
    for k, (v, mat) in enumerate(((0.42, 'stone-cloth-red'), (0.80, 'stone-cloth-violet'), (1.62, 'stone-cloth-blue'), (2.05, 'stone-cloth-cream'), (2.72, 'stone-cloth-ochre'), (3.16, 'stone-cloth-green'))):
        m.add(mat, scatter(fold_, [S @ place(v, shelves[0] + 0.075 * j, 0.46, 3 * (-1) ** j) for j in range(2 + k % 2)]))      # folded stuffs on the lowest shelf
    basket = geo(props.basket_shape(0.21, 0.24))
    m.add('stone-rope', scatter(basket, [S @ shift(v, y, 0.46) for v, y in ((2.72, shelves[1]), (3.18, shelves[1]), (0.42, 0.02), (1.72, 0.02), (2.12, 0.02), (1.02, shelves[3]))]))
    m.add('stone-clay', scatter(geo(props.amphora_shape(0.50)), [S @ shift(v, shelves[3], 0.46) for v in (1.70, 2.02, 2.95)]))
    rolls = geo(turn(tkit.cylinder(0.045, 0.62, (0, 0, 0), 8), 'x', 90))
    m.add('stone-cloth-cream', scatter(rolls, [S @ shift(0.24 + 0.1 * k, shelves[3] + 0.05 + 0.085 * (k % 2), 0.46) for k in range(6)]))
    # beside them: a rail of costumes, a chest standing open
    m.add('stone-timber', geo(tube([(3.68, 2.02, 0.62), (5.15, 2.02, 0.62)], 0.022, 6)).xf(S))
    for k, mat in enumerate(('stone-cloth-violet', 'stone-cloth-cream', 'stone-cloth-red', 'stone-cloth-teal', 'stone-cloth-ochre')):
        m.add(mat, scatter(costume(), [S @ place(3.82 + 0.235 * k + d, 1.98, 0.63, 86 + 5 * k + 40 * d) @ np.diag([1.0, 0.86 + 0.09 * (k % 3), 1.0, 1.0]) for d in (0.0, 0.10)]))
    chest = join(tkit.carve(block(-0.46, 0.46, 0.0, 0.46, -0.27, 0.27, bevel=0.012), block(-0.42, 0.42, 0.06, 0.6, -0.23, 0.23, bevel=0)), move(turn(block(-0.46, 0.46, 0.0, 0.05, 0.0, 0.52, bevel=0.01), 'x', -106), 0, 0.46, -0.27))
    C_ = S @ place(4.35, 0.02, 1.25, 0)
    m.add('stone-timber', geo(chest).xf(C_))
    m.add('stone-bronze', geo(join(*[block(x - 0.025, x + 0.025, -0.0, 0.468, 0.268, 0.285, bevel=0) for x in (-0.34, 0.34)], block(-0.05, 0.05, 0.28, 0.44, 0.268, 0.292, bevel=0.006))).xf(C_))
    m.add('stone-cloth-red', geo(move(sag(0.40, 0.21, 7), 0, 0.40, 0)).xf(C_))
    m.add('stone-gold', scatter(MASK('comic'), [C_ @ place(0.14, 0.52, 0.06, 20, 0.8) @ tkit.rot('x', -62), S @ place(2.42, shelves[2] + 0.235, 0.50, -8, 0.9)]))
    ladder = join(*[tube([(s * 0.21, 0, 0), (s * 0.17, 3.0, 0)], 0.028, 6) for s in (-1, 1)], *[tube([(-0.2, 0.28 + 0.31 * k, 0), (0.2, 0.28 + 0.31 * k, 0)], 0.016, 5) for k in range(9)])
    m.add('stone-timber', geo(turn(ladder, 'x', -11)).xf(B @ shift(5.55, 0.0, 0.78)))
    parts.bracket_lantern(m, S @ shift(0, 0, D - 0.02), 2.72, 2.30, 'night', out=0.38, watts=130.0)
    for layer in ('day', 'night'):                                       # a lamp on the rack
        m.light((S @ np.array([2.3, 1.75, 1.35, 1.0]))[:3], 'lit-window', 60.0, 0.1, layer)
    return m


def sag(w, d, n):
    """A heap of cloth: a rumpled lid."""
    import bmesh
    bm = bmesh.new()
    g = [[bm.verts.new((-w + 2 * w * i / n, 0.045 * math.sin(2.1 * i + 1.7 * k) + 0.05 * math.sin(math.pi * i / n) * math.sin(math.pi * k / 4), -d + 2 * d * k / 4)) for k in range(5)] for i in range(n + 1)]
    for i in range(n):
        for k in range(4):
            bm.faces.new((g[i][k], g[i][k + 1], g[i + 1][k + 1], g[i + 1][k]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.03)
    return bm


def all_():
    G = place(46.5, 0, 14.0, 90)
    return [(front(), G, None, 'odeon-front'), (frons(), G, None, 'odeon-frons'), (cavea(), G, None, 'odeon-cavea'), (behind(), G, None, 'odeon-behind')]
