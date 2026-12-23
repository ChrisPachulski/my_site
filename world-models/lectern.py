# The study's lectern and its book (station about, src/world/stations/about.js): a six-sided oak pedestal, a framed panel
# in every side, on a stepped foot; a bracket; the sloping desk with a moulded edge and the ledge the book stands on;
# the open book's boards, bronze corners, page blocks and ribbon. The pages with their words are the station's.
#
# Parts, each in the frame the station gives it: 'stand' on the floor under the desk's middle; 'desk' in the desk's own frame
# (x across, y out of its face, z down its slope); 'ribbon' with it; 'left' and
# 'right', a half of the book each, its spine at x = 0.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402
import math                                                 # noqa: E402

DESK_Y, TILT = 1.38, math.radians(60)                       # the desk's middle and its slope (about.js)
PAGE_W, PAGE_D = 0.6, 0.86
FLAT = math.cos(math.radians(30))                           # a hexagon's side is this much nearer than its corner


def slope(z, y):
    """A spot on the desk (z down it, y out of it) as (z, y) in the stand's frame."""
    return (y * math.sin(TILT) + z * math.cos(TILT), DESK_Y + y * math.cos(TILT) - z * math.sin(TILT))


def stand(prop):
    r = 0.212
    six = lambda p: kit.turn(kit.turned(p, 6), 'y', 30)      # noqa: E731  a side to the front
    prop.add('walnut', six(kit.prof((0.372, -0.004), (0.372, 0.046), ('v', 0.350, 0.068), (0.342, 0.068))), 'stand', grain='x', smooth=40)
    prop.add('lit-violet', six([(0.336, 0.064), (0.336, 0.076)]), 'stand')
    prop.add('walnut', six(kit.prof((0.330, 0.060), (0.330, 0.092), ('h', 0.246, 0.126), (0.246, 0.134), ('v', 0.226, 0.150), (0.200, 0.150))), 'stand', grain='x', smooth=40)
    prop.add('walnut', six([(r, 0.13), (r, 0.40), (r, 0.70), (r, 1.0)]), 'stand', grain='y', smooth=40)
    for k in range(6):
        for grain, side in kit.ring(kit.prof((0.022, 0.002), (0.022, 0.014), (0.004, 0.014), ('h', -0.014, 0.003), n=2), 0.128, 0.700, plane='xy', at=(0, 0.565, r * FLAT), sides=True):
            prop.add('walnut', kit.turn(side, 'y', 60 * k), 'stand', grain='y' if grain == 'y' else 'x')
        prop.add('bronze', kit.turn(kit.boss(0.024, 0.014, (0, 0.565, r * FLAT), 'z', n=10, waist=1), 'y', 60 * k), 'stand')
    prop.add('walnut', six(kit.prof((r + 0.002, 0.972), (r + 0.010, 0.972), (r + 0.010, 0.982), ('v', 0.262, 1.012), (0.268, 1.012), (0.268, 1.030), ('v', 0.236, 1.048), (0.160, 1.048))), 'stand', grain='x', smooth=40)
    under = -0.058
    outline = [(0.166, 1.040), slope(0.355, under), slope(0.330, under), slope(-0.30, under), slope(-0.34, under - 0.012), slope(-0.32, under - 0.05), slope(-0.10, under - 0.105), (-0.150, 1.200), (-0.140, 1.110), (-0.176, 1.040)]
    prop.add('walnut', kit.prism(outline, 0.150, bevel=0.006, axis='x'), 'stand', grain='y')
    prop.add('walnut', kit.prism([(z * 0.86 + 0.01 * (y < 1.06), y) for z, y in outline], 0.210, bevel=0.005, axis='x'), 'stand', grain='y')


def desk(prop):
    prop.add('walnut', kit.block(-0.66, 0.66, -0.056, -0.007, -0.46, 0.46, bevel=0), 'desk', grain='x')
    for s in (-1, 1):
        prop.add('walnut', kit.block(-0.71, 0.71, -0.030, 0, *sorted((s * 0.405, s * 0.5)), bevel=0.004), 'desk', grain='x', dice_to=0.5)
        prop.add('walnut', kit.block(*sorted((s * 0.625, s * 0.71)), -0.030, -0.0003, -0.4055, 0.4055, bevel=0.004), 'desk', grain='z', dice_to=0.4)
    for grain, side in kit.ring(kit.prof((-0.036, -0.060), (-0.030, -0.060), ('v', -0.010, -0.036), (-0.006, -0.036), (-0.006, -0.029)), 1.42, 1.0, sides=True):
        prop.add('walnut', side, 'desk', grain=grain)
    lip = [(0.480, -0.050), (0.516, -0.050), (0.530, -0.034), (0.530, -0.014), (0.518, 0.004), (0.516, 0.030), (0.524, 0.040), (0.524, 0.054), (0.514, 0.062), (0.496, 0.062), (0.486, 0.052), (0.482, 0.020)]
    prop.add('walnut', kit.prism(lip, 1.42, bevel=0.002, axis='x'), 'desk', grain='x', dice_to=0.5)
    for s in (-1, 1):
        cap = [(0.505 + (z - 0.505) * 1.09, 0.006 + (y - 0.006) * 1.05) for z, y in lip]
        prop.add('bronze', kit.move(kit.prism(cap, 0.050, bevel=0.0015, axis='x'), x=s * 0.6865), 'desk')
        prop.add('bronze', kit.boss(0.010, 0.006, (s * 0.6865, 0.047, 0.5265), 'z', n=8), 'desk')
    ribbon = [(0.010, 0.050, 0.34), (0.012, 0.0485, 0.42), (0.014, 0.060, 0.470), (0.016, 0.0665, 0.500), (0.018, 0.060, 0.531), (0.020, 0.030, 0.536), (0.024, -0.02, 0.540), (0.026, -0.085, 0.542), (0.030, -0.130, 0.541)]
    prop.add('cloth', kit.sweep(ribbon, kit.square(0.016, 0.0014), side=(1, 0, 0)), 'ribbon', grain='z')


def half(prop, s, part):
    prop.fold(part, 'z')
    x = lambda a, b: sorted((s * a, s * b))                  # noqa: E731
    edge = PAGE_W + 0.045
    prop.add('leather', kit.block(*x(-0.004, edge), 0.0005, 0.0145, -0.457, 0.457, bevel=0.003), part, dice_to=0.4)
    leaf = [(-0.002, 0.013), (0.626, 0.013), (0.620, 0.024), (0.613, 0.036), (0.607, 0.0445), (0.072, 0.0445), (0.040, 0.0405), (-0.002, 0.0330)]
    prop.add('paper', kit.prism([(s * a, b) for a, b in leaf], PAGE_D, bevel=0.0008), part, dice_to=0.4)
    for z in (-1, 1):
        corner = [(edge + 0.002, 0.459), (edge - 0.105, 0.459), (edge - 0.088, 0.438), (edge - 0.040, 0.424), (edge - 0.022, 0.400), (edge - 0.018, 0.352), (edge + 0.002, 0.336)]
        prop.add('bronze', kit.move(kit.prism([(s * a, z * b) for a, b in corner], 0.0195, bevel=0.0012, axis='y'), y=0.0075), part)
        prop.add('bronze', kit.block(*x(edge - 0.030, edge + 0.009), 0.002, 0.020, z * 0.200 - 0.022, z * 0.200 + 0.022, bevel=0.002), part)


def build(prop):
    prop.fold('stand', 'x')
    prop.fold('desk', 'x')
    stand(prop)
    desk(prop)
    half(prop, -1, 'left')
    half(prop, 1, 'right')
    prop.add('leather', kit.block(-0.030, 0.030, 0.0005, 0.024, -0.457, 0.457, bevel=0.002), 'desk', grain='z')


if __name__ == '__main__':
    kit.run('lectern', build,
            views={'stand': ((1.2, 1.2, 1.7), (0, 0.7, 0), 45, 'stand'), 'desk': ((0.7, 0.9, 1.3), (0.1, 0, 0.1), 45, 'desk'), 'book': ((0.9, 0.5, 0.9), (0.35, 0, 0.1), 40, 'right')},
            shade={'reach': 0.18, 'free': ('desk', 'left', 'right', 'ribbon')})
