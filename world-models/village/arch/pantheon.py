# The Pantheon's outside (SPEC.md: world frame, no placement): the drum with its eight slits, the stepped rings
# and the shallow dome, the block behind the porch with the passage to the door, the stylobate and its three
# risers, sixteen columns, the entablature and the pediment. The room itself is not here: every face looks
# outward, so from inside the room (whose own walls stand in front) nothing of this shows in the slits or the oculus.
import math
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import GROUND, TRIM, WALL, Model, spans            # noqa: E402
from _parts import column                                   # noqa: E402

R, SEG = 17.6, 48
SLIT = math.degrees(math.asin(0.25 / R))                    # half the 0.5 m gap, as an angle
BLOCK = math.degrees(math.asin(11.0 / R))                   # the block behind the porch hides the drum this far each side
COLS = [(-10.15 + 2.9 * i, 30.5) for i in range(8)] + [(-10.15 + 2.9 * i, z) for z in (27.2, 23.9) for i in (0, 2, 5, 7)]
H = 9.2
m = Model('pantheon')

# The drum: between each two slits an arc of wall, its face carried down to the town's ground.
rows = [(R, 0.6), (R, 2.4), (R, 4.55), (R, 6.8), (R, 9.0), (R, 12.6)]
for k in range(8):
    a0, a1 = 22.5 + 45 * k + SLIT, 22.5 + 45 * (k + 1) - SLIT
    south = lambda a, y: abs((a + 180) % 360 - 180) < BLOCK - 2.6 and y < 12.4
    if k in (2, 3, 4):                                      # the north side, which nobody stands behind: a plain arc
        m.lathe(WALL, [(R, GROUND - 0.15), (R, 12.6)], 4, a0=a0, a1=a1)
        continue
    n = 5
    m.lathe(WALL, rows, n, a0=a0, a1=a1, leave=south)
    for prof in ([(17.95, GROUND - 0.15), (17.95, 0.25), (R, 0.62)],
                 [(R, 4.5), (17.8, 4.62), (17.8, 4.95), (R, 5.08)],
                 [(R, 8.9), (17.8, 9.02), (17.8, 9.35), (R, 9.48)]):
        m.lathe(TRIM, prof, n, a0=a0, a1=a1, leave=lambda a, y: south(a, y))
for k in range(8):
    # The slit: jambs, a sill and a head round a strip that looks outward only.
    b = math.radians(22.5 + 45 * k)
    if k in (2, 3, 4, 5):
        with m.at(R * math.sin(b), 0, R * math.cos(b), math.degrees(b)):
            m.face('glow-slit', [(-0.25, 0.7, -0.1), (0.25, 0.7, -0.1), (0.25, 9.2, -0.1), (-0.25, 9.2, -0.1)], (0, 0, 1))
            for y0, y1 in ((GROUND - 0.15, 0.7), (9.2, 12.6)):
                m.face(WALL, [(-0.25, y0, 0), (0.25, y0, 0), (0.25, y1, 0), (-0.25, y1, 0)], (0, 0, 1))
    elif k in (1, 6):
        with m.at(R * math.sin(b), 0, R * math.cos(b), math.degrees(b)):
            for sx in (-1, 1):
                m.box(TRIM, *sorted((sx * 0.25, sx * 0.47)), 0.7, 9.25, -0.1, 0.09, skip='kb')
                m.face(TRIM, [(sx * 0.25, 0.7, 0.0), (sx * 0.25, 9.2, 0.0), (sx * 0.25, 9.2, -0.14), (sx * 0.25, 0.7, -0.14)], (-sx, 0, 0))
                m.face(WALL, [(sx * 0.25, GROUND, 0.0), (0, GROUND, 0.0), (0, 0.7, 0.0), (sx * 0.25, 0.7, 0.0)], (0, 0, 1))
                m.face(WALL, [(sx * 0.25, 9.2, 0.0), (0, 9.2, 0.0), (0, 12.6, 0.0), (sx * 0.25, 12.6, 0.0)], (0, 0, 1))
            m.box(TRIM, -0.56, 0.56, 0.5, 0.72, -0.2, 0.26, skip='k', ch=0.03)
            m.box(TRIM, -0.52, 0.52, 9.05, 9.5, -0.2, 0.26, skip='k')
            m.face('glow-slit', [(-0.25, 0.7, -0.14), (0.25, 0.7, -0.14), (0.25, 9.2, -0.14), (-0.25, 9.2, -0.14)], (0, 0, 1))

# The cornice under the rings, the three stepped rings, the dome and the collar round the oculus.
arcs = ((18, dict(a0=-120, a1=120)), (6, dict(a0=120, a1=240)))    # fine toward the town, coarse behind
for n, arc in arcs:
    m.lathe(TRIM, [(R, 12.45), (17.76, 12.55), (17.76, 12.86), (17.98, 12.94), (17.98, 13.18), (17.1, 13.24)], n, **arc)
    m.lathe('stone-massing', [(17.1, 13.2), (17.1, 13.9), (16.3, 13.92), (16.3, 14.5), (15.5, 14.52), (15.5, 15.1), (14.9, 15.12)], n, **arc)
dome = [(14.9, 15.1), (12.8, 16.05), (9.8, 16.84), (6.4, 17.35), (4.4, 17.55)]
steps = [dome[0]]
for (r0, y0), (r1, y1) in zip(dome, dome[1:]):              # shallow rings; nobody in the town sees more than its edge
    steps += [(r1, y1)]
m.lathe('stone-massing', steps, 12, spread=0.03)
m.lathe(TRIM, [(4.4, 17.55), (4.4, 17.72), (3.75, 17.76), (3.75, 17.9), (3.2, 17.92)], 12)

# The block behind the porch: outer walls and front, the passage through it to the door's reveal.
X0, X1, ZF, TOP = 3.2, 11.0, 22.0, 12.6
heights = [GROUND - 0.15, 1.2, 4.5, 6.8, 9.0]
for sx in (-1, 1):
    side = (sx, 0, 0)
    zb = math.sqrt(R * R - X1 * X1)
    m.grid(WALL, (sx * X1, 0, 0), (0, 0, 1), (0, 1, 0), spans(zb, ZF, 2.2), heights + [11.0, TOP], side)
    for y0, y1, p in ((GROUND - 0.15, 0.3, 0.2), (4.55, 5.0, 0.14), (8.95, 9.4, 0.14)):
        a, b = sorted((sx * X1, sx * (X1 + p)))
        m.box(TRIM, a, b, y0, y1, zb - 0.3, ZF + (0 if y0 > 0 else 0.0), skip='k' + ('l' if sx > 0 else 'r'), ch=0.05)
    a, b = sorted((sx * (X1 - 0.9), sx * (X1 + 0.16)))       # the anta: the corner pier that answers the columns
    m.box(WALL, a, b, 0.52, H - 0.72, ZF - 1.05, ZF + 0.16, skip='ktb', step=2.4)
    m.box(TRIM, a - 0.1, b + 0.1, 0, 0.5, ZF - 1.15, ZF + 0.26, skip='kb', ch=0.04)
    m.box(TRIM, a - 0.06, b + 0.06, H - 0.72, H - 0.5, ZF - 1.1, ZF + 0.22, skip='k')
    m.box(TRIM, a - 0.14, b + 0.14, H - 0.4, H, ZF - 1.2, ZF + 0.3, skip='k')
    m.box(WALL, a, b, H - 0.5, H - 0.4, ZF - 1.05, ZF + 0.16, skip='ktb')
    # The front, with a deep square niche in it, stepped twice.
    with m.at(0, 0, ZF):
        lo, hi = sorted((sx * X0, sx * X1))
        ys = [(-0.02, 0.1, TRIM), (0.4, 0.1, TRIM), (0.46, 0.0, WALL), (2.0, 0.0, WALL), (4.2, 0.0, WALL), (6.6, 0.0, WALL), (H + 0.75, 0.0, WALL)]
        niche = dict(x=sx * 6.6, w=2.9, y0=1.05, y1=6.4, depth=0.9, back=WALL, jamb=WALL, floor=TRIM)
        m.wall(lo, hi, ys, [niche], corners=(False, False), step=2.0)
        m.frame(TRIM, sx * 6.6, 2.9, 1.05, 6.4, wide=0.3, proud=0.1, sill=0.16)
        m.box(TRIM, sx * 6.6 - 1.95, sx * 6.6 + 1.95, 6.7, 6.92, 0, 0.26, skip='kt')
    # The passage wall, a dado and a string course on it.
    m.grid(WALL, (sx * X0, 0, 0), (0, 0, 1), (0, 1, 0), spans(15.77, ZF, 1.6), [-0.02] + heights[1:], (-sx, 0, 0))
    for y0, y1, p in ((-0.02, 0.4, 0.07), (4.6, 4.95, 0.07)):
        a, b = sorted((sx * X0, sx * (X0 - p)))
        m.box(TRIM, a, b, y0, y1, 15.77, ZF + (0.1 if y0 < 1 else 0.02), skip='bk' + ('r' if sx > 0 else 'l'), step=2, ch=0.03)
# The end of the passage: the wall over and beside the door, its frame stepped twice, a sunk panel above.
with m.at(0, 0, 15.77):
    m.wall(-X0, X0, [(-0.02, 0.0, WALL), (2.0, 0.0, WALL), (4.4, 0.0, WALL), (5.6, 0.0, WALL), (7.6, 0.0, WALL), (9.0, 0.0, WALL)],
           [dict(x=0, w=5.0, y0=-0.02, y1=4.2, depth=0.0, back=None, floor=WALL)], corners=(False, False), step=1.7)
    for sx in (-1, 1):
        m.box(TRIM, *sorted((sx * 2.5, sx * 2.78)), 0, 4.2, 0, 0.16, skip='kbt', step=1.5)
        m.box(TRIM, *sorted((sx * 2.78, sx * 3.0)), 0, 4.48, 0, 0.09, skip='kb', step=1.5)
    m.box(TRIM, -2.78, 2.78, 4.2, 4.5, 0, 0.16, skip='k', step=2)
    m.box(TRIM, -3.12, 3.12, 4.5, 4.78, 0, 0.3, skip='k', ch=0.06, step=2)
    for w, y0, y1, p in ((4.4, 5.3, 8.3, 0.1),):
        for sx in (-1, 1):
            m.box(TRIM, *sorted((sx * (w / 2 - 0.22), sx * w / 2)), y0, y1, 0, p, skip='ktb')
        m.box(TRIM, -w / 2, w / 2, y1 - 0.22, y1, 0, p, skip='k')
        m.box(TRIM, -w / 2, w / 2, y0, y0 + 0.22, 0, p, skip='k')
        m.face('stone-inset', [(-w / 2 + 0.22, y0 + 0.22, 0.01), (w / 2 - 0.22, y0 + 0.22, 0.01), (w / 2 - 0.22, y1 - 0.22, 0.01), (-w / 2 + 0.22, y1 - 0.22, 0.01)], (0, 0, 1))
m.box(TRIM, -X0, X0, 9.0, H, ZF - 0.02, ZF, skip='kblr')
m.grid(TRIM, (0, H, 0), (1, 0, 0), (0, 0, 1), [-X0, X0], [ZF - 0.02, ZF], (0, -1, 0))
m.grid(WALL, (0, 9.0, 0), (1, 0, 0), (0, 0, 1), [-X0, 0, X0], spans(15.77, ZF, 2.2), (0, -1, 0))
# The block's own cornice and roof, seen over the porch's roof on either side.
m.around(TRIM, -X1, X1, 13.0, ZF, [(0, 11.95), (0.1, 12.03), (0.1, 12.25), (0.3, 12.45), (0.3, 12.72), (0.22, 12.8), (-0.2, 12.84)], sides='frl', step=4)
for sx in (-1, 1):
    m.grid(WALL, (0, 0, ZF), (1, 0, 0), (0, 1, 0), sorted((sx * X1, sx * X0)), [H + 0.7, TOP], (0, 0, 1))
m.grid('stone-massing', (0, 12.82, 0), (1, 0, 0), (0, 0, 1), spans(-11.1, 11.1, 4), [13.6, 17.5, ZF + 0.15], (0, 1, 0))

# The stylobate and its three risers, in slabs whose tones differ a little.
TOP_Y = 0.004                                               # the room's own door floor lies at -0.002 as far as z = 21.76
xs = spans(-11.5, 11.5, 2.9)
for z0, z1 in zip(spans(15.77, 31.5, 3.2), spans(15.77, 31.5, 3.2)[1:]):
    for x0, x1 in zip(xs, xs[1:]):
        if z1 <= ZF and (x1 <= -X0 or x0 >= X0):
            continue
        m.face('stone-floor', [(x0, TOP_Y, z0), (x1, TOP_Y, z0), (x1, TOP_Y, z1), (x0, TOP_Y, z1)], (0, 1, 0), m.jitter(0.07))
for i, (z, x) in enumerate(((31.5, 11.5), (31.95, 11.95), (32.4, 12.4))):
    y1, y0 = TOP_Y - 0.15 * i, TOP_Y - 0.15 * (i + 1)
    low = y0 - (0.16 if i == 2 else 0.0)
    cut = spans(-x, x, 2.9)
    for a, b in zip(cut, cut[1:]):
        tone = m.jitter(0.06)
        m.face(TRIM, [(a, low, z), (b, low, z), (b, y1 - 0.025, z), (a, y1 - 0.025, z)], (0, 0, 1), tone)
        m.face(TRIM, [(a, y1 - 0.025, z), (b, y1 - 0.025, z), (b, y1, z - 0.025), (a, y1, z - 0.025)], (0, 1, 1), tone)
        if i < 2:
            m.face('stone-floor', [(a, y0, z), (b, y0, z), (b, y0, z + 0.45), (a, y0, z + 0.45)], (0, 1, 0), tone)
    for sx in (-1, 1):
        m.grid(TRIM, (sx * x, 0, 0), (0, 0, 1), (0, 1, 0), spans(13.5, z, 5), [low, y1], (sx, 0, 0))
        m.grid('stone-floor', (0, y1, 0), (1, 0, 0), (0, 0, 1), sorted((sx * (x - 0.47), sx * x)) if i else sorted((sx * X1, sx * x)), spans(13.5, z, 5) if i else [13.5, ZF], (0, 1, 0))

for x, z in COLS:
    column(m, x, z, H, 0.62, y=TOP_Y, near=z > 30)

# The entablature: beams from column to column with the ceiling set up between them.
E = 11.05
FZ = 31.25
for y0, y1, p in ((H, H + 0.34, 0.0), (H + 0.34, H + 0.7, 0.07)):   # the architrave's two faces
    m.box(TRIM, -E - p, E + p, y0, y1, ZF, FZ + p, skip='bkt', step=2.9)
m.grid(TRIM, (0, H + 0.34, 0), (1, 0, 0), (0, 0, 1), [-E - 0.07, E + 0.07], [FZ, FZ + 0.07], (0, -1, 0))
beam = 0.62
lines_x = [-10.15, -4.35, 4.35, 10.15]
lines_z = [ZF + 0.35, 23.9, 27.2, 30.5]
def soffit(a, b, c, d, y):
    m.grid(TRIM, (0, y, 0), (1, 0, 0), (0, 0, 1), spans(a, b, 2.2), spans(c, d, 2.2), (0, -1, 0))
bx = [(-E, -10.15 + beam), (-4.35 - beam, -4.35 + beam), (4.35 - beam, 4.35 + beam), (10.15 - beam, E)]
bz = [(ZF, ZF + 0.5), (23.9 - beam, 23.9 + beam), (27.2 - beam, 27.2 + beam), (30.5 - beam, FZ)]
for a, b in bx:
    soffit(a, b, ZF, FZ, H)
for (a, b), (c, d) in zip(bx, bx[1:]):
    for p, q in bz:
        soffit(b, c, p, q, H)
    for (p, q), (r, s) in zip(bz, bz[1:]):                    # a coffer: stepped once, its bed above
        for inset, y0, y1 in ((0.0, H, H + 0.42), (0.38, H + 0.42, H + 0.8)):
            x0, x1, z0, z1 = b + inset, c - inset, q + inset, r - inset
            m.grid(TRIM, (x0, 0, 0), (0, 0, 1), (0, 1, 0), [z0, z1], [y0, y1], (1, 0, 0))
            m.grid(TRIM, (x1, 0, 0), (0, 0, 1), (0, 1, 0), [z0, z1], [y0, y1], (-1, 0, 0))
            m.grid(TRIM, (0, 0, z0), (1, 0, 0), (0, 1, 0), [x0, x1], [y0, y1], (0, 0, 1))
            m.grid(TRIM, (0, 0, z1), (1, 0, 0), (0, 1, 0), [x0, x1], [y0, y1], (0, 0, -1))
        i = 0.38
        for x0, x1, z0, z1 in ((b, b + i, q, r), (c - i, c, q, r), (b + i, c - i, q, q + i), (b + i, c - i, r - i, r)):
            m.grid(TRIM, (0, H + 0.42, 0), (1, 0, 0), (0, 0, 1), [x0, x1], [z0, z1], (0, -1, 0))
        m.grid('stone-inset', (0, H + 0.8, 0), (1, 0, 0), (0, 0, 1), spans(b + i, c - i, 2.8), [q + i, r - i], (0, -1, 0))
# The frieze with its sunk band, then the cornice on plain blocks.
CY = 10.5
m.box(TRIM, -E, E, H + 0.7, CY - 0.18, ZF, FZ, skip='bktf', step=3)
band = [(H + 0.7, 0.07, TRIM), (H + 0.76, 0.0, TRIM), (H + 0.8, 0.0, TRIM), (CY - 0.24, 0.0, TRIM), (CY - 0.18, 0.0, TRIM)]
with m.at(0, 0, FZ):
    m.wall(-E, E, band, [dict(x=0, w=20.0, y0=H + 0.8, y1=CY - 0.24, depth=0.07, back='stone-inset', jamb=TRIM, floor=TRIM)], corners=(False, False))
OUT = 0.62
m.around(TRIM, -E, E, ZF, FZ, [(0.0, CY - 0.2), (0.12, CY - 0.16), (0.12, CY - 0.02), (OUT - 0.08, CY - 0.02), (OUT - 0.08, CY + 0.14), (OUT, CY + 0.2), (OUT, CY + 0.32)], sides='frl', step=3)
for i in range(29):
    x = -11.06 + 0.79 * i
    m.box(TRIM, x - 0.13, x + 0.13, CY - 0.17, CY - 0.02, FZ + 0.12, FZ + OUT - 0.14, skip='kt')

# The pediment: a sunk field between raking cornices stepped three times.
W, RISE, B = E + OUT, 3.45, CY + 0.32
pitch = RISE / W
m.face('stone-inset', [(-W + 1.9, B + 0.1, FZ - 0.28), (W - 1.9, B + 0.1, FZ - 0.28), (0, B + RISE - 0.52, FZ - 0.28)], (0, 0, 1))
rake = [(0.0, 0.62), (0.3, 0.42), (0.56, 0.0)]                 # (below the roof line, how far back from the cornice's face)
for sx in (-1, 1):
    def strip(d0, d1, z):                                     # a sloping band d0..d1 below the roof line, facing south
        m.face(TRIM, [(sx * (W - d0 / pitch * 0 ), B - d0 + 0.0, z), (0, B + RISE - d0, z), (0, B + RISE - d1, z), (sx * (W - (d1 - 0) / pitch), B, z) if d1 / pitch < W else (0, B, z)], (0, 0, 1))
    bands = [(-0.12, 0.2, FZ + OUT - 0.04), (0.2, 0.36, FZ + OUT - 0.2), (0.36, 0.62, FZ + 0.12)]
    prev = None
    for d0, d1, z in bands:
        ends = lambda d: sx * min(W, (B + RISE - d - B) / pitch)
        m.face(TRIM, [(ends(d0), max(B, B + RISE - d0 - abs(ends(d0)) * pitch), z), (0, B + RISE - d0, z), (0, B + RISE - d1, z), (ends(d1), B, z)] + ([(ends(d0), B, z)] if d0 < 0 else []), (0, 0, 1))
        back = {0: FZ + OUT - 0.2, 1: FZ + 0.12, 2: FZ - 0.28}[bands.index((d0, d1, z))]
        m.face(TRIM, [(ends(d1), B, z), (0, B + RISE - d1, z), (0, B + RISE - d1, back), (ends(d1), B, back)], (-sx * pitch, -1, 0))
    for i in range(14):                                       # the blocks climb the slope too
        x = sx * (0.395 + 0.79 * i)
        y = B + RISE - 0.36 - abs(x) * pitch
        if y < B + 0.24:
            break
        p, q = x - 0.13, x + 0.13
        lo = lambda u: B + RISE - 0.36 - abs(u) * pitch
        m.prism(TRIM, [(p, lo(p) - 0.15), (q, lo(q) - 0.15), (q, lo(q)), (p, lo(p))], 'xy', FZ + 0.12, FZ + OUT - 0.24, caps='b', skip=(2,))
m.grid(TRIM, (0, B, 0), (1, 0, 0), (0, 0, 1), [-W, 0, W], [FZ - 0.28, FZ + OUT], (0, 1, 0))
with m.at(0, B + 1.42, FZ - 0.28):                          # the medallion's frame; after hours it is lit
    n = 16
    ring = lambda r, z: [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n + 1)]
    for (r0, z0), (r1, z1) in (((0.86, 0.02), (0.86, 0.16)), ((0.86, 0.16), (1.08, 0.16)), ((1.08, 0.16), (1.08, 0.0))):
        for a, b, c, d in zip(ring(r0, z0), ring(r0, z0)[1:], ring(r1, z1)[1:], ring(r1, z1)):
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            m.face(TRIM, [a, b, c, d], (0, 0, 1) if r0 != r1 else ((mid[0], mid[1], 0) if r0 > 1 else (-mid[0], -mid[1], 0)))
    with m.into('night'):
        m.face('glow-seal', ring(0.86, 0.05)[:-1], (0, 0, 1))
with m.into('night'):                                       # two lanterns hung in the porch, or the passage is a black hole after hours
    for sx in (-1, 1):
        with m.at(sx * 2.9, 5.2, 25.5):
            m.box('paint-iron', -0.02, 0.02, 0.4, 4.8, -0.02, 0.02, skip='tbk')
            m.lathe('paint-iron', [(0.34, 0.0), (0.0, 0.42)], 4, start=45)
            m.lathe('paint-iron', [(0.0, -0.62), (0.26, -0.56)], 4, start=45)
            with m.light('lantern'):
                m.box('glow-lantern', -0.15, 0.15, -0.56, 0.0, -0.15, 0.15, skip='tb')

# The porch's roof, its ridge along z, running back into the drum.
for register, mat in (('day', 'paint-tile'), ('night', 'paint-slate')):
    with m.into(register):
        zs = spans(16.9, FZ + OUT - 0.02, 5.0)
        n = 2
        for sx in (-1, 1):
            top = lambda i: (sx * (W + 0.1) * (1 - i / n), B + 0.1 + (RISE + 0.03) * i / n)
            for i in range(n):
                (xa, ya), (xb, yb) = top(i), top(i + 1)
                for a, b in zip(zs, zs[1:]):
                    tone = m.jitter(0.16)
                    m.face(mat, [(xa, ya + 0.09, a), (xa, ya + 0.09, b), (xb, yb + 0.02, b), (xb, yb + 0.02, a)], (sx * 0.3, 1, 0), tone)
                    m.face(mat, [(xa, ya, a), (xa, ya, b), (xa, ya + 0.09, b), (xa, ya + 0.09, a)], (sx, 0, 0), tone * 0.85)
            m.face('paint-tileDark', [(sx * (W + 0.1), B + 0.02, FZ + OUT + 0.02), (sx * (W + 0.1), B + 0.2, FZ + OUT + 0.02), (0, B + RISE + 0.22, FZ + OUT + 0.02), (0, B + RISE + 0.02, FZ + OUT + 0.02)], (0, 0, 1))
            m.grid('paint-tileDark', (0, B + 0.1, 0), (1, 0, 0), (0, 0, 1), sorted((sx * (W - 0.4), sx * (W + 0.14))), [16.9, FZ + OUT], (0, -1, 0), 0.8)
            if register == 'day':
                for z in spans(17.6, FZ + OUT - 0.1, 1.2):
                    a, b = (sx * (W + 0.14), B + 0.14), (sx * W * 0.8, B + 0.14 + RISE * 0.2)
                    for dz in (-1, 1):
                        m.face(mat, [(a[0], a[1], z + dz * 0.09), (a[0], a[1] + 0.17, z), (b[0], b[1] + 0.17, z), (b[0], b[1], z + dz * 0.09)], (0, 0.6, dz), 0.96)
                    m.face(mat, [(a[0], a[1], z - 0.09), (a[0], a[1], z + 0.09), (a[0], a[1] + 0.17, z)], (sx, 0, 0), 0.8)
        m.prism('paint-tileDark', [(-0.26, B + RISE + 0.02), (0.26, B + RISE + 0.02), (0.18, B + RISE + 0.32), (-0.18, B + RISE + 0.32)], 'xy', 17.0, FZ + OUT + 0.05, caps='b', skip=(0,))

m.finish({'look-back': ((7.5, 1.15, 67.5), (-1, 10.2, 20), 50), 'steps': ((-9, 1.15, 41), (1, 5.5, 25), 62), 'porch': ((1.5, 1.6, 29), (-1.5, 4.6, 16), 66),
          'side': ((-34, 6, 44), (0, 7, 14), 45), 'above': ((36, 30, 52), (0, 7, 8), 42)}, reach=1.7, ground=GROUND, rays=36)
