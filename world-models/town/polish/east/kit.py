# What the makers of the odeon's side share: earth that knows what stands on it, and pieces laid by matrix.
import math

import numpy as np

import tkit
from polish import fronts, square

lay, size, made = square.lay, square.size, square.made


def footed(m, spots, mat='stone-earth', y=-0.026, layer='shell'):
    """The earth under and round what stands on it, each (x, z, half its length, half its width, yaw): the district's own ground is five metres to a
    cell and takes no shade from what stands there; this skin over it has corners enough for the builder to work one out at. In the frame of the model."""
    for x, z, a, b, yaw in spots:
        n = 20
        rings = [[(0.0, 0.0)] * n]
        for out in (-0.55, -0.12, 0.10, 0.30, 0.62):
            ring = []
            for i in range(n):
                t = tkit.TAU * i / n
                c, s = math.cos(t), math.sin(t)
                p = 2 / 5                                                  # between a round and a square
                ring.append((math.copysign(abs(c) ** p, c) * max(0.05, a + (out if out > 0 else out * min(a, b))), math.copysign(abs(s) ** p, s) * max(0.05, b + (out if out > 0 else out * min(a, b)))))
            rings.append(ring)
        V = [(0.0, y, 0.0)] + [(u, y - 0.006 * (k == len(rings) - 2), v) for k, ring in enumerate(rings[1:]) for u, v in ring]
        L, C = [], []
        for i in range(n):
            j = (i + 1) % n
            L += [0, 1 + j, 1 + i]
            C.append(3)
            for k in range(len(rings) - 2):
                p0, p1 = 1 + k * n, 1 + (k + 1) * n
                L += [p0 + i, p0 + j, p1 + j, p1 + i]
                C.append(4)
        m.add(mat, square.facing(tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.array(C, dtype=np.int64)), 'y').xf(tkit.place(x, 0, z, yaw)), layer)


def lantern(m, M, watts=130.0, kind=None, pool=0.0, size=1.0):
    """A lantern of the piazza's makers hung at M: by day its glass is glass, after hours it burns. kind: 0 square with candles bare, 1 six-sided, 2 a globe in hoops, 3 tall.
    pool: the light it lays on the ground under it, from nearer the ground than it hangs."""
    fronts.lantern(m, M, 'day', 0.0, False, size, kind)
    fronts.lantern(m, M, 'night', watts, True, size, kind)
    if pool:
        m.light((np.array(M) @ [0, -1.35, 0, 1.0])[:3], 'lit-window', pool, 0.1, 'night')


def bracket(m, M, u, y, out=0.7, watts=130.0):
    """The same on a wrought bracket, on a wall whose frame is M."""
    fronts.bracket_lantern(m, M, u, y, 'day', out, 0.0, False)
    fronts.bracket_lantern(m, M, u, y, 'night', out, watts, True)
