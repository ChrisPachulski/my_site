# A commit plaque's mount on the helical gallery (station resume, src/world/stations/resume.js, used once per landing):
# the marble body on the landing's inner edge, a bronze frame round its room face between two turned bronze posts with a
# drop at the foot of each, a moulded coping with a bronze collar for the commit's node, and a moulded foot with the
# room's violet hairline along its lip. The words are the station's two faces, 4 mm proud of the body inside the frame.
#
# Drawn where it stands on the rotunda's circle: centred on bearing 0 (north, -z), radius about 10.8 m, y from the
# landing's top. The station turns each copy to its landing. What the frame laps of the room face, 0.061 m at its head
# and its foot, is what resume.js keeps the words clear of (insetRoom).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402
import math                                                 # noqa: E402

RF = 10.85 - 0.05                                           # the room face (the gallery's landingInner less 5 cm)
RB = 10.85 + 0.08                                           # the landing face
HALF = 9.5                                                  # degrees each side of the bearing
TOP, FOOT = 0.96, -0.62                                     # over the landing (the rail less 4 cm), under it
GAP = 0.004                                                 # the station's faces stand this far off the body


def deg(m, r=RF):
    return math.degrees(m / r)


def lap(y, way, wide=0.060):
    """The frame's section at height y, its opening's side toward way: a fillet, an ogee, a flat, 35 mm proud at the opening."""
    p = [(0.020, 0.0), (-0.012, 0.0), (-0.016, 0.004), (-0.017, 0.022), (-0.024, 0.030), (-0.032, 0.036), (-0.035, 0.042), (-0.035, wide), (0.020, wide)]
    return [(RF + a, y + way * b) for a, b in p]


def build(prop):
    prop.fold('main', 'x')
    edge = HALF + deg(0.015)
    prop.add('marble', kit.arc(RF + GAP, RB - GAP, -HALF - deg(0.02), HALF + deg(0.02), FOOT - 0.01, TOP, step=1.0))
    prop.add('bronze', kit.arc_run(lap(TOP, -1), -edge, edge, step=1.0))
    prop.add('bronze', kit.arc_run(lap(FOOT, 1), -edge, edge, step=1.0))
    for s in (-1, 1):
        b = math.radians(s * (edge - deg(0.026)))
        x, z = math.sin(b) * (RF - 0.006), -math.cos(b) * (RF - 0.006)
        post = kit.prof((0.030, FOOT + 0.002), (0.034, FOOT + 0.006), (0.034, FOOT + 0.050), ('t', 0.032, FOOT + 0.090, 0.006), (0.0235, FOOT + 0.100), (0.0215, 0.14), (0.030, 0.15), ('t', 0.030, 0.19, 0.006), (0.0215, 0.20), (0.0235, TOP - 0.100), ('t', 0.032, TOP - 0.060, 0.006), (0.034, TOP - 0.050), (0.034, TOP - 0.002), n=2)
        prop.add('bronze', kit.move(kit.turned(post, 12), x, 0, z), grain='y')
        drop = kit.prof((0.003, FOOT - 0.262), ('v', 0.022, FOOT - 0.236), ('h', 0.010, FOOT - 0.212), (0.012, FOOT - 0.204), ('v', 0.036, FOOT - 0.160), (0.036, FOOT - 0.146), (0.026, FOOT - 0.138), (0.030, FOOT - 0.096), n=3)
        prop.add('bronze', kit.move(kit.turned(drop, 12), x, 0, z))
    # The coping, the foot, the hairline.
    cope = [(RF - 0.020, TOP - 0.002), (RF - 0.030, TOP + 0.004), (RF - 0.044, TOP + 0.010), (RF - 0.050, TOP + 0.016), (RF - 0.050, TOP + 0.028), (RF - 0.044, TOP + 0.032), (RB + 0.010, TOP + 0.032), (RB + 0.016, TOP + 0.026), (RB + 0.016, TOP + 0.010), (RB + 0.004, TOP - 0.004)]
    prop.add('marble', kit.arc_run(cope, -HALF - deg(0.055), HALF + deg(0.055), step=1.0))
    foot = [(RF - 0.030, FOOT - 0.100), (RF - 0.034, FOOT - 0.092), (RF - 0.036, FOOT - 0.076), (RF - 0.050, FOOT - 0.056), (RF - 0.056, FOOT - 0.050), (RF - 0.060, FOOT - 0.044), (RF - 0.060, FOOT - 0.002), (RF - 0.054, FOOT + 0.004), (RB - 0.01, FOOT + 0.004), (RB - 0.02, FOOT - 0.100)]
    prop.add('marble', kit.arc_run(foot, -HALF - deg(0.045), HALF + deg(0.045), step=1.0))
    # A bronze shoe laps each end of the foot, so the post, the foot and the drop read as one piece.
    shoe = [(RF - 0.020, FOOT - 0.106), (RF - 0.040, FOOT - 0.098), (RF - 0.043, FOOT - 0.076), (RF - 0.057, FOOT - 0.056), (RF - 0.067, FOOT - 0.046), (RF - 0.067, FOOT + 0.002), (RF - 0.058, FOOT + 0.010), (RB - 0.02, FOOT + 0.010), (RB - 0.02, FOOT - 0.106)]
    for s in (-1, 1):
        a, b = sorted((s * (HALF + deg(0.050)), s * (HALF - deg(0.055))))
        prop.add('bronze', kit.arc_run(shoe, a, b, step=1.0))
    prop.add('lit-violet', kit.arc(RF - 0.0665, RF - 0.0575, -HALF, HALF, FOOT - 0.020, FOOT - 0.006, step=1.0))
    # Two consoles carry it: a scroll from under the foot back and up to the landing's slab.
    scroll = [(10.842, -0.716), (10.842, -0.800), (10.856, -0.846), (10.892, -0.876), (10.936, -0.872), (10.966, -0.838), (10.972, -0.790), (10.996, -0.700), (11.050, -0.560), (11.130, -0.430), (11.240, -0.330), (11.340, -0.276), (11.392, -0.226), (11.392, -0.134), (10.920, -0.134), (10.920, -0.716)]
    for s in (-1, 1):
        prop.add('marble', kit.turn(kit.prism([(-r, y) for r, y in scroll], 0.170, bevel=0.007, axis='x'), 'y', -s * 6.2), grain='y')
    collar = kit.prof((0.075, TOP + 0.026), (0.108, TOP + 0.030), (0.108, TOP + 0.040), ('v', 0.092, TOP + 0.062), (0.080, TOP + 0.062))
    prop.add('bronze', kit.move(kit.turned(collar, 20), 0, 0, -(10.85 + 0.05)))


if __name__ == '__main__':
    kit.run('resume-plaque', build,
            views={'front': ((0.0, 0.2, -8.2), (0.0, 0.1, -10.8), 45), 'end': ((2.6, -0.8, -9.6), (1.6, 0.0, -10.6), 45)},
            shade={'reach': 0.15, 'ground': None})
