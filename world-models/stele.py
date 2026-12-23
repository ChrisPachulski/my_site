# The stele before the stair (station resume, src/world/stations/resume.js): a marble block in the form of a Roman altar.
# A plinth and base moulding, a crown with a bolster at each end, and a raised ogee frame round the inscription. The
# words are the station's face, 2 mm before the block's front inside the frame.
#
# The station's measures: the block 2.1 x 0.95 x 0.42, centred, its front at z = 0.21.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

W, H, D = 2.1, 0.95, 0.42


def build(prop):
    prop.fold('main', 'xz')
    prop.fold('front', 'x')
    prop.add('marble', kit.block(-W / 2, W / 2, 0.05, 0.93, -D / 2, D / 2, bevel=0.003), dice_to=0.35)
    prop.add('marble', kit.block(-W / 2 - 0.088, W / 2 + 0.088, -0.004, 0.056, -D / 2 - 0.088, D / 2 + 0.088, bevel=0.006), dice_to=0.5)
    prop.add('marble', kit.ring(kit.prof((0.078, 0.050), (0.078, 0.060), ('v', 0.052, 0.084), (0.046, 0.084), (0.046, 0.090), ('h', 0.008, 0.112), (0.008, 0.117), (0.002, 0.117)), W, D))
    prop.add('marble', kit.ring(kit.prof((0.002, 0.872), (0.007, 0.872), (0.007, 0.880), ('v', 0.030, 0.906), (0.034, 0.906), (0.034, 0.912), ('h', 0.050, 0.926), (0.050, 0.944)), W, D))
    prop.add('marble', kit.block(-W / 2 - 0.046, W / 2 + 0.046, 0.92, 0.954, -D / 2 - 0.046, D / 2 + 0.046, bevel=0.004), dice_to=0.5)
    # The bolsters: a waisted roll with a band round its middle and a rosette on each end, and the low bed between them.
    prop.add('marble', kit.block(-W / 2 + 0.10, W / 2 - 0.10, 0.945, 0.970, -D / 2 + 0.012, D / 2 - 0.012, bevel=0.005), dice_to=0.5)
    for s in (-1, 1):
        roll = kit.turned(kit.prof((0.046, -0.236), (0.052, -0.230), (0.052, -0.200), (0.040, -0.120), (0.036, -0.036), (0.044, -0.030), (0.044, 0.030), (0.036, 0.036), (0.040, 0.120), (0.052, 0.200), (0.052, 0.230), (0.046, 0.236)), 20)
        prop.add('marble', kit.move(kit.turn(roll, 'x', 90), s * (W / 2 - 0.045), 0.998, 0))
        for z, way in ((0.235, 'z'), (-0.235, '-z')):
            prop.add('marble', kit.boss(0.030, 0.012, (s * (W / 2 - 0.045), 0.998, z), way, n=12, waist=1))
    prop.add('marble', kit.ring(kit.prof((-0.002, 0.003), (-0.002, 0.007), ('h', 0.020, 0.016), (0.024, 0.016), (0.024, 0.022), (0.036, 0.022), (0.040, 0.018), (0.040, 0.003)), W - 0.16, 0.690, plane='xy', at=(0, 0.495, D / 2)), 'front')


if __name__ == '__main__':
    kit.run('stele', build, views={'front': ((0.9, 1.1, 2.2), (0, 0.45, 0), 45), 'end': ((1.9, 1.3, 1.1), (0.9, 0.7, 0), 40)}, shade={'reach': 0.16})
