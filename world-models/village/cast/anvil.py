# The smith's anvil on its stump, the horn along +x, away from the smith
# (he stands off the -x end), with a bar across the face still hot at one end.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

TOP = 0.78                                                  # the face


def build(f):
    f.node('shell')
    # The stump: ten uneven sides, flared at the root, an iron band shrunk on.
    f.add('shell', 'paint-wood', k.loft([k.oval(y, r, r, 10, 0.03, 0, 1.0) for y, r in ((-0.01, 0.300), (0.06, 0.262), (0.24, 0.236), (0.50, 0.232), (0.515, 0.216))]))
    for y in (0.13, 0.435):
        r = 0.258 if y < 0.2 else 0.241
        f.add('shell', 'paint-iron', k.loft([k.oval(y + dy, r, r, 10, 0.03, 0, 1.0) for dy in (0, 0.038)]))
    b = k.kit.block
    f.add('shell', 'paint-iron', b(-0.170, 0.170, 0.512, 0.556, -0.115, 0.115, 0.010))
    waist = [(0.552, 0.135, 0.088), (0.590, 0.092, 0.058), (0.640, 0.092, 0.056), (0.680, 0.165, 0.070)]
    f.add('shell', 'paint-iron', k.loft([[k.Vector((x * w, y, z * d)) for x, z in ((1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6), (-1, -0.6), (-0.7, -1), (0.7, -1), (1, -0.6))] for y, w, d in waist]))
    f.add('shell', 'paint-iron', b(-0.215, 0.165, 0.676, TOP, -0.074, 0.074, 0.007))
    f.add('shell', 'paint-iron', b(0.160, 0.215, 0.690, TOP - 0.018, -0.062, 0.062, 0.006))
    horn = [(0.205, 0.056, 0.690, 0.760), (0.270, 0.050, 0.704, 0.760), (0.340, 0.036, 0.728, 0.762), (0.400, 0.016, 0.752, 0.768)]
    f.add('shell', 'paint-iron', k.loft([[k.Vector((x, lo + (hi - lo) * t, w * s)) for s, t in ((0.45, 1), (1, 0.72), (0.8, 0.25), (0, 0), (-0.8, 0.25), (-1, 0.72), (-0.45, 1))] for x, w, lo, hi in horn]))
    f.add('shell', 'paint-dark', b(-0.186, -0.160, TOP - 0.004, TOP + 0.0012, -0.013, 0.013, 0))
    # The bar being worked.
    bar = k.kit.box(0.030, 0.020, 0.200, (0, 0, 0.010), 0.004)
    f.add('shell', 'glow-ember', k.pose(bar, (-0.030, TOP + 0.0115, 0), 0, 24, 0))
    f.add('shell', 'paint-iron', k.pose(k.kit.box(0.026, 0.017, 0.200, (0, 0, -0.185), 0.004), (-0.030, TOP + 0.0110, 0), 0, 24, 0))


if __name__ == '__main__':
    k.run('anvil', build, 1200, {'quarter': ((1.2, 1.5, 1.8), (0, 0.45, 0), 38)}, reach=0.2, ground=True)
