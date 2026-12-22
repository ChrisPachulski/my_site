# The cast: four rigs and everyone built on them.
#
#   biped       townspeople by day, animal folk after hours: one skeleton, the head, hands, tail
#               and dress changed
#   quadruped   dog, sheep, donkey, cat, pack lizard
#   dragon      one rig at every size, from the pocket drake to the great dragon on the dome
#   bird        eagle, pigeon, crow, bat
#
# A Rig is bones and parts. Every part belongs to one bone and is modelled in the bind pose, so a
# pose is one matrix a bone (rigid skinning: the joints are balls, so nothing tears). pose() gives a
# Model for a board; export.py writes the bind pose with its armature and weights for the site.
# Figures stand on y = 0 facing +z.
import math

import bpy  # noqa: F401
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector

import tkit
from tkit import TAU, RAD, ball, block, cone, cylinder, geo, join, lathe, loft, move, prism, tube, turn, web


def ell(c, r, sub=2):
    return ball(1.0, c, 1 if web() else sub, r)


def limb(p0, p1, r0, r1, seg=8):
    """A tapered limb with rounded ends."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    pts = [a - d.normalized() * r0 * 0.5, a + d * 0.06, a + d * 0.5, b - d * 0.06, b + d.normalized() * r1 * 0.5]
    return tube(pts, [r0 * 0.55, r0, (r0 + r1) / 2 * 1.04, r1, r1 * 0.55], 6 if web() else seg)


def pleated(profile, pleats=12, depth=0.06, seg=4, squash=1.0, twist=0.0):
    """A lathed garment with folds: profile is [(radius, y)], and the radius ripples round it, more
    toward the hem."""
    n = pleats * (2 if web() else seg)
    y0, y1 = profile[0][1], profile[-1][1]
    rings = []
    for r, y in profile:
        t = abs(y - y1) / max(1e-6, abs(y0 - y1))                    # 1 at the hem (the first point), 0 at the top
        ring = []
        for j in range(n):
            a = TAU * j / n
            f = 1.0 + depth * t * math.sin(a * pleats + twist * y)
            ring.append((r * f * math.sin(a), y, r * f * math.cos(a) * squash))
        rings.append(ring)
    return loft(rings)


REGISTRY = {}                                                   # every rig built, by name: what export.py writes


class Rig:
    def __init__(self, name):
        self.name = name
        REGISTRY[name] = self
        self.unit = 1.0                                             # the size it was built at: its parts divided by this are the shared ones
        self.bones = {}                                             # name -> (parent, head)
        self.parts = []                                             # (bone, material, Geo)

    def bone(self, name, parent, head):
        self.bones[name] = (parent, Vector(head))

    def add(self, bone, material, shape):
        if isinstance(shape, (list, tuple)):
            for s in shape:
                self.add(bone, material, s)
            return
        self.parts.append((bone, material, geo(shape)))

    def matrices(self, pose):
        """World matrix of every bone for a pose {bone: (rx, ry, rz) degrees}, rotations about the
        bone's own head, in the order x then y then z."""
        out = {}

        def world(b):
            if b in out:
                return out[b]
            parent, head = self.bones[b]
            rx, ry, rz = pose.get(b, (0, 0, 0))
            L = Matrix.Translation(head) @ Euler((rx * RAD, ry * RAD, rz * RAD), 'XYZ').to_matrix().to_4x4() @ Matrix.Translation(-head)
            out[b] = (world(parent) @ L) if parent else L
            return out[b]
        for b in self.bones:
            world(b)
        return out

    def pose(self, pose=None, name=None, scale=1.0, lift=0.0):
        m = tkit.Model(name or self.name)
        W = self.matrices(pose or {})
        S = np.diag([scale, scale, scale, 1.0])
        S[1, 3] = lift
        for bone, material, g in self.parts:
            m.add(material, g.xf(S @ np.array(W[bone])))
        return m

    def tris(self):
        return sum(g.tris for _, _, g in self.parts)


# ---------------------------------------------------------------------------------------------
# The biped

SKIN = {'a': 'stone-skin', 'b': 'stone-skin-deep'}


def biped_bones(r, h=1.72, bulk=1.0):
    s = h / 1.72
    b = bulk
    J = {'pelvis': (0, 0.98 * s, 0), 'spine': (0, 1.08 * s, 0), 'chest': (0, 1.26 * s, 0), 'neck': (0, 1.46 * s, 0), 'head': (0, 1.53 * s, 0.01 * s)}
    for sg, side in ((-1, 'R'), (1, 'L')):
        J['upperarm.' + side] = (sg * 0.2 * s * b, 1.41 * s, 0)
        J['forearm.' + side] = (sg * 0.25 * s * b, 1.14 * s, 0)
        J['hand.' + side] = (sg * 0.27 * s * b, 0.9 * s, 0.02 * s)
        J['thigh.' + side] = (sg * 0.095 * s * b, 0.93 * s, 0)
        J['shin.' + side] = (sg * 0.1 * s * b, 0.5 * s, 0.01 * s)
        J['foot.' + side] = (sg * 0.1 * s * b, 0.08 * s, 0)
    r.bone('pelvis', None, J['pelvis'])
    r.bone('spine', 'pelvis', J['spine'])
    r.bone('chest', 'spine', J['chest'])
    r.bone('neck', 'chest', J['neck'])
    r.bone('head', 'neck', J['head'])
    r.bone('tail', 'pelvis', (0, 0.95 * s, -0.1 * s))
    r.bone('tail2', 'tail', (0, 0.8 * s, -0.36 * s))
    for side in 'LR':
        r.bone('upperarm.' + side, 'chest', J['upperarm.' + side])
        r.bone('forearm.' + side, 'upperarm.' + side, J['forearm.' + side])
        r.bone('hand.' + side, 'forearm.' + side, J['hand.' + side])
        r.bone('thigh.' + side, 'pelvis', J['thigh.' + side])
        r.bone('shin.' + side, 'thigh.' + side, J['shin.' + side])
        r.bone('foot.' + side, 'shin.' + side, J['foot.' + side])
    return J, s


HEADS = {
    # species: (skin, muzzle length, muzzle radius, ear kind, extras)
    'human':    None,
    'boar':     ('stone-fur-brown', 0.17, 0.085, 'small'),
    'cat':      ('stone-fur-white', 0.06, 0.06, 'point'),
    'mouse':    ('stone-fur-grey', 0.1, 0.04, 'round'),
    'badger':   ('stone-fur-grey', 0.15, 0.055, 'small'),
    'raccoon':  ('stone-fur-grey', 0.1, 0.05, 'point'),
    'owl':      ('stone-fur-brown', 0.0, 0.0, 'tuft'),
    'stag':     ('stone-fur-tan', 0.17, 0.06, 'leaf'),
    'hedgehog': ('stone-fur-tan', 0.12, 0.04, 'small'),
    'crow':     ('stone-fur-black', 0.0, 0.0, 'none'),
    'goat':     ('stone-fur-white', 0.15, 0.06, 'leaf'),
    'fox':      ('stone-fur-fox', 0.14, 0.045, 'point'),
    'frog':     ('stone-fur-green', 0.0, 0.0, 'none'),
    'bear':     ('stone-fur-brown', 0.1, 0.08, 'round'),
    'kin':      ('stone-fur-green', 0.16, 0.07, 'none'),              # dragon-kin
}


def _head(r, J, s, species, hair, skin, bulk, age, eyes_lit):
    hx, hy, hz = J['head']
    hc = (hx, hy + 0.09 * s, hz + 0.0)
    if species == 'human':
        r.add('head', skin, [ell(hc, (0.088 * s, 0.108 * s, 0.098 * s)), ell((hx, hy + 0.035 * s, hz + 0.03 * s), (0.07 * s, 0.07 * s, 0.075 * s))])
        nose = prism([(-0.014 * s, 0), (0.014 * s, 0), (0, 0.05 * s)], 0, 0.035 * s, 'z')
        turn(nose, 'x', -18)
        r.add('head', skin, move(nose, hx, hy + 0.06 * s, hz + 0.085 * s))
        for sg in (-1, 1):
            r.add('head', skin, ell((hx + sg * 0.088 * s, hy + 0.085 * s, hz), (0.014 * s, 0.03 * s, 0.02 * s), 1))
            r.add('head', 'stone-eye', ell((hx + sg * 0.036 * s, hy + 0.105 * s, hz + 0.086 * s), (0.012 * s, 0.014 * s, 0.008 * s), 1))
            r.add('head', hair if hair else 'stone-hair', block(hx + sg * 0.036 * s - 0.02 * s, hx + sg * 0.036 * s + 0.02 * s, hy + 0.126 * s, hy + 0.134 * s, hz + 0.086 * s, hz + 0.096 * s, bevel=0))
        if hair:
            style = age
            if style == 'old':                                      # a fringe round a bald crown, and a beard
                r.add('head', hair, [ell((hx, hy + 0.09 * s, hz - 0.03 * s), (0.094 * s, 0.07 * s, 0.085 * s)), ell((hx, hy + 0.0 * s, hz + 0.05 * s), (0.06 * s, 0.06 * s, 0.045 * s))])
            elif style == 'long':                                   # dressed hair with a knot behind
                r.add('head', hair, [ell((hx, hy + 0.115 * s, hz - 0.018 * s), (0.095 * s, 0.095 * s, 0.1 * s)), ell((hx, hy + 0.1 * s, hz - 0.11 * s), (0.05 * s, 0.05 * s, 0.05 * s)),
                                     ell((hx, hy + 0.04 * s, hz - 0.07 * s), (0.08 * s, 0.08 * s, 0.05 * s))])
            else:                                                   # cropped, combed forward
                r.add('head', hair, [ell((hx, hy + 0.125 * s, hz - 0.012 * s), (0.092 * s, 0.085 * s, 0.1 * s)), ell((hx, hy + 0.09 * s, hz - 0.05 * s), (0.09 * s, 0.09 * s, 0.07 * s))])
        r.add('neck', skin, limb((hx, J['neck'][1] - 0.02 * s, 0), (hx, hy + 0.03 * s, 0), 0.05 * s, 0.045 * s))
        return
    fur, ml, mr, ears = HEADS[species]
    eye = 'lit-eye' if eyes_lit else 'stone-eye'
    R = 0.1 * s * (1.25 if species in ('mouse', 'owl', 'frog', 'bear', 'cat') else 1.1)
    r.add('neck', fur, limb((hx, J['neck'][1] - 0.03 * s, 0), (hx, hy + 0.03 * s, 0), 0.06 * s * bulk, 0.055 * s * bulk))
    if species == 'frog':
        r.add('head', fur, ell(hc, (R * 1.25, R * 0.8, R * 1.1)))
        r.add('head', 'stone-fur-white', ell((hx, hy + 0.04 * s, hz + 0.03 * s), (R * 1.1, R * 0.5, R * 0.95)))
        for sg in (-1, 1):
            r.add('head', fur, ell((hx + sg * R * 0.62, hy + 0.09 * s + R * 0.7, hz + 0.03 * s), (R * 0.36, R * 0.36, R * 0.36)))
            r.add('head', eye, ell((hx + sg * R * 0.66, hy + 0.09 * s + R * 0.76, hz + 0.03 * s + R * 0.22), (R * 0.2, R * 0.22, R * 0.14), 1))
        return
    if species in ('owl', 'crow'):
        r.add('head', fur, ell(hc, (R, R * 1.0, R * 0.95)))
        if species == 'owl':
            for sg in (-1, 1):
                disc = lathe([(0, 0), (R * 0.5, 0), (R * 0.44, 0.02 * s), (0, 0.03 * s)], 14)
                turn(disc, 'x', 90)
                r.add('head', 'stone-fur-white', move(disc, hx + sg * R * 0.42, hy + 0.1 * s, hz + R * 0.86))
                r.add('head', eye, ell((hx + sg * R * 0.42, hy + 0.1 * s, hz + R * 0.95), (R * 0.2, R * 0.2, R * 0.1), 1))
                tuft = cone(R * 0.2, R * 0.6, (0, 0, 0), 5)
                turn(tuft, 'z', -sg * 24)
                r.add('head', fur, move(tuft, hx + sg * R * 0.6, hy + 0.09 * s + R * 0.6, hz))
            bk = cone(R * 0.16, R * 0.4, (0, 0, 0), 5)
            turn(bk, 'x', 130)
            r.add('head', 'stone-beak', move(bk, hx, hy + 0.08 * s, hz + R * 0.95))
        else:
            bk = cone(R * 0.36, R * 1.5, (0, 0, 0), 6)
            turn(bk, 'x', 96)
            r.add('head', 'stone-iron', move(bk, hx, hy + 0.085 * s, hz + R * 0.7))
            for sg in (-1, 1):
                r.add('head', eye, ell((hx + sg * R * 0.7, hy + 0.12 * s, hz + R * 0.55), (R * 0.12, R * 0.14, R * 0.12), 1))
        return
    r.add('head', fur, ell(hc, (R * (1.15 if species in ('bear', 'boar') else 1.0), R * 0.95, R)))
    tip = (hx, hy + 0.055 * s, hz + R * 0.75 + ml * s)
    r.add('head', 'stone-fur-white' if species in ('badger', 'fox', 'raccoon', 'mouse') else fur, limb((hx, hy + 0.075 * s, hz + R * 0.4), tip, mr * s * 1.5, mr * s))
    r.add('head', 'stone-fur-black' if species != 'kin' else fur, ell((tip[0], tip[1] + 0.012 * s, tip[2] + mr * s * 0.3), (mr * s * 0.5, mr * s * 0.4, mr * s * 0.4), 1))
    for sg in (-1, 1):
        r.add('head', eye, ell((hx + sg * R * 0.5, hy + 0.115 * s, hz + R * 0.78), (R * 0.15, R * 0.17, R * 0.1), 1))
        ex, ey = hx + sg * R * 0.62, hy + 0.09 * s + R * 0.72
        if ears == 'point':
            e = prism([(-R * 0.34, 0), (R * 0.34, 0), (0, R * 0.9)], -R * 0.08, R * 0.08, 'z', 0.004)
            turn(e, 'z', -sg * 18)
            r.add('head', fur, move(e, ex, ey - R * 0.1, hz - R * 0.1))
            e2 = prism([(-R * 0.18, 0), (R * 0.18, 0), (0, R * 0.55)], R * 0.07, R * 0.1, 'z')
            turn(e2, 'z', -sg * 18)
            r.add('head', 'stone-skin', move(e2, ex, ey - R * 0.02, hz - R * 0.1))
        elif ears == 'round':
            big = 1.0 if species == 'mouse' else 0.5
            r.add('head', fur, ell((ex + sg * R * 0.2 * big, ey + R * 0.25 * big, hz - R * 0.1), (R * 0.62 * big + 0.01, R * 0.62 * big + 0.01, R * 0.12)))
            r.add('head', 'stone-skin', ell((ex + sg * R * 0.2 * big, ey + R * 0.25 * big, hz - R * 0.04), (R * 0.42 * big, R * 0.42 * big, R * 0.1), 1))
        elif ears == 'small':
            r.add('head', fur, ell((ex, ey - R * 0.05, hz - R * 0.15), (R * 0.2, R * 0.26, R * 0.1), 1))
        elif ears == 'leaf':
            e = ell((0, 0, 0), (R * 0.5, R * 0.16, R * 0.12), 1)
            turn(e, 'z', sg * 20)
            r.add('head', fur, move(e, hx + sg * R * 1.2, hy + 0.09 * s + R * 0.35, hz - R * 0.2))
    if species == 'boar':
        for sg in (-1, 1):
            t = tube([(tip[0] + sg * mr * s * 0.8, tip[1] - 0.02 * s, tip[2] - 0.03 * s), (tip[0] + sg * mr * s * 1.3, tip[1] + 0.03 * s, tip[2] - 0.01 * s), (tip[0] + sg * mr * s * 1.2, tip[1] + 0.09 * s, tip[2] - 0.03 * s)], [0.016 * s, 0.012 * s, 0.004 * s], 5)
            r.add('head', 'stone-horn', t)
        r.add('head', 'stone-fur-black', [cone(0.02 * s, 0.07 * s, (hx, hy + 0.09 * s + R * 0.85, hz - R * 0.1 * k), 4) for k in range(-1, 5)])
    if species == 'badger':
        r.add('head', 'stone-fur-white', limb((hx, hy + 0.09 * s + R * 0.8, hz + R * 0.1), (hx, hy + 0.08 * s, hz + R * 1.0), 0.03 * s, 0.03 * s, 6))
        for sg in (-1, 1):
            r.add('head', 'stone-fur-black', limb((hx + sg * R * 0.45, hy + 0.09 * s + R * 0.6, hz + R * 0.2), (hx + sg * R * 0.4, hy + 0.085 * s, hz + R * 0.95), 0.032 * s, 0.026 * s, 6))
    if species == 'raccoon':
        for sg in (-1, 1):
            r.add('head', 'stone-fur-black', ell((hx + sg * R * 0.5, hy + 0.112 * s, hz + R * 0.7), (R * 0.36, R * 0.22, R * 0.2), 1))
    if species == 'stag':
        for sg in (-1, 1):
            base = Vector((hx + sg * R * 0.4, hy + 0.09 * s + R * 0.8, hz - R * 0.1))
            beam = [base, base + Vector((sg * 0.1, 0.16, -0.04)) * s, base + Vector((sg * 0.2, 0.3, 0.0)) * s, base + Vector((sg * 0.22, 0.46, 0.06)) * s]
            r.add('head', 'stone-horn', tube(beam, [0.02 * s, 0.017 * s, 0.013 * s, 0.006 * s], 5))
            for k, t in enumerate((1, 2)):
                p = beam[t]
                r.add('head', 'stone-horn', tube([p, p + Vector((sg * (0.02 - 0.08 * k), 0.12, 0.1)) * s], [0.013 * s, 0.004 * s], 5))
    if species == 'goat':
        for sg in (-1, 1):
            base = Vector((hx + sg * R * 0.4, hy + 0.09 * s + R * 0.8, hz - R * 0.1))
            pts = [base + Vector((sg * 0.02 * k, 0.12 * math.sin(k * 0.5), -0.05 * k - 0.04 * k * k * 0.3)) * s for k in range(5)]
            r.add('head', 'stone-horn', tube(pts, [0.026 * s, 0.022 * s, 0.017 * s, 0.012 * s, 0.005 * s], 5))
        r.add('head', fur, cone(0.03 * s, -0.12 * s, (tip[0], tip[1] - 0.03 * s, tip[2] - 0.06 * s), 5))
    if species == 'kin':
        for sg in (-1, 1):
            hn = cone(0.022 * s, 0.16 * s, (0, 0, 0), 5)
            turn(hn, 'x', -50)
            r.add('head', 'stone-horn', move(hn, hx + sg * R * 0.5, hy + 0.09 * s + R * 0.7, hz - R * 0.3))
        r.add('head', 'stone-scale-gold', [cone(0.018 * s, 0.06 * s, (hx, hy + 0.09 * s + R * 0.9, hz - R * 0.25 * k), 4) for k in range(4)])
    if species == 'hedgehog':
        rr = tkit.rng('spines')
        sp = []
        for k in range(18 if web() else 60):
            a, b = rr.random() * TAU, rr.random() * 1.2
            d = Vector((math.sin(a) * math.sin(b), math.cos(b), -abs(math.cos(a) * math.sin(b)) - 0.2)).normalized()
            c = cone(0.016 * s, 0.1 * s, (0, 0, 0), 4)
            c.transform(Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4())
            sp.append(move(c, hx + d.x * R * 0.9, hy + 0.09 * s + d.y * R * 0.9, hz + d.z * R * 0.9))
        r.add('head', 'stone-fur-brown', sp)


def biped(name, h=1.72, bulk=1.0, species='human', skin='a', hair='stone-hair', age='young', dress='tunic', cloth='stone-cloth-cream', trim=None,
          hem=None, belt=True, cloak=None, hat=None, eyes_lit=False, apron=None, armour=False, sash=None, tail=None):
    """A townsperson or one of the animal folk. dress: 'tunic' (to the knee), 'robe' (to the ankle),
    'toga' (a robe with the fold over the left shoulder), 'seated' (cloth on the thighs, for sitting)."""
    r = Rig(name)
    J, s = biped_bones(r, h, bulk)
    r.unit = s
    b = bulk
    flesh = SKIN.get(skin, skin) if species == 'human' else HEADS[species][0]
    _head(r, J, s, species, hair, flesh, bulk, age, eyes_lit)
    # torso under the cloth: one form from hips to shoulders, drawn in at the waist
    rings = []
    for y, wx, wz in ((0.9, 0.15, 0.1), (0.98, 0.172, 0.118), (1.08, 0.156, 0.108 * (1.25 if b > 1.15 else 1.0)), (1.2, 0.17, 0.112), (1.33, 0.186, 0.118), (1.42, 0.17, 0.1), (1.47, 0.09, 0.07)):
        rings.append([(wx * s * b * math.sin(TAU * k / 14), y * s, wz * s * b * math.cos(TAU * k / 14)) for k in range(14)])
    r.add('spine', cloth, loft(rings))
    for sg, side in ((-1, 'R'), (1, 'L')):
        sh, el, ha = J['upperarm.' + side], J['forearm.' + side], J['hand.' + side]
        r.add('upperarm.' + side, cloth, [ell(sh, (0.062 * s * b, 0.062 * s, 0.062 * s * b)), limb(sh, (sh[0] + (el[0] - sh[0]) * 0.62, sh[1] + (el[1] - sh[1]) * 0.62, 0), 0.06 * s * b, 0.058 * s * b)])
        r.add('upperarm.' + side, flesh, limb(sh, el, 0.046 * s * b, 0.04 * s * b))
        r.add('forearm.' + side, flesh, limb(el, ha, 0.04 * s * b, 0.03 * s * b))
        r.add('hand.' + side, flesh, [ell((ha[0], ha[1] - 0.045 * s, ha[2] + 0.005 * s), (0.026 * s, 0.05 * s, 0.036 * s)), limb((ha[0] - sg * 0.01 * s, ha[1] - 0.02 * s, ha[2] + 0.03 * s), (ha[0] - sg * 0.02 * s, ha[1] - 0.06 * s, ha[2] + 0.055 * s), 0.013 * s, 0.01 * s, 5)])
        hp, kn, an = J['thigh.' + side], J['shin.' + side], J['foot.' + side]
        thigh_mat = cloth if dress == 'seated' else flesh
        r.add('thigh.' + side, thigh_mat, limb(hp, kn, (0.085 if dress == 'seated' else 0.07) * s * b, (0.07 if dress == 'seated' else 0.052) * s * b))
        r.add('shin.' + side, flesh, limb(kn, an, 0.05 * s * b, 0.034 * s * b))
        foot_mat = 'stone-cloth-brown' if species == 'human' else flesh
        r.add('foot.' + side, foot_mat, [ell((an[0], 0.035 * s, an[2] + 0.055 * s), (0.045 * s, 0.035 * s, 0.11 * s)), ell((an[0], 0.06 * s, an[2] - 0.01 * s), (0.04 * s, 0.05 * s, 0.05 * s), 1)])
        if species == 'human' and not web():                          # sandal straps
            r.add('foot.' + side, 'stone-timber-dark', [lathe([(0.034 * s, 0), (0.04 * s, 0), (0.04 * s, 0.014 * s), (0.034 * s, 0.014 * s)], 8)])
            r.parts[-1] = (r.parts[-1][0], r.parts[-1][1], r.parts[-1][2].at(an[0], 0.11 * s, an[2]))
    # the garment
    hem_y = {'tunic': 0.52, 'robe': 0.1, 'toga': 0.1, 'seated': 0.86}[dress] * s if hem is None else hem * s
    w0 = 0.19 * s * b
    if dress == 'seated':
        r.add('pelvis', cloth, pleated([(w0 * 1.1, 0.86 * s), (w0 * 1.04, 0.96 * s), (w0 * 0.98, 1.06 * s)], 10, 0.05, squash=0.8))
    else:
        flare = 1.0 + 0.5 * (0.98 * s - hem_y) / (0.9 * s)
        prof = [(w0 * flare * 1.04, hem_y), (w0 * flare, hem_y + 0.02 * s), (w0 * (1 + (flare - 1) * 0.5), (hem_y + 0.98 * s) / 2), (w0 * 1.0, 0.98 * s), (w0 * 0.96, 1.08 * s)]
        r.add('pelvis', cloth, pleated(prof, 11, 0.075, squash=0.78))
        if trim:
            r.add('pelvis', trim, pleated([(w0 * flare * 1.05, hem_y - 0.005 * s), (w0 * flare * 1.045, hem_y + 0.05 * s)], 11, 0.075, squash=0.78))
    if belt and dress != 'toga':
        r.add('spine', 'stone-cloth-brown' if not trim else trim, lathe([(0.168 * s * b, 1.04 * s), (0.185 * s * b, 1.04 * s), (0.185 * s * b, 1.085 * s), (0.168 * s * b, 1.085 * s)], 14))
        r.parts[-1] = (r.parts[-1][0], r.parts[-1][1], r.parts[-1][2].xf(np.diag([1, 1, 0.72, 1])))
    if dress == 'toga' or sash:
        mat = sash or cloth
        # the fold from the left shoulder across to the right hip, and its end down the back
        pts = [(0.2 * s * b, 1.44 * s, -0.02 * s), (0.13 * s, 1.38 * s, 0.1 * s), (0.0, 1.2 * s, 0.135 * s * b), (-0.13 * s * b, 1.02 * s, 0.1 * s), (-0.17 * s * b, 0.96 * s, -0.02 * s), (-0.08 * s, 1.1 * s, -0.12 * s), (0.1 * s, 1.34 * s, -0.11 * s), (0.2 * s * b, 1.44 * s, -0.02 * s)]
        band = tube(pts, [0.055 * s] * len(pts), 7)
        r.add('chest', mat, band)
        r.add('upperarm.L', mat, pleated([(0.085 * s, 0.86 * s), (0.08 * s, 1.1 * s), (0.07 * s, 1.4 * s)], 6, 0.12, squash=0.6))
        r.parts[-1] = (r.parts[-1][0], r.parts[-1][1], r.parts[-1][2].at(0.24 * s * b, 0, 0.0))
    if cloak:
        cl = pleated([(0.3 * s * b, 0.2 * s), (0.26 * s * b, 0.7 * s), (0.2 * s * b, 1.3 * s), (0.13 * s * b, 1.46 * s)], 7, 0.07, squash=0.8)
        bmesh.ops.bisect_plane(cl, geom=cl.verts[:] + cl.edges[:] + cl.faces[:], plane_co=(0, 0, 0.03 * s), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.solidify(cl, geom=cl.faces[:], thickness=0.012 * s)
        r.add('chest', cloak, move(cl, 0, 0, -0.04 * s))
        r.add('chest', cloak, lathe([(0.1 * s, 1.43 * s), (0.2 * s * b, 1.4 * s), (0.21 * s * b, 1.44 * s), (0.11 * s, 1.5 * s)], 12))
        r.add('chest', 'stone-gold', ell((0, 1.44 * s, 0.13 * s * b), (0.025 * s, 0.025 * s, 0.012 * s), 1))
    if apron:
        ap = prism([(-0.14 * s * b, 0.5 * s), (0.14 * s * b, 0.5 * s), (0.16 * s * b, 1.05 * s), (0.1 * s, 1.36 * s), (-0.1 * s, 1.36 * s), (-0.16 * s * b, 1.05 * s)], 0.125 * s * b, 0.14 * s * b, 'z')
        r.add('spine', apron, ap)
    if armour:
        bands = []
        for k in range(6):                                           # banded plate over the chest, and shoulder guards
            y = 1.0 * s + 0.075 * s * k
            bands.append(lathe([(0.19 * s * b, y), (0.205 * s * b, y), (0.2 * s * b, y + 0.07 * s), (0.185 * s * b, y + 0.07 * s)], 14))
        g = geo(join(*bands)).xf(np.diag([1, 1, 0.74, 1]))
        r.add('chest', 'stone-iron', g)
        for sg, side in ((-1, 'R'), (1, 'L')):
            sh = J['upperarm.' + side]
            r.add('upperarm.' + side, 'stone-iron', [ell((sh[0] + sg * 0.01 * s, sh[1] + 0.01 * s - 0.035 * s * k, 0), (0.085 * s, 0.04 * s, 0.085 * s), 1) for k in range(3)])
        r.add('pelvis', 'stone-cloth-brown', [block(-0.17 * s + 0.07 * s * k, -0.17 * s + 0.07 * s * k + 0.055 * s, 0.66 * s, 0.98 * s, 0.11 * s, 0.125 * s, bevel=0.004) for k in range(5)])
    hx, hy, hz = J['head']
    if hat == 'helmet':
        r.add('head', 'stone-bronze', [ell((hx, hy + 0.115 * s, hz - 0.005 * s), (0.105 * s, 0.1 * s, 0.115 * s)), lathe([(0.1 * s, hy + 0.07 * s), (0.13 * s, hy + 0.05 * s), (0.13 * s, hy + 0.062 * s), (0.1 * s, hy + 0.085 * s)], 14)])
        crest = prism([(-0.13 * s, 0), (0.12 * s, 0), (0.14 * s, 0.08 * s), (0.05 * s, 0.13 * s), (-0.1 * s, 0.12 * s), (-0.16 * s, 0.05 * s)], -0.015 * s, 0.015 * s, 'x')
        r.add('head', 'stone-cloth-red', move(crest, hx, hy + 0.2 * s, hz))
        for sg in (-1, 1):
            r.add('head', 'stone-bronze', block(hx + sg * 0.085 * s - 0.012 * s, hx + sg * 0.085 * s + 0.012 * s, hy + 0.0 * s, hy + 0.09 * s, hz + 0.0 * s, hz + 0.07 * s, bevel=0.006))
    elif hat == 'point':                                              # a soft pointed hat with a brim
        hatm = cloak or cloth
        r.add('head', hatm, [lathe([(0, hy + 0.15 * s), (0.2 * s, hy + 0.15 * s), (0.2 * s, hy + 0.165 * s), (0.1 * s, hy + 0.19 * s), (0.07 * s, hy + 0.32 * s), (0.035 * s, hy + 0.46 * s), (0, hy + 0.56 * s)], 12)])
        tipb = ball(0.03 * s, (0.05 * s, hy + 0.57 * s, -0.04 * s), 1)
        r.add('head', 'stone-gold', tipb)
    elif hat == 'straw':
        r.add('head', 'stone-thatch', lathe([(0, hy + 0.16 * s), (0.24 * s, hy + 0.15 * s), (0.24 * s, hy + 0.165 * s), (0.11 * s, hy + 0.19 * s), (0.09 * s, hy + 0.25 * s), (0, hy + 0.27 * s)], 14))
    elif hat == 'cap':                                                # the baker's cap
        r.add('head', 'stone-cloth-cream', [ell((hx, hy + 0.2 * s, hz - 0.01 * s), (0.11 * s, 0.07 * s, 0.11 * s)), lathe([(0.088 * s, hy + 0.14 * s), (0.1 * s, hy + 0.14 * s), (0.1 * s, hy + 0.18 * s), (0.088 * s, hy + 0.18 * s)], 12)])
    elif hat == 'wreath':
        r.add('head', 'stone-leaf-box', lathe([(0.088 * s, hy + 0.15 * s), (0.11 * s, hy + 0.15 * s), (0.11 * s, hy + 0.18 * s), (0.088 * s, hy + 0.18 * s)], 12))
    elif hat == 'hood':
        r.add('head', cloak or cloth, [ell((hx, hy + 0.1 * s, hz - 0.03 * s), (0.115 * s, 0.13 * s, 0.12 * s)), cone(0.07 * s, 0.14 * s, (hx, hy + 0.2 * s, hz - 0.1 * s), 6)])
    elif hat == 'veil':
        v = pleated([(0.16 * s, 1.2 * s), (0.125 * s, 1.5 * s), (0.105 * s, hy + 0.17 * s), (0.04 * s, hy + 0.215 * s)], 6, 0.05, squash=0.95)
        bmesh.ops.bisect_plane(v, geom=v.verts[:] + v.edges[:] + v.faces[:], plane_co=(0, 0, 0.045 * s), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.solidify(v, geom=v.faces[:], thickness=0.01 * s)
        r.add('head', cloak or cloth, v)
    # tails
    tl = tail or {'cat': 'thin', 'mouse': 'thin', 'fox': 'brush', 'raccoon': 'ring', 'kin': 'scale', 'boar': 'curl', 'badger': 'stub', 'bear': 'stub', 'stag': 'stub', 'goat': 'stub'}.get(species)
    if tl:
        t0, t1 = Vector((0, 0.95 * s, -0.11 * s * b)), Vector((0, 0.8 * s, -0.36 * s))
        if tl == 'thin':
            r.add('tail', flesh, limb(t0, t1, 0.022 * s, 0.018 * s, 6))
            r.add('tail2', flesh, tube([t1, t1 + Vector((0.02, -0.18, -0.14)) * s, t1 + Vector((0.08, -0.2, -0.3)) * s, t1 + Vector((0.14, -0.1, -0.4)) * s], [0.018 * s, 0.015 * s, 0.011 * s, 0.005 * s], 6))
        elif tl in ('brush', 'ring'):
            r.add('tail', flesh, limb(t0, t1, 0.04 * s, 0.07 * s, 7))
            e = t1 + Vector((0, -0.22, -0.26)) * s
            r.add('tail2', flesh, limb(t1, e, 0.08 * s, 0.07 * s, 7))
            r.add('tail2', 'stone-fur-white' if tl == 'brush' else 'stone-fur-black', ell(e + Vector((0, -0.03, -0.05)) * s, (0.06 * s, 0.07 * s, 0.09 * s)))
            if tl == 'ring':
                for k in range(3):
                    p = t1.lerp(e, 0.2 + 0.3 * k)
                    rg = lathe([(0.07 * s, -0.02 * s), (0.082 * s, -0.02 * s), (0.082 * s, 0.02 * s), (0.07 * s, 0.02 * s)], 8)
                    turn(rg, 'x', 50)
                    r.add('tail2', 'stone-fur-black', move(rg, p.x, p.y, p.z))
        elif tl == 'scale':
            r.add('tail', flesh, limb(t0, t1, 0.08 * s, 0.06 * s, 7))
            pts = [t1, t1 + Vector((0, -0.3, -0.2)) * s, t1 + Vector((0.1, -0.55, -0.42)) * s, t1 + Vector((0.3, -0.68, -0.5)) * s]
            r.add('tail2', flesh, tube(pts, [0.06 * s, 0.045 * s, 0.028 * s, 0.008 * s], 7))
        elif tl == 'curl':
            r.add('tail', flesh, tube([t0, t0 + Vector((0, 0.02, -0.08)) * s, t0 + Vector((0.03, 0.07, -0.1)) * s, t0 + Vector((0.0, 0.1, -0.07)) * s], 0.012 * s, 5))
        else:
            r.add('tail', flesh, ell(t0 + Vector((0, 0, -0.03 * s)), (0.04 * s, 0.04 * s, 0.05 * s), 1))
    return r


# Poses for the biped: bone rotations in degrees. Arms hang in the bind pose.
def P(**kw):
    return {k.replace('_', '.'): v for k, v in kw.items()}


STAND = P(upperarm_L=(4, 0, 4), upperarm_R=(-6, 0, -4), forearm_L=(-12, 0, 0), forearm_R=(-18, 0, 0), head=(2, 8, 0))
TALK = P(upperarm_R=(-38, 0, -12), forearm_R=(-70, 0, 0), upperarm_L=(6, 0, 6), forearm_L=(-25, 0, 0), head=(0, -14, 0), spine=(3, -6, 0))
POINT = P(upperarm_R=(-82, 0, -18), forearm_R=(-12, 0, 0), upperarm_L=(8, 0, 6), forearm_L=(-30, 0, 0), head=(-4, -10, 0), spine=(0, -8, 0))
WAVE = P(upperarm_R=(-160, 0, -20), forearm_R=(-30, 0, 0), upperarm_L=(10, 0, 8), head=(-6, 0, 0))
HOLD = P(upperarm_L=(-40, 0, 6), forearm_L=(-70, 0, 0), upperarm_R=(-40, 0, -6), forearm_R=(-70, 0, 0), head=(12, 0, 0))
WALK = P(thigh_L=(-24, 0, 0), shin_L=(22, 0, 0), thigh_R=(20, 0, 0), shin_R=(14, 0, 0), upperarm_L=(22, 0, 4), forearm_L=(-20, 0, 0), upperarm_R=(-22, 0, -4), forearm_R=(-28, 0, 0), spine=(4, 0, 0))
RUN = P(thigh_L=(-52, 0, 0), shin_L=(60, 0, 0), thigh_R=(34, 0, 0), shin_R=(40, 0, 0), upperarm_L=(46, 0, 6), forearm_L=(-70, 0, 0), upperarm_R=(-52, 0, -6), forearm_R=(-80, 0, 0), spine=(12, 0, 0), head=(-8, 0, 0))
SIT = P(thigh_L=(-86, 0, 6), shin_L=(84, 0, 0), thigh_R=(-86, 0, -6), shin_R=(84, 0, 0), upperarm_L=(-34, 0, 8), forearm_L=(-60, 0, 0), upperarm_R=(-34, 0, -8), forearm_R=(-60, 0, 0), spine=(8, 0, 0), head=(8, 0, 0))
SIT_PLAY = P(thigh_L=(-86, 0, 6), shin_L=(84, 0, 0), thigh_R=(-86, 0, -6), shin_R=(84, 0, 0), upperarm_R=(-62, 0, -4), forearm_R=(-40, 0, 0), upperarm_L=(-30, 0, 8), forearm_L=(-70, 0, 0), spine=(14, 0, 0), head=(14, 0, 0))
STRIKE = P(upperarm_R=(-150, 0, -14), forearm_R=(-50, 0, 0), upperarm_L=(-40, 0, 10), forearm_L=(-50, 0, 0), spine=(-6, -12, 0), head=(14, 0, 0), thigh_L=(-14, 0, 0), shin_L=(10, 0, 0))
STAFF = P(upperarm_R=(-58, 0, -10), forearm_R=(-78, 0, 0), upperarm_L=(8, 0, 6), forearm_L=(-16, 0, 0), head=(0, 14, 0))
GUARD = P(upperarm_R=(-44, 0, -8), forearm_R=(-96, 0, 0), upperarm_L=(-18, 0, 12), forearm_L=(-74, 0, 0))
LYRE = P(upperarm_L=(-40, 0, 14), forearm_L=(-88, 0, 0), upperarm_R=(-50, 0, -18), forearm_R=(-70, -30, 0), head=(10, 14, 0), thigh_L=(-80, 0, 8), shin_L=(78, 0, 0), thigh_R=(-70, 0, -8), shin_R=(60, 0, 0))
BOW = P(spine=(26, 0, 0), chest=(16, 0, 0), head=(14, 0, 0), upperarm_L=(-34, 0, 8), forearm_L=(-40, 0, 0), upperarm_R=(-34, 0, -8), forearm_R=(-40, 0, 0))
CAST_SPELL = P(upperarm_R=(-140, 0, -30), forearm_R=(-24, 0, 0), upperarm_L=(-110, 0, 34), forearm_L=(-30, 0, 0), head=(-12, 0, 0), spine=(-6, 0, 0))
WATER = P(upperarm_R=(-50, 0, -6), forearm_R=(-50, 0, 0), upperarm_L=(-40, 0, 6), forearm_L=(-60, 0, 0), spine=(16, 0, 0), head=(18, 0, 0))


# ---------------------------------------------------------------------------------------------
# The quadruped

def quadruped(name, kind='dog', coat='stone-fur-tan', size=1.0):
    """dog, sheep, donkey, cat, lizard: one skeleton, proportions and trimmings by kind. Faces +z."""
    K = {
        #          length  height  barrel  neck len  head   leg r  tail
        'dog':    (0.62, 0.52, 0.14, 0.2, 0.1, 0.032, 'whip'),
        'sheep':  (0.72, 0.5, 0.24, 0.14, 0.09, 0.03, 'stub'),
        'donkey': (1.1, 0.95, 0.24, 0.42, 0.13, 0.045, 'tuft'),
        'cat':    (0.34, 0.24, 0.075, 0.07, 0.06, 0.017, 'whip'),
        'lizard': (1.5, 0.55, 0.3, 0.3, 0.16, 0.07, 'thick'),
    }[kind]
    L, H, B, NL, HR, LR, tail = [v * size if isinstance(v, float) else v for v in K]
    r = Rig(name)
    r.unit = size
    r.bone('body', None, (0, H, 0))
    r.bone('neck', 'body', (0, H + B * 0.3, L * 0.42))
    neck_top = Vector((0, H + B * 0.3 + NL * (0.75 if kind != 'lizard' else 0.2), L * 0.42 + NL * (0.6 if kind != 'lizard' else 1.0)))
    r.bone('head', 'neck', neck_top)
    r.bone('tail', 'body', (0, H + B * 0.2, -L * 0.5))
    for sg, side in ((-1, 'R'), (1, 'L')):
        for fz, nm in ((L * 0.36, 'fore'), (-L * 0.36, 'hind')):
            sp = B * (1.25 if kind == 'lizard' else 0.62)
            r.bone('%s.%s' % (nm, side), 'body', (sg * sp, H - B * 0.2, fz))
            r.bone('%s-low.%s' % (nm, side), '%s.%s' % (nm, side), (sg * sp * (1.5 if kind == 'lizard' else 1.0), (H - B * 0.2) * 0.5, fz + (0.02 if nm == 'fore' else -0.05) * size))
            r.bone('%s-paw.%s' % (nm, side), '%s-low.%s' % (nm, side), (sg * sp * (1.6 if kind == 'lizard' else 1.0), LR * 0.9, fz))
    wool = coat
    # body
    if kind == 'sheep':
        rr = tkit.rng(name)
        import flora
        pts = [((rr.random() - 0.5) * B * 1.0, H + (rr.random() - 0.3) * B * 0.7, (rr.random() - 0.5) * L * 0.95, B * (0.6 + 0.3 * rr.random()), 0.95) for _ in range(5 if web() else 13)]
        r.add('body', wool, flora.clump(pts, 2, 0.1, 3.0, 4))
        r.add('body', wool, ell((0, H, 0), (B * 0.95, B * 0.9, L * 0.52)))
    else:
        r.add('body', coat, [ell((0, H + B * 0.05, L * 0.2), (B * 1.0, B * 1.05, L * 0.34)), ell((0, H, -L * 0.2), (B * 0.92, B * 0.95, L * 0.34)), ell((0, H - B * 0.02, 0), (B * 0.9, B * 0.9, L * 0.4))])
    if kind == 'lizard':
        r.add('body', 'stone-scale-gold', ell((0, H - B * 0.25, 0), (B * 0.85, B * 0.7, L * 0.48)))
        r.add('body', 'stone-horn', [cone(0.04 * size, 0.16 * size, (0, H + B * 0.9, L * (0.4 - 0.11 * k)), 4) for k in range(8)])
    # neck and head
    face = 'stone-fur-black' if kind == 'sheep' else coat
    r.add('neck', coat, limb((0, H + B * 0.2, L * 0.38), neck_top, B * 0.7, HR * 0.9))
    hc = neck_top + Vector((0, HR * 0.2, HR * 0.5))
    r.add('head', face, ell(hc, (HR * 0.85, HR * 0.9, HR * 1.05)))
    mz = HR * (1.9 if kind in ('dog', 'donkey', 'lizard') else 1.1)
    tip = hc + Vector((0, -HR * 0.35, mz))
    r.add('head', 'stone-fur-white' if kind in ('dog', 'donkey') else face, limb(hc + Vector((0, -HR * 0.15, HR * 0.5)), tip, HR * 0.6, HR * (0.42 if kind != 'lizard' else 0.5)))
    r.add('head', 'stone-fur-black', ell(tip + Vector((0, HR * 0.08, HR * 0.3)), (HR * 0.2, HR * 0.16, HR * 0.16), 1))
    for sg in (-1, 1):
        r.add('head', 'lit-eye' if kind == 'lizard' else 'stone-eye', ell(hc + Vector((sg * HR * 0.62, HR * 0.3, HR * 0.55)), (HR * 0.14, HR * 0.16, HR * 0.14), 1))
        if kind == 'dog':
            e = ell((0, 0, 0), (HR * 0.3, HR * 0.6, HR * 0.14), 1)
            turn(e, 'z', sg * 18)
            r.add('head', coat, move(e, hc.x + sg * HR * 0.8, hc.y + HR * 0.25, hc.z - HR * 0.1))
        elif kind == 'donkey':
            e = ell((0, 0, 0), (HR * 0.22, HR * 1.0, HR * 0.14), 1)
            turn(e, 'z', -sg * 14)
            r.add('head', coat, move(e, hc.x + sg * HR * 0.45, hc.y + HR * 1.5, hc.z - HR * 0.3))
        elif kind == 'cat':
            e = prism([(-HR * 0.38, 0), (HR * 0.38, 0), (0, HR * 0.8)], -HR * 0.07, HR * 0.07, 'z')
            r.add('head', coat, move(e, hc.x + sg * HR * 0.5, hc.y + HR * 0.6, hc.z - HR * 0.1))
        elif kind == 'sheep':
            e = ell((0, 0, 0), (HR * 0.5, HR * 0.18, HR * 0.14), 1)
            r.add('head', face, move(e, hc.x + sg * HR * 1.1, hc.y + HR * 0.3, hc.z - HR * 0.2))
        elif kind == 'lizard':
            hn = cone(HR * 0.16, HR * 0.9, (0, 0, 0), 5)
            turn(hn, 'x', -60)
            r.add('head', 'stone-horn', move(hn, hc.x + sg * HR * 0.5, hc.y + HR * 0.6, hc.z - HR * 0.5))
    if kind == 'donkey':
        r.add('neck', 'stone-fur-black', [ell(Vector((0, H + B * 0.9, L * 0.4)).lerp(neck_top + Vector((0, HR, -HR * 0.2)), k / 5), (0.02 * size, 0.07 * size, 0.06 * size), 1) for k in range(6)])
    if kind == 'sheep':
        r.add('head', wool, ell(hc + Vector((0, HR * 0.6, -HR * 0.4)), (HR * 0.8, HR * 0.6, HR * 0.7)))
    # legs
    for side in 'LR':
        for nm in ('fore', 'hind'):
            a, b, c = r.bones['%s.%s' % (nm, side)][1], r.bones['%s-low.%s' % (nm, side)][1], r.bones['%s-paw.%s' % (nm, side)][1]
            leg_mat = 'stone-fur-black' if kind == 'sheep' else coat
            r.add('%s.%s' % (nm, side), coat if kind != 'sheep' else leg_mat, limb(a, b, LR * (1.6 if nm == 'hind' else 1.35), LR * 1.05))
            r.add('%s-low.%s' % (nm, side), leg_mat, limb(b, c, LR, LR * 0.8))
            r.add('%s-paw.%s' % (nm, side), 'stone-fur-black' if kind in ('donkey', 'sheep') else leg_mat, ell(c + Vector((0, -LR * 0.3, LR * 0.5)), (LR * 1.0, LR * 0.7, LR * 1.5), 1))
    t0 = Vector((0, H + B * 0.25, -L * 0.48))
    if tail == 'whip':
        r.add('tail', coat, tube([t0, t0 + Vector((0, 0.5, -0.5)) * L * 0.3, t0 + Vector((0, 1.3, -0.6)) * L * 0.3, t0 + Vector((0, 1.9, -0.2)) * L * 0.3], [LR * 0.9, LR * 0.75, LR * 0.55, LR * 0.25], 6))
    elif tail == 'stub':
        r.add('tail', coat, ell(t0 + Vector((0, -B * 0.2, -B * 0.1)), (B * 0.3, B * 0.4, B * 0.3), 1))
    elif tail == 'tuft':
        e = t0 + Vector((0, -H * 0.45, -0.1 * size))
        r.add('tail', coat, tube([t0, e], [LR * 0.7, LR * 0.4], 6))
        r.add('tail', 'stone-fur-black', ell(e + Vector((0, -0.06 * size, 0)), (LR * 0.9, LR * 2.2, LR * 0.9), 1))
    else:
        r.add('tail', coat, tube([t0, t0 + Vector((0.1, -0.5, -1.4)) * B, t0 + Vector((0.5, -0.8, -2.8)) * B, t0 + Vector((1.2, -0.85, -3.6)) * B], [B * 0.75, B * 0.5, B * 0.28, B * 0.06], 8))
    return r


Q_STAND = {'head': (-6, 18, 0), 'tail': (-20, 0, 0)}
Q_LOOK_UP = {'neck': (-22, 0, 0), 'head': (-24, 0, 10), 'tail': (-30, 0, 0)}
Q_TROT = {'fore.L': (-28, 0, 0), 'fore-low.L': (30, 0, 0), 'fore.R': (22, 0, 0), 'hind.L': (20, 0, 0), 'hind.R': (-24, 0, 0), 'hind-low.R': (26, 0, 0), 'head': (-8, 0, 0), 'tail': (-40, 0, 0)}
Q_LOOK_BACK = dict(Q_TROT, neck=(0, 70, 0), head=(0, 60, 0))
Q_GRAZE = {'neck': (58, 0, 0), 'head': (26, 0, 0)}
Q_SIT = {'hind.L': (-70, 0, 0), 'hind-low.L': (110, 0, 0), 'hind.R': (-70, 0, 0), 'hind-low.R': (110, 0, 0), 'body': (-32, 0, 0), 'neck': (20, 0, 0), 'head': (16, 0, 0), 'fore.L': (30, 0, 0), 'fore.R': (30, 0, 0), 'tail': (40, 0, 0)}
Q_PULL = {'fore.L': (-20, 0, 0), 'fore-low.L': (16, 0, 0), 'fore.R': (16, 0, 0), 'hind.L': (16, 0, 0), 'hind.R': (-18, 0, 0), 'hind-low.R': (16, 0, 0), 'neck': (24, 0, 0), 'head': (-10, 0, 0)}


# ---------------------------------------------------------------------------------------------
# The dragon

def dragon(name, size=1.0, hide='stone-scale-teal', belly='stone-scale-gold', membrane='stone-membrane', horns=2, eyes='lit-eye', detail=1.0):
    """A dragon about 1.2 m from chest to rump at size 1: long neck, horned head, four legs, two
    wings of three fingers, a tail with a blade. Every size in the town is this rig scaled."""
    r = Rig(name)
    r.unit = size
    s = size
    V = lambda x, y, z: Vector((x * s, y * s, z * s))                # noqa: E731
    r.bone('body', None, V(0, 0.62, 0))
    neck = [V(0, 0.74, 0.42), V(0, 0.98, 0.62), V(0, 1.2, 0.74), V(0, 1.38, 0.86)]
    prev = 'body'
    for k, p in enumerate(neck):
        r.bone('neck%d' % k, prev, p)
        prev = 'neck%d' % k
    r.bone('head', prev, V(0, 1.44, 0.94))
    r.bone('jaw', 'head', V(0, 1.4, 0.98))
    tailp = [V(0, 0.62, -0.5), V(0, 0.52, -0.9), V(0, 0.4, -1.3), V(0, 0.3, -1.7), V(0, 0.24, -2.1)]
    prev = 'body'
    for k, p in enumerate(tailp):
        r.bone('tail%d' % k, prev, p)
        prev = 'tail%d' % k
    for sg, side in ((-1, 'R'), (1, 'L')):
        for nm, z, y in (('fore', 0.34, 0.56), ('hind', -0.36, 0.58)):
            r.bone('%s.%s' % (nm, side), 'body', V(sg * 0.2, y, z))
            r.bone('%s-low.%s' % (nm, side), '%s.%s' % (nm, side), V(sg * 0.3, 0.28, z + (0.06 if nm == 'fore' else -0.1)))
            r.bone('%s-paw.%s' % (nm, side), '%s-low.%s' % (nm, side), V(sg * 0.32, 0.05, z + (0.02 if nm == 'fore' else 0.04)))
        r.bone('wing.' + side, 'body', V(sg * 0.14, 0.86, 0.22))
        r.bone('wing-fore.' + side, 'wing.' + side, V(sg * 0.7, 1.3, 0.1))
        r.bone('wing-hand.' + side, 'wing-fore.' + side, V(sg * 1.5, 1.05, 0.0))
    # body: chest deep, waist drawn in
    r.add('body', hide, [ell(V(0, 0.66, 0.24), (0.26 * s, 0.27 * s, 0.34 * s)), ell(V(0, 0.62, -0.12), (0.21 * s, 0.21 * s, 0.34 * s)), ell(V(0, 0.62, -0.42), (0.2 * s, 0.2 * s, 0.26 * s))])
    r.add('body', belly, [ell(V(0, 0.52, 0.2), (0.2 * s, 0.17 * s, 0.3 * s)), ell(V(0, 0.5, -0.2), (0.16 * s, 0.13 * s, 0.34 * s))])
    pts = [V(0, 0.66, 0.36)] + neck + [V(0, 1.44, 0.94)]
    rad = [0.2, 0.15, 0.115, 0.095, 0.085, 0.08]
    for k in range(len(neck)):
        bone = 'body' if k == 0 else 'neck%d' % (k - 1)
        r.add(bone if k else 'neck0', hide, limb(pts[k], pts[k + 1], rad[k] * s, rad[k + 1] * s))
    r.add('neck3', hide, limb(pts[4], pts[5], rad[4] * s, rad[5] * s))
    # the plates down the neck's throat, and the spines down the back
    spines = []
    spine_pts = [V(0, 1.5, 0.84), V(0, 1.32, 0.7), V(0, 1.1, 0.58), V(0, 0.92, 0.42), V(0, 0.92, 0.2), V(0, 0.86, -0.05), V(0, 0.82, -0.3), V(0, 0.78, -0.55)]
    for k, p in enumerate(spine_pts):
        c = cone(0.03 * s, (0.13 - 0.006 * k) * s, (0, 0, 0), 4)
        turn(c, 'x', -24 if k < 4 else -10)
        bone = 'neck%d' % (3 - k) if k < 4 else 'body'
        r.add(bone, 'stone-horn', move(c, p.x, p.y, p.z))
    # head: skull, long snout, brow ridges, horns, jaw
    hc = V(0, 1.47, 0.98)
    r.add('head', hide, [ell(hc, (0.1 * s, 0.095 * s, 0.12 * s)), limb(hc + V(0, -0.01, 0.06), hc + V(0, -0.045, 0.3), 0.075 * s, 0.05 * s)])
    r.add('head', hide, [ell(hc + V(sg * 0.035, -0.035, 0.33), (0.016 * s, 0.014 * s, 0.02 * s), 1) for sg in (-1, 1)])
    r.add('jaw', belly, limb(hc + V(0, -0.07, 0.02), hc + V(0, -0.085, 0.27), 0.06 * s, 0.035 * s))
    teeth = []
    if not web():
        for k in range(5):
            for sg in (-1, 1):
                teeth.append(cone(0.008 * s, -0.03 * s, (hc.x + sg * (0.045 - 0.004 * k) * s, hc.y - 0.055 * s, hc.z + (0.1 + 0.045 * k) * s), 4))
        r.add('head', 'stone-horn', teeth)
    for sg in (-1, 1):
        r.add('head', eyes, ell(hc + V(sg * 0.078, 0.03, 0.07), (0.02 * s, 0.022 * s, 0.03 * s), 1))
        r.add('head', hide, limb(hc + V(sg * 0.07, 0.065, 0.0), hc + V(sg * 0.075, 0.05, 0.14), 0.026 * s, 0.018 * s, 6))
        for k in range(horns):
            base = hc + V(sg * (0.055 + 0.03 * k), 0.06 - 0.04 * k, -0.07)
            hp = [base, base + V(sg * 0.03, 0.06, -0.1) * (1 - 0.3 * k), base + V(sg * 0.04, 0.16, -0.2) * (1 - 0.3 * k), base + V(sg * 0.02, 0.28, -0.26) * (1 - 0.3 * k)]
            r.add('head', 'stone-horn', tube(hp, [0.026 * s, 0.022 * s, 0.014 * s, 0.004 * s], 6))
        fr = prism([(0, 0), (0.1 * s, 0.02 * s), (0.13 * s, 0.1 * s), (0.06 * s, 0.07 * s), (0.08 * s, 0.15 * s), (0, 0.1 * s)], -0.006 * s, 0.006 * s, 'x')
        turn(fr, 'y', sg * 150)
        r.add('head', membrane, move(fr, hc.x + sg * 0.09 * s, hc.y - 0.06 * s, hc.z - 0.02 * s))
    # legs
    for side in 'LR':
        for nm in ('fore', 'hind'):
            a, b, c = r.bones['%s.%s' % (nm, side)][1], r.bones['%s-low.%s' % (nm, side)][1], r.bones['%s-paw.%s' % (nm, side)][1]
            r.add('%s.%s' % (nm, side), hide, limb(a, b, (0.11 if nm == 'hind' else 0.09) * s, 0.06 * s))
            r.add('%s-low.%s' % (nm, side), hide, limb(b, c, 0.055 * s, 0.04 * s))
            r.add('%s-paw.%s' % (nm, side), hide, ell(c + V(0, -0.01, 0.06), (0.06 * s, 0.04 * s, 0.09 * s), 1))
            claws = []
            for k in (-1, 0, 1):
                cl = cone(0.014 * s, 0.07 * s, (0, 0, 0), 4)
                turn(cl, 'x', 110)
                claws.append(move(cl, c.x + k * 0.035 * s, c.y, c.z + 0.13 * s))
            r.add('%s-paw.%s' % (nm, side), 'stone-horn', claws)
    # tail
    tp = [V(0, 0.62, -0.42)] + tailp[1:] + [V(0, 0.22, -2.45)]
    tr = [0.19, 0.14, 0.1, 0.07, 0.045, 0.02]
    for k in range(5):
        r.add('tail%d' % k, hide, limb(tp[k], tp[k + 1], tr[k] * s, tr[k + 1] * s))
        if k < 4:
            c = cone(0.022 * s, 0.09 * s, (0, 0, 0), 4)
            turn(c, 'x', -20)
            r.add('tail%d' % k, 'stone-horn', move(c, tp[k + 1].x, tp[k + 1].y + tr[k + 1] * s * 0.8, tp[k + 1].z))
    blade = prism([(0, 0), (0.12 * s, -0.16 * s), (0, -0.42 * s), (-0.12 * s, -0.16 * s)], -0.012 * s, 0.012 * s, 'y')
    r.add('tail4', 'stone-horn', move(blade, 0, 0.22 * s, -2.42 * s))
    # wings: arm, forearm, three fingers and a strut, membrane between
    for sg, side in ((-1, 'R'), (1, 'L')):
        sh, el, wr = r.bones['wing.' + side][1], r.bones['wing-fore.' + side][1], r.bones['wing-hand.' + side][1]
        r.add('wing.' + side, hide, limb(sh, el, 0.055 * s, 0.04 * s))
        r.add('wing-fore.' + side, hide, limb(el, wr, 0.038 * s, 0.028 * s))
        tips = [wr + V(sg * 1.0, 0.25, -0.2), wr + V(sg * 0.75, -0.25, -1.0), wr + V(sg * 0.25, -0.5, -1.45)]
        for tpv in tips:
            r.add('wing-hand.' + side, hide, tube([wr, wr.lerp(tpv, 0.5) + V(0, 0.06, 0), tpv], [0.026 * s, 0.018 * s, 0.006 * s], 5))
        cl = cone(0.018 * s, 0.1 * s, (0, 0, 0), 4)
        r.add('wing-hand.' + side, 'stone-horn', move(cl, wr.x, wr.y + 0.02 * s, wr.z + 0.02 * s))
        root = V(sg * 0.16, 0.74, -0.3)

        def sheet(pts, bone, sag=0.0):
            """A membrane fan from pts[0] round the others, scalloped between the fingers."""
            bm = bmesh.new()
            n = 2 if web() else 5
            c0 = bm.verts.new(pts[0])
            rim = []
            for a, b in zip(pts[1:], pts[2:]):
                for i in range(n):
                    t = i / n
                    p = a.lerp(b, t)
                    dip = math.sin(math.pi * t) * 0.14
                    p = p.lerp(pts[0], dip) + V(0, -sag * math.sin(math.pi * t), 0)
                    rim.append(bm.verts.new(p))
            rim.append(bm.verts.new(pts[-1]))
            for a, b in zip(rim, rim[1:]):
                bm.faces.new((c0, a, b))
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008 * s)
            r.add(bone, membrane, bm)
        sheet([wr] + tips, 'wing-hand.' + side, 0.03 * s)
        sheet([el, wr, tips[2], root], 'wing-fore.' + side, 0.03 * s)
        sheet([sh, el, root], 'wing.' + side)
    return r


def wing_pose(fold=0.0, lift=0.0, sweep=0.0):
    """Wings from spread (fold 0) to folded along the back (fold 1); lift raises them."""
    out = {}
    for sg, side in ((-1, 'R'), (1, 'L')):
        out['wing.' + side] = (0, sg * (-sweep - 50 * fold), sg * (lift + 30 * fold))
        out['wing-fore.' + side] = (0, sg * (110 * fold), sg * (-30 * fold))
        out['wing-hand.' + side] = (0, sg * (-150 * fold), sg * (10 * fold))
    return out


D_STAND = dict(wing_pose(0.82, 8), neck0=(-6, 0, 0), neck2=(10, 0, 0), head=(14, 0, 0), tail1=(0, 18, 0), tail2=(0, 22, 0), tail3=(0, 24, 0))
D_ALERT = dict(wing_pose(0.45, 22), neck0=(-14, 0, 0), neck1=(-10, 0, 0), head=(18, 20, 0), jaw=(14, 0, 0), tail1=(-8, -16, 0), tail2=(-10, -20, 0), tail3=(-8, -20, 0))
D_SLEEP = dict(wing_pose(0.95, -4), neck0=(52, 30, 0), neck1=(26, 34, 0), neck2=(10, 30, 0), neck3=(0, 22, 0), head=(-8, 20, 0), tail0=(0, -40, 0), tail1=(0, -44, 0), tail2=(0, -44, 0), tail3=(0, -40, 0), tail4=(0, -30, 0))
D_SLEEP.update({'fore.L': (-58, 0, 0), 'fore-low.L': (60, 0, 0), 'fore.R': (-58, 0, 0), 'fore-low.R': (60, 0, 0), 'hind.L': (-50, 0, 0), 'hind-low.L': (96, 0, 0), 'hind.R': (-50, 0, 0), 'hind-low.R': (96, 0, 0)})
D_PERCH = dict(wing_pose(0.3, 34), neck0=(-20, 0, 0), neck1=(-16, 0, 0), neck2=(8, 0, 0), head=(24, -24, 0), jaw=(10, 0, 0), tail0=(24, 0, 0), tail1=(16, 14, 0), tail2=(10, 18, 0), tail3=(0, 18, 0))
D_LOOM = dict(wing_pose(0.22, 46), neck0=(-36, 0, 0), neck1=(-26, 0, 0), neck2=(-4, 0, 0), neck3=(10, 0, 0), head=(34, -14, 0), jaw=(12, 0, 0), tail0=(20, 0, 0), tail1=(14, 16, 0), tail2=(8, 20, 0), tail3=(0, 20, 0))
D_FLY = dict(wing_pose(0.0, 16, 8), neck0=(30, 0, 0), neck1=(22, 0, 0), neck2=(10, 0, 0), neck3=(4, 0, 0), head=(4, 0, 0), jaw=(8, 0, 0), tail0=(-16, 0, 0), tail1=(-8, 6, 0), tail2=(0, 8, 0),
             **{'fore.L': (40, 0, 0), 'fore-low.L': (60, 0, 0), 'fore.R': (40, 0, 0), 'fore-low.R': (60, 0, 0), 'hind.L': (60, 0, 0), 'hind-low.L': (30, 0, 0), 'hind.R': (60, 0, 0), 'hind-low.R': (30, 0, 0)})
D_TROT = dict(wing_pose(0.55, 26), **{'fore.L': (-26, 0, 0), 'fore-low.L': (28, 0, 0), 'fore.R': (20, 0, 0), 'hind.L': (20, 0, 0), 'hind.R': (-22, 0, 0), 'hind-low.R': (24, 0, 0)}, neck0=(-8, 0, 0), head=(10, 0, 0), tail1=(0, 14, 0), tail2=(0, 18, 0))
D_LOOK_BACK = dict(D_TROT, neck0=(0, 40, 0), neck1=(0, 40, 0), neck2=(0, 40, 0), head=(6, 40, 0))


# ---------------------------------------------------------------------------------------------
# The bird

def bird(name, kind='eagle', size=1.0):
    """eagle, pigeon, crow, bat: body, head, two wings of two bones, tail, feet. Faces +z."""
    K = {'eagle': (0.42, 1.05, 'stone-feather', 'stone-fur-white', 'stone-beak'), 'pigeon': (0.16, 0.3, 'stone-fur-grey', 'stone-fur-grey', 'stone-iron'),
         'crow': (0.2, 0.44, 'stone-fur-black', 'stone-fur-black', 'stone-iron'), 'bat': (0.1, 0.34, 'stone-fur-black', 'stone-fur-black', 'stone-fur-black')}[kind]
    L, span, coat, head_m, beak_m = K
    L, span = L * size, span * size
    r = Rig(name)
    r.unit = size
    r.bone('body', None, (0, L * 0.7, 0))
    r.bone('head', 'body', (0, L * 1.0, L * 0.34))
    r.bone('tail', 'body', (0, L * 0.6, -L * 0.4))
    for sg, side in ((-1, 'R'), (1, 'L')):
        r.bone('wing.' + side, 'body', (sg * L * 0.26, L * 0.86, L * 0.1))
        r.bone('wing-tip.' + side, 'wing.' + side, (sg * (L * 0.26 + span * 0.45), L * 0.86, L * 0.05))
        r.bone('leg.' + side, 'body', (sg * L * 0.14, L * 0.42, 0))
    r.add('body', coat, [ell((0, L * 0.72, 0), (L * 0.3, L * 0.32, L * 0.5)), ell((0, L * 0.9, L * 0.2), (L * 0.22, L * 0.22, L * 0.26))])
    if kind == 'pigeon':
        r.add('body', 'stone-cloth-violet', ell((0, L * 0.95, L * 0.24), (L * 0.19, L * 0.1, L * 0.2), 1))
    hc = Vector((0, L * 1.12, L * 0.38))
    r.add('head', head_m, ell(hc, (L * 0.19, L * 0.19, L * 0.21)))
    if kind == 'bat':
        for sg in (-1, 1):
            e = prism([(-L * 0.12, 0), (L * 0.12, 0), (0, L * 0.34)], -L * 0.02, L * 0.02, 'z')
            r.add('head', coat, move(e, hc.x + sg * L * 0.13, hc.y + L * 0.1, hc.z))
    else:
        bk = cone(L * (0.09 if kind == 'eagle' else 0.05), L * (0.3 if kind != 'pigeon' else 0.16), (0, 0, 0), 5)
        turn(bk, 'x', 100 if kind == 'eagle' else 92)
        r.add('head', beak_m, move(bk, hc.x, hc.y - L * 0.02, hc.z + L * 0.17))
    for sg in (-1, 1):
        r.add('head', 'lit-eye' if kind == 'bat' else 'stone-eye', ell(hc + Vector((sg * L * 0.13, L * 0.05, L * 0.12)), (L * 0.035, L * 0.04, L * 0.035), 1))
    for sg, side in ((-1, 'R'), (1, 'L')):
        a, b = r.bones['wing.' + side][1], r.bones['wing-tip.' + side][1]
        tip = Vector((sg * (L * 0.26 + span), L * 0.84, -L * 0.1))
        if kind == 'bat':
            for pair, bone in (((a, b, Vector((sg * L * 0.3, L * 0.7, -L * 0.5))), 'wing.' + side), ((b, tip, Vector((b.x + sg * span * 0.2, L * 0.7, -L * 0.7)), Vector((b.x - sg * span * 0.1, L * 0.7, -L * 0.6)), Vector((sg * L * 0.3, L * 0.7, -L * 0.5))), 'wing-tip.' + side)):
                bm = bmesh.new()
                vs = [bm.verts.new(p) for p in pair]
                for i in range(1, len(vs) - 1):
                    bm.faces.new((vs[0], vs[i], vs[i + 1]))
                bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.004 * size)
                r.add(bone, 'stone-membrane', bm)
            continue
        # feathers: a row of blades along the arm, longer toward the tip
        for bone, p0, p1, n, l0, l1 in (('wing.' + side, a, b, 4 if web() else 7, 0.5, 0.62), ('wing-tip.' + side, b, tip, 4 if web() else 8, 0.62, 0.36)):
            fs = []
            for k in range(n):
                t = (k + 0.5) / n
                p = p0.lerp(p1, t)
                ln = L * (l0 + (l1 - l0) * t) * (1.9 if kind == 'eagle' else 1.5)
                wd = (p1 - p0).length / n * 0.72
                f = prism([(-wd / 2, 0), (wd / 2, 0), (wd * 0.55, -ln * 0.8), (0, -ln), (-wd * 0.55, -ln * 0.8)], -0.004 * size, 0.004 * size, 'y')
                turn(f, 'y', -sg * (6 + 30 * t * (1 if bone.startswith('wing-tip') else 0)))
                fs.append(move(f, p.x, p.y - 0.004 * k * size, p.z))
            r.add(bone, coat, fs)
            r.add(bone, coat, limb(p0, p1, L * 0.07, L * 0.04, 6))
        r.add('leg.' + side, beak_m, [tube([(sg * L * 0.14, L * 0.44, 0), (sg * L * 0.14, L * 0.04, L * 0.02)], L * 0.03, 5)] + [tube([(sg * L * 0.14, L * 0.04, L * 0.02), (sg * L * 0.14 + L * 0.1 * math.sin(q), 0.0, L * 0.02 + L * 0.14 * math.cos(q))], L * 0.022, 4) for q in (-0.6, 0, 0.6, math.pi)])
    if kind != 'bat':
        tf = [prism([(-L * 0.07, 0), (L * 0.07, 0), (L * 0.09, -L * 0.5), (-L * 0.09, -L * 0.5)], -0.004 * size, 0.004 * size, 'y') for _ in range(5)]
        for k, f in enumerate(tf):
            turn(f, 'y', (k - 2) * 13)
            move(f, 0, L * 0.62, -L * 0.36)
        r.add('tail', 'stone-fur-white' if kind == 'eagle' else coat, tf)
    return r


def b_fold():
    """Wings closed: the arm dropped along the flank, the hand folded back up over it."""
    out = {}
    for sg, side in ((-1, 'R'), (1, 'L')):
        out['wing.' + side] = (0, sg * 12, sg * -80)
        out['wing-tip.' + side] = (0, 0, sg * 166)
    return out


def b_fly(up=18.0):
    out = {'tail': (-8, 0, 0), 'leg.L': (70, 0, 0), 'leg.R': (70, 0, 0)}
    for sg, side in ((-1, 'R'), (1, 'L')):
        out['wing.' + side] = (0, 0, sg * up)
        out['wing-tip.' + side] = (0, sg * 8, sg * -up * 0.6)
    return out


B_PERCH = dict(b_fold(), head=(0, 30, 0))
B_PECK = dict(b_fold(), body=(50, 0, 0), head=(20, 0, 0))
