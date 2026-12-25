# Two records of one hour on one base: a sundial cut in a block of marble, and a water clock whose float lifts a figure along a column marked with the
# twelve hours. The owner's post beside them is of jobs that run by the hour and write it down twice: so two tablets lean here, each with the same strokes.
# It looks toward +z.
import math

import numpy as np

import flora
import sculpt
import tkit
from polish import market, square, trades
from polish.east import kit, water
from tkit import TAU, block, geo, join, lathe, loft, move, place, prism, rot, scatter, shift, tube, turn

lay, size, made = square.lay, square.size, square.made
UP = 0.34                                                               # the top of the round steps


def kerb_piece():
    """A stone of the round's kerb, 0.62 along x, its top at 0."""
    return loft([[(x, -0.16, -0.095), (x, h - 0.022, -0.095), (x, h - 0.004, -0.076), (x, h, 0.0), (x, h - 0.005, 0.078), (x, h - 0.030, 0.095), (x, -0.16, 0.095)] for x, h in ((-0.300, -0.012), (-0.288, 0.0), (-0.09, -0.007), (0.12, -0.002), (0.286, -0.004), (0.300, -0.018))])


def moulded(w, d, h, foot=0.10, head=0.10):
    """A pedestal w by d and h high: a plinth, a moulding, a die, a moulding under its cap."""
    prof = [(-0.05, 0.0), (0.075, 0.0), (0.075, foot * 0.55), (0.062, foot * 0.62), (0.055, foot * 0.8), (0.030, foot * 0.92), (0.012, foot), (0.0, foot + 0.02),
            (0.0, h - head - 0.02), (0.012, h - head), (0.020, h - head * 0.86), (0.046, h - head * 0.62), (0.062, h - head * 0.5), (0.070, h - head * 0.42), (0.070, h - 0.012), (0.058, h), (-0.05, h)]
    return join(tkit.ring_moulding(prof, -w / 2, w / 2, -d / 2, d / 2), block(-w / 2 - 0.03, w / 2 + 0.03, h - 0.03, h, -d / 2 - 0.03, d / 2 + 0.03, bevel=0))


BOWL = np.array([0, 0.48, 0.27])
R = 0.285


def on_bowl(a, t, r=R):
    """A spot in the dial's bowl: a round from sunrise's side to sunset's, t out from its deepest line of sight."""
    return BOWL + r * np.array([math.cos(a) * math.sin(t), -math.sin(a) * math.sin(t) * 0.97, -math.cos(t)])


def dial(m, X):
    """The sundial: a block of marble on two lion's feet, a hollow like a quarter of a ball in its face, cut with eleven hour lines and the sun's three ways, a bronze pin."""
    m.add('stone-travertine', geo(moulded(0.50, 0.40, 0.66)).xf(X))
    m.add('stone-travertine', geo(square.frame(0.34, 0.36, 0.014)).xf(X @ shift(0, 0.335, 0.2)))
    m.add('stone-marble', made('laurel', square.laurel).xf(X @ shift(0, 0.335, 0.198) @ size(1.08)))
    paws = [X @ shift(s * 0.235, 0.66, 0.085) @ rot('y', 4 * s) @ size(1.18, 1.05, 1.25) for s in (-1, 1)]
    lay(m, 'stone-marble', made('paw', square.paw), paws)
    D = X @ shift(0, 0.775, 0)
    m.add('stone-marble', geo(block(-0.30, 0.30, 0.655, 0.785, -0.20, 0.03, bevel=0.012)).xf(X))
    body = prism([(-0.21, 0.0), (0.150, 0.0), (0.163, 0.020), (0.286, 0.462), (0.280, 0.48), (-0.21, 0.48)], -0.345, 0.345, 'x', 0.006)
    hollow = move(lathe([(R * math.sin(a), -R * math.cos(a)) for a in np.linspace(0, math.pi, 15)], 32), *BOWL)
    lay(m, 'stone-marble', kit.fine(made('dial-block', lambda: geo(tkit.carve(body, hollow))), 9.0), [D])
    lines = []
    for k in range(1, 12):
        a = math.pi * k / 12
        lines.append(tube([tuple(on_bowl(a, t, R - 0.0005)) for t in np.linspace(0.40, 1.30, 5)], 0.0046 if k % 3 else 0.0066, 3, caps=False))
    for t in (0.52, 0.86, 1.20):
        lines.append(tube([tuple(on_bowl(a, t, R - 0.0005)) for a in np.linspace(0.14, math.pi - 0.14, 13)], 0.0040, 3, caps=False))
    m.add('stone-bronze', geo(join(*lines)).xf(D))
    lay(m, 'stone-bronze', made('rivet', lathe, [(1, 0), (0.8, 0.5), (0, 0.8)], 8), [D @ shift(*on_bowl(math.pi * k / 12, 1.36, R - 0.001)) @ flora.outward((0, 0, 0), tuple(BOWL - on_bowl(math.pi * k / 12, 1.36)), 1.0, 0.3) @ size(0.010 if k % 3 else 0.016) for k in range(1, 12)])
    m.add('stone-bronze', geo(join(tube([(0, 0.478, -0.10), (0, 0.492, 0.04), (0, 0.488, 0.16), (0, 0.480, 0.268)], [0.017, 0.013, 0.010, 0.004], 10), move(lathe([(0, 0), (0.034, 0), (0.030, 0.010), (0.016, 0.016), (0, 0.018)], 14), 0, 0.478, -0.10))).xf(D))
    water.runs(m, 'stone-tufa', [(D @ shift(x, 0.17, 0.200) @ rot('x', 15.5), 0.10, 0.15) for x in (-0.21, 0.02, 0.17)], 1)
    square.wreath(m, D @ shift(-0.20, 0.484, -0.10) @ rot('y', 30), 0.105, 5, 'stone-petal-gold')
    lay(m, 'stone-gold', made('coin', square.coin), [D @ shift(x, 0.482, z) @ rot('y', 40 * k) @ size(0.014, 0.016, 0.014) for k, (x, z) in enumerate(((0.20, -0.12), (0.225, -0.10), (0.21, -0.155)))])


def glass():
    """The clock's glass, 1 m high: a tall cylinder a little waisted, a rolled lip, a foot."""
    return lathe([(0, 0.0), (0.150, 0.0), (0.176, 0.012), (0.182, 0.040), (0.176, 0.080), (0.172, 0.50), (0.176, 0.90), (0.186, 0.955), (0.196, 0.975), (0.194, 0.995), (0.176, 1.0), (0, 0.992)], 32)


def gear(n):
    """A toothed wheel 1 m in radius over its teeth, five spokes, lying on z = 0."""
    out = []
    for k in range(n):
        a = TAU * k / n
        for da, q in ((-0.26, 0.88), (-0.16, 1.0), (0.16, 1.0), (0.26, 0.88)):
            out.append((q * math.sin(a + da * TAU / n), q * math.cos(a + da * TAU / n)))
    inner = [(0.72 * math.sin(TAU * k / (4 * n)), 0.72 * math.cos(TAU * k / (4 * n))) for k in range(4 * n)]
    rim = loft([[(x, y, z) for x, y in ring] for ring, z in ((inner, 0.0), (out, 0.0), (out, 0.16), (inner, 0.16))], loop=True)
    spokes = [geo(prism([(-0.075, 0.10), (0.075, 0.10), (0.050, 0.76), (-0.050, 0.76)], 0.03, 0.13, 'z')).xf(rot('z', 72 * k)) for k in range(5)]
    hub = turn(lathe([(0, -0.10), (0.17, -0.08), (0.20, 0.0), (0.20, 0.16), (0.13, 0.24), (0.10, 0.32), (0, 0.33)], 14), 'x', 90)
    return tkit.merge([geo(rim), *spokes, geo(hub)])


def keeper():
    """The figure the float lifts: a boy in a cloak on a ball, holding a long pointer out along +x. Bronze, 0.27 m."""
    ell, path, blend = sculpt.ell, sculpt.path, sculpt.blend
    body = blend(0.012, ell((0, 0.150, 0), (0.026, 0.036, 0.019)), ell((0, 0.112, 0), (0.023, 0.024, 0.019)), path([(0.012, 0.105, 0), (0.016, 0.070, 0.006), (0.012, 0.036, -0.002)], [0.0150, 0.0115, 0.0075]), path([(-0.012, 0.105, 0), (-0.014, 0.072, 0.012), (-0.012, 0.040, 0.010)], [0.0150, 0.0115, 0.0075]),
                 path([(0, 0.18, 0), (0, 0.200, 0.002)], [0.0095, 0.009]))
    head = blend(0.004, ell((0.002, 0.218, 0.002), (0.0185, 0.0215, 0.020)), *[ell((0.017 * math.sin(a), 0.228 + 0.006 * math.sin(3 * a), 0.017 * math.cos(a) - 0.002), (0.0085, 0.0085, 0.0085)) for a in np.linspace(0.9, 5.4, 7)], ell((0.005, 0.214, 0.021), (0.0038, 0.005, 0.0045)))
    arm = blend(0.005, path([(0.022, 0.172, 0.0), (0.050, 0.164, 0.010), (0.078, 0.176, 0.012)], [0.0098, 0.0080, 0.0062]), ell((0.084, 0.178, 0.012), (0.0075, 0.007, 0.007)))
    other = path([(-0.022, 0.172, 0.0), (-0.040, 0.142, 0.004), (-0.028, 0.116, 0.014)], [0.0098, 0.0078, 0.0062])
    cloak = [path([(x, 0.182 - abs(x) * 0.3, -0.012), (x * 1.5, 0.120, -0.026), (x * 1.9 + 0.006, 0.050, -0.024 - 0.006 * (k % 2))], [0.0075, 0.0085, 0.0065]) for k, x in enumerate((-0.026, -0.013, 0.0, 0.013, 0.026))]
    ground = ell((0, 0.018, 0.002), (0.020, 0.019, 0.020))
    return sculpt.mould(blend(0.003, blend(0.007, body, arm, other), head, blend(0.006, *cloak), ground), 0.0040, 1300, eps=0.003)


def signs():
    """Twelve signs for the hours, none a letter, each about 1 m across on z = 0: sunrise, one to three strokes, the full sun, a cup, a leaf, a moon, stars."""
    disc = lambda r=0.42, x=0.0, y=0.0: geo(turn(lathe([(r, 0), (r * 0.9, 0.10), (0, 0.16)], 12), 'x', 90)).xf(shift(x, y, 0))      # noqa: E731
    bar = lambda x0, y0, x1, y1, w=0.11: geo(prism([(x0 - w * (y1 - y0), y0 + w * (x1 - x0)), (x0 + w * (y1 - y0), y0 - w * (x1 - x0)), (x1 + w * (y1 - y0), y1 - w * (x1 - x0)), (x1 - w * (y1 - y0), y1 + w * (x1 - x0))], 0, 0.10, 'z'))      # noqa: E731
    ray = lambda n, a0=0.0, r0=0.5, r1=0.85: [bar(r0 * math.sin(a), r0 * math.cos(a), r1 * math.sin(a), r1 * math.cos(a), 0.17) for a in (a0 + TAU * k / n for k in range(n))]      # noqa: E731
    half = geo(prism([(0.42 * math.cos(a), 0.42 * math.sin(a) - 0.2) for a in np.linspace(0, math.pi, 9)], 0, 0.12, 'z'))
    moon = lambda s: geo(prism([(0.5 * math.sin(a) * s, 0.5 * math.cos(a)) for a in np.linspace(0.35, math.pi - 0.35 + 0.0, 9)] + [(0.18 * s + 0.36 * math.sin(a) * s - 0.18 * s, 0.42 * math.cos(a)) for a in np.linspace(math.pi - 0.5, 0.5, 7)], 0, 0.11, 'z'))      # noqa: E731
    leaf = square.leaf(0.0, 0.10).xf(rot('x', 90) @ shift(0, 0, -0.5) @ size(1.6, 1, 1))
    return [tkit.merge(s) for s in (
        [half, bar(-0.6, -0.28, 0.6, -0.28, 0.07)], [half, bar(-0.6, -0.28, 0.6, -0.28, 0.07), *ray(8, 0.0, 0.0, 0.0)[:0], bar(0, 0.35, 0, 0.62, 0.17)], [disc(0.36), bar(-0.6, -0.5, 0.6, -0.5, 0.07)], [disc(0.34), *ray(4, 0.785)],
        [disc(0.34), *ray(8)], [disc(0.44), *ray(12, 0.0, 0.55, 0.9)], [disc(0.34), *ray(8)], [leaf], [disc(0.22, -0.3, 0.1), disc(0.22, 0.3, 0.1), disc(0.22, 0, -0.35)], [half, bar(-0.6, -0.28, 0.6, -0.28, 0.07), bar(-0.45, -0.5, 0.45, -0.5, 0.07)], [moon(1)], [moon(-1), disc(0.14, 0.25, 0.2), disc(0.10, 0.3, -0.2)])]


def basin(k, a, r, y):
    """The basin's lobes: twelve round its bowl, gone where it meets its foot and at its water."""
    f = {4: 0.3, 5: 1.0, 6: 1.0, 7: 0.7, 8: 0.6, 9: 0.5}.get(k, 0.0)
    return r * (1 + 0.040 * f * abs(math.cos(6 * a)) - 0.02 * f), y


def water_clock(m, Y):
    """A chest of marble the water stands in; over it the glass that fills, its float's rod with a boy on it, and beside it the column he points to; the wheels
    that turn a day over; the lion the hours run out by."""
    m.add('stone-marble', geo(moulded(0.66, 0.54, 0.72)).xf(Y))
    m.add('stone-marble', geo(square.frame(0.50, 0.40, 0.014)).xf(Y @ shift(0, 0.36, 0.27)))
    lay(m, 'stone-bronze', made('lion-0', water.lion, 0), Y @ shift(0, 0.40, 0.268) @ size(0.60))
    lay(m, 'stone-bronze', made('spout', water.spout), Y @ shift(0, 0.338, 0.385) @ size(0.62))
    lay(m, 'lit-water', made('jet', water.jet), Y @ shift(0, 0.337, 0.388) @ size(0.72, 0.16, 0.60))
    # the glass in its cage of bronze
    G = Y @ shift(-0.12, 0.72, 0)
    lay(m, 'lit-phial-cyan', made('hour-glass', glass), [G @ shift(0, 0.045, 0) @ size(0.74, 0.66, 0.74), Y @ shift(-0.12, 1.72, -0.17) @ size(0.40, 0.17, 0.40), Y @ shift(0.27, 0.722, 0.19) @ size(0.17, 0.11, 0.17)])
    m.add('stone-bronze', geo(join(lathe([(0, 0), (0.176, 0), (0.180, 0.012), (0.166, 0.022), (0.158, 0.034), (0.164, 0.046), (0.150, 0.050), (0, 0.050)], 30), lathe([(0.10, 0.700), (0.158, 0.702), (0.166, 0.712), (0.160, 0.724), (0.120, 0.734), (0.060, 0.748), (0.022, 0.756), (0.024, 0.776), (0.012, 0.778), (0.010, 0.70)], 30),
                                   *[tube([(0.146 * math.sin(a), 0.03, 0.146 * math.cos(a)), (0.142 * math.sin(a), 0.36, 0.142 * math.cos(a)), (0.148 * math.sin(a), 0.71, 0.148 * math.cos(a))], [0.0095, 0.0065, 0.0095], 7) for a in (TAU / 8, 3 * TAU / 8, 5 * TAU / 8, 7 * TAU / 8)], lathe([(0.137, 0.36), (0.147, 0.36), (0.147, 0.374), (0.137, 0.374), (0.137, 0.36)], 30))).xf(G))
    m.add('stone-bronze', geo(tube([(0, 0.60, 0), (0, 0.835, 0)], 0.0062, 7)).xf(G))
    m.add('stone-gold', made('keeper', keeper).xf(G @ shift(0, 0.825, 0) @ rot('y', 2)))
    m.add('stone-bronze', geo(join(tube([(0.040, 1.000, 0.012), (0.130, 1.006, 0.012), (0.268, 1.013, 0.006)], [0.0050, 0.0042, 0.0014], 7))).xf(G))
    # the column of the hours: a line cut round it for each, and its sign in bronze where the boy's rod comes to
    C = Y @ shift(0.225, 0.72, -0.02)
    m.add('stone-marble', geo(join(block(-0.112, 0.112, 0, 0.040, -0.112, 0.112, bevel=0.006), lathe([(0, 0.04), (0.104, 0.04), (0.108, 0.052), (0.100, 0.066), (0.088, 0.072), (0.086, 0.086), (0.084, 0.10), (0.084, 0.60), (0.080, 1.175), (0.086, 1.185), (0.086, 1.198), (0.080, 1.206), (0.092, 1.236), (0.106, 1.252), (0, 1.252)], 32), block(-0.112, 0.112, 1.250, 1.285, -0.112, 0.112, bevel=0.006))).xf(C))
    ring_ = made('hour-ring', lathe, [(0.985, -0.03), (1.03, -0.02), (1.03, 0.02), (0.985, 0.03)], 28)
    lay(m, 'stone-bronze', ring_, [C @ shift(0, 0.125 + 0.0865 * k, 0) @ size(0.0838 - 0.0035 * k / 12, 0.10, 0.0838 - 0.0035 * k / 12) for k in range(13)])
    for k, s in enumerate(signs()):
        for turn_ in (-24,):
            m.add('stone-bronze', s.xf(C @ rot('y', turn_) @ shift(0, 0.168 + 0.0865 * k, 0.0815 - 0.003 * k / 12) @ size(0.030, 0.030, 0.030)))
    # the wheels on the column's head, and the cord from the float round the first, a weight at its other end
    W = C @ shift(0, 1.285, 0)
    m.add('stone-bronze', geo(join(block(-0.075, 0.075, 0, 0.014, -0.045, 0.045, bevel=0.003), *[prism([(-0.030, 0.01), (0.030, 0.01), (0.012, 0.170), (-0.012, 0.170)], z - 0.005, z + 0.005, 'z', 0.0015) for z in (-0.034, 0.030)], tube([(0, 0.155, -0.045), (0, 0.155, 0.070)], 0.0065, 8), tube([(0.092, 0.075, -0.040), (0.092, 0.075, 0.066)], 0.0055, 8), prism([(0.0, 0.012), (0.050, 0.012), (0.104, 0.075), (0.080, 0.084)], -0.038, -0.029, 'z', 0.0015))).xf(W))
    g18, g10 = made('gear-18', gear, 18), made('gear-10', gear, 10)
    m.add('stone-gold', g18.xf(W @ shift(0, 0.155, 0.040) @ size(0.098, 0.098, 0.060)))
    m.add('stone-copper', g10.xf(W @ shift(0.092, 0.075, 0.040) @ size(0.050, 0.050, 0.060)))
    m.add('stone-copper', g10.xf(W @ shift(0, 0.155, -0.050) @ size(0.056, 0.056, 0.055)))
    by = {}
    m.add('stone-bronze', geo(join(tube([(-0.056, 0.155, -0.047), (-0.056, -0.40, -0.05)], 0.004, 4), tube([(0.056, 0.155, -0.047), (0.056, -0.42, -0.110)], 0.004, 4))).xf(W))
    trades.chain(by, tuple((W @ [-0.056, 0.155, -0.047, 1])[:3]), tuple((G @ [0.0, 0.79, 0.0, 1])[:3]), 0.026, 0.0, 'stone-bronze')
    trades.chain(by, tuple((W @ [0.056, 0.155, -0.047, 1])[:3]), tuple((W @ [0.056, -0.42, -0.110, 1])[:3]), 0.026, 0.0, 'stone-bronze')
    m.add(water_lead, geo(lathe([(0, 0), (0.026, 0.004), (0.030, 0.02), (0.022, 0.085), (0.008, 0.098), (0, 0.10)], 14)).xf(W @ shift(0.056, -0.52, -0.112)))
    # the pipe that feeds it, the reservoir on its bracket, two taps
    m.add(water_lead, geo(water.lead([(-0.12, 1.79, -0.235), (-0.12, 1.80, -0.30), (-0.12, 1.74, -0.36), (-0.12, 1.55, -0.375), (-0.12, 0.8, -0.375), (-0.12, 0.0, -0.375)], 0.026, 12)).xf(Y))
    m.add('stone-bronze', geo(join(tube([(-0.12, 0.74, -0.24), (-0.12, 1.45, -0.25), (-0.12, 1.66, -0.21), (-0.12, 1.705, -0.17)], [0.013, 0.011, 0.011, 0.014], 9), lathe([(0, 0), (0.078, 0.0), (0.084, 0.008), (0.078, 0.016), (0, 0.016)], 24).copy() and move(lathe([(0, 0), (0.078, 0.0), (0.084, 0.008), (0.078, 0.016), (0, 0.016)], 24), -0.12, 1.703, -0.17), tube([(-0.12, 1.735, -0.10), (-0.12, 1.738, -0.055), (-0.12, 1.715, -0.034), (-0.12, 1.66, -0.030)], 0.0085, 8))).xf(Y))
    tap = made('tap', lambda: geo(join(tube([(0, 0, -0.01), (0, 0, 0.050), (0, -0.012, 0.068), (0, -0.045, 0.072)], [0.016, 0.014, 0.014, 0.012], 10), lathe([(0.014, 0.0), (0.017, 0.030), (0.010, 0.036), (0.008, 0.056), (0, 0.058)], 10).copy() and move(lathe([(0.014, 0.0), (0.017, 0.030), (0.010, 0.036), (0.008, 0.056), (0, 0.058)], 10), 0, 0.0, 0.034), tube([(-0.034, 0.052, 0.034), (0.034, 0.052, 0.034)], [0.0085, 0.0085], 8), turn(lathe([(0, 0), (0.026, 0), (0.022, 0.006), (0, 0.006)], 14), 'x', 90))))
    lay(m, 'stone-bronze', tap, [Y @ shift(-0.335, 0.52, 0.10) @ rot('y', -90), Y @ shift(-0.335, 0.52, -0.10) @ rot('y', -90) @ rot('z', 20), Y @ shift(0.335, 0.20, 0.0) @ rot('y', 90)])


water_lead = 'stone-fish'


def tablet(m, M, seed):
    """A wax tablet in its frame leaning back, the day's hours scratched in it as strokes in fives."""
    m.add('stone-wood-red', geo(join(block(-0.085, 0.085, 0.0, 0.24, -0.008, 0.0, bevel=0.002), *[block(x0, x1, y0, y1, -0.008, 0.006, bevel=0.002) for x0, x1, y0, y1 in ((-0.092, -0.074, 0, 0.246), (0.074, 0.092, 0, 0.246), (-0.075, 0.075, 0, 0.016), (-0.075, 0.075, 0.230, 0.246))])).xf(M))
    m.add('stone-soot', geo(block(-0.073, 0.073, 0.017, 0.229, -0.004, 0.0015, bevel=0)).xf(M))
    box = trades.piece('box')
    strokes = [shift(-0.052 + 0.0115 * (k % 9) + 0.004 * ((k % 9) // 5), 0.196 - 0.040 * (k // 9), 0.002) @ rot('z', -7 + 3 * ((k * 5) % 4)) @ size(0.0030, 0.026, 0.0016) for k in range(41) if (k % 9) != 4]
    lay(m, 'stone-wax', box, [M @ S for S in strokes])


def clock():
    m = tkit.Model('clock')
    r = tkit.rng('clock')
    m.add('stone-travertine', lathe([(0, -0.1), (1.60, -0.1), (1.60, 0.055), (1.625, 0.070), (1.635, 0.105), (1.622, 0.145), (1.595, 0.160), (1.345, 0.165), (1.340, 0.235), (1.365, 0.250), (1.375, 0.290), (1.360, 0.325), (1.330, 0.340), (0.70, 0.343), (0, 0.343)], 40))
    m.add('stone-paving-inset', scatter(geo(prism([(1.60 * math.sin(a), 1.60 * math.cos(a)) for a in np.linspace(-0.155, 0.155, 4)] + [(2.55 * math.sin(a), 2.55 * math.cos(a)) for a in np.linspace(0.160, -0.160, 5)], -0.1, 0.0, 'y')), [place(0, -0.006 * r.random(), 0, 18 * k) for k in range(20)]))
    kerbs = [k for k in range(26) if k not in (3, 4)]
    lay(m, 'stone-travertine', made('round-kerb', kerb_piece), [place(0, 0.040 - 0.022 * r.random(), 0, 360 * (k + 0.5) / 26) @ shift(0, 0, 2.62) @ rot('x', 3 * (r.random() - 0.5)) @ rot('y', 180 * (k % 2)) @ size(1.0 + 0.02 * r.random(), 1, 1) for k in kerbs])      # a kerb round it, open where the gutter comes in
    dial(m, shift(-0.66, UP, 0.0))
    Y = shift(0.52, UP, -0.05)
    water_clock(m, Y)
    # the basin under the lion, and where it runs over, down the steps and away
    B = shift(0.52, UP, 0.75)
    lay(m, 'stone-marble', kit.fine(made('clock-basin', lambda: square.whirl([(0, 0), (0.150, 0.0), (0.158, 0.018), (0.110, 0.045), (0.120, 0.075), (0.200, 0.120), (0.252, 0.190), (0.268, 0.250), (0.282, 0.262), (0.284, 0.282), (0.262, 0.292), (0.236, 0.286), (0.222, 0.240), (0.16, 0.16), (0, 0.13)], 28, basin)), 9.0), [B])
    m.add('lit-water', geo(lathe([(0, 0.225), (0.228, 0.225), (0.232, 0.252), (0, 0.253)], 32)).xf(B))
    m.add('lit-splash', scatter(flora.card(1.0), [shift(0.52, UP + 0.235, 0.70) @ rot('y', 60 * k) @ np.diag([0.24, 0.12, 0.24, 1.0]) for k in range(3)]))
    z0 = 0.75 + 0.272
    spill = [(UP + 0.268, z0 - 0.02), (UP + 0.270, z0 + 0.012), (UP + 0.20, z0 + 0.030), (UP + 0.006, z0 + 0.048), (UP + 0.007, 1.30), (UP - 0.004, 1.352), (UP - 0.05, 1.383), (0.172, 1.386), (0.170, 1.56), (0.158, 1.612), (0.10, 1.643), (0.004, 1.650), (0.004, 1.95), (0.004, 2.47)]
    m.add('lit-water', geo(loft([[(0.52 - w * 1.0, y - 0.004, z), (0.52 - w * 0.5, y + 0.004, z), (0.52 + w * 0.5, y + 0.005, z), (0.52 + w, y - 0.004, z)] for (y, z), w in zip(spill, (0.030, 0.034, 0.030, 0.045, 0.060, 0.050, 0.044, 0.060, 0.055, 0.050, 0.046, 0.060, 0.052, 0.050))])))
    water.runs(m, 'stone-plaster', [(B @ rot('y', a) @ shift(0, 0.27, 0.287) @ rot('x', 10), 0.12, 0.12) for a in (-26, 24, 70)], 2)
    water.moss(m, [(0.52 + s * (0.05 + 0.05 * r.random()), y, z, 0.03 + 0.03 * r.random(), 0.035) for y, z in ((UP, 1.10), (UP, 1.2), (0.163, 1.42), (0.163, 1.5), (0.0, 1.72), (0.0, 1.95), (0.0, 2.2), (0.0, 2.35)) for s in (-1, 1)]
               + [(q * math.sin(a), y, q * math.cos(a), 0.04 + 0.05 * r.random(), 0.04) for a, q, y in ((-0.4, 1.66, 0.0), (-1.1, 1.66, 0.0), (0.9, 1.66, 0.0), (1.7, 1.66, 0.0), (0.2, 1.40, 0.163), (-0.9, 1.40, 0.163), (2.6, 1.66, 0.0), (3.6, 1.66, 0.0))], 3)
    water.patches(m, water.WET, [(shift(0.52, UP + 0.0042, 1.02), 0.34, 0.20), (shift(0.62, 0.1675, 1.47), 0.20, 0.08), (shift(0.46, 0.003, 1.9), 0.18, 0.28)])
    lay(m, 'stone-gold', made('coin', square.coin), [shift(x, y, z) @ rot('y', 70 * k) @ size(0.014, 0.016, 0.014) for k, (x, y, z) in enumerate(((0.12, UP + 0.004, 0.62), (0.16, UP + 0.004, 0.66), (0.08, UP + 0.004, 0.60), (0.10, UP + 0.006, 0.625), (0.27, UP + 0.293, 0.86), (0.30, UP + 0.293, 0.90)))])
    # the hour, written down twice
    tablet(m, shift(-0.52, UP + 0.004, 0.375) @ rot('y', 10) @ rot('x', -13), 1)
    b = market.Lay(m, 'clock')
    b.put('cup', -0.22, UP, 0.50, 40, 0.95, 'stone-glaze-honey', 'shell')
    b.put('pippin', -0.95, UP, 0.42, 20, 0.95, None, 'shell')
    b.put('pippin', -0.87, UP, 0.46, 200, 0.85, 'stone-fruit-green', 'shell')
    b.done()
    # a lamp on a stem between them, for reading the one when the other sleeps
    L = shift(-0.13, UP, -0.52)
    m.add('stone-bronze', geo(join(lathe([(0, 0.055), (0.060, 0.060), (0.075, 0.072), (0.050, 0.090), (0.024, 0.105), (0.017, 0.16), (0.022, 0.18), (0.015, 0.20), (0.013, 0.95), (0.019, 0.965), (0.013, 0.985), (0.011, 1.75), (0.018, 1.77), (0, 1.80)], 16), tube([(0, 1.74, 0), (0, 1.94, 0.01), (0, 2.03, 0.09), (0, 2.00, 0.19), (0, 1.935, 0.205)], [0.011, 0.010, 0.009, 0.008, 0.007], 8))).xf(L))
    lay(m, 'stone-bronze', made('paw', square.paw), [L @ rot('y', 60 + 120 * k) @ shift(0, 0, 0.055) @ size(0.55) for k in range(3)])
    kit.lantern(m, L @ shift(0, 1.925, 0.205), 330.0, 1, 0.0, 0.82)
    m.light((0.45, 1.05, 0.95), 'lit-cyan', 30.0, 0.3, 'night')
    trades.finished(m)
    return m
