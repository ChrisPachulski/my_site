# A seat at the duelling table (station table, src/world/stations/table.js, used twice): a klismos. Four sabre legs that
# splay and taper to the floor, a pegged seat frame, a leather pad nailed round its edge, two raked stiles and the
# deep curved tablet across them, with the room's violet hairline under the seat's front rail. The sitter faces +z;
# the station turns each copy to face the table.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh                                                # noqa: E402
import kit                                                  # noqa: E402

SEAT = 0.440                                                # the frame's upper face
PX, FRONT, BACK = 0.193, 0.172, -0.168                      # the legs' centres at the seat


def leg(sx, z0, out, wide):
    """A sabre leg from the seat to the floor, its foot out by out."""
    pts, k = [], []
    for i in range(8):
        s = i / 7
        pts.append((sx * (PX + 0.034 * s ** 2.1), SEAT - (SEAT + 0.004) * s, z0 + out * s ** 2.1))
        k.append(1 - 0.40 * s)
    return kit.sweep(pts, kit.square(wide, 0.040, 0.0045), k)


def pad(w, d, y0, rise, n=8):
    """The leather: flat at its rim, crowned, its edge rolled."""
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            u, v = u * (1.5 - 0.5 * u * u), v * (1.5 - 0.5 * v * v)
            row.append(bm.verts.new((u * w / 2, y0 + 0.010 + rise * ((1 - u ** 4) * (1 - v ** 4)) ** 0.6 if abs(u) < 1 and abs(v) < 1 else y0 + 0.006, v * d / 2)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    ret = bmesh.ops.extrude_edge_only(bm, edges=[e for e in bm.edges if e.is_boundary])
    for v in ret['geom']:
        if isinstance(v, bmesh.types.BMVert):
            v.co.y = y0 - 0.006
    bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    return bm


def bow(half, y, z, deep, n=8):
    """A curve across the back, its middle deep behind its ends."""
    return [(half * (2 * i / n - 1), y, z - deep * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


def build(prop):
    prop.fold('main', 'x')
    for sx in (-1, 1):
        prop.add('walnut', leg(sx, FRONT, 0.052, 0.036), grain='y')
        prop.add('walnut', leg(sx, BACK, -0.060, 0.036), grain='y')
        stile = [(sx * (PX - 0.006 * t), SEAT - 0.05 + 0.47 * t, BACK - 0.004 - 0.052 * t ** 1.7) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        prop.add('walnut', kit.sweep(stile, kit.square(0.032, 0.036, 0.004), [1, 0.98, 0.95, 0.9, 0.86, 0.8]), grain='y')
        prop.add('walnut', kit.block(*sorted((sx * (PX - 0.013), sx * (PX + 0.013))), SEAT - 0.056, SEAT, BACK, FRONT, bevel=0.003), grain='z', dice_to=0.12)
        for z, way in ((FRONT + 0.0175, 'z'), (BACK - 0.0195, '-z')):
            prop.add('brass', kit.boss(0.0075, 0.005, (sx * PX, SEAT - 0.028, z), way, n=8))
    for z in (FRONT, BACK):
        prop.add('walnut', kit.block(-PX, PX, SEAT - 0.056, SEAT, z - 0.013, z + 0.013, bevel=0.003), grain='x', dice_to=0.12)
    prop.add('leather', pad(0.412, 0.366, SEAT, 0.020), dice_to=None)
    # The nails that hold it.
    nail = lambda x, z, way: kit.move(kit.turn(kit.lathe([(0, -0.001), (0.0050, -0.001), (0.0036, 0.0022), (0, 0.0034)], 6), *way), x, SEAT + 0.001, z)      # noqa: E731
    for i in range(9):
        prop.add('brass', nail(-0.168 + 0.042 * i, 0.1835, ('x', 90)))
    for sx in (-1, 1):
        for i in range(8):
            prop.add('brass', nail(sx * 0.2065, -0.147 + 0.042 * i, ('z', -90 * sx)))
    # The tablet, a thin bead along its foot, and the rail under it.
    prop.add('walnut', kit.sweep(bow(0.236, 0.790, -0.176, 0.036), kit.square(0.148, 0.022, 0.006), side=(0, 1, 0)), grain='x')
    prop.add('brass', kit.sweep(bow(0.222, 0.732, -0.1650, 0.036), kit.circle(0.0030, 5), side=(0, 1, 0)))
    prop.add('brass', kit.sweep(bow(0.222, 0.848, -0.1650, 0.036), kit.circle(0.0030, 5), side=(0, 1, 0)))
    prop.add('walnut', kit.sweep(bow(0.186, 0.590, -0.188, 0.022), kit.square(0.034, 0.016, 0.004), side=(0, 1, 0)), grain='x')
    prop.add('lit-violet', kit.block(-PX + 0.022, PX - 0.022, SEAT - 0.061, SEAT - 0.055, FRONT + 0.004, FRONT + 0.010, bevel=0))


if __name__ == '__main__':
    kit.run('chair', build,
            views={'quarter': ((1.1, 1.0, 1.3), (0, 0.42, 0), 38), 'back': ((-0.9, 0.95, -1.3), (0, 0.46, 0), 38)},
            shade={'rays': 28, 'reach': 0.2})
