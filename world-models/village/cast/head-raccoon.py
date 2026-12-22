# The banker after hours: a masked face, a fine pale muzzle, a ringed tail.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

SKULL = [(-0.112, 0.070, 0.062, 0.205), (-0.064, 0.122, 0.028, 0.250), (0.0, 0.136, 0.010, 0.258), (0.060, 0.116, 0.014, 0.232), (0.100, 0.076, 0.030, 0.178), (0.160, 0.042, 0.042, 0.122), (0.196, 0.026, 0.054, 0.104)]


def build(f):
    k.scruff(f, 0.080)

    def paint(i, c):
        if i >= 4:
            return 2 if c == 0 else 1                       # the muzzle: pale, a dark line down the nose
        if i >= 2:
            return 2 if c in (1, 2) else 0 if c == 0 else 1  # the mask
        return 0
    f.add('head', ['paint-fur', 'paint-fur2', 'paint-dark'], k.loft([k.sec(z, w, lo, hi, 0.42, 0.55, 0.64, 0.34) for z, w, lo, hi in SKULL], k.mirrored(paint)))
    f.add('head', 'paint-dark', k.bead((0.021, 0.018, 0.016), (0, 0.090, 0.200), 8, 4))
    f.add('head', 'paint-fur2', k.hull(k.both([(0.050, 0.036, 0.08), (0.034, 0.006, 0.07), (0.018, 0.046, 0.168), (0.014, 0.030, 0.160)])))
    k.eyes(f, 'head', (0.0760, 0.150, 0.0935), (0.68, 0.26, 0.74), 0.0190, 0.0185, socket=1.2)
    # White brows over the mask, and the mask's outer edge swept back into a pale ruff.
    f.pair('head', 'paint-fur2', k.hull([(0.026, 0.186, 0.100), (0.030, 0.212, 0.078), (0.070, 0.180, 0.104), (0.078, 0.208, 0.076), (0.124, 0.174, 0.046), (0.120, 0.194, 0.030), (0.052, 0.176, 0.112), (0.05, 0.19, 0.06)]))
    f.pair('head', 'paint-dark', k.hull([(0.104, 0.140, 0.066), (0.100, 0.092, 0.070), (0.134, 0.150, 0.000), (0.130, 0.084, 0.000), (0.160, 0.092, -0.022), (0.1, 0.12, 0.0)]))
    for y, tip in ((0.070, (0.166, 0.034, -0.024)), (0.036, (0.128, -0.022, -0.014))):
        f.pair('head', 'paint-fur2', k.hull([(0.092, y + 0.030, 0.056), (0.120, y + 0.030, -0.030), (0.076, y - 0.026, 0.050), (0.098, y - 0.026, -0.036), (0.114, y + 0.008, 0.030), tip]))
    k.ear(f, 'head', [(-0.042, 0), (0.042, 0), (0.046, 0.046), (0.028, 0.086), (0.004, 0.098), (-0.024, 0.086), (-0.044, 0.046)], (0.086, 0.220, -0.020), -6, 18, -22, 0.026, outer='paint-fur2', inner='paint-dark', small=0.72)


def tail(f):
    pts = [(0, -0.02, -0.105), (0, -0.070, -0.170), (0, -0.140, -0.240), (0.0, -0.200, -0.330), (0.0, -0.225, -0.425), (0.0, -0.205, -0.520), (0, -0.150, -0.600), (0, -0.070, -0.660), (0, 0.020, -0.690), (0, 0.090, -0.695)]
    f.add('tail', ['paint-fur', 'paint-dark'], k.tube(pts, [0.036, 0.056, 0.072, 0.078, 0.080, 0.080, 0.077, 0.070, 0.050, 0], 7, paint=lambda i, j: int(i in (2, 4, 6, 8))))


if __name__ == '__main__':
    k.head_run('head-raccoon', build, ((0, -0.02, -0.12), tail), 1.10)
