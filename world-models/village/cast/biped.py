# The body every person in the town wears: a Roman with head-human, an animal with its own head and
# tail. Jointed, not skinned: each node turns about its origin (SPEC.md, "Lane B").
#
# Beyond the spec's nodes: shinL and shinR (legs, at the knee) so a seated figure can bend its knees,
# and gripL and gripR (empties in the palms, turned so that hammer.glb hung there unturned is held).
# The thighs wear the tunic's cloth: with robe and tunic hidden, a seated figure is still dressed.
import math
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

HIP, KNEE = (0.09, 0.86, 0.0), (0.092, 0.47, 0.0)
SHOULDER, ELBOW = (0.185, 1.345, 0.0), (0.238, 1.075, 0.0)
PALM = (0.244, 0.80, 0.012)


def torso(f):
    rows = [(0.972, 0.150, 0.108, 0.00), (0.992, 0.174, 0.130, 0.05), (1.08, 0.174, 0.132, 0.045), (1.26, 0.194, 0.132, 0.015),
            (1.352, 0.206, 0.100, 0.0), (1.398, 0.146, 0.084, 0.0), (1.424, 0.086, 0.074, 0.0), (1.404, 0.060, 0.054, 0.0)]
    f.add('torso', 'paint-cloth', k.loft([k.oval(y, rx, rz, 12, fold) for y, rx, rz, fold in rows], caps=(False, False)))
    f.add('torso', 'paint-skin', k.tube([(0, 1.36, -0.004), (0, 1.41, 0.0), (0, 1.475, 0.006)], [0.066, 0.054, 0.052], 8, caps=(False, True)))


def pelvis(f):
    f.add('pelvis', 'paint-cloth', k.loft([k.oval(y, rx, rz, 10) for y, rx, rz in ((0.785, 0.10, 0.08), (0.815, 0.155, 0.112), (0.96, 0.152, 0.110))], caps=(True, False)))
    band = [k.oval(y, rx, rz, 12) for y, rx, rz in ((0.932, 0.150, 0.108), (0.935, 0.170, 0.128), (0.974, 0.170, 0.128), (0.977, 0.150, 0.108))]
    f.add('pelvis', 'paint-shoe', k.loft(band, caps=(False, False)))
    f.add('pelvis', 'paint-shoe', k.kit.box(0.050, 0.052, 0.02, (0, 0.954, 0.131), 0))


def skirts(f):
    robe = [(0.95, 0.150, 0.110, 0.0), (0.84, 0.170, 0.130, 0.04), (0.50, 0.200, 0.156, 0.08), (0.135, 0.232, 0.178, 0.10),
            (0.130, 0.241, 0.186, 0.10), (0.072, 0.248, 0.191, 0.10), (0.090, 0.200, 0.145, 0.04)]
    f.add('robe', 'paint-cloth', k.loft([k.oval(y, rx, rz, 18, fold, -0.012, 0.92, 0.022 if y < 0.3 else 0, 0.05) for y, rx, rz, fold in robe], caps=(False, True)))
    tunic = [(0.95, 0.150, 0.110, 0.0), (0.86, 0.172, 0.130, 0.04), (0.560, 0.214, 0.168, 0.09),
             (0.555, 0.223, 0.176, 0.09), (0.500, 0.229, 0.182, 0.09), (0.520, 0.19, 0.142, 0.04)]
    f.add('tunic', 'paint-cloth', k.loft([k.oval(y, rx, rz, 20, fold, 0, 0.92, 0, 0.05) for y, rx, rz, fold in tunic], caps=(False, True)))


def arm(f):
    sx, sy, sz = SHOULDER
    ex, ey, ez = ELBOW
    # The sleeve: a rounded shoulder that slopes off the torso, a hem turned up at the edge.
    sleeve = k.tube([(sx - 0.034, sy + 0.030, 0), (sx - 0.002, sy + 0.015, 0), (sx + 0.018, sy - 0.034, 0), (sx + 0.038, sy - 0.160, 0), (sx + 0.039, sy - 0.163, 0),
                     (sx + 0.047, sy - 0.195, 0), (sx + 0.044, sy - 0.178, 0)],
                    [0.026, 0.056, 0.067, 0.063, 0.069, 0.071, 0.050], 7)
    f.pair(('armL', 'armR'), 'paint-cloth', sleeve)
    f.pair(('armL', 'armR'), 'paint-skin', k.tube([(sx + 0.03, sy - 0.12, 0), (ex, ey, ez), (ex, ey - 0.024, ez)], [0.044, 0.040, 0.026], 6, caps=(False, True)))
    fore = ('forearmL', 'forearmR')
    f.pair(fore, 'paint-skin', k.tube([(ex, ey + 0.026, 0), (ex, ey, 0), (ex + 0.004, ey - 0.075, 0), (ex + 0.006, ey - 0.225, 0.006)],
                                      [0.024, 0.039, 0.044, 0.029], 7, caps=(True, False)))
    # The hand: a palm, the fingers as one mitten bent in at the knuckles, and a thumb in front, round
    # a gap a handle fits.
    px, py, pz = PALM
    f.pair(fore, 'paint-skin', k.hull([(px + 0.017, py + 0.056, pz - 0.022), (px - 0.016, py + 0.056, pz - 0.022), (px + 0.017, py + 0.056, pz + 0.020), (px - 0.016, py + 0.056, pz + 0.020),
                                       (px + 0.028, py + 0.008, pz - 0.039), (px - 0.010, py + 0.010, pz - 0.037), (px + 0.028, py + 0.008, pz + 0.038), (px - 0.010, py + 0.010, pz + 0.036),
                                       (px + 0.027, py - 0.034, pz - 0.037), (px - 0.003, py - 0.030, pz - 0.035), (px + 0.027, py - 0.034, pz + 0.037), (px - 0.003, py - 0.030, pz + 0.035)]))
    f.pair(fore, 'paint-skin', k.hull([(px + 0.026, py - 0.030, pz - 0.035), (px + 0.026, py - 0.030, pz + 0.035), (px - 0.002, py - 0.030, pz - 0.034), (px - 0.002, py - 0.030, pz + 0.034),
                                       (px + 0.014, py - 0.076, pz - 0.032), (px + 0.014, py - 0.076, pz + 0.031), (px - 0.022, py - 0.092, pz - 0.022), (px - 0.022, py - 0.092, pz + 0.020),
                                       (px - 0.030, py - 0.074, pz - 0.022), (px - 0.030, py - 0.074, pz + 0.020)]))
    f.pair(fore, 'paint-skin', k.tube([(px + 0.004, py + 0.032, pz + 0.024), (px - 0.006, py - 0.002, pz + 0.052), (px - 0.020, py - 0.038, pz + 0.050)],
                                      [0.015, 0.0165, 0.010], 5, caps=(False, True)))


def leg(f):
    hx, hy, _ = HIP
    kx, ky, _ = KNEE
    legs, shins = ('legL', 'legR'), ('shinL', 'shinR')
    # The tunic's cloth over the thigh, wide enough that the two meet: seated, they read as one skirt
    # drawn over the lap, its hem at the knees. Standing, they are inside the tunic or the robe.
    rows = [(hy + 0.076, 0.040, 0.040, 0), (hy + 0.022, 0.074, 0.080, 0), (ky + 0.072, 0.090, 0.086, 0.035), (ky + 0.070, 0.096, 0.092, 0.035), (ky + 0.030, 0.097, 0.094, 0.035), (ky + 0.046, 0.060, 0.060, 0)]
    f.pair(legs, 'paint-cloth', shift(k.loft([k.oval(y, rx, rz, 8, fold, 0, 0.72) for y, rx, rz, fold in rows]), hx - 0.004))
    f.pair(legs, 'paint-skin', k.tube([(hx, ky + 0.09, 0), (kx, ky, 0.0), (kx, ky - 0.028, 0)], [0.054, 0.052, 0.034], 6, caps=(False, True)))
    f.pair(shins, 'paint-skin', k.tube([(kx, ky + 0.034, 0.0), (kx, ky, 0.004), (kx, ky - 0.10, -0.010), (kx, ky - 0.30, -0.004), (kx, ky - 0.42, 0.002)],
                                       [0.032, 0.0525, (0.051, 0.055), 0.035, 0.039], 7, caps=(True, False)))
    # The foot: an instep that falls to the toes, a big toe apart from the rest, a sandal under it.
    f.pair(shins, 'paint-skin', k.hull([(kx - 0.030, 0.014, -0.058), (kx + 0.030, 0.014, -0.058), (kx - 0.027, 0.066, -0.050), (kx + 0.027, 0.066, -0.050), (kx - 0.025, 0.090, 0.024), (kx + 0.023, 0.090, 0.022),
                                        (kx - 0.036, 0.014, 0.115), (kx + 0.046, 0.014, 0.095), (kx - 0.032, 0.044, 0.112), (kx + 0.040, 0.038, 0.092)]))
    f.pair(shins, 'paint-skin', k.hull([(kx - 0.036, 0.015, 0.10), (kx - 0.008, 0.015, 0.10), (kx - 0.034, 0.043, 0.10), (kx - 0.009, 0.043, 0.10), (kx - 0.035, 0.015, 0.164), (kx - 0.009, 0.015, 0.166), (kx - 0.032, 0.036, 0.158), (kx - 0.010, 0.036, 0.160)]))
    f.pair(shins, 'paint-skin', k.hull([(kx - 0.003, 0.015, 0.09), (kx + 0.044, 0.015, 0.085), (kx - 0.003, 0.036, 0.09), (kx + 0.042, 0.032, 0.085), (kx - 0.002, 0.015, 0.156), (kx + 0.040, 0.015, 0.128), (kx - 0.002, 0.030, 0.153), (kx + 0.037, 0.027, 0.125)]))
    sole = [(-0.036, -0.066), (0.036, -0.066), (0.050, 0.08), (0.049, 0.128), (0.010, 0.170), (-0.036, 0.176), (-0.042, 0.10)]
    f.pair(shins, 'paint-shoe', k.loft([[k.Vector((kx + x, y, z)) for x, z in sole] for y in (0.0, 0.016)]))
    f.pair(shins, 'paint-shoe', k.hull([(kx - 0.042, 0.010, 0.074), (kx + 0.050, 0.010, 0.060), (kx - 0.042, 0.010, 0.100), (kx + 0.052, 0.010, 0.086), (kx - 0.030, 0.066, 0.072), (kx + 0.030, 0.065, 0.062), (kx - 0.031, 0.056, 0.098), (kx + 0.036, 0.050, 0.088)]))
    f.pair(shins, 'paint-shoe', k.tube([(kx, 0.093, 0.0), (kx, 0.115, 0.0)], [0.0455, 0.0445], 6))
    f.pair(shins, 'paint-shoe', k.hull([(kx - 0.036, 0.012, -0.066), (kx + 0.036, 0.012, -0.066), (kx - 0.036, 0.012, -0.03), (kx + 0.036, 0.012, -0.03), (kx - 0.030, 0.105, -0.046), (kx + 0.030, 0.105, -0.046), (kx - 0.032, 0.06, -0.030), (kx + 0.032, 0.06, -0.030)]))


def shift(bm, x):
    return k.kit.move(bm, x)


def drape(f):
    # The toga: up from the left hip round the back, under the right arm, across the chest, over the
    # left shoulder and down the back; a second fold hangs in front of the left arm; the swag crosses
    # the hips.
    f.add('drape', 'paint-drape', k.ribbon([
        ((0.12, 0.975, -0.148), (0.4, 0, -1), 0.14), ((-0.125, 0.93, -0.132), (-0.7, 0, -0.8), 0.16), ((-0.196, 0.945, -0.01), (-1, 0, 0), 0.165),
        ((-0.150, 1.02, 0.112), (-0.7, 0, 0.75), 0.175), ((-0.045, 1.12, 0.150), (-0.15, 0, 1), 0.185), ((0.060, 1.245, 0.150), (0.12, 0.08, 1), 0.18), ((0.128, 1.350, 0.116), (0.18, 0.55, 0.8), 0.165),
        ((0.150, 1.412, 0.022), (0.22, 1, 0.1), 0.15), ((0.150, 1.372, -0.090), (0.2, 0.65, -0.8), 0.155), ((0.142, 1.18, -0.152), (0.15, 0.05, -1), 0.17), ((0.150, 0.56, -0.205), (0.2, 0, -1), 0.21)],
        5, 0.022, 0.008))
    f.add('drape', 'paint-drape', k.ribbon([
        ((0.158, 1.385, 0.075), (0.25, 0.8, 0.6), 0.10), ((0.168, 1.315, 0.135), (0.3, 0.25, 1), 0.115), ((0.160, 1.15, 0.160), (0.25, 0, 1), 0.125), ((0.150, 0.96, 0.168), (0.2, 0, 1), 0.13), ((0.146, 0.74, 0.196), (0.2, 0, 1), 0.14)],
        5, 0.024, 0.008))
    f.add('drape', 'paint-drape', k.ribbon([
        ((-0.192, 0.955, 0.0), (-1, 0, 0.1), 0.10), ((-0.152, 0.895, 0.110), (-0.7, 0, 0.8), 0.12), ((-0.05, 0.835, 0.168), (-0.2, 0, 1), 0.14), ((0.06, 0.850, 0.176), (0.15, 0, 1), 0.14), ((0.142, 0.935, 0.150), (0.6, 0, 0.8), 0.12), ((0.178, 1.05, 0.092), (0.9, 0.1, 0.5), 0.08)],
        5, 0.022, 0.007))


def build(f):
    f.node('pelvis', None, (0, 0.88, 0))
    f.node('torso', 'pelvis', (0, 0.98, 0))
    f.node('neck', 'torso', (0, 1.445, 0.004))
    for side, s in (('L', 1), ('R', -1)):
        f.node('arm' + side, 'torso', (s * SHOULDER[0], *SHOULDER[1:]))
        f.node('forearm' + side, 'arm' + side, (s * ELBOW[0], *ELBOW[1:]))
        f.node('grip' + side, 'forearm' + side, (s * (PALM[0] - 0.016), PALM[1] - 0.030, PALM[2] + 0.004))
        f.node('leg' + side, 'pelvis', (s * HIP[0], *HIP[1:]))
        f.node('shin' + side, 'leg' + side, (s * KNEE[0], *KNEE[1:]))
    f.node('robe', 'pelvis', (0, 0.93, 0))
    f.node('tunic', 'pelvis', (0, 0.93, 0))
    f.node('drape', 'torso', (0, 0.98, 0))
    for part in (torso, pelvis, skirts, arm, leg, drape):
        part(f)
    for side in 'LR':
        f.nodes['grip' + side]['turn'] = math.radians(120)  # about x: a handle's +y runs forward, a third off the forearm's line


if __name__ == '__main__':
    k.run('biped', build, 2500, near={'torso': ['pelvis'], 'pelvis': ['torso'], 'drape': ['torso'], 'robe': ['torso'], 'tunic': ['torso'],
                                      'legL': [], 'legR': []}, reach=0.10)
