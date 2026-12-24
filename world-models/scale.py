# The balance of the MTGBAN bay (station engine, src/world/stations/engine.js): a brass balance on a marble dais. The
# dais has a stepped base, a crown and a pilaster at each end of its inscription; the column a stepped foot, a
# panelled pedestal, a fluted shaft and a turned cap with the fork the beam rocks in; the beam is pierced and
# tapers to its hooks; each pan hangs in a wire bow that swells round the price card and closes over the pan.
#
# Parts, in metres, x across the bay, the balance's centre line at z = 0: 'base' on the floor; 'beam' about its pivot;
# 'hang' about the hook at the beam's end (used twice). The cards, the inscription and the lit scale are the station's.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

DAIS = (3.0, 0.6, 1.1)
PY, BEAM, HOOK, ROD = 3.25, 1.15, 0.12, 1.8                 # as engine.js has them


def base(prop):
    w, h, d = DAIS
    P = 'base'
    prop.add('marble', kit.block(-w / 2 - 0.08, w / 2 + 0.08, -0.004, 0.08, -d / 2 - 0.07, d / 2 + 0.07, bevel=0.007), P, dice_to=0.6)
    prop.add('marble', kit.block(-w / 2, w / 2, 0.07, h - 0.01, -d / 2, d / 2, bevel=0.003), P, dice_to=0.6)
    prop.add('marble', kit.ring(kit.prof((0.050, 0.076), (0.050, 0.086), ('v', 0.030, 0.104), (0.026, 0.104), ('h', 0.006, 0.120), (0.002, 0.120)), w, d), P)
    prop.add('marble', kit.ring(kit.prof((0.002, 0.548), (0.006, 0.548), ('v', 0.026, 0.572), (0.030, 0.572), (0.030, 0.580), ('h', 0.040, 0.590), (0.040, 0.602), (0.036, 0.606)), w, d, back=0.10), P)
    prop.add('marble', kit.block(-w / 2 + 0.05, w / 2 - 0.05, 0.57, 0.6045, -d / 2 + 0.05, d / 2 - 0.05, bevel=0), P)
    for s in (-1, 1):
        prop.add('marble', kit.block(*sorted((s * (w / 2 - 0.085), s * (w / 2 + 0.006))), 0.10, 0.560, d / 2 - 0.02, d / 2 + 0.012, bevel=0.003), 'front')
        prop.add('brass', kit.boss(0.022, 0.012, (s * (w / 2 - 0.040), 0.335, d / 2 + 0.012), 'z', n=12, waist=1), 'front')
    # The foot and the pedestal.
    y = h + 0.004
    prop.add('bronze', kit.block(-0.200, 0.200, y - 0.006, y + 0.036, -0.200, 0.200, bevel=0.005), P)
    prop.add('brass', kit.ring(kit.prof((0.040, y + 0.034), (0.040, y + 0.044), ('v', 0.018, y + 0.066), (0.014, y + 0.066), ('h', 0.0, y + 0.084), (0.0, y + 0.090)), 0.26, 0.26, back=0.05), P)
    prop.add('brass', kit.block(-0.118, 0.118, y + 0.08, y + 0.46, -0.118, 0.118, bevel=0.003), P)
    for k in range(4):
        prop.add('bronze', kit.turn(kit.ring(kit.prof((0.004, 0.001), (0.004, 0.008), (-0.006, 0.008), (-0.012, 0.001)), 0.176, 0.300, plane='xy', at=(0, y + 0.270, 0.118)), 'y', 90 * k), P)
    prop.add('brass', kit.ring(kit.prof((0.0, y + 0.446), (0.004, y + 0.446), ('v', 0.022, y + 0.466), (0.026, y + 0.466), (0.026, y + 0.480), (0.018, y + 0.488)), 0.236, 0.236, back=0.10), P)
    # The shaft and the cap.
    s0, s1 = y + 0.480, PY - 0.42
    prop.add('brass', kit.turned(kit.prof((0.105, s0), ('t', 0.100, s0 + 0.034, 0.012), (0.082, s0 + 0.040), ('h', 0.070, s0 + 0.070), (0.074, s0 + 0.074), (0.074, s0 + 0.086), (0.062, s0 + 0.092)), 28), P)
    prop.add('brass', kit.fluted(0.066, 0.046, s0 + 0.088, s1, 12, 0.0065), P)
    mid = (s0 + s1) / 2
    prop.add('bronze', kit.turned(kit.prof((0.056, mid - 0.040), (0.066, mid - 0.034), (0.066, mid - 0.022), ('t', 0.066, mid + 0.022, 0.014), (0.066, mid + 0.034), (0.056, mid + 0.040)), 24), P)
    prop.add('brass', kit.turned(kit.prof((0.046, s1 - 0.004), (0.060, s1), (0.060, s1 + 0.012), (0.048, s1 + 0.018), ('v', 0.082, s1 + 0.110), ('t', 0.050, s1 + 0.160, 0.016), (0.036, s1 + 0.172), (0.036, s1 + 0.194), (0.058, s1 + 0.204), (0.058, s1 + 0.224), (0.030, s1 + 0.232)), 28), P)
    prop.add('brass', kit.block(-0.030, 0.030, s1 + 0.225, s1 + 0.262, -0.066, 0.066, bevel=0.004), P)
    cheek = [(-0.028, -0.175), (0.028, -0.175), (0.024, -0.060), (0.034, -0.014), (0.030, 0.020), (0.0, 0.044), (-0.030, 0.020), (-0.034, -0.014), (-0.024, -0.060)]
    for s in (-1, 1):
        prop.add('brass', kit.move(kit.prism(cheek, 0.012, bevel=0.002), 0, PY, s * 0.052), P)
        prop.add('bronze', kit.boss(0.018, 0.012, (0, PY, s * 0.057), 'z' if s > 0 else '-z', n=12, waist=1), P)


def beam(prop):
    P = 'beam'
    L = BEAM + 0.03
    half = lambda x: 0.078 - 0.050 * (abs(x) / L) ** 0.85     # noqa: E731  its depth, pivot to hook
    xs = [i / 8 * L for i in range(9)]
    upper = [(x, half(x)) for x in xs]
    lower = [(x, -half(x)) for x in reversed(xs)]
    right = upper + lower
    outline = right + [(-x, y) for x, y in reversed(right)]
    seen, line = set(), []
    for x, y in outline:
        if (round(x, 5), round(y, 5)) not in seen:
            seen.add((round(x, 5), round(y, 5)))
            line.append((x, y))
    bar = kit.prism(line, 0.034, bevel=0.0035)
    for s in (-1, 1):
        for x0, x1 in ((0.115, 0.400), (0.440, 0.690), (0.730, 0.950)):
            t = 0.0175
            hole = [(s * x0, -half(x0) + t), (s * x1, -half(x1) + t), (s * x1, half(x1) - t), (s * x0, half(x0) - t)]
            bar = kit.carve(bar, kit.prism(hole, 0.2, bevel=0))
        prop.add('brass', kit.turn(kit.move(kit.turned(kit.prof((0.022, 0), (0.030, 0.004), ('t', 0.030, 0.034, 0.012), (0.018, 0.040), (0.018, 0.048), ('v', 0.004, 0.080)), 14), 0, L - 0.012, 0), 'z', -90 * s), P)
        prop.add('bronze', kit.boss(0.052, 0.012, (0, 0, s * 0.017), 'z' if s > 0 else '-z', n=20, waist=1), P)
    prop.add('brass', bar, P)
    prop.add('brass', kit.turned(kit.prof((0.020, 0.070), (0.026, 0.078), (0.026, 0.088), (0.012, 0.096), ('t', 0.010, 0.128, 0.010), (0.0075, 0.134), (0.0055, 0.360), (0.0015, 0.520)), 12), P)


def hang(prop):
    P = 'hang'
    pan = -HOOK - ROD
    # A stirrup round the beam's end, across it, so it stays joined at every tilt; the knob hangs from its foot.
    for s in (-1, 1):
        prop.add('bronze', kit.sweep(kit.spline([(0, 0.039, 0), (0, 0.032, s * 0.022), (0, -0.004, s * 0.031), (0, -0.046, s * 0.024), (0, -0.084, 0)], 4), kit.circle(0.0075, 6)), P)
    prop.add('brass', kit.turned(kit.prof((0.006, -0.150), (0.016, -0.146), (0.016, -0.136), ('t', 0.012, -0.094, 0.012), (0.012, -0.086), (0.005, -0.078)), 14), P)
    for s in (-1, 1):
        bow = kit.spline([(s * 0.006, -0.140, 0), (s * 0.075, -0.185, 0), (s * 0.230, -0.330, 0), (s * 0.400, -0.620, 0), (s * 0.478, -1.000, 0), (s * 0.480, -1.400, 0), (s * 0.455, -1.700, 0), (s * 0.462, -1.810, 0), (s * 0.500, pan + 0.075, 0)], 6)
        prop.add('brass', kit.sweep(bow, kit.circle(0.0088, 6)), P)
        prop.add('bronze', kit.move(kit.turned([(0.012, 0), (0.019, 0.012), (0.019, 0.026), (0.010, 0.038)], 10), s * 0.500, pan + 0.066, 0), P)
    prop.add('brass', kit.lathe([(0, pan), (0.150, pan), (0.156, pan - 0.008), (0.176, pan - 0.008), (0.182, pan + 0.001), (0.330, pan + 0.012), (0.450, pan + 0.044), (0.512, pan + 0.076), (0.526, pan + 0.080), (0.531, pan + 0.087), (0.525, pan + 0.094), (0.514, pan + 0.092), (0.440, pan + 0.056), (0.310, pan + 0.024), (0, pan + 0.018)], 32), P)
    # What the price card stands in: a bar with two lips before it and two behind.
    foot = pan + 0.020
    prop.add('bronze', kit.block(-0.290, 0.290, foot - 0.006, foot + 0.016, -0.030, 0.066, bevel=0.004), P)
    for s in (-1, 1):
        for z in (-0.004, 0.0385):
            prop.add('bronze', kit.block(s * 0.215 - 0.030, s * 0.215 + 0.030, foot, foot + 0.034, z, z + 0.008, bevel=0.002), P)


def build(prop):
    prop.fold('base', 'xz')
    prop.fold('front', 'x')
    prop.fold('beam', 'xz')
    prop.fold('hang', 'x')
    base(prop)
    beam(prop)
    hang(prop)


if __name__ == '__main__':
    kit.run('scale', build,
            views={'base': ((1.6, 1.5, 2.6), (0.3, 0.6, 0), 40, 'base'), 'cap': ((0.7, 3.1, 1.0), (0, 2.95, 0), 40, 'base'), 'beam': ((0.5, 0.5, 1.7), (0.3, 0.05, 0), 45, 'beam'), 'hang': ((0.8, -0.7, 2.2), (0, -1.0, 0), 50, 'hang')},
            shade={'reach': 0.16, 'free': ('beam', 'hang')})
