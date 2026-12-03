# A commit plaque's mount on the helical gallery (station resume, src/world/stations/resume.js,
# used once per landing): the plaque's stone body on the landing's inner edge, a two-step frame
# round its room face, a coping over it and a stepped foot under it with the room's violet
# hairline along the foot's lip. The words stay the station's two canvas-textured faces (the room
# face and the landing face), which lie 4 mm proud of the body inside the frame.
#
# Unlike the furniture props this one is drawn where it stands on the rotunda's circle: centred on
# bearing 0 (north, -z), radius about 10.8 m, its y measured from the landing's top. The station
# turns each copy to its landing's bearing and lifts it to the landing. The gallery, its slab, rail
# and balustrade are the room's shell and stay procedural.
import math
import os
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

RF = 10.85 - 0.05                                           # the room face (the gallery's landingInner less 5 cm)
RB = 10.85 + 0.08                                           # the landing face
HALF = 9.5                                                  # degrees each side of the bearing
TOP = 0.96                                                  # the plaque's top over the landing (the rail less 4 cm)
FOOT = -0.62                                                # its foot under the landing
STEP = 0.5                                                  # degrees per facet round the curve
GAP = 0.004                                                 # the canvas faces stand this far off the body


def arc(r0, r1, a0, a1, y0, y1):
    """A closed solid on the circle: radii r0 to r1, bearings a0 to a1 (degrees, 0 at -z, clockwise
    seen from above as the room's bearings run), heights y0 to y1."""
    bm = bmesh.new()
    n = max(1, round((a1 - a0) / STEP))
    rings = []
    for i in range(n + 1):
        b = math.radians(a0 + (a1 - a0) * i / n)
        s, c = math.sin(b), -math.cos(b)
        rings.append([bm.verts.new(Vector((r * s, y, r * c))) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))])
    for lo, hi in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((lo[j], lo[k], hi[k], hi[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def deg(m, r=RF):
    """The bearing a length of m metres takes on radius r."""
    return math.degrees(m / r)


def build(prop):
    # The body, between the two canvas faces.
    prop.add('stone-trim', arc(RF + GAP, RB - GAP, -HALF - deg(0.02), HALF + deg(0.02), FOOT - 0.01, TOP))

    # The frame round the room face, in two steps sunk 1.6 cm into the body: an outer ring 6 cm wide
    # standing 2 cm proud, and on its opening side an inner ring 3 cm wide standing 3.5 cm proud.
    # The inner ring's opening edge sits 1 mm inside the outer one's, so no two faces share a plane.
    edge = HALF + deg(0.015)                               # the frame's outer edge, just past the face's
    back = RF + 0.02
    o = edge - deg(0.06)                                   # the outer ring's opening edge
    prop.add('stone-trim', arc(RF - 0.02, back, -edge, -o, FOOT, TOP))
    prop.add('stone-trim', arc(RF - 0.02, back, o, edge, FOOT, TOP))
    prop.add('stone-trim', arc(RF - 0.02, back, -o, o, TOP - 0.06, TOP))
    prop.add('stone-trim', arc(RF - 0.02, back, -o, o, FOOT, FOOT + 0.06))
    i0, i1 = edge - deg(0.061), edge - deg(0.03)           # the inner ring's opening and outer edges
    prop.add('stone-trim', arc(RF - 0.035, back, -i1, -i0, FOOT + 0.03, TOP - 0.03))
    prop.add('stone-trim', arc(RF - 0.035, back, i0, i1, FOOT + 0.03, TOP - 0.03))
    prop.add('stone-trim', arc(RF - 0.035, back, -i0, i0, TOP - 0.061, TOP - 0.03))
    prop.add('stone-trim', arc(RF - 0.035, back, -i0, i0, FOOT + 0.03, FOOT + 0.061))

    # The coping: a thin slab over body and frame, proud of both, under the rail.
    prop.add('stone-trim', arc(RF - 0.045, RB + 0.015, -HALF - deg(0.04), HALF + deg(0.04), TOP - 0.004, TOP + 0.018))

    # The stepped foot under the face, and the violet hairline along its lip.
    prop.add('stone-seam', arc(RF - 0.06, RB - 0.01, -HALF - deg(0.03), HALF + deg(0.03), FOOT - 0.05, FOOT + 0.004))
    prop.add('stone-seam', arc(RF - 0.03, RB - 0.03, -HALF + deg(0.12), HALF - deg(0.12), FOOT - 0.1, FOOT - 0.045))
    prop.add('lit-violet', arc(RF - 0.0665, RF - 0.0575, -HALF, HALF, FOOT - 0.02, FOOT - 0.006))


if __name__ == '__main__':
    eye = (0.0, 0.2, -8.6)
    kit.run('resume-plaque', build, ['stone-trim', 'stone-seam', 'lit-violet'],
            views={'front': (eye, (0.0, 0.15, -10.8), 40), 'quarter': ((1.6, -0.6, -9.4), (0.0, 0.1, -10.8), 45), 'end': ((2.6, 0.4, -10.2), (1.4, 0.1, -10.7), 45)},
            shade={'rays': 24, 'reach': 0.2, 'floor': 0, 'ground': False})
