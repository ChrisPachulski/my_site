# What grows: cypress, stone pine, olive, box, vines, flowers and, after hours, lit mushrooms.
# Each tree is built once per seed and stands in its own frame on y = 0.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np
from mathutils import Vector, noise

import tkit
from tkit import TAU, ball, geo, join, lathe, move, tube, web


def rough(bm, amount, scale=1.0, seed=0.0):
    seed = seed if isinstance(seed, (int, float)) else tkit.h(seed)
    """Push every vertex along its normal by a noise of where it is: takes the lathe out of a
    lathed shape and gives foliage its lumps."""
    bm.normal_update()
    for v in bm.verts:
        n = noise.noise(Vector((v.co.x * scale + seed * 13.1, v.co.y * scale + seed * 7.3, v.co.z * scale - seed * 3.7)))
        v.co += v.normal * amount * n
    return bm


def clump(points, sub=2, amount=0.18, scale=1.4, seed=0.0):
    seed = seed if isinstance(seed, (int, float)) else tkit.h(seed)
    """Foliage: balls at (x, y, z, radius, squash) roughened into one canopy."""
    parts = []
    for i, (x, y, z, r, sq) in enumerate(points):
        b = ball(r, (0, 0, 0), 1 if web() else sub, (1, sq, 1))
        rough(b, r * amount * 2, scale / max(0.4, r), seed + i)
        parts.append(move(b, x, y, z))
    return join(*parts)


def spray(leaves=6, width=0.3, lean=0.75, seed=0):
    """A tuft of leaves about its own foot, a metre long toward +y (the site's shader lights a leaf by how far up it
    is): each leaf a flat four-sided splinter, so it shows from both sides and a tree's outline is made of leaves."""
    rr = tkit.rng(('spray', leaves, seed))
    V, L = [], []
    for k in range(leaves):
        a = TAU * (k + 0.6 * rr.random()) / leaves
        t = lean * (0.35 + 0.8 * rr.random()) if k else 0.1
        ln, w = 0.7 + 0.3 * rr.random(), width * (0.8 + 0.5 * rr.random())
        d = Vector((math.sin(a) * math.sin(t), math.cos(t), math.cos(a) * math.sin(t)))
        s = d.cross(Vector((math.cos(a), 0.35, -math.sin(a)))).normalized()
        n = d.cross(s)
        b = len(V)
        V += [d * 0.02, d * ln * 0.5 + s * w + n * w * 0.35, d * ln * 0.5 - s * w + n * w * 0.35, d * ln]
        L += [b, b + 1, b + 2, b, b + 3, b + 1, b, b + 2, b + 3, b + 1, b + 3, b + 2]
    return tkit.Geo(np.array([tuple(v) for v in V], dtype=np.float64), np.array(L, dtype=np.int64), np.full(leaves * 4, 3, dtype=np.int64))


def card(w=0.64, n=2):
    """n upright cards crossed on their middle line, a metre tall: what the shader cuts a sprig, a tongue of fire or a thread of
    water out of. Which way across it is, it reads off the card, so two cross square and one lies along x."""
    V, L = [], []
    for k in range(n):
        dx, dz = (w / 2, 0.0) if k == 0 else (0.0, w / 2)
        V += [(-dx, 0, -dz), (dx, 0, dz), (dx, 1, dz), (-dx, 1, -dz)]
        L += [4 * k + i for i in (0, 1, 2, 0, 2, 3)]
    return tkit.Geo(np.array(V, dtype=np.float64), np.array(L, dtype=np.int64), np.full(2 * n, 3, dtype=np.int64))


def outward(p, n, scale, turn_):
    """The 4x4 that stands a spray at p, its +y along n."""
    n = Vector(n).normalized()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    c, s = math.cos(turn_), math.sin(turn_)
    x, z = (t * c + b * s) * scale, (b * c - t * s) * scale
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, n * scale, z, p
    if np.linalg.det(M[:3, :3]) < 0:
        M[:3, 2] *= -1
    return M


def foliage(crown, count, size=1.0, seed=0, droop=0.0, n=2):
    """Sprays set over a canopy of balls (as clump() takes them): count over them all, by their size, none inside a neighbour."""
    rr, cards = tkit.rng(('foliage', seed)), n
    area = [r * r for *_, r, _ in crown]
    mats, tries = [], 0
    while len(mats) < count and tries < count * 12:
        tries += 1
        x, y, z, r, sq = rr.choices(crown, area)[0]
        u, a = 1.0 - 1.75 * rr.random(), rr.random() * TAU
        c = math.sqrt(max(0.0, 1.0 - u * u))
        n = Vector((c * math.sin(a), u, c * math.cos(a)))
        q_ = 0.56 + 0.42 * rr.random()
        p = Vector((x + n.x * r * q_, y + n.y * r * sq * q_, z + n.z * r * q_))
        if any(((p.x - q[0]) / q[3]) ** 2 + ((p.y - q[1]) / (q[3] * q[4])) ** 2 + ((p.z - q[2]) / q[3]) ** 2 < 0.8 for q in crown):
            continue
        d = Vector((n.x + 0.5 * (rr.random() - 0.5), n.y / sq * 0.6 + 0.25 - droop + 0.5 * (rr.random() - 0.5), n.z + 0.5 * (rr.random() - 0.5)))
        mats.append(outward(p, d, size * (0.7 + 0.7 * rr.random()), rr.random() * TAU))
    return tkit.scatter(card(n=cards), mats)


def trunk_(path, radii, seed, knots=0.03):
    """A trunk: its path run smooth, spreading into the ground, its sides out of round."""
    pts, rad, n = [Vector(p) for p in path], list(radii), len(path) - 1
    fine, rr = [], []
    for k in range(3 * n + 1):
        t = min(k / 3, n - 1e-6)
        i, f = int(t), t - int(t)
        g = f * f * (3 - 2 * f)
        a, b = pts[max(0, i - 1)], pts[min(n, i + 2)]
        fine.append(tuple(pts[i].lerp(pts[i + 1], f) + ((pts[i + 1] - a) * (1 - f) - (b - pts[i]) * f) * 0.12 * f * (1 - f) * 2))
        rr.append(rad[i] + (rad[i + 1] - rad[i]) * g)
    return rough(tube(fine, rr, 11), knots, 2.2, seed)


def cypress(h=9.0, seed=0):
    m = tkit.Model('cypress-%s' % (seed,))
    r = tkit.rng(('cyp', seed))
    w = h * (0.085 + 0.02 * r.random())
    n = 6 if web() else 18
    prof = [(0, h * 0.08)]
    for i in range(n + 1):
        t = i / n
        rad = w * (math.sin(math.pi * (0.12 + 0.88 * t) ** 0.8) ** 0.9) * (1.0 + 0.16 * math.sin(t * 23 + tkit.h(seed))) + 0.03
        prof.append((max(0.02, rad * (1 - t ** 4 * 0.9) * (0.45 + 0.55 * min(1.0, t / 0.16))), h * (0.08 + 0.92 * t)))
    prof.append((0, h * (1.01 if web() else 0.985)))
    body = lathe(prof if web() else [(q * 0.66, y) for q, y in prof], 8 if web() else 11)
    rough(body, w * 0.2, 1.1, seed)
    m.add('stone-leaf-cypress', body)
    if not web():                                                   # loose sprays that break the outline
        n_s, mats = 480, []
        for k in range(n_s):                                         # and the flame itself: sprays pressed close, all pointing up
            t = 0.965 * ((k + 0.5) / n_s) ** 1.12 - 0.02
            a = k * 2.39996
            i = max(0, min(int(t * n), n - 1))
            rad = prof[1 + i][0] * (0.62 + 0.34 * r.random())
            p = (rad * math.sin(a), h * (0.08 + 0.92 * t), rad * math.cos(a))
            mats.append(outward(p, (math.sin(a) * 0.42, 1.0, math.cos(a) * 0.42), h * 0.058 * (0.7 + 0.6 * r.random()) * (1.0 - 0.60 * t * t), r.random() * TAU))
        m.add('stone-frond-cypress', tkit.scatter(card(0.5, 1), mats))
    m.add('stone-bark', trunk_([(0, -0.1, 0), (0.0, 0.12, 0), (0.01, h * 0.06, 0), (0.02, h * 0.13, 0)], [w * 0.36, w * 0.24, w * 0.2, w * 0.17], seed))
    return m


def stone_pine(h=11.0, seed=0):
    m = tkit.Model('pine-%s' % (seed,))
    r = tkit.rng(('pine', seed))
    lean = (r.random() - 0.5) * 1.2
    pts = [(0, -0.2, 0), (lean * 0.15, h * 0.3, 0.1), (lean * 0.5, h * 0.55, 0.0), (lean, h * 0.72, 0.0)]
    m.add('stone-bark', trunk_([pts[0], (0.02, 0.35, 0), *pts[1:]], [0.62, 0.42, 0.34, 0.28, 0.24], seed))
    top = Vector(pts[-1])
    crown = []
    spread = h * 0.34
    for k in range(5 if web() else 9):
        a = TAU * k / 9 + r.random() * 0.4
        d = spread * (0.35 + 0.55 * r.random())
        tip = top + Vector((d * math.sin(a), h * (0.1 + 0.06 * r.random()), d * math.cos(a)))
        m.add('stone-bark', tube([top - Vector((0, 0.3, 0)), top + (tip - top) * 0.5 + Vector((0, h * 0.04, 0)), tip], [0.17, 0.11, 0.05], 7))
        crown.append((tip.x, tip.y + 0.3, tip.z, spread * (0.40 + 0.2 * r.random()), 0.58))
    crown.append((top.x, top.y + h * 0.15, top.z, spread * 0.66, 0.6))
    if web():
        m.add('stone-leaf-pine', clump(crown, 1, 0.16, 1.6, seed))
    else:
        m.add('stone-needle-pine', foliage(crown, 640, 0.74, 'pine', n=1))
    return m


def olive(h=5.5, seed=0, old=False):
    m = tkit.Model('olive-%s' % (seed,))
    r = tkit.rng(('olive', seed))
    girth = 0.5 if old else 0.26
    # a trunk that twists and divides
    pts = [(0, -0.2, 0), (0.12, h * 0.12, 0.05), (-0.08, h * 0.26, 0.12), (0.1, h * 0.4, 0.0)]
    m.add('stone-bark', trunk_([pts[0], (0.02, 0.3, 0.0), *pts[1:]], [girth * 1.75, girth * 1.25, girth * 1.02, girth * 0.9, girth * 0.74], seed, 0.3 * girth))
    fork = Vector(pts[-1])
    crown = []
    for k in range(3 if web() else 5):
        a = TAU * k / 5 + r.random() * 0.6
        d = h * (0.26 + 0.16 * r.random())
        mid = fork + Vector((d * 0.5 * math.sin(a), h * 0.16, d * 0.5 * math.cos(a)))
        tip = fork + Vector((d * math.sin(a), h * (0.28 + 0.1 * r.random()), d * math.cos(a)))
        m.add('stone-bark', tube([fork - Vector((0, 0.2, 0)), mid, tip], [girth * 0.55, girth * 0.34, girth * 0.16], 7))
        m.anchor('bough%d' % k, tip.x * 0.8, tip.y - 0.5, tip.z * 0.8)
        for j in range(2 if web() else 3):
            crown.append((tip.x + (r.random() - 0.5) * 1.2, tip.y + 0.2 + 0.5 * r.random(), tip.z + (r.random() - 0.5) * 1.2, h * (0.16 + 0.07 * r.random()), 0.7))
            if not web():                                           # a branch on into each, down to a twig
                x, y, z, q, _ = crown[-1]
                m.add('stone-bark', tube([tuple(mid.lerp(tip, 0.7)), tuple(tip.lerp(Vector((x, y, z)), 0.6)), (x + 0.35 * (x - fork.x) * q, y + 0.12 * q, z + 0.35 * (z - fork.z) * q)], [girth * 0.18, girth * 0.09, 0.008], 4))
    crown.append((fork.x, fork.y + h * 0.42, fork.z, h * 0.24, 0.7))
    if web():                                                       # the boards' trees have a body; the site's are leaves through and through
        m.add('stone-leaf-olive', clump([(x, y, z, q * 0.62, sq) for x, y, z, q, sq in crown], 1, 0.22, 2.2, seed))
    else:
        m.add('stone-sprig-olive', foliage(crown, 900 if old else 540, 0.48, 'olive', droop=0.12, n=1))
    return m


def bush(r=0.6, seed=0, mat='stone-leaf-box'):
    rr = tkit.rng(('bush', seed))
    pts = [((rr.random() - 0.5) * r, r * 0.5 + rr.random() * r * 0.3, (rr.random() - 0.5) * r, r * (0.55 + 0.3 * rr.random()), 0.85) for _ in range(2 if web() else 4)]
    return clump(pts, 1, 0.2, 2.0, tkit.h(seed, 97))


def hedge(x0, x1, z0, z1, h=0.5, seed=0):
    """A clipped box hedge: a block with its faces roughened."""
    bm = tkit.block(x0, x1, 0, h, z0, z1, bevel=0.06)
    if not web():
        tkit.dice(bm, 0.25)
        rough(bm, 0.05, 6.0, tkit.h(seed, 31))
    return bm


def vine(path, seed=0, leaves=18):
    """A stem along a path and leaves off it."""
    rr = tkit.rng(('vine', seed))
    stem = tube(path, 0.03, 5)
    lf = []
    pts = [Vector(p) for p in path]
    for k in range(4 if web() else leaves):
        t = rr.random() * (len(pts) - 1)
        i = min(int(t), len(pts) - 2)
        p = pts[i].lerp(pts[i + 1], t - i)
        lf.append((p.x + (rr.random() - 0.5) * 0.3, p.y + (rr.random() - 0.5) * 0.3, p.z + (rr.random() - 0.5) * 0.3, 0.14 + 0.1 * rr.random(), 0.5))
    return stem, clump(lf, 1, 0.3, 3.0, tkit.h(seed, 53))


def mushroom(h=0.5, seed=0):
    """After hours: a cap that glows, on a pale stalk. Gives (stalk, cap, gills)."""
    rr = tkit.rng(('mush', seed))
    bend = (rr.random() - 0.5) * 0.3 * h
    stalk = tube([(0, 0, 0), (bend * 0.6, h * 0.5, 0), (bend, h * 0.9, 0)], [h * 0.11, h * 0.08, h * 0.07], 7)
    r = h * (0.45 + 0.25 * rr.random())
    cap = lathe([(0, h * 0.86), (r * 0.9, h * 0.86), (r, h * 0.9), (r * 0.86, h * 1.08), (r * 0.5, h * 1.22), (0, h * 1.27)], 8 if web() else 14)
    move(cap, bend, 0, 0)
    gills = lathe([(0, h * 0.8), (r * 0.82, h * 0.84), (r * 0.9, h * 0.86), (0, h * 0.86)], 8 if web() else 14)
    move(gills, bend, 0, 0)
    return stalk, cap, gills


def flower_bed(x0, x1, z0, z1, seed=0, register='day'):
    """What a garden bed holds. By day herbs, cabbages and flowers; after hours, mushrooms that give
    their own light. Gives [(material, shape)]."""
    rr = tkit.rng(('bed', seed, register))
    out = []
    n = int((x1 - x0) * (z1 - z0) * (1.2 if web() else 2.6))
    for _ in range(n):
        x, z = x0 + 0.25 + (x1 - x0 - 0.5) * rr.random(), z0 + 0.25 + (z1 - z0 - 0.5) * rr.random()
        if register == 'day':
            kind = rr.random()
            if kind < 0.4:
                out.append(('stone-leaf-box', move(ball(0.16 + 0.12 * rr.random(), (0, 0, 0), 1, (1, 0.7, 1)), x, 0.34, z)))
            elif kind < 0.75:
                hgt = 0.35 + 0.35 * rr.random()
                out.append(('stone-leaf-pine', tube([(x, 0.2, z), (x + 0.03, 0.2 + hgt, z)], 0.015, 4)))
                out.append((rr.choice(('stone-fruit-red', 'stone-fruit-gold', 'stone-fruit-plum', 'stone-cloth-cream')), move(ball(0.07 + 0.04 * rr.random(), (0, 0, 0), 1, (1, 0.6, 1)), x + 0.03, 0.22 + hgt, z)))
            else:
                out.append(('stone-leaf-olive', move(rough(ball(0.22 + 0.1 * rr.random(), (0, 0, 0), 1, (1, 1.1, 1)), 0.05, 5, rr.random() * 9), x, 0.42, z)))
        else:
            if rr.random() < 0.6:
                st, cap, gl = mushroom(0.25 + 0.75 * rr.random() ** 2, (seed, x, z))
                out.append(('stone-fur-white', move(st, x, 0.2, z)))
                out.append((rr.choice(('lit-cyan', 'lit-cyan', 'lit-magenta', 'lit-violet')), move(cap, x, 0.2, z)))
                out.append(('stone-fur-white', move(gl, x, 0.2, z)))
            else:
                out.append(('stone-leaf-box', move(ball(0.14 + 0.1 * rr.random(), (0, 0, 0), 1, (1, 0.6, 1)), x, 0.32, z)))
    return out
