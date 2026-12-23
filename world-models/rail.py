# What the broadside hangs from (station writing, src/world/stations/writing.js): a brass rod with turned finials on two
# scroll brackets, four clips, and over it a picture lamp, a rolled hood on two swan-necked arms from a wall plate. The
# sheet and the lamp's lit strip are the station's.
#
# In the bay's frame but for z: the sheet hangs at z = 0, the wall is at z = -0.22.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402
import math                                                 # noqa: E402

WALL = -0.22
ROD = 3.51                                                  # the rod's height
LAMP = 3.75                                                 # the lamp's axis, 0.30 before the sheet
HOOD = 0.75                                                 # half its length


def lying(profile, x, y, z, side=1, segments=16):
    """prof() of (radius, along) turned about the x axis from x outward."""
    return kit.move(kit.turn(kit.turned(profile, segments), 'z', -90 * side), x, y, z)


def build(prop):
    prop.fold('main', 'x')
    prop.add('brass', lying([(0.019, -1.36), (0.019, 1.36)], 0, ROD, 0, 1, 14), grain='x')
    for s in (-1, 1):
        prop.add('brass', lying(kit.prof((0.019, -0.004), (0.029, 0), (0.029, 0.010), (0.021, 0.016), ('t', 0.021, 0.030, 0.006), ('v', 0.044, 0.062), ('h', 0.010, 0.102), (0.013, 0.108), ('t', 0.006, 0.128, 0.009)), s * 1.352, ROD, 0, s, 18))
        # The bracket: a rose on the wall, a scroll up to a cradle round the rod.
        x = s * 1.25
        prop.add('brass', kit.boss(0.052, 0.022, (x, ROD - 0.055, WALL), 'z', n=18, waist=1))
        arm = kit.spline([(x, ROD - 0.055, WALL + 0.012), (x, ROD - 0.072, WALL + 0.070), (x, ROD - 0.062, WALL + 0.140), (x, ROD - 0.028, WALL + 0.186), (x, ROD - 0.005, WALL + 0.199)], 3)
        prop.add('brass', kit.sweep(arm, kit.circle(0.0105, 8), [1.25 - 0.033 * i for i in range(13)], side=(1, 0, 0)))
        curl = kit.spline([(x, ROD - 0.068, WALL + 0.075), (x, ROD - 0.100, WALL + 0.085), (x, ROD - 0.112, WALL + 0.055), (x, ROD - 0.094, WALL + 0.036), (x, ROD - 0.082, WALL + 0.050)], 3)
        prop.add('brass', kit.sweep(curl, kit.circle(0.0075, 6), [1 - 0.045 * i for i in range(13)], side=(1, 0, 0)))
        prop.add('brass', lying(kit.prof((0.020, -0.017), (0.031, -0.014), (0.031, -0.007), ('t', 0.031, 0.007, 0.004), (0.031, 0.014), (0.020, 0.017)), x, ROD, 0, 1, 18))
    for x in (-0.95, -0.32, 0.32, 0.95):
        prop.add('bronze', lying(kit.prof((0.020, -0.019), (0.0265, -0.017), (0.0265, 0.017), (0.020, 0.019)), x, ROD, 0, 1, 14))
        jaw = [(0.006, ROD - 0.018), (0.020, ROD - 0.024), (0.026, ROD - 0.060), (0.022, ROD - 0.100), (0.015, ROD - 0.112), (0.0045, ROD - 0.108), (0.0045, ROD - 0.060)]
        prop.add('bronze', kit.move(kit.prism(jaw, 0.058, bevel=0.003, axis='x'), x=x))
        prop.add('brass', kit.boss(0.010, 0.009, (x, ROD - 0.066, 0.0255), 'z', n=8, waist=1))
    # The lamp.
    around = [math.radians(a) for a in range(-12, 193, 17)]
    section = [(0.076 * math.cos(a), -0.076 * math.sin(a)) for a in around] + [(0.071 * math.cos(a), -0.071 * math.sin(a)) for a in reversed(around)]
    prop.add('brass', kit.sweep([(-HOOD, LAMP, 0.30), (0, LAMP, 0.30), (HOOD, LAMP, 0.30)], section, side=(0, 0, 1)), grain='x')
    for s in (-1, 1):
        cap = [(0.081 * math.cos(a), 0.081 * math.sin(a)) for a in around]
        prop.add('brass', kit.move(kit.prism(cap, 0.014, bevel=0.003, axis='x'), s * HOOD, LAMP, 0.30))
        prop.add('bronze', kit.boss(0.016, 0.012, (s * (HOOD + 0.006), LAMP + 0.036, 0.30), 'x' if s > 0 else '-x', n=10, waist=1))
        for z in (-1, 1):
            prop.add('brass', lying([(0.0050, 0), (0.0050, 2 * HOOD)], -HOOD, LAMP - 0.016, 0.30 + z * 0.0735, 1, 6))
        x = s * 0.45
        neck = kit.spline([(x, LAMP + 0.060, WALL + 0.010), (x, LAMP + 0.062, WALL + 0.090), (x, LAMP + 0.100, WALL + 0.230), (x, LAMP + 0.118, WALL + 0.370), (x, LAMP + 0.108, WALL + 0.470), (x, LAMP + 0.070, 0.300)], 3)
        prop.add('brass', kit.sweep(neck, kit.circle(0.0095, 8), side=(1, 0, 0)))
        prop.add('brass', kit.boss(0.040, 0.020, (x, LAMP + 0.060, WALL + 0.010), 'z', n=16, waist=1))
        prop.add('bronze', kit.move(kit.turned(kit.prof((0.022, 0), (0.022, 0.006), ('t', 0.013, 0.024, 0.004), (0.010, 0.028)), 12), x, LAMP + 0.072, 0.300))
    prop.add('brass', kit.block(-0.53, 0.53, LAMP + 0.034, LAMP + 0.086, WALL - 0.004, WALL + 0.014, bevel=0.005))


if __name__ == '__main__':
    kit.run('rail', build,
            views={'all': ((0.9, 3.9, 1.5), (0.5, 3.62, 0), 50), 'end': ((1.5, 3.4, 0.7), (1.25, 3.5, -0.05), 40), 'lamp': ((1.2, 3.55, 0.9), (0.6, 3.75, 0.2), 45)},
            shade={'reach': 0.1, 'ground': None})
