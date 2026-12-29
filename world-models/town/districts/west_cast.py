# Who the visitor meets in the west: the fold's keeper and what is kept there, the watch on the wall, the builders' yard, the washing.
# Office hours: a shepherd with sheep and two dachshund pups, a lookout, a clerk of works, a mason, a man in the crane's wheel, a laundress.
# After hours: a goat with hatchlings, a cat, a fox, a boar, a badger and a mouse. forecourt.py shows how a figure is made; the bodies are people.py's.
import math

import numpy as np

import cast as C
import companions
import forecourt as F
import heads
import people as P_
import sculpt
import tkit
from heads import ease, eye, lids
from people import GRIP, IRON, WOOD, Person, held
from polish import cloth as wear
from sculpt import F32, blend, both, carve, curve, ell, mould, noise, path
from tkit import block, cylinder, geo, join, move, place, tube, turn

RGRIP = (-GRIP[0], GRIP[1], GRIP[2])


# -- a goat's head, made as heads.beast() makes the others

heads.FUR['goat'] = [('#4a4038', '#1c181e'), ('#a89c8a', '#4e4852'), ('#d8ccb8', '#746c78'), ('#f0eadc', '#a69eaa')]
heads.MAT['goat'] = 'stone-fur-white'
P_.LIMB['goat'] = 1.35
P_.LIMB.update(boar=1.15, badger=1.10)                               # their arms and feet, black as people.py has them after hours, with the pale tips of their bristles


def goat_head(look=(0, 0), **_):
    """An old billy: a long dry face with a blaze between two dark stripes, a wet muzzle, ears hung out sideways, a forelock between ringed
    horns, a beard in locks."""
    ramp = heads.FUR['goat']
    eyes, er = (0.047, 0.106, 0.046), 0.0175
    f = blend(0.04, ell((0, 0.106, -0.016), (0.080, 0.080, 0.088)), path([(0, 0.110, 0.020), (0, 0.082, 0.088), (0, 0.050, 0.150)], [0.056, 0.0375, 0.0265]), both(ell((0.044, 0.060, 0.012), (0.034, 0.040, 0.044))))
    f = blend(0.012, f, path([(0, 0.022, 0.040), (0, 0.0225, 0.140)], [0.028, 0.0185]), both(ell((0.0135, 0.046, 0.160), (0.0165, 0.0165, 0.0180))), both(path([(0.016, 0.140, 0.058), (0.040, 0.137, 0.054), (0.064, 0.120, 0.030)], [0.009, 0.0125, 0.009])), both(ell((0.034, 0.070, 0.066), (0.012, 0.016, 0.026))))

    def tint(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        stripe = ease(0.013, 0.006, np.abs(x - 0.031 - 0.12 * (0.106 - y))) * ease(0.03, 0.06, z) * ease(0.128, 0.110, y) * ease(0.044, 0.056, y)
        return 2.1 + 0.30 * noise(P, 0.018, 2) - 1.5 * stripe - 0.9 * ease(0.146, 0.168, z) - 0.5 * ease(0.03, 0.0, y)
    long = lambda P: (0.0125 + 0.026 * ease(0.085, 0.02, P[:, 1]) * ease(0.080, 0.035, P[:, 2]) + 0.010 * ease(0.03, -0.05, P[:, 2])) * ease(0.125, 0.080, P[:, 2])      # noqa: E731
    out = heads.creature(ramp, 'stone-fur-white', f, tint, eyes, er, (38, 0.0104, 0.0162), 'amber', [((sg * 0.074, 0.122, -0.020), 0.128, 0.056, 0.013, (12, sg * 34, -sg * 98)) for sg in (-1, 1)], long, heads.swept((0, 0.06, 0.15)), [(0, 0.0355, 0.1760), (0.0120, 0.0335, 0.1700), (0.0230, 0.0350, 0.1420), (0.0330, 0.0460, 0.0960)], ((0, 0.0600, 0.1730), 0.0165, 0.0098, 0.0080, [('#1c1416', '#0c080c'), ('#7a6262', '#4a3a40'), ('#b89a94', '#84706f')], -14), look=look, wide=0.95, pupil=0.30, slit=2.2, out_=17, neck=(0.054, 0.058), ear=(1.9, 2.4, 0.5), hollow=1.0, bib=(0.066, 0.066, 3, 26), jowl=(0.034, 0.5), heavy=1.4, philtrum=(0, 0.052, 0.180), seed=11, n=210)
    rr = np.random.default_rng(12)
    n = 27                                                           # the beard, from under the lip and along the jaw
    u = rr.random(n)
    roots = np.stack([rr.normal(size=n) * 0.0085, 0.014 - 0.002 * u, 0.142 - 0.062 * u], 1)
    out.append(('stone-fur-white', heads.blades(roots, np.stack([roots[:, 0] * 14, -np.ones(n), 0.10 - 0.30 * u], 1) + rr.normal(size=(n, 3)) * 0.07, np.stack([roots[:, 0] * 90, 0 * u, 1.0 - 1.4 * u], 1), (0.115 - 0.055 * u) * rr.uniform(0.65, 1.1, n), 0.0098, 0.0036, 1.9 + rr.uniform(-0.8, 0.4, n), ramp, 'fur', bend=np.stack([rr.normal(size=n) * 0.06, 0 * u, rr.uniform(-0.05, 0.22, n)], 1))))
    n = 24                                                           # the forelock
    roots = np.stack([rr.uniform(-0.024, 0.024, n), 0.176 + 0.004 * rr.normal(size=n), 0.020 + 0.022 * rr.random(n)], 1)
    out.append(('stone-fur-white', heads.blades(roots, np.stack([roots[:, 0] * 14 + 0.2 * rr.normal(size=n), -0.25 * np.ones(n), np.ones(n)], 1), np.tile([0, 1.0, 0.6], (n, 1)), rr.uniform(0.034, 0.060, n), 0.0085, 0.0030, 2.0 + rr.uniform(-0.8, 0.3, n), ramp, 'fur', bend=np.array([0, -0.42, 0]))))
    HORN = [('#2c241e', '#120e12'), ('#8a7860', '#4e4244'), ('#c8b898', '#8c7c78')]
    for sg in (-1, 1):
        out.append(('stone-horn', heads.horn([(sg * 0.030, 0.156, 0.018), (sg * 0.040, 0.225, -0.006), (sg * 0.058, 0.285, -0.070), (sg * 0.092, 0.292, -0.150), (sg * 0.126, 0.250, -0.196)], 0.0235, HORN, 13, 7, ((sg, 0, 0.3), 0.74), 0.003)))
    return out


def faces(make):
    """A head and hands nearly as fine as the forecourt's, whatever the rest is made at."""
    def made(*a, **k):
        was, sculpt.LEVEL = sculpt.LEVEL, 0.32
        try:
            return make(*a, **k)
        finally:
            sculpt.LEVEL = was
    return made


def maned(head):
    """The boar's crest is heads.py's own, laid hair by hair: nothing here is taken from it."""
    return head


_beast, _tail, _arms = heads.beast, P_.tail, P_.arms
heads.human = faces(heads.human)
heads.beast = faces(lambda kind, **k: goat_head(**k) if kind == 'goat' else maned(_beast(kind, **k)) if kind == 'boar' else _beast(kind, **k))
P_.arms = faces(_arms)
_cloak = faces(P_.cloak)
P_.cloak = lambda p, cloth, **k: _cloak(p, cloth, **{**k, 'hood': False})      # a cowl on the nape stood off the shoulders like a collar of wood
P_.tail = faces(lambda p, kind, ramp, material: None if kind == 'goat' else _tail(p, kind, ramp, material))      # his is under the cloak


# -- what they carry and wear

def on_head(p, material, bm, ramp, finish, tint, size=1.0, smooth=40.0):
    s = p.s * size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    p.rig.add('head', material, P_.shell(bm, ramp, finish, tint, smooth).xf(M))


STRAW = [('#7a5c2c', '#5a4a44'), ('#d2ae66', '#94846c')]


def straw_hat(p):
    """A traveller's hat: a low crown, a wide brim that dips."""
    s = p.s
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    wear.straw(p, M @ place(0, 0.158, -0.012) @ tkit.rot('x', -5), 0.070, 0.222, (0.096, 0.108), 'red', 0.16)


def kerchief(p, cloth='red', size=1.0):
    """A cloth over the hair, tied at the nape."""
    s = p.s * size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    wear.kerchief(p, cloth, M)


def tablet():
    """Two leaves of a writing tablet, open: a wooden frame round dark wax."""
    wood, wax = [], []
    for k, a in ((-1, -9), (1, 9)):
        x = 0.062 * k
        wood += [turn(move(b, x, 0, 0), 'z', a, (0, 0, 0)) for b in (block(-0.058, 0.058, -0.004, 0.004, -0.085, 0.085, bevel=0.002),)]
        wax += [turn(move(block(-0.046, 0.046, 0.004, 0.0055, -0.072, 0.072, bevel=0), x, 0, 0), 'z', a, (0, 0, 0))]
    return join(*wood), join(*wax)


WAX = [('#1c1612', '#17131a'), ('#4a3a30', '#40343c')]


def crook(p, lit):
    """A long staff bent round at its head; after hours a lamp hangs in the bend."""
    s = 1 / p.s
    pts = [(0, 0, -1.08 * s), (0.004, 0, -0.3), (0, 0, 0.45), (0.01, 0, 0.74)]
    pts += [(0.01 + 0.085 - 0.085 * math.cos(a), 0, 0.74 + 0.095 * math.sin(a)) for a in np.linspace(0.4, 3.9, 9)]
    held(p, 'R', 'stone-timber', tube(pts, [0.0145] * 3 + [0.013] * 9 + [0.010], 8), WOOD, 'wood', 0.75, at=RGRIP_AT)
    if lit:
        cage = join(*[tube([(0.095 + 0.030 * math.sin(a), 0.030 * math.cos(a), 0.62), (0.095 + 0.042 * math.sin(a), 0.042 * math.cos(a), 0.555), (0.095 + 0.030 * math.sin(a), 0.030 * math.cos(a), 0.49)], 0.0035, 4) for a in (0, 1.57, 3.14, 4.71)], tube([(0.095, 0, 0.735), (0.095, 0, 0.62)], 0.0030, 4))
        held(p, 'R', 'stone-iron', cage, IRON, 'metal', 0.5, at=RGRIP_AT)
        glow = tkit.ball(0.030, (0.095, 0, 0.555), 2)
        held(p, 'R', 'lit-lamp', glow, [('#ffc46a', '#ffc46a'), ('#ffe9b8', '#ffe9b8')], 'lit', 0.6, at=RGRIP_AT)


RGRIP_AT = GRIP                                                       # held() mirrors it for the right hand itself


def upright(p, side, goal, elbow, out=0.35):
    """A hand closed round a staff that stands upright."""
    sg = 1 if side == 'L' else -1
    F.rests(p, side, goal, GRIP if side == 'L' else RGRIP, [((0, 0, 1), (0, 1, 0), 1.0), ((0, -1, 0), (-sg * out, 0, 0.95), 0.6)], elbow=elbow)


# -- the fold

def keeper_pose(p):
    p.pose.update({'spine': (3, 6, 0), 'chest': (2, 4, 0), 'head': (9, 6, 0), 'thigh.L': (-8, 0, 3), 'shin.L': (11, 0, 0), 'foot.L': (-3, 14, 0), 'foot.R': (0, -14, 0)})
    s = p.s
    upright(p, 'R', (-0.33 * s, 1.08 * s, 0.24 * s), (-0.36 * s, 1.10 * s, -0.06 * s))
    aim = [((0, -1, 0), (0.42, -0.10, 0.90), 0.9), ((-1, 0, 0), (0.1, -1, 0.1), 0.6)]
    F.both_ends(p, 'L', (((0.40 * s, 1.13 * s, 0.42 * s), (-0.01, -0.09, 0), aim), dict(elbow=(0.36 * s, 1.12 * s, 0.16 * s))), (((0.42 * s, 1.22 * s, 0.46 * s), (-0.01, -0.09, 0), aim), {}))


def shepherd():
    p = Person('shepherd')
    keeper_pose(p)
    P_.person(p, ('human', dict(skin='b', hair='grey', cut='crop', beard='full', years=58, nose=1.15, look=(8, -12), smile=0.7)), {'L': 'flat', 'R': 'grip'}, 'tunic', 'cream', girth=1.05, cape='brown', hem=0.52)
    straw_hat(p)
    crook(p, False)
    return p


def goat():
    p = Person('goat-keeper', h=1.78)
    p.glows = 0.3                                                    # the glow of the crook's lamp (figures.js, shining()); its light on his face is west.py's
    keeper_pose(p)
    P_.tail, brush = lambda *a: None, P_.tail                        # polish/folk.py's, put in place after the one above, hung a fox's brush on him
    P_.person(p, ('goat', dict(look=(4, -8))), {'L': 'flat', 'R': 'grip'}, 'long', 'green', girth=1.0, cape='brown', head_size=1.20, sleeves=1.6, hem=0.14, sash='ochre')
    P_.tail = brush
    crook(p, True)
    return p


WOOL = [('#6a5c48', '#4c4656'), ('#c9bb9c', '#948ca4'), ('#f1e9d4', '#c4bcd0')]
FACE = [('#0f0c0c', '#0c0a10'), ('#2e2624', '#2a2430'), ('#5a4a42', '#4c4250')]


def ewe(name, graze):
    """A blackfaced ewe. Her neck's root is named 'spine', which is what figures.js moves between a pose and its act: she grazes, and now and then looks up."""
    was, sculpt.LEVEL = sculpt.LEVEL, 0.30
    r = C.Rig(name)
    r.bone('body', None, (0, 0.56, 0))
    r.bone('spine', 'body', (0, 0.66, 0.30))
    r.bone('neck', 'spine', (0, 0.80, 0.42))
    r.bone('head', 'neck', (0, 0.88, 0.48))
    r.bone('tail', 'body', (0, 0.66, -0.44))
    lumps = lambda P: 0.026 * (np.abs(noise(P, 0.085, 3)) - 0.30)        # locks no finer than the mesh can carry; the fleece itself is the shader's
    grown = lambda P: np.clip(1.55 - 26 * lumps(P) + 0.22 * noise(P, 0.2, 5) - 0.75 * ease(0.46, 0.34, P[:, 1]), 0, 2)

    def add(bone, f, step, tris, ramp, finish, tint, mat='stone-fur-white', **k):
        r.add(bone, mat, mould(f, step, tris, ramp, finish, tint, **k))
    trunk = blend(0.10, ell((0, 0.585, 0.17), (0.205, 0.215, 0.250)), ell((0, 0.600, -0.06), (0.225, 0.220, 0.290)), ell((0, 0.605, -0.28), (0.200, 0.205, 0.200)), path([(0, 0.68, 0.24), (0, 0.76, 0.36)], [0.140, 0.115]))
    curls = lambda P: lumps(P) + 0.016 * np.abs(noise(P, 0.052, 9))
    curly = lambda P: np.clip(grown(P) - 1.1 * np.clip(0.30 - np.abs(noise(P, 0.052, 9)), 0, 1), 0, 2)
    add('body', trunk.shifted(curls), 0.0110, 7600, WOOL, 'fur', curly, eps=0.007)
    collar = path([(0, 0.70, 0.28), (0, 0.80, 0.41), (0, 0.85, 0.455)], [0.138, 0.118, 0.090])
    add('spine', collar.shifted(curls), 0.0105, 1900, WOOL, 'fur', curly, eps=0.007)
    # the head: a long dry face, a wool cap between ears that stand out level
    h = np.array([0, 0.90, 0.50])
    H = np.eye(4)
    H[:3, 3] = h
    e, er = np.array([0.050, 0.030, 0.050]), 0.0165
    f = blend(0.04, ell((0, 0.012, 0.0), (0.064, 0.066, 0.080)), path([(0, 0.012, 0.040), (0, -0.036, 0.115), (0, -0.070, 0.168)], [0.055, 0.040, 0.030]), both(ell((0.030, -0.028, 0.040), (0.030, 0.040, 0.050))))
    f = blend(0.010, f, both(ell((0.013, -0.074, 0.176), (0.0165, 0.0165, 0.0190))), both(path([(0.020, 0.052, 0.062), (0.044, 0.052, 0.054), (0.062, 0.034, 0.030)], [0.008, 0.0105, 0.008])), both(path([(0.054, -0.004, 0.060), (0.040, -0.030, 0.104)], [0.010, 0.006])))
    f = lids(f, e, er, 44, 0.0096, 0.0158)
    line = [(0, -0.0880, 0.196), (0.013, -0.0900, 0.188), (0.024, -0.0850, 0.158), (0.034, -0.0660, 0.110)]
    holes = both(path([(0.0075, -0.066, 0.199), (0.0165, -0.058, 0.193), (0.0215, -0.056, 0.182)], [0.0030, 0.0034, 0.0014]))
    bare = f
    f = carve(carve(f, both(path(curve(line, 3), 0.0020)), 0.003), holes, 0.002)
    leaf = lambda sg: carve(path([(sg * 0.052, 0.045, -0.015), (sg * 0.100, 0.042, -0.022), (sg * 0.156, 0.016, -0.018)], [0.020, 0.029, 0.006], ((0, 0.5, 0.85), 0.36)), path([(sg * 0.070, 0.050, -0.004), (sg * 0.105, 0.048, -0.010), (sg * 0.142, 0.024, -0.008)], [0.010, 0.0165, 0.003], ((0, 0.5, 0.85), 0.45)), 0.003)      # noqa: E731
    f = blend(0.010, f, leaf(1), leaf(-1))
    rim = both(ell(e, er + 0.003))
    face = lambda P: np.clip(1.05 + 0.45 * noise(P, 0.02, 3) + 0.5 * ease(0.150, 0.190, P[:, 2]) - 1.3 * np.clip(1 - np.maximum(holes.d(P), 0) / 0.003, 0, 1), 0, 2)      # noqa: E731
    add('head', f.through(H), 0.0044, 2300, FACE, 'coat', lambda P: face((P - h).astype(F32)), 'stone-fur-black', dear=lambda P: np.maximum(0.85 * np.clip(1 - rim.d((P - h).astype(F32)) / 0.016, 0, 1), 0.6 * ease(0.60, 0.66, P[:, 2])), hold=0.15)
    for g in heads.rims(e, er, 44, 0.0096, 0.0158, FACE, face, 'coat', heavy=1.3) + heads.lips(bare, line, FACE, face, 'coat', philtrum=(0, -0.070, 0.204)):
        r.add('head', 'stone-fur-black', g.xf(H))
    cap = ell((0, 0.066, -0.016), (0.056, 0.040, 0.062))
    add('head', cap.through(H).shifted(lambda P: 0.5 * lumps(P * 1.6)), 0.0090, 260, WOOL, 'fur', grown)
    for sg in (-1, 1):
        r.add('head', *[(m, g.xf(H)) for m, g in [eye((sg * e[0], e[1], e[2]), er, 'amber', (sg * 22, -3), 0.95, 0.36, 1.9)]][0])
    add('tail', path([(0, 0.70, -0.44), (0, 0.56, -0.50), (0, 0.44, -0.49)], [0.052, 0.050, 0.036]).shifted(lumps), 0.0110, 330, WOOL, 'fur', lambda P: np.clip(1.5 + 0.3 * noise(P, 0.04, 2), 0, 2))
    for sg in (-1, 1):
        for z, back in ((0.20, 0.0), (-0.28, 0.05)):
            x = sg * 0.105
            leg = path([(x, 0.46, z), (x * 1.02, 0.25, z - back + 0.01), (x * 1.0, 0.085, z - back * 0.3), (x, 0.045, z + 0.004)], [0.046, 0.0270, 0.0200, 0.0245])
            add('body', leg, 0.0075, 330, FACE, 'coat', lambda P: np.clip(1.0 + 0.3 * noise(P, 0.03, 1), 0, 2), 'stone-fur-black')
            hoof = blend(0.004, *[path([(x + 0.0125 * t, 0.040, z + 0.004), (x + 0.0145 * t, 0.012, z + 0.022)], [0.0165, 0.0185]) for t in (-1, 1)])
            add('body', hoof, 0.0050, 200, FACE, 'hide', lambda P: np.full(len(P), 0.3), 'stone-fur-black')
    sculpt.LEVEL = was
    if graze:
        pose, act = {'spine': (78, 0, 0), 'neck': (30, 0, 0), 'head': (-22, 0, 0)}, {'spine': (22, 14, 0)}
    else:
        pose, act = {'spine': (2, 0, 0), 'neck': (0, 0, 0), 'head': (6, 0, 0)}, {'spine': (14, -22, 0)}
    return r, pose, act


def pup(name, coat, size, rest):
    """One of the litter: companions.py's dog, small, big in the head."""
    spec = companions.COATS.setdefault(name, {**companions.COATS[coat], 'size': size})
    del spec
    r, poses = companions.dachshund(name)
    for i, (bone, mat, g) in enumerate(r.parts):                       # a pup's head and paws are ahead of the rest of it
        grow = 1.30 if bone in ('head', 'jaw', 'ear.L', 'ear.R') else 1.14 if 'paw' in bone else 1.0
        if grow > 1:
            at = np.array(r.bones['head' if grow > 1.2 else bone][1])
            M = np.diag([grow, grow, grow, 1.0])
            M[:3, 3] = at - at * grow
            r.parts[i] = (bone, mat, g.xf(M))
    return r, poses[rest], poses['down'][rest]


HIDES = {
    'teal': None,
    'red': [('#4a141a', '#40121c'), ('#b0403a', '#b43c3c'), ('#e09a60', '#d88a60'), ('#ecc880', '#d0a468')],
    'gold': [('#4a3210', '#4a3010'), ('#b08530', '#b88430'), ('#e2c878', '#d8b464'), ('#f0dfae', '#e0c88c')],
}
LIMBS = {'neck0': 'spine', 'neck1': 'chest', 'wing.L': 'upperarm.L', 'wing-fore.L': 'forearm.L', 'wing-hand.L': 'hand.L', 'wing.R': 'upperarm.R', 'wing-fore.R': 'forearm.R', 'wing-hand.R': 'hand.R', 'tail1': 'tail', 'tail2': 'tail2'}      # figures.js moves a person's bones: these are given their names


def hatchling(name, hide, size, pose, act):
    """A young dragon that stretches: its wings are what figures.js takes for arms, its neck for a back."""
    was = companions.HIDE
    companions.HIDE, sculpt.LEVEL = HIDES[hide] or was, 0.165          # seven of them in a frame
    r = companions.wyrmling(name, size)
    companions.HIDE = was
    name_ = lambda b: LIMBS.get(b, b)
    r.bones = {name_(b): (parent and name_(parent), at) for b, (parent, at) in r.bones.items()}
    r.parts = [(name_(b), m, g) for b, m, g in r.parts]
    return r, {name_(b): v for b, v in pose.items()}, {name_(b): v for b, v in act.items()}


SPREAD = dict(C.wing_pose(0.45, 30))
FOLDED = dict(C.wing_pose(0.82, 8))


def stretching():
    return hatchling('hatch-stretch', 'teal', 0.34, {**C.D_STAND, **FOLDED, 'neck0': (-12, 0, 0), 'neck1': (-8, 0, 0), 'head': (18, 0, 0), 'tail1': (-6, 22, 0), 'tail2': (-4, 26, 0), 'tail3': (0, 26, 0)}, {**SPREAD, 'neck0': (-26, 0, 0), 'neck1': (-14, 0, 0)})


def pouncing():
    return hatchling('hatch-pounce', 'red', 0.32, {**C.wing_pose(0.55, 26), 'body': (13, 0, 0), 'neck0': (34, 10, 0), 'neck1': (16, 6, 0), 'neck2': (-8, 0, 0), 'head': (-26, 0, 0), 'fore.L': (-28, 0, 0), 'fore-low.L': (12, 0, 0), 'fore.R': (-20, 0, 0), 'hind.L': (-13, 0, 0), 'hind.R': (-13, 0, 0), 'tail0': (-22, 0, 0), 'tail1': (-14, -16, 0), 'tail2': (-6, -24, 0), 'tail3': (0, -26, 0)}, {**C.wing_pose(0.45, 40), 'neck0': (16, -8, 0), 'neck1': (6, 0, 0)})


def another(name, of, size, pose, act, hide=None, shut=False, own=None):
    """One more of the litter, who fetches no body: every part is of's, in a pose, a size and a hide of its own (figures.js, like.whole). own: what it has besides."""
    was, sculpt.LEVEL = sculpt.LEVEL, 0.05
    r = C.dragon(name, size)
    sculpt.LEVEL = was
    r.parts = []
    own(r, size)
    name_ = lambda b: LIMBS.get(b, b)
    r.bones = {name_(b): (parent and name_(parent), at) for b, (parent, at) in r.bones.items()}
    r.parts = [(name_(b), m, g) for b, m, g in r.parts]
    theirs = (HIDES['red'] if of == 'hatch-pounce' else companions.HIDE)[1][0]
    ramp = HIDES[hide] if hide else HIDES['red'] if of == 'hatch-pounce' else companions.HIDE
    like = {'whole': of, 'dye': [[theirs, [list(c) for c in ramp]]] if hide else [], **({'shut': [list(c) for c in ramp[:3]]} if shut else {})}
    return r, {name_(b): v for b, v in pose.items()}, {name_(b): v for b, v in act.items()}, like


def collar(r, s):
    """A cord round the neck with a bell on it."""
    a, b = np.array([0, 1.02, 0.645]) * s, np.array([0, 0.24, 0.13])
    up = b / np.linalg.norm(b)
    across, front = np.array([1.0, 0, 0]), np.array([0, -up[2], up[1]])
    ring = [tuple(a + s * 0.128 * (math.sin(t) * across + math.cos(t) * front)) for t in np.linspace(0, 2 * math.pi, 15)]
    r.add('neck1', 'stone-cloth-red', P_.shell(tube(ring, 0.020 * s, 5), [('#4a141a', '#5a1a24'), ('#a03028', '#b04038')], 'weave', 1.0))
    bell = tkit.lathe([(0, 0.0), (0.020, 0.0), (0.030, -0.020), (0.036, -0.060), (0.050, -0.078), (0, -0.070)], 9)
    M = np.eye(4)
    M[:3, :3] *= s * 1.15
    M[:3, 3] = a + s * 0.150 * front
    r.add('neck1', 'stone-gold', P_.shell(bell, P_.GOLD, 'metal', 1.0).xf(M))


def bowl(r, s):
    """The keeper's bowl of milk, on the ground before it: laid by the body, which keeps still while it drinks."""
    collar(r, s)
    M = np.linalg.inv(np.array(r.matrices(DRINKS)['body'])) @ np.array(tkit.shift(0, 0.004, 1.30 * s))
    size = np.diag([1.25, 1.15, 1.25, 1.0])
    r.add('body', 'stone-clay', P_.shell(F.bowl(), F.CLAY, 'plain', 1.1).xf(M @ size))
    r.add('body', 'stone-fur-white', P_.shell(cylinder(0.104, 0.004, (0, 0.072, 0), 13, 0), [('#d8d0c0', '#b8b4c8'), ('#f4eee0', '#e4e0f0')], 'wet', 0.9).xf(M @ size))


def chaff(r, s):
    """What of the nest sticks to a sleeper."""
    rr = np.random.default_rng(int(s * 1000))
    stalks = [tube([tuple(q), tuple(q + d * 0.5 + [0, 0.012, 0]), tuple(q + d)], 0.0062 * s / 0.33, 3) for q, d in ((np.array([rr.uniform(-0.12, 0.12), 0.90 + 0.01 * k, rr.uniform(-0.4, 0.2)]) * s, np.array([rr.uniform(-0.2, 0.2), 0.02, rr.uniform(-0.2, 0.2)]) * s) for k in range(4))]
    r.add('body', 'stone-straw', P_.shell(join(*stalks), [('#7a5c2c', '#6a5440'), ('#d2ae66', '#b09468')], 'plain', 0.9))


def curled(way):
    """Asleep in a ring: the legs under it, neck and tail laid round to one side along the ground till the nose is on the tail. way: 1 to its left, -1 to its right."""
    r = C.dragon('curled', 1.0)
    pose = {'body': (0, 0, 6 * way), **companions.shut_wings()}
    for side in 'LR':
        pose.update({'fore.' + side: (42, 0, 0), 'fore-low.' + side: (-128, 0, 0), 'fore-paw.' + side: (86, 0, 0), 'hind.' + side: (-58, 0, 0), 'hind-low.' + side: (136, 0, 0), 'hind-paw.' + side: (-78, 0, 0)})
    pose = companions.laid(r, pose, ['neck0', 'neck1', 'neck2', 'neck3', 'head'], [30 * way, 52 * way, 56 * way, 40 * way, 22 * way], [0.68, 0.56, 0.51, 0.50, 0.44], (0, 1.40, 1.26))
    pose = companions.laid(r, pose, ['tail0', 'tail1', 'tail2', 'tail3'], [-40 * way, -52 * way, -54 * way, -44 * way], [0.47, 0.41, 0.40, 0.39], (0, 0.24, -2.1))
    return pose, {'neck0': (pose['neck0'][0] - 2, 30 * way, 0)}      # a breath


# At a bowl put down for it, one forefoot before the other.
DRINKS = {**companions.shut_wings(), 'body': (4, 0, 0), 'neck0': (78, 0, 0), 'neck1': (6, 0, 0), 'neck2': (0, 0, 0), 'head': (-52, 0, 0), 'fore.L': (-16, 0, 0), 'fore-low.L': (8, 0, 0), 'fore.R': (14, 0, 0), 'hind.L': (12, 0, 0), 'hind.R': (-10, 0, 0), 'tail0': (6, 14, 0), 'tail1': (8, 20, 0), 'tail2': (0, 24, 0), 'tail3': (0, 24, 0)}
SITS = {**companions.shut_wings(), 'body': (-34, 0, 0), 'neck0': (10, 0, 0), 'neck1': (4, 0, 0), 'neck2': (10, 0, 0), 'head': (22, 24, 10), 'fore.L': (34, 0, 0), 'fore.R': (34, 0, 0), 'hind.L': (-28, 0, 0), 'hind-low.L': (74, 0, 0), 'hind-paw.L': (-12, 0, 0), 'hind.R': (-28, 0, 0), 'hind-low.R': (74, 0, 0), 'hind-paw.R': (-12, 0, 0), 'tail0': (30, 0, 0), 'tail1': (8, 30, 0), 'tail2': (0, 36, 0), 'tail3': (0, 36, 0)}
LITTER = {                                                            # {figure: (whose body, size, pose, act, hide, eyes shut, what it has, how low)}
    'hatch-heap-a': ('hatch-stretch', 0.36, *curled(1), None, True, chaff, 0.350), 'hatch-heap-b': ('hatch-pounce', 0.33, *curled(-1), None, True, chaff, 0.350), 'hatch-heap-c': ('hatch-stretch', 0.30, *curled(1), 'gold', True, chaff, 0.350),
    'hatch-gold': ('hatch-stretch', 0.35, SITS, {'head': (26, -30, -8), 'neck0': (6, -12, 0)}, 'gold', False, collar, 0.085),
    'hatch-drink': ('hatch-pounce', 0.36, DRINKS, {'neck0': (72, 0, 0), 'head': (-44, 0, 0)}, None, False, bowl, 0.0),
}


# -- the wall

def lookout_pose(p, brow=0.150):
    s = p.s
    p.pose.update({'spine': (4, 0, 0), 'chest': (3, 0, 0), 'head': (-3, 8, 0), 'thigh.R': (-7, 0, -3), 'shin.R': (9, 0, 0), 'foot.R': (-2, -16, 0), 'foot.L': (0, 12, 0)})
    brow = p.at('head', -0.050, brow, 0.128)
    F.rests(p, 'R', brow, (0.012, -0.120, 0.0), [((1, 0, 0), (0.0, -1.0, -0.25), 0.8), ((0, -1, 0), (0.92, 0.10, 0.30), 0.9)], elbow=p.at('upperarm.R', -0.17, 0.02, 0.16))
    F.both_ends(p, 'L', (((0.16 * s, 1.10 * s, 0.27 * s), (-0.02, -0.085, 0.0), [((0, -1, 0), (-0.75, 0.10, 0.55), 0.8), ((-1, 0, 0), (0.0, 1.0, -0.2), 0.7)]), dict(elbow=(0.28 * s, 1.10 * s, 0.02))), (((0.17 * s, 1.15 * s, 0.27 * s), (-0.02, -0.085, 0.0), [((0, -1, 0), (-0.75, 0.10, 0.55), 0.8), ((-1, 0, 0), (0.0, 1.0, -0.2), 0.7)]), {}))


def tally(p):
    """The tablet in the left hand, its wax up."""
    wood, wax = tablet()
    M = np.eye(4)
    M[:3, :3] = np.stack([(0, 0, 1), (-1, 0, 0), (0, -1, 0)], axis=1)
    for bm, ramp, mat, finish in ((wood, WOOD, 'stone-timber', 'wood'), (wax, WAX, 'stone-dark', 'hide')):
        held(p, 'L', mat, geo(bm).xf(M), ramp, finish, 0.8, at=(-0.034, -0.105, 0.0))


def lookout():
    p = Person('lookout')
    lookout_pose(p)
    P_.person(p, ('human', dict(skin='a', hair='sandy', cut='shorn', beard='stubble', years=34, iris='green', nose=1.1, jaw=1.08, look=(4, 2))), {'L': 'cup', 'R': 'flat'}, 'tunic', 'red', girth=1.12, cape='teal', shoe='boot', hem=0.52)
    tally(p)
    return p


def cat_watch():
    p = Person('cat-watch', h=1.60)
    lookout_pose(p, 0.178)
    P_.person(p, ('cat', dict(look=(4, 2), coat='smoke')), {'L': 'cup', 'R': 'flat'}, 'tunic', 'teal', girth=0.92, cape='violet', head_size=1.14, sleeves=1.5, hem=0.46, sash='red')
    tally(p)
    return p


# -- the builders' yard

def clerk_pose(p, reach):
    """At the board's end: a peg going home with the right hand, the tablet on the left arm. reach: the square, as the figure sees it."""
    s = p.s
    p.pose.update({'spine': (4, -12, 0), 'chest': (2, -10, 0), 'head': (-4, -16, 0), 'thigh.R': (-10, 0, -3), 'shin.R': (12, 0, 0), 'foot.R': (-2, -14, 0), 'foot.L': (0, 12, 0)})
    aim = [((0, -1, 0), np.array(reach) - p.at('upperarm.R'), 0.9)]
    F.both_ends(p, 'R', ((reach, (0.066, -0.122, 0.036), aim), {}), ((np.array(reach) + [0.05, -0.10, 0.12], (0.066, -0.122, 0.036), aim), {}))
    F.rests(p, 'L', (0.15 * s, 1.10 * s, 0.26 * s), (-0.02, -0.085, 0.0), [((0, -1, 0), (-0.70, 0.12, 0.60), 0.8), ((-1, 0, 0), (0.0, 1.0, -0.2), 0.7)], elbow=(0.28 * s, 1.10 * s, 0.0))
    ball_ = geo(tkit.ball(0.021, (0, 0, 0), 2))
    return ball_


def clerk(reach):
    p = Person('clerk')
    peg = clerk_pose(p, reach)
    P_.person(p, ('human', dict(skin='c', hair='brown', cut='shorn', beard='stubble', years=31, nose=1.2, jaw=0.92, smile=0.7, look=(-10, 6))), {'L': 'cup', 'R': 'pinch'}, 'long', 'blue', girth=0.98, shoe='boot', hem=0.20, sash='ochre')
    tally(p)
    held(p, 'R', 'stone-fruit-red', peg, [('#8a2a1c', '#8a2a1c'), ('#d0452f', '#d0452f')], 'plain', 0.9, at=(-0.064, -0.126, 0.036))
    return p


def fox_clerk(reach):
    p = Person('fox-clerk', h=1.66)
    peg = clerk_pose(p, reach)
    P_.person(p, ('fox', dict(look=(-8, 4), coat='cross')), {'L': 'cup', 'R': 'pinch'}, 'long', 'ochre', girth=0.92, head_size=1.16, sleeves=1.55, hem=0.16, sash='violet')
    F.glasses(p, 1.16)
    tally(p)
    held(p, 'R', 'lit-magenta', peg, [('#ff8ade', '#ff8ade'), ('#ffb0ea', '#ffb0ea')], 'lit', 0.9, at=(-0.064, -0.126, 0.036))
    return p


STRUCK = np.array([0.02, 1.17, 0.50])                                # the punch's head, as the mason sees it; it stands on the stone 0.27 m under


def dressing(p):
    """Mallet and punch: the right arm forecourt.strike()'s, the left closed round the punch it falls on."""
    was, F.anvil = F.anvil, lambda M: STRUCK - np.array([0, 0.030, 0])
    F.strike(p, np.eye(4))
    F.anvil = was
    p.pose['head'], way = (17, 4, 0), np.array([0.10, 0.93, -0.36])
    grip = STRUCK - way * 0.135
    aims = [((0, 0, 1), way, 1.2)]
    x = None
    for ends in (p.pose, p.act):
        pose = {**p.pose, **{b: p.act[b] for b in ('spine', 'chest') if ends is p.act}}
        a, x = p.reach('L', grip, GRIP, aims, start=x, pose=pose, elbow=(0.36, 1.08, 0.18))
        ends.update(a)


def cutting(p):
    wood, head = F.hammer()
    held(p, 'R', 'stone-timber', wood, WOOD, 'wood', 0.7)
    held(p, 'R', 'stone-iron', head, IRON, 'metal', 0.6, smooth=25)
    s = 1 / p.s
    held(p, 'L', 'stone-iron', tube([(0, 0, 0.125 * s), (0, 0, -0.09 * s), (0, 0, -0.165 * s)], [0.0125, 0.0115, 0.003], 7), IRON, 'metal', 0.55)


def mason():
    p = Person('mason', bulk=1.08)
    dressing(p)
    P_.person(p, ('human', dict(skin='b', hair='grey', cut='fringe', beard='full', years=52, jaw=1.05, wide=1.03, look=(0, -14))), {'L': 'grip', 'R': 'grip'}, 'tunic', 'green', girth=1.20, leather='leather', sleeves=0.5)
    cutting(p)
    return p


def boar_mason():
    p = Person('boar-mason', bulk=1.22)
    dressing(p)
    p.pose['head'] = (6, 20, 6)                                      # his snout out of the mallet's way
    P_.person(p, ('boar', dict(look=(0, -8))), {'L': 'grip', 'R': 'grip'}, 'tunic', 'blue', girth=1.22, leather='leather', head_size=1.14, sleeves=0.5)
    cutting(p)
    return p


def treading(p):
    """One foot up a tread, the body into the climb, arms swinging against the legs."""
    s = p.s
    p.pose.update({'spine': (13, 5, 0), 'chest': (6, 5, 0), 'head': (-8, -4, 0), 'thigh.L': (-38, 0, 2), 'shin.L': (40, 0, 0), 'foot.L': (-14, 4, 0), 'thigh.R': (13, 0, -2), 'shin.R': (12, 0, 0), 'foot.R': (-6, -6, 0)})
    side = lambda sg, fwd, y: ((sg * 0.25 * s, y * s + p.lift, fwd * s), (0, -0.085, 0), [((0, -1, 0), (-0.15 * sg, 0.1 if fwd > 0.2 else -0.7, 0.9), 0.6)])
    F.both_ends(p, 'R', (side(-1, 0.44, 1.14), {}), (side(-1, 0.26, 0.98), {}))
    F.both_ends(p, 'L', (side(1, 0.10, 0.92), {}), (side(1, 0.34, 1.06), {}))


def treader(lift):
    p = Person('treader', bulk=1.05, lift=lift)
    treading(p)
    P_.person(p, ('human', dict(skin='b', hair='black', cut='crop', beard='stubble', years=26, jaw=1.05, look=(0, 0))), {'L': 'fist', 'R': 'fist'}, 'tunic', 'cream', girth=1.20, sleeves=0.40, hem=0.66)
    return p


def badger_treader(lift):
    p = Person('badger-treader', h=1.58, bulk=1.16, lift=lift)
    treading(p)
    P_.person(p, ('badger', {}), {'L': 'fist', 'R': 'fist'}, 'tunic', 'green', girth=1.16, belly=0.5, head_size=1.14, sleeves=0.5, sash='red', hem=0.62)
    return p


# -- the washing

def hanging(p, line):
    """Both hands up at a sheet's corner on the line. line: how high it is, how far before the figure."""
    y, z = line
    p.pose.update({'spine': (-4, 0, 0), 'chest': (-5, 0, 0), 'head': (-14, 6, 0), 'foot.L': (0, 10, 0), 'foot.R': (0, -10, 0), 'thigh.L': (-5, 0, 2), 'shin.L': (7, 0, 0)})
    aim = lambda sg: [((0, -1, 0), (-0.25 * sg, 0.75, 0.60), 0.8)]
    F.both_ends(p, 'R', (((-0.215, y, z), RPINCH, aim(-1)), dict(start=[-120, 0, -10, -50, 0, 0, 0, 0])), (((-0.215, y + 0.02, z), RPINCH, aim(-1)), {}))
    a, _ = p.reach('L', (0.215, y, z), P_.PINCH, aim(1), start=[-120, 0, 10, -50, 0, 0, 0, 0])
    p.pose.update(a)
    if p.rig.name == 'mouse-laundress':                                # she hears who comes up the path: a cheek and an ear over her shoulder
        p.pose['head'] = (-6, 62, 0)


RPINCH = (-P_.PINCH[0], P_.PINCH[1], P_.PINCH[2])


def laundress():
    p = Person('laundress', h=1.66, bulk=0.92)
    hanging(p, (1.905, 0.385))
    P_.person(p, ('human', dict(skin='c', hair='auburn', cut='parted', years=33, jaw=0.86, brow=0.62, nose=0.75, wide=0.96, smile=0.75, look=(0, 8))), {'L': 'pinch', 'R': 'pinch'}, 'long', 'red', girth=0.88, hem=0.14, sash='cream')
    kerchief(p, 'cream')
    return p


def mouse_laundress():
    box = 0.55
    p = Person('mouse-laundress', h=1.24, lift=box)
    hanging(p, (1.905, 0.385))
    P_.person(p, ('mouse', dict(look=(0, 6), coat='hazel')), {'L': 'pinch', 'R': 'pinch'}, 'long', 'red', girth=0.92, head_size=1.34, hem=0.16, sash='cream', sleeves=0.8)
    s = 1.0
    crate = join(*[block(-0.27 * s, 0.27 * s, -box + 0.01 + 0.18 * k, -box + 0.16 + 0.18 * k, sz * 0.19 - 0.012, sz * 0.19 + 0.012, bevel=0.004) for k in range(3) for sz in (-1, 1)], *[block(sx * 0.258 - 0.012, sx * 0.258 + 0.012, -box + 0.01 + 0.18 * k, -box + 0.16 + 0.18 * k, -0.18, 0.18, bevel=0.004) for k in range(3) for sx in (-1, 1)], *[block(-0.275, 0.275, -0.022, -0.002, -0.205 + 0.104 * k, -0.107 + 0.104 * k, bevel=0.004) for k in range(4)])
    p.rig.add('pelvis', 'stone-timber', P_.shell(crate, WOOD, 'wood', 0.75, 25))
    return p


# -- all of them

def cast(layer, at, only=None):
    """{figure id: (rig, 4x4, pose, lift, more)}. at: {id: (x, z, yaw, more numbers)} (west.py PEOPLE)."""
    sculpt.LEVEL = 0.235                                               # their clothes are plainer than the forecourt's, for a dozen of them come with one district; their faces are not (faces())
    who = {
        'day': {'shepherd': shepherd, 'lookout': lookout, 'clerk': clerk, 'mason': mason, 'treader': treader, 'laundress': laundress},
        'night': {'shepherd': goat, 'lookout': cat_watch, 'clerk': fox_clerk, 'mason': boar_mason, 'treader': badger_treader, 'laundress': mouse_laundress},
    }[layer]
    out = {}
    names = {'shepherd': 'goat-keeper', 'lookout': 'cat-watch', 'clerk': 'fox-clerk', 'mason': 'boar-mason', 'treader': 'badger-treader', 'laundress': 'mouse-laundress'}
    who = {id_: make for id_, make in who.items() if not only or (id_ if layer == 'day' else names[id_]) in only}
    for id_, make in who.items():
        sculpt.LEVEL = 0.235 if layer == 'day' else 0.205             # fur asks for the more of a figure's triangles, robes for fewer
        x, z, yaw, *more = at[id_]
        p = make(*more)
        out[p.rig.name] = (p.rig, place(x, 0, z, yaw), p.pose, p.lift, {'act': p.act, **({'glows': p.glows} if hasattr(p, 'glows') else {})})
    beasts = {'day': {'ewe-graze': lambda: ewe('ewe-graze', True), 'ewe-stand': lambda: ewe('ewe-stand', False)}, 'night': {'hatch-stretch': stretching, 'hatch-pounce': pouncing}}[layer]
    for name, make in beasts.items():
        if only and name not in only:
            continue
        r, pose, act = make()
        x, z, yaw, *more = at[name]
        out[name] = (r, place(x, 0, z, yaw), pose, more[0] if more else 0.0, {'act': act, 'calm': 0.45})
    for name, (of, size, pose, act, hide, shut, own, low) in LITTER.items() if layer == 'night' else ():
        if only and name not in only:
            continue
        r, pose, act, like = another(name, of, size, pose, act, hide, shut, own)
        x, z, yaw = at[name]
        out[name] = (r, place(x, 0, z, yaw), pose, -low * size, {'act': act, 'calm': 0.0 if shut else 0.45, 'like': like})
    if layer == 'day':
        sculpt.LEVEL = 0.27
        for name, coat, size, rest in (('pup-red', 'dachshund-2', 0.86, 'lie'), ('pup-black', 'dachshund-1', 0.82, 'sit')):
            if only and name not in only:
                continue
            r, pose, down = pup(name, coat, size, rest)
            x, z, yaw = at[name]
            out[name] = (r, place(x, 0, z, yaw), pose, down, {})
    for name, (rig, *_) in out.items():
        print('FIGURE %s: %d triangles' % (name, rig.tris()), flush=True)
    return out
