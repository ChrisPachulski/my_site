# The smith after hours: a low broad wedge, white, with a black band through each eye to the ear.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

SKULL = [(-0.125, 0.074, 0.055, 0.195), (-0.075, 0.128, 0.018, 0.240), (0.0, 0.144, -0.002, 0.250), (0.065, 0.120, 0.0, 0.222), (0.125, 0.082, 0.014, 0.166), (0.200, 0.053, 0.030, 0.124), (0.228, 0.042, 0.042, 0.112)]


def build(f):
    k.scruff(f, 0.092)
    stripe = {0: 1, 1: 2, 2: 1, 3: 1, 4: 0}
    f.add('head', ['paint-fur', 'paint-fur2', 'paint-dark'], k.loft([k.sec(z, w, lo, hi, 0.34, 0.6, 0.60, 0.30) for z, w, lo, hi in SKULL], k.mirrored(lambda i, c: (1 if c == 0 else 0) if i == 0 else 0 if (i == 1 and c > 2) else stripe[c])))
    f.add('head', 'paint-dark', k.hull(k.both([(0.030, 0.110, 0.222), (0.034, 0.094, 0.236), (0.026, 0.112, 0.244), (0.020, 0.076, 0.246), (0.026, 0.074, 0.228)])))
    # A dark jaw with a pale chin.
    f.add('head', 'paint-fur', k.hull(k.both([(0.070, 0.020, 0.06), (0.050, -0.020, 0.05), (0.036, 0.032, 0.200), (0.028, 0.006, 0.194)])))
    f.add('head', 'paint-dark', k.hull(k.both([(0.0440, 0.0325, 0.205), (0.0300, 0.0365, 0.2235), (0.0440, 0.0365, 0.205), (0.0300, 0.0405, 0.2235), (0.05, 0.0300, 0.150), (0.05, 0.0340, 0.150)])))
    k.eyes(f, 'head', (0.0800, 0.156, 0.107), (0.70, 0.42, 0.62), 0.0145, 0.0140, socket=1.3)
    f.pair('head', 'paint-dark', k.hull([(0.040, 0.196, 0.106), (0.044, 0.212, 0.080), (0.072, 0.172, 0.130), (0.090, 0.186, 0.110), (0.116, 0.170, 0.084), (0.114, 0.190, 0.062), (0.06, 0.2, 0.07)]))
    ring = [(0.040 * k.math.cos(k.kit.TAU * (i + 0.5) / 10), 0.030 + 0.042 * k.math.sin(k.kit.TAU * (i + 0.5) / 10)) for i in range(10)]
    k.ear(f, 'head', ring, (0.104, 0.186, -0.030), -4, 30, -44, 0.030, outer='paint-dark', small=0.62, drop=0.014)
    for y, tip in ((0.075, (0.176, 0.040, -0.040)), (0.040, (0.148, -0.026, -0.030))):
        f.pair('head', 'paint-fur2' if y > 0.05 else 'paint-fur', k.hull([(0.110, y + 0.045, 0.030), (0.126, y + 0.045, -0.060), (0.094, y - 0.030, 0.034), (0.108, y - 0.030, -0.060), (0.128, y + 0.01, 0.0), tip]))


def tail(f):
    f.add('tail', ['paint-fur', 'paint-fur2'], k.tube([(0, -0.01, -0.105), (0, -0.045, -0.170), (0, -0.105, -0.235), (0, -0.170, -0.275), (0, -0.225, -0.290)], [0.034, (0.052, 0.040), (0.060, 0.044), (0.046, 0.034), 0], 8, paint=lambda i, j: int(i >= 2)))


if __name__ == '__main__':
    k.head_run('head-badger', build, ((0, -0.02, -0.12), tail), 1.08)
