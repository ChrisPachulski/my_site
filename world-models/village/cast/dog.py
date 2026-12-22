# The companion by day: a lean village hound, half a metre at the shoulder. Head up, ears folded, a
# white chest and blaze, tail carried high. The dark collar and its gold tag are the wyrmling's too:
# it is one companion in two registers.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

NECK, RUMP = (0, 0.445, 0.185), (0, 0.475, -0.285)
FORE, HIND = (0.074, 0.375, 0.165), (0.076, 0.395, -0.195)
BODY = [(-0.305, 0.044, 0.390, 0.480), (-0.260, 0.082, 0.335, 0.505), (-0.170, 0.092, 0.325, 0.505), (-0.050, 0.083, 0.315, 0.490), (0.070, 0.099, 0.255, 0.500), (0.170, 0.103, 0.240, 0.515), (0.235, 0.080, 0.275, 0.505), (0.270, 0.045, 0.325, 0.460)]
SKULL = [(0.030, 0.044, 0.175, 0.255), (0.070, 0.074, 0.148, 0.290), (0.125, 0.080, 0.140, 0.298), (0.172, 0.066, 0.142, 0.272), (0.196, 0.046, 0.146, 0.232), (0.262, 0.037, 0.150, 0.212), (0.312, 0.031, 0.158, 0.204)]


def head(f):
    x, y, z = NECK
    f.add('head', ['paint-fur', 'paint-fur2'], k.tube([(0, y - 0.045, z - 0.030), (0, y + 0.02, z + 0.015), (0, y + 0.13, z + 0.060), (0, y + 0.215, z + 0.090)],
                                                     [(0.066, 0.082), (0.073, 0.080), (0.056, 0.060), (0.052, 0.054)], 8, 0.5, lambda i, j: int(j in (5, 6)), (True, False)))
    f.add('head', ['paint-fur', 'paint-fur2'], k.loft([k.sec(z + dz, w, y + lo, y + hi, 0.50, 0.62, 0.62, 0.34) for dz, w, lo, hi in SKULL],
                                                      k.mirrored(lambda i, c: int(i >= 4 or c >= 3 and i >= 2 or c == 0 and i == 3))))
    # The nose, the mouth's line, the chin.
    f.add('head', 'paint-dark', k.hull(k.both([(0.020, y + 0.206, z + 0.302), (0.022, y + 0.190, z + 0.326), (0.012, y + 0.170, z + 0.324), (0.015, y + 0.208, z + 0.322), (0.010, y + 0.172, z + 0.306)])))
    f.add('head', 'paint-dark', k.hull(k.both([(0.0355, y + 0.1640, z + 0.300), (0.0355, y + 0.1680, z + 0.300), (0.0455, y + 0.1600, z + 0.225), (0.0455, y + 0.1640, z + 0.225), (0.010, y + 0.164, z + 0.318)])))
    f.add('head', 'paint-fur2', k.hull(k.both([(0.040, y + 0.152, z + 0.19), (0.030, y + 0.128, z + 0.19), (0.024, y + 0.156, z + 0.300), (0.018, y + 0.140, z + 0.294)])))
    # Eyes under a brow.
    f.pair('head', 'paint-dark', k.face_to(k.gem(0.0135, 0.0145, 0.006, 8, 0.6), (0.0560, y + 0.226, z + 0.1835), (0.62, 0.16, 0.8)))
    f.pair('head', 'paint-fur', k.hull([(0.022, y + 0.246, z + 0.190), (0.026, y + 0.266, z + 0.172), (0.050, y + 0.244, z + 0.192), (0.056, y + 0.262, z + 0.172), (0.072, y + 0.238, z + 0.160), (0.070, y + 0.252, z + 0.148), (0.05, y + 0.25, z + 0.15)]))
    # Ears: up from the crown, then folded over forward: two hulls with a crease between.
    f.pair('head', 'paint-fur', k.hull([(0.040, y + 0.285, z + 0.118), (0.076, y + 0.255, z + 0.118), (0.046, y + 0.280, z + 0.066), (0.080, y + 0.245, z + 0.064), (0.072, y + 0.328, z + 0.112), (0.106, y + 0.306, z + 0.108), (0.074, y + 0.322, z + 0.080), (0.104, y + 0.300, z + 0.074)]))
    f.pair('head', 'paint-fur', k.hull([(0.070, y + 0.329, z + 0.112), (0.107, y + 0.307, z + 0.109), (0.074, y + 0.326, z + 0.092), (0.108, y + 0.304, z + 0.088), (0.084, y + 0.268, z + 0.156), (0.118, y + 0.262, z + 0.140), (0.082, y + 0.272, z + 0.142), (0.116, y + 0.264, z + 0.126), (0.105, y + 0.232, z + 0.156), (0.110, y + 0.236, z + 0.146)]))
    f.add('head', 'paint-dark', k.tube([(0, y + 0.085, z + 0.042), (0, y + 0.113, z + 0.053)], [(0.069, 0.073), (0.066, 0.070)], 8))
    f.add('head', 'paint-gold', k.face_to(k.gem(0.018, 0.020, 0.005, 8, 0.7), (0, y + 0.062, z + 0.120), (0, -0.25, 1)))
    f.add('head', 'paint-gold', k.kit.box(0.008, 0.022, 0.008, (0, y + 0.084, z + 0.117), 0))


def legs(f):
    x, y, z = FORE
    fore, hind = ('legFL', 'legFR'), ('legBL', 'legBR')
    f.pair(fore, 'paint-fur', k.tube([(x - 0.012, y + 0.055, z), (x - 0.002, y + 0.01, z + 0.004), (x + 0.004, y - 0.110, z - 0.016), (x + 0.002, y - 0.200, z - 0.008)],
                                     [(0.030, 0.036), (0.040, 0.056), (0.033, 0.036), (0.026, 0.027)], 7, caps=(True, False)))
    f.pair(fore, 'paint-fur2', k.tube([(x + 0.002, y - 0.190, z - 0.009), (x, y - 0.290, z - 0.002), (x, y - 0.345, z + 0.004)], [0.028, 0.022, 0.025], 7, caps=(True, False)))
    x, y, z = HIND
    f.pair(hind, 'paint-fur', k.tube([(x - 0.014, y + 0.060, z - 0.01), (x, y + 0.005, z), (x + 0.006, y - 0.115, z + 0.036), (x + 0.002, y - 0.215, z - 0.044), (x, y - 0.27, z - 0.046)],
                                     [(0.030, 0.045), (0.044, 0.074), (0.036, 0.046), (0.022, 0.029), 0.022], 7, caps=(True, False)))
    f.pair(hind, 'paint-fur2', k.tube([(x, y - 0.255, z - 0.047), (x, y - 0.365, z - 0.030)], [0.0245, 0.025], 7, caps=(True, False)))
    for nodes, (px, _, pz) in ((fore, (FORE[0], 0, FORE[2] + 0.018)), (hind, (HIND[0], 0, HIND[2] - 0.014))):
        f.pair(nodes, 'paint-fur2', k.hull([(px - 0.026, 0, pz - 0.034), (px + 0.026, 0, pz - 0.034), (px - 0.032, 0, pz + 0.030), (px + 0.032, 0, pz + 0.030), (px - 0.020, 0.050, pz - 0.028), (px + 0.020, 0.050, pz - 0.028), (px - 0.024, 0.038, pz + 0.022), (px + 0.024, 0.038, pz + 0.022)]))
        for dx, reach in ((-0.020, 0.048), (0.0, 0.056), (0.020, 0.048)):
            f.pair(nodes, 'paint-fur2', k.hull([(px + dx - 0.0095, 0, pz + 0.01), (px + dx + 0.0095, 0, pz + 0.01), (px + dx - 0.0085, 0.028, pz + 0.018), (px + dx + 0.0085, 0.028, pz + 0.018), (px + dx - 0.006, 0, pz + reach), (px + dx + 0.006, 0, pz + reach), (px + dx, 0.016, pz + reach)]))


def build(f):
    f.node('body', None, (0, 0.40, 0))
    f.node('head', 'body', NECK)
    f.node('tail', 'body', RUMP)
    for side, s in (('L', 1), ('R', -1)):
        f.node('legF' + side, 'body', (s * FORE[0], *FORE[1:]))
        f.node('legB' + side, 'body', (s * HIND[0], *HIND[1:]))
    f.add('body', ['paint-fur', 'paint-fur2'], k.loft([k.sec(z, w, lo, hi, 0.55, 0.55, 0.62, 0.34) for z, w, lo, hi in BODY], k.mirrored(lambda i, c: int(c == 4 or c == 3 and i >= 5 or i == 7))))
    head(f)
    legs(f)
    x, y, z = RUMP
    f.add('tail', ['paint-fur', 'paint-fur2'], k.tube([(0, y - 0.012, z + 0.030), (0, y + 0.010, z - 0.020), (0, y + 0.075, z - 0.085), (0, y + 0.160, z - 0.112), (0, y + 0.225, z - 0.090), (0, y + 0.262, z - 0.050)],
                                                     [0.022, 0.026, 0.026, 0.027, 0.022, 0], 7, paint=lambda i, j: int(i >= 3)))


if __name__ == '__main__':
    k.run('dog', build, 2500, reach=0.10, near={'head': ['body'], 'tail': ['body']}, ground=True)
