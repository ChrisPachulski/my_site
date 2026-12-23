# The proof cabinet and the things in it (station skills, src/world/stations/skills.js): an oak case with a cornice, a
# plinth, a bead round every opening and a bronze boss at every crossing; and what stands in its cubbies.
#
# Parts: 'case' in the bay's frame with the cabinet's front at z = 0; 'crate', a crate one metre on a side standing on
# y = 0, and 'monitor', a screen one metre wide on its stand, both scaled by the station; 'plate' and 'plateNight', a
# tile one metre square and deep about its middle, pale and dark; 'pole', the release flag's, at its own size.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

X, Y0, Y1, DEEP = 1.7, 0.3, 3.4, 0.44                       # CAB in skills.js
FR, COLS, ROWS = 0.07, 2, 3
CW, CH = (2 * X - (COLS + 1) * FR) / COLS, (Y1 - Y0 - (ROWS + 1) * FR) / ROWS
BOARD = -0.18                                               # the cubbies' back boards


def case(prop):
    P = 'case'
    prop.add('oak', kit.block(-X, X, Y0, Y1, -DEEP, BOARD - 0.006, bevel=0), P, grain='y')
    for c in range(COLS + 1):
        x = -X + FR / 2 + c * (CW + FR)
        prop.add('oak', kit.block(x - FR / 2, x + FR / 2, Y0, Y1, BOARD - 0.01, 0, bevel=0.0035), P, grain='y', dice_to=0.5)
    for r in range(ROWS + 1):
        y = Y0 + r * (CH + FR)
        for c in range(COLS):
            x = -X + FR + c * (CW + FR)
            prop.add('oak', kit.block(x - 0.002, x + CW + 0.002, y, y + FR, BOARD - 0.01, -0.0008, bevel=0.003), P, grain='x', dice_to=0.55)
        for c in range(COLS + 1):
            prop.add('bronze', kit.boss(0.019, 0.011, (-X + FR / 2 + c * (CW + FR), y + FR / 2, 0), 'z', n=12, waist=1), P)
    bead = kit.prof((-0.001, -0.026), (-0.010, -0.022), (-0.0125, -0.015), (-0.010, -0.008), (-0.001, -0.004))
    for r in range(ROWS):
        for s in (-1, 1):
            for grain, side in kit.ring(bead, CW, CH, plane='xy', at=(s * (CW + FR) / 2, Y0 + FR + CH / 2 + r * (CH + FR), 0), back=0.027, sides=True):
                prop.add('oak', side, P, grain=grain)
    # Cornice, side panels, plinth.
    prop.add('oak', kit.ring(kit.prof((-0.002, 3.372), (0.008, 3.372), (0.008, 3.384), ('v', 0.042, 3.424), (0.047, 3.424), (0.047, 3.434), ('h', 0.062, 3.448), (0.062, 3.464)), 2 * X, DEEP, at=(0, 0, -DEEP / 2), back=0.03), P, grain='x', dice_to=0.7)
    prop.add('oak', kit.block(-X - 0.056, X + 0.056, 3.44, 3.472, -DEEP - 0.05, 0.056, bevel=0.004), P, grain='x')
    for s in (-1, 1):
        for grain, side in kit.ring(kit.prof((0.030, -0.001), (0.030, 0.012), (0.006, 0.012), ('h', -0.016, 0.001), n=2), 0.300, 2.76, plane='xy', sides=True):
            prop.add('oak', kit.move(kit.turn(side, 'y', 90 * s), s * X, (Y0 + Y1) / 2, -DEEP / 2), P, grain='y' if grain == 'y' else 'z')
    toe = (0, 0, -DEEP / 2 - 0.017)
    prop.add('oak', kit.block(-X + 0.03, X - 0.03, -0.004, Y0 + 0.004, -DEEP, -0.034, bevel=0.002), P, grain='x', dice_to=0.6)
    prop.add('oak', kit.ring(kit.prof((0.030, -0.004), (0.030, 0.052), ('v', 0.012, 0.074), (0.008, 0.074), ('h', -0.002, 0.086)), 2 * X - 0.06, DEEP - 0.034, at=toe), P, grain='x', dice_to=0.8)
    prop.add('oak', kit.ring(kit.prof((-0.002, 0.262), (0.006, 0.262), ('v', 0.028, 0.286), (0.031, 0.302)), 2 * X - 0.06, DEEP - 0.034, at=toe), P, grain='x', dice_to=0.8)
    prop.add('lit-violet', kit.block(-X + 0.02, X - 0.02, 0.0004, 0.006, -0.02, 0.002, bevel=0), P)


def crate(prop):
    P = 'crate'
    prop.add('oak', kit.block(-0.46, 0.46, 0.01, 0.955, -0.46, 0.455, bevel=0), P, grain='x')
    for s in (-1, 1):
        prop.add('oak', kit.block(*sorted((s * 0.36, s * 0.5)), 0, 0.985, 0.36, 0.497, bevel=0.018), P, grain='y')
        prop.add('oak', kit.block(*sorted((s * 0.40, s * 0.497)), 0, 0.98, -0.49, -0.36, bevel=0), P, grain='y')
        for k in range(3):
            prop.add('oak', kit.block(*sorted((s * 0.45, s * 0.485)), 0.02 + 0.325 * k, 0.31 + 0.325 * k, -0.40, 0.40, bevel=0), P, grain='z')
        for y in (0.10, 0.88):
            prop.add('bronze', kit.boss(0.026, 0.020, (s * 0.43, y, 0.497), 'z', n=6), P)
    for k in range(3):
        prop.add('oak', kit.block(-0.38, 0.38, 0.02 + 0.325 * k, 0.31 + 0.325 * k, 0.44, 0.476, bevel=0.012), P, grain='x')
        prop.add('oak', kit.block(-0.5, 0.5, 0.95, 1.0, -0.495 + 0.33 * k, -0.18 + 0.33 * k, bevel=0.012), P, grain='x')


def monitor(prop):
    P = 'monitor'
    prop.add('bronze', kit.lathe([(0, 0), (0.24, 0), (0.24, 0.016), (0.225, 0.028), (0.10, 0.040), (0.055, 0.065), (0.034, 0.13), (0.030, 0.40), (0.052, 0.425), (0.052, 0.47), (0, 0.47)], 16), P)
    prop.add('bronze', kit.block(-0.5, 0.5, 0.445, 1.325, -0.056, 0.030, bevel=0.012), P)
    prop.add('brass', kit.ring(kit.prof((-0.044, 0.028), (-0.044, 0.040), (-0.030, 0.056), (-0.012, 0.056), (0.0, 0.044), (0.0, 0.028)), 1.0, 0.88, plane='xy', at=(0, 0.885, 0), back=0.0), P)


def build(prop):
    for part in ('case', 'crate', 'monitor', 'plate', 'plateNight', 'pole'):
        prop.fold(part, 'x')
    case(prop)
    crate(prop)
    monitor(prop)
    for part, kind in (('plate', 'marble'), ('plateNight', 'dark')):
        prop.add(kind, kit.prism([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], 1.0, bevel=0.045), part)
    prop.add('brass', kit.turned(kit.prof((0.060, -0.001), (0.060, 0.008), ('v', 0.030, 0.020), (0.012, 0.026), (0.0075, 0.034), (0.0075, 0.392), (0.013, 0.396), (0.013, 0.402), ('t', 0.004, 0.424, 0.007)), 14), 'pole')


if __name__ == '__main__':
    kit.run('cabinet', build,
            views={'case': ((2.0, 2.1, 3.2), (0.7, 1.7, 0), 50, 'case'), 'corner': ((2.5, 3.0, 1.0), (1.6, 3.1, -0.1), 45, 'case'), 'crate': ((1.2, 1.5, 2.2), (0, 0.5, 0), 40, 'crate'), 'monitor': ((1.0, 1.2, 2.4), (0, 0.7, 0), 40, 'monitor')},
            shade={'reach': 0.17, 'free': ('plate', 'plateNight')})
