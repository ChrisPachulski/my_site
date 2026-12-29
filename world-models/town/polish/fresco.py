# Paint on plaster: flat coats laid one over another a hair apart, brushed by hand, for the advertisements in the street and the back of a wall shrine.
# A coat is strips (two edges with quads between them) and strokes (a line with a width that swells and thins). Nothing here has a thickness: where the
# wall has lost its plaster the finish (finish.js, 'fresco') loses the paint in the same places, since both are worked out from where they are.
import math

import numpy as np

import tkit
from polish import fronts

RED, WINE, CLAY, BROWN, BLACK, GREY = ('stone-fresco-' + n for n in ('red', 'wine', 'clay', 'brown', 'black', 'grey'))
CREAM, OCHRE, GOLD, GREEN, VIOLET, BLUE = ('stone-fresco-' + n for n in ('cream', 'ochre', 'gold', 'green', 'violet', 'blue'))
COAT = 0.0016                                                       # from one coat to the next


class Paint:
    """Coats in one frame, x along the wall, y up, z out of it: {material: its quads}. n is the coat, 0 the ground."""

    def __init__(self, seed=0):
        self.by, self.r = {}, tkit.rng(('paint', seed))

    def quads(self, mat, P, faces, n):
        V, F = self.by.setdefault(mat, ([], []))
        at = len(V)
        V += [(x, y, COAT * n) for x, y in P]
        for f in faces:
            a, b, c, d = (P[i] for i in f)
            turn = (c[0] - a[0]) * (d[1] - b[1]) - (c[1] - a[1]) * (d[0] - b[0])
            F.append([at + i for i in (f if turn > 0 else f[::-1])])

    def strip(self, mat, one, two, n):
        """What lies between two lines of as many points."""
        k = len(one)
        self.quads(mat, [*one, *two], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], n)

    def field(self, mat, x0, x1, y0, y1, n, wave=0.004, nx=6):
        """A rectangle filled by eye: its long edges waver."""
        xs, r = np.linspace(x0, x1, nx + 1), self.r
        self.strip(mat, [(x, y0 + wave * (r.random() - 0.5)) for x in xs], [(x, y1 + wave * (r.random() - 0.5)) for x in xs], n)

    def stroke(self, mat, pts, wide, n, fine=2):
        """A brush drawn along pts; wide is its width, or one a point."""
        wide = [wide] * len(pts) if isinstance(wide, (int, float)) else list(wide)
        if fine > 1 and len(pts) > 2:
            line = np.array(fronts.kit.spline([(x, y, 0.0) for x, y in pts], fine))[:, :2]
        else:
            line = np.array(pts, dtype=float)
        ws = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(wide)), wide)
        d = np.gradient(line, axis=0)
        side = np.stack([-d[:, 1], d[:, 0]], axis=1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None] * ws[:, None] / 2
        self.strip(mat, [tuple(p) for p in line + side], [tuple(p) for p in line - side], n)

    def turned(self, mat, prof, x, y, n, a=-1.0, b=1.0, k=1.0):
        """What a turned thing (its radii and heights) shows between a and b of its half width: all of it from -1 to 1, its shaded side from 0.4 to 1."""
        self.strip(mat, [(x + k * a * r, y + k * h) for r, h in prof], [(x + k * b * r, y + k * h) for r, h in prof], n)

    def disc(self, mat, x, y, rx, ry, n, seg=12, lobes=0, deep=0.0, a0=0.0):
        """A round, or one with lobes, as quads from side to side."""
        ring = [(x + rx * q * math.cos(a + a0), y + ry * q * math.sin(a + a0)) for a in (tkit.TAU * i / seg for i in range(seg)) for q in (1 - deep * abs(math.cos(lobes * a / 2)) ** 6 if lobes else 1.0,)]
        h = seg // 2
        self.strip(mat, ring[:h + 1], [ring[0], *ring[:h - 1:-1]], n) if not lobes else self.quads(mat, [(x, y), *ring], [(0, 1 + i, 1 + (i + 1) % seg, 1 + (i + 2) % seg) for i in range(0, seg, 2)], n)

    def letters(self, mat, words, x, y, high, n, wide=None):
        """Words in a sign painter's capitals, their middle at x and their foot at y; wide squeezes or spreads the line to that length. Returns its length."""
        at, laid = 0.0, []
        for c in words:
            if c == ' ':
                at += 0.42
                continue
            made, w = CAPS[c]
            laid.append((at, made))
            at += w + 0.17
        long = at - 0.17
        sx = (wide / long) if wide else high
        for x0, made in laid:
            lean, up, k = 0.05 * (self.r.random() - 0.5), 0.030 * (self.r.random() - 0.5), 1 + 0.05 * (self.r.random() - 0.5)
            for pts, ws in made:
                self.stroke(mat, [(x + sx * (x0 + px * k + lean * py - long / 2), y + high * (py * k + up)) for px, py in pts], [w * high for w in ws], n, 1)
        return sx * long

    def shapes(self, M):
        """{material: its shape}, set down by M."""
        return {mat: tkit.Geo(np.array(V, dtype=np.float64), np.array(F, dtype=np.int64).ravel(), np.full(len(F), 4, dtype=np.int64)).xf(M) for mat, (V, F) in self.by.items()}


# -- a sign painter's capitals: a flat brush held at a slant, so what goes down is broad and what goes along or up is thin

BROAD, THIN = 0.165, 0.070


def _capitals():
    stem = lambda x, y0=0.0, y1=1.0, w=BROAD, feet=(1, 1): [([(x, y0), (x + 0.012, (y0 + y1) / 2), (x, y1)], (w * 1.05, w * 0.92, w * 1.05))] + [([(x - 0.13, y - 0.012), (x + 0.13, y + 0.018)], (0.030, 0.062)) for y, on in ((y0 + 0.012, feet[0]), (y1 - 0.018, feet[1])) if on]
    bar = lambda x0, x1, y: [([(x0, y), (x1 - 0.05, y + 0.012), (x1, y + 0.02)], (THIN * 0.8, THIN, THIN * 1.7))]
    line = lambda a, b, w: [([a, b], (w, w * 0.94))]

    def bow(cx, cy, rx, ry, a, b, n=7):
        ts = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
        return [([(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in ts], [THIN + (BROAD - THIN) * abs(math.cos(t + 0.30)) ** 1.5 for t in ts])]
    return {
        'A': (line((0.03, 0), (0.37, 1), THIN) + line((0.36, 1.03), (0.72, 0), BROAD) + bar(0.16, 0.58, 0.33) + [([(-0.07, 0.0), (0.14, 0.02)], (0.03, 0.05)), ([(0.60, 0.0), (0.84, 0.02)], (0.03, 0.05))], 0.78),
        'C': (bow(0.44, 0.5, 0.38, 0.48, 48, 312, 9), 0.72),
        'D': (stem(0.13) + bow(0.17, 0.5, 0.50, 0.47, 90, -90, 8), 0.74),
        'E': (stem(0.13) + bar(0.13, 0.52, 0.96) + bar(0.13, 0.46, 0.52) + bar(0.13, 0.55, 0.03), 0.56),
        'G': (bow(0.44, 0.5, 0.38, 0.48, 48, 318, 9) + stem(0.70, 0.05, 0.42, BROAD * 0.85, (0, 1)), 0.80),
        'H': (stem(0.13) + stem(0.70) + bar(0.13, 0.70, 0.52), 0.83),
        'I': (stem(0.13), 0.26),
        'K': (stem(0.13) + line((0.17, 0.44), (0.62, 1.0), THIN) + line((0.28, 0.58), (0.72, -0.02), BROAD), 0.74),
        'L': (stem(0.13) + bar(0.13, 0.55, 0.03), 0.55),
        'N': (stem(0.10, w=THIN) + line((0.09, 1.02), (0.70, 0.0), BROAD) + stem(0.70, w=THIN, feet=(0, 1)), 0.80),
        'O': (bow(0.46, 0.5, 0.38, 0.48, 0, 360, 14), 0.90),
        'R': (stem(0.13) + bow(0.17, 0.74, 0.36, 0.23, 90, -90, 7) + line((0.30, 0.52), (0.72, -0.02), BROAD), 0.74),
        'S': ([([(0.52, 0.83), (0.42, 0.96), (0.27, 0.98), (0.12, 0.88), (0.12, 0.71), (0.29, 0.54), (0.46, 0.38), (0.50, 0.20), (0.38, 0.04), (0.20, 0.01), (0.05, 0.15)], (THIN * 1.5, THIN, THIN, 0.12, 0.14, BROAD, 0.155, 0.13, THIN * 1.1, THIN, THIN * 1.5))], 0.58),
        'T': (stem(0.35, feet=(1, 0)) + [([(0.0, 0.93), (0.04, 0.97), (0.66, 0.985), (0.72, 1.02)], (THIN * 1.5, THIN, THIN, THIN * 1.6))], 0.70),
        'U': (stem(0.13, 0.30, 1.0, feet=(0, 1)) + [([(0.13, 0.32), (0.17, 0.12), (0.30, 0.02), (0.46, 0.04), (0.60, 0.16), (0.64, 0.34)], (BROAD, 0.14, THIN * 1.2, THIN, THIN * 1.1, THIN * 1.1))] + stem(0.64, 0.30, 1.0, THIN * 1.1, (0, 1)), 0.76),
        'V': (line((0.03, 1.0), (0.37, 0.0), BROAD) + line((0.37, 0.0), (0.70, 1.0), THIN) + [([(-0.08, 0.98), (0.16, 1.0)], (0.03, 0.055)), ([(0.60, 0.98), (0.82, 1.0)], (0.03, 0.055))], 0.76),
        'W': (line((0.03, 1.0), (0.30, 0.0), BROAD) + line((0.30, 0.0), (0.52, 0.92), THIN) + line((0.50, 1.0), (0.78, 0.0), BROAD) + line((0.78, 0.0), (1.04, 1.0), THIN) + [([(-0.08, 0.98), (0.16, 1.0)], (0.03, 0.055)), ([(0.94, 0.98), (1.14, 1.0)], (0.03, 0.055))], 1.08),
        'Y': (line((0.03, 1.0), (0.37, 0.46), BROAD) + line((0.37, 0.46), (0.68, 1.0), THIN) + stem(0.37, 0.0, 0.48, feet=(1, 0)), 0.72),
        '-': ([([(0.02, 0.44), (0.30, 0.47)], (THIN * 1.3, THIN * 1.5))], 0.32),
        '.': ([([(0.03, 0.50), (0.15, 0.50)], (0.05, 0.13)), ([(0.15, 0.50), (0.25, 0.51)], (0.13, 0.04))], 0.28),             # the point a painter puts between words
    }


CAPS = _capitals()
