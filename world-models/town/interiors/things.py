# Shapes that more than one room uses: turned, hooped and boarded things, as smithy.py has them (it runs as it is imported, so it cannot lend them).
# Each gives what tkit makes, or a list of it, standing on y = 0 about its own middle.
#
#   fitted(room, day, walls)   what a room is furnished with, made into that room: card(M, tone), chair(x, z, yaw), book(M, w, h), candle(M, channel) ...
#                              walls: the channel its lamps are baked in
import math
from types import SimpleNamespace

import numpy as np

import tkit
from tkit import TAU, block, cylinder, join, lathe, loft, place, prism, rot, shift, tube, turn

GLOW = 0.42                                                    # after hours a bottle's colour goes by where along the wall it stands, each this wide: pictures.js lights the wall behind by the same rule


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
    return tkit.Geo(np.array([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], dtype=float), np.array([0, 1, 2, 3], dtype=np.int64), np.array([4], dtype=np.int64))


def flame(h=0.07, r=0.012, seg=7):
    return loft([[(q * math.cos(b), y * h, q * math.sin(b)) for b in (tkit.TAU * i / seg for i in range(seg))] for y, q in ((0.0, r * 0.4), (0.22, r), (0.5, r * 0.78), (1.0, r * 0.08))])


def fitted(room, DAY, WALLS):
    at = place

    def card(M, tone, w=0.105, h=0.147, to='still', back=True, lit_at=None, thick=None):
        """One, its picture along +z of M, its foot on y = 0. tone: which it is."""
        t = thick or (0.007 if DAY else 0.0022)
        room.add('oak' if DAY else 'parch', block(-w / 2, w / 2, 0, h, -t, -0.0004, bevel=0), M, to=to, tone=0.5, lit_at=lit_at, only=None)
        room.add('card', face(w, h), M, to=to, tone=tone, lit_at=lit_at, face=True)
        if back:
            room.add('back', face(w, h), M @ shift(0, 0, -t - 0.0004) @ rot('y', 180), to=to, tone=tone, lit_at=lit_at, face=True)

    def mug(M, near=True):
        """A staved mug with a handle and a head on it. near: on a table; else hung out of reach, in fewer triangles."""
        if not near:
            room.add('oak', [lathe([(0, 0), (0.040, 0), (0.037, 0.115), (0.031, 0.115), (0.031, 0.02), (0, 0.02)], 14), tube([(0.036, 0.092, 0), (0.066, 0.090, 0), (0.072, 0.045, 0), (0.038, 0.028, 0)], 0.0065, 5)], M)
            room.add('bronze', [band(0.0405, 0.0400, 0.014, 0.024, 0.0025, 14), band(0.0390, 0.0386, 0.086, 0.096, 0.0025, 14)], M)
            return
        room.add('oak', staves(0.115, 0.040, 0.037, 9, 0.006), M)
        room.add('bronze', [band(0.0402, 0.0398, 0.014, 0.024, 0.0025, 24), band(0.0386, 0.0382, 0.086, 0.096, 0.0025, 24)], M)
        room.add('oak', tube([(0.036, 0.092, 0), (0.066, 0.090, 0), (0.074, 0.060, 0), (0.064, 0.030, 0), (0.038, 0.028, 0)], 0.0065, 8), M)
        room.add('marble', lathe([(0.034, 0.100), (0.036, 0.112), (0.030, 0.122), (0.012, 0.126), (0, 0.124)], 16), M, tone=0.9)

    def chair(x, z, yaw, cloak=False):
        """High backed, its legs turned, a cushion on it."""
        M = at(x, 0, z, yaw)                                        # it faces along +z
        for sx in (-1, 1):
            room.add('oak', turned(0.43, 0.030, 12), M @ shift(sx * 0.205, 0, 0.185))
            room.add('oak', tube([(sx * 0.195, 0, -0.215), (sx * 0.200, 0.43, -0.190), (sx * 0.198, 0.80, -0.225), (sx * 0.190, 1.10, -0.285)], [0.019, 0.024, 0.021, 0.016], 12), M)
            room.add('bronze', lathe([(0, -0.024), (0.014, -0.020), (0.025, 0.0), (0.017, 0.017), (0.007, 0.024), (0, 0.030)], 14), M @ shift(sx * 0.190, 1.118, -0.288))
            room.add('oak', tube([(sx * 0.205, 0.16, 0.185), (sx * 0.198, 0.16, -0.206)], 0.012, 10), M, grain='z')
        room.add('oak', tube([(-0.2, 0.16, -0.01), (0.2, 0.16, -0.01)], 0.012, 10), M, grain='x')
        room.add('oak', block(-0.245, 0.245, 0.43, 0.465, -0.225, 0.235, bevel=0.012), M, grain='x')
        pad = tkit.loft([[(sx * (0.205 - k) + 0.0, 0.465 + y, sz * (0.200 - k)) for sx, sz in [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))) for a in (TAU * i / 28 for i in range(28))]] for y, k in ((0.0, 0.012), (0.012, 0.0), (0.034, -0.002), (0.052, 0.018), (0.062, 0.07), (0.064, 0.13))])
        room.add('felt' if not DAY else 'cloth', pad, M, tone=0.5)
        for y, dz, bow in ((0.99, -0.262, 0.050), (0.70, -0.214, 0.032)):      # its rails, bowed
            rail = [[(u * 0.195, y + v * 0.045 + 0.028 * (1 - u * u) * (y > 0.9), dz - bow * (1 - u * u) + w * 0.011) for v, w in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for u in np.linspace(-1, 1, 11)]
            room.add('oak', tkit.bev(tkit.loft(rail), 0.004), M, grain='x')
        for u in (-0.105, -0.035, 0.035, 0.105):
            room.add('oak', tube([(u, 0.735, -0.245), (u, 0.86, -0.276), (u, 0.955, -0.302)], [0.0085, 0.011, 0.0085], 9), M)
        if cloak:
            w = 0.40
            rows = []
            for t, drop, z in ((0, -0.34, -0.350), (0.2, -0.12, -0.345), (0.4, 0.02, -0.330), (0.5, 0.052, -0.305), (0.6, 0.020, -0.278), (0.8, -0.16, -0.262), (1, -0.30, -0.250)):
                row = [((i / 16 - 0.5) * w * (1 + 0.10 * abs(t - 0.5)), 1.03 + drop + 0.012 * math.sin(i * 1.3), z + 0.013 * math.sin(i * 1.45 + 2 * t) * (abs(t - 0.5) * 2)) for i in range(17)]
                rows.append(row + [(a, b - 0.004 * (abs(t - 0.5) < 0.2), c + (0.006 if t > 0.5 else -0.006)) for a, b, c in row[::-1]])
            room.add('cloth', tkit.loft(rows), M)

    def book(M, w, h):
        """Open, its leaves fallen to either side; lines of writing on them."""
        room.add('leather', block(-w - 0.012, w + 0.012, 0, 0.007, -h / 2 - 0.008, h / 2 + 0.008, bevel=0.002), M)
        for s in (-1, 1):
            rows = [(0.0, 0.010), (0.03, 0.040), (0.10, 0.044), (0.20, 0.032), (w - 0.012, 0.020)]
            top = [[(s * x, 0.007 + y, z) for x, y in rows] + [(s * (w - 0.006), 0.008, z), (0, 0.008, z)] for z in np.linspace(-h / 2, h / 2, 5)]
            room.add('parch', tkit.loft(top), M, tone=0.7)
            for k in range(9):
                z = -h / 2 + 0.05 + 0.034 * k
                long = w - 0.05 - (0.07 if k in (3, 8) else 0.0)
                room.add('soot', tkit.loft([[(s * x, 0.0082 + y, z + dz) for dz in (-0.0028, 0.0028)] for x, y in ((0.045, 0.0405), (0.10, 0.044), (0.20, 0.032), (long, 0.0215 + (w - long) * 0.02))], caps=False, ring_closed=False), M)
        room.add('cloth', tkit.loft([[(0.004 + 0.010 * math.sin(9 * t), 0.046 * (1 - t) ** 0.5 + 0.004, -0.02 + (h / 2 + 0.05) * t), (0.018 + 0.010 * math.sin(9 * t), 0.046 * (1 - t) ** 0.5 + 0.005, -0.02 + (h / 2 + 0.05) * t)] for t in np.linspace(0, 1, 9)], caps=False, ring_closed=False), M)

    def candle(M, channel, lit=True, tall=0.13):
        room.add('bronze', lathe([(0, 0), (0.062, 0), (0.066, 0.006), (0.058, 0.014), (0.022, 0.018), (0.018, 0.030), (0.026, 0.036), (0.026, 0.046), (0, 0.046)], 26), M)
        room.add('bronze', tkit.geo(turn(ring(0.018, 0.004, 16, 6), 'x', 90)).xf(shift(0.080, 0.012, 0)), M)
        room.add('wax', lathe([(0, 0.04), (0.017, 0.04), (0.018, 0.06), (0.0165, 0.04 + tall * 0.9), (0.013, 0.04 + tall), (0, 0.036 + tall)], 16), M)
        room.add('wax', [tube([(0.017 * math.cos(a), 0.035 + tall, 0.017 * math.sin(a)), (0.0185 * math.cos(a), 0.035 + tall - d, 0.0185 * math.sin(a))], [0.004, 0.0055], 6) for a, d in ((0.4, 0.05), (2.2, 0.03), (4.4, 0.07))], M)
        if lit:
            room.add('flame', flame(0.055, 0.0095, 7), M @ shift(0, 0.040 + tall, 0), ghost=True)
            P = (M @ np.array([0, 0.075 + tall, 0, 1.0]))[:3]
            room.point(channel, tuple(P), 14 if DAY else 22, 0.02)

    def chest(M, w, h, d):
        room.add('oakdark', boards(-w / 2, w / 2, 0.02, h * 0.62, -d / 2, d / 2, 1, 'x', 0.010), M, grain='x', dice=0.4)
        lid = [[(x, h * 0.63 + 0.36 * h * math.sin(a), d / 2 * math.cos(a) * 1.02) for a in np.linspace(0, math.pi, 13)] for x in np.linspace(-w / 2 - 0.004, w / 2 + 0.004, 5)]
        room.add('oakdark', tkit.loft(lid), M, grain='x')
        for x in (-w / 2 + 0.07, 0.0, w / 2 - 0.07):
            strap = [[(x + dx, h * 0.63 + (0.36 * h + 0.006) * math.sin(a), (d / 2 + 0.006) * math.cos(a) * 1.02) for a in np.linspace(0.0, math.pi, 13)] + [(x + dx, 0.02, -d / 2 - 0.006), (x + dx, 0.02, d / 2 + 0.006)] for dx in (-0.018, 0.018)]
            room.add('iron', tkit.loft(strap), M)
        room.add('bronze', join(block(-0.040, 0.040, h * 0.50, h * 0.72, d / 2 + 0.004, d / 2 + 0.014, bevel=0.004)), M)
        room.add('soot', join(cylinder(0.007, 0.002, (0, h * 0.62, 0), 10)), M @ shift(0, 0, d / 2 + 0.015) @ shift(0, h * 0.62, 0) @ rot('x', 90) @ shift(0, -h * 0.62, 0))

    def basket(M, r, h):
        """Woven: rods round uprights."""
        n = 11
        for k in range(int(h / 0.042)):
            y = 0.021 + 0.042 * k
            rr = r * (0.80 + 0.20 * y / h)
            off = lambda j: rr + (0.0055 if (j + k) % 2 else -0.0045)
            room.add('rope', tkit.loft([[((off(j) + 0.008 * math.cos(a)) * math.cos(t), y + 0.0208 * math.sin(a), (off(j) + 0.008 * math.cos(a)) * math.sin(t)) for a in (0.0, 2.09, 4.19)] for j, t in enumerate(TAU * j / (2 * n) for j in range(2 * n))], loop=True), M)
        room.add('rope', ring(r + 0.004, 0.012, 28, 6), M @ shift(0, h, 0))

    def bottle(P, s, colour, shape, k):
        """After hours: a stoppered bottle, dark glass over something that glows."""
        r, h = 0.048 * s, 0.17 * s
        prof = ([(0, 0), (r, 0.0), (r * 1.06, 0.006), (r * 1.06, h * 0.55), (r * 0.8, h * 0.68), (0.013, h * 0.78), (0.013, h), (0.018, h + 0.004), (0, h + 0.006)],
                [(0, 0), (r * 0.7, 0), (r * 1.15, h * 0.18), (r * 1.25, h * 0.34), (r * 0.95, h * 0.52), (0.013, h * 0.68), (0.012, h), (0.018, h + 0.004), (0, h + 0.006)],
                [(0, 0), (r * 1.25, 0), (r * 1.28, 0.008), (0.018, h * 0.70), (0.013, h * 0.78), (0.013, h), (0.018, h + 0.004), (0, h + 0.006)],
                [(0, 0), (r * 0.55, 0), (r * 0.6, 0.008), (r * 0.22, 0.020), (r * 0.9, h * 0.30), (r * 1.0, h * 0.48), (r * 0.6, h * 0.66), (0.012, h * 0.76), (0.012, h), (0.018, h + 0.004), (0, h + 0.006)])[shape]
        fill = h * (0.42 + 0.14 * math.sin(2.3 * k))
        under = [p for p in prof if p[1] <= fill]
        r0, r1 = under[-1], prof[len(under)]
        edge = r0[0] + (r1[0] - r0[0]) * (fill - r0[1]) / (r1[1] - r0[1])
        room.add('gem', lathe([*under, (edge, fill), (0, fill)], 13), P, tone=(colour + 0.5) / 5)
        room.add('phial', lathe([(edge, fill), *prof[len(under):]], 13), P, tone=(colour + 0.5) / 5)
        if k % 3 != 1:
            belly = max([q for q, v in under if v > fill * 0.2] or [edge])
            room.add('parch', block(-0.019 * s, 0.019 * s, fill * 0.28, fill * 0.28 + 0.034 * s, 0, 0.0015, bevel=0), P @ shift(0, 0, belly), tone=0.3)
        if shape % 2:
            room.add('phial', tkit.ball(0.017, (0, h + 0.022, 0), 1), P, tone=(colour + 0.5) / 5)
        else:
            room.add('oak', lathe([(0, h + 0.004), (0.010, h + 0.004), (0.013, h + 0.024), (0, h + 0.026)], 12), P)

    def keg(M):
        """On its side in a cradle, a tap in its head toward the room."""
        r = 0.27
        C = M @ shift(0, 0.56, 0) @ rot('x', 90)
        room.add('oak', [tkit.geo(s).xf(shift(0, -0.33, 0)) for s in staves(0.66, r - 0.045, r - 0.045, 18, 0.024, 0.045)], C)
        room.add('iron', [tkit.geo(band(a, b, y, y + 0.034, 0.005, 36)).xf(shift(0, -0.33, 0)) for y, a, b in ((0.03, r - 0.036, r - 0.028), (0.17, r - 0.010, r - 0.004), (0.455, r - 0.004, r - 0.010), (0.596, r - 0.028, r - 0.036))], C)
        room.add('oak', cylinder(r - 0.062, 0.02, (0, 0.30, 0), 36, 0), C, grain='x')
        room.add('bronze', [tkit.geo(turn(lathe([(0, 0), (0.018, 0), (0.016, 0.05), (0.012, 0.10), (0.016, 0.12), (0, 0.125)], 16), 'x', 90)).xf(shift(0, 0.42, 0.31)), lathe([(0, 0), (0.012, 0), (0.010, 0.05), (0, 0.05)], 12)], M)
        room.add('bronze', [tube([(0, 0.415, 0.405), (0, 0.375, 0.410)], 0.010, 10), block(-0.030, 0.030, 0.452, 0.462, 0.380, 0.392, bevel=0.003), tube([(0, 0.42, 0.386), (0, 0.455, 0.386)], 0.006, 8)], M)
        for z in (-0.21, 0.21):
            room.add('oakdark', prism([(-0.30, 0), (0.30, 0), (0.30, 0.10), (0.24, 0.42), (0.17, 0.36), (0.0, 0.305), (-0.17, 0.36), (-0.24, 0.42), (-0.30, 0.10)], z - 0.035, z + 0.035, 'z', bevel=0.008), M)
        room.add('oakdark', [block(x - 0.03, x + 0.03, 0.05, 0.11, -0.21, 0.21, bevel=0.006) for x in (-0.25, 0.25)], M, grain='z')
        room.add('oak', staves(0.20, 0.095, 0.115, 11, 0.012), M @ shift(0, 0, 0.42))
        room.add('iron', [band(0.099, 0.103, 0.03, 0.048, 0.004, 24), band(0.110, 0.114, 0.145, 0.163, 0.004, 24)], M @ shift(0, 0, 0.42))

    def bench(x, z, seed):
        """Against the back wall, a bolster on it, a game board hung over it."""
        M = at(x, 0, z, 90)
        w = 0.80
        room.add('oak', boards(-w, w, 0.42, 0.465, 0.03, 0.47, 2, 'x', 0.010), M, grain='x', dice=0.4)
        room.add('oak', [prism([(0.05, 0), (0.45, 0), (0.42, 0.10), (0.36, 0.24), (0.42, 0.42), (0.08, 0.42), (0.14, 0.24), (0.08, 0.10)], x - 0.022, x + 0.022, 'x', bevel=0.008) for x in (-w + 0.12, w - 0.12)], M)
        room.add('oak', block(-w + 0.12, w - 0.12, 0.17, 0.225, 0.235, 0.265, bevel=0.007), M, grain='x')
        pad = tkit.loft([[(x, 0.468 + 0.030 + v * (0.036 - 0.004 * math.cos(x * 22)), 0.25 + u * 0.19) for u, v in ((-1, -0.5), (-0.95, 0.6), (-0.6, 1), (0, 1.05), (0.6, 1), (0.95, 0.6), (1, -0.5), (0.9, -0.85), (-0.9, -0.85))] for x in np.linspace(-w + 0.05, w - 0.05, 23)])
        room.add('cloth' if seed else 'felt', pad, M)
        for sx, ang in ((-0.52, 14), (0.50, -10)) if seed else ((0.46, -12),):
            S = M @ shift(sx, 0.545, 0.16) @ rot('z', ang) @ rot('x', -16)
            room.add('felt' if seed else 'cloth', tkit.loft([[(0.19 * k * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.18 + 0.18 * k * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)), zz) for a in (TAU * i / 24 for i in range(24))] for zz, k in ((-0.055, 0.55), (-0.045, 0.80), (-0.012, 0.99), (0.012, 0.99), (0.045, 0.80), (0.055, 0.55))]), S)

    def board(M, n=8, size=0.52):
        """A game board on the wall: squares inlaid, a moulded frame."""
        c = size / n
        room.add('oak', join(*[block(*v, bevel=0.007) for v in ((-size / 2 - 0.05, size / 2 + 0.05, -0.05, 0.0, 0, 0.034), (-size / 2 - 0.05, size / 2 + 0.05, size, size + 0.05, 0, 0.034), (-size / 2 - 0.05, -size / 2, 0, size, 0, 0.034), (size / 2, size / 2 + 0.05, 0, size, 0, 0.034))]), M)
        for i in range(n):
            for j in range(n):
                x, y = -size / 2 + c * i, c * j
                room.add('lacquer' if (i + j) % 2 else 'horn', block(x + 0.0006, x + c - 0.0006, y + 0.0006, y + c - 0.0006, 0, 0.016, bevel=0), M, only=None)

    def sconce(M, watts):
        """A lamp on the wall: a bronze plate that throws its light back, an arm, a dish with a flame."""
        room.add('bronze', tkit.geo(turn(lathe([(0, 0.0), (0.100, 0.0), (0.104, 0.006), (0.092, 0.012), (0.080, 0.007), (0.030, 0.012), (0, 0.022)], 32), 'x', 90)), M)
        room.add('bronze', tube([(0, -0.02, 0.01), (0, -0.075, 0.05), (0, -0.075, 0.11), (0, -0.045, 0.135)], [0.009, 0.010, 0.009, 0.008], 10), M)
        room.add('bronze', lathe([(0, 0), (0.020, 0.0), (0.050, 0.016), (0.054, 0.026), (0.046, 0.024), (0, 0.012)], 26), M @ shift(0, -0.045, 0.135))
        room.add('flame', flame(0.080, 0.014, 8), M @ shift(0, -0.022, 0.135), ghost=True)
        P = (M @ np.array([0, 0.035, 0.145, 1.0]))[:3]
        room.point(WALLS, tuple(P), watts, 0.025)
        return P

    return SimpleNamespace(**{k: v for k, v in locals().items() if callable(v)})
