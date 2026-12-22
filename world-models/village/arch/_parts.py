# The parts the village's buildings share: columns, a ground floor, the Roman storey, the timbered storey,
# awnings, lanterns, doors. Every function takes the Model and works in its current frame; a building's frame
# has its front toward +z (see _kit.py).
import math

import bpy                                                  # noqa: F401
from _kit import TRIM, VOID, WALL, spans

WOOD, IRON, TIMBER = 'paint-wood', 'paint-iron', 'paint-timber'


def column(m, x, z, h, r, y=0.0, shaft=WALL, n=12, near=True):
    """A 12-sided column h high: a square block, two stepped drums, a shaft that swells and draws in, a neck
    ring, a spreading capital and a square abacus. The block is 2.5 r across. near=False leaves out the finer steps."""
    b = r * 1.25
    k = h / 9.2
    with m.at(x, y, z):
        m.box(TRIM, -b, b, 0, 0.2 * k, -b, b, skip='b', ch=0.0)
        m.lathe(TRIM, [(r * 1.2, 0.2 * k), (r * 1.2, 0.4 * k), (r, 0.5 * k)] if near else [(r * 1.2, 0.2 * k), (r, 0.5 * k)], n, start=15)
        m.lathe(shaft, [(r, 0.5 * k), (r * 0.965, 4.4 * k), (r * 0.865, h - 1.12 * k)] if near else [(r, 0.5 * k), (r * 0.865, h - 0.8 * k)], n, start=15)
        m.lathe(TRIM, ([(r * 0.865, h - 1.12 * k), (r * 0.98, h - 1.08 * k), (r * 0.98, h - 0.95 * k), (r * 0.9, h - 0.72 * k)] if near else [(r * 0.865, h - 0.8 * k)]) + [(r * 1.22, h - 0.3 * k)], n, start=15)
        c = r * 1.3
        m.box(TRIM, -c, c, h - 0.3 * k, h, -c, c, skip='t')


def lantern(m, x, y, z, arm=1.0):
    """An iron lantern on an arm from the wall behind it (its own frame's z = z - arm): the glass is the light's node."""
    with m.at(x, y, z):
        m.bar(IRON, (0, 0.34, -arm), (0, 0.34, 0.06), 0.045, caps='b')
        m.box(IRON, -0.05, 0.05, 0.1, 0.46, -arm, -arm + 0.03, skip='ktb')
        m.box(IRON, -0.012, 0.012, 0.17, 0.33, -0.012, 0.012, skip='tbk')
        m.lathe(IRON, [(0.0, -0.005), (0.2, 0.0), (0.2, 0.03), (0.0, 0.2)], 4, start=45)
        m.box(IRON, -0.125, 0.125, -0.38, -0.34, -0.125, 0.125)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.box(IRON, sx * 0.11 - 0.012, sx * 0.11 + 0.012, -0.34, 0.0, sz * 0.11 - 0.012, sz * 0.11 + 0.012, skip='tb' + ('l' if sx > 0 else 'r') + 'k')
        with m.light('lantern'):
            m.box('glow-lantern', -0.095, 0.095, -0.33, -0.01, -0.095, 0.095, skip='tb')


def ground_floor(m, w, d, h, front=(), left=(), right=(), wall=WALL, quoins=False):
    """The masonry both registers stand on: a stepped plinth, the painted band, the wall with its openings, and
    the string course at its head. The back is a plain wall."""
    def profile(top):
        return [(-0.12, 0.13, TRIM), (0.3, 0.13, TRIM), (0.38, 0.035, 'paint-dado'), (1.33, 0.035, 'paint-dado'), (1.35, 0.0, wall),
                (2.5, 0.0, wall), (top - 0.3, 0.0, wall), (top, 0.0, wall)]
    p = profile(h)
    with m.at(0, 0, d / 2):
        m.wall(-w / 2, w / 2, p, front)
        for o in front:
            r = o['w'] / 2
            if o.get('rise'):
                m.archivolt(TRIM, o['x'], o['y1'] - o['rise'], r, o['rise'], 0.26, n=o.get('n', 10), key=o['w'] < 4)
            elif o['y0'] > 0.5:
                m.frame(TRIM, o['x'], o['w'], o['y0'], o['y1'])
            else:
                m.box(TRIM, o['x'] - r - 0.16, o['x'] - r, 0.0, o['y1'], 0, 0.15, skip='kb')
                m.box(TRIM, o['x'] + r, o['x'] + r + 0.16, 0.0, o['y1'], 0, 0.15, skip='kb')
                m.box(TRIM, o['x'] - r - 0.24, o['x'] + r + 0.24, o['y1'], o['y1'] + 0.24, 0, 0.19, skip='k')
    for yaw, x, holes in ((90, w / 2, right), (-90, -w / 2, left)):
        with m.at(x, 0, 0, yaw):
            m.wall(-d / 2, d / 2, p, holes, step=5.6)
            for o in holes:
                m.frame(TRIM, o['x'], o['w'], o['y0'], o['y1'])
    with m.at(0, 0, -d / 2, 180):
        m.wall(-w / 2, w / 2, [(-0.12, 0.0, wall), (h, 0.0, wall)], step=99)
    m.around(TRIM, -w / 2, w / 2, -d / 2, d / 2, [(0, h - 0.3), (0.05, h - 0.27), (0.05, h - 0.16), (0.13, h - 0.1), (0.13, h + 0.02), (0.0, h + 0.05)], sides='frl', step=6)
    if quoins:
        for sx in (-1, 1):
            for i in range(5):
                y0 = 1.4 + 0.44 * i
                a, b = (0.72, 0.42) if i % 2 else (0.42, 0.72)
                x1, x0 = sx * (w / 2 + 0.05), sx * (w / 2 - a)
                m.box(TRIM, min(x0, x1), max(x0, x1), y0, y0 + 0.4, d / 2 - b, d / 2 + 0.05, skip='k' + ('l' if sx > 0 else 'r'))


def arch(x, w, y1, rise=None, depth=0.9, **more):
    return dict(x=x, w=w, y0=0.02, y1=y1, rise=w / 2 if rise is None else rise, depth=depth, jamb=WALL, floor='stone-floor', proud=0.06, **more)


def window(x, w=1.2, h=1.3, y=1.55, depth=0.32, **more):
    return dict(x=x, w=w, y0=y, y1=y + h, depth=depth, **more)


def door(x, w, h, depth=0.5, **more):
    return dict(x=x, w=w, y0=0.02, y1=h, depth=depth, jamb=WALL, floor='stone-floor', **more)


def leaf(m, x, y0, y1, w, z, turn=0.0, hinge=-1, mat=WOOD, thick=0.05, battens=2):
    """A plank shutter or door leaf hung at x (hinge -1: it runs to the right of x), swung out by turn degrees."""
    with m.at(x, 0, z, -turn if hinge < 0 else turn):
        a, b = (0, w) if hinge < 0 else (-w, 0)
        m.box(mat, a, b, y0, y1, 0, thick, skip='t' + ('' if turn and battens else 'k') + ('l' if hinge < 0 else 'r'), tone=m.jitter(0.12))
        for i in range(battens):
            y = y0 + (y1 - y0) * (0.16 + 0.68 * i / max(1, battens - 1))
            m.box(mat, a + 0.02, b - 0.02, y - 0.045, y + 0.045, thick, thick + 0.025, skip='klr', tone=0.8)


def awning(m, x, w, y, reach=1.55, drop=0.72, mats=('paint-awningViolet', 'paint-awningCream')):
    """A striped cloth on iron stays from the wall at z = 0: no pole stands on the paving."""
    n = max(5, round(w / 0.56) | 1)
    a = x - w / 2
    slack = [(0.0, y + drop), (reach, y)]
    for i in range(n):
        p, q = a + w * i / n, a + w * (i + 1) / n
        mat = mats[i % 2]
        for (z0, y0), (z1, y1) in zip(slack, slack[1:]):
            m.face(mat, [(p, y0, z0), (q, y0, z0), (q, y1, z1), (p, y1, z1)], (0, 1, 0))
            m.face(mat, [(p, y0 - 0.02, z0), (q, y0 - 0.02, z0), (q, y1 - 0.02, z1), (p, y1 - 0.02, z1)], (0, -1, 0), 0.8)
        tongue = [(p, y), (q, y), (q, y - 0.17), ((p + q) / 2, y - 0.26), (p, y - 0.17)]
        m.face(mat, [(u, v, reach + 0.01) for u, v in tongue], (0, 0, 1), 0.94)
        m.face(mat, [(p, y, reach - 0.01), (q, y, reach - 0.01), (q, y - 0.17, reach - 0.01), (p, y - 0.17, reach - 0.01)], (0, 0, -1), 0.74)
    for sx in (-1, 1):
        e = x + sx * (w / 2 - 0.05)
        m.bar(IRON, (e, y - 0.35, 0.0), (e, y - 0.05, reach - 0.04), 0.03)
    m.bar(IRON, (a + 0.02, y - 0.045, reach - 0.03), (a + w - 0.02, y - 0.045, reach - 0.03), 0.035, caps='ab')


def roman_storey(m, x0, x1, d, y, floors=1, stucco='paint-stucco', rise=1.75, height=3.0, ends='lr', windows=None, ribs=0.6, bare=''):
    """The day's upper storeys over x0..x1: stucco walls with shuttered windows, a stepped cornice, rafter ends
    and a low roof of ribbed tiles. ends: which gable ends stand free; bare: those of them a neighbour mostly hides."""
    w = x1 - x0
    zf = d / 2 - 0.1
    zb = -d / 2 + 0.1
    top = y + height * floors
    count = windows or max(2, round(w / 3.2))
    holes = []
    for f in range(floors):
        for i in range(count):
            holes.append(dict(x=x0 + w * (i + 0.5) / count, w=0.86, y0=y + height * f + 1.0, y1=y + height * f + 2.3, depth=0.24))
    for f in range(floors):
        base = y + height * f
        rows = [(base, 0.0, stucco), (base + 0.55, 0.0, stucco), (base + 1.9, 0.0, stucco), (base + height - 0.45, 0.0, stucco), (base + height, 0.0, stucco)]
        with m.at(0, 0, zf):
            mine = holes[f * count:(f + 1) * count]
            m.wall(x0, x1, rows, mine, step=2.2)
            for i, o in enumerate(mine):
                m.frame(TRIM, o['x'], o['w'], o['y0'], o['y1'], wide=0.09, proud=0.04, sill=0.09, high=True)
                for hinge in (-1, 1):
                    swing = m.rng.choice((14, 24, 40, 24, 70))
                    leaf(m, o['x'] + hinge * (o['w'] / 2 + 0.09), o['y0'], o['y1'], 0.42, 0.05, turn=swing, hinge=-hinge, battens=0)
        for s, x, yaw in (('r', x1, 90), ('l', x0, -90)):
            if s in ends:
                with m.at(x, 0, 0, yaw):
                    side = [dict(x=u, w=0.8, y0=base + 1.1, y1=base + 2.2, depth=0.22) for u in ((d * 0.2 * (1 if s == 'l' else -1),) if s not in bare else ())]
                    m.wall(zb, zf, rows, side)
                    for o in side:
                        m.frame(TRIM, o['x'], o['w'], o['y0'], o['y1'], wide=0.09, proud=0.04, sill=0.09, high=True)
        if f:
            m.around(TRIM, x0, x1, zb, zf, [(0, base - 0.1), (0.07, base - 0.07), (0.07, base + 0.05), (0, base + 0.09)], sides='f' + ends, step=6)
    m.box(stucco, x0, x1, y, top, zb, zf, skip='ftblr')
    m.around(TRIM, x0, x1, zb, zf, [(0, top - 0.32), (0.06, top - 0.28), (0.06, top - 0.14), (0.16, top - 0.06), (0.16, top + 0.12)], sides='f' + ends, step=4)
    over = 0.62
    eave = top + 0.06
    mid = (zf + zb) / 2
    peak = eave + rise
    e0, e1 = x0 - (0.45 if 'l' in ends else 0.0), x1 + (0.45 if 'r' in ends else 0.0)
    path = lambda sign, n: [(mid + sign * (zf + over - mid) * (1 - i / n), eave + rise * i / n) for i in range(n + 1)]
    m.gable_roof(e0, e1, path(1, 5), path(-1, 1), thick=0.1, wall_f=zf, wall_b=zb, ends=ends, spread=0.16, ribs=ribs, step=4)
    pitch = rise / (zf + over - mid)
    for x in spans(x0 + 0.4, x1 - 0.4, 1.7):
        m.box(WOOD, x - 0.05, x + 0.05, eave - 0.24, eave - 0.08, zf, zf + over - 0.1, skip='kt')
    for s, x, way in (('l', x0, -1), ('r', x1, 1)):
        if s in ends:
            low = eave + pitch * over - 0.1
            m.face(stucco, [(x, top, zf), (x, top, zb), (x, low, zb), (x, peak - 0.1, mid), (x, low, zf)], (way, 0, 0))
        else:                                               # a neighbour's gable shows over a lower roof
            low = eave + pitch * over - 0.1
            m.face(stucco, [(x, top - 0.6, zf), (x, top - 0.6, zb), (x, low, zb), (x, peak, mid), (x, low, zf)], (way, 0, 0))


def lit_window(m, x, y0, w, h, lit=True, proud=0.07, cross=True):
    """A timber casement standing on a panel at z = 0: frame, mullions and a sill, the pane behind them."""
    a, b, y1, t = x - w / 2, x + w / 2, y0 + h, 0.075
    m.face('glow-window' if lit else VOID, [(a, y0, 0.015), (b, y0, 0.015), (b, y1, 0.015), (a, y1, 0.015)], (0, 0, 1))
    m.box(TIMBER, a - t, a, y0, y1, 0, proud, skip='ktb')
    m.box(TIMBER, b, b + t, y0, y1, 0, proud, skip='ktb')
    m.box(TIMBER, a - t, b + t, y1, y1 + t, 0, proud, skip='kt')
    m.box(TIMBER, a - t - 0.05, b + t + 0.05, y0 - 0.09, y0, 0, proud + 0.07, skip='kt')
    if cross:
        m.box(TIMBER, x - 0.028, x + 0.028, y0, y1, 0.015, 0.03, skip='ktblr')
        m.box(TIMBER, a, b, y0 + h * 0.6 - 0.022, y0 + h * 0.6 + 0.022, 0.015, 0.032, skip='kltbr')


def brace(m, x0, y0, x1, y1, w=0.17, proud=0.055):
    """A slanting timber on the panel at z = 0."""
    dx, dy = x1 - x0, y1 - y0
    k = w / 2 / math.hypot(dx, dy)
    m.prism(TIMBER, [(x0 + dy * k, y0 - dx * k), (x1 + dy * k, y1 - dx * k), (x1 - dy * k, y1 + dx * k), (x0 - dy * k, y0 + dx * k)], 'xy', 0, proud, caps='b', skip=(1, 3))


def dormer(m, x, z, y, w=1.7, h=1.5, rise=1.25, run=2.6, plaster='paint-plaster', roof='paint-slate', lit=True):
    """A gabled dormer whose face stands at z, its foot at y; run is how far it goes back into the roof."""
    with m.at(x, y, z):
        s = w / 2
        m.face(plaster, [(-s, 0, 0), (s, 0, 0), (s, h, 0), (0, h + rise, 0), (-s, h, 0)], (0, 0, 1))
        for sx in (-1, 1):
            m.face(plaster, [(sx * s, 0, 0), (sx * s, h, 0), (sx * s, h, -run), (sx * s, 0, -run)], (sx, 0, 0), 0.9)
            a, b = sorted((sx * s, sx * (s - 0.13)))
            m.box(TIMBER, a - (0.02 if sx < 0 else 0), b + (0.02 if sx > 0 else 0), 0, h, -0.05, 0.05, skip='tb')
            e, t = 0.3, 0.13
            pitch = rise / s
            low = (sx * (s + e), h - e * pitch)
            m.prism(roof, [low, (0, h + rise + 0.02), (0, h + rise + 0.02 + t * 1.6), (low[0] + sx * 0.02, low[1] + t)], 'xy', -run, 0.32, caps='b', skip=(1,), tone=m.jitter(0.12))
            m.prism(TIMBER, [low, (0, h + rise + 0.02), (0, h + rise - 0.17), (low[0], low[1] - 0.17)], 'xy', 0.2, 0.29, caps='ab', skip=(1,))
        m.box(TIMBER, -s, s, h - 0.09, h + 0.06, 0, 0.05, skip='klr')
        m.box(TIMBER, -s - 0.05, s + 0.05, -0.12, 0.06, 0, 0.08, skip='k')
        lit_window(m, 0, 0.24, w * 0.5, h * 0.72, lit, proud=0.06)


def chimney(m, x, z, y0, y1, w=0.95, d=0.8, glow=True):
    """A stone stack that steps in, with a corbelled head and two pots; the fire below glows in one of them."""
    mat = 'paint-chimney'
    s, t = w / 2, d / 2
    neck = y1 - 1.5
    m.box(mat, x - s, x + s, y0, neck, z - t, z + t, skip='tb')
    m.lathe(mat, [(0.7072 * w, neck), (0.7072 * w * 0.82, neck + 0.22), (0.7072 * w * 0.82, y1 - 0.34), (0.7072 * w * 1.08, y1 - 0.22), (0.7072 * w * 1.08, y1), (0.0, y1 + 0.02)], 4, x, z, start=45)
    for i, sx in enumerate((-1, 1)):
        px = x + sx * w * 0.21
        m.lathe('paint-clay', [(0.15, y1), (0.125, y1 + 0.42), (0.16, y1 + 0.44), (0.16, y1 + 0.52), (0.08, y1 + 0.52)], 5, px, z)
        if glow and i == 0:
            with m.light('ember'):
                m.lathe('glow-ember', [(0.1, y1 + 0.5), (0.08, y1 + 0.6), (0.0, y1 + 0.7)], 5, px, z)


def timber_storey(m, x0, x1, d, y, jetty=0.8, height=3.1, rise=4.6, plaster='paint-plaster', roof='paint-slate', bays=None, dark=(), ends='lr', gable=None,
                  dormers=(), stack=None, joists=True, bare=''):
    """The night's upper storey over x0..x1: joists carrying an overhanging framed wall, casements, braces, and a
    steep slate roof that kicks out at the eave. ends, bare: as roman_storey. gable: the x of a cross gable toward the front, with its width."""
    w = x1 - x0
    zf, zb = d / 2 + jetty, -d / 2
    out = 0.28
    a, b = x0 - (out if 'l' in ends else 0), x1 + (out if 'r' in ends else 0)
    w2 = b - a
    # The floor: joist ends under a deep bressummer, its soffit dark.
    m.box(TIMBER, a - 0.05, b + 0.05, y + 0.02, y + 0.34, zb, zf + 0.06, skip='kb' + ''.join(s for s in 'lr' if s not in ends), ch=0.03, step=5)
    m.grid(TIMBER, (0, y + 0.02, 0), (1, 0, 0), (0, 0, 1), spans(a - 0.05, b + 0.05, 5), [d / 2, zf + 0.06], (0, -1, 0))
    if joists:
        for x in spans(x0 + 0.35, x1 - 0.35, 1.45):
            m.box(TIMBER, x - 0.075, x + 0.075, y - 0.17, y + 0.02, d / 2, zf - 0.06, skip='kt', ch=0)
    foot = y + 0.34
    head = foot + height
    count = bays or max(3, round(w2 / 2.35))
    rows = [(foot, 0.0, plaster), (foot + 0.5, 0.0, plaster), (head - 0.7, 0.0, plaster), (head, 0.0, plaster)]
    with m.at(0, 0, zf):
        m.wall(a, b, rows, corners=(False, False), step=w2 / count)
        for i in range(count + 1):
            u = a + w2 * i / count
            u = min(max(u, a + 0.11), b - 0.11)
            m.box(TIMBER, u - 0.11, u + 0.11, foot, head, 0, 0.07, skip='ktb', tone=m.jitter(0.15))
        m.box(TIMBER, a, b, foot + 0.86, foot + 1.0, 0, 0.045, skip='klr')
        m.box(TIMBER, a, b, head - 0.2, head, 0, 0.09, skip='klr')
        for i in range(count):
            u = a + w2 * (i + 0.5) / count
            half = w2 / count / 2 - 0.16
            if i in (0, count - 1) and count > 3:
                way = 1 if i == 0 else -1
                brace(m, u - way * half, foot + 1.0, u + way * half, head - 0.2)
                brace(m, u + way * half, foot, u - way * half, foot + 0.86, w=0.14)
                continue
            lit_window(m, u, foot + 1.12, min(1.12, half * 1.25), 1.3, i not in dark)
            if i % 2:
                brace(m, u - half, foot, u, foot + 0.86, w=0.13)
                brace(m, u + half, foot, u, foot + 0.86, w=0.13)
            else:
                m.box(TIMBER, u - 0.07, u + 0.07, foot, foot + 0.86, 0, 0.05, skip='ktb')
    mid = (zf + zb) / 2 - 0.15
    eave_z, eave_y = zf + 0.62, head - 0.3
    kick_z, kick_y = zf - 0.55, head + 0.42
    peak = head + rise
    n = 6
    front = [(eave_z, eave_y), ((eave_z + kick_z) / 2, (eave_y + kick_y) / 2 - 0.03), (kick_z, kick_y)] + [(kick_z + (mid - kick_z) * i / n, kick_y + (peak - kick_y) * i / n) for i in range(1, n + 1)]
    back = [(zb - 0.4, head - 0.3), (mid, peak)]
    e0, e1 = a - (0.42 if 'l' in ends else 0.0), b + (0.42 if 'r' in ends else 0.0)
    m.gable_roof(e0, e1, front, back, thick=0.13, mat=roof, edge=TIMBER, soffit=TIMBER, wall_f=zf, wall_b=zb, ribs=None, ends=ends, lip=0.06, step=6, spread=0.26, ridge=0.13)
    slate_y = lambda z: kick_y + (peak - kick_y) * (kick_z - z) / (kick_z - mid)
    for s, x, way, yaw in (('l', a, -1, -90), ('r', b, 1, 90)):
        shape = [(head, zf), (head, zb), (slate_y(zf - 0.55) - 0.2, zb + 0.4), (peak - 0.18, mid), (slate_y(zf - 0.55) - 0.2, zf - 0.5)]
        if s not in ends:
            m.face(plaster, [(x, v, z) for v, z in shape], (way, 0, 0))
            m.face(plaster, [(x, foot, zf), (x, foot, zb), (x, head, zb), (x, head, zf)], (way, 0, 0))
            continue
        with m.at(x, 0, 0, yaw):
            # in this frame x runs along the depth: +x is -way * z
            flip = -way
            lo, hi = sorted((flip * zf, flip * zb))
            m.wall(lo, hi, rows, corners=(False, False))
            m.face(plaster, [(flip * z, v, 0) for v, z in shape], (0, 0, 1))
            m.face(TIMBER, [(lo, y + 0.02, 0.05), (hi, y + 0.02, 0.05), (hi, y + 0.02, -out), (lo, y + 0.02, -out)], (0, -1, 0))
            if s in bare:
                m.box(TIMBER, lo, hi, head - 0.1, head + 0.14, 0, 0.08, skip='klr')
                u = flip * zf - math.copysign(0.1, flip)
                m.box(TIMBER, u - 0.1, u + 0.1, foot, head, 0, 0.06, skip='ktb')
                continue
            cut = spans(lo, hi, 2.4)
            for u in cut:
                u = min(max(u, lo + 0.1), hi - 0.1)
                m.box(TIMBER, u - 0.1, u + 0.1, foot, head, 0, 0.06, skip='ktb')
            for v, t in ((foot + 0.86, 0.14), (head - 0.1, 0.24)):
                m.box(TIMBER, lo, hi, v, v + t, 0, 0.08, skip='klr')
            c = flip * mid
            m.box(TIMBER, c - 0.1, c + 0.1, head + 0.14, peak - 0.3, 0, 0.06, skip='ktb')
            tie = head + rise * 0.42
            half = (kick_z - mid) * (peak - tie) / (peak - kick_y) - 0.1
            m.box(TIMBER, c - half, c + half, tie, tie + 0.18, 0, 0.07, skip='klr')
            for sx in (-1, 1):
                brace(m, c + sx * half * 1.45, head + 0.14, c + sx * 0.1, tie - 0.05, w=0.16)
            brace(m, cut[0] + 0.15, foot + 1.0, cut[1] - 0.15, head - 0.1)
            brace(m, cut[-1] - 0.15, foot + 1.0, cut[-2] + 0.15, head - 0.1)
            lit_window(m, (cut[1] + cut[2]) / 2, foot + 1.12, 0.95, 1.25, True)
            lit_window(m, c + 0.62, tie + 0.42, 0.62, 0.8, True)
    if gable:
        gx, gw = gable
        with m.at(0, 0, zf + 0.12):
            s, gh = gw / 2, gw * 0.62
            t0 = head + 0.14
            m.face(plaster, [(gx - s, t0, 0), (gx + s, t0, 0), (gx, t0 + gh * 1.32, 0)], (0, 0, 1))
            for sx in (-1, 1):
                reach_in = -(zf - mid) * 0.86
                low = (gx + sx * (s + 0.24), t0 - 0.24 * gh * 1.32 / s)
                m.prism(roof, [low, (gx, t0 + gh * 1.32), (gx, t0 + gh * 1.32 + 0.24), (low[0] + sx * 0.02, low[1] + 0.16)], 'xy', reach_in, 0.42, caps='b', skip=(1,), tone=m.jitter(0.1))
                m.prism(TIMBER, [low, (gx, t0 + gh * 1.32), (gx, t0 + gh * 1.32 - 0.26), (low[0], low[1] - 0.24)], 'xy', 0.26, 0.38, caps='ab', skip=(1,))
                brace(m, gx + sx * s * 0.8, t0 + 0.1, gx + sx * s * 0.42, t0 + gh * 0.62, w=0.14)
            m.box(TIMBER, gx - s, gx + s, t0 - 0.1, t0 + 0.16, 0, 0.1, skip='k')
            m.box(TIMBER, gx - 0.08, gx + 0.08, t0 + gh * 0.62, t0 + gh * 1.24, 0, 0.07, skip='ktb')
            m.box(TIMBER, gx - s * 0.52, gx + s * 0.52, t0 + gh * 0.6, t0 + gh * 0.6 + 0.15, 0, 0.08, skip='k')
            lit_window(m, gx, t0 + 0.42, 0.8, gh * 0.6 - 0.56, True) if gh > 2 else None
    for x in dormers:
        z = zf - 0.75
        dormer(m, x, z, slate_y(z) - 0.1, plaster=plaster, roof=roof)
    if stack:
        x, z = stack
        z = mid + z
        chimney(m, x, z, slate_y(max(z, 2 * mid - z)) - 0.8, peak + 1.35)


def knee(m, x, y, z0, z1, w=0.18, drop=0.95):
    """A bracket from the wall at z0 up to the overhang's edge at z1, stepped once like a cut timber."""
    r = z1 - z0
    m.prism(TIMBER, [(z0, y - drop), (z0 + 0.12, y - drop), (z0 + r * 0.42, y - drop * 0.4), (z1, y - 0.16), (z1, y), (z0, y)], 'zy', x - w / 2, x + w / 2, skip=(4, 5))


def jar(m, x, y, z, s=1.0, n=10, handles=True, yaw=0.0):
    """An amphora s metres tall standing at (x, y, z)."""
    C = 'paint-clay'
    with m.at(x, y, z, yaw):
        profile = [(0.09, -0.01), (0.09, 0.05), (0.17, 0.24), (0.225, 0.46), (0.215, 0.6), (0.13, 0.73), (0.075, 0.79), (0.07, 0.92), (0.105, 0.95), (0.105, 1.0), (0.065, 1.0)]
        if n < 9:                                           # one of many: its toe is hidden and its shoulder is plain
            profile = [(0.13, 0.05), (0.225, 0.46), (0.21, 0.61), (0.075, 0.79), (0.07, 0.92), (0.11, 0.96), (0.105, 1.0), (0.065, 1.0)]
        m.lathe(C, [(r * s, h * s) for r, h in profile], n)
        m.lathe('paint-void', [(0.068 * s, 0.985 * s), (0.0, 0.985 * s)], n)
        for sx in (-1, 1) if handles else ():
            path = [(0.07, 0.9), (0.18, 0.91), (0.21, 0.84), (0.17, 0.665)]
            for (a, b), (c, d) in zip(path, path[1:]):
                m.bar(C, (sx * a * s, b * s, 0), (sx * c * s, d * s, 0), 0.035 * s, 0.05 * s, tone=0.95)


def stripes(m, x0, x1, back, front, mats, n, drop=0.2):
    """A striped cloth stretched between two bars, back and front as (z, y), with a cut edge hanging at the front."""
    for i in range(n):
        p, q = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        mat = mats[i % 2]
        m.face(mat, [(p, back[1], back[0]), (q, back[1], back[0]), (q, front[1], front[0]), (p, front[1], front[0])], (0, 1, 0))
        m.face(mat, [(p, back[1] - 0.02, back[0]), (q, back[1] - 0.02, back[0]), (q, front[1] - 0.02, front[0]), (p, front[1] - 0.02, front[0])], (0, -1, 0), 0.8)
        for z, way, tone in ((front[0], 1, 0.94), (back[0], -1, 0.94)):
            y = front[1] if way > 0 else back[1]
            tongue = [(p, y), (q, y), (q, y - drop * 0.7), ((p + q) / 2, y - drop), (p, y - drop * 0.7)]
            m.face(mat, [(u, v, z + way * 0.012) for u, v in tongue], (0, 0, way), tone)
            m.face(mat, [(u, v, z - way * 0.004) for u, v in tongue], (0, 0, -way), tone * 0.8)
