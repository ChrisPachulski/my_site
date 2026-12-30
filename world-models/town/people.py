# The forecourt's people: a body, its clothes and its hands, sculpted (sculpt.py) in the pose it holds.
#
# The skeleton is cast.py's biped, joint for joint, and every part is rigid to one bone, so the site turns
# these as it turned the ones before them. What is new is that a figure is made where it sits or stands: its
# hands are reached to what they work at (reach()), its cloth hangs from the knees and the arms as they are,
# and each part is then put back into its bone's own frame (Person.hang()).
#
# A Person has rig, pose, act and lift. act is the other end of what it does over and over (the hammer
# down, the counter played): only the bones that differ, which figures.js moves between.
# Measures are for one 1.72 m tall and sized from there: u(...) places a solid made at that size.
import math

import numpy as np

import cast as C
import heads
import sculpt
from sculpt import F32, Field, blend, both, carve, curve, ell, mirrored, mould, noise, path, shell, slab, within
from tkit import RAD

RICH = 0.82                                                           # how many triangles a grid of cloth, a head of hair or a hand gets, of what it is made for: the forecourt's, a district's less (export_site.py dressed())
CLOTH = {
    # in the folds, on the light, the border: [(day, night), ...]
    'cream': [('#8f8264', '#5f5a70'), ('#d3c5a4', '#a8a2b4'), ('#7d2f4e', '#6a3a78')],
    'toga': [('#857a62', '#5f5a70'), ('#d6cbb2', '#a8a2b4'), ('#7b2946', '#6a3a78')],
    'red': [('#5f1f17', '#4a1a28'), ('#a33a28', '#8c3040'), ('#d9b25a', '#c09a52')],
    'ochre': [('#6b4212', '#5e4630'), ('#bb8230', '#9a7440'), ('#7a2a20', '#6a2a34')],
    'blue': [('#172f48', '#1c2c56'), ('#3a648a', '#3a549c'), ('#d8c9a2', '#b8a878')],
    'violet': [('#3a2470', '#3a2078'), ('#6a45ad', '#7446c8'), ('#d0a850', '#d0a45c')],
    'green': [('#2c4a2e', '#1c3c34'), ('#517a4a', '#3c7460'), ('#d0a850', '#c09a52')],
    'sage': [('#3c3f2e', '#1c3c34'), ('#777a60', '#3c7460'), ('#a89c78', '#c09a52')],      # a green that has been washed for years
    'teal': [('#1c5256', '#16444e'), ('#348486', '#2c8088'), ('#d8b860', '#c89c50')],
    'brown': [('#3a271a', '#2e2228'), ('#72503a', '#6a4e4c'), ('#c9a878', '#a88c70')],
    'leather': [('#2c1a10', '#241a1e'), ('#6b4226', '#5c4038'), ('#8a5c38', '#7a5848')],
}
CLOTH_MAT = {'toga': 'cream', 'leather': 'brown', 'sage': 'green'}
LIMB = {'cat': 1.0, 'boar': 0.7, 'mouse': 1.1, 'badger': 0.35, 'raccoon': 0.7, 'fox': 0.45}     # where a coat's ramp stands on arms and feet
SOLES = [('#24160e', '#1c141a'), ('#6b4526', '#54403c')]


# -- reaching

def turns(rig, pose):
    return {b: np.array(m) for b, m in rig.matrices(pose).items()}


class Person:
    def __init__(self, name, h=1.72, bulk=1.0, lift=0.0, calm=1.0):
        self.rig = C.Rig(name)
        self.J, self.s = C.biped_bones(self.rig, h, bulk)
        self.b, self.pose, self.act, self.lift, self.calm = bulk, {}, {}, lift, calm

    def at(self, bone, x=0.0, y=0.0, z=0.0, pose=None):
        """Where a spot by a bone's joint is, in the pose: x, y, z off the joint, at 1.72 m."""
        W = turns(self.rig, pose or self.pose)[bone]
        return (W @ np.array([*(np.array(self.J[bone]) + np.array([x, y, z]) * self.s), 1.0]))[:3]

    def reach(self, side, goal, local, aims=(), elbow=None, start=None, pose=None, tries=70):
        """Turns the arm until local (off the wrist, at 1.72 m) is at goal. aims: [(a way in the hand, the way it
        is to point, how much it matters)]."""
        pose = dict(self.pose if pose is None else pose)
        bones = [('upperarm.' + side, 0), ('upperarm.' + side, 1), ('upperarm.' + side, 2), ('forearm.' + side, 0), ('forearm.' + side, 1), ('hand.' + side, 0), ('hand.' + side, 1), ('hand.' + side, 2)]
        sg = 1 if side == 'L' else -1
        rest = np.array([-30, 0, 8 * sg, -60, 0, 0, 0, 0], dtype=float)
        x = np.array(rest if start is None else start, dtype=float)
        low = np.array([-175, -80, -100, -140, -85, -60, -40, -45], dtype=float)
        high = np.array([60, 80, 100, -4, 85, 60, 40, 45], dtype=float)
        goal = np.array(goal, dtype=float) - [0, self.lift, 0]
        base = np.array([*(np.array(self.J['hand.' + side]) + np.array(local) * self.s), 1.0])

        def put(v):
            p = dict(pose)
            for (b, i), a in zip(bones, v):
                q = list(p.get(b, (0, 0, 0)))
                q[i] = float(a)
                p[b] = tuple(q)
            return p

        def off(v):
            W = turns(self.rig, put(v))
            H = W['hand.' + side]
            r = [((H @ base)[:3] - goal) * 14]
            for a, to, k in aims:
                to = np.array(to, dtype=float)
                r.append((H[:3, :3] @ np.array(a, dtype=float) - to / np.linalg.norm(to)) * k)
            if elbow is not None:
                r.append((W['forearm.' + side][:3, 3] + W['forearm.' + side][:3, :3] @ np.array(self.J['forearm.' + side]) - (np.array(elbow) - [0, self.lift, 0])) * 4)
            r.append((v - rest) * 0.0014)
            r.append((np.maximum(v - high, 0) + np.maximum(low - v, 0)) * 0.2)
            return np.concatenate(r)
        lam, now = 1.0, off(x)
        for _ in range(tries):
            A = np.stack([(off(x + e) - now) for e in np.eye(8) * 0.5], axis=1) / 0.5
            step = np.linalg.solve(A.T @ A + lam * 1e-3 * np.eye(8), -A.T @ now)
            new = off(x + np.clip(step, -25, 25))
            if new @ new < now @ now:
                x, now, lam = x + np.clip(step, -25, 25), new, lam * 0.5
            else:
                lam *= 3
        miss = float(np.linalg.norm(now[:3]) / 14)
        print('REACH %s %s misses by %.0f mm' % (self.rig.name, side, miss * 1000), flush=True)
        return {b: put(x)[b] for b, _ in bones}, x

    def hang(self, bone, material, skin):
        """A part made in the pose, back into the frame of the bone it is rigid to."""
        W = turns(self.rig, self.pose)[bone]
        self.rig.add(bone, material, skin.xf(np.linalg.inv(W)))

    def u(self, bone, field):
        """A solid made about the skeleton at rest at 1.72 m, sized and turned as the bone is."""
        return field.through(turns(self.rig, self.pose)[bone] @ np.diag([self.s, self.s, self.s, 1.0]))

    def j(self, bone):
        return np.array(self.J[bone]) / self.s

    def rest(self, bone, material, skin):
        """A part made at rest at 1.72 m."""
        self.rig.add(bone, material, skin.xf(np.diag([self.s, self.s, self.s, 1.0])))


# -- hands

HAND = {
    # each finger's three bends (degrees), first finger to little; the thumb's two joints past its root
    'relax': (((14, 22, 12), (20, 26, 14), (26, 30, 16), (32, 34, 18)), ((-0.014, -0.052, 0.050), (-0.022, -0.078, 0.052))),
    'flat': (((4, 6, 4), (3, 5, 3), (4, 6, 4), (6, 8, 6)), ((-0.006, -0.046, 0.058), (-0.008, -0.070, 0.070))),
    'grip': (((62, 82, 40), (66, 84, 42), (70, 84, 42), (74, 82, 42)), ((-0.030, -0.054, 0.046), (-0.050, -0.074, 0.030))),
    'fist': (((78, 96, 50), (80, 98, 50), (82, 98, 50), (84, 96, 50)), ((-0.026, -0.050, 0.044), (-0.036, -0.074, 0.018))),
    'pinch': (((48, 46, 22), (40, 48, 26), (30, 40, 24), (24, 34, 20)), ((-0.030, -0.054, 0.046), (-0.056, -0.080, 0.040))),
    'point': (((2, 4, 2), (72, 92, 46), (78, 94, 48), (82, 92, 48)), ((-0.028, -0.050, 0.040), (-0.036, -0.072, 0.016))),
    'cup': (((30, 34, 18), (32, 36, 18), (34, 38, 20), (38, 40, 20)), ((-0.026, -0.044, 0.054), (-0.044, -0.064, 0.056))),
}
GRIP = (-0.034, -0.088, 0.004)                                       # where a held bar passes, in the left hand; across the palm, along z
PINCH = (-0.066, -0.122, 0.036)
TIP = (-0.004, -0.176, 0.031)


def hand_field(shape, paw=False):
    bends, thumb = HAND[shape]
    fat, long = (1.30, 0.74) if paw else (1.0, 1.0)
    palm = blend(0.016, path([(0, 0.010, 0), (0, -0.020, 0.002)], [0.0275, 0.0270], ((1, 0, 0), 0.78)), ell((-0.001, -0.052, 0.002), (0.0150 * fat, 0.046, 0.0395)), ell((-0.008, -0.036, 0.022), (0.0135, 0.026, 0.017)))
    roots = [(0.0290, -0.084), (0.0100, -0.090), (-0.0090, -0.087), (-0.0265, -0.078)]
    bones = [(0.040, 0.025, 0.020), (0.045, 0.028, 0.021), (0.041, 0.026, 0.020), (0.032, 0.020, 0.017)]
    fingers = None
    for (z, y), ls, r, bend in zip(roots, bones, (0.0088, 0.0092, 0.0087, 0.0076), bends):
        p, a, pts = np.array([-0.001, y + 0.014, z]), 0.0, [(-0.001, y + 0.014, z)]
        for k, (d, b) in enumerate(zip(ls, bend)):
            a += b * RAD
            p = p + np.array([-math.sin(a), -math.cos(a), (0.0 if shape in ('grip', 'fist') else 0.05) * z / 0.03 * (0.3 if k else 0.6)]) * (d * long + (0.014 if k == 0 else 0))
            pts.append(tuple(p))
        f = path(pts, [r * fat * 1.12, r * fat * 1.04, r * fat * 0.98, r * fat * 0.84])
        fingers = f if fingers is None else blend(0.0035, fingers, f)
    th = path([(-0.004, -0.018, 0.024), *thumb], [0.0150, 0.0108 * fat, 0.0090 * fat])
    return blend(0.010, blend(0.010, palm, fingers), th)


def arms(p, flesh, finish, material, hands, girth=1.0, tint=1.0, bare=True, paw=False):
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored
        sh, el, wr = [np.array([abs(v[0]), v[1], v[2]]) for v in (p.j('upperarm.' + side), p.j('forearm.' + side), p.j('hand.' + side))]
        g = girth
        k = lambda P: np.clip(tint + 0.18 * noise(P, 0.05, 2), 0, 2)
        if bare:
            up = blend(0.03, path([sh + (el - sh) * 0.34, sh + (el - sh) * 0.55, el], [0.040 * g, 0.047 * g, 0.041 * g]), ell(sh + (el - sh) * 0.58 + [0, 0, 0.010], (0.040 * g, 0.066, 0.043 * g)))      # its top is in the sleeve
            p.rest('upperarm.' + side, material, mould(flip(up), 0.007, 320, flesh, finish, k))
        fore = blend(0.02, path([el, el + (wr - el) * 0.28, wr], [0.0400 * g, 0.0430 * g, 0.0285 * g]), ell(el + (wr - el) * 0.26 + [0.006, 0, 0.004], (0.040 * g, 0.070, 0.045 * g)))
        if paw:
            fore = fore.shifted(lambda P: heads.tufts(P, 0.007, 0.011, 4, (0, -1, 0)))
        p.rest('forearm.' + side, material, mould(flip(fore), 0.0065, 340 if not paw else 420, flesh, finish, k))
        shape = hands[side]

        def warm(P):                                                 # knuckles and finger ends carry more blood
            return np.clip(tint + (0.10 if paw else 0.28) * np.clip((-P[:, 1] + wr[1] - 0.075) / 0.05, 0, 1) + 0.1 * noise(P, 0.02, 3), 0, 2)
        size = 1.0 + 0.10 * (g - 1.0)
        M = np.diag([size, size, size, 1.0])
        M[:3, 3] = wr
        h = hand_field(shape, paw).through(M)
        p.rest('hand.' + side, material, mould(flip(h), 0.0030, 560, flesh, finish, warm))


# -- legs

def foot_field(an, paw):
    x, _, z = an
    if paw:
        f = blend(0.03, path([(x, 0.10, z - 0.004), (x, 0.045, z + 0.01)], [0.036, 0.040]), path([(x, 0.036, z + 0.01), (x + 0.004, 0.032, z + 0.10)], [0.040, 0.046], ((0, 1, 0), 0.72)))
        return blend(0.012, f, *[ell((x + 0.004 + 0.024 * k, 0.024, z + 0.142 - 0.010 * abs(k)), (0.0160, 0.0205, 0.028)) for k in (-1.25, 0, 1.25)])
    f = blend(0.025, path([(x, 0.12, z - 0.004), (x, 0.055, z - 0.006)], [0.032, 0.033]), ell((x, 0.034, z - 0.028), (0.030, 0.032, 0.036)), path([(x, 0.062, z + 0.012), (x + 0.004, 0.034, z + 0.075), (x + 0.004, 0.024, z + 0.115)], [0.030, 0.0285, 0.0230]), ell((x + 0.004, 0.026, z + 0.098), (0.042, 0.021, 0.036)))
    toes = blend(0.003, *[path([(x + a, 0.020, z + 0.115), (x + a * 1.05, 0.0165, z + b)], [r * 1.05, r]) for a, b, r in ((-0.022, 0.160, 0.0135), (-0.002, 0.159, 0.0098), (0.014, 0.153, 0.0092), (0.028, 0.145, 0.0088), (0.040, 0.135, 0.0082))])
    return blend(0.008, f, toes)


def legs(p, flesh, finish, material, girth=1.0, tint=1.0, shoe='sandal', paw=False, bare=True, foot=None):
    for side in 'LR':
        flip = (lambda f: f) if side == 'L' else mirrored
        kn, an = [np.array([abs(v[0]), v[1], v[2]]) for v in (p.j('shin.' + side), p.j('foot.' + side))]
        g = girth
        shin = blend(0.03, path([kn, kn + (an - kn) * 0.5, an], [0.050 * g, 0.044 * g, 0.032 * g]), ell(kn + (an - kn) * 0.30 + [0, 0, -0.020], (0.043 * g, 0.105, 0.043 * g)), ell(kn + [0, 0.004, 0.018], (0.036 * g, 0.042, 0.036 * g)))
        k = lambda P: np.clip(tint + 0.18 * noise(P, 0.05, 6), 0, 2)
        if paw:
            shin = shin.shifted(lambda P: heads.tufts(P, 0.008, 0.012, 4, (0, -1, 0)))
        if bare:
            p.rest('shin.' + side, material, mould(flip(shin), 0.0075, 340, flesh, finish, k))
        f = foot_field(an, paw)
        if shoe == 'boot':                                           # the calceus: soft leather to over the ankle, strapped
            boot = blend(0.02, within(f, slab((-1, 0.012, -1), (1, 1, 1)), 0.01).fat(0.008), path([(an[0], 0.19, an[2]), (an[0], 0.07, an[2])], [0.043, 0.040]))
            boot = boot.shifted(lambda P: -0.0035 * (np.sin(P[:, 1] * 210 + 6 * P[:, 2]) > 0.55) * (P[:, 1] > 0.085))
            p.rest('foot.' + side, 'stone-cloth-brown', mould(flip(boot), 0.0055, 520, SOLES, 'hide', lambda P: np.clip(1.0 - 1.0 * (P[:, 1] < 0.014) + 0.25 * noise(P, 0.03, 2), 0, 1)))
            continue
        p.rest('foot.' + side, material, mould(flip(f), 0.0046, 440 if not paw else 400, flesh, finish, k))
        if shoe == 'sandal':
            x, z = an[0], an[2]
            sole = path([(x, 0.006, z - 0.035), (x + 0.004, 0.006, z + 0.050), (x + 0.006, 0.006, z + 0.130)], [0.036, 0.040, 0.044], ((0, 1, 0), 0.16))
            straps = [within(f.fat(0.0048), Field(lambda P, c=c, n=n: np.abs((P - np.array(c, dtype=F32)) @ np.array(n, dtype=F32)) - 0.0068, [-1] * 3, [1] * 3)) for c, n in (((x, 0.05, z + 0.090), (0, 0.35, 0.94)), ((x, 0.07, z + 0.040), (0.45, 0.60, 0.66)), ((x, 0.07, z + 0.040), (-0.45, 0.60, 0.66)), ((x, 0.100, z), (0, 0.98, 0.17)))]
            low = within(sole, slab((-1, -0.002, -1), (1, 0.016, 1)))
            for part, tris in ((low, 120), (blend(0.0, *straps), 330)):
                part = Field(part.d, f.lo - 0.02, f.hi + 0.02)
                p.rest('foot.' + side, 'stone-cloth-brown', mould(flip(part), 0.0040, tris, SOLES, 'hide', lambda P: np.clip(0.8 + 0.4 * noise(P, 0.02, 2), 0, 1)))


# -- cloth

def creases(P, size, deep, seed=0, way=(1.0, 0.18, 1.0)):
    """Folds that run along the axis way makes long: a sharp crest, a wide hollow, never the same twice."""
    q = P * np.array(way, dtype=F32)
    bend = 0.35 * size * noise(P, size * 3.1, seed + 5)[:, None]
    a = np.abs(noise((q + bend).astype(F32), size, seed))
    b = np.abs(noise((q * 1.0 - bend).astype(F32), size * 0.55, seed + 9))
    return deep * (1.0 - 1.9 * np.sqrt(a + 0.02)) * 0.7 + deep * 0.3 * (1.0 - 2.0 * b)


def sunk(base, deep):
    """A cloth's tint: its hollows in the ramp's dark, its crests in the light. base is the cloth without its folds."""
    return lambda P: np.clip(0.72 + 0.90 * base.d(P) / deep + 0.10 * noise(P, 0.14, 3), 0, 1)


def body(p, belly=0.0):
    b = p.b
    trunk = [p.u('chest', blend(0.06, ell((0, 1.275, -0.004), (0.150 * b, 0.150, 0.106 * b)), path([(-0.150 * b, 1.402, -0.012), (0.150 * b, 1.402, -0.012)], 0.052), both(path([(0.115 * b, 1.415, -0.018), (0.035, 1.480, -0.020)], [0.036, 0.040])))),
             p.u('spine', ell((0, 1.10, 0.004 + 0.03 * belly), ((0.136 + 0.02 * belly) * b, 0.125, (0.098 + 0.05 * belly) * b))),
             p.u('pelvis', ell((0, 0.965, -0.006), (0.160 * b, 0.105, 0.112 * b)))]
    return blend(0.07 * p.s, *trunk)


def tunic_top(p, cloth, trunk, belt=1.055, stripes=False, neck=(0.078, 0.055, 0.080), over=0.022):
    """The tunic from the belt up: bloused over it, gathered at the neck."""
    W = np.linalg.inv(turns(p.rig, p.pose)['chest'] @ np.diag([p.s, p.s, p.s, 1.0]))
    own = lambda P: (P @ W[:3, :3].T + W[:3, 3]).astype(F32)

    def folds(P):
        q = own(P)
        low = np.exp(-((q[:, 1] - belt - 0.035) / 0.040) ** 2)
        up = np.clip((1.40 - q[:, 1]) / 0.25, 0.25, 1)
        swing = np.stack([q[:, 0] + 0.30 * (q[:, 1] - 1.40) * np.sign(q[:, 0]) * np.abs(q[:, 0]) / 0.16, q[:, 1], q[:, 2]], axis=1).astype(F32)
        return p.s * (-over * low - creases(swing, 0.052, 0.0125, 1, (1, 0.14, 1)) * up)
    base = trunk.fat(0.013 * p.s)
    f = base.shifted(folds)
    f = within(f, p.u('spine', slab((-1, belt - 0.012, -1), (1, 3, 1))), 0.02 * p.s)
    hole = p.u('chest', ell((0, 1.475, 0.026), neck))
    f = carve(f, hole, 0.006)
    lines = ()
    if stripes:                                                       # the clavi: a band down either side of the breast
        lines = ((lambda P: 0.0115 - np.abs(np.abs(own(P)[:, 0]) - 0.082), 2.0),)
    else:
        lines = ((lambda P: 0.010 - np.abs(hole.d(P.astype(F32)) / p.s - 0.005), 2.0),)
    p.hang('chest', mat(cloth), mould(f, 0.0085 * p.s, 1250, CLOTH[cloth], 'weave', sunk(base, 0.011 * p.s), lines, eps=0.012 * p.s, dear=lambda P: 0.9 * np.clip(1 - np.abs(hole.d(P)) / (0.030 * p.s), 0, 1)))


def mat(cloth):
    return 'stone-cloth-' + CLOTH_MAT.get(cloth, cloth)


def belt(p, trunk, y=1.045, kind='leather', r=0.020, knot=True):
    f = within(trunk.fat(0.021 * p.s), p.u('spine', slab((-1, y - r, -1), (1, y + r, 1), 0.004)), 0.006)
    if knot:
        front = p.b * 0.118 + 0.02
        f = blend(0.004, f, p.u('spine', blend(0.004, ell((0.02, y, front), (0.020, 0.016, 0.012)), path(curve([(0.02, y, front + 0.004), (0.038, y - 0.05, front + 0.012), (0.034, y - 0.13, front + 0.018)], 4), 0.0075, ((0, 0, 1), 0.55)), path(curve([(0.02, y, front + 0.004), (0.008, y - 0.05, front + 0.014), (0.012, y - 0.10, front + 0.016)], 4), 0.0075, ((0, 0, 1), 0.55)))))
    p.hang('spine', mat(kind), mould(f, 0.0055 * p.s, 420, CLOTH[kind], 'hide', lambda P: np.clip(0.85 + 0.3 * noise(P, 0.03, 1), 0, 1)))


def sleeve(p, side, cloth, end=0.66, wide=1.0, border=True, tris=430):
    """Over the shoulder and down the arm, open at its end and hanging a little from it."""
    s = p.s
    a, e = p.at('upperarm.' + side), p.at('forearm.' + side)
    if end > 1:                                                       # two parts, one to each bone, each round at the elbow
        w = p.at('hand.' + side)
        stop = e + (w - e) * (end - 1)
        above = path([a, e], [0.061 * wide * s, 0.056 * wide * s])
        line_ = (e - a) / np.linalg.norm(e - a)
        folds = above.shifted(lambda P: -s * creases((P - a.astype(F32)), 0.040, 0.011, 13, tuple(1 - 0.8 * np.abs(line_))))
        p.hang('upperarm.' + side, mat(cloth), mould(folds, 0.0070 * s, 460, CLOTH[cloth], 'weave', sunk(above, 0.010 * s)))
        way = (stop - e) / np.linalg.norm(stop - e)
        line, r = [e, stop], [0.057 * wide, 0.071 * wide]
    else:
        stop = a + (e - a) * end
        way = (stop - a) / np.linalg.norm(stop - a)
        line, r = [a, stop], [0.061 * wide, 0.073 * wide]
    down = np.array([0, -1, 0]) * (1 - abs(way[1])) * 0.045 * s
    k = p.b ** 0.5 * s
    past = [np.array(q) for q in line]
    past[-1] = past[-1] + way * 0.05 * s
    f = blend(0.05 * s, path(past, [v * k for v in r]), path([past[-2] + down * 0.3, past[-1] + down], [r[-2] * 0.8 * k, r[-1] * 0.72 * k]))
    base = f
    f = f.shifted(lambda P: -s * creases((P - a.astype(F32)), 0.050, 0.011, 11 + (side == 'L'), tuple(1 - 0.8 * np.abs(way))))
    cut = Field(lambda P: (P - stop.astype(F32)) @ way.astype(F32), f.lo, f.hi)
    f = within(f, cut, 0.004)
    hollow = path([stop - way * 0.055 * s, stop + way * 0.1 * s], [r[-1] * 0.62 * k, r[-1] * 0.93 * k])
    f = carve(f, blend(0.03 * s, hollow, path([stop - way * 0.02 * s + down * 0.5, stop + way * 0.1 * s + down], [r[-1] * 0.5 * k, r[-1] * 0.66 * k])), 0.004)
    lines = ((lambda P: np.minimum((P - stop) @ way + 0.015 * s, 0.13 * s - np.linalg.norm(P - stop, axis=1)), 2.0),) if border else ()
    bone = 'forearm.' if end > 1 else 'upperarm.'
    p.hang(bone + side, mat(cloth), mould(f, 0.0070 * s, tris, CLOTH[cloth], 'weave', sunk(base, 0.010 * s), lines, eps=0.009 * s))


def skirt(p, cloth, hem, trunk, belt_y=1.05, flare=1.0, folds=0.028, stripes=False, tris=1300, border=0.021):
    """Standing: from the belt to the hem, in folds that open as they fall."""
    s, b = p.s, p.b
    y0, y1 = hem * s, belt_y * s
    ax0, az0 = 0.150 * b * s, 0.118 * b * s
    grow = (0.045 + 0.10 * (belt_y - hem)) * flare * s

    def d(P, deep=folds):
        t = np.clip((y1 - P[:, 1]) / (y1 - y0), 0, 1)
        hip = np.clip(t * (belt_y - hem) / 0.12, 0, 1)
        ax, az = ax0 + 0.022 * s * hip + grow * t, az0 + 0.022 * s * hip + grow * t * 0.9
        a = np.arctan2(P[:, 0] / ax, P[:, 2] / az)
        ring = np.stack([np.sin(a) * 0.21, P[:, 1] / s * 0.050, np.cos(a) * 0.21], axis=1).astype(F32)
        k = creases(ring, 0.044, 1.0, 21, (1, 1, 1)) if deep else 0.0
        r = np.sqrt((P[:, 0] / ax) ** 2 + (P[:, 2] / az) ** 2)
        return ((r - 1) * np.minimum(ax, az) - deep * s * (0.25 + 0.95 * t) * k) * 0.8
    m = ax0 + grow + 0.09 * s
    whole = Field(d, [-m, y0 - 0.01, -m], [m, y1 + 0.02, m])
    knees = blend(0.0, *[path([p.at('thigh.' + side), p.at('shin.' + side), p.at('shin.' + side, 0, -0.10, 0)], 0.082 * s * b ** 0.5) for side in 'LR'])
    whole = Field(blend(0.06 * s, whole, knees).d, whole.lo, whole.hi)
    sway = lambda P: 0.010 * s * np.sin(P[:, 0] * 21 / s) * np.cos(P[:, 2] * 17 / s)
    f = within(whole, Field(lambda P: np.maximum(y0 - P[:, 1] + sway(P), P[:, 1] - y1), whole.lo, whole.hi), 0.006)
    f = carve(f, Field(lambda P: np.maximum(whole.d(P) + 0.022 * s, P[:, 1] - y0 - 0.025 * s), whole.lo, whole.hi), 0.004)
    lines = [(lambda P: y0 + border * s - P[:, 1] + sway(P), 2.0)] if border else []
    if stripes:
        lines.append((lambda P: np.minimum(0.0125 * s - np.abs(np.abs(P[:, 0]) - (0.082 + 0.05 * (y1 - P[:, 1]) / (y1 - y0)) * s), P[:, 2]), 2.0))
    smooth = Field(lambda P: d(P, 0.0), whole.lo, whole.hi)
    p.hang('pelvis', mat(cloth), mould(f, 0.0085 * s, tris, CLOTH[cloth], 'weave', sunk(smooth, folds * 0.95 * s), lines, eps=0.010 * s))


def lap(p, cloth, hem=0.62, tris=1300, border=0.020):
    """Seated: over the thighs, sagging between them, and down past the knees."""
    s, b = p.s, p.b
    hips, knees, feet = [[p.at(n + '.' + side) for side in 'LR'] for n in ('thigh', 'shin', 'foot')]
    parts = [path([h + [0, 0.004, 0], k + [0, 0.006 * s, 0.012 * s]], [0.100 * s * b, 0.076 * s * b]) for h, k in zip(hips, knees)]
    mid_h, mid_k = (hips[0] + hips[1]) / 2, (knees[0] + knees[1]) / 2
    seat = ell(mid_h + [0, 0.045 * s, -0.012 * s], (0.182 * s * b, 0.125 * s, 0.135 * s * b))
    web = path([mid_h + [0, 0.02 * s, 0.05 * s], mid_k + [0, -0.012 * s, -0.004 * s]], [0.085 * s, 0.058 * s])
    top = blend(0.06 * s, *parts, seat, web)
    drop = [k + (f - k) * hem_t for k, f, hem_t in zip(knees, feet, (hem - 0.40, hem - 0.40))]
    fall = blend(0.05 * s, *[path([k + [0, 0, 0.020 * s], d + [0, 0, 0.030 * s]], [0.074 * s * b, 0.080 * s * b]) for k, d in zip(knees, drop)], path([knees[0] + [0, -0.03 * s, 0.018 * s], knees[1] + [0, -0.03 * s, 0.018 * s]], 0.050 * s), path([(knees[0] + knees[1]) / 2 + [0, -0.03 * s, 0.018 * s], (drop[0] + drop[1]) / 2 + [0, 0.01 * s, 0.022 * s]], [0.05 * s, 0.05 * s]))
    f = blend(0.05 * s, top, fall)
    kz = float(mid_k[2])

    def folds(P):
        q = P / s
        hang = np.clip((mid_k[1] - P[:, 1]) / (0.06 * s), 0, 1)
        over = np.stack([q[:, 0] * 0.55, q[:, 1], q[:, 2] + 0.5 * np.abs(q[:, 0])], axis=1).astype(F32)
        across = creases(over, 0.064, 0.018, 31, (0.55, 1, 1)) * (1 - hang) * np.clip((q[:, 2] - 0.02) / 0.10, 0.3, 1)
        down = creases(q.astype(F32), 0.040, 0.022, 33, (1, 0.12, 0.7)) * hang
        return -s * (across + down)
    base = f
    f = f.shifted(folds)
    y = float((drop[0] + drop[1])[1] / 2)
    f = within(f, Field(lambda P: y - P[:, 1] + 0.012 * s * np.sin(P[:, 0] * 24 / s), f.lo, f.hi), 0.006)
    f = within(f, Field(lambda P: P[:, 1] - float(mid_h[1]) - 0.135 * s, f.lo, f.hi), 0.02)
    legs_ = blend(0.0, *[path([k, ft], [0.056 * s * b, 0.040 * s * b]) for k, ft in zip(knees, feet)])
    f = carve(f, within(legs_.fat(0.012 * s), Field(lambda P: P[:, 1] - float(mid_k[1]) + 0.085 * s, f.lo, f.hi)), 0.004)
    lines = ((lambda P: np.minimum(y + border * s - P[:, 1] + 0.012 * s * np.sin(P[:, 0] * 24 / s), P[:, 2] - kz * 0.55), 2.0),) if border else ()
    p.hang('pelvis', mat(cloth), mould(f, 0.0090 * s, tris, CLOTH[cloth], 'weave', sunk(base, 0.015 * s), lines, eps=0.011 * s))


def drape(p, cloth, trunk, foot=0.13, tris=5600, sag=1.0):
    """A toga: thrown over the left shoulder, round the back, under the right arm and up across the front again, its
    end over the left forearm. The folds are what it is made of, so they are laid one by one."""
    s, b = p.s, p.b
    T = turns(p.rig, p.pose)['chest'] @ np.diag([s, s, s, 1.0])
    at = lambda x, y, z: (T @ np.array([x * (b if abs(x) > 0.05 else 1), y, z * b, 1.0]))[:3]
    fore = p.at('forearm.L'), p.at('hand.L', 0, 0.02, 0)

    def d(P, deep=1.0):                                              # what falls to the ankles
        y = P[:, 1] / s
        t = np.clip((1.0 - y) / (1.0 - foot), 0, 1)
        ax, az = (0.196 * b + 0.034 * np.sin(t * 2.4)) * s, (0.156 * b + 0.034 * np.sin(t * 2.2)) * s
        a = np.arctan2(P[:, 0] / ax, P[:, 2] / az)
        ring = np.stack([np.sin(a) * 0.19, y * 0.030, np.cos(a) * 0.19], axis=1).astype(F32)
        r = np.sqrt((P[:, 0] / ax) ** 2 + (P[:, 2] / az) ** 2)
        return ((r - 1) * np.minimum(ax, az) - deep * (0.014 + 0.022 * t) * s * creases(ring, 0.056, 1.0, 41, (1, 1, 1))) * 0.8
    m = 0.30 * s * b
    col = Field(lambda P: np.maximum(d(P), np.maximum(foot * s - P[:, 1] + 0.010 * s * np.sin(P[:, 0] * 25 / s), P[:, 1] - 1.12 * s)), [-m, foot * s - 0.02, -m], [m, 1.13 * s, m])
    wrap = blend(0.05 * s, within(trunk.fat(0.036 * s), p.u('spine', Field(lambda P: ((P[:, 1] - 1.10) * 0.29 - (P[:, 0] + 0.19) * 0.37) / 0.47, [-1, 0.9, -1], [1, 1.6, 1])), 0.03 * s), p.u('chest', path([(0.142 * b, 1.412, -0.028), (0.080, 1.450, -0.045)], [0.050, 0.044])))
    laid = []
    # over the front: from the right hip up to the left shoulder, the inner ones short and tight, the outer ones deep
    for k in range(7):
        t = k / 6
        start = at(-0.175 - 0.012 * t, 1.075 - 0.150 * t, 0.020 + 0.030 * t)
        low = at(-0.060 + 0.050 * t, 1.095 - 0.330 * t * sag, 0.150 + 0.020 * t)
        rise = at(0.095 + 0.045 * t, 1.260 - 0.200 * t, 0.142 + 0.010 * t)
        end = at(0.150 - 0.055 * t, 1.462 - 0.012 * t, 0.030 + 0.012 * k % 0.03)
        if t > 0.55:                                                 # the deepest are carried on the forearm
            u = (t - 0.55) / 0.45
            end = fore[0] + (fore[1] - fore[0]) * (0.25 + 0.55 * u) + np.array([0, 0.040, 0]) * s
            rise = (rise + end) / 2 + np.array([0, -0.050 * s, 0.045 * s])
        r = (0.0225 + 0.0040 * math.sin(k * 2.1)) * s
        laid.append(path(curve([start, low, rise, end], 6), [r * v for v in np.interp(np.linspace(0, 1, 19), [0, 0.4, 0.8, 1], [0.9, 1.15, 1.0, 0.8])]))
    front = blend(0.020 * s, *laid)
    under = blend(0.05 * s, path(curve([at(-0.165, 1.04, 0.02), at(-0.03, 0.98, 0.125), at(0.10, 1.10, 0.115), at(0.14, 1.40, 0.02)], 5), [0.050 * s] * 16), path(curve([at(-0.150, 0.94, 0.02), at(0.0, 0.84, 0.135), at(0.13, 0.98, 0.130)], 5), [0.052 * s] * 11))
    # the back: broad folds from the right hip to the left shoulder
    back = blend(0.020 * s, *[path(curve([at(-0.170, 1.06 - 0.10 * t, -0.03), at(-0.02, 1.12 - 0.10 * t, -0.128), at(0.150 - 0.05 * t, 1.42, -0.070)], 6), [0.030 * s] * 13) for t in (0.0, 0.34, 0.68, 1.0)])
    # over the forearm, and what hangs from it
    lay = path([fore[0] + (fore[1] - fore[0]) * 0.05, fore[0] + (fore[1] - fore[0]) * 0.80], [0.062 * s, 0.056 * s])
    hang = []
    for k in range(5):
        q = fore[0] + (fore[1] - fore[0]) * (0.08 + 0.17 * k) + np.array([0.012 * s * (k % 2), 0, 0])
        e = np.array([q[0] + 0.02 * s, (0.40 + 0.045 * k + 0.02 * (k % 2)) * s, q[2] + 0.010 * s * (k % 2)])      # cut on the slant
        hang.append(path(curve([q + [0.028 * s, 0.01, 0], (q + e) / 2 + [0.030 * s, 0, 0.012 * s * (-1) ** k], e], 4), [v * s for v in (0.030, 0.027, 0.025, 0.024, 0.024, 0.024, 0.023, 0.021, 0.016)], ((1, 0, 0), 0.62)))
    shoulder = path(curve([at(0.105, 1.440, 0.050), at(0.140, 1.448, -0.010), at(0.115, 1.428, -0.065)], 4), [0.034 * s] * 9)
    top, elbow = p.at('upperarm.L'), p.at('forearm.L')
    arm = path([top, elbow], [0.062 * s, 0.060 * s])
    # the cloth lies on the shoulder it goes over: folds from the neck down the outside of the arm, falling in to the elbow
    way = (elbow - top) / np.linalg.norm(elbow - top)
    over = np.cross(way, [0.0, 0.0, 1.0])
    over = over / np.linalg.norm(over) * (1 if over[0] > 0 else -1)
    round_ = lambda t, a, r: top + (elbow - top) * t + (over * math.cos(a) + np.cross(way, over) * math.sin(a)) * r * s
    sleeve_ = [path(curve([at(0.070 + 0.008 * k, 1.462 - 0.004 * k, 0.050 - 0.030 * k), round_(0.05, 1.15 - 0.55 * k, 0.062), round_(0.55, 1.25 - 0.50 * k, 0.064), round_(1.04, 1.5 - 0.42 * k, 0.050)], 5), [v * s for v in np.interp(np.linspace(0, 1, 16), [0, 0.35, 1], [0.012, 0.0165, 0.013])]) for k in range(5)]
    laid += sleeve_
    base = blend(0.030 * s, col, wrap, under, back, shoulder, arm)
    flat = blend(0.030 * s, Field(lambda P: np.maximum(d(P, 0.0), P[:, 1] - 1.12 * s), col.lo, col.hi), wrap, under, back, shoulder, arm)
    f = blend(0.014 * s, base, front, *sleeve_)
    fall = blend(0.014 * s, lay, *hang)
    f = blend(0.018 * s, f, fall)
    f = carve(f, p.u('chest', ell((-0.030, 1.490, 0.030), (0.090, 0.085, 0.092))), 0.01)
    lines = ((lambda P: (foot + 0.030) * s - P[:, 1], 2.0),)

    def tint(P):                                                      # dark where one fold meets the next
        high = np.maximum(flat.d(P), np.where(np.minimum(np.minimum(front.d(P), fall.d(P)), np.min([g.d(P) for g in sleeve_], axis=0)) < 0.004 * s, 0.010 * s, -1.0))
        near = np.sort(np.stack([g.d(P) for g in (*laid, *hang)]), axis=0)
        seam = np.clip(1.0 - (near[1] - near[0]) / (0.012 * s), 0, 1) * (near[0] < 0.012 * s)
        return np.clip(0.72 + 0.45 * np.clip(high / (0.016 * s), -1.5, 1) - 0.75 * seam, 0, 1)
    p.hang('spine', mat(cloth), mould(f, 0.0085 * s, tris, CLOTH[cloth], 'weave', tint, lines))


def cloak(p, cloth, hem=0.30, tris=2600, hood=False):
    """On the shoulders, pinned at the throat, down the back."""
    s, b = p.s, p.b

    def d(P, deep=1.0, thick=True):
        y = P[:, 1] / s
        t = np.clip((1.44 - y) / (1.44 - hem), 0, 1)
        ax, az = (0.228 * b + 0.060 * t - 0.030 * np.exp(-((y - 1.44) / 0.05) ** 2)) * s, (0.150 * b + 0.135 * t) * s      # over the arms where they leave the shoulders
        a = np.arctan2(P[:, 0] / ax, P[:, 2] / az)
        flute = 0.040 * np.clip(t * 1.7 - 0.05, 0, 1) * s * np.sin(a * 9 + 1.4 * np.sin(2 * a + 1.0) + 0.7 * t)      # it hangs in deep flutes, from the shoulders down
        ring = np.stack([np.sin(a) * 0.24, y * 0.08, np.cos(a) * 0.24], axis=1).astype(F32)
        r = np.sqrt((P[:, 0] / ax) ** 2 + ((P[:, 2] + 0.012 * s) / az) ** 2)
        out = ((r - 1) * np.minimum(ax, az) - deep * flute - deep * (0.010 + 0.022 * t) * s * creases(ring, 0.070, 1.0, 61, (1, 1, 1))) * 0.7
        return np.abs(out) - 0.0095 * s if thick else out
    m = 0.47 * s * b
    whole = Field(d, [-m, hem * s - 0.02, -m], [m, 1.47 * s, m])
    # open down the front, wider as it falls
    gape = lambda P: P[:, 2] - (0.120 - 0.235 * np.clip((1.38 * s - P[:, 1]) / (1.05 * s), 0, 1) ** 0.75 + 0.016 * np.sin(P[:, 1] * 8.5 / s)) * s
    f = within(whole, Field(lambda P: np.maximum(np.maximum(hem * s - P[:, 1], P[:, 1] - 1.41 * s), gape(P)), whole.lo, whole.hi), 0.006)
    yoke = blend(0.03 * s, p.u('chest', path(curve([(-0.175 * b, 1.415, -0.010), (-0.095, 1.462, 0.045), (0, 1.405, 0.118 * b)], 5), 0.034)), p.u('chest', path(curve([(0.175 * b, 1.415, -0.010), (0.095, 1.462, 0.045), (0, 1.405, 0.118 * b)], 5), 0.034)), p.u('chest', path(curve([(-0.18 * b, 1.410, -0.020), (0, 1.470, -0.085), (0.18 * b, 1.410, -0.020)], 5), 0.046)))
    if hood:                                                          # thrown back: a cowl round the nape
        yoke = blend(0.03 * s, yoke, p.u('chest', path(curve([(-0.115, 1.480, 0.010), (-0.080, 1.500, -0.085), (0, 1.475, -0.140), (0.080, 1.500, -0.085), (0.115, 1.480, 0.010)], 5), [0.030] * 21)), p.u('chest', ell((0, 1.400, -0.140), (0.085, 0.085, 0.040))))
    f = blend(0.02 * s, f, yoke)
    p.hang('chest', mat(cloth), mould(f, 0.0070 * s, tris, CLOTH[cloth], 'weave', lambda P: np.clip(0.70 + 0.55 * d(P, 0.0, False) / (0.040 * s), 0, 1), ((lambda P: (hem + 0.035) * s - P[:, 1], 2.0),)))
    p.hang('chest', 'stone-gold', mould(p.u('chest', ell((0, 1.405, 0.118 * b + 0.034), (0.021, 0.021, 0.008))), 0.0030, 90, GOLD, 'metal', lambda P: np.full(len(P), 0.7)))


GOLD = [('#6a4a18', '#5a3f22'), ('#d9ac4a', '#c79a50')]
IRON = [('#26262a', '#1a1a22'), ('#6a6a70', '#5c5c6c')]
WOOD = [('#3a2416', '#2a1e20'), ('#8a5f38', '#6e4e42')]


def apron(p, cloth, trunk, hem=0.50, tris=900):
    """Leather, from the breast to the knee, tied behind."""
    s, b = p.s, p.b
    chest = within(trunk.fat(0.042 * s), p.u('spine', slab((-0.105 * b, 0.95, 0.0), (0.105 * b, 1.36, 1.0))), 0.012)
    p.hang('chest', mat(cloth), mould(chest.shifted(lambda P: -s * creases((P / s).astype(F32), 0.06, 0.005, 71, (1, 0.5, 1))), 0.0075 * s, 380, CLOTH[cloth], 'hide', lambda P: np.clip(0.75 + 0.5 * noise(P, 0.05, 2), 0, 1)))

    def d(P):
        t = np.clip((1.05 * s - P[:, 1]) / ((1.05 - hem) * s), 0, 1)
        ax, az = (0.186 * b + 0.095 * t) * s, (0.152 * b + 0.112 * t) * s
        r = np.sqrt((P[:, 0] / ax) ** 2 + (P[:, 2] / az) ** 2)
        return np.abs((r - 1) * np.minimum(ax, az) - 0.012 * s - 0.010 * s * t * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 7 + 0.6)) * 0.85 - 0.0050 * s
    m = 0.36 * s * b
    f = Field(d, [-m, hem * s - 0.01, 0], [m, 1.09 * s, m])
    side = lambda P: np.abs(P[:, 0]) - (0.155 * b + 0.015 * np.cos(P[:, 1] * 9 / s)) * s
    f = within(f, Field(lambda P: np.maximum(np.maximum(hem * s - P[:, 1] + 0.10 * np.abs(P[:, 0]), P[:, 1] - 1.075 * s), np.maximum(side(P), -P[:, 2])), f.lo, f.hi), 0.004)
    p.hang('pelvis', mat(cloth), mould(f, 0.0070 * s, tris, CLOTH[cloth], 'hide', lambda P: np.clip(0.75 + 0.5 * noise(P, 0.06, 4), 0, 1), ((lambda P: (hem + 0.02) * s - P[:, 1] + 0.10 * np.abs(P[:, 0]), 2.0),)))
    straps = within(trunk.fat(0.046 * s), blend(0.0, *[p.u('chest', path(curve([(0.085 * sg * b, 1.34, 0.12), (0.090 * sg * b, 1.47, 0.0), (0.050 * sg * b, 1.30, -0.14)], 5), 0.0165)) for sg in (-1, 1)]), 0.004)
    p.hang('chest', mat(cloth), mould(straps, 0.0055 * s, 260, CLOTH[cloth], 'hide', lambda P: np.full(len(P), 0.5)))


def bust(p, flesh, finish, material, trunk, tint=1.0, furry=False):
    """What shows at the neck of the clothes: the collar bones, the root of the neck."""
    f = within(trunk, p.u('chest', ell((0, 1.455, 0.010), (0.135, 0.115, 0.130))), 0.01)
    neck = p.u('neck', path([(0, 1.44, -0.012), (0, 1.56, 0.0)], [0.056, 0.050] if not furry else [0.074, 0.064]))
    f = blend(0.035 * p.s, f, neck)
    if furry:
        f = f.shifted(lambda P: heads.tufts(P, 0.0055, 0.013, 14))
    g = mould(f, 0.0070 * p.s, 420, flesh, finish, lambda P: np.clip(tint + 0.15 * noise(P, 0.04, 2), 0, 2))
    p.hang('chest', material, g)
    if finish != 'fur':
        return
    # The neck's own coat, down into the collar: the head's (heads.collar()) laps over it, however far the chin is lifted.
    size, thick, stand = heads.THROAT.get(heads.kind_of(flesh), (0.036, 0.42, 0.04))[:3]
    top, foot = p.at('head'), p.at('neck', 0, -0.10, 0)
    t, long = heads.one(foot - top), float(np.linalg.norm(foot - top))
    P, L = heads.spread(g, lambda Q: size * p.s * 1.15 * (((Q - top) @ t > 0.10 * long) & ((Q - top) @ t < 1.10 * long) & (np.linalg.norm(Q - top - np.outer((Q - top) @ t, t), axis=1) < 0.105 * p.s)), int(14 + 26 * RICH), 17)
    rr = np.random.default_rng(len(p.rig.name) + 3)
    N = heads.one(heads.one(P - top - np.outer((P - top) @ t, t)) + [0, 0.25, 0])
    way = heads.one(t - N * (N @ t)[:, None]) + N * (stand + 0.06) + rr.normal(size=P.shape) * 0.10
    L = L * rr.uniform(0.75, 1.25, len(P))
    p.hang('chest', material, heads.blades(P - N * 0.002, way, N, L, thick * L + 0.0030, 0.12 * L + 0.0010, np.clip(tint + rr.uniform(-0.30, 0.25, len(P)), 0.1, None), flesh, finish, bend=-0.14 * N, root=-0.36, tip=0.20, edge=-0.14))


def tail(p, kind, ramp, material):
    J1, J2 = (np.array(p.rig.bones[b][1]) / p.s for b in ('tail', 'tail2'))
    t0, t1 = J1 + [0, 0, 0.05], J2
    if kind == 'mouse':
        a = [t0, (t0 + t1) / 2 + [0, 0.02, -0.02], t1]
        b = curve([t1, t1 + [0.04, -0.24, -0.10], t1 + [0.16, -0.42, -0.16], t1 + [0.34, -0.40, -0.10], t1 + [0.40, -0.26, -0.06]], 6)
        ra, rb, tint, finish = [0.016, 0.0145, 0.0135], np.interp(np.linspace(0, 1, len(b)), [0, 1], [0.0135, 0.0035]), 0.9, 'skin'
    elif kind == 'cat':
        a = [t0, (t0 + t1) / 2 + [0, 0.02, -0.03], t1]
        b = curve([t1, t1 + [0.03, -0.22, -0.12], t1 + [0.12, -0.36, -0.24], t1 + [0.26, -0.30, -0.30], t1 + [0.30, -0.14, -0.28]], 6)
        ra, rb, tint, finish = [0.030, 0.029, 0.028], np.interp(np.linspace(0, 1, len(b)), [0, 0.8, 1], [0.028, 0.026, 0.017]), 0.95, 'fur'
    elif kind == 'boar':
        a = [t0, (t0 + t1) / 2, t1]
        b = curve([t1, t1 + [0.01, -0.12, -0.02], t1 + [0.0, -0.22, 0.0]], 6)
        ra, rb, tint, finish = [0.020, 0.015, 0.012], np.interp(np.linspace(0, 1, len(b)), [0, 0.6, 1], [0.012, 0.012, 0.022]), 0.5, 'fur'
    elif kind == 'badger':
        a = [t0, (t0 + t1) / 2 + [0, -0.02, 0.04], t1 + [0, 0.0, 0.10]]
        b = [t1 + [0, 0.0, 0.10], t1 + [0, -0.06, 0.06]]
        ra, rb, tint, finish = [0.05, 0.048, 0.04], [0.04, 0.014], 1.1, 'fur'
    else:                                                            # a brush: the fox's, the raccoon's ringed
        a = [t0, (t0 + t1) / 2 + [0, 0.0, -0.02], t1]
        b = curve([t1, t1 + [0.02, -0.20, -0.14], t1 + [0.06, -0.40, -0.20], t1 + [0.12, -0.56, -0.16]], 6)
        ra, rb, tint, finish = [0.038, 0.052, 0.066], np.interp(np.linspace(0, 1, len(b)), [0, 0.45, 0.8, 1], [0.066, 0.086, 0.064, 0.016]), 1.0, 'fur'
    rough = {'mouse': 0.0, 'cat': 0.006, 'boar': 0.006}.get(kind, 0.022)
    end = np.array(b[-1])
    line = path(b, 0.0)

    def paint(P):
        k = np.full(len(P), tint)
        if kind == 'raccoon':
            k = 0.9 - 0.9 * (np.sin((np.linalg.norm(P - np.array(t0, dtype=F32), axis=1)) * 62) > 0.1)
        elif kind == 'fox':
            k = k + 1.0 * heads.ease(0.16, 0.10, np.linalg.norm(P - end.astype(F32), axis=1)) - 0.25 * (line.d(P) < 0.03)
        elif kind == 'cat':
            k = k - 0.6 * (np.sin(np.linalg.norm(P - np.array(t0, dtype=F32), axis=1) * 85) > 0.35)
        return np.clip(k + 0.15 * noise(P, 0.02, 1), 0, 2)
    pink = heads.PINK if kind == 'mouse' else ramp
    for bone, pts, r, tris in (('tail', a, ra, 160 if rough < 0.01 else 300), ('tail2', b, list(rb), 300 if rough < 0.01 else 900)):
        f = path(pts, r).shifted(lambda P: heads.tufts(P, rough, 0.020, 3, (0.1, -0.85, -0.5)))
        p.rest(bone, material if kind != 'mouse' else 'stone-skin', mould(f, 0.0045 if rough < 0.01 else 0.0070, tris, pink, finish, (lambda P: np.full(len(P), 0.75)) if kind == 'mouse' else paint))


# -- the whole

def sleeved(p, side, end):
    """The arm's skin left out where a sleeve down to end (sleeve()) covers it: nobody sees it, and an elbow came through the cloth. A hand's breadth is kept above its hem."""
    for i, (b, material, g) in enumerate(p.rig.parts):
        if b not in ('upperarm.' + side, 'forearm.' + side) or g.finish not in ('skin', 'fur', 'scale'):
            continue
        a, e = (np.array(p.J[n + side], dtype=float) for n in (('upperarm.', 'forearm.') if b[0] == 'u' else ('forearm.', 'hand.')))
        long = float(np.linalg.norm(e - a))
        T = g.L.reshape(-1, 3)
        far = ((g.V[T] - a) @ heads.one(e - a)).max(axis=1)
        keep = far > (end if b[0] == 'u' else end - 1) * long - 0.075 * p.s
        if not keep.all():
            c = np.repeat(keep, 3)
            p.rig.parts[i] = (b, material, sculpt.Skin(g.V, T[keep], g.N[c], g.K[c], g.ramp, g.finish))


def person(p, who, hands, dress, cloth, girth=1.0, belly=0.0, shoe='sandal', cape=None, toga=None, leather=None, stripes=False, sash='leather', head_size=1.0, sleeves=0.66, hem=None):
    """who: ('human', {heads.human's}) or ('fox', {}). dress: 'tunic', 'long' or 'lap' (a tunic, sitting)."""
    kind, extra = who
    trunk = body(p, belly)
    if kind == 'human':
        flesh, finish, material, tint, paw = heads.SKINS[extra['skin']], 'skin', 'stone-skin' if extra['skin'] not in 'be' else 'stone-skin-deep', 1.0, False
        parts = heads.human(**extra)
        flesh = getattr(parts[0][1], 'ramp', None) or flesh                                  # a neck and hands of the face's own tone, not of its kind's
    else:
        flesh, finish, material, tint, paw = heads.fur(kind, extra.get('coat')), 'fur', heads.MAT[kind], LIMB[kind], True
        parts = heads.beast(kind, **extra)
        shoe = None
        tail(p, kind, flesh, material)
    s = p.s * head_size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    for m, g in parts:
        for x in g if isinstance(g, list) else [g]:
            p.rig.add('head', m, x.xf(M))
    bust(p, flesh, finish, material, trunk, {'fox': 1.9, 'cat': 1.7, 'mouse': 1.8, 'badger': 1.25, 'raccoon': 0.9, 'boar': 0.8}.get(kind, 1.0), paw)
    arms(p, flesh, finish, material, hands, girth, tint, sleeves < 1, paw)
    legs(p, flesh, finish, material, girth ** 0.5, tint, shoe, paw, dress != 'long')
    for side in 'R' if toga else 'LR':                                # the left arm of a toga is under it
        sleeved(p, side, sleeves)
        sleeve(p, side, cloth, sleeves, 1.0 + 0.4 * (girth - 1))
    tunic_top(p, cloth, trunk, stripes=stripes)
    if dress == 'lap':
        lap(p, cloth, hem or 0.62)
    elif not toga:                                                   # a toga is let down to the ankles over it
        skirt(p, cloth, hem or {'tunic': 0.50, 'long': 0.13}[dress], trunk, stripes=stripes, tris=1500 if dress == 'tunic' else 2100)
    if not toga:
        belt(p, trunk, kind=sash)
    if leather:
        apron(p, leather, trunk)
    if toga:
        drape(p, toga, trunk, foot=0.16)
    if cape:
        cloak(p, cape, hood=True)
    return p


def held(p, side, material, bm, ramp, finish='plain', tint=0.7, at=GRIP, smooth=40.0):
    """A thing in the hand: made about the origin with its length along z, set where a grip holds it."""
    sg = 1 if side == 'L' else -1
    w = p.j('hand.' + side)
    size = p.s
    M = np.diag([size, size, size, 1.0])
    M[:3, 3] = (w + np.array([sg * at[0], at[1], at[2]])) * p.s
    p.rig.add('hand.' + side, material, shell(bm, ramp, finish, tint, smooth).xf(M))

