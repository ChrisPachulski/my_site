# What stands on the odeon (places.py builds it): the masks and lamps in the stage's front, the muses in its niches, the dolphins at
# the ends of the seats, the doors' leaves and what is behind them, the masts over the back row, the players' house
# against the back wall and their store against that. All in the odeon's own frame: the orchestra's centre is the origin, the seats rise toward +z,
# the stage is across -z with its floor 1.15 up. MASK and rack() are used by the figures too.
import math

import numpy as np

import sculpt
from districts.east_parts import once
from polish.east import house, odeon, scene, seats, store
from sculpt import blend, both, carve, curve, ell, mould, noise, path, slab, within
from tkit import place

SH, FRONT, WALL, BACK = 1.15, -4.5, -7.4, -9.25                          # the stage's floor, its front edge, the painted wall, the building's back
E1 = SH + 3.4


def mask(kind='comic'):
    """A player's mask, 0.42 high, looking toward +z off a wall at z = 0: a wide open mouth, hollow eyes, hair in corkscrews over the
    brow. The comic one grins under arched brows; the tragic one's brows rise to the middle and its mouth turns down."""
    glad = kind == 'comic'
    face = blend(0.05, ell((0, 0.02, 0.0), (0.135, 0.175, 0.105)), ell((0, -0.085, 0.022), (0.098, 0.085, 0.078)))
    if glad:
        face = blend(0.022, face, both(ell((0.068, -0.022, 0.082), (0.036, 0.029, 0.030))), path(curve([(-0.094, -0.030, 0.062), (-0.066, -0.105, 0.084), (0, -0.136, 0.094), (0.066, -0.105, 0.084), (0.094, -0.030, 0.062)], 6), 0.017))
        brows = both(path(curve([(0.016, 0.060, 0.106), (0.048, 0.094, 0.098), (0.098, 0.050, 0.058)], 5), 0.0135))
    else:
        face = blend(0.022, face, both(ell((0.066, -0.040, 0.070), (0.028, 0.040, 0.026))), path(curve([(-0.056, -0.128, 0.070), (-0.045, -0.072, 0.090), (0, -0.054, 0.099), (0.045, -0.072, 0.090), (0.056, -0.128, 0.070)], 6), 0.0145))
        brows = both(path(curve([(0.014, 0.106, 0.098), (0.050, 0.082, 0.098), (0.098, 0.040, 0.060)], 5), 0.0135))
    face = blend(0.012, face, brows, path([(0, 0.070, 0.098), (0, 0.030, 0.118), (0, -0.004, 0.134)], [0.0135, 0.0155, 0.021]), both(ell((0.018, -0.006, 0.118), (0.014, 0.012, 0.014))))
    eyes = both(ell((0.046, 0.040, 0.100), (0.026, 0.0165, 0.050), (0, 18, 12 if glad else -16)))
    face = carve(face, eyes, 0.006)
    if glad:
        mouth = blend(0.012, both(path(curve([(0.0, -0.092, 0.10), (0.044, -0.080, 0.095), (0.070, -0.044, 0.08)], 5), [0.030] * 5 + [0.024] * 5 + [0.010])), ell((0, -0.092, 0.09), (0.040, 0.027, 0.06)))
    else:
        mouth = blend(0.010, ell((0, -0.098, 0.09), (0.032, 0.030, 0.06)), both(path([(0.022, -0.096, 0.088), (0.044, -0.128, 0.078)], [0.022, 0.011])))
    face = carve(face, mouth, 0.007)
    locks = []
    for row, (count, y, z, rad) in enumerate(((9, 0.176, 0.050, 0.0235), (8, 0.208, 0.018, 0.026))):
        for k in range(count):
            a = (k - (count - 1) / 2) * (2.35 / (count - 1)) * 1.02
            x = 0.150 * math.sin(a)
            fall = 0.075 + 0.120 * abs(math.sin(a)) ** 2.2
            top = np.array([x * 0.72, y - 0.052 * (1 - math.cos(a)) * 1.6, z + 0.030 * math.cos(a)])
            end = np.array([x * 1.12, top[1] - fall, z + 0.048 * math.cos(a) + 0.006])
            locks.append(path([top, (top + end) / 2 + [x * 0.05, 0.006, 0.012], end], [rad, rad * 0.92, rad * 0.62]).shifted(lambda P, q=k: -0.0042 * np.sin(P[:, 1] * 190 + 3.0 * q + P[:, 0] * 90)))
    hair = blend(0.004, ell((0, 0.150, -0.010), (0.130, 0.066, 0.070)), *locks)
    whole = blend(0.006, face, hair)
    if glad:                                                            # the old slave's beard, in tight curls under the grin
        whole = blend(0.005, whole, *[ell((0.030 * k, -0.166 - 0.020 * (1 - (k / 2.6) ** 2), 0.062 - 0.006 * abs(k)), 0.0245) for k in (-2.4, -1.2, 0, 1.2, 2.4)])
    whole = within(whole, slab((-0.4, -0.4, -0.035), (0.4, 0.4, 0.4)))
    # painted, it is dark where it is cut through, red in the hair and beard; carved, only the edges of those cuts show
    dark = (lambda P: 0.0015 - eyes.d(P), 0.0), (lambda P: 0.0015 - mouth.d(P), 0.0)
    red = lambda P: 1.0 + 1.0 * np.clip(np.maximum(P[:, 1] - 0.112 + 0.9 * np.maximum(np.abs(P[:, 0]) - 0.05, 0) * 1.6, -0.150 - P[:, 1]) / 0.012, 0, 1)      # noqa: E731
    return mould(whole, 0.0056, 940 / sculpt.LEVEL, [('#1c110d', '#150d14'), ('#ead9bf', '#cfc0cc'), ('#8a3a22', '#7a3040')], 'plain', red, dark, eps=0.0045, dear=lambda P: np.clip(1.0 - np.minimum(np.abs(eyes.d(P)), np.abs(mouth.d(P))) / 0.014, 0.30 * (P[:, 2] > 0.02), 0.85))


MASK = lambda kind: once(kind, lambda: mask(kind))                      # noqa: E731


def dolphin():
    """A dolphin with its beak on the coping and its tail in the air, 0.8 high; it looks toward -z."""
    line = curve([(0, 0.105, -0.300), (0, 0.215, -0.190), (0, 0.300, -0.010), (0, 0.330, 0.170), (0, 0.410, 0.300), (0, 0.545, 0.375), (0, 0.660, 0.390)], 5)
    body = path(line, np.interp(np.linspace(0, 1, len(line)), [0, 0.12, 0.30, 0.45, 0.62, 0.82, 1.0], [0.084, 0.124, 0.160, 0.156, 0.122, 0.080, 0.050]).tolist(), ((1, 0, 0), 0.82))
    beak = blend(0.02, path([(0, 0.090, -0.330), (0, 0.050, -0.420), (0, 0.030, -0.475)], [0.050, 0.030, 0.018]), path([(0, 0.052, -0.310), (0, 0.016, -0.400), (0, 0.006, -0.440)], [0.040, 0.021, 0.013]))
    f = blend(0.035, body, beak, ell((0, 0.215, -0.250), (0.086, 0.076, 0.088)))
    fins = [path([(0, 0.440, 0.040), (0, 0.560, 0.085), (0, 0.610, 0.165)], [0.052, 0.030, 0.006], ((1, 0, 0), 0.35))]
    fins += [path([(s * 0.090, 0.200, -0.080), (s * 0.190, 0.135, -0.010), (s * 0.225, 0.085, 0.070)], [0.044, 0.028, 0.006], ((s * 0.5, 1, 0), 0.40)) for s in (-1, 1)]
    fins += [path(curve([(0, 0.650, 0.390), (s * 0.110, 0.755, 0.420), (s * 0.255, 0.770, 0.350)], 4), [0.046, 0.060, 0.070, 0.070, 0.064, 0.054, 0.040, 0.022, 0.006], ((0, 0.80, -0.60), 0.30)) for s in (-1, 1)]
    f = blend(0.018, f, *fins)
    eye = both(ell((0.070, 0.225, -0.262), (0.014, 0.018, 0.022)))
    ring = both(ell((0.066, 0.226, -0.262), (0.016, 0.034, 0.038)))
    f = blend(0.004, carve(blend(0.008, f, ring), both(ell((0.078, 0.225, -0.262), (0.012, 0.024, 0.027))), 0.004), eye)
    f = carve(f, both(path(curve([(0.044, 0.108, -0.290), (0.040, 0.062, -0.360), (0.020, 0.030, -0.440)], 4), 0.0060)), 0.008)      # its smile
    f = blend(0.02, f, slab((-0.17, -0.02, -0.40), (0.17, 0.040, 0.02), 0.012), path([(0, 0.02, -0.12), (0, 0.18, -0.10)], [0.110, 0.080]))
    return mould(f, 0.0125, 2200, eps=0.024)


def muse():
    """A draped woman of marble on a low plinth, 1.32 high, one hand at her cheek and a mask hanging from the other."""
    folds = lambda P, n, deep: deep * np.sin(np.arctan2(P[:, 0], P[:, 2]) * n + 2.2 * np.sin(P[:, 1] * 3.1) + 1.3 * noise(P, 0.13, 3))      # noqa: E731
    skirt = path([(0, 0.70, 0), (0.012, 0.45, 0.012), (0.006, 0.10, 0.016)], [0.118, 0.148, 0.172], ((0, 0, 1), 0.80)).shifted(lambda P: folds(P, 11, 0.0125) * np.clip((0.74 - P[:, 1]) / 0.3, 0, 1))
    knee = path([(0.055, 0.62, 0.035), (0.070, 0.38, 0.095), (0.062, 0.12, 0.060)], [0.070, 0.066, 0.058])
    trunk = blend(0.05, ell((0, 0.80, 0), (0.106, 0.130, 0.080)), ell((0.004, 0.955, 0.004), (0.112, 0.090, 0.074)), both(ell((0.047, 0.930, 0.056), (0.037, 0.036, 0.034))), path([(-0.118, 1.030, -0.004), (0.118, 1.024, -0.004)], 0.041))
    trunk = trunk.shifted(lambda P: 0.0050 * np.sin(P[:, 0] * 95 + P[:, 1] * 60 + 2 * noise(P, 0.06, 6)))
    wrap = path(curve([(0.128, 0.985, 0.020), (0.020, 0.860, 0.108), (-0.122, 0.735, 0.055), (-0.060, 0.690, -0.085), (0.095, 0.735, -0.070), (0.135, 0.800, 0.030)], 6), 0.030).shifted(lambda P: 0.0070 * np.sin(P[:, 1] * 150 + P[:, 0] * 60))
    fall = path([(0.150, 0.800, 0.030), (0.172, 0.560, 0.036), (0.160, 0.300, 0.030)], [0.030, 0.038, 0.024], ((0, 0, 1), 0.7)).shifted(lambda P: 0.0080 * np.sin(P[:, 0] * 190))
    raised = blend(0.012, path([(-0.130, 1.020, 0.0), (-0.172, 0.875, 0.066)], [0.036, 0.029]), path([(-0.172, 0.875, 0.066), (-0.078, 1.030, 0.098)], [0.028, 0.019]), ell((-0.064, 1.060, 0.094), (0.018, 0.033, 0.017)))
    low = blend(0.012, path([(0.132, 1.015, 0.0), (0.178, 0.870, 0.020)], [0.036, 0.029]), path([(0.178, 0.870, 0.020), (0.192, 0.715, 0.085)], [0.027, 0.019]), ell((0.193, 0.685, 0.093), (0.018, 0.030, 0.021)))
    head = blend(0.018, path([(0, 1.040, 0.0), (0, 1.115, 0.010)], [0.040, 0.036]), ell((0, 1.195, 0.014), (0.063, 0.082, 0.070)), ell((0, 1.158, 0.034), (0.042, 0.044, 0.044)))
    head = blend(0.006, head, path([(0, 1.216, 0.080), (0, 1.184, 0.096)], [0.0065, 0.0105]), ell((0, 1.157, 0.078), (0.018, 0.009, 0.010)))
    head = carve(head, both(ell((0.025, 1.205, 0.086), (0.015, 0.0085, 0.012))), 0.008)
    hair = blend(0.012, ell((0, 1.225, -0.010), (0.072, 0.066, 0.074)), ell((0, 1.215, -0.094), (0.036, 0.034, 0.034)), path(curve([(-0.066, 1.185, 0.030), (-0.040, 1.250, 0.062), (0, 1.266, 0.070), (0.040, 1.250, 0.062), (0.066, 1.185, 0.030)], 5), 0.017)).shifted(lambda P: 0.0038 * np.sin(np.arctan2(P[:, 0], P[:, 1] - 1.19) * 22))
    held = ell((0.198, 0.590, 0.110), (0.048, 0.064, 0.026))
    held = carve(held, blend(0.0, ell((0.198, 0.560, 0.136), (0.018, 0.014, 0.020)), ell((0.180, 0.606, 0.136), (0.011, 0.008, 0.02)), ell((0.216, 0.606, 0.136), (0.011, 0.008, 0.02))), 0.004)
    feet = both(ell((0.062, 0.062, 0.145), (0.030, 0.022, 0.050)))
    f = blend(0.012, blend(0.035, skirt, knee, trunk), wrap, fall, raised, low, blend(0.006, head, hair), held, feet, slab((-0.19, 0.0, -0.15), (0.19, 0.052, 0.17), 0.006))
    return mould(f, 0.0105, 2500, eps=0.008, dear=lambda P: np.clip((P[:, 1] - 1.05) / 0.08, 0, 1) * 0.85)


def all_():
    G = place(46.5, 0, 14.0, 90)
    return [(odeon.odeon(), G, None, 'odeon'), (odeon.front(), G, None, 'odeon'), (scene.frons(), G, None, 'odeon'), (seats.cavea(), G, None, 'odeon'), (store.behind(), G, None, 'odeon'), (house.house(), np.eye(4), None, 'players-house')]
