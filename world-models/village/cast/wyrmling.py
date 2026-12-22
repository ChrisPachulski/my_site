# The companion after hours: a dragon young enough to follow you. Three quarters of a metre from nose
# to tail root, big in the head and the feet, wings half open. It wears the dog's collar.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

CHEST, NAPE, WING, RUMP = (0, 0.300, 0.150), (0, 0.520, 0.265), (0.070, 0.350, 0.075), (0, 0.270, -0.195)
FORE, HIND = (0.082, 0.245, 0.110), (0.080, 0.250, -0.135)
BODY = [(-0.225, 0.048, 0.215, 0.305), (-0.165, 0.090, 0.165, 0.335), (-0.060, 0.106, 0.140, 0.355), (0.050, 0.112, 0.140, 0.370), (0.135, 0.094, 0.175, 0.380), (0.185, 0.060, 0.220, 0.355)]
SKULL = [(-0.062, 0.040, -0.004, 0.078), (-0.022, 0.071, -0.024, 0.112), (0.040, 0.078, -0.022, 0.118), (0.088, 0.062, -0.014, 0.092), (0.122, 0.045, -0.004, 0.056), (0.188, 0.039, 0.002, 0.045), (0.216, 0.026, 0.008, 0.034)]


def body(f):
    f.add('body', ['paint-scale', 'paint-belly'], k.loft([k.sec(z, w, lo, hi, 0.42, 0.62, 0.60, 0.32) for z, w, lo, hi in BODY], k.mirrored(lambda i, c: int(c >= 3))))
    # The belly's plates, each a step proud of the last.
    for z, w, y in ((-0.135, 0.054, 0.157), (-0.085, 0.063, 0.143), (-0.035, 0.068, 0.136), (0.015, 0.070, 0.134), (0.065, 0.068, 0.140), (0.112, 0.060, 0.160)):
        f.add('body', 'paint-belly', k.hull(k.both([(w, y + 0.012, z - 0.027), (w, y + 0.006, z + 0.022), (w * 0.8, y - 0.003, z - 0.024), (w * 0.8, y - 0.010, z + 0.022), (w * 0.9, y + 0.03, z)])))
    for z0, z1, y0, y1, tip in ((0.090, 0.050, 0.372, 0.366, (0.415, 0.035)), (0.030, -0.012, 0.364, 0.358, (0.412, -0.028)), (-0.032, -0.074, 0.356, 0.350, (0.402, -0.090)), (-0.094, -0.136, 0.346, 0.338, (0.386, -0.152))):
        f.add('body', 'paint-wing', k.fin(z0, z1, y0, y1, tip, 0.018))


def neck(f):
    pts = [(0, 0.275, 0.120), (0, 0.330, 0.178), (0, 0.405, 0.226), (0, 0.480, 0.252), (0, 0.545, 0.262)]
    f.add('neck', 'paint-scale', k.tube(pts, [0.070, 0.070, 0.057, 0.050, 0.046], 8, caps=(True, False)))
    f.add('neck', 'paint-belly', k.tube([(0, 0.250, 0.176), (0, 0.330, 0.223), (0, 0.405, 0.258), (0, 0.480, 0.278), (0, 0.535, 0.284)], [(0.058, 0.052), (0.052, 0.050), (0.041, 0.040), (0.036, 0.037), (0.034, 0.034)], 6, 0.5, caps=(True, False)))
    for (y0, z0), (y1, z1), tip in (((0.500, 0.212), (0.462, 0.202), (0.486, 0.168)), ((0.440, 0.192), (0.402, 0.176), (0.422, 0.142)), ((0.380, 0.164), (0.350, 0.134), (0.386, 0.106))):
        f.add('neck', 'paint-wing', k.hull(k.both([(0.009, y0, z0), (0.009, y1, z1), (0.0, *tip)])))
    f.add('neck', 'paint-dark', k.tube([(0, 0.392, 0.224), (0, 0.417, 0.236)], [(0.064, 0.076), (0.061, 0.073)], 8))
    f.add('neck', 'paint-gold', k.face_to(k.gem(0.017, 0.019, 0.005, 8, 0.7), (0, 0.362, 0.293), (0, -0.2, 1)))
    f.add('neck', 'paint-gold', k.kit.box(0.008, 0.020, 0.008, (0, 0.384, 0.293), 0))


def head(f):
    y, z = NAPE[1:]
    f.add('head', 'paint-scale', k.loft([k.sec(z + dz, w, y + lo, y + hi, 0.55, 0.8, 0.60, 0.22) for dz, w, lo, hi in SKULL]))
    f.add('head', 'paint-belly', k.hull(k.both([(0.058, y - 0.008, z + 0.000), (0.046, y - 0.036, z + 0.000), (0.036, y - 0.006, z + 0.110), (0.028, y - 0.024, z + 0.106), (0.028, y + 0.001, z + 0.188), (0.018, y - 0.013, z + 0.186), (0.014, y + 0.002, z + 0.204)])))
    f.add('head', 'paint-dark', k.hull(k.both([(0.050, y - 0.010, z + 0.05), (0.050, y + 0.004, z + 0.05), (0.028, y - 0.002, z + 0.192), (0.028, y + 0.012, z + 0.200)])))
    f.pair('head', 'paint-scale', k.hull([(0.010, y + 0.040, z + 0.172), (0.034, y + 0.036, z + 0.172), (0.012, y + 0.036, z + 0.212), (0.026, y + 0.030, z + 0.210), (0.018, y + 0.057, z + 0.190), (0.029, y + 0.053, z + 0.188)]))
    f.pair('head', 'paint-dark', k.face_to(k.gem(0.0050, 0.0045, 0.003, 6, 0.7), (0.0205, y + 0.043, z + 0.2085), (0.2, 0.3, 1)))
    k.eyes(f, 'head', (0.0655, y + 0.054, z + 0.0775), (0.82, 0.18, 0.56), 0.0225, 0.0220, slit=0.30, lid=-10, socket=1.22)
    f.pair('head', 'paint-scale', k.hull([(0.026, y + 0.086, z + 0.100), (0.030, y + 0.112, z + 0.070), (0.056, y + 0.087, z + 0.094), (0.068, y + 0.104, z + 0.070), (0.086, y + 0.080, z + 0.048), (0.088, y + 0.100, z + 0.008), (0.05, y + 0.116, z + 0.02), (0.05, y + 0.08, z + 0.06)]))
    f.pair('head', 'paint-horn', k.tube([(0.044, y + 0.094, z + 0.000), (0.056, y + 0.134, z - 0.044), (0.070, y + 0.150, z - 0.094), (0.076, y + 0.176, z - 0.132)], [0.019, 0.016, 0.010, 0], 6, caps=(False, True)))
    # A finned cheek, like a little hand held up behind the jaw.
    f.pair('head', 'paint-wing', k.sheet([(0.066, y + 0.062, z + 0.004), (0.060, y - 0.006, z + 0.010), (0.126, y + 0.092, z - 0.052), (0.106, y + 0.058, z - 0.046), (0.132, y + 0.040, z - 0.060), (0.104, y + 0.018, z - 0.046), (0.110, y - 0.016, z - 0.050)],
                                          [(0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 5, 6)], 0.008))
    for dz, h in ((0.050, 0.026), (0.006, 0.034), (-0.034, 0.030)):
        f.add('head', 'paint-wing', k.fin(z + dz + 0.018, z + dz - 0.020, y + 0.106, y + (0.106 if dz > -0.03 else 0.084), (y + 0.112 + h, z + dz - 0.032), 0.016))


def wing(f):
    x, y, z = WING
    j = [k.Vector(p) for p in ((x - 0.012, y - 0.010, z), (x + 0.120, y + 0.170, z - 0.050), (x + 0.235, y + 0.300, z - 0.030))]
    tips = [k.Vector(p) for p in ((x + 0.415, y + 0.190, z - 0.190), (x + 0.350, y + 0.045, z - 0.300), (x + 0.215, y - 0.020, z - 0.345))]
    root = k.Vector((x - 0.016, y - 0.012, z - 0.215))
    sides = ('wingL', 'wingR')
    f.pair(sides, 'paint-scale', k.tube(j[:2] + [j[1] + k.Vector((0.006, 0.012, 0))], [0.028, 0.019, 0.010], 6))
    f.pair(sides, 'paint-scale', k.tube([j[1] - k.Vector((0.004, 0.008, 0)), j[2]], [0.020, 0.013], 6))
    f.pair(sides, 'paint-horn', k.tube([j[2] - k.Vector((0.006, 0.01, 0)), j[2] + k.Vector((0.004, 0.026, 0.020)), j[2] + k.Vector((0.004, 0.030, 0.052))], [0.013, 0.010, 0], 5))
    for tip in tips:
        f.pair(sides, 'paint-scale', k.tube([j[2], j[2].lerp(tip, 0.55) + k.Vector((0.006, 0.016, 0)), tip], [0.011, 0.0085, 0.003], 5))

    def scoop(a, b, deep=0.24):
        return (a + b) / 2 + ((j[2] + j[1]) / 2 - (a + b) / 2) * deep
    skin = [*j, tips[0], scoop(tips[0], tips[1]), tips[1], scoop(tips[1], tips[2]), tips[2], scoop(tips[2], root, 0.20), root]
    mid = [j[2].lerp(t, 0.55) + k.Vector((0.004, 0.012, 0)) for t in tips]
    f.pair(sides, 'paint-wing', k.sheet([*skin, *mid], [(2, 3, 10), (10, 3, 4), (2, 10, 11), (10, 4, 11), (11, 4, 5), (2, 11, 12), (11, 5, 6), (11, 6, 12), (12, 6, 7), (2, 12, 1), (12, 7, 8), (1, 12, 8), (1, 8, 0), (0, 8, 9)], 0.007))


def legs(f):
    def foot(nodes, x, z, big):
        f.pair(nodes, 'paint-scale', k.hull([(x - 0.026 * big, 0, z - 0.030), (x + 0.026 * big, 0, z - 0.030), (x - 0.036 * big, 0, z + 0.030), (x + 0.036 * big, 0, z + 0.030), (x - 0.020 * big, 0.044, z - 0.024), (x + 0.020 * big, 0.044, z - 0.024), (x - 0.028 * big, 0.026, z + 0.030), (x + 0.028 * big, 0.026, z + 0.030)]))
        for dx in (-0.024, 0.0, 0.024):
            f.pair(nodes, 'paint-horn', k.hull([(x + dx * big - 0.0085, 0.001, z + 0.024), (x + dx * big + 0.0085, 0.001, z + 0.024), (x + dx * big, 0.021, z + 0.024), (x + dx * big * 1.15, 0.001, z + 0.060)]))
    x, y, z = FORE
    f.pair(('legFL', 'legFR'), 'paint-scale', k.tube([(x - 0.022, y + 0.045, z), (x + 0.004, y + 0.005, z), (x + 0.030, y - 0.100, z - 0.020), (x + 0.024, y - 0.212, z + 0.004)], [(0.030, 0.036), (0.042, 0.052), (0.031, 0.034), 0.025], 7, caps=(True, False)))
    foot(('legFL', 'legFR'), x + 0.024, z + 0.012, 1.0)
    x, y, z = HIND
    f.pair(('legBL', 'legBR'), 'paint-scale', k.tube([(x - 0.022, y + 0.050, z), (x + 0.008, y + 0.005, z + 0.004), (x + 0.036, y - 0.090, z + 0.046), (x + 0.030, y - 0.155, z - 0.030), (x + 0.028, y - 0.218, z - 0.012)], [(0.034, 0.044), (0.050, 0.070), (0.036, 0.042), 0.026, 0.026], 7, caps=(True, False)))
    foot(('legBL', 'legBR'), x + 0.028, z + 0.004, 1.1)


def tail(f):
    pts = [(0, 0.270, -0.170), (0, 0.250, -0.260), (0.004, 0.185, -0.370), (0.026, 0.120, -0.480), (0.074, 0.085, -0.580), (0.140, 0.092, -0.655), (0.196, 0.128, -0.700)]
    f.add('tail', 'paint-scale', k.tube(pts, [0.056, 0.053, 0.042, 0.031, 0.022, 0.015, 0.010], 7, caps=(True, False)))
    a = k.Vector(pts[-1])
    f.add('tail', 'paint-wing', k.sheet([a + k.Vector(p) for p in ((-0.020, -0.012, 0.016), (-0.022, 0.050, 0.010), (0.022, 0.034, -0.016), (0.086, 0.070, -0.070), (0.040, -0.012, -0.036), (0.034, -0.052, -0.022))], [(0, 2, 1), (0, 5, 4), (0, 4, 2), (2, 4, 3)], 0.012))
    for i, h in ((1, 0.038), (2, 0.034), (3, 0.028), (4, 0.022)):
        p, q = k.Vector(pts[i]), k.Vector(pts[i + 1])
        r = (0.056, 0.053, 0.042, 0.031, 0.022)[i]
        up = k.Vector((0, 1, 0))
        m = p.lerp(q, 0.45)
        f.add('tail', 'paint-wing', k.hull([p + up * r * 0.72 + k.Vector((0.008, 0, 0)), p + up * r * 0.72 - k.Vector((0.008, 0, 0)), m + up * r * 0.68 + k.Vector((0.008, 0, 0)), m + up * r * 0.68 - k.Vector((0.008, 0, 0)), p.lerp(q, 0.55) + up * (r + h)]))


def build(f):
    f.node('body', None, (0, 0.25, 0))
    f.node('neck', 'body', CHEST)
    f.node('head', 'neck', NAPE)
    f.node('tail', 'body', RUMP)
    for side, s in (('L', 1), ('R', -1)):
        f.node('wing' + side, 'body', (s * WING[0], *WING[1:]))
        f.node('legF' + side, 'body', (s * FORE[0], *FORE[1:]))
        f.node('legB' + side, 'body', (s * HIND[0], *HIND[1:]))
    for part in (body, neck, head, wing, legs, tail):
        part(f)


if __name__ == '__main__':
    k.run('wyrmling', build, 2500, reach=0.10, near={'neck': ['body'], 'tail': ['body'], 'wingL': ['body'], 'wingR': ['body']}, ground=True)
