# Shapes that more than one room uses: turned, hooped and boarded things, as smithy.py has them (it runs as it is imported, so it cannot lend them).
# Each gives what tkit makes, or a list of it, standing on y = 0 about its own middle.
import math

import tkit
from tkit import block, lathe, loft, tube


def ring(r, bar, n=20, seg=6, squash=1.0):
    return loft([[((r + bar * math.cos(a)) * math.cos(t), bar * math.sin(a), (r + bar * math.cos(a)) * math.sin(t) * squash) for a in (tkit.TAU * k / seg for k in range(seg))] for t in (tkit.TAU * j / n for j in range(n))], loop=True)


def band(r0, r1, y0, y1, thick=0.006, n=28):
    """A hoop round something that narrows from r0 at y0 to r1 at y1."""
    return lathe([(r0, y0), (r0 + thick, y0 + 0.002), (r1 + thick, y1 - 0.002), (r1, y1)], n)


def staves(h, r0, r1, n=12, thick=0.028, belly=0.0):
    """A tub's boards, each its own: a wedge of the round, its joints open a hair."""
    out = []
    for k in range(n):
        a0, a1 = tkit.TAU * (k + 0.03) / n, tkit.TAU * (k + 0.97) / n
        rings = []
        for t in (0.0, 0.5, 1.0) if belly else (0.0, 1.0):
            r = r0 + (r1 - r0) * t + belly * 4 * t * (1 - t)
            rings.append([(rr * math.cos(a), h * t, rr * math.sin(a)) for rr, a in ((r, a0), (r, (a0 + a1) / 2), (r, a1), (r - thick, a1), (r - thick, a0))])
        out.append(loft(rings))
    return out


def jug(h, r, neck, lip, seg=20):
    return lathe([(0, 0), (r * 0.52, 0), (r * 0.56, 0.01), (r * 0.60, 0.02), (r * 0.94, h * 0.30), (r, h * 0.44), (r * 0.93, h * 0.58), (r * 0.60, h * 0.74), (neck, h * 0.82), (neck * 0.98, h * 0.90), (lip, h * 0.985), (lip, h), (lip - 0.008, h), (neck - 0.008, h * 0.88), (0, h * 0.80)], seg)


def bowl(r, h, seg=22):
    return lathe([(0, 0.004), (r * 0.42, 0), (r * 0.46, 0.008), (r * 0.80, h * 0.42), (r, h * 0.96), (r + 0.004, h), (r - 0.008, h), (r * 0.76, h * 0.46), (r * 0.40, 0.020), (0, 0.016)], seg)


def legs(x0, x1, z0, z1, h, w=0.075):
    return [block(x - w / 2, x + w / 2, 0, h, z - w / 2, z + w / 2, bevel=0.010) for x in (x0, x1) for z in (z0, z1)]


def boards(x0, x1, y0, y1, z0, z1, n, along='x', bevel=0.007):
    """A top of n boards, none quite level with the next."""
    q, out = tkit.rng(('boards', x0, z0, n)), []
    for k in range(n):
        d = 0.004 * (q.random() - 0.5)
        if along == 'x':
            a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n - 0.004
            out.append(block(x0 + 0.01 * q.random(), x1 - 0.01 * q.random(), y0, y1 + d, a, b, bevel=bevel))
        else:
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n - 0.004
            out.append(block(a, b, y0, y1 + d, z0 + 0.01 * q.random(), z1 - 0.01 * q.random(), bevel=bevel))
    return out


def drape(w, h, seed):
    """A rag hung over an edge, along x: down in front (+z) and a little behind."""
    q = tkit.rng(('drape', seed))
    rows = [(-0.03, -h * 0.35), (-0.02, -0.03), (0.0, 0.006), (0.03, -0.02), (0.045, -h * 0.5), (0.05, -h)]
    ph = q.random() * 6
    V = [[(-w / 2 + w * i / 16, y + (0.012 * math.sin(i * 0.9 + ph) if y < -0.05 else 0), z + (0.018 * math.sin(i * 1.25 + ph) * min(1, -y * 6) if y < 0 else 0)) for i in range(17)] for z, y in rows]
    front = [p for p in V]
    back = [[(x, y, z - 0.005) for x, y, z in row] for row in V]
    return loft([f + b[::-1] for f, b in zip(front, back)])


def chain(top, n, size=0.045):
    return [tkit.geo(tkit.turn(ring(size * 0.5, 0.0065, 8, 4, 1.6), 'x', 90)).xf(tkit.shift(top[0], top[1] - k * size * 1.34 - size * 0.8, top[2]) @ tkit.rot('y', 90 * (k % 2))) for k in range(n)]


def turned(h, r, seg=16):
    """A turned leg: a foot, a taper, two rings and a square block's worth of round at its head."""
    return lathe([(0, 0), (r * 0.62, 0), (r * 0.70, h * 0.02), (r * 0.48, h * 0.06), (r * 0.60, h * 0.30), (r * 0.92, h * 0.52), (r * 0.60, h * 0.60), (r * 0.95, h * 0.63), (r * 0.95, h * 0.66), (r * 0.62, h * 0.69), (r * 0.95, h * 0.73), (r, h * 0.76), (r, h), (0, h)], seg)


def face(w, h):
    """A flat face looking along +z, its foot on y = 0: what a picture is drawn on (room.py add(face=True))."""
    import numpy as np
    return tkit.Geo(np.array([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], dtype=float), np.array([0, 1, 2, 3], dtype=np.int64), np.array([4], dtype=np.int64))


def flame(h=0.07, r=0.012, seg=7):
    return loft([[(q * math.cos(b), y * h, q * math.sin(b)) for b in (tkit.TAU * i / seg for i in range(seg))] for y, q in ((0.0, r * 0.4), (0.22, r), (0.5, r * 0.78), (1.0, r * 0.08))])
