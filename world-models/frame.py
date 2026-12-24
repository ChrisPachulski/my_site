# What is carved and cast on the exhibit's picture frames (station projects, src/world/stations/projects.js), which runs their
# mouldings itself, as long as each picture asks: the gilt squares over a mitre, and the brass lamp over the frame.
#
# Parts, each in its own frame, +z out of the wall:
#   corner  a square with a flower on the mitre at the top right, x and y out from the picture's opening's corner, z from the moulding's back
#   hood    the lamp's shade, 1 m of it along x about its axis: a trough open downward (the station stretches it)
#   cap     its end, at x = 0, the hood toward -x
#   arm     from a plate on the wall (z = 0) to a knuckle on the hood, whose axis is at y = 0, z = 0.19
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                 # noqa: E402
import kit                                                   # noqa: E402

REACH = 0.19                                                 # the hood's axis off the wall
R = 0.027


def flower(r, low, high, n=8):
    """A round of n petals about +z, their middles raised, on a disc closed under it."""
    bm = bmesh.new()
    rows = []
    for k, z in ((1.0, 0.10), (0.86, 0.72), (0.55, 1.0), (0.26, 0.35)):
        rows.append([bm.verts.new((r * k * (1.0 if i % 2 else (0.80 if k > 0.5 else 0.94)) * math.sin(math.pi * i / n), r * k * (1.0 if i % 2 else (0.80 if k > 0.5 else 0.94)) * math.cos(math.pi * i / n), low + (high - low) * z * (1.0 if i % 2 else 0.25))) for i in range(2 * n)])
    foot = [bm.verts.new((v.co.x, v.co.y, low - 0.003)) for v in rows[0]]
    for a, b in zip([foot] + rows, rows):
        for i in range(2 * n):
            k = (i + 1) % (2 * n)
            bm.faces.new((a[i], b[i], b[k], a[k]))
    bm.faces.new(foot)
    bm.faces.new(rows[-1])
    return bm


def corner(prop):
    at = 0.0705
    prop.add('brass', kit.block(at - 0.031, at + 0.031, at - 0.031, at + 0.031, 0.020, 0.0755, bevel=0.003), 'corner')
    prop.add('brass', kit.ring(kit.prof((-0.004, 0.0745), (-0.004, 0.0790), (-0.009, 0.0790), (-0.011, 0.0745)), 0.062, 0.062, plane='xy', at=(at, at, 0)), 'corner')
    prop.add('brass', kit.move(flower(0.0200, 0.0755, 0.0860), at, at), 'corner', smooth=70)
    prop.add('brass', kit.boss(0.0058, 0.0100, (at, at, 0.0785), 'z', n=7), 'corner')


def lamp(prop):
    turn = [math.radians(a) for a in range(-8, 189, 28)]
    section = [(R * math.cos(a), -R * math.sin(a)) for a in turn] + [((R - 0.0035) * math.cos(a), -(R - 0.0035) * math.sin(a)) for a in reversed(turn)]
    prop.add('brass', kit.sweep([(-0.5, 0, 0), (0.5, 0, 0)], section, side=(0, 0, 1)), 'hood', grain='x')
    for z in (-1, 1):                                        # its rolled lips
        prop.add('brass', kit.sweep([(-0.5, -0.004, z * (R - 0.001)), (0.5, -0.004, z * (R - 0.001))], kit.circle(0.0036, 6), side=(0, 0, 1)), 'hood', grain='x')
    face = [((R + 0.003) * math.cos(a), (R + 0.003) * math.sin(a)) for a in turn]
    prop.add('brass', kit.prism(face, 0.007, bevel=0.0015, axis='x'), 'cap')
    prop.add('bronze', kit.boss(0.0095, 0.012, (0.003, 0.010, 0), 'x', n=8, waist=1), 'cap')
    # The arm: an oval plate and its two screws, a swan neck with a collar where it leaves, a scroll under it, and the knuckle.
    plate = kit.turned(kit.prof((0.030, -0.003), (0.030, 0.004), ('v', 0.024, 0.009), (0.020, 0.009), ('h', 0.011, 0.016), n=2), 14)
    for v in kit.turn(plate, 'x', 90).verts:
        v.co.y *= 1.55
    prop.add('brass', kit.move(plate, y=-0.055), 'arm')
    for y in (-0.090, -0.020):
        prop.add('bronze', kit.boss(0.0045, 0.004, (0, y, 0.0065), 'z', n=6), 'arm')
    neck = kit.spline([(0, -0.055, 0.010), (0, -0.057, 0.040), (0, -0.030, 0.082), (0, 0.022, 0.108), (0, 0.054, 0.146), (0, 0.054, 0.180), (0, 0.030, REACH)], 2)
    prop.add('brass', kit.sweep(neck, kit.circle(0.0085, 7), [1.25 - 0.45 * i / (len(neck) - 1) for i in range(len(neck))], side=(1, 0, 0)), 'arm')
    prop.add('bronze', kit.move(kit.turn(kit.turned(kit.prof((0.010, 0), (0.0155, 0.003), (0.0155, 0.009), (0.010, 0.012)), 10), 'x', 90), y=-0.0555, z=0.022), 'arm')
    curl = kit.spline([(0, -0.052, 0.046), (0, -0.082, 0.064), (0, -0.092, 0.094), (0, -0.070, 0.110), (0, -0.054, 0.096), (0, -0.064, 0.084)], 2)
    prop.add('brass', kit.sweep(curl, kit.circle(0.0062, 5), [1.1 - 0.5 * i / (len(curl) - 1) for i in range(len(curl))], side=(1, 0, 0)), 'arm')
    prop.add('bronze', kit.move(kit.turned(kit.prof((0.013, 0.022), (0.017, 0.026), (0.017, 0.032), (0.009, 0.036), (0.014, 0.044), (0.006, 0.054)), 10), z=REACH), 'arm')
    prop.add('bronze', kit.boss(0.0085, 0.013, (0.004, 0.044, REACH), 'x', n=8, waist=1), 'arm')


def build(prop):
    corner(prop)
    lamp(prop)


kit.run('frame', build,
        views={'corner': ((0.06, -0.10, 0.42), (0.02, 0.02, 0.06), 34, 'corner'), 'arm': ((0.26, 0.02, 0.36), (0, -0.01, 0.10), 36, 'arm')},
        shade={'rays': 32, 'reach': 0.06, 'ground': None, 'edge': 0.005})
