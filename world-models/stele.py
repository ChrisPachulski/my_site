# The stele before the stair (station resume, src/world/stations/resume.js): a marble block in the form of a Roman altar.
# A plinth and base moulding, a crown with a bolster at each end, and a raised ogee frame round the inscription. The
# words are the station's face, 2 mm before the block's front inside the frame.
#
# The station's measures: the block 2.1 x 0.95 x 0.42, centred, its front at z = 0.21.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                 # noqa: E402
import kit                                                  # noqa: E402
import math                                                 # noqa: E402

W, H, D = 2.1, 0.95, 0.42


def bolster(leaves=10):
    """A roll about z tied at its middle by a corded band: from the band out to each end two rings of leaves, the inner over the outer's feet."""
    half = [(0.000, 0.062, 0), (0.014, 0.062, 0), (0.019, 0.055, 0), (0.024, 0.053, 0)]
    for k in range(2):
        z = 0.026 + 0.088 * k
        half += [(z + 0.030, 0.0595, 0), (z + 0.081, 0.0625, 1), (z + 0.086, 0.0575, 2)]
    half += [(0.206, 0.057, 0), (0.210, 0.066, 0), (0.230, 0.066, 0), (0.236, 0.061, 0)]
    line = [(-z, r, tip) for z, r, tip in reversed(half[1:])] + half
    n = 2 * leaves
    bm = bmesh.new()
    rows = []
    for z, r, tip in line:
        ring = []
        for i in range(n):
            a = math.tau * i / n
            on = (i + (1 if tip and abs(z) > 0.15 else 0)) % 2 == 0
            back = 0.0 if not tip or on else 0.018 * (1 if z > 0 else -1)          # between two leaves the edge runs back
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z - back)))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            bm.faces.new((a[i], a[k], b[k], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return bm


def build(prop):
    prop.fold('main', 'xz')
    prop.fold('front', 'x')
    prop.add('marble', kit.block(-W / 2, W / 2, 0.05, 0.93, -D / 2, D / 2, bevel=0.003), dice_to=0.35)
    prop.add('marble', kit.block(-W / 2 - 0.088, W / 2 + 0.088, -0.004, 0.056, -D / 2 - 0.088, D / 2 + 0.088, bevel=0.006), dice_to=0.5)
    prop.add('marble', kit.ring(kit.prof((0.078, 0.050), (0.078, 0.060), ('v', 0.052, 0.084), (0.046, 0.084), (0.046, 0.090), ('h', 0.008, 0.112), (0.008, 0.117), (0.002, 0.117)), W, D))
    prop.add('marble', kit.ring(kit.prof((0.002, 0.872), (0.007, 0.872), (0.007, 0.880), ('v', 0.030, 0.906), (0.034, 0.906), (0.034, 0.912), ('h', 0.050, 0.926), (0.050, 0.944)), W, D))
    prop.add('marble', kit.block(-W / 2 - 0.046, W / 2 + 0.046, 0.92, 0.954, -D / 2 - 0.046, D / 2 + 0.046, bevel=0.004), dice_to=0.5)
    # The bolsters (pulvini): a roll of leaves with a cord round its middle and a flower on each end, and the low bed between them.
    prop.add('marble', kit.block(-W / 2 + 0.10, W / 2 - 0.10, 0.945, 0.970, -D / 2 + 0.012, D / 2 - 0.012, bevel=0.005), dice_to=0.5)
    # Each lies in a bed of its own, let a few millimetres into it.
    for s in (-1, 1):
        x = s * (W / 2 - 0.045)
        prop.add('marble', kit.block(x - 0.072, x + 0.072, 0.946, 0.9595, -D / 2 - 0.012, D / 2 + 0.012, bevel=0), dice_to=0.06)
        prop.add('marble', kit.move(bolster(), x, 1.013, 0), smooth=66)
        for z, way in ((0.2365, 0), (-0.2365, 180)):
            prop.add('marble', kit.move(kit.turn(kit.flower(0.048, 0.0, 0.015, 6), 'y', way), x, 1.013, z), smooth=66)
            prop.add('marble', kit.boss(0.010, 0.017, (x, 1.013, z), 'z' if way == 0 else '-z', n=8))
    prop.add('marble', kit.ring(kit.prof((-0.002, 0.003), (-0.002, 0.007), ('h', 0.020, 0.016), (0.024, 0.016), (0.024, 0.022), (0.036, 0.022), (0.040, 0.018), (0.040, 0.003)), W - 0.16, 0.690, plane='xy', at=(0, 0.495, D / 2)), 'front')


if __name__ == '__main__':
    kit.run('stele', build, views={'front': ((0.9, 1.1, 2.2), (0, 0.45, 0), 45), 'end': ((1.9, 1.3, 1.1), (0.9, 0.7, 0), 40)}, shade={'reach': 0.09})
