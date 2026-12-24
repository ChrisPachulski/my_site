# The frame of the career graph over the door (station resume, src/world/stations/resume.js): a bronze moulding round the
# panel's curved face, a marble one outside it, a crown over it and bronze rosettes on the corners.
#
# Drawn on the rotunda's circle at bearing 0; the station turns it to the door's. The panel's face is at radius 12.0,
# 4.6 m along the arc, y 4.95 to 10.45; its words stand 0.12 inside its edge, and the frame laps 0.045 of that.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402
import math                                                 # noqa: E402

R, Y0, Y1 = 12.0, 4.95, 10.45
HALF = math.degrees(2.3 / R)


def deg(m):
    return math.degrees(m / R)


def build(prop):
    prop.fold('main', 'x')
    inner = [(0.05, -0.045), (-0.012, -0.045), (-0.020, -0.038), (-0.020, -0.026), (-0.030, -0.014), (-0.038, -0.008), (-0.038, 0.004), (0.05, 0.004)]
    outer = [(0.06, 0.000), (-0.026, 0.000), (-0.032, 0.010), (-0.052, 0.024), (-0.058, 0.032), (-0.058, 0.062), (-0.050, 0.070), (0.06, 0.070)]
    for kind, section, over in (('bronze', inner, 0.004), ('marble', outer, 0.070)):
        prop.add(kind, kit.arc_run([(R + a, Y1 + b) for a, b in section], -HALF - deg(over), HALF + deg(over), step=1.1))
        prop.add(kind, kit.arc_run([(R + a, Y0 - b) for a, b in section], -HALF - deg(over), HALF + deg(over), step=1.1))
        for s in (-1, 1):
            # An upright: the section stood on end at the panel's edge.
            b = math.radians(s * HALF)
            out, along = (math.sin(b), -math.cos(b)), (s * math.cos(b), s * math.sin(b))
            foot = [((R + a) * out[0] + c * along[0], (R + a) * out[1] + c * along[1]) for a, c in section]
            prop.add(kind, kit.move(kit.prism(foot, Y1 - Y0, bevel=0, axis='y'), y=(Y0 + Y1) / 2), grain='y', dice_to=0.9)
    crown = [(R + 0.06, Y1 + 0.068), (R - 0.050, Y1 + 0.068), (R - 0.060, Y1 + 0.080), (R - 0.084, Y1 + 0.100), (R - 0.092, Y1 + 0.110), (R - 0.092, Y1 + 0.130), (R - 0.084, Y1 + 0.136), (R + 0.06, Y1 + 0.136)]
    prop.add('marble', kit.arc_run(crown, -HALF - deg(0.105), HALF + deg(0.105), step=1.1))
    for s in (-1, 1):
        for y in (Y0 - 0.034, Y1 + 0.034):
            prop.add('bronze', kit.turn(kit.boss(0.030, 0.020, (0, y, -(R - 0.058)), 'z', n=14, waist=1), 'y', -s * (HALF + deg(0.034))))


if __name__ == '__main__':
    kit.run('graph', build,
            views={'front': ((0.0, 7.0, -4.5), (0.0, 7.7, -12), 50), 'corner': ((2.4, 9.6, -10.6), (2.2, 10.3, -11.8), 45)},
            shade={'reach': 0.15, 'ground': None})
