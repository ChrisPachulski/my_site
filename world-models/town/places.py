# The places that are not houses: the odeon, the fold, the walled garden, the shrine, the schola's
# porch and tower, the dovecote. Each gives a Model in its own frame, front toward +z.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np

import flora
import parts
import props
import tkit
from tkit import TAU, RAD, ball, block, box, cone, cylinder, geo, join, lathe, loft, merge, move, place, prism, scatter, shift, tube, turn, web


def odeon():
    """The small theatre. The orchestra's centre is the origin; the seats rise on the +z side and
    the stage stands across -z, facing them. Six tiers in four wedges, a stage with a scaenae frons
    of three doors between columns. Violet hangings by day; after hours the illusionist's lamps."""
    m = tkit.Model('odeon')
    R0, tread, rise, tiers = 4.2, 0.95, 0.42, 5
    seg = 12 if web() else 36

    def half_ring(r0, r1, y0, y1, a0=-88, a1=88):
        rings = []
        for i in range(seg + 1):
            a = (a0 + (a1 - a0) * i / seg) * RAD
            s, c = math.sin(a), math.cos(a)
            rings.append([(r0 * s, y0, r0 * c), (r1 * s, y0, r1 * c), (r1 * s, y1, r1 * c), (r0 * s, y1, r0 * c)])
        return loft(rings)
    m.add('stone-paving-inset', lathe([(0, -0.05), (R0, -0.05), (R0, 0.03), (0, 0.03)], seg * 2))
    m.add('stone-marble', lathe([(0, 0.03), (1.2, 0.03), (1.2, 0.045), (0, 0.045)], 24))
    for k in range(tiers):
        r0 = R0 + tread * k
        m.add('stone-travertine', half_ring(r0, r0 + tread + 0.02, -0.1, rise * (k + 1)))
        if not web():                                                # the seat's nosing and its foot-rest groove
            m.add('stone-marble', half_ring(r0 - 0.03, r0 + 0.12, rise * (k + 1) - 0.08, rise * (k + 1) + 0.015))
        m.anchor('seat%d' % k, 0, rise * (k + 1), r0 + 0.45, 180)
    rb = R0 + tread * tiers
    m.add('stone-tufa', half_ring(rb, rb + 0.7, -0.1, rise * tiers + 1.2))
    m.add('stone-travertine', half_ring(rb - 0.06, rb + 0.76, rise * tiers + 1.2, rise * tiers + 1.36))
    # radial stairs cut the tiers into wedges: a half step before each tier
    for a in (-45, 0, 45):
        st = [block(-0.45, 0.45, rise * k - 0.02, rise * (k + 0.5), R0 + tread * k - 0.42, R0 + tread * k + 0.03, bevel=0.012) for k in range(tiers)]
        m.add('stone-travertine', geo(join(*st)).xf(place(0, 0, 0, a)))
    for s in (-1, 1):                                                 # the end walls (analemmata) with a ball finial
        w = block(-0.35, 0.35, -0.1, rise * tiers + 1.36, R0 - 0.2, rb + 0.7, bevel=0.03)
        wedge = prism([(R0 - 0.2, 0.9), (rb + 0.7, rise * tiers + 1.36), (rb + 0.7, -0.1), (R0 - 0.2, -0.1)], -0.35, 0.35, 'x', 0.03)
        w.free()
        m.add('stone-tufa', geo(wedge).xf(place(0, 0, 0, s * 91)))
        m.add('stone-marble', geo(ball(0.2, (0, 1.08, R0 - 0.05), 2)).xf(place(0, 0, 0, s * 91)))
    # the stage
    SW, SD, SH = 13.0, 3.4, 1.15
    z1 = -R0 - 0.3
    z0 = z1 - SD
    m.add('stone-travertine', block(-SW / 2, SW / 2, -0.1, SH, z0, z1, bevel=0.02))
    m.add('stone-timber', tkit.slab_grid(-SW / 2 + 0.1, SW / 2 - 0.1, z0 + 0.1, z1 - 0.1, SH + 0.03, 2 if web() else 6, 3 if web() else 14, thick=0.05, joint=0.01, seed='stage'))
    if not web():                                                     # the pulpitum's front: niches, round and square by turns
        for k in range(7):
            x = -SW / 2 + SW * (k + 0.5) / 7
            if k % 2:
                m.add('stone-dark', block(x - 0.45, x + 0.45, 0.12, 0.92, z1 - 0.02, z1 + 0.006, bevel=0))
                m.add('stone-marble', join(block(x - 0.55, x - 0.45, 0.06, 0.98, z1, z1 + 0.05, bevel=0.01), block(x + 0.45, x + 0.55, 0.06, 0.98, z1, z1 + 0.05, bevel=0.01), block(x - 0.55, x + 0.55, 0.92, 0.98, z1, z1 + 0.05, bevel=0.01)))
            else:
                for v in tkit.voussoirs(0.8, 0.45, 0.06, thick=0.1, n=7, proud=0.05, key=1.0):
                    m.add('stone-marble', move(v, x, 0, z1))
                m.add('stone-dark', move(prism(tkit.arch_outline(0.8, 0.45, 8), -0.02, 0.006, 'z'), x, 0.02, z1))
    for s in (-1, 1):
        m.add('stone-travertine', tkit.steps(1.4, 0.3, SH / 5, 5, (s * (SW / 2 - 1.0), 0, z1 + 1.5)))
    # scaenae frons
    FH = 7.2
    fz = z0 + 0.5
    ops = [{'u': SW / 2 + dx, 'w': w_, 'y0': SH, 'y1': SH + h_, 'arch': arch_} for dx, w_, h_, arch_ in ((-4.0, 1.5, 2.6, False), (0.0, 2.0, 2.3, True), (4.0, 1.5, 2.6, False))]
    G = shift(-SW / 2, 0, fz)
    m.add('stone-plaster', geo(parts.wall(SW, -0.1, FH, 0.8, ops)).xf(G))
    m.add('stone-plaster', block(-SW / 2, SW / 2, -0.1, FH, fz - 1.02, fz - 0.905, bevel=0))      # its back, plain: the doors' dark stood out of it
    for o in ops:
        if o['arch']:
            parts.arch_dress(m, G, o, depth=0.5, mat='stone-marble')
        else:
            x = o['u']
            m.add('stone-marble', geo(join(block(x - 0.95, x - 0.75, SH, o['y1'] + 0.2, -0.05, 0.1, bevel=0.02), block(x + 0.75, x + 0.95, SH, o['y1'] + 0.2, -0.05, 0.1, bevel=0.02),
                                           block(x - 1.05, x + 1.05, o['y1'], o['y1'] + 0.3, -0.05, 0.16, bevel=0.02), prism([(x - 1.1, o['y1'] + 0.3), (x + 1.1, o['y1'] + 0.3), (x, o['y1'] + 0.85)], -0.05, 0.14, 'z', 0.015))).xf(G))
        m.add('stone-dark', geo(block(o['u'] - o['w'] / 2 - 0.2, o['u'] + o['w'] / 2 + 0.2, SH, o['y1'] + 1.2, -0.9, -0.78, bevel=0)).xf(G))
    col = tkit.column(3.4, 0.2, 16, 'corinth')
    cg = merge([geo(v) for v in col.values()])
    xs = [-5.6, -2.4, -1.5, 1.5, 2.4, 5.6]
    m.add('stone-marble', scatter(cg, [place(x, SH, fz + 0.55) for x in xs]))
    m.add('stone-marble', block(-SW / 2 + 0.3, SW / 2 - 0.3, SH + 3.4, SH + 3.85, fz - 0.05, fz + 0.85, bevel=0.03))
    col2 = tkit.column(2.2, 0.15, 0, 'tuscan')
    cg2 = merge([geo(v) for v in col2.values()])
    m.add('stone-marble', scatter(cg2, [place(x, SH + 3.85, fz + 0.5) for x in xs]))
    parts.cornice(m, -SW / 2, SW / 2, fz - 0.8, fz + 0.7, FH - 0.15, 'shell', size=1.1)
    m.add('stone-tile', block(-SW / 2 - 0.3, SW / 2 + 0.3, FH + 0.3, FH + 0.42, fz - 1.1, fz + 1.0, bevel=0.03))
    if not web():                                                     # niches with statues' plinths in the upper order
        for x in (-4.0, 0.0, 4.0):
            m.add('stone-dark', move(prism(tkit.arch_outline(1.0, 1.3, 8), -0.06, 0.008, 'z'), x, SH + 4.05, fz))
            sub = props.bust(('niche', x))
            m.take(sub, place(x, SH + 3.95, fz + 0.12, 0, 0.8))
    # hangings
    for layer, mat in (('day', 'stone-cloth-violet'), ('night', 'stone-cloth-violet')):
        for x in (-6.0, 6.0):
            c = block(x - 0.55, x + 0.55, SH + 0.6, FH - 0.9, fz + 0.02, fz + 0.05, bevel=0)
            if not web():
                tkit.dice(c, 0.3)
                for v in c.verts:
                    v.co.z += 0.05 * math.sin(v.co.x * 14)
            m.add(mat, c, layer)
            m.add('stone-gold', tube([(x - 0.65, FH - 0.88, fz + 0.06), (x + 0.65, FH - 0.88, fz + 0.06)], 0.03, 6), layer)
    for k in range(9):                                               # after hours: lamps along the stage's lip
        x = -SW / 2 + 0.6 + (SW - 1.2) * k / 8
        m.add('lit-violet', ball(0.1, (x, SH + 0.14, z1 - 0.2), 1), 'night')
        m.add('stone-bronze', move(lathe([(0, 0), (0.1, 0), (0.12, 0.05), (0, 0.05)], 8), x, SH + 0.03, z1 - 0.2), 'night')
    m.light((0, SH + 3.0, z1 + 0.6), 'lit-violet', 900.0, 0.5, 'night')
    m.light((0, 2.0, 2.0), 'lit-violet', 220.0, 0.5, 'night')
    m.anchor('stage', 0, SH + 0.05, (z0 + z1) / 2 + 0.3, 0)
    for k, (a, tier) in enumerate(((-30, 1), (-18, 3), (22, 2), (34, 4), (-58, 2), (60, 3))):
        tier = min(tier, tiers - 1)
        r = R0 + tread * tier + 0.5
        m.anchor('aud%d' % k, r * math.sin(a * RAD), rise * (tier + 1), r * math.cos(a * RAD), a + 180)
    return m


def fold():
    """The sheepfold, round the origin: a wattle fence of stakes and woven withies, a hurdle gate
    toward +x, a trough, hay, and a shed at the back: tiled by day, thatched after hours."""
    m = tkit.Model('fold')
    R = 8.6
    n = 20 if web() else 44
    gate_a = 90
    stakes, weave = [], []
    for i in range(n):
        a = 360 * i / n
        if abs(((a - gate_a + 180) % 360) - 180) < 8:
            continue
        s, c = math.sin(a * RAD), math.cos(a * RAD)
        h = 1.25 + 0.1 * math.sin(i * 2.3)
        stakes.append(join(tube([(R * s, -0.2, R * c), (R * s + 0.02 * math.sin(i), h, R * c)], [0.05, 0.035], 6), cone(0.04, 0.1, (R * s + 0.02 * math.sin(i), h, R * c), 6)))
    m.add('stone-timber', stakes)
    rows = 3 if web() else 7
    for j in range(rows):
        pts = []
        steps_ = n * 3
        for i in range(steps_ + 1):
            a = (gate_a + 8.2 + 343.6 * i / steps_) * RAD                 # from the one gatepost round to the other
            wob = 0.07 * math.sin(i * math.pi / 1.5 + j * math.pi)
            pts.append(((R + wob) * math.sin(a), 0.2 + 0.15 * j + 0.012 * math.sin(i * 0.7 + j), (R + wob) * math.cos(a)))
        weave.append(tube(pts, 0.022, 4))
    m.add('stone-bark', weave)
    gs, gc = math.sin(gate_a * RAD), math.cos(gate_a * RAD)
    hurdle = join(*[tube([(0, 0.2 + 0.24 * k, -1.2), (0, 0.2 + 0.24 * k, 1.2)], 0.025, 5) for k in range(5)], *[tube([(0, 0, z), (0, 1.3, z)], 0.035, 5) for z in (-1.2, 0, 1.2)],
                  tube([(0, 0.2, -1.2), (0, 1.16, 1.2)], 0.022, 5))
    turn(hurdle, 'y', 104, (0, 0, -1.2))                              # back against nothing: the way in stands open
    m.add('stone-timber', move(hurdle, R * gs, 0, R * gc))
    m.take(props.trough(), place(-2.0, 0, -3.5, 30))
    for k, (x, z, yaw) in enumerate(((-5.2, -4.4, 20), (-5.6, -3.4, 60), (-5.0, -4.0, 0))):
        m.take(props.hay(), place(x, 0.45 * (k == 2), z, yaw))
    # the shed
    SX, SZ, SW_, SD_ = 0.0, -11.5, 5.4, 4.0
    G = place(SX, 0, SZ, 15)
    sub = tkit.Model('shed')
    o = {'u': SW_ / 2, 'w': 1.6, 'y0': 0, 'y1': 2.0}
    sub.add('stone-plaster', geo(parts.wall(SW_, 0, 2.9, 0.4, [o])).xf(shift(-SW_ / 2, 0, SD_ / 2)))
    for yaw, ln, dist in ((90, SD_ - 0.8, SW_ / 2), (270, SD_ - 0.8, SW_ / 2), (180, SW_, SD_ / 2)):
        sub.add('stone-plaster', geo(parts.wall(ln, 0, 2.9, 0.4, [])).xf(place(0, 0, 0, yaw) @ shift(-ln / 2, 0, dist)))
    sub.add('stone-dado', [block(-SW_ / 2 - 0.02, SW_ / 2 + 0.02, 0, 0.9, -SD_ / 2 - 0.02, SD_ / 2 - 0.42, bevel=0)] + [block(*sorted((s * 0.8, s * (SW_ / 2 + 0.02))), 0, 0.9, SD_ / 2 - 0.42, SD_ / 2 + 0.02, bevel=0) for s in (-1, 1)])
    sub.add('stone-dark', block(-SW_ / 2 + 0.4, SW_ / 2 - 0.4, 0, 2.9, -SD_ / 2 + 0.4, SD_ / 2 - 0.4, bevel=0))
    sub.add('stone-timber', geo(join(block(-0.95, -0.8, 0, 2.15, -0.1, 0.06, bevel=0.01), block(0.8, 0.95, 0, 2.15, -0.1, 0.06, bevel=0.01), block(-1.0, 1.0, 2.0, 2.18, -0.1, 0.08, bevel=0.01))).xf(shift(0, 0, SD_ / 2)))
    parts.roof_tile(sub, -SW_ / 2, SW_ / 2, -SD_ / 2, SD_ / 2, 2.9, pitch=24, style='hip', over=0.45, layer='day', seed='shed')
    # thatch: a steep hipped cap, shaggy at the eaves
    th = lathe([(0, 2.8), (SW_ * 0.82, 2.8), (SW_ * 0.8, 3.0), (SW_ * 0.5, 4.5), (0.25, 5.9), (0, 5.95)], 4)
    turn(th, 'y', 45)
    bmesh.ops.scale(th, vec=(1.0, 1.0, SD_ / SW_ * 1.08), verts=th.verts)
    if not web():
        bmesh.ops.subdivide_edges(th, edges=th.edges[:], cuts=3)
        flora.rough(th, 0.12, 2.5, 5)
    sub.add('stone-thatch', th, 'night')
    parts.lantern(sub, place(1.3, 2.6, SD_ / 2 + 0.25), 'night', 70.0)
    m.take(sub, G)
    m.anchor('shepherd', 5.0, 0, 3.4, 110)
    m.anchor('dog', 6.2, 0, 5.2, 300)
    for k in range(8):
        a = (30 + 43 * k) * RAD
        d = 3.0 + 3.6 * ((k * 5) % 7) / 7
        m.anchor('sheep%d' % k, d * math.sin(a), 0, d * math.cos(a), (k * 97) % 360)
    m.anchor('fence', R * math.sin(140 * RAD), 1.3, R * math.cos(140 * RAD), 320)
    return m


def coping(T, H):
    """1.8 m of a garden wall's coping in tiles, each its own tone: six covers a side, lapped by the ridge."""
    r = tkit.rng('coping')
    import export_site
    V, N, K = [], [], []
    for i in range(6):
        x = -0.75 + 0.30 * i
        for s in (-1, 1):
            z = -T / 2 + s * (T / 2 + 0.075 + 0.02 * r.random())      # short of the eave: of a tile nobody is sent its underside
            P, Q, _ = export_site.corners(geo(tkit.tube([(x, H + 0.262, -T / 2 + s * 0.04), (x + 0.015 * (r.random() - 0.5), H + 0.072, z)], [0.056, 0.072], 6)))
            V.append(P), N.append(Q), K.append(np.tile([255.0, 255.0, 128 + 8 * round(12 * (r.random() - 0.5)), 255.0], (len(P), 1)))
    for i in range(4):
        x = -0.9 + 0.45 * i
        P, Q, _ = export_site.corners(geo(tkit.tube([(x - 0.01, H + 0.246, -T / 2), (x + 0.46, H + 0.256, -T / 2)], [0.098, 0.084], 8)))
        V.append(P), N.append(Q), K.append(np.tile([255.0, 255.0, 128 + 8 * round(12 * (r.random() - 0.5)), 255.0], (len(P), 1)))
    V = np.concatenate(V)
    return flora.Leafage(V, np.arange(len(V)), np.concatenate(N), np.concatenate(K))


def garden():
    """The walled garden, round its own centre; the gate is in the -x wall (the cardo side). Coped
    walls, an arched gate with its leaves open, four beds edged in box, gravel walks, a pergola
    with a vine over a pool, urns and a bench. Herbs and flowers by day; lit mushrooms after hours. What grows is the boards'; the site's
    is districts/south_garden.py (parts.SKIN is export_site.py's)."""
    m = tkit.Model('garden')
    W, D, H, T = 20.0, 19.0, 2.7, 0.5
    hx, hz = W / 2, D / 2
    gate_o = {'u': D / 2, 'w': 3.6, 'y0': 0, 'y1': 1.9, 'arch': True}
    F = {'left': place(0, 0, 0, 270) @ shift(-D / 2, 0, W / 2), 'right': place(0, 0, 0, 90) @ shift(-D / 2, 0, W / 2), 'front': shift(-W / 2, 0, D / 2), 'back': place(0, 0, 0, 180) @ shift(-W / 2, 0, D / 2)}
    for name, G in F.items():
        ln = D if name in ('left', 'right') else W
        u0, l2 = (T, ln - 2 * T) if name in ('left', 'right') else (0, ln)
        # the gate's wall stands taller over the arch
        for a, b, top, ops in ((u0, D / 2 - 2.7, H, []), (D / 2 - 2.7, D / 2 + 2.7, 4.6, [gate_o]), (D / 2 + 2.7, u0 + l2, H, [])) if name == 'left' else ((u0, u0 + l2, H, []),):
            m.add('stone-plaster', geo(parts.wall(b - a, 0.3, top, T, ops, u0=a)).xf(G))
            if top > H:
                continue
            m.add('stone-tile', geo(prism([(-T - 0.1, H), (0.1, H), (0.1, H + 0.08), (-T / 2, H + 0.26), (-T - 0.1, H + 0.08)], a - 0.05, b + 0.05, 'x')).xf(G))      # the coping, which stops at the gate
            if parts.SKIN:                                          # and what it is made of: cover tiles down both slopes, a roll along the ridge
                n = round((b - a + 0.1) / 1.8)
                step = (b - a + 0.1) / n
                m.add('stone-tile', tkit.scatter(coping(T, H), [G @ shift(a - 0.05 + step * (i + 0.5), 0, 0) @ np.diag([step / 1.8, 1.0, 1.0, 1.0]) for i in range(n)]))
        m.add('stone-tufa', geo(parts.wall(l2, -0.1, 0.3, T + 0.1, [dict(gate_o, arch=False, y1=9)] if name == 'left' else [], u0=u0)).xf(G @ shift(0, 0, 0.05)))
    GL = F['left']
    over = [prism([(D / 2 - 2.9, 4.6), (D / 2 + 2.9, 4.6), (D / 2, 5.5)], -T - 0.05, 0.05, 'z', 0.02)]
    m.add('stone-plaster', geo(join(*over)).xf(GL))
    parts.arch_dress(m, GL, gate_o, depth=T, thick=0.34)
    m.add('stone-tile', geo(join(*[block(D / 2 - 3.05, D / 2 + 3.05, 4.58, 4.7, -T - 0.12, 0.12, bevel=0.02)])).xf(GL))
    for s in (-1, 1):                                                 # the leaves, open inward
        leaf = tkit.planks(0, 1.78, 0.05, 2.7, 0, thick=0.06, count=5)
        leaf = join(leaf, block(0.03, 1.75, 0.5, 0.62, 0.03, 0.06, bevel=0.006), block(0.03, 1.75, 2.1, 2.22, 0.03, 0.06, bevel=0.006))
        if s > 0:
            tkit.mirror(leaf, 'x')
        turn(leaf, 'y', -s * 82)
        move(leaf, D / 2 - s * 1.8, 0, -T - 0.04)
        m.add('stone-timber', geo(leaf).xf(GL))
    # walks: a cross of gravel and a walk round, edged with stone
    m.add('stone-paving-inset', tkit.dice(block(-hx + T, hx - T, -0.05, 0.02, -hz + T, hz - T, bevel=0), 3.0))
    bx, bz = 3.1, 2.7                                                 # the beds stand back from the pool: a way round it
    beds = [(-hx + 1.6, -bx, -hz + 1.6, -bz), (bx, hx - 1.6, -hz + 1.6, -bz), (-hx + 1.6, -bx, bz, hz - 1.6), (bx, hx - 1.6, bz, hz - 1.6)]
    for k, (x0, x1, z0, z1) in enumerate(beds):
        m.add('stone-earth', block(x0 + 0.2, x1 - 0.2, 0, 0.2, z0 + 0.2, z1 - 0.2, bevel=0.02))
        m.add('stone-travertine', tkit.ring_moulding([(0, 0), (0.12, 0), (0.12, 0.14), (0.06, 0.18), (0, 0.18)], x0, x1, z0, z1))
        for hb in () if parts.SKIN else ((x0 + 0.22, x1 - 0.22, z0 + 0.22, z0 + 0.52), (x0 + 0.22, x1 - 0.22, z1 - 0.52, z1 - 0.22), (x0 + 0.22, x0 + 0.52, z0 + 0.52, z1 - 0.52), (x1 - 0.52, x1 - 0.22, z0 + 0.52, z1 - 0.52)):
            m.add('stone-leaf-box', flora.hedge(hb[0], hb[1], hb[2], hb[3], 0.55, (k, hb)))
        for reg in () if parts.SKIN else ('day', 'night'):
            for mat, shape in flora.flower_bed(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5, k, reg):
                m.add(mat, shape, reg)
        if k in (0, 3):
            m.light(((x0 + x1) / 2, 1.2, (z0 + z1) / 2), 'lit-cyan', 150.0, 0.5, 'night')
        else:
            m.light(((x0 + x1) / 2, 1.2, (z0 + z1) / 2), 'lit-magenta', 110.0, 0.5, 'night')
    # the pool and the pergola over it
    m.add('stone-marble', tkit.ring_moulding([(0, 0), (0.3, 0), (0.3, 0.36), (0.22, 0.42), (0, 0.42), (-0.12, 0.3), (-0.12, 0)], -1.5, 1.5, -1.0, 1.0))
    m.add('lit-water', block(-1.5, 1.5, 0.0, 0.3, -1.0, 1.0, bevel=0))
    px, pz = bx + 0.3, bz + 0.3                                       # its posts at the beds' corners, out of the way
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * px, sz * pz
            c = tkit.column(2.6, 0.13, 0, 'tuscan')
            m.add('stone-travertine', merge([geo(v) for v in c.values()]).at(x, 0, z))
    beams = [block(-px - 0.4, px + 0.4, 2.6, 2.76, sz * pz - 0.07, sz * pz + 0.07, bevel=0.012) for sz in (-1, 1)]
    beams += [block(x - 0.05, x + 0.05, 2.76, 2.88, -pz - 0.5, pz + 0.5, bevel=0.01) for x in [-px - 0.2 + (2 * px + 0.4) * i / (4 if web() else 9) for i in range(5 if web() else 10)]]
    m.add('stone-timber', join(*beams))
    for k, (sx, sz) in enumerate(() if parts.SKIN else ((-1, -1), (1, 1), (1, -1))):
        path = [(sx * px + 0.14 * math.sin(t * 9), 0.1 + 2.7 * t, sz * pz + 0.14 * math.cos(t * 9)) for t in [i / 8 for i in range(9)]] + [(sx * 1.4, 2.95, sz * 1.0), (0, 3.0, sz * 0.2)]
        stem, leaves = flora.vine(path, k, 26)
        m.add('stone-bark', stem)
        m.add('stone-leaf-olive', leaves)
    if not parts.SKIN:
        m.add('stone-fruit-plum', [ball(0.045, (-1.6 + 0.2 * (i % 5) + 0.9 * (i // 10), 2.5 - 0.06 * (i % 4), 0.1 - pz + 0.05 * (i % 3)), 1) for i in range(6 if web() else 20)], 'day')
    m.add('lit-wisp', [ball(0.05, (-2.2 + 0.5 * i, 2.5 - 0.1 * (i % 3), pz - 0.3 * (i % 2)), 1) for i in range(10)], 'night')
    m.light((0, 2.2, 0), 'lit-wisp', 90.0, 0.3, 'night')
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        urn = lathe([(0, 0), (0.2, 0), (0.22, 0.08), (0.1, 0.16), (0.1, 0.3), (0.3, 0.55), (0.34, 0.8), (0.26, 0.92), (0.3, 0.98), (0.24, 0.98), (0.2, 0.9), (0, 0.9)], 8 if web() else 16)
        m.add('stone-clay', move(urn, sx * (hx - 1.0), 0.02, sz * (hz - 1.0)))
        if not parts.SKIN:
            m.add('stone-leaf-box', move(flora.bush(0.4, (sx, sz)), sx * (hx - 1.0), 0.95, sz * (hz - 1.0)))
    m.take(props.bench(), place(hx - 1.0, 0, 0, 270))
    m.anchor('gardener', -0.6, 0, 2.9, 200)
    m.anchor('wall', -hx + T / 2 - 0.02, H + 0.26, 5.0, 240)
    m.anchor('gate', -hx - 1.5, 0, 0, 90)
    return m


def shrine():
    """The shrine of the ancestors, front toward +z: a podium with steps between cheek walls, four
    columns, a cella with bronze doors, a pediment, a tiled roof; an altar before it. All of that
    is shell. By day a row of ancestors' herms stands beside it."""
    m = tkit.Model('shrine')
    W, D, PH = 9.4, 13.0, 1.7
    hx, hz = W / 2, D / 2
    m.add('stone-travertine', block(-hx, hx, -0.1, PH, -hz, hz - 2.6, bevel=0.02))
    m.add('stone-marble', tkit.ring_moulding([(0, 0), (0.2, 0), (0.2, 0.3), (0.1, 0.42), (0, 0.42)], -hx, hx, -hz, hz - 2.6))
    m.add('stone-marble', tkit.ring_moulding([(0, PH - 0.3), (0.08, PH - 0.3), (0.18, PH - 0.16), (0.18, PH), (0, PH)], -hx, hx, -hz, hz - 2.6))
    m.add('stone-marble', tkit.steps(W - 2.4, 0.37, PH / 7, 7, (0, 0, hz)))
    for s in (-1, 1):
        m.add('stone-travertine', block(s * hx - (1.2 if s > 0 else 0), s * hx + (1.2 if s < 0 else 0), -0.1, PH, hz - 2.6, hz, bevel=0.02))
        m.add('stone-marble', block(s * (hx - 0.6) - 0.68, s * (hx - 0.6) + 0.68, PH, PH + 0.14, hz - 2.7, hz + 0.08, bevel=0.03))
    ch, cr = 5.4, 0.36
    col = tkit.column(ch, cr, 20, 'corinth')
    cg = merge([geo(v) for v in col.values()])
    xs = [-hx + 0.75 + (W - 1.5) * i / 3 for i in range(4)]
    m.add('stone-marble', scatter(cg, [place(x, PH, hz - 3.3) for x in xs] + [place(s * (hx - 0.75), PH, hz - 6.0) for s in (-1, 1)]))
    # cella
    cz1 = hz - 6.6
    o = {'u': W / 2 - 0.5, 'w': 2.2, 'y0': PH, 'y1': PH + 3.7}
    m.add('stone-plaster', geo(parts.wall(W - 1.0, PH, PH + ch, 0.5, [o])).xf(shift(-hx + 0.5, 0, cz1)))
    for yaw, ln, dist in ((90, cz1 + hz - 0.9, hx - 0.5), (270, cz1 + hz - 0.9, hx - 0.5), (180, W - 1.0, hz - 0.4)):
        zc = (cz1 - hz + 0.4) / 2
        G = place(0, 0, zc if yaw != 180 else 0, yaw) @ shift(-ln / 2, 0, dist)
        m.add('stone-plaster', geo(parts.wall(ln, PH, PH + ch, 0.5, [])).xf(G))
        if not web() and yaw != 180:                                   # pilasters down the flanks
            for k in range(4):
                u = ln * (k + 0.5) / 4
                m.add('stone-marble', geo(block(u - 0.3, u + 0.3, PH, PH + ch, -0.02, 0.09, bevel=0.02)).xf(G))
    m.add('stone-dark', block(-hx + 1.0, hx - 1.0, PH, PH + ch, -hz + 0.9, cz1 - 0.5, bevel=0))
    sub = tkit.Model('sd')
    parts.door(sub, np.eye(4), 0, 2.2, 3.7, mat='stone-bronze', frame='stone-marble', ajar=12)
    m.take(sub, place(0, PH, cz1))
    # entablature and pediment
    ey = PH + ch
    prof = [(0, ey), (0.05, ey), (0.05, ey + 0.4), (0.1, ey + 0.46), (0.02, ey + 0.5), (0.02, ey + 0.95), (0.12, ey + 1.0), (0.3, ey + 1.1), (0.3, ey + 1.24), (0.38, ey + 1.32), (0.38, ey + 1.4), (-0.5, ey + 1.4), (-0.5, ey)]
    m.add('stone-marble', tkit.ring_moulding(prof, -hx + 0.3, hx - 0.3, -hz + 0.3, hz - 2.85))
    if not web():
        dent = geo(block(-0.05, 0.05, 0, 0.12, 0, 0.1, bevel=0))
        m.add('stone-marble', scatter(dent, [place(-hx + 0.4 + (W - 0.8) * i / 40, ey + 0.98, hz - 2.84) for i in range(41)]))
    rise = 2.1
    py = ey + 1.4
    zf = hz - 2.85
    m.add('stone-plaster', prism([(-hx + 0.3, py), (hx - 0.3, py), (0, py + rise - 0.1)], zf - 0.3, zf - 0.1, 'z'))
    m.add('stone-plaster', prism([(-hx + 0.3, py), (hx - 0.3, py), (0, py + rise - 0.1)], -hz + 0.4, -hz + 0.6, 'z'))
    slope = math.degrees(math.atan2(rise, hx + 0.1))
    for zz in (zf, -hz + 0.3):
        for s in (-1, 1):
            L = math.hypot(hx + 0.1, rise) + 0.2
            rk = prism([(0, 0), (L, 0), (L, 0.34), (0, 0.34)], zz - 0.4 if zz > 0 else zz - 0.3, zz + 0.3 if zz > 0 else zz + 0.4, 'z')
            turn(rk, 'z', slope, (0, 0, 0))
            move(rk, -hx - 0.1, py - 0.06, 0)
            if s > 0:
                tkit.mirror(rk, 'x')
            m.add('stone-marble', rk)
    sub = tkit.Model('sr')
    parts.roof_tile(sub, -hx + 0.3, hx - 0.3, -hz + 0.6, zf - 0.85, py + 0.26, pitch=slope, style='gable_z', over=0.25, layer='shell', seed='shrine', antefix=True)
    m.take(sub)
    wreath = lathe([(0.5, -0.07), (0.66, -0.07), (0.7, 0), (0.66, 0.07), (0.5, 0.07), (0.46, 0)], 20)
    turn(wreath, 'x', 90)
    m.add('stone-bronze', move(wreath, 0, py + 0.8, zf - 0.08))
    m.add('stone-marble', [block(x - 0.3, x + 0.3, yy, yy + 0.4, zf - 0.3, zf + 0.25, bevel=0.03) for x, yy in ((0, py + rise + 0.1), (-hx, py + 0.2), (hx, py + 0.2))])
    # the altar
    az = hz + 3.4
    m.add('stone-marble', join(block(-0.9, 0.9, 0, 0.18, az - 0.6, az + 0.6, bevel=0.02), block(-0.7, 0.7, 0.18, 1.05, az - 0.42, az + 0.42, bevel=0.02), block(-0.86, 0.86, 1.05, 1.2, az - 0.56, az + 0.56, bevel=0.03)))
    for s in (-1, 1):
        sc = lathe([(0, -0.56), (0.12, -0.56), (0.12, 0.56), (0, 0.56)], 10)
        turn(sc, 'x', 90)
        m.add('stone-marble', move(sc, s * 0.74, 1.3, az))
    m.add('stone-bronze', move(lathe([(0, 0), (0.1, 0), (0.24, 0.1), (0.26, 0.14), (0, 0.14)], 12), 0, 1.2, az))
    m.add('lit-blaze', props.flames(0.15, 0.34, 5, 'altar').xf(tkit.shift(0, 1.3, az)))
    m.light((0, 1.9, az), 'lit-ember', 120.0, 0.2, 'night')
    # the ancestors, by day, on a long plinth along the podium's side (the cardo's side, as the town places it)
    bx = hx + 2.2
    m.add('stone-travertine', block(bx - 0.5, bx + 0.5, 0, 0.3, -2.0, 6.0, bevel=0.03))
    for k in range(6):
        m.take(props.bust(k), place(bx, 0.3, -1.4 + 1.36 * k, 90), 'day')
        m.add('stone-marble', block(bx - 0.3, bx + 0.3, 0.3, 0.36, -1.7 + 1.36 * k, -1.1 + 1.36 * k, bevel=0.01), 'night')    # the empty places after hours
    m.anchor('keeper', 1.7, 0, az + 0.3, 250)
    m.anchor('tree', hx + 3.5, 0, hz + 1.0, 0)
    return m


def schola_porch(w, d, ground):
    """What the schola adds to a house (its own frame, front toward +z, the house's front at
    z = d/2): a porch of six columns on a low stylobate carrying a beam. The lean-to roof is tiled
    by day and slated after hours, when a round tower with a candle-snuffer roof stands at the
    corner and a lantern hangs over the door."""
    m = tkit.Model('schola-porch')
    hx, zf = w / 2, d / 2
    pd = 3.4
    m.add('stone-travertine', block(-hx, hx, -0.1, 0.36, zf, zf + pd + 0.3, bevel=0.02))
    m.add('stone-marble', tkit.steps(w, 0.34, 0.12, 2, (0, 0, zf + pd + 0.3 + 0.68)))
    ch = ground - 0.36 - 0.5
    col = tkit.column(ch, 0.26, 16, 'tuscan')
    cg = merge([geo(v) for v in col.values()])
    xs = [-hx + 0.6 + (w - 1.2) * i / 5 for i in range(6)]
    m.add('stone-marble', scatter(cg, [place(x, 0.36, zf + pd - 0.2) for x in xs]))
    top = 0.36 + ch
    m.add('stone-marble', join(block(-hx, hx, top, top + 0.5, zf + pd - 0.55, zf + pd + 0.15, bevel=0.03), block(-hx - 0.06, hx + 0.06, top + 0.5, top + 0.62, zf + pd - 0.62, zf + pd + 0.26, bevel=0.03)))
    m.add('stone-timber', [block(x - 0.08, x + 0.08, top + 0.1, top + 0.34, zf, zf + pd - 0.5, bevel=0.01) for x in [-hx + 0.6 + (w - 1.2) * i / 10 for i in range(11)]])
    for layer, fn in (('day', parts.roof_tile), ('night', parts.roof_slate)):
        sub = tkit.Model('lean')
        if layer == 'day':
            parts.roof_tile(sub, -hx, hx, zf - 0.2, zf + pd + 0.2, top + 0.62, pitch=14, style='lean', over=0.25, layer=layer, seed='porch')
        else:
            parts.roof_slate(sub, -hx, hx, zf + 0.3, zf + pd + 0.2, top + 0.62, pitch=20, style='lean', over=0.25, layer=layer, seed='porch')
        m.take(sub)
    # lecterns and a rack of scrolls under the porch
    for x in (-hx + 2.2, hx - 2.2):
        lect = join(block(x - 0.06, x + 0.06, 0.36, 1.4, zf + 1.0, zf + 1.12, bevel=0.01), block(x - 0.3, x + 0.3, 0.36, 0.42, zf + 0.8, zf + 1.3, bevel=0.01))
        top_ = block(x - 0.35, x + 0.35, 0, 0.04, -0.25, 0.25, bevel=0.006)
        turn(top_, 'x', 28)
        m.add('stone-timber', join(lect, move(top_, 0, 1.42, zf + 1.06)))
        sc = lathe([(0, -0.28), (0.035, -0.28), (0.035, 0.28), (0, 0.28)], 8)
        turn(sc, 'z', 90)
        turn(sc, 'x', 28)
        m.add('stone-cloth-cream', move(sc, x, 1.5, zf + 1.02))
    rack = [block(hx - 5.0, hx - 3.4, 0.36 + 0.5 * k, 0.4 + 0.5 * k, zf + 0.05, zf + 0.4, bevel=0.006) for k in range(1, 5)] + [block(xx - 0.03, xx + 0.03, 0.36, 2.5, zf + 0.05, zf + 0.4, bevel=0.006) for xx in (hx - 5.0, hx - 3.4)]
    m.add('stone-timber-dark', join(*rack))
    scrolls = []
    rr = tkit.rng('scrolls')
    for k in range(1, 4):
        for i in range(3 if web() else 8):
            s = lathe([(0, -0.16), (0.04, -0.16), (0.04, 0.16), (0, 0.16)], 6)
            turn(s, 'x', 90)
            scrolls.append(move(s, hx - 4.85 + 0.19 * i, 0.45 + 0.5 * k + 0.08 * (rr.random() > 0.6), zf + 0.22))
    m.add('stone-cloth-cream', scrolls)
    parts.lantern(m, place(0, top - 0.05, zf + pd * 0.5), 'night', 90.0)
    m.add('stone-iron', tube([(0, top + 0.2, zf + pd * 0.5), (0, top - 0.05, zf + pd * 0.5)], 0.008, 4), 'night')
    # the tower: round, three storeys, at the porch's left-hand corner as you face it
    tx, tz, tr = -hx - 0.3, zf - 2.2, 2.3
    th = ground + 7.4
    seg = 10 if web() else 20
    m.add('stone-tufa', move(lathe([(0, 0), (tr + 0.15, 0), (tr + 0.15, 0.6), (tr, 0.75), (tr, ground + 0.2), (0, ground + 0.2)], seg), tx, 0, tz), 'night')
    m.add('stone-infill', move(lathe([(0, ground + 0.2), (tr + 0.12, ground + 0.2), (tr + 0.12, th), (0, th)], seg), tx, 0, tz), 'night')
    tim = [move(lathe([(tr + 0.1, yy), (tr + 0.2, yy), (tr + 0.2, yy + 0.22), (tr + 0.1, yy + 0.22)], seg), tx, 0, tz) for yy in (ground + 0.2, ground + 3.6, th - 0.24)]
    for k in range(10):
        a = TAU * k / 10
        tim.append(move(block(-0.09, 0.09, ground + 0.3, th, tr + 0.06, tr + 0.18, bevel=0.01), 0, 0, 0))
        turn(tim[-1], 'y', math.degrees(a))
        move(tim[-1], tx, 0, tz)
    m.add('stone-timber', tim, 'night')
    for k, (a, yy) in enumerate(((20, ground + 1.3), (110, ground + 1.3), (20, ground + 4.8), (110, ground + 4.8), (200, ground + 4.8))):
        G = place(tx, 0, tz, a) @ shift(0, 0, tr + 0.13)
        parts.window_casement(m, G, {'u': 0.0, 'w': 0.8, 'y0': yy, 'y1': yy + 1.3}, seed=('tower', k), lit=True)
    cone_r = tr + 0.6
    roof = lathe([(0, th - 0.1), (cone_r, th - 0.1), (cone_r, th), (cone_r * 0.7, th + 1.6), (cone_r * 0.28, th + 4.2), (0.04, th + 6.6), (0, th + 6.6)], seg)
    m.add('stone-slate', move(roof, tx, 0, tz), 'night')
    if not web():                                                     # slate courses round the cone
        for j in range(12):
            t = j / 12
            rr_ = cone_r * (1 - t) ** 1.25 + 0.05
            yy = th + 0.05 + 6.2 * (1 - (1 - t) ** 0.8) * 1.0
            m.add('stone-slate', move(lathe([(rr_ * 0.98, yy), (rr_ * 1.04, yy - 0.02), (rr_ * 1.04, yy + 0.05), (rr_ * 0.95, yy + 0.12)], seg), tx, 0, tz), 'night')
    m.add('stone-bronze', move(join(tube([(0, th + 6.5, 0), (0, th + 7.6, 0)], 0.03, 5), ball(0.12, (0, th + 7.1, 0), 1)), tx, 0, tz), 'night')
    m.add('lit-wisp', move(ball(0.16, (0, th + 7.7, 0), 2), tx, 0, tz), 'night')
    m.light((tx, th + 7.7, tz), 'lit-wisp', 250.0, 0.2, 'night')
    m.anchor('speaker', 1.2, 0.36 + 0.24, zf + pd + 0.9, 20)
    for k, (x, z, yaw) in enumerate(((4.2, 3.4, 215), (5.6, 2.6, 235), (6.3, 3.5, 240), (2.6, 4.2, 190))):
        m.anchor('listener%d' % k, x, 0, zf + pd + z, yaw)
    return m


def dovecote():
    """The dovecote that is the town's post, front toward +z: a square tower with rows of nest
    holes on ledges, a counter under an arch with a rack of pigeonholes for letters. A pyramid of
    tile by day; after hours a slate spire with an open lantern, and some of the holes lit."""
    m = tkit.Model('dovecote')
    W, H, T = 6.2, 9.6, 0.5
    hx = W / 2
    o = {'u': W / 2, 'w': 2.6, 'y0': 0.0, 'y1': 1.7, 'arch': True}
    for name, G, ln in [('front', shift(-hx, 0, hx), W), ('right', place(0, 0, 0, 90) @ shift(-hx, 0, hx), W), ('back', place(0, 0, 0, 180) @ shift(-hx, 0, hx), W), ('left', place(0, 0, 0, 270) @ shift(-hx, 0, hx), W)]:
        u0, l2 = (0, ln) if name in ('front', 'back') else (T, ln - 2 * T)
        m.add('stone-plaster', geo(parts.wall(l2, 0.35, H, T, [o] if name == 'front' else [], u0=u0)).xf(G))
        m.add('stone-dado', geo(parts.wall(l2, 0.35, 1.3, 0.02, [dict(o, arch=False, y1=9)] if name == 'front' else [], u0=u0)).xf(G @ shift(0, 0, 0.018)))
        rows = 3 if web() else 5
        cols = 3 if web() else 5
        rr = tkit.rng(('holes', name))
        for j in range(rows):
            yy = 4.4 + 0.95 * j
            m.add('stone-travertine', geo(block(0.4, ln - 0.4, yy - 0.08, yy, 0, 0.3, bevel=0.015)).xf(G))
            for i in range(cols):
                u = ln * (i + 0.5) / cols + (0.25 if j % 2 else -0.0)
                if u > ln - 0.6:
                    continue
                hole = prism(tkit.arch_outline(0.34, 0.2, 6), -0.25, 0.012, 'z')
                lit = rr.random() < 0.3
                m.add('stone-dark', geo(move(hole.copy(), u, yy, 0)).xf(G), 'day')
                m.add('lit-violet' if lit else 'stone-dark', geo(move(hole, u, yy, 0)).xf(G), 'night')
                if not web():
                    m.add('stone-brick', geo(join(*[move(v, u, yy, 0) for v in tkit.voussoirs(0.34, 0.2, 0.05, thick=0.07, n=5, proud=0.03, key=1.0, gap=0.004, bevel=0)])).xf(G))
    F0 = shift(-hx, 0, hx)
    parts.arch_dress(m, F0, o, depth=T)
    parts.dark_room(m, F0, o, depth=2.2)
    parts.plinth(m, -hx, hx, -hx, hx, 0.4)
    parts.string_course(m, -hx, hx, -hx, hx, 3.7)
    # the counter and the rack of pigeonholes behind it
    m.add('stone-timber', geo(join(block(o['u'] - 1.25, o['u'] + 1.25, 0.95, 1.03, -0.5, 0.25, bevel=0.012), block(o['u'] - 1.2, o['u'] + 1.2, 0, 0.95, -0.42, -0.34, bevel=0))).xf(F0))
    rack = [block(o['u'] - 1.2, o['u'] + 1.2, 1.2 + 0.3 * k, 1.23 + 0.3 * k, -2.1, -1.8, bevel=0) for k in range(6)] + [block(o['u'] - 1.2 + 0.3 * i - 0.012, o['u'] - 1.2 + 0.3 * i + 0.012, 1.2, 2.73, -2.1, -1.8, bevel=0) for i in range(9)]
    m.add('stone-timber', geo(join(*rack)).xf(F0))
    rr = tkit.rng('letters')
    letters = []
    for k in range(5):
        for i in range(8):
            if rr.random() < 0.6:
                s = lathe([(0, -0.12), (0.035, -0.12), (0.035, 0.12), (0, 0.12)], 6)
                turn(s, 'x', 90)
                letters.append(move(s, o['u'] - 1.05 + 0.3 * i, 1.29 + 0.3 * k, -1.9))
    m.add('stone-cloth-cream', geo(join(*letters)).xf(F0))
    m.add('stone-bronze', geo(move(lathe([(0, 0), (0.08, 0), (0.1, 0.03), (0.04, 0.06), (0.03, 0.14), (0.06, 0.16), (0, 0.16)], 8), o['u'] + 0.9, 1.03, -0.1)).xf(F0))   # the handbell
    parts.cornice(m, -hx, hx, -hx, hx, H - 0.05, 'day')
    parts.roof_tile(m, -hx, hx, -hx, hx, H + 0.36, pitch=30, style='hip', over=0.5, seed='dove')
    m.add('stone-bronze', move(join(tube([(0, 0, 0), (0, 1.0, 0)], 0.03, 5), ball(0.14, (0, 0.5, 0), 1)), 0, H + 0.36 + (hx + 0.5) * math.tan(30 * RAD), 0), 'day')
    # after hours: timber cap, spire, lantern
    parts.timber_frame(m, F0, W, H - 1.3, H, [0.1, W / 3, 2 * W / 3, W - 0.1], layer='night')
    m.add('stone-timber', tkit.ring_moulding([(0, H), (0.3, H), (0.36, H + 0.12), (0.36, H + 0.26), (0, H + 0.26)], -hx, hx, -hx, hx), 'night')
    sp = lathe([(0, H + 0.2), (hx + 0.55, H + 0.2), (hx + 0.5, H + 0.4), (hx * 0.62, H + 2.6), (hx * 0.3, H + 5.6), (0.9, H + 6.6), (0, H + 6.6)], 4)
    turn(sp, 'y', 45)
    bmesh.ops.scale(sp, vec=(1.41, 1, 1.41), verts=sp.verts)
    m.add('stone-slate', sp, 'night')
    if parts.SKIN:                                                  # slated in courses, as the houses are
        proto = geo(prism([(0.0, 0.0), (0.045, 0.0), (0.014, 1.0), (0.0, 1.0)], -0.5, 0.5, 'x'))
        rr, laid = tkit.rng('spire'), []
        for r0, y0, r1, y1 in ((hx + 0.52, H + 0.36, hx * 0.62, H + 2.6), (hx * 0.62, H + 2.6, hx * 0.3, H + 5.6), (0.93, H + 8.13, 0.36, H + 9.4), (0.36, H + 9.4, 0.05, H + 10.75)):
            L = math.hypot(r0 - r1, y1 - y0)
            rows = max(2, round(L / 0.42))
            for yaw in (0, 90, 180, 270):
                P = place(0, y0, 0, yaw) @ shift(0, 0, r0) @ tkit.rot('x', -math.degrees(math.atan2(r0 - r1, y1 - y0)))
                for j in range(rows):
                    half = r0 + (r1 - r0) * j / rows + 0.03
                    n = max(1, round(2 * half / 0.78))
                    cuts = [0.0] + sorted(min(0.97, max(0.03, (i + (0.5 if j % 2 else 0.12) + 0.25 * (rr.random() - 0.5)) / n)) for i in range(n)) + [1.0]
                    for a, b in zip(cuts, cuts[1:]):
                        if (b - a) * 2 * half > 0.05:
                            laid.append(P @ shift(-half + (a + b) * half, L * j / rows - 0.02, 0.004 * rr.random()) @ np.diag([(b - a) * 2 * half - 0.012, L / rows * 1.12, 1.0, 1.0]))
        m.add('stone-slate', tkit.scatter(proto, laid), 'night')
    sub = tkit.Model('spire')
    m.add('stone-timber', [block(sx * 0.7 - 0.08, sx * 0.7 + 0.08, H + 6.4, H + 8.0, sz * 0.7 - 0.08, sz * 0.7 + 0.08, bevel=0.012) for sx in (-1, 1) for sz in (-1, 1)], 'night')
    cap = lathe([(0, H + 8.0), (1.35, H + 8.0), (1.3, H + 8.15), (0.5, H + 9.4), (0.04, H + 10.8), (0, H + 10.8)], 4)
    turn(cap, 'y', 45)
    m.add('stone-slate', cap, 'night')
    m.add('lit-violet', ball(0.34, (0, H + 7.2, 0), 2), 'night')
    m.light((0, H + 7.2, 0), 'lit-violet', 500.0, 0.3, 'night')
    parts.bracket_lantern(m, F0, 0.7, 3.2, 'night', watts=80.0)
    m.take(props.hanging_sign('scroll'), F0 @ place(W - 0.5, 3.4, 0.0, 0), 'shell')
    for k in range(9):
        j, i = k % 3, k // 3
        m.anchor('perch%d' % k, -hx + 1.0 + 1.9 * i + 0.3 * j, 4.4 + 0.95 * j, hx + 0.16, 0)
    for k in range(7):
        a = TAU * k / 7
        m.anchor('roof%d' % k, 2.2 * math.sin(a), H + 1.6 + 0.3 * (k % 2), 2.2 * math.cos(a), math.degrees(a))
    m.anchor('keeper', 2.4, 0, hx + 1.4, 300)
    m.anchor('counter', 0, 1.03, hx - 0.1, 0)
    return m
