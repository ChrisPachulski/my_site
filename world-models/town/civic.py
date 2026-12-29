# The town's fixed works: the Workshop's exterior, the ground and its inlaid line, the fountain,
# the wall, the gate and the aqueduct. All shell, but for a little dressing (banners, braziers).
#
# These are built in the town's own frame (the Workshop's centre at the origin, south toward +z)
# unless a function says its model has a frame of its own.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np

import flora
import parts
import props
import sculpt
import tkit
from tkit import TAU, RAD, block, box, cylinder, geo, join, lathe, loft, merge, move, place, prism, scatter, shift, tube, turn, web

# The room's measures the exterior must agree with (src/world/shell.js ROOM).
ROOM_R = 13.0
DOOR = {'w': 5.0, 'h': 4.2, 'd': 3.0}
OCULUS = {'r': 3.2, 'y': 17.0}
DOME_C, DOME_R = 2.16, 15.18                                    # the inner dome: a cap of this sphere
DRUM_R, DRUM_H = 15.6, 12.6
PORT = {'w': 24.0, 'z0': 15.0, 'z1': 31.0, 'col_h': 9.6, 'col_r': 0.64}


def arc(r, a0, a1, n, y=0.0):
    return [(r * math.sin(a0 + (a1 - a0) * i / n), y, r * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rotunda():
    """The Workshop from outside: the drum with its three cornices and brick relieving arches, the
    stepped rings and the lead dome to the oculus, the block that joins it to the portico, and the
    portico: sixteen Corinthian columns, entablature, pediment and bronze doors. Its inside is a
    stand-in for the real room (coffers, the door's reveal), enough for the two boards that look
    out of it."""
    m = tkit.Model('rotunda')
    seg = 48 if web() else 96
    half_door = math.asin(DOOR['w'] / 2 / DRUM_R)

    # -- the drum: a ring of wall from the room's radius to DRUM_R, left open at the door
    def ring_wall(r0, r1, y0, y1, gap=0.0, n=seg):
        a0, a1 = gap, TAU - gap
        rings = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            s, c = math.sin(a), math.cos(a)
            rings.append([(r0 * s, y0, r0 * c), (r1 * s, y0, r1 * c), (r1 * s, y1, r1 * c), (r0 * s, y1, r0 * c)])
        return loft(rings, loop=(gap == 0.0))
    m.add('stone-travertine', ring_wall(ROOM_R, DRUM_R, 0, DOOR['h'], gap=half_door * 1.05))
    m.add('stone-travertine', ring_wall(ROOM_R, DRUM_R, DOOR['h'], DRUM_H))
    # plinth, and the three cornices that divide the drum
    m.add('stone-marble', ring_wall(DRUM_R - 0.05, DRUM_R + 0.22, -0.1, 0.62, gap=half_door * 1.3))        # the plinth, left open at the door
    m.add('stone-marble', ring_wall(DRUM_R - 0.05, DRUM_R + 0.12, 0.62, 1.0, gap=half_door * 1.3))
    for prof in ([(DRUM_R, 4.5), (DRUM_R + 0.1, 4.5), (DRUM_R + 0.16, 4.62), (DRUM_R + 0.34, 4.7), (DRUM_R + 0.34, 4.86), (DRUM_R + 0.42, 4.94), (DRUM_R + 0.42, 5.02), (DRUM_R, 5.02)],
                 [(DRUM_R, 8.7), (DRUM_R + 0.1, 8.7), (DRUM_R + 0.16, 8.82), (DRUM_R + 0.34, 8.9), (DRUM_R + 0.34, 9.06), (DRUM_R + 0.42, 9.14), (DRUM_R + 0.42, 9.22), (DRUM_R, 9.22)],
                 [(DRUM_R, 12.0), (DRUM_R + 0.12, 12.0), (DRUM_R + 0.2, 12.16), (DRUM_R + 0.46, 12.26), (DRUM_R + 0.46, 12.46), (DRUM_R + 0.58, 12.58), (DRUM_R + 0.58, 12.7), (DRUM_R, 12.7)]):
        m.add('stone-marble', lathe(prof, seg))
    # brick relieving arches in the two upper zones, as the Pantheon's drum has them
    nar = 16
    for zone, (yb, sp, wd) in enumerate(((5.6, 6.9, 3.6), (9.7, 10.6, 3.0))):
        one = merge([geo(v) for v in tkit.voussoirs(wd, sp, 0.12, thick=0.34, n=7 if web() else 9, proud=0.06, key=1.0, bevel=0)] + [geo(block(-wd / 2 - 0.34, wd / 2 + 0.34, yb, yb + 0.14, -0.05, 0.07, bevel=0.01))])
        Gs = []
        for k in range(nar):
            a = TAU * (k + 0.5 * zone) / nar + TAU / 32
            if abs(((a + math.pi) % TAU) - math.pi) < 0.75:         # behind the portico's block
                continue
            Gs.append(place(0, 0, 0, math.degrees(a)) @ shift(0, 0, DRUM_R))
        m.add('stone-brick', scatter(one, Gs))
    # the slits: one between each pair of the room's slots, lit violet after hours
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        if abs(((a + math.pi) % TAU) - math.pi) < 0.6:
            continue
        G = place(0, 0, 0, math.degrees(a)) @ shift(0, 0, DRUM_R)
        m.add('lit-violet', geo(block(-0.18, 0.18, 1.4, 8.4, -0.3, 0.012, bevel=0)).xf(G))
        fr = [block(-0.34, -0.18, 1.25, 8.55, -0.05, 0.08, bevel=0.02), block(0.18, 0.34, 1.25, 8.55, -0.05, 0.08, bevel=0.02),
              block(-0.34, 0.34, 8.55, 8.75, -0.05, 0.1, bevel=0.02), block(-0.4, 0.4, 1.1, 1.25, -0.05, 0.12, bevel=0.02)]
        m.add('stone-marble', geo(join(*fr)).xf(G))

    # -- the stepped rings and the dome
    y, r = DRUM_H + 0.1, DRUM_R - 0.15
    for k in range(6):
        m.add('stone-travertine', lathe([(r - 1.2, y), (r, y), (r, y + 0.42), (r - 0.04, y + 0.46), (r - 1.2, y + 0.46)], seg))
        y += 0.42
        r -= 0.58
    RO = DOME_R + 1.2
    n_m = 10 if web() else 24
    prof = []
    a_lo, a_hi = math.asin((r + 0.3) / RO), math.asin((OCULUS['r'] + 0.25) / RO)
    for i in range(n_m + 1):
        a = a_lo + (a_hi - a_lo) * i / n_m
        prof.append((RO * math.sin(a), DOME_C + RO * math.cos(a)))
    top_y = prof[-1][1]
    m.add('stone-lead', lathe(prof + [(OCULUS['r'] + 0.25, top_y - 0.5), (prof[0][0], prof[0][1] - 0.5)], seg))
    if not web():                                                   # standing seams of the lead sheets
        seam = geo(tube([(0.0, p[1] + 0.03, p[0]) for p in prof[::3]], 0.035, 4))
        m.add('stone-lead', scatter(seam, [place(0, 0, 0, 360.0 * k / 48) for k in range(48)]))
        for i in (6, 12, 18):
            m.add('stone-lead', lathe([(prof[i][0] - 0.05, prof[i][1]), (prof[i][0] + 0.05, prof[i][1] - 0.02), (prof[i][0] + 0.04, prof[i][1] + 0.06), (prof[i][0] - 0.06, prof[i][1] + 0.07)], seg))
    m.add('stone-bronze', lathe([(OCULUS['r'], top_y - 0.55), (OCULUS['r'] + 0.5, top_y - 0.55), (OCULUS['r'] + 0.5, top_y + 0.1), (OCULUS['r'] + 0.3, top_y + 0.22), (OCULUS['r'], top_y + 0.22)], seg))
    m.anchor('dome', 0, DRUM_H + 2.6, 9.5, 0)
    m.anchor('oculus', 0, top_y + 0.2, 0, 0)
    # After hours the oculus sends its column up.
    beam = lathe([(0, top_y - 0.4), (OCULUS['r'] - 0.1, top_y - 0.4), (OCULUS['r'] * 1.5, top_y + 150), (0, top_y + 150)], 32)
    m.add('lit-beam', beam, 'night')
    m.light((0, top_y + 9.0, 4.0), 'lit-violet', 60000.0, 3.0, 'night')      # the column's light on the dome and whoever sits there
    m.light((0, 16.5, 34.5), 'lit-seal', 2500.0, 1.0, 'night')               # and the seal's on the forecourt
    m.add('lit-violet', lathe([(OCULUS['r'] - 0.12, top_y - 0.2), (OCULUS['r'], top_y - 0.2), (OCULUS['r'], top_y + 0.24), (OCULUS['r'] - 0.12, top_y + 0.24)], seg))

    # -- the inside: a stand-in. Floor, wall face, the coffered dome.
    m.light((0, 9.5, 0), 'stone-plaster', 5200.0, 3.5, 'day')            # the room's own light, stood in for
    m.light((0, 9.5, 0), 'lit-violet', 3000.0, 3.5, 'night')
    m.add('stone-paving', lathe([(0, -0.3), (ROOM_R + 0.2, -0.3), (ROOM_R + 0.2, 0.0), (0, 0.0)], seg))
    n_c, rows = 28, 5
    cof = []
    a0, a1 = math.asin(OCULUS['r'] / DOME_R), math.asin(ROOM_R / DOME_R)
    ribs = [(DOME_R * math.sin(a), DOME_C + DOME_R * math.cos(a)) for a in [a1 + (a0 - a1) * i / 30 for i in range(31)]]
    m.add('stone-travertine', lathe([(ROOM_R + 0.4, 10.0)] + [(rr + 0.5, yy + 0.4) for rr, yy in ribs] + [(OCULUS['r'], OCULUS['y'] + 0.8)] + [(rr, yy) for rr, yy in ribs[::-1]], seg))
    if not web():
        for row in range(rows):
            b0 = a1 + (a0 - a1) * (0.04 + 0.17 * row)
            b1 = a1 + (a0 - a1) * (0.04 + 0.17 * row + 0.14)
            c0, c1 = TAU * 0.14 / n_c, TAU * 0.86 / n_c
            for step, (ins, dep) in enumerate(((0.0, 0.16), (0.14, 0.3), (0.28, 0.42))):
                ba, bb = b0 + (b1 - b0) * ins, b1 - (b1 - b0) * ins
                ca, cb = c0 + (c1 - c0) * ins, c1 - (c1 - c0) * ins
                pts = []
                for bq, cq in ((ba, ca), (ba, cb), (bb, cb), (bb, ca)):
                    for rad in (DOME_R - 0.02, DOME_R + dep):
                        pts.append((rad * math.sin(bq) * math.sin(cq), DOME_C + rad * math.cos(bq), rad * math.sin(bq) * math.cos(cq)))
                bm = bmesh.new()
                vs = [bm.verts.new(p) for p in pts]
                for f in ((0, 2, 4, 6), (1, 3, 5, 7), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)):
                    bm.faces.new([vs[i] for i in f])
                cof.append(scatter(geo(bm), [place(0, 0, 0, 360.0 * k / n_c) for k in range(n_c)]))
        m.add('stone-tufa', cof)
    m.add('stone-marble', lathe([(ROOM_R - 0.12, 9.4), (ROOM_R, 9.4), (ROOM_R, 10.3), (ROOM_R - 0.6, 10.3), (ROOM_R - 0.6, 10.15), (ROOM_R - 0.3, 10.0), (ROOM_R - 0.12, 9.9)], seg))

    # -- the block between drum and portico, and the door's reveal through it
    bx, z0, z1, bh = PORT['w'] / 2 - 0.6, 11.0, 19.0, 13.4
    dw = DOOR['w'] / 2
    for s in (-1, 1):
        m.add('stone-travertine', block(s * dw if s > 0 else -bx, bx if s > 0 else -dw, 0, bh, z0 + 1.0, z1, bevel=0))
    m.add('stone-travertine', block(-dw, dw, DOOR['h'], bh, z0 + 1.0, z1, bevel=0))
    m.add('stone-marble', tkit.run_moulding([(0, bh - 0.5), (0.2, bh - 0.5), (0.3, bh - 0.3), (0.5, bh - 0.2), (0.5, bh), (0, bh)], (-bx, z1), (-bx, z0 + 1.5), 1))
    m.add('stone-marble', tkit.run_moulding([(0, bh - 0.5), (0.2, bh - 0.5), (0.3, bh - 0.3), (0.5, bh - 0.2), (0.5, bh), (0, bh)], (bx, z0 + 1.5), (bx, z1), 1))
    m.add('stone-tile', block(-bx - 0.1, bx + 0.1, bh, bh + 0.25, z0 + 2.5, z1, bevel=0.03))
    # the door case: marble architrave, bronze leaves folded open against the reveal, a grille over
    case = [block(-dw - 0.45, -dw, 0, DOOR['h'] + 0.1, z1 - 0.02, z1 + 0.16, bevel=0.03), block(dw, dw + 0.45, 0, DOOR['h'] + 0.1, z1 - 0.02, z1 + 0.16, bevel=0.03),
            block(-dw - 0.55, dw + 0.55, DOOR['h'] + 0.1, DOOR['h'] + 0.6, z1 - 0.02, z1 + 0.2, bevel=0.03),
            block(-dw - 0.75, dw + 0.75, DOOR['h'] + 0.6, DOOR['h'] + 0.8, z1 - 0.02, z1 + 0.36, bevel=0.04)]
    m.add('stone-marble', join(*case))
    for s in (-1, 1):
        leaf = [block(0, 2.3, 0.05, DOOR['h'] - 0.05, -0.06, 0.06, bevel=0.01)]
        for py in (0.3, 1.45, 2.9):
            leaf.append(block(0.2, 2.1, py, py + (1.0 if py < 2 else 1.1), 0.05, 0.09, bevel=0.03))
        lf = join(*leaf)
        turn(lf, 'y', 84)
        if s < 0:
            tkit.mirror(lf, 'x')
        move(lf, s * (dw - 0.08), 0, z1 - 0.35)
        m.add('stone-bronze', lf)
        if not web():                                               # the studs: one, set 28 times a leaf
            L = place(s * (dw - 0.08), 0, z1 - 0.35) @ np.diag([float(s), 1.0, 1.0, 1.0]) @ tkit.rot('y', 84)
            m.add('stone-bronze', scatter(geo(tkit.ball(0.035, (0, 0, 0), 1)), [L @ place(0.2 + 1.9 * k / 6, py, 0.08) @ np.diag([float(s), 1.0, 1.0, 1.0]) for py in (0.18, 1.38, 2.75, 4.05) for k in range(7)]))
    # -- the portico
    cr, ch = PORT['col_r'], PORT['col_h']
    px = PORT['w'] / 2
    # The room's floor runs out level through the reveal and the portico; two treads take the
    # 0.45 m down to the piazza ("three shallow steps down, walked as a ramp"). The town places this
    # model 0.45 m up, so the piazza stays at y = 0.
    sy = 0.0
    m.add('stone-paving', block(-dw - 1.6, dw + 1.6, -0.2, -0.004, ROOM_R - 1.2, z1, bevel=0))    # 4 mm under the room's floor: never in one plane with it
    m.add('stone-marble', block(-px - 0.2, px + 0.2, -0.9, sy, z1 - 0.2, PORT['z1'] + 0.2, bevel=0.02))
    for k in range(2):
        zf = PORT['z1'] + 0.2 + 0.62 * (k + 1)
        m.add('stone-marble', block(-px - 0.2, px + 0.2, -0.9, -0.15 * (k + 1), PORT['z1'] + 0.1, zf, bevel=0.02))
    col = tkit.column(ch, cr, 24, 'corinth')
    cg = {k: geo(v) for k, v in col.items()}
    xs = [-px + 1.2 + (PORT['w'] - 2.4) * i / 7 for i in range(8)]
    spots = [(x, PORT['z1'] - 1.0) for x in xs]
    for zz in (PORT['z1'] - 4.6, PORT['z1'] - 8.2):
        spots += [(xs[i], zz) for i in (0, 2, 5, 7)]
    Ms = [place(x, sy, zc) for x, zc in spots]
    m.add('stone-marble', scatter(cg['base'], Ms))
    m.add('stone-granite', scatter(cg['shaft'], Ms))
    m.add('stone-marble', scatter(cg['capital'], Ms))
    for s in (-1, 1):                                                # antae where the portico meets the block
        for x in (s * xs[7], s * xs[5]):
            m.add('stone-marble', block(x - 0.6, x + 0.6, sy, sy + ch, z1 - 0.1, z1 + 0.45, bevel=0.03))
    ey = sy + ch
    ez0, ez1 = z1 - 0.1, PORT['z1'] - 0.2
    # entablature: architrave in three fasciae, frieze, dentils, cornice
    prof = [(0, 0), (0.0, 0.3), (0.04, 0.3), (0.04, 0.62), (0.08, 0.62), (0.08, 0.95), (0.14, 1.02), (0.02, 1.08), (0.02, 1.85), (0.1, 1.9), (0.1, 2.0), (-0.6, 2.0), (-0.6, 0)]
    ent = loft([[(-px + 0.55 - o if sx < 0 else px - 0.55 + o, ey + h, zz + (o if sz > 0 else 0)) for o, h in prof] for sx, zz, sz in ((-1, ez0, 0), (-1, ez1, 1), (1, ez1, 1), (1, ez0, 0))])
    m.add('stone-marble', ent)
    if not web():
        dent = geo(block(-0.07, 0.07, 0, 0.18, 0, 0.14, bevel=0))
        mats = [place(-px + 0.6 + (PORT['w'] - 1.2) * i / 90, ey + 2.0, ez1 + 0.1) for i in range(91)]
        for s in (-1, 1):
            mats += [place(s * (px - 0.5), ey + 2.0, ez0 + (ez1 - ez0) * i / 44, 90 * s) for i in range(45)]
        m.add('stone-marble', scatter(dent, mats))
    cor = [(0.0, 2.18), (0.14, 2.18), (0.2, 2.3), (0.55, 2.36), (0.55, 2.56), (0.66, 2.66), (0.7, 2.66), (0.7, 2.78), (-0.4, 2.78), (-0.4, 2.18)]
    m.add('stone-marble', loft([[(-px + 0.5 - o if sx < 0 else px - 0.5 + o, ey + h, zz + (o if sz > 0 else 0)) for o, h in cor] for sx, zz, sz in ((-1, ez0, 0), (-1, ez1, 1), (1, ez1, 1), (1, ez0, 0))]))
    # pediment: tympanum set back, raking cornice, the seal, acroteria
    py0 = ey + 2.78
    rise = 4.4
    hw = px + 0.2
    m.add('stone-travertine', prism([(-hw + 0.5, py0), (hw - 0.5, py0), (0, py0 + rise - 0.2)], ez1 - 0.55, ez1 - 0.25, 'z'))
    rake = [(0, 0), (0.6, 0), (0.6, 0.14), (0.7, 0.24), (0.74, 0.24), (0.74, 0.4), (0, 0.4)]
    slope = math.atan2(rise, hw)
    for s in (-1, 1):
        L = math.hypot(hw, rise) + 0.3
        rk = prism([(0, -0.05)] + [(u, v) for u, v in ((L, -0.05), (L, 0.5), (0, 0.5))], ez1 - 0.6, ez1 + 0.22, 'z')
        bm = prism([(0, 0.5), (L, 0.5), (L, 0.64), (0, 0.64)], ez1 - 0.6, ez1 + 0.32, 'z')
        rk = join(rk, bm)
        turn(rk, 'z', math.degrees(slope), (0, 0, 0))
        move(rk, -hw - 0.1, py0 - 0.1, 0)
        if s > 0:
            tkit.mirror(rk, 'x')
        m.add('stone-marble', rk)
    if not web():                                                    # modillions up the rake
        for s in (-1, 1):
            for i in range(22):
                t = (i + 0.5) / 22
                b = block(-0.1, 0.1, -0.1, 0.1, ez1 - 0.27, ez1 + 0.15, bevel=0.012)
                turn(b, 'z', s * math.degrees(slope) * -1 if s > 0 else math.degrees(slope), (0, 0, 0))
                move(b, s * hw * (1 - t), py0 + rise * t - 0.17, 0)                       # under the rake, where they show
                m.add('stone-marble', b)
    seal = lathe([(0, 0), (1.25, 0), (1.25, 0.08), (1.1, 0.14), (0, 0.14)], 40)
    turn(seal, 'x', 90)
    m.add('lit-seal', move(seal, 0, py0 + 1.65, ez1 - 0.26))      # index.js SEAL has this place by hand, for its glow: move both
    ringm = lathe([(1.25, 0), (1.45, 0), (1.45, 0.16), (1.38, 0.2), (1.25, 0.16)], 40)
    turn(ringm, 'x', 90)
    m.add('stone-bronze', move(ringm, 0, py0 + 1.65, ez1 - 0.26))
    for x, yy, sc in ((0, py0 + rise + 0.25, 1.0), (-hw, py0 + 0.45, 0.7), (hw, py0 + 0.45, 0.7)):
        m.add('stone-marble', block(x - 0.55 * sc, x + 0.55 * sc, yy, yy + 0.5 * sc, ez1 - 0.5, ez1 + 0.3, bevel=0.04))
    m.anchor('apex', 0, py0 + rise + 0.75, ez1 - 0.1, 0)
    # the portico's roof: tiled, ridge running back to the block
    sub = tkit.Model('proof')
    parts.roof_tile(sub, -hw + 0.2, hw - 0.2, ez0, ez1 - 0.8, py0 + 0.42, pitch=math.degrees(slope), style='gable_z', over=0.2, layer='shell', seed='portico', antefix=False)
    m.take(sub, shift(0, -0.02, 0))
    # coffered ceiling of the portico (seen from board 13 and the threshold)
    m.add('stone-travertine', block(-px + 0.6, px - 0.6, ey + 0.9, ey + 1.2, ez0, ez1 - 0.6, bevel=0))
    if not web():
        beams = [block(x - 0.4, x + 0.4, ey - 0.0, ey + 0.95, ez0, ez1 - 0.5, bevel=0.03) for x in (xs[2], xs[5])]
        beams += [block(-px + 0.6, px - 0.6, ey, ey + 0.95, zz - 0.4, zz + 0.4, bevel=0.03) for zz in (PORT['z1'] - 4.6, PORT['z1'] - 8.2)]
        m.add('stone-marble', join(*beams))
    return m


def fountain():
    """The piazza's fountain, in its own frame: an octagonal basin on two steps, a baluster, two
    bowls and a bronze pine cone, water in each and falling between."""
    m = tkit.Model('fountain')

    def octa(r, y0, y1, bevel=0.03):
        return prism([(r * math.sin(TAU * (k + 0.5) / 8), r * math.cos(TAU * (k + 0.5) / 8)) for k in range(8)], y0, y1, 'y', bevel)
    m.add('stone-travertine', octa(5.0, -0.05, 0.16))
    m.add('stone-travertine', octa(4.4, 0.16, 0.34))
    # basin wall: moulded outside, plain inside
    prof = [(0, 0.34), (0.1, 0.34), (0.16, 0.44), (0.1, 0.52), (0.1, 0.9), (0.2, 1.0), (0.24, 1.06), (0.24, 1.16), (-0.3, 1.16), (-0.3, 0.34)]
    R = 3.55
    rings = []
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        rings.append([((R + o / math.cos(TAU / 16)) * math.sin(a), y, (R + o / math.cos(TAU / 16)) * math.cos(a)) for o, y in prof])
    m.add('stone-marble', loft(rings, loop=True))
    m.add('stone-travertine', octa(R - 0.25, 0.3, 0.5, 0))
    m.add('lit-water', octa(R - 0.28, 0.5, 0.98, 0))
    if not web():                                                   # a panel and a boss on each face
        for k in range(8):
            G = place(0, 0, 0, 360 * k / 8) @ shift(0, 0, R * math.cos(TAU / 16) + 0.1)
            m.add('stone-marble', geo(join(block(-1.0, 1.0, 0.56, 0.9, 0, 0.035, bevel=0.02), tkit.ball(0.11, (0, 0.73, 0.03), 1, (1, 1, 0.5)))).xf(G))
    seg = 16 if web() else 40

    def swell(pts):
        """A turned profile between its mouldings: the same points on a curve."""
        if web():
            return pts
        out = []
        for i in range(len(pts) - 1):
            a, b, c_, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            for k in range(3):
                t = k / 3
                out.append(tuple(max(0.0, 0.5 * (2 * b[j] + (c_[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c_[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c_[j] + d[j]) * t ** 3)) for j in (0, 1)))
        return out + [pts[-1]]
    m.add('stone-marble', lathe([(0, 0.4), (0.7, 0.4), (0.7, 1.2), (0.6, 1.3), *swell([(0.42, 1.36), (0.3, 1.6), (0.36, 1.9), (0.44, 2.1), (0.3, 2.3), (0.26, 2.42), (0.5, 2.52)]),
                                 (1.3, 2.72), (1.93, 2.95), (1.99, 2.95), (2.07, 3.0), (2.08, 3.08), (2.02, 3.13), (1.92, 3.12), (1.86, 3.02), (1.2, 2.86), (0, 2.86)], seg))
    m.add('lit-water', lathe([(0, 2.9), (1.88, 2.9), (1.92, 3.02), (0, 3.02)], seg))
    m.add('stone-marble', lathe([(0, 2.9), (0.26, 2.9), (0.2, 3.3), (0.26, 3.7), (0.2, 3.9), (0.3, 3.98), (0.8, 4.12), (1.06, 4.26), (1.12, 4.26), (1.18, 4.31), (1.18, 4.38), (1.12, 4.42), (1.03, 4.4), (1.0, 4.32), (0.7, 4.22), (0, 4.22)], seg))
    m.add('lit-water', lathe([(0, 4.24), (1.04, 4.24), (1.07, 4.33), (0, 4.33)], seg))
    cone_ = lathe([(0, 4.24), (0.12, 4.24), (0.1, 4.5), (0.24, 4.6), (0.32, 4.85), (0.26, 5.15), (0.12, 5.4), (0, 5.48)], 12)
    m.add('stone-bronze', cone_)
    if not web():
        sc = []
        scale = geo(prism([(0, -0.09), (0.05, -0.02), (0.045, 0.05), (0, 0.10), (-0.045, 0.05), (-0.05, -0.02)], -0.01, 0.03, 'z', 0.008))
        for row in range(9):                                        # its scales, each over the two below, points outward
            t = row / 8
            rr = 0.05 + 0.27 * math.sin(math.pi * min(1.0, 0.24 + 0.72 * t)) ** 0.8
            for k in range(11):
                sc.append(place(0, 0, 0, 360 * (k + 0.5 * (row % 2)) / 11) @ shift(0, 4.58 + 0.095 * row, rr) @ tkit.rot('x', 24 - 46 * t))
        m.add('stone-bronze', scatter(scale, sc))
    # water falling: thin sheets from each bowl's lip at eight points
    falls = []
    r = tkit.rng('falls')
    for rr, y0, y1, n in ((2.10, 3.125, 0.98, 46), (1.20, 4.41, 3.02, 27)):    # threads of water over the lip, some broad, most thin, bunched and with gaps
        for k in range(n):
            a = TAU * (k + 0.95 * r.random()) / n
            a += 0.05 * math.sin(5 * a + rr)
            M, out = tkit.rot('y', math.degrees(a)), 0.07 + 0.12 * r.random()
            M[:3, 0] *= 0.10 + 0.34 * r.random() ** 3
            M[:3, 1] = [-out * math.sin(a), y0 - y1, -out * math.cos(a)]                 # leaning in from where it lands to the lip
            M[:3, 2] *= 0.14
            M[:3, 3] = [(rr + out) * math.sin(a), y1, (rr + out) * math.cos(a)]
            falls.append(M)
    m.add('lit-fall', scatter(flora.card(1.0), falls))
    m.light((0, 1.3, 0), 'lit-water', 420.0, 1.2, 'night')
    m.anchor('rim', 0, 1.16, R + 0.0, 0)
    return m


# The commit graph: the line in the room's floor, run out through the door and through the town.
# Each branch ends at a place: (name, [(x, z), ...] from the trunk to the node).
TRUNK = [(0, 12.0), (0, 50.4)], [(0, 59.6), (0, 151.0)]
RING = (0.0, 55.0, 4.6)
BRANCHES = {
    'north':   [(-36.0, 34.6), (36.0, 34.6)],
    'fold':    [(-36.0, 34.6), (-36.0, 19.0), (-38.0, 19.0)],
    'odeon':   [(36.0, 34.6), (36.0, 22.4), (40.6, 22.4)],
    'tavern':  [(0, 48.4), (-24.4, 48.4)],
    'smithy':  [(0, 43.6), (24.4, 43.6)],
    'counting': [(0, 62.4), (24.4, 62.4)],
    'schola':  [(0, 75.6), (-16.0, 75.6), (-16.0, 77.4)],
    'shrine':  [(0, 77.0), (7.2, 77.0), (7.2, 78.6)],
    'domus':   [(0, 110.5), (-3.2, 110.5)],
    'garden':  [(0, 128.0), (3.8, 128.0)],
    'post':    [(0, 143.0), (-5.6, 143.0)],
    'gate':    [(0, 150.0), (0, 151.0)],
}
NODELESS = ('north',)


def graph_line(width=0.34):
    """The line: a bronze strip let into the paving, standing 12 mm proud, a ring round the
    fountain, and a node where each branch ends."""
    m = tkit.Model('line')
    strips = []

    def strip(a, b, w=width):
        (ax, az), (bx, bz) = a, b
        if abs(ax - bx) < 1e-6:
            if max(az, bz) > 79.6 and abs(ax) < 2.2:                # on the cardo the road is cambered: the line rides its crown
                lo = max(min(az, bz), 79.6)
                out = [block(ax - w / 2, ax + w / 2, -0.02, 0.085, lo - w / 2, max(az, bz) + w / 2, bevel=0)]
                if min(az, bz) < 79.6:
                    out.append(block(ax - w / 2, ax + w / 2, -0.02, 0.014, min(az, bz) - w / 2, 79.6, bevel=0))
                return join(*out)
            return block(ax - w / 2, ax + w / 2, -0.02, 0.014, min(az, bz) - w / 2, max(az, bz) + w / 2, bevel=0)
        x0, x1 = min(ax, bx) - w / 2, max(ax, bx) + w / 2
        if az < 79.6:
            return block(x0, x1, -0.02, 0.014, az - w / 2, az + w / 2, bevel=0)
        # a branch over the road, up the kerb and across the footway, and on over the earth
        reach = [(max(x0, a), min(x1, b), top) for a, b, top in ((-2.2, 2.2, 0.085), (-4.3, -2.2, 0.175), (2.2, 4.3, 0.175), (-9.0, -4.3, 0.0)) if max(x0, a) < min(x1, b) - 0.05]
        return join(*[block(a, b, -0.04, top, az - w / 2, az + w / 2, bevel=0) for a, b, top in reach])
    for seg_ in TRUNK:
        strips.append(strip(*seg_))
    for name, pts in BRANCHES.items():
        for a, b in zip(pts, pts[1:]):
            strips.append(strip(a, b, width * 0.8))
    if RING:
        cx, cz, rr = RING
        strips.append(move(lathe([(rr - 0.2, -0.02), (rr + 0.2, -0.02), (rr + 0.2, 0.014), (rr - 0.2, 0.014)], 64), cx, 0, cz))
    m.add('lit-line', merge([geo(s) for s in strips]))
    nodes = []
    for name, pts in BRANCHES.items():
        if name in NODELESS:
            continue
        x, z = pts[-1]
        lift = (0.19 if abs(x) < 4.3 else -0.01) if (z > 79.6 and name != 'gate') else (0.08 if name == 'gate' else 0.0)
        nodes.append(move(lathe([(0, -0.02), (0.55, -0.02), (0.55, 0.02), (0.45, 0.035), (0, 0.035)], 24), x, lift, z))
        m.anchor(name, x, 0, z)
    m.add('lit-node', nodes)
    return m


def rows(x0, x1, z0, z1, y, seed, deep=(0.55, 1.00), long=(0.65, 1.60), joint=-0.002, sunk=0.005, patched=0.035):
    """Paving in rough rows from x0 to x1, no two of one depth nor their stones of one length, no joint running on into the next row's: where each slab of a
    metre is laid. Some have sunk a little, and here and there a broken one has been made good with small pieces."""
    r = tkit.rng(('rows', seed))
    near = lambda v: round(v * 20) / 20                                # to 50 mm: alike numbers pack small in the file
    out, z, before = [], z0, []
    while z < z1 - 1e-6:
        d = near(r.uniform(*deep))
        if z1 - z - d < deep[0] * 0.8:
            d = z1 - z if z1 - z < deep[1] * 1.2 else near((z1 - z) / 2)
        x, cuts = x0, []
        while x < x1 - 1e-6:
            for _ in range(6):
                w = near(r.uniform(*long))
                if all(abs(x + w - c) > 0.12 for c in before):
                    break
            if x1 - x - w < long[0] * 0.7:
                w = x1 - x if x1 - x < long[1] * 1.1 else near((x1 - x) / 2)
            low = y - (0.010 if sunk > 0.004 and r.random() < 0.05 else sunk * int(3 * r.random()) / 2)
            cells = [(x, z, w, d)]
            if r.random() < patched and w > 1.0 and d > 0.65:
                a, b = near(w * r.uniform(0.35, 0.6)), near(d * r.uniform(0.4, 0.6))
                cells = [(x, z, a, d), (x + a, z, w - a, b), (x + a, z + b, w - a, d - b)]
            out += [place(p + s / 2, low, q + t / 2, 0, (s - joint, 1, t - joint)) for p, q, s, t in cells]
            x += w
            cuts.append(x)
        z, before = z + d, cuts[:-1]
    return out


def ground():
    """Everything underfoot: the piazza's slabs in their rows, the cardo's basalt between
    kerbs and footways with stepping stones, the packed earth inside the walls."""
    m = tkit.Model('ground')
    # earth inside the walls, with a skirt so the paving can sit proud of it
    m.add('stone-earth', tkit.dice(block(-63, 59, -0.4, -0.03, -34, 153, bevel=0), 12.0))
    # the piazza: rough rows from side to side, a course sawn to one width down the middle for the way line to be let into, and a sill of long blocks where
    # the street's setts begin
    x0, x1, z0, z1 = -26.6, 26.6, 33.0, 79.6
    if web():
        m.add('stone-paving', tkit.slab_grid(x0, x1, z0, z1, 0.0, 6, 5, joint=0.014, seed='piazza'))
    else:
        slabs = rows(x0, -0.25, z0, z1 - 0.5, 0.0, 'west') + rows(0.25, x1, z0, z1 - 0.5, 0.0, 'east') + rows(-0.25, 0.25, z0, z1 - 0.5, 0.0, 'middle', deep=(0.9, 1.5), patched=0)
        slabs += rows(x0, -4.3, z1 - 0.5, z1, 0.0, 'end west', deep=(0.5, 0.5)) + rows(4.3, x1, z1 - 0.5, z1, 0.0, 'end east', deep=(0.5, 0.5))
        for s in (-1, 1):                                              # and the footways of the street it leads into
            slabs += rows(*sorted((s * 2.5, s * 4.3)), 79.6, 151.5, 0.14, ('foot', s), deep=(0.72, 1.24), long=(0.62, 1.2), sunk=0.002)
        m.add('stone-paving', scatter(geo(block(-0.5, 0.5, -0.12, 0.0, -0.5, 0.5, bevel=0)), slabs))
        m.add('stone-paving-inset', scatter(geo(block(-0.5, 0.5, -0.12, 0.0, -0.5, 0.5, bevel=0)), rows(-4.3, 4.3, z1 - 0.5, z1, 0.004, 'sill', deep=(0.5, 0.5), long=(0.9, 1.3), sunk=0.002, patched=0)))
    m.add('stone-earth', block(x0 - 0.3, x1 + 0.3, -0.2, -0.020, z0 - 0.3, z1 + 0.3, bevel=0))       # the bed under the joints
    # the forecourt between the portico steps and the piazza, and the two side paths
    m.add('stone-paving', tkit.slab_grid(-13, 13, 31.2, 32.74, 0.0, 1 if web() else 18, 1 if web() else 2, joint=0.014, seed='fore'))
    for s in (-1, 1):
        m.add('stone-paving-inset', tkit.slab_grid(s * 36 - 1.1, s * 36 + 1.1, 15.0, 33.5, 0.0, 2, 1 if web() else 20, joint=0.014, jitter=0.008, seed=('side', s)))
        m.add('stone-paving-inset', tkit.slab_grid(min(s * 26.6, s * 37.1), max(s * 26.6, s * 37.1), 33.5, 35.7, 0.0, 1 if web() else 11, 2, joint=0.014, jitter=0.008, seed=('side2', s)))
    # the cardo: road 4.3 m, kerbs, footways 1.8 m
    cz0, cz1 = 79.6, 151.5
    if web():
        for s in (-1, 1):
            m.add('stone-paving', tkit.slab_grid(s * 2.5 if s > 0 else -4.3, 4.3 if s > 0 else -2.5, cz0, cz1, 0.14, 2, 8, thick=0.3, joint=0.014, jitter=0.002, seed=('foot', s)))
        m.add('stone-basalt', block(-2.2, 2.2, -0.2, 0.03, cz0, cz1, bevel=0))
        for s in (-1, 1):
            m.add('stone-basalt', tkit.slab_grid(s * 2.2 if s > 0 else -2.5, 2.5 if s > 0 else -2.2, cz0, cz1, 0.16, 1, 8, thick=0.4, joint=0.01, seed=('kerb', s)))
    else:
        road(m)
        kerbs(m)
    # earth paths to the fold and the odeon are the side paths above; worn ground round the fold
    return m


# -- the street underfoot: many-sided basalt, two ruts, kerbs and stepping stones (Pompeii's Via dell'Abbondanza)

ROAD = {'x0': 0.125, 'x1': 2.16, 'rut': 0.72}                         # from the way line's edge to under the kerb; where the wheels go
PARTS = ((79.6, 91.0, 3), (91.0, 151.6, 12))                          # the forecourt's stretch and the south's, each in so many lengths
CROSSINGS = (84.0, 118.0, 140.0)                                      # plan.js TRACE.stones
LET_IN = ((-1, 110.5), (1, 128.0), (-1, 143.0))                       # where a branch of the way line goes up over the kerb (plan.js TRACE.street): there it lies 0.16 up


def road_top(x, z=0.0):
    """How high the road lies x from its middle: level under the way line, falling to the kerbs, cut by the wheels. finish.js ('basalt') has the same."""
    x = abs(x)
    return 0.050 - 0.050 * (max(0.0, x - 0.45) / 2.2) ** 2 - 0.036 * math.exp(-((x - ROAD['rut']) / 0.095) ** 2)


def clip(cell, side):
    """What of a convex outline lies where side(x, z) <= 0."""
    out, s = [], [side(*p) for p in cell]
    for (a, sa), (b, sb) in zip(zip(cell, s), zip(cell[1:] + cell[:1], s[1:] + s[:1])):
        if sa <= 0:
            out.append(a)
        if (sa < 0) != (sb < 0) and sa != sb:
            t = sa / (sa - sb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def sett(cell, high, lean):
    """One of the road's stones, (V, F): its foot down in the joint, a worn shoulder, a top a little domed; sawn straight where the way line is let in, and
    hollowed where the wheels cross it."""
    # its sharp corners knocked off, and no side too short to see
    pts = [p for p, q in zip(cell, cell[1:] + cell[:1]) if math.hypot(p[0] - q[0], p[1] - q[1]) > 0.045]
    ring = []
    for i, (a, b) in enumerate(pts):
        (p, q), (u, v) = pts[i - 1], pts[(i + 1) % len(pts)]
        l0, l1 = math.hypot(p - a, q - b), math.hypot(u - a, v - b)
        sawn = a < ROAD['x0'] + 0.01 or a > ROAD['x1'] - 0.01
        if ((p - a) * (u - a) + (q - b) * (v - b)) / (l0 * l1) > -0.62 and not sawn:
            for c, d, l in ((p, q, l0), (u, v, l1)):
                f = min(0.30, 0.075 / l)
                ring.append((a + (c - a) * f, b + (d - b) * f))
        else:
            ring.append((a, b))
    chords = []
    for off in (-0.155, -0.058, 0.058, 0.155):                        # the edges and the floor of a rut
        c = ROAD['rut'] + off
        if min(p[0] for p in ring) < c - 0.03 and max(p[0] for p in ring) > c + 0.03:
            new = []
            for (a, b), (u, v) in zip(ring, ring[1:] + ring[:1]):
                new.append((a, b))
                if (a < c) != (u < c):
                    if min(abs(a - c), abs(u - c)) < 1e-9:
                        continue
                    new.append((c, b + (v - b) * (c - a) / (u - a)))
            ring = new
            chords.append(c)
    n = len(ring)
    x, z = np.mean(ring, axis=0)
    V, F = [], []
    for inset, drop in ((0.0, 0.050), (0.027, 0.018), (0.090, 0.0)):       # each turns less than the exporters' crease, so the shoulder is drawn round
        for a, b in ring:
            d = math.hypot(a - x, b - z)
            sawn = a < ROAD['x0'] + 0.01
            k = 1 - min(inset, 0.45 * d) / d
            p, q = a if sawn else x + (a - x) * k, z + (b - z) * k
            y = max(road_top(p) + high + lean[0] * (p - x) + lean[1] * (q - z), 0.0095)      # a rut is worn in the stone, not through it to the bed
            V.append((p, y - drop * (0.25 if sawn and drop < 0.05 else 1.0), q))
    for r in (0, 1):
        for i in range(n):
            j = (i + 1) % n
            F.append((r * n + i, (r + 1) * n + i, (r + 1) * n + j, r * n + j))
    tops = [list(range(2 * n, 3 * n))]
    if chords:
        for c in chords:
            at = [2 * n + i for i, (a, _) in enumerate(ring) if abs(a - c) < 1e-9]
            if len(at) != 2:
                continue
            for k, face in enumerate(tops):
                if all(v in face for v in at):
                    i, j = sorted(face.index(v) for v in at)
                    if 1 < j - i < len(face) - 1:
                        tops[k:k + 1] = [face[i:j + 1], face[j:] + face[:i + 1]]
                    break
        F += [tuple(f) for f in tops]
    else:
        V.append((x, road_top(x) + high + 0.004, z))
        F += [(2 * n + i, 3 * n, 2 * n + (i + 1) % n) for i in range(n)]
    return V, F


def upward(V, F):
    """A Geo of these faces, each turned to look up."""
    V = np.array(V, dtype=np.float64)
    L, Cn = [], []
    for f in F:
        P = V[list(f)]
        ny = sum((P[i - 1][2] - P[i][2]) * (P[i][0] + P[i - 1][0]) for i in range(len(f)))
        L.extend(f if ny > 0 else f[::-1])
        Cn.append(len(f))
    return tkit.Geo(V, np.array(L, dtype=np.int64), np.array(Cn, dtype=np.int64))


def setts(which, kind, long, start=0, tones=4):
    """Half the road's width for a length of it, its middle at z = 0, in so many tones: [Geo]. Every kind begins and ends alike, so any may follow any; the
    same turned about is the road's other half. start: -1 or 1, that end sawn straight."""
    ends, r = tkit.rng('road ends'), tkit.rng(('road', which, kind))
    rows = 2 * round(long / 1.22)
    pitch = long / rows
    seeds = []
    for k in range(rows):
        shut = k in (0, rows - 1)
        g = ends if shut else r
        for x in ((0.30, 0.76, 1.29, 1.86), (0.55, 1.14, 1.76))[k % 2]:      # so that a stone, and not the joint between two, lies in the wheels' way
            dx, dz, w, drop = g.gauss(0, 0.065), g.gauss(0, 0.085), g.gauss(0, 0.035), g.random()
            if not shut and drop < 0.10:                               # where a stone is wanting its neighbours are the larger
                continue
            seeds.append((x + max(-0.13, min(0.13, dx)), -long / 2 + pitch * (k + 0.5) + max(-0.14, min(0.14, dz)), max(-0.05, min(0.05, w)), k))
    small = tkit.rng(('road, small', which, kind))                     # its own, so that what it adds moves no other stone
    for _ in range(2 + (which == 0)):                                  # where the joints between large ones ran widest a small one was driven in
        spots = [(small.uniform(0.35, 1.95), small.uniform(-long / 2 + 0.7, long / 2 - 0.7)) for _ in range(80)]
        room = lambda p: min(math.hypot(p[0] - s[0], p[1] - s[1]) for s in seeds)      # noqa: B023
        x, z = max((p for p in spots if abs(p[0] - ROAD['rut']) > 0.17), key=room)
        seeds.append((x, z, -0.11, -1))
    split = set(small.sample([n for n, (x, _, _, k) in enumerate(seeds) if 1 < k < rows - 2 and x > 0.95], 2 - which))
    about = [(x, z, w) for x, z, w, _ in seeds] + [(x, z + (long if k == 0 else -long), w) for x, z, w, k in seeds if k in (0, rows - 1)]
    out = [([], []) for _ in range(tones)]
    for n, (x, z, w, k) in enumerate(seeds):
        cell = [(x - 0.8, z - 0.8), (x + 0.8, z - 0.8), (x + 0.8, z + 0.8), (x - 0.8, z + 0.8)]
        gap = 0.003 + 0.006 * r.random()
        for p, q, v in about:
            dx, dz = p - x, q - z
            far = math.hypot(dx, dz)
            if 1e-6 < far < 1.7 and cell:
                cell = clip(cell, lambda a, b: ((a - x) * dx + (b - z) * dz) / far - (far / 2 + (w - v) / 2) + gap)      # noqa: B023
        cell = clip(clip(cell, lambda a, b: ROAD['x0'] - a), lambda a, b: a - ROAD['x1'])
        if start:
            cell = clip(cell, lambda a, b: start * b - long / 2)
        if len(cell) < 3 or np.ptp([p[0] for p in cell]) < 0.06 or np.ptp([p[1] for p in cell]) < 0.06:
            continue
        high, lean = -0.011 * r.random() ** 1.5, (0.022 * (r.random() - 0.5), 0.022 * (r.random() - 0.5))
        if 0 <= k and small.random() < 0.12:                            # trodden lower than its neighbours
            high -= 0.010
        parts = [cell]
        if n in split:                                                 # cracked through, and one half sunk
            turn, off = small.uniform(0, math.pi), small.uniform(-0.05, 0.05)
            across = lambda a, b: (a - x) * math.cos(turn) + (b - z) * math.sin(turn) - off      # noqa: B023
            parts = [clip(cell, lambda a, b: across(a, b) + 0.004), clip(cell, lambda a, b: 0.004 - across(a, b))]      # noqa: B023
        A, B = out[(n * 7 + n // 4 + kind) % tones]
        for i, piece in enumerate(parts):
            V, F = sett(piece, high - 0.006 * i, lean)
            B += [tuple(len(A) + v for v in f) for f in F]
            A += V
    return [upward(A, B) for A, B in out if A]


def road(m):
    m.add('stone-basalt', tkit.dice(block(-2.21, 2.21, -0.12, -0.012, PARTS[0][0], PARTS[0][1], bevel=0), 3.0))      # the bed; from 91 on it is wares.py's
    for s in (-1, 1):
        m.add('stone-basalt', tkit.dice(block(min(s * 2.4, s * 4.3), max(s * 2.4, s * 4.3), 0.0, 0.1335, PARTS[0][0], PARTS[0][1], bevel=0), 3.0))
    for s, a, b in ((1, 100.9, 115.9), (1, 139.1, 150.0), (-1, 102.0, 119.0), (-1, 121.0, 136.0)):      # and under the shops' floors, beside which the open country showed
        V = [(s * x, y, z) for z in (a, (a + b) / 2, b) for x, y in ((4.24, -0.20), (4.28, -0.018), (7.20, -0.018), (7.24, -0.20))]
        m.add('stone-basalt', upward(V, [(4 * k + i, 4 * k + i + 1, 4 * k + i + 5, 4 * k + i + 4) for k in (0, 1) for i in range(3)]))      # its edges turned down: a flat sheet alone may be taken for its own underside on the way to the file
    for which, (z0, z1, slots) in enumerate(PARTS):
        long = (z1 - z0) / slots
        kinds = 1 if which == 0 else 2
        at, r = {}, tkit.rng(('lengths', which))
        for k in range(slots):
            z = z0 + long * (k + 0.5)
            for s in (-1, 1):
                if which == 0 and k == 0:                               # the first stones are sawn to meet the piazza's paving
                    m.add('stone-basalt', [g.xf(place(0, 0, z, 0 if s > 0 else 180)) for g in setts(which, 7 + s, long, -s)])
                else:
                    at.setdefault((k // 2 + int(2 * r.random())) % kinds, []).append(place(0, 0, z, 0 if s > 0 else 180))
        for kind, Ms in at.items():
            m.add('stone-basalt', [scatter(g, Ms) for g in setts(which, kind, long, tones=4 - which)])
    crossings(m)


def boulder(hx, hz, high, seed, n=14):
    """A stepping stone: a long block with its corners gone, trodden round along the top, knocked here and there by a hub."""
    r = tkit.rng(('step', seed))
    turn = 6 * r.random()
    out = [1 + 0.045 * math.sin(2 * TAU * k / n + turn) + 0.02 * math.sin(3 * TAU * k / n + 2 * turn) + r.gauss(0, 0.010) for k in range(n)]
    knock = {int(r.random() * n): 0.05 + 0.03 * r.random() for _ in range(2)}
    V, F = [], []
    for j, (size, y) in enumerate(((1.075, -0.03), (1.0, 0.62), (0.935, 0.79), (0.853, 0.903), (0.768, 0.96), (0.64, 0.987))):
        for k in range(n):
            a = TAU * k / n
            c, s = (math.copysign(abs(v) ** (1 / 2.2), v) for v in (math.sin(a), math.cos(a)))      # by equal turns of its side, so no corner is an edge
            p = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2) * (out[k] + r.gauss(0, 0.004)) * size
            hit = knock.get(k, 0.0) if j in (1, 2, 3, 4) else 0.0
            V.append((hx * c * p * (1 - 1.2 * hit), y * high * (1 - hit * (j > 2)) + (r.gauss(0, 0.002) if j else 0), hz * s * p * (1 - 0.6 * hit)))
    V.append((0, high * 1.0, 0))
    for j in range(5):
        for k in range(n):
            i = (k + 1) % n
            F.append((j * n + k, (j + 1) * n + k, (j + 1) * n + i, j * n + i))
    F += [(5 * n + k, 6 * n, 5 * n + (k + 1) % n) for k in range(n)]
    return upward(V, F)


def crossings(m):
    """Three stones to cross by, no two alike, the wheels' ways between them; the middle one is sawn through for the way line, which lies on its sill."""
    outer, inner = [], []
    for z in CROSSINGS:
        r = tkit.rng(('crossing', z))
        for n, (at, x, wide, long, high) in enumerate(((outer, -1.44, 1.02, 0.95, 1.05), (outer, 1.43, 0.94, 1.08, 0.96), (inner, -0.262, 1.0, 0.97, 1.03), (inner, 0.258, 0.97, 1.05, 0.98))):
            a, b, c = (1 + 0.10 * (r.random() - 0.5) for _ in range(3))
            at.append(place(x, 0, z + 0.05 * (r.random() - 0.5), 180 * (n % 2) + 5 * (r.random() - 0.5), (wide * a, high * b, long * c)))
        V = [(x, y, z + e * d) for y, d in ((0.0, 0.53), (0.150, 0.505), (0.158, 0.48)) for e in (-1, 1) for x in (-0.15, 0.15)]
        m.add('stone-basalt', upward(V, [(0, 1, 5, 4), (4, 5, 9, 8), (2, 3, 7, 6), (6, 7, 11, 10), (8, 9, 11, 10)]))
    m.add('stone-basalt', [scatter(boulder(0.33, 0.48, 0.265, 'a'), outer), scatter(boulder(0.116, 0.48, 0.255, 'c', 12), inner)])


def kerbstone(seed, low=False):
    """A block of the kerb a metre long, its road side at x = 0: a rough face, an edge the hubs have rounded, a top worn by feet."""
    r = tkit.rng(('kerb', seed))
    prof = ((0.000, -0.030), (0.017, 0.080), (0.034, 0.148), (0.066, 0.178), (0.200, 0.187), (0.340, 0.178), (0.420, 0.110)) if not low else ((0.000, -0.030), (0.015, 0.080), (0.028, 0.140), (0.052, 0.163), (0.200, 0.165), (0.340, 0.162), (0.420, 0.110))
    at = ((0.001, 0), (0.014, 1), (0.055, 2), (0.29, 3), (0.52, 3), (0.76, 3), (0.945, 2), (0.986, 1), (0.999, 0))
    hit = r.choice((3, 4, 5))
    V, F, n = [], [], len(prof)
    for i, (t, d) in enumerate(at):
        swell = r.gauss(0, 0.008)
        for j, (x, y) in enumerate(prof):
            e = (1.0 if d > 1 else 0.35) * (0.3 if low else 1.0)
            x += {0: 0.014, 1: 0.008, 2: 0.002}.get(d, 0.0) * (j < 4) + e * (swell + r.gauss(0, 0.002)) * (j < 4) + r.gauss(0, 0.012) * (j > 4)
            y = y * {0: 0.62, 1: 0.90, 2: 0.975}.get(d, 1.0) + e * r.gauss(0, 0.004) if y > 0 else y      # its ends are worn down, never past the course below: a face that leans out is not laid (export_site.py top_faces)
            if i == hit and j in (2, 3) and not low:                              # a hub has had this
                x, y = x + 0.020, y - 0.014
            V.append((x, y, t - 0.5))
    for i in range(len(at) - 1):
        for j in range(n - 1):
            F.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    return upward(V, F)


def kerbs(m):
    for which, (z0, z1, _) in enumerate(PARTS):
        stones = [kerbstone((which, k)) for k in range(3)] + [kerbstone('low', True)] * which      # the last: where the way line comes up, level
        at = [[] for _ in stones]
        for s in (-1, 1):
            r = tkit.rng(('kerbs', which, s))
            z, n = z0, 0
            while z < z1 - 0.01:
                long = r.uniform(0.82, 1.42)
                if z1 - z - long < 0.7:
                    long = z1 - z if z1 - z < 1.5 else (z1 - z) / 2
                mid = z + long / 2
                line = any(s == side and abs(mid - b) < long / 2 + 0.35 for side, b in LET_IN)
                tall = 1.0 if line else r.uniform(0.97, 1.16)
                at[-1 if line else (n + int(2 * r.random())) % 3].append(place(s * (2.100 + 0.012 * r.random()), 0, mid, (0 if s > 0 else 180) + 1.2 * (r.random() - 0.5), (1.0, tall, long)))
                z, n = z + long, n + 1
        m.add('stone-basalt', [scatter(g, Ms) for g, Ms in zip(stones, at) if Ms])
    edge, r = [], tkit.rng('footway edge')                              # and the footways' own edging, where they rise from the square and stand over the open earth
    for s in (-1, 1):
        edge += [place(s * x, 0, 79.585, 270, (1.0, 0.89, 0.88)) for x in (2.98, 3.87)]
        z = 79.66
        while z < 90.9:
            long = min(0.05 * int(r.uniform(18, 29)), 91.0 - z)
            edge.append(place(s * 4.35, 0, z + long / 2, 180 if s > 0 else 0, (1.0, 0.86 + 0.02 * int(3 * r.random()), long)))
            z += long
    m.add('stone-basalt', scatter(kerbstone('edge', True), edge))
    for s in (-1, 1):                                                  # where the street begins, a guard stone at either kerb's end
        m.add('stone-basalt', boulder(0.225, 0.20, 0.31, ('mouth', s), 10).xf(place(s * 2.31, 0, 79.72)))


def arch_bricks(w, spring, thick=0.46, foot=-0.2, proud=0.012, n=16):
    """A round relieving arch of brick with its two legs, nearly flush with the wall it is in: what the walls of Rome have along their inner side. One
    piece, faces toward +z and its rims; its bricks are the shader's, which turns their courses with the arch (finish.js, 'brick')."""
    r = w / 2
    line = lambda q: [(-q, foot)] + [(-q * math.cos(math.pi * i / n), spring + q * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(q, foot)]      # noqa: E731
    inner, outer = line(r), line(r + thick)
    m = len(inner)
    V = [(x, y, z) for z in (proud, -0.01) for q in (inner, outer) for x, y in q]
    F = []
    for i in range(m - 1):
        a, b, c, d = i, i + 1, m + i, m + i + 1                         # the face; then the rim inside the arch and the one round it
        F += [(a, b, d), (a, d, c), (a, 2 * m + a, 2 * m + b), (a, 2 * m + b, b), (c, d, 2 * m + d), (c, 2 * m + d, 2 * m + c)]
    P = np.array(V)
    F = [f if np.dot(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]), way) > 0 else f[::-1] for f, way in zip(F, _ways(P, m, spring))]
    return tkit.Geo(P, np.array(F, dtype=np.int64).ravel(), np.full(len(F), 3, dtype=np.int64))


def _ways(P, m, spring):
    """Which way each triangle of arch_bricks() looks: out of the wall, into the arch, out from it."""
    for i in range(m - 1):
        mid = (P[i] + P[i + 1]) / 2
        out = np.array([mid[0], max(mid[1] - spring, 0.0), 0.0])
        yield from ((0, 0, 1),) * 2 + (-out,) * 2 + (out,) * 2


def footing(long, seed):
    """A bay's length of the wall's lowest course, half in the ground: stones of no one size, their upper edge knocked off. Out of the wall is +z."""
    r = tkit.rng(('footing', seed))
    cuts = [0.0]
    while cuts[-1] < long - 1.5:
        cuts.append(cuts[-1] + 0.55 + 0.85 * r.random())
    cuts.append(long)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        hi, deep, off = 0.19 + 0.11 * r.random(), 0.055 + 0.04 * r.random(), 0.03 + 0.05 * r.random()
        g = geo(prism([(-0.02, -0.3), (deep, -0.3), (deep, hi - off), (deep - 0.6 * off, hi - 0.25 * off), (deep - 1.1 * off, hi), (-0.02, hi)], a, b, 'x', 0))
        V = g.V.copy()
        V[:, 1] += np.where(V[:, 1] > 0, 0.024 * (r.random() - 0.5) * np.where(V[:, 0] > (a + b) / 2, 1, -1), 0)      # none lies level
        out.append(tkit.Geo(V, g.L, g.C))
    return merge(out).at(-long / 2)


def town_wall():
    """The wall on the north, west and south: coursed tufa blocks, a walk, merlons."""
    m = tkit.Model('wall')
    r = tkit.rng('wall')
    H, TH = 6.4, 1.6
    runs = [((-63, -34), (59, -34), -1), ((-63, 152), (-63, -34), -1), ((9.6, 152), (59, 152), 1), ((-63, 152), (-9.6, 152), 1)]      # the last: which side of the run is the country, where the merlons stand
    bl, bh = 1.5, 0.64
    proto = geo(tkit.bev(block(-0.5, 0.5, 0, 1, -0.5, 0.5, bevel=0), 0.02))
    mer = geo(tkit.bev(block(-0.5, 0.5, 0, 1.0, -0.3, 0.3, bevel=0), 0.04))
    cap = geo(prism([(-0.36, 0), (0.36, 0), (0.3, 0.12), (0, 0.22), (-0.3, 0.12)], -0.55, 0.55, 'x', 0))
    mats, mm, caps, arcs, feet = [], [], [], [], ([], [])
    for (ax, az), (bx, bz), out in runs:
        L = math.hypot(bx - ax, bz - az)
        yaw = math.degrees(math.atan2(bx - ax, bz - az)) - 90
        G = place(ax, 0, az, yaw + 180)                                # u along the run
        ux, uz = (bx - ax) / L, (bz - az) / L
        if web():
            m.add('stone-tufa', geo(block(0, L, -0.3, H, -TH / 2, TH / 2, bevel=0)).xf(place(ax, 0, az, math.degrees(math.atan2(ux, uz)) - 90)))
        rows = int(H / bh)
        Gm = place(ax, 0, az, math.degrees(math.atan2(ux, uz)) - 90)
        for j in range(rows):
            u = -(bl / 2 if j % 2 else 0)
            while u < L:
                w = bl * (0.8 + 0.4 * r.random())
                a, b = max(0, u), min(L, u + w)
                if b - a > 0.1 and not web():
                    mats.append(Gm @ place((a + b) / 2, j * bh - 0.3 * (j == 0), 0, 0, (b - a - 0.012, bh - 0.012 + 0.3 * (j == 0), TH + 0.06 * (r.random() - 0.5))))
                u += w
        n = int(L / 2.2)
        for i in range(n):
            u = (i + 0.5) * L / n
            lost = tkit.h(('merlon', round(ax), round(az), i), 11)         # one in eleven has lost its cap and more or less of itself
            mm.append(Gm @ place(u, H + 0.1, out * (TH / 2 - 0.3), 0, (1.2, 0.62 + 0.02 * (i % 9) if lost == 4 else 1, 1)))
            if lost != 4:
                caps.append(Gm @ place(u, H + 1.1, out * (TH / 2 - 0.3), 0, (1.1, 1, 1)))
        m.add('stone-ashlar', geo(block(0, L, rows * bh - 0.02, H + 0.12, -TH / 2 - 0.08, TH / 2 + 0.08, bevel=0.03)).xf(Gm))
        m.add('stone-tufa', geo(block(0, L, H + 0.1, H + 0.5, *sorted((out * (TH / 2 - 0.6), out * TH / 2)), bevel=0.02)).xf(Gm))
        # the town's side: a row of relieving arches turned in long bricks, and a string course under the walk
        bays = int(L / 6.2)
        inner = Gm @ place(0, 0, 0, 0 if out < 0 else 180)
        face = lambda u: inner @ shift(u if out < 0 else -u, 0, TH / 2)
        arcs += [face((i + 0.5) * L / bays) for i in range(bays)]
        for i in range(bays):
            feet[tkit.h(('foot', round(ax), i), 2)].append((L / bays, face((i + 0.5) * L / bays)))
        m.add('stone-paving', geo(block(0, L, H, H + 0.126, *sorted((-out * (TH / 2 + 0.02), out * (TH / 2 - 0.6))), bevel=0)).xf(Gm))      # the walk, flagged
        m.add('stone-ashlar', geo(block(0, L, 5.52, 5.70, *sorted((-out * TH / 2, -out * (TH / 2 + 0.09))), bevel=0.02)).xf(Gm))
    if mats:
        m.add('stone-tufa', scatter(proto, mats))
    if arcs:
        m.add('stone-brick', scatter(arch_bricks(4.5, 2.35), arcs))
        for k, some in enumerate(feet):
            m.add('stone-tufa', scatter(footing(6.2, k), [M @ np.diag([long / 6.2, 1.0, 1.0, 1.0]) for long, M in some]))
    m.add('stone-tufa', scatter(mer, mm))
    m.add('stone-travertine', scatter(cap, caps))
    return m


def wall_stair(steps=26, tread=0.32, width=1.6, high=6.52, landing=2.0):
    """A stair up to the wall's walk, in its own frame: its foot at x = 0, climbing along +x, standing against the wall."""
    m = tkit.Model('wall-stair')
    rise = high / steps
    for k in range(steps):
        x0, x1 = tread * k, tread * (k + 1) + (landing if k == steps - 1 else 0.0)
        m.add('stone-tufa', geo(block(x0, x1, -0.3, rise * k, -width / 2, width / 2, bevel=0)))
        m.add('stone-travertine', geo(block(x0, x1, rise * k, rise * (k + 1), -width / 2 - 0.012, width / 2, bevel=0.02)))      # each step one block, its nose worn round
    return m


def arch_walls(length=186.0, span=6.2, height=1.05):
    """What stops a visitor under the aqueduct's arches, in the aqueduct's frame: a low wall in each, to look over."""
    m = tkit.Model('arch-walls')
    n = int(length / span)
    span = length / n
    spots = [shift(-length / 2 + span * (i + 0.5), 0, 0) for i in range(n)]
    half = (span - 1.8) / 2 + 0.05
    m.add('stone-tufa', scatter(geo(block(-half, half, -0.3, height, -0.24, 0.24, bevel=0)), spots))
    m.add('stone-travertine', scatter(geo(block(-half, half, height, height + 0.13, -0.33, 0.33, bevel=0.02)), spots))
    return m


# The way into each of its towers from the passage, in the gate's own frame: the middle of it along z, how wide, its foot and its head, how thick the wall is there.
# interiors/rooms.py has the same door for the rooms behind it, and interiors/hollow.py hangs its leaves.
GUARD = {'mid': -0.93, 'w': 1.4, 'foot': 0.14, 'head': 2.44, 'deep': 0.5}


def doorway(bm, s):
    """A tower's mass with the way in cut through the passage's side of it, and the sides of the cut. s: which tower, 1 the east."""
    x, z0, z1, top = s * 2.6, GUARD['mid'] - GUARD['w'] / 2, GUARD['mid'] + GUARD['w'] / 2, GUARD['head']
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for co, no in (((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)), ((0, top, 0), (0, 1, 0))):
        side = [f for f in bm.faces if all(abs(v.co.x - x) < 1e-4 for v in f.verts)]
        some = dict.fromkeys([v for f in side for v in f.verts] + [e for f in side for e in f.edges])      # each once and in order: a set's order is another each build
        bmesh.ops.bisect_plane(bm, geom=side + list(some), plane_co=co, plane_no=no)
    inside = [f for f in bm.faces if all(abs(v.co.x - x) < 1e-4 for v in f.verts) and z0 < f.calc_center_median().z < z1 and f.calc_center_median().y < top]
    bmesh.ops.delete(bm, geom=inside, context='FACES')
    far = x + s * GUARD['deep']
    for ring, way in ((((x, -0.3, z0), (far, -0.3, z0), (far, top, z0), (x, top, z0)), (0, 0, 1)), (((x, -0.3, z1), (far, -0.3, z1), (far, top, z1), (x, top, z1)), (0, 0, -1)), (((x, top, z0), (far, top, z0), (far, top, z1), (x, top, z1)), (0, -1, 0))):
        f = bm.faces.new([bm.verts.new(p) for p in ring])
        f.normal_update()
        if f.normal.dot(way) < 0:
            f.normal_flip()
    for f in bm.faces:
        f.material_index = tkit.OPEN
    return bm


def guard_door(m, s):
    """The stone round it, and a step before it."""
    half, foot, head = GUARD['w'] / 2, GUARD['foot'], GUARD['head']
    F = place(s * 2.6, 0, GUARD['mid'], -90 * s)
    near, far = (-half - 0.15, half + 0.17)[::s]                     # the arch's own jamb stands close on one side
    a, b = min(s * near, s * far), max(s * near, s * far)
    out = [block(a, -half, 0.86, head, -0.02, 0.055, bevel=0.014), block(half, b, 0.86, head, -0.02, 0.055, bevel=0.014),
           block(a, b, head, head + 0.27, -0.02, 0.075, bevel=0.016), block(a, b + 0.0, head + 0.27, head + 0.35, -0.02, 0.135, bevel=0.016),
           block(a + 0.04, b - 0.04, -0.05, foot + 0.003, 0.0, 0.42, bevel=0.018)]
    m.add('stone-travertine', geo(join(*out)).xf(F))


def gate():
    """The south gate, in its own frame (the passage along z, the town to the north at -z): two
    towers, an arch with a portcullis down, crenellations, banner poles. The banners are red by
    day and violet after hours; braziers burn on the towers at night."""
    m = tkit.Model('gate')
    wall = 'stone-ashlar' if parts.SKIN else 'stone-tufa'             # pale limestone, as board 17 has it
    TW, TD, TH_ = 7.2, 8.0, 12.0
    pw = 5.2
    for s in (-1, 1):
        cx = s * (pw / 2 + TW / 2)
        m.add(wall, doorway(block(cx - TW / 2, cx + TW / 2, -0.3, TH_, -TD / 2, TD / 2, bevel=0.03), s))
        guard_door(m, s)
        parts.plinth(m, cx - TW / 2, cx + TW / 2, -TD / 2, TD / 2, 0.9)
        for yy in (4.6, 8.6):
            parts.string_course(m, cx - TW / 2, cx + TW / 2, -TD / 2, TD / 2, yy, size=1.3)
        prof = [(0, TH_ - 0.5), (0.2, TH_ - 0.5), (0.34, TH_ - 0.3), (0.34, TH_ + 0.2), (0, TH_ + 0.2)]
        m.add('stone-travertine', tkit.ring_moulding(prof, cx - TW / 2, cx + TW / 2, -TD / 2, TD / 2))
        mer = []
        for yaw, half, dist in ((0, TW / 2, TD / 2), (180, TW / 2, TD / 2), (90, TD / 2, TW / 2), (270, TD / 2, TW / 2)):
            n = 4
            for i in range(n):
                u = -half + 0.2 + (2 * half - 0.4) * (i + 0.5) / n
                b = block(u - 0.55, u + 0.55, TH_ + 0.2, TH_ + 1.35, dist - 0.3, dist + 0.3, bevel=0.03)
                b = join(b, prism([(u - 0.6, TH_ + 1.35), (u + 0.6, TH_ + 1.35), (u, TH_ + 1.62)], dist - 0.34, dist + 0.34, 'z', 0.01))
                turn(b, 'y', yaw)
                move(b, cx, 0, 0)
                mer.append(b)
        m.add(wall, mer)
        # arrow loops
        for yy in (5.6, 9.4):
            for zf, yaw in ((-TD / 2, 180), (TD / 2, 0)):
                G = place(cx, 0, 0, yaw) @ shift(0, 0, TD / 2)
                m.add('stone-dark', geo(block(-0.1, 0.1, yy, yy + 1.3, -0.2, 0.012, bevel=0)).xf(G))
                m.add('stone-travertine', geo(join(block(-0.28, -0.1, yy - 0.1, yy + 1.4, -0.03, 0.06, bevel=0.015), block(0.1, 0.28, yy - 0.1, yy + 1.4, -0.03, 0.06, bevel=0.015))).xf(G))
        # banner: pole, cloth with a swallow-tail
        G = place(cx, 0, 0, 180) @ shift(0, 0, TD / 2)
        m.add('stone-timber', geo(tube([(-1.1, 10.3, 0.25), (1.1, 10.3, 0.25)], 0.05, 6)).xf(G))
        for layer, mat in (('day', 'stone-cloth-red'), ('night', 'stone-cloth-violet')):
            cloth = prism([(-0.9, 10.25), (0.9, 10.25), (0.9, 5.9), (0, 5.2), (-0.9, 5.9)], 0.2, 0.235, 'z')
            # its gold: a band under the pole, a border down each side and round the tails, and the town's sign in the middle, a wreath by day, a moon after hours
            wide = lambda p, q, w: [(p[0], p[1]), (q[0], q[1]), (q[0] - math.copysign(w, q[0]) if q[0] else 0.0, q[1] + w * 1.05), (p[0] - math.copysign(w, p[0]), p[1] + (w * 0.4 if p[1] < 6 else 0.0))]
            gold = [block(-0.9, 0.9, 9.62, 9.80, 0.236, 0.246, bevel=0), *[block(min(s_ * 0.80, s_ * 0.88), max(s_ * 0.80, s_ * 0.88), 5.95, 9.62, 0.236, 0.246, bevel=0) for s_ in (-1, 1)], *[prism(wide((s_ * 0.9, 5.98), (0.0, 5.28), 0.09), 0.236, 0.246, 'z') for s_ in (-1, 1)]]
            if layer == 'day':
                gold += [prism([(0.40 * math.sin(a) + 0.15 * math.sin(a + t), 7.9 + 0.40 * math.cos(a) + 0.15 * math.cos(a + t)) for t in np.linspace(0, TAU, 5)[:-1]], 0.246, 0.247, 'z') for a in np.linspace(0.38, TAU - 0.38, 12)]
            else:
                gold += [prism([(0.46 * math.sin(a), 7.9 + 0.46 * math.cos(a)) for a in np.linspace(0.5, TAU - 0.5, 19)] + [(0.10 + 0.36 * math.sin(a), 7.98 + 0.36 * math.cos(a)) for a in np.linspace(TAU - 0.55, 0.55, 15)], 0.236, 0.247, 'z')]
            trim = join(*gold)
            if not web():
                for sheet, size in ((cloth, 0.6), (trim, 1.1)):
                    tkit.dice(sheet, size)
                    for v in sheet.verts:
                        v.co.z += 0.06 * math.sin(v.co.x * 3.0 + v.co.y * 0.8) + (0.014 if sheet is trim else 0.0)
            m.add(mat, geo(cloth).xf(G), layer)
            m.add('stone-gold', geo(trim).xf(G), layer)
        # brazier on the tower
        br = join(lathe([(0, 0), (0.3, 0), (0.12, 0.2), (0.1, 0.8), (0.5, 1.0), (0.56, 1.25), (0.46, 1.25), (0.4, 1.05), (0, 1.05)], 10))
        m.add('stone-iron', move(br, cx, TH_ + 0.2, 0), 'night')
        m.add('lit-fire', move(tkit.cone(0.38, 0.75, (0, 0, 0), 7), cx, TH_ + 1.3, 0), 'night')
        m.light((cx, TH_ + 2.0, 0), 'lit-fire', 900.0, 0.4, 'night')
    # the curtain over the passage
    o = {'u': 0.0, 'w': pw - 0.6, 'y0': 0.0, 'y1': 3.6, 'arch': True}
    for zf, yaw in ((TD / 2 - 1.0, 0), (TD / 2 - 1.0, 180)):
        G = place(0, 0, 0, yaw) @ shift(0, 0, zf)
        m.add(wall, geo(parts.wall(pw, 0, 9.4, 1.2, [{**o, 'w': o['w'] + 0.008}], u0=-pw / 2)).xf(G))      # 4 mm behind its dressing: in one plane the two flickered
        parts.arch_dress(m, G, o, depth=1.2, thick=0.55)
        m.add('stone-travertine', geo(block(-pw / 2, pw / 2, 9.4, 9.7, -1.3, 0.15, bevel=0.03)).xf(G))
    m.add(wall, block(-pw / 2, pw / 2, 6.6, 9.4, -TD / 2 + 2.0, TD / 2 - 2.0, bevel=0))
    m.add(wall, join(*[block(-pw / 2 + 0.3 + i * 1.3, -pw / 2 + 1.1 + i * 1.3, 9.7, 10.7, zf - 0.3, zf + 0.3, bevel=0.03) for i in range(4) for zf in (-TD / 2 + 1.3, TD / 2 - 1.3)]))
    # over the arch, to the town: a carved panel, a wreath between two shields; and a cresset on each side, lit after hours
    G = place(0, 0, 0, 180) @ shift(0, 0, TD / 2 - 1.0)
    m.add('stone-marble', geo(join(block(-1.75, 1.75, 6.95, 7.06, -0.02, 0.16, bevel=0.012), block(-1.75, 1.75, 8.44, 8.58, -0.02, 0.20, bevel=0.012), *[block(s * 1.66 - 0.08, s * 1.66 + 0.08, 7.06, 8.44, -0.02, 0.13, bevel=0.012) for s in (-1, 1)])).xf(G))
    m.add('stone-travertine', geo(block(-1.6, 1.6, 7.06, 8.44, -0.02, 0.03, bevel=0)).xf(G))
    leaves = [sculpt.ell((0.42 * math.sin(a) * (1.0 + 0.10 * (k % 2)), 7.75 + 0.42 * math.cos(a) * (1.0 + 0.10 * (k % 2)), 0.075), (0.050, 0.105, 0.040), (0, 0, -math.degrees(a) - 62)) for k, a in enumerate(np.linspace(0.30, TAU - 0.30, 26))]
    for s in (-1, 1):                                                   # round shields, a rim and a boss each, tipped a little
        disc = lathe([(0, 0.17), (0.05, 0.165), (0.085, 0.13), (0.10, 0.095), (0.34, 0.055), (0.36, 0.075), (0.42, 0.070), (0.43, 0.0)], 20)
        m.add('stone-marble', geo(turn(disc, 'x', 90)).xf(G @ shift(s * 1.04, 7.75, 0.03) @ np.diag([0.88, 1.18, 1.0, 1.0])))
    ribbon = sculpt.path(sculpt.curve([(-0.32, 7.12, 0.05), (-0.14, 7.27, 0.09), (0, 7.31, 0.11), (0.14, 7.27, 0.09), (0.32, 7.12, 0.05)], 5), 0.034)
    m.add('stone-marble', sculpt.mould(sculpt.within(sculpt.blend(0.012, *leaves, ribbon), sculpt.slab((-2, 6, 0.02), (2, 9, 1))), 0.021, 1500).xf(G))
    for s in (-1, 1):
        K = place(s * (pw / 2 + 0.55), 3.15, -TD / 2, 180)
        m.add('stone-iron', geo(join(block(-0.05, 0.05, -0.55, 0.05, 0, 0.03, bevel=0.006), tube([(0, -0.45, 0.02), (0, -0.30, 0.24), (0, 0.0, 0.34)], 0.022, 6), lathe([(0, -0.02), (0.05, -0.02), (0.15, 0.14), (0.17, 0.24), (0.145, 0.24), (0.04, 0.04), (0, 0.04)], 12))).xf(K @ shift(0, 0, 0)))
        m.add('lit-blaze', props.flames(0.10, 0.34, 6, ('gate', s)).xf(K @ shift(0, 0.14, 0.34)), 'night')
        m.light((K @ np.array([0, 0.65, 0.95, 1.0]))[:3], 'lit-window', 90.0, 0.2, 'night')      # as a lamp's light: a fire's halo hid the flame
    for s in (-1, 1):                                                   # by day the sunlit street throws some light back on it, after hours the torches do, up the towers
        m.light((s * 4.4, 3.4, -TD / 2 - 3.2), 'lit-window', 90.0, 0.1, 'day')
        m.light((s * 2.9, 6.3, -TD / 2 - 2.0), 'lit-window', 90.0, 0.1, 'night')
    # the portcullis: down
    bars = [tube([(x, 0, 0.3), (x, 6.0, 0.3)], 0.05, 4) for x in [-pw / 2 + 0.5 + 0.47 * i for i in range(10)]]
    bars += [block(-pw / 2 + 0.3, pw / 2 - 0.3, yy, yy + 0.1, 0.27, 0.33, bevel=0) for yy in [0.6 + 0.62 * i for i in range(8)]]
    bars += [tkit.cone(0.07, -0.22, (x, 0.02, 0.3), 4) for x in [-pw / 2 + 0.5 + 0.47 * i for i in range(10)]]
    m.add('stone-iron', bars)
    m.anchor('guard-l', -pw / 2 - 0.8, 0, -TD / 2 - 0.9, 180)
    m.anchor('guard-r', pw / 2 + 0.8, 0, -TD / 2 - 0.9, 180)
    return m


def faces_of(bm, want):
    """A shape's faces whose normals want() passes, turned outward first: the rest are inside something."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not want(f.normal)], context='FACES')
    for f in bm.faces:
        f.material_index = tkit.OPEN
    return geo(bm)


def aqueduct(length=186.0, span=6.2, height=11.0):
    """The aqueduct, in its own frame: it runs along x, the channel on top. One bay laid over and over: a pier on a
    stone foot, a moulded impost, an arch of wedge stones through the whole thickness, a string under the channel, and
    the channel's walls with their capping slabs. Water in the channel. The site asks for it at the web's level
    (export_site.py); laid by the bay, this is as light as that was."""
    m = tkit.Model('aqueduct')
    n = int(length / span)
    span = length / n
    thick = 2.2
    r = (span - 1.8) / 2
    spring = height - 2.2 - r
    ends = [-length / 2 + span * i for i in range(n + 1)]
    mids = [-length / 2 + span * (i + 0.5) for i in range(n)]
    # the wall over an arch, its hole wider than the arch: the wedge stones line it
    ring = r + 0.30
    seg = 7                                                           # behind the wedge stones, all but its corners
    head = [(-span / 2, height - 1.2), (-span / 2, spring), (-ring, spring)] + [(-ring * math.cos(math.pi * i / seg), spring + ring * math.sin(math.pi * i / seg)) for i in range(1, seg)] + [(ring, spring), (span / 2, spring), (span / 2, height - 1.2)]
    # Not laid: a piece that is laid has one shade, and these are half in the arch's own. Only the faces that show.
    m.add('stone-tufa', merge([faces_of(prism(head, -thick / 2, thick / 2, 'z'), lambda v: abs(v.z) > 0.9).at(x) for x in mids]))
    m.add('stone-tufa', merge([faces_of(tkit.dice(block(-0.9, 0.9, 0.6, spring - 0.2, -thick / 2, thick / 2, bevel=0.0), 2.4), lambda v: abs(v.y) < 0.9).at(x) for x in ends]))
    # One ring of cut stone round each arch, standing a hand's breadth out of the wall on either side: where its fifteen stones meet is the shader's
    # (finish.js, 'ashlar'), at places that shift from arch to arch.
    curve = lambda q: [(-q * math.cos(math.pi * i / 20), q * math.sin(math.pi * i / 20)) for i in range(21)]      # noqa: E731
    m.add('stone-tufa', scatter(geo(prism(curve(r) + curve(r + 0.60)[::-1], -thick / 2 - 0.07, thick / 2 + 0.07, 'z')), [shift(x, spring, 0) for x in mids]))
    # the pier's foot, its impost, and the strip up its face
    foot_ = join(block(-1.12, 1.12, -0.3, 0.34, -thick / 2 - 0.22, thick / 2 + 0.22, bevel=0.04), block(-1.0, 1.0, 0.34, 0.62, -thick / 2 - 0.12, thick / 2 + 0.12, bevel=0.05))
    m.add('stone-travertine', scatter(geo(foot_), [shift(x, 0, 0) for x in ends]))
    imp = tkit.ring_moulding([(-0.3, spring - 0.34), (0.02, spring - 0.34), (0.05, spring - 0.28), (0.10, spring - 0.22), (0.17, spring - 0.18), (0.17, spring - 0.06), (0.13, spring), (-0.3, spring)], -0.9, 0.9, -thick / 2, thick / 2)
    m.add('stone-ashlar', scatter(geo(imp), [shift(x, 0, 0) for x in ends]))
    strip = join(block(-0.36, 0.36, 0.62, height - 1.42, -thick / 2 - 0.13, thick / 2 + 0.13, bevel=0.0), block(-0.44, 0.44, height - 1.62, height - 1.36, -thick / 2 - 0.19, thick / 2 + 0.19, bevel=0.02))
    m.add('stone-tufa', scatter(geo(strip), [shift(x, 0, 0) for x in ends]))
    prof = [(0, height - 1.36), (0.14, height - 1.36), (0.17, height - 1.27), (0.30, height - 1.16), (0.30, height - 1.0), (0.24, height - 0.95), (0, height - 0.95)]
    m.add('stone-ashlar', tkit.ring_moulding(prof, -length / 2, length / 2, -thick / 2, thick / 2))
    for s in (-1, 1):
        m.add('stone-tufa', block(-length / 2, length / 2, height - 1.2, height - 0.12, s * thick / 2 - (0.45 if s > 0 else 0), s * thick / 2 + (0.45 if s < 0 else 0), bevel=0))
    slab_ = geo(block(-0.60, 0.60, height - 0.12, height + 0.04, -0.34, 0.34, bevel=0.0))
    rr = tkit.rng('capping')
    laid = []
    for i in range(int(length / 1.24)):
        for s in (-1, 1):
            x, y = -length / 2 + 1.24 * (i + 0.5), 0.035 * rr.random()
            if 6.0 < abs(x) < 27.0:                                       # src/world/village/dragon.js sleeps on these: as they were
                laid.append(shift(x, y, s * (thick / 2 - 0.22)))
            elif (luck := tkit.h(('cap', i, s), 23)):                     # elsewhere one in twenty-three is gone, and the rest have settled each its own way
                laid.append(shift(x, y - 0.012 * (luck % 4), s * (thick / 2 - 0.22 + 0.012 * (luck % 6 - 2.5))) @ tkit.rot('z', 0.5 * (luck % 7 - 3)) @ tkit.rot('y', 0.8 * (luck % 5 - 2)))
    m.add('stone-travertine', scatter(slab_, laid))
    m.add('stone-tufa', block(-length / 2, length / 2, height - 1.2, height - 0.75, -thick / 2 + 0.4, thick / 2 - 0.4, bevel=0))
    m.add('lit-water', block(-length / 2, length / 2, height - 0.75, height - 0.3, -thick / 2 + 0.45, thick / 2 - 0.45, bevel=0))
    for i in range(0, n, 5):
        m.anchor('roost%d' % (i // 5), -length / 2 + span * (i + 0.5), height, 0, 90)
    return m


def hills():
    """Beyond the wall: level ground for a stone's throw, then low hills, and the road going on."""
    m = tkit.Model('hills')
    r = tkit.rng('hills')
    size, n = 1400.0, 70 if not web() else 20
    bumps = [(r.uniform(-650, 650), r.uniform(-590, 710), r.uniform(50, 120), r.uniform(8, 30)) for _ in range(46)]
    bm = bmesh.new()
    grid = []
    for i in range(n + 1):
        row = []
        for k in range(n + 1):
            x = -size / 2 + size * i / n
            z = -size / 2 + 60 + size * k / n
            dx = max(-63 - x, x - 59, 0)
            dz = max(-34 - z, z - 152, 0)
            out = min(1.0, max(0.0, (math.hypot(dx, dz) - 30.0) / 120.0))
            h = max(a * math.exp(-((x - bx) ** 2 + (z - bz) ** 2) / (2 * s * s)) for bx, bz, s, a in bumps)
            row.append(bm.verts.new((x, -0.5 + h * out * out * (3 - 2 * out), z)))
        grid.append(row)
    for i in range(n):
        for k in range(n):
            bm.faces.new((grid[i][k], grid[i][k + 1], grid[i + 1][k + 1], grid[i + 1][k]))
    m.add('stone-hill', bm)
    m.add('stone-earth', [block(-2.4, 2.4, -0.48, -0.42, 153 + 12 * k, 165 + 12 * k, bevel=0) for k in range(4)])
    return m
