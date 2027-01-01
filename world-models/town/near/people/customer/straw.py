# What she carries on her left arm: a basket of coiled straw, lined with a cloth, and in it what she has bought so far: a round loaf, a small one and three onions. Hung and leant as the young woman's is (people/chat-b/basket.py).
#   basket(arm, along, clear) -> {name: Piece}      as there
import math

import basket as carried
import numpy as np
from wear import TAU, Piece, joined, rod, smooth, unit

Y = np.array([0, 1.0, 0])
LINING, ONIONS = (1.660, 0.430, 0.300, 0.300), (1.470, 0.700, 0.170, 0.085)  # on the sheet, metres: x, y, across, down
ROWS = 12                                                                    # coils from foot to rim
carried.TALL, carried.WIDE, carried.DEEP, carried.HIGH, carried.STAVES = 0.120, 0.150, 0.124, 0.292, 0


def rim():
    """The last coil, fatter than the others, and one round its foot."""
    parts = []
    for n, r, at, fat in ((97, 1.0, carried.TALL + 0.003, 0.0068), (61, 0.715, 0.0050, 0.0055)):
        th = np.linspace(0, TAU, n)
        wave = (0.004 if r == 1.0 else 0.0) * np.sin(2 * th + 1)
        P = np.stack([(carried.WIDE * r + 0.0005) * np.cos(th), at + wave, (carried.DEEP * r + 0.0005) * np.sin(th)], 1)
        parts.append(rod(P, fat * (1 + 0.03 * np.sin(41 * th)), carried.RIM[:2], (carried.RIM[2], carried.RIM[3]), 8, False))
    return parts


def lining():
    """A cloth laid in it, in soft folds that run to the wall, where it is turned up a little over what lies on it."""
    th, t = np.linspace(0, TAU, 73), np.linspace(0, 1, 11)
    fold = np.sin(7 * th + 0.5) * 0.5 + np.sin(11 * th + 2.0) * 0.3 + np.sin(17 * th) * 0.2
    full = (0.70 + 0.30 * 0.86 ** 0.75 + 0.03) * 0.965
    a, b = [r * full * t[:, None] * (1 + 0.012 * fold * t[:, None]) for r in (carried.WIDE, carried.DEEP)]
    y = 0.078 + 0.006 * np.sin(3 * th + 1)[None] * t[:, None] + 0.0055 * fold[None] * t[:, None] ** 1.5 + 0.040 * smooth(t, 0.72, 1.0)[:, None]
    P = np.stack([a * np.cos(th), y * np.ones_like(a), b * np.sin(th)], -1)
    mid = np.array(LINING[:2]) + LINING[2] / 2
    uv = np.stack([mid[0] + 0.48 * LINING[2] * t[:, None] * np.cos(th), mid[1] + 0.48 * LINING[2] * t[:, None] * np.sin(th)], -1)
    return carried.sheet(P, uv, Y)


def onion(at, r, lean, seed):
    """Wider than high, drawn out above into its dry neck, a tuft of root below."""
    line = np.array([(0.02, -0.74), (0.30, -0.72), (0.66, -0.56), (0.93, -0.24), (1.00, 0.08), (0.90, 0.38), (0.62, 0.66), (0.32, 0.84), (0.15, 1.02), (0.10, 1.26), (0.13, 1.46), (0.02, 1.50)])
    th, g = np.linspace(0, TAU, 25), np.linspace(0, len(line) - 1, 20)
    out, up = [np.interp(g, np.arange(len(line)), line[:, k]) for k in (0, 1)]
    ribs = 1 + 0.018 * np.sin(6 * th + seed) + 0.020 * np.sin(2 * th + 2 * seed)
    P = np.stack([r * out[:, None] * ribs * np.cos(th), r * (up[:, None] + 0.05 * np.sin(3 * th + seed) * (up[:, None] > 1.3)), r * out[:, None] * ribs * np.sin(th)], -1)
    P[..., 0] += r * 0.16 * smooth(up, 0.9, 1.5)[:, None]
    x0, y0, wide, tall = ONIONS
    uv = np.stack(np.broadcast_arrays(x0 + wide * (th / TAU), y0 + tall * (1 - np.linspace(0, 1, 20))[:, None]), -1)
    p = carried.sheet(P, uv, P * [1, 0.5, 1])
    z = unit(np.asarray(lean, float))
    x = unit(np.cross(z, [0.3, 0.1, 1.0]))
    M = np.stack([x, z, np.cross(x, z)], 1)
    return Piece(np.asarray(at) + p.V @ M.T, p.T, p.uv, unit(p.N @ M.T))


def basket(arm, along, clear):
    along = unit(along * [1, 0, 1])
    turn = np.stack([np.cross(Y, along), Y, along], 1)
    wood = joined([joined(carried.tub()), *rim(), *carried.hoop()])
    parts = {'basket': wood, 'loaf': carried.loaf(np.array([-0.052, 0.090, -0.004]), 0.080), 'small': carried.loaf(np.array([0.066, 0.092, 0.040]), 0.052), 'lining': lining(),
             'onions': joined([onion((0.056, 0.110, -0.052), 0.0245, (0.5, 0.7, -0.5), 1), onion((0.100, 0.106, -0.030), 0.0220, (0.9, 0.4, 0.3), 2), onion((0.020, 0.112, -0.078), 0.0200, (-0.3, 0.5, -0.8), 4)])}
    top, out = np.array([0, carried.HIGH, 0]), turn[:, 0] * np.sign(turn[0, 0])
    for lean in np.radians(np.arange(0, 32, 1.0)):
        ax = np.cross(-Y, out)                                # its foot swings out from her
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        M = (np.eye(3) + math.sin(lean) * K + (1 - math.cos(lean)) * K @ K) @ turn
        if clear(arm + (wood.V - top) @ M.T) < 0.002:
            break
    print('BASKET leans', round(math.degrees(lean), 1), 'degrees,', sum(len(p.T) for p in parts.values()), 'triangles')
    return {n: Piece(arm + (p.V - top) @ M.T, p.T, p.uv, unit(p.N @ M.T)) for n, p in parts.items()}
