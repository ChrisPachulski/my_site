# The small folk's head (the watcher at the tavern, the smith's apprentice): dish ears, a long nose.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

SKULL = [(-0.105, 0.060, 0.070, 0.200), (-0.060, 0.104, 0.026, 0.245), (0.0, 0.118, 0.008, 0.256), (0.060, 0.098, 0.014, 0.222), (0.115, 0.062, 0.030, 0.160), (0.170, 0.032, 0.046, 0.112), (0.188, 0.018, 0.056, 0.098)]


def build(f):
    k.scruff(f, 0.074)
    f.add('head', ['paint-fur', 'paint-fur2'], k.loft([k.sec(z, w, lo, hi, 0.55, 0.55) for z, w, lo, hi in SKULL], k.mirrored(lambda i, c: int(c >= 3 and i >= 2))))
    f.add('head', 'paint-dark', k.bead((0.019, 0.017, 0.016), (0, 0.082, 0.194), 8, 4))
    f.add('head', 'paint-horn', k.kit.box(0.019, 0.026, 0.008, (0, 0.036, 0.158), 0.003))
    f.add('head', 'paint-fur2', k.hull(k.both([(0.034, 0.036, 0.09), (0.020, 0.012, 0.085), (0.012, 0.040, 0.150), (0.010, 0.024, 0.142)])))
    k.eyes(f, 'head', (0.0790, 0.150, 0.092), (0.80, 0.24, 0.62), 0.0235, 0.0245, socket=1.2)
    f.pair('head', 'paint-fur', k.hull([(0.034, 0.200, 0.092), (0.040, 0.216, 0.070), (0.066, 0.186, 0.110), (0.084, 0.202, 0.088), (0.102, 0.184, 0.062), (0.098, 0.204, 0.046), (0.06, 0.21, 0.05)]))
    # Whiskers as three short tufts a side.
    for y, z, tip in ((0.094, 0.140, (0.112, 0.112, 0.128)), (0.080, 0.136, (0.116, 0.078, 0.118)), (0.066, 0.130, (0.102, 0.046, 0.112))):
        f.pair('head', 'paint-fur2', k.tube([(0.034, y, z), tip], [0.0045, 0], 4))
    ring = [(0.084 * k.math.cos(k.kit.TAU * (i + 0.5) / 12), 0.074 + 0.088 * k.math.sin(k.kit.TAU * (i + 0.5) / 12)) for i in range(12)]
    k.ear(f, 'head', ring, (0.084, 0.216, -0.030), -8, 20, -30, 0.024, small=0.74, drop=0.018)
    f.add('head', 'paint-fur', k.fin(0.050, -0.02, 0.222, 0.246, (0.290, 0.024), 0.030))


def tail(f):
    pts = [(0, -0.02, -0.105), (0.0, -0.14, -0.200), (0.03, -0.330, -0.330), (0.10, -0.470, -0.500), (0.21, -0.520, -0.640), (0.330, -0.440, -0.700), (0.390, -0.330, -0.690)]
    f.add('tail', 'paint-fur2', k.tube(pts, [0.024, 0.021, 0.019, 0.016, 0.013, 0.010, 0], 6))


if __name__ == '__main__':
    k.head_run('head-mouse', build, ((0, -0.02, -0.12), tail), 1.24)
