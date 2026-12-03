"""The vault's lectern (station projects): a stone reading desk whose top slopes at 60 degrees toward
the bay mouth, carrying the pulled project card in a shallow tray, with the ledge and lip its foot
rests on, a recessed front panel, and a stone foot with the violet hairline along its front. Local
frame: the station's, moved to the card's centre line (x = PULL.x, z = PULL.z = -0.8)."""

###############
# Setup
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                      # noqa: E402

SLOPE = math.radians(60)                                # projects.js SLOPE, TOP, PULL
TOP, CARD_H = 1.8, 1.4
FRONT = TOP - CARD_H * math.sin(SLOPE)                  # the card's foot, PULL.front
Z_FOOT = CARD_H * math.cos(SLOPE) / 2                   # the card's lower edge
Z_FRONT = Z_FOOT + 0.09                                 # the ledge's front edge
Z_BACK = -Z_FOOT + 0.05
Y_LEDGE = FRONT - 0.02
Y_BACK = Y_LEDGE + (Z_FOOT - Z_BACK) * math.tan(SLOPE)
HALF_W = 0.55                                           # the desk 1.1 wide, the card 1.0


###############
# Shapes
def prism(profile: list[tuple[float, float]], x0: float, x1: float, bevel: float) -> bmesh.types.BMesh:
    """A solid of the (z, y) profile from x0 to x1, every edge chamfered."""
    bm = bmesh.new()
    left = [bm.verts.new((x0, y, z)) for z, y in profile]
    right = [bm.verts.new((x1, y, z)) for z, y in profile]
    bm.faces.new(left)
    bm.faces.new(list(reversed(right)))
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES', profile=0.5)
    return bm


def tray() -> bmesh.types.BMesh:
    """The cutter for the tray in the sloped top: 1.03 wide, 12 mm deep, 4 cm short of either end."""
    along = (Z_FOOT - Z_BACK) / math.cos(SLOPE)
    mid = along / 2
    cutter = kit.turn(kit.box(1.03, along - 0.08, 0.024, bevel=0), 'x', -30)
    return kit.move(cutter, 0, Y_LEDGE + mid * math.sin(SLOPE), Z_FOOT - mid * math.cos(SLOPE))


###############
# The lectern
def build(prop: kit.Prop) -> None:
    """Foot, hairline, the sloped body with its recess and tray, and the lip."""
    prop.add('stone-trim', kit.dice(kit.block(-0.6, 0.6, -0.01, 0.07, Z_BACK - 0.04, Z_FRONT + 0.05, bevel=0.008), 0.15))
    prop.add('lit-violet', kit.block(-0.585, 0.585, 0.052, 0.058, Z_FRONT + 0.047, Z_FRONT + 0.0515, bevel=0))
    body = prism([(Z_BACK, 0.05), (Z_FRONT, 0.05), (Z_FRONT, Y_LEDGE), (Z_FOOT, Y_LEDGE), (Z_BACK, Y_BACK)], -HALF_W, HALF_W, 0.006)
    body = kit.carve(body, kit.block(-0.46, 0.46, 0.17, Y_LEDGE - 0.09, Z_FRONT - 0.012, Z_FRONT + 0.05, bevel=0))
    body = kit.carve(body, tray())
    prop.add('stone-trim', kit.dice(body, 0.12))
    prop.add('stone-trim', kit.block(-HALF_W - 0.002, HALF_W + 0.002, Y_LEDGE - 0.004, Y_LEDGE + 0.06, Z_FRONT - 0.03, Z_FRONT + 0.006, bevel=0.003))


###############
# Build
kit.run('vault-lectern', build, ['stone-trim', 'lit-violet'],
        views={'pulled': ((0, 1.7, 1.52), (0, 1.19, 0), 50), 'quarter': ((2.0, 1.7, 1.6), (0, 0.8, 0), 40), 'side': ((2.4, 1.0, 0.0), (0, 0.8, 0), 40)},
        shade={'rays': 24, 'reach': 0.3, 'floor': 0.1})
