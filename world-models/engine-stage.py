# One stage of the engine (station engine; placed five times): a stone housing whose front top is
# cut to a slope for the stage's face, a metal bezel round that face, a shadow-line groove round its
# foot, and the metal collar the status lamp's lens sits in. The face's words, the lens and its
# halo stay the station's (they change when the visitor steps the machine).
#
# Drawn from the housing's foot: on the bed at y = 0, centred on x = 0, its front toward +z. The
# profile is the station's: a straight front 0.15 high, the slope from (z 0.26, y 0.15) up to
# (z -0.06, y 0.44), a flat top back to z = -0.26; 0.7 across. The face lies on the slope 1.5 mm
# proud; the lens's dome stands on the collar at (0, 0.465, -0.14).
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

WIDE, DEEP, HIGH = 0.7, 0.52, 0.44                          # the housing
LIP, BACK = 0.15, -0.06                                     # the front's height, where the slope meets the top
F = DEEP / 2
TILT = math.atan2(F - BACK, HIGH - LIP)                     # the slope from vertical (the station's hs.tilt)
SLOPE = math.hypot(F - BACK, HIGH - LIP)                    # its length
MID = ((LIP + HIGH) / 2, (F + BACK) / 2)                    # its middle: y, z
LAMP_Z = -F + 0.12                                          # the lamp's centre line


def prism(profile, x0, x1, bevel):
    """A solid from a (z, y) outline extruded across x from x0 to x1, its edges chamfered."""
    bm = bmesh.new()
    verts = [bm.verts.new((x0, y, z)) for z, y in profile]
    face = bm.faces.new(verts)
    out = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [e for e in out['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES', profile=0.5)
    return bm


def canonical(bm):
    """The same solid rebuilt in a fixed order: vertices sorted by position, each face starting at
    its lowest vertex, faces sorted. Blender's exact boolean and bisect hand back their elements in
    an order that changes from run to run on this shape, and the .glb follows that order; rebuilt
    like this the file is byte-identical on every build."""
    def key(co):
        return (round(co.x, 6), round(co.y, 6), round(co.z, 6))
    points = sorted({key(v.co) for v in bm.verts})
    index = {p: i for i, p in enumerate(points)}
    faces = []
    for f in bm.faces:
        ids = [index[key(v.co)] for v in f.verts]
        if len(set(ids)) != len(ids):
            kit.fail('engine-stage: a face folds onto itself at ' + str(points[ids[0]]))
        k = ids.index(min(ids))
        faces.append(tuple(ids[k:] + ids[:k]))
    out = bmesh.new()
    verts = [out.verts.new(p) for p in points]
    for ids in sorted(faces):
        out.faces.new([verts[i] for i in ids])
    bm.free()
    return out


def on_slope(bm):
    """A shape drawn in the face's own frame (x across, y up the slope, z out of it) put on the slope."""
    return kit.move(kit.turn(bm, 'x', -math.degrees(TILT)), 0, MID[0], MID[1])


def build(prop):
    body = prism([(F, -0.008), (F, LIP), (BACK, HIGH), (-F, HIGH), (-F, -0.008)], -WIDE / 2, WIDE / 2, 0.004)  # its foot 8 mm into the bed
    groove = kit.block(-1, 1, 0.022, 0.034, -1, 1, bevel=0)
    groove = kit.carve(groove, kit.block(-WIDE / 2 + 0.006, WIDE / 2 - 0.006, 0.0, 0.05, -F + 0.006, F - 0.006, bevel=0))
    body = kit.carve(body, groove)
    prop.add('stone-seam', canonical(kit.dice(body, 0.12)))

    # The bezel: a metal frame round the face, clear of the face's own drawn border.
    half_w, half_l = WIDE / 2 - 0.004, SLOPE / 2 - 0.004
    ring = kit.block(-half_w, half_w, -half_l, half_l, -0.003, 0.0045, bevel=0.002)
    ring = kit.carve(ring, kit.block(-0.334, 0.334, -0.204, 0.204, -0.1, 0.1, bevel=0))
    prop.add('stone-trim', canonical(on_slope(ring)))

    # The lamp's collar on the flat top: a stepped metal ring with a lip that cups the lens.
    collar = kit.lathe([(0, HIGH - 0.006), (0.063, HIGH - 0.006), (0.063, HIGH + 0.008), (0.057, HIGH + 0.012),
                        (0.057, HIGH + 0.025), (0.047, HIGH + 0.03), (0.0435, HIGH + 0.03), (0.0435, HIGH + 0.024),
                        (0, HIGH + 0.024)], segments=32)
    prop.add('stone-trim', kit.move(collar, 0, 0, LAMP_Z))


if __name__ == '__main__':
    kit.run('engine-stage', build, ['stone-seam', 'stone-trim'],
            views={'front': ((0.5, 0.75, 1.2), (0, 0.25, 0), 34), 'side': ((1.2, 0.5, 0.2), (0, 0.25, 0), 34)},
            shade={'rays': 24, 'reach': 0.12, 'floor': 0.04})
