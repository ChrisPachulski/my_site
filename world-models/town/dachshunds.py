# The three dachshunds by the steps: the owner's own, Ruby, Moose and Poppy, grown. All three are smooth. What tells them apart is said in
# DOGS, dog by dog: the build, the head, the ears, the nose, the eyes, the coat and the collar. The body is one, in the rig's own units (1.2 is a dog 0.29 m
# at the shoulder); a dog's own length, neck and head come of bent(), which moves what was made and its joints together.
#
# It is one skin: a corner goes with the bone it is by (hung()), and between two bones with one that turns a share of the way ('chest~33': a third of
# what the chest turns; figures.js turns them too). So no joint of it opens, however it lies.
#
# Lying down it has another body: a curled or a couched dog is another shape, and no joint bends one into the other. That body goes with the bone 'laid', and
# figures.js draws the one or the other (KEPT: what there is of a dog that lies). Its eyelids are caps over the balls of its eyes, on a bone of their own.
#
#   held(rig, rest)   the rig with the one body alone, for whoever is made in one pose
#   dachshund(name)   (rig, poses): poses has stand, run, sit and lie, each its own, and how far down the last two let it (figures.js)
import math

import numpy as np
from mathutils import Euler, Matrix, Quaternion

import cast as C
import heads
import sculpt
import tkit
from heads import ease
from sculpt import F32, Skin, blend, both, carve, curve, ell, mirrored, mould, noise, path, within

HEAD = np.array([0.0, 0.306, 0.236])                                  # the head's joint
BODY = 0.176                                                          # and how high the body's is
TONES = 17                                                            # colours a dog has at most: a corner's place on them is told in steps of 16 of 255

# size, sink of the whole dog; how far its root goes down when it lies
# girth, tuck, longer, neck    how stout it is; how far its loin is drawn up; what its back has more than the breed's, and its neck, up and ahead
# head, skull, dome, muzzle    how large its head; how wide its skull; how high its crown; its muzzle's length, width and depth
# eye        [the ball's radius, how far round to the side it looks, half the opening's width and height, its slant, then its six colours: pupil, ring, iris dark and light, shade, white]
# ears       hang: the middle line of one from its root to its tip, half its width; flip: the right one is thrown back over itself
# nose       its size, its two colours; rim: the lids' and lips' edge
# coat       points: [body, its dark, its light in the sun, tan, tan's dark]; red: [body, back, belly, throat, the dark hairs]; wear: figures.js's finish for it
DOGS = {
    'dachshund-1': {                                                    # Ruby: stout, broad in the head, black and rust, one ear thrown back
        'size': 1.24, 'sink': 0.090, 'girth': 1.13, 'tuck': -0.006, 'longer': 0.000, 'neck': (-0.016, -0.004), 'head': 1.10,
        'skull': 1.08, 'dome': 0.000, 'muzzle': (0.95, 1.14, 1.10),
        'eye': (0.0112, 33, 0.0100, 0.0066, 6, ('#030202', '#0c0604', '#1c0e08', '#38200f', '#070404', '#070404')),
        'ears': {'hang': [(0.0270, 0.0430, -0.013), (0.0510, 0.0475, -0.013), (0.0650, 0.0320, -0.010), (0.0690, -0.0020, -0.005), (0.0640, -0.0400, -0.006)], 'wide': 0.0410, 'flip': True},
        'nose': (1.10, [('#0a0a0b', '#0c0a10'), ('#2a2627', '#34303c')]), 'rim': '#0a0808',
        'kind': 'points', 'coat': ('#0e0e12', '#08080a', '#23242b', '#6a4429', '#3c2417'), 'wear': 'gloss', 'collar': ('#3c0e0e', '#6e1a18', '#8e3029'),
    },
    'dachshund-2': {                                                    # Moose: long and lean, a long narrow muzzle, cool chocolate, liver nose, lighter eyes
        'size': 1.22, 'sink': 0.088, 'girth': 0.95, 'tuck': 0.010, 'longer': 0.036, 'neck': (-0.008, 0.004), 'head': 1.06,
        'skull': 0.95, 'dome': -0.002, 'muzzle': (1.12, 0.95, 0.98),
        'eye': (0.0108, 35, 0.0096, 0.0058, 7, ('#070403', '#170d07', '#2e1c10', '#4a311b', '#0c0705', '#0c0705')),
        'ears': {'hang': [(0.0250, 0.0410, -0.016), (0.0485, 0.0450, -0.016), (0.0620, 0.0290, -0.012), (0.0655, -0.0060, -0.006), (0.0605, -0.0430, -0.007)], 'wide': 0.0380, 'flip': False},
        'nose': (1.00, [('#2e1a17', '#2e1a17'), ('#77534b', '#77534b')]), 'rim': '#35201b',
        'kind': 'points', 'coat': ('#271d18', '#19120f', '#463a34', '#6e4a2f', '#432b1d'), 'wear': 'sleek', 'collar': ('#0c3a42', '#1a5e6a', '#3c848c'),
    },
    'dachshund-3': {                                                    # Poppy: the least of them, red gold, a rounder crown, great dark eyes, a fine muzzle
        'size': 1.10, 'sink': 0.110, 'girth': 0.92, 'tuck': 0.009, 'longer': 0.006, 'neck': (-0.012, -0.002), 'head': 1.10,
        'skull': 0.97, 'dome': 0.0045, 'muzzle': (1.08, 0.86, 0.90),
        'eye': (0.0118, 36, 0.0106, 0.0078, 5, ('#030202', '#080403', '#120905', '#241309', '#070404', '#070404')),
        'ears': {'hang': [(0.0270, 0.0450, -0.018), (0.0495, 0.0490, -0.017), (0.0650, 0.0370, -0.011), (0.0690, 0.0050, -0.005), (0.0640, -0.0330, -0.005)], 'wide': 0.0380, 'flip': False},
        'nose': (0.92, [('#0a0a0b', '#0c0a10'), ('#2a2627', '#34303c')]), 'rim': '#1a100c',
        'kind': 'red', 'coat': ('#835839', '#553827', '#a57d57', '#b08d68', '#22160f'), 'wear': 'dusted', 'collar': ('#1a1e28', '#323a4a', '#5a6474'),
    },
}
COATS = DOGS                                                          # the pups at the fold borrow one (districts/west_cast.py)


# -- the bones, and those between them

BETWEEN = [('chest', (50,)), ('neck', (50, 99)), ('head', (50,)), ('fore-low.L', (50,)), ('fore-low.R', (50,)), ('hind.L', (33, 67)), ('hind.R', (33, 67))]      # 32 in all with the rest, which is what figures.js has room for
KEPT = {'neck', 'head~50', 'head', 'ear.L', 'ear.R', 'lids', 'laid'}  # what there is of a dog that lies: the trunk's own end goes with neck~99, which is not among them
EYE = np.array([0.0282, 0.0318, 0.0455])                              # its left eye, from the head's joint
SHUT = 96                                                             # how far an eyelid comes down, degrees


class Hide(Skin):
    """A skin whose corners go with different bones: B has the number of each vertex's bone in its rig."""
    __slots__ = ('B',)

    def __init__(self, g, B):
        super().__init__(g.V, np.asarray(g.L).reshape(-1, 3), g.N, g.K, g.ramp, g.finish)
        self.B = B

    def bones(self, names):
        return {names[i] for i in np.unique(self.B)}

    def xf(self, M):
        return Hide(super().xf(M), self.B)

    def posed(self, W):
        """This skin where W, a matrix a bone in the rig's order, puts it."""
        W = np.array(W)[self.B]
        V = np.einsum('nij,nj->ni', W[:, :3, :3], self.V) + W[:, :3, 3]
        N = np.einsum('nij,nj->ni', W[np.asarray(self.L)][:, :3, :3], self.N)
        return Skin(V, np.asarray(self.L).reshape(-1, 3), N, self.K, self.ramp, self.finish)


class DogRig(C.Rig):
    def matrices(self, pose):
        """C.Rig's, and a bone between two ('chest~33') turned that share of its pose."""
        out = {}
        for b, (parent, head) in self.bones.items():
            name, _, share = b.partition('~')
            q = Euler([math.radians(v) for v in pose.get(name, (0, 0, 0))], 'XYZ').to_quaternion()
            if share:
                q = Quaternion().slerp(q, int(share) / 100)
            L = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head)
            out[b] = out[parent] @ L if parent else L
        return out


def dog_rig(name, dog):
    r = DogRig(name)
    size = dog['size']

    def b(n, up, *at):
        p = bent(dog, np.array([at], dtype=float), n == 'head' or up == 'head')[0]
        r.bone(n, up, tuple(float(v) * size for v in p))
        for share in dict(BETWEEN).get(n, ()):
            r.bone('%s~%d' % (n, share), up, tuple(float(v) * size for v in p))
    b('body', None, 0, BODY, -0.110)
    b('chest', 'body', 0, 0.184, 0.004)
    b('neck', 'chest', 0, 0.210, 0.128)
    b('head', 'neck', *HEAD)
    b('tail', 'body', 0, 0.196, -0.226)
    b('tail2', 'tail', 0, 0.212, -0.325)
    for sg, side in ((-1, 'R'), (1, 'L')):
        b('ear.' + side, 'head', sg * 0.036, HEAD[1] + 0.043, HEAD[2] - 0.013)
        b('fore.' + side, 'chest', sg * 0.046, 0.146, 0.114)
        b('fore-low.' + side, 'fore.' + side, sg * 0.050, 0.084, 0.092)
        b('fore-paw.' + side, 'fore-low.' + side, sg * 0.047, 0.030, 0.108)
        b('hind.' + side, 'body', sg * 0.042, 0.160, -0.180)
        b('hind-low.' + side, 'hind.' + side, sg * 0.055, 0.098, -0.142)
        b('hind-paw.' + side, 'hind-low.' + side, sg * 0.052, 0.052, -0.204)
    b('lids', 'head', *(HEAD + EYE * [0, 1, 1]))
    r.bone('laid', None, (0.0, 0.0, 0.0))
    return r


# -- one dog's own shape

def bent(dog, P, head=False):
    """Points of the common dog where this one has them. head: of its head and ears, which go with their joint and not with the neck."""
    P = np.array(P, dtype=float)
    up, on = dog['neck']
    out = P.copy()
    h = P - HEAD
    long, wide, deep = dog['muzzle']
    m = ease(0.040, 0.085, h[:, 2])
    q = h * dog['head']
    own = np.stack([q[:, 0] * ((1 - m) * dog['skull'] + m * wide),
                    0.008 + (q[:, 1] - 0.008) * (1 - m + m * deep) + dog['dome'] * np.exp(-((q[:, 2] - 0.004) / 0.036) ** 2) * ease(0.024, 0.060, q[:, 1]),
                    q[:, 2] + (long - 1) * np.maximum(q[:, 2] - 0.050, 0)], axis=1) + HEAD + [0, up, on]
    if head is True:
        return own
    k = ease(0.215, 0.300, P[:, 1]) * ease(0.06, 0.12, P[:, 2])
    out[:, 1] += up * k
    out[:, 2] += on * k - dog['longer'] * ease(0.060, -0.100, P[:, 2])
    return out if head is False else out + (own - out) * np.asarray(head(P))[:, None]


def moved(dog, g, head):
    """A skin through bent(), its normals too."""
    V, h = np.asarray(g.V, dtype=float), 0.0008
    J = np.stack([(bent(dog, V + e, head) - bent(dog, V - e, head)) / (2 * h) for e in np.eye(3) * h], axis=2)
    N = np.einsum('nji,nj->ni', np.linalg.inv(J)[np.asarray(g.L)], g.N)
    return Skin(bent(dog, V, head), np.asarray(g.L).reshape(-1, 3), N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], g.K, g.ramp, g.finish)


# -- its coat, in colours

def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=float) / 255


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[:, None]


def far(P, at, r):
    """How far inside an egg about at each spot is, in metres, left and right alike: above 0 in it."""
    q = np.stack([np.abs(P[:, 0]) - at[0], P[:, 1] - at[1], P[:, 2] - at[2]], axis=1) / np.array(r)
    return (1 - np.linalg.norm(q, axis=1)) * min(r)


def hairs(P, deep=0.0035):
    """An edge between two colours as short hair makes it: how far it is off its line at each spot, metres."""
    q = np.array(P, dtype=F32) * [1.0, 1.0, 0.35]
    return deep * (0.65 * noise(q, 0.0032, 5) + 0.35 * noise(q, 0.0075, 6))


# How high the tan stands on the side of a face, back to front: it lies along the lips and the cheek, and the top of the muzzle is dark to the nose.
CHEEK = ([-0.026, -0.010, 0.010, 0.030, 0.048, 0.070, 0.095, 0.122, 0.150], [-0.020, 0.000, 0.0080, 0.0125, 0.0135, 0.0125, 0.0115, 0.0095, 0.0070])
SPOT = (0.0205, 0.0435, 0.0570)                                       # over the inner end of each eye, small and round: near here, on the skin
LINE = [(0, -0.0072, 0.1290), (0.0072, -0.0092, 0.1230), (0.0128, -0.0128, 0.1020), (0.0172, -0.0140, 0.0780), (0.0222, -0.0108, 0.0560), (0.0252, -0.0052, 0.0440), (0.0262, -0.0010, 0.0385)]      # the mouth, from its middle to its left corner
LIPS = both(path(curve(LINE, 4), 0.0))


def painter(dog, spot):
    """head(points), trunk(points): what colour the dog is at each spot of its common shape. spot: where the tan over its left eye is."""
    body, dark, light, tan, rust = (rgb(c) for c in dog['coat'])
    rim = rgb(dog['rim'])
    flat = lambda c, P: np.tile(c, (len(P), 1))                          # noqa: E731

    def feet(P, out):
        """Nails, and the soles' dark."""
        toe = np.where(P[:, 2] > 0, P[:, 2] - 0.112, P[:, 2] + 0.204)
        return mix(out, rim * 0.7, ease(0.0455, 0.0480, toe) * (P[:, 1] < 0.014))

    def points_head(P):
        h, x = P - HEAD, np.abs(P[:, 0])
        n, e = noise(P.astype(F32), 0.012, 3), hairs(P)
        out = mix(flat(body, P), light, 0.30 * np.maximum(n, 0) + 0.45 * ease(0.075, 0.120, h[:, 2]) * ease(0.010, 0.020, h[:, 1]))      # grey hairs in the top of the muzzle
        edge = np.interp(h[:, 2], *CHEEK) - h[:, 1] + e
        warm = mix(flat(tan, P), rust, 0.55 * ease(0.060, 0.005, h[:, 2]) + 0.30 * np.maximum(n, 0) + 0.35 * ease(0.010, 0.0, edge))
        out = mix(out, warm, ease(-0.0035, 0.0055, np.minimum(edge, h[:, 2] + 0.022 + e)))
        out = mix(out, dark, 0.75 * ease(-0.004, -0.022, h[:, 1]) * ease(0.030, 0.0, h[:, 2]))                                   # the throat is dark again
        return mix(out, tan * [1.40, 1.28, 0.95], ease(-0.0012, 0.0014, 0.0054 - np.linalg.norm(np.stack([x, h[:, 1], h[:, 2]], axis=1) - spot, axis=1) + 0.2 * e))

    def points_trunk(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        n, e = noise(P.astype(F32), 0.016, 3), hairs(P, 0.008)
        out = mix(flat(body, P), light, 0.22 * np.maximum(n, 0) + 0.20 * ease(0.19, 0.24, y))
        out = mix(out, light * 1.5, 0.60 * ease(0.026, 0.006, x + 1.5 * e) * ease(0.18, 0.205, z) * ease(0.20, 0.17, y))                         # silver hairs down the breastbone
        warm = mix(flat(tan, P), rust, 0.45 * np.maximum(n, 0) + 0.25)
        breast = np.where(z > 0.15, far(P, (0.027, 0.138, 0.205), (0.0135, 0.0150, 0.040)), -1.0)
        fore = np.where((z > 0.05) & (z < 0.19), 0.060 + 0.024 * ease(0.046, 0.034, x) - y, -1.0)
        hind = np.where(z < -0.10, 0.056 + 0.050 * ease(0.050, 0.038, x) + 0.022 * ease(-0.17, -0.14, z) - y, -1.0)
        vent = np.where(z < -0.20, np.minimum(0.030 - x, 0.186 - y), -1.0)
        t = np.max([0.9 * ease(-0.005, 0.006, breast + e), ease(-0.008, 0.008, fore + e), ease(-0.008, 0.008, hind + e), 0.8 * ease(-0.005, 0.006, vent + e)], axis=0)
        out = mix(out, warm, t)
        toe = np.where(z > 0, z - 0.112, z + 0.204)
        out = mix(out, dark, 0.6 * ease(0.022, 0.034, toe) * ease(0.012, 0.020, y) * (y < 0.03))                                 # the pencil on the toes
        return feet(P, out)

    def red_head(P):
        back, belly, throat, dust = dark, light, tan, rust
        h, x = P - HEAD, np.abs(P[:, 0])
        n = noise(P.astype(F32), 0.010, 3)
        out = mix(flat(body, P), belly, 0.14 * np.maximum(n, 0) + 0.40 * ease(0.020, 0.028, x) * ease(0.026, 0.012, h[:, 1]) * ease(0.09, 0.05, h[:, 2]))
        out = mix(out, throat, 0.40 * ease(-0.010, 0.040, h[:, 2]))                                                             # a fawn face
        out = mix(out, throat, 0.50 * ease(0.002, -0.016, h[:, 1]))
        out = mix(out, back, 0.30 * ease(0.030, 0.050, h[:, 1]) * ease(0.05, 0.0, h[:, 2]))
        return mix(out, dust, 0.40 * ease(0.088, 0.128, h[:, 2]) * ease(0.004, 0.016, h[:, 1]))                                 # darker toward the nose

    def red_trunk(P):
        back, belly, throat, dust = dark, light, tan, rust
        y, z = P[:, 1], P[:, 2]
        n = noise(P.astype(F32), 0.014, 3)
        out = mix(flat(body, P), belly, 0.14 * np.maximum(n, 0))
        out = mix(out, belly, 0.85 * ease(0.135, 0.085, y) * ease(-0.150, -0.110, z) * ease(0.090, 0.055, z))
        out = mix(out, throat, 0.62 * ease(0.150, 0.210, z) * ease(0.225, 0.170, y))
        out = mix(out, throat, 0.55 * ease(0.010, 0.040, 0.68 * (z - 0.169) - 0.73 * (y - 0.247)) * ease(0.215, 0.235, y))                   # the front of the neck
        out = mix(out, back, 0.75 * ease(0.190, 0.232, y + 0.006 * n))
        out = mix(out, dust, 0.42 * ease(0.205, 0.232, y) * ease(-0.17, -0.10, z) * ease(0.13, 0.06, z) * ease(-0.15, 0.45, noise(P.astype(F32), 0.030, 9)))      # and dusted over the shoulders
        out = mix(out, throat, 0.55 * ease(0.120, 0.050, y))
        out = mix(out, dust, 0.55 * ease(-0.30, -0.44, z))
        return feet(P, out)
    return (points_head, points_trunk) if dog['kind'] == 'points' else (red_head, red_trunk)


def dyed(parts, r, grow, wear):
    """The coat's parts, [(the bone of each vertex, skin, a colour a corner)], put on the rig on one ramp of TONES colours: the nearest to all that were asked for."""
    every = np.concatenate([c for _, _, c in parts])
    each, at = np.unique(np.round(every * 85).astype(int), axis=0, return_inverse=True)
    n, seen_ = np.bincount(at.ravel()).astype(float), each / 85
    light = seen_ @ [0.3, 0.6, 0.1]
    order = np.argsort(light, kind='stable')
    # begun at even steps of how often a colour comes, each settled on the mean of what is nearest to it
    mass = np.cumsum(n[order] ** 0.5)
    mid = seen_[order[np.searchsorted(mass, np.linspace(0, mass[-1] * 0.9999, TONES))]].copy()
    for _ in range(30):
        near = ((seen_[:, None] - mid[None]) ** 2).sum(axis=2).argmin(axis=1)
        for k in range(TONES):
            if (near == k).any():
                mid[k] = np.average(seen_[near == k], axis=0, weights=n[near == k] ** 0.5)
    mid = mid[np.argsort(mid @ [0.3, 0.6, 0.1], kind='stable')]
    near = ((seen_[:, None] - mid[None]) ** 2).sum(axis=2).argmin(axis=1)
    hexed = ['#%02x%02x%02x' % tuple(int(round(v * 255)) for v in np.clip(c, 0, 1)) for c in mid]
    at_ = {b: k for k, b in enumerate(r.bones)}
    ramp, place, i = [(c, c) for c in hexed], near[at.ravel()], 0
    for bone, g, c in parts:
        g = Skin(g.V, np.asarray(g.L).reshape(-1, 3), g.N, place[i:i + len(c)].astype(float), ramp, 'curled' if wear == 'dusted' and set(bone) == {'laid'} else wear).xf(grow)
        if set(bone) == {'laid'}:
            r.add('laid', 'stone-fur-black', g)
        else:
            r.add('body', 'stone-fur-black', Hide(g, np.array([at_[b] for b in bone])))
        i += len(c)


# -- the parts

def leaf(line, wide, tilt, paint, thick=0.0040, cols=9, root=0.62, press=0.0, cup=0.0):
    """An ear: a leaf of skin along line (from its root), widest below its middle. tilt: the way its breadth runs, at the root and at the tip. press: how far its
    front edge leans in, on the cheek; cup: how far both edges stand off its middle. paint(u, v, out): a colour for a spot so far along and across, on its outer side or
    its inner. root: the share of its breadth that it begins with. Gives (skin, colours, how far along each vertex is)."""
    P = np.array(curve(line, 10))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    us = np.array([0, 0.05, 0.11, 0.18, 0.26, 0.35, 0.44, 0.53, 0.62, 0.70, 0.77, 0.835, 0.89, 0.935, 0.97, 0.992, 1.0])
    mid = np.stack([np.interp(us * s[-1], s, P[:, i]) for i in range(3)], axis=1)
    way = heads.one(np.gradient(mid, us, axis=0))
    half = wide * np.where(us < 0.62, (root + (1 - root) * ease(0.05, 0.62, us)) * (0.50 + 0.50 * np.sqrt(np.clip(us / 0.20, 0, 1))), np.sqrt(np.maximum(0.0, 1 - ((us - 0.62) / 0.382) ** 2)))
    vs = np.sin(np.linspace(-1, 1, cols) * math.pi / 2 * 0.92) / math.sin(math.pi / 2 * 0.92)
    G = np.zeros((len(us), cols, 3))
    for i, u in enumerate(us):
        t = np.array(tilt[0]) * (1 - u) + np.array(tilt[1]) * u
        a = heads.one(t - way[i] * (t @ way[i]))
        n = np.cross(way[i], a)
        n = n * np.sign(n[0] if abs(n[0]) > 0.2 else 1.0)
        for k, v in enumerate(vs):
            soft = 0.0016 * math.sin(3.4 * v + 5 * u) * u + 0.0012 * math.sin(7 * v - 3 * u) * u                    # it hangs, and is never flat
            G[i, k] = mid[i] + a * half[i] * v + n * (soft - press * (max(0.0, v) ** 3 * ease(0.0, 0.3, u) + 0.9 * max(0.0, -v) ** 3 * ease(0.2, 0.7, u)) + cup * v * v)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = heads.one(np.cross(du, dv))
    N = N * np.sign(N[6, cols // 2, 0])
    bulk = thick * (1.0 + 0.9 * ease(0.30, 0.0, us))[:, None] * np.sqrt(np.maximum(0.0, 1 - np.abs(vs[None, :]) ** 3)) * np.sqrt(np.maximum(0.0, 1 - np.clip((us[:, None] - 0.6) / 0.4, 0, 1) ** 3)) + 0.0004
    V = np.concatenate([(G + N * bulk[..., None] / 2).reshape(-1, 3), (G - N * bulk[..., None] / 2).reshape(-1, 3)])
    # toward its edge a side turns round to the other
    edge = heads.one(np.stack([dv[:, 0] * -1] + [dv[:, 0] * 0] * (cols - 2) + [dv[:, -1]], axis=1) + 1e-9) * (np.abs(vs) > 0.99)[None, :, None]
    M = np.concatenate([heads.one(N + 0.9 * edge).reshape(-1, 3), heads.one(-N + 0.9 * edge).reshape(-1, 3)])
    col = np.concatenate([np.array([[paint(u, v, out) for v in vs] for u in us]).reshape(-1, 3) for out in (True, False)])
    F, c = [], cols
    for off, line_ in ((0, range(cols)), (len(us) * c, (0, cols // 2, cols - 1))):      # its inner side is hardly seen: two strips
        for i in range(len(us) - 1):
            for k, m in zip(line_, line_[1:]):
                q = (off + i * c + k, off + i * c + m, off + (i + 1) * c + m, off + (i + 1) * c + k)
                F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    F = np.array(F)
    A = V[F]
    F = F[np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-10]
    A = V[F]
    wrong = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * M[F].mean(axis=1)).sum(axis=1) < 0
    F[wrong] = F[wrong][:, ::-1]
    return Skin(V, F, M[F].reshape(-1, 3), np.zeros(len(F) * 3), None, 'sleek'), col[F].reshape(-1, 3), np.tile(np.repeat(us, cols), 2)


def opening(c, r, turn, wide, high, slant):
    """The slit between an eye's lids: an almond, its outer end the higher by slant degrees. Where two balls meet, set one over the other."""
    a, s = math.radians(turn), math.radians(slant)
    n, x = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    up = np.array([0, math.cos(s), 0]) - x * math.sin(s)
    R = (wide * wide + high * high) / (2 * high)
    at = np.array(c) + n * r * 0.92
    return both(within(ell(at - up * (R - high), R), ell(at + up * (R - high * 0.92), R), 0.0004))


def ball(at, r, look, colours, seg=12):
    """An eye that is nearly all pupil: its iris a ring within the lids, and dark past it, for a dog shows no white. look: degrees round, and up."""
    rows = [(0.0, 0), (0.56, 0), (0.56, 2.2), (0.78, 2.9), (0.98, 1.0), (1.5, 4)]
    V = np.array([(math.cos(t) * math.sin(a), math.sin(t) * math.sin(a), math.cos(a)) for a, _ in rows for t in np.arange(seg) * 2 * math.pi / seg])
    K = np.repeat([float(k) for _, k in rows], seg)
    T = [t for i in range(len(rows) - 1) if rows[i][0] != rows[i + 1][0] for j in range(seg) for p, q, s, t_ in [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)] for t in ([(p, t_, s), (p, s, q)] if i else [(p, t_, s)])]
    V, T = V @ sculpt.turned(-look[1], look[0], 0).T, np.array(T)
    return Skin(V * r + np.array(at), T, V[T].reshape(-1, 3), K[T].ravel(), [(c, c) for c in colours], 'eye')


def lid(sg, r, colour, rim):
    """The cap over one eye, about the ball's middle, drawn up under the brow: turned down about x by SHUT it covers what the lids leave open. Its edge is dark."""
    P = np.array([[(sg * math.sin(a), math.cos(a) * math.sin(b), math.cos(a) * math.cos(b)) for a in np.radians(np.linspace(-34, 80, 8))] for b in np.radians(SHUT + np.array([-47, -37, -8, 22, 48]))])
    V = P.reshape(-1, 3)
    T = np.array([t for i in range(4) for k in range(7) for p, q, s, u in [(i * 8 + k, i * 8 + k + 1, (i + 1) * 8 + k + 1, (i + 1) * 8 + k)] for t in ((p, q, s), (p, s, u))])
    A = V[T]
    if (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * A.mean(axis=1)).sum() < 0:
        T = T[:, ::-1]
    c = np.repeat([rim, rim, colour, colour, colour], 8, axis=0)
    return Skin(V * r, T, V[T].reshape(-1, 3), np.zeros(len(T) * 3), None, 'sleek'), c[T].reshape(-1, 3)


def lipped(f, dark):
    """The edge of the upper lip, a thin dark line on the skin of f from under the nose to below the eyes. Gives (skin, colours)."""
    P, N = heads.seat(f, curve(LINE, 4)[3:])
    way = heads.one(np.gradient(P, axis=0))
    side = heads.one(np.cross(N, way))
    u = np.linspace(0, 1, len(P))
    half = (0.0011 * np.sqrt(np.clip((1.02 - u) / 0.30, 0, 1)))[:, None]
    V = np.concatenate([P - side * half - N * 0.0007, P + N * 0.0006, P + side * half - N * 0.0007])
    M = np.concatenate([heads.one(N - side * 0.8), N, heads.one(N + side * 0.8)])
    n = len(P)
    T = np.array([t for r in range(2) for i in range(n - 1) for a, b, c, d in [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)] for t in ((a, b, c), (a, c, d))])
    A = V[T]
    wrong = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * M[T].mean(axis=1)).sum(axis=1) < 0
    T[wrong] = T[wrong][:, ::-1]
    g = Skin(V, T, M[T].reshape(-1, 3), np.zeros(len(T) * 3), None, 'sleek')
    return g, np.tile(dark, (len(T) * 3, 1))


def flipped(g, c):
    """A left one's mirror image, with its colours."""
    return g.xf(np.diag([-1.0, 1, 1, 1])), c.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)


def collar(neck, dog):
    """A strap of dyed leather round the neck, and the bronze ring that hangs from it."""
    at, along = COLLAR
    fore = np.cross([1.0, 0, 0], along)
    turn = np.arange(22) * 2 * math.pi / 22
    out = np.outer(np.sin(turn), [1.0, 0, 0]) + np.outer(np.cos(turn), -fore)              # 0 is under the throat
    rows, normals = [], []
    for off, lift, lean in ((-0.0080, 0.0014, -0.9), (-0.0066, 0.0048, -0.25), (0.0066, 0.0048, 0.25), (0.0080, 0.0014, 0.9)):
        r = np.full(22, 0.050)
        for _ in range(12):
            r = r - 0.8 * neck.d((at + along * off + out * r[:, None]).astype(F32))
        rows.append(at + along * off + out * (r + lift)[:, None])
        normals.append(heads.one(out + along * lean))
    V, N = np.concatenate(rows), np.concatenate(normals)
    F = np.array([t for i in range(3) for k in range(22) for a, b, c, d in [(i * 22 + k, i * 22 + (k + 1) % 22, (i + 1) * 22 + (k + 1) % 22, (i + 1) * 22 + k)] for t in ((a, b, c), (a, c, d))])
    A = V[F]
    wrong = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * N[F].mean(axis=1)).sum(axis=1) < 0
    F[wrong] = F[wrong][:, ::-1]
    K = np.repeat([0.5, 1.15, 1.15, 0.5], 22)
    strap = Skin(V, F, N[F].reshape(-1, 3), K[F].ravel(), [(c, c) for c in dog['collar']], 'hide')
    low = rows[1][0] * 0.5 + rows[2][0] * 0.5
    down = heads.one(np.array([0, -1.0, 0.25]))
    ring = low + down * 0.0085
    line = [tuple(ring + 0.0088 * (math.sin(a) * np.array([1.0, 0, 0]) - math.cos(a) * down)) for a in np.linspace(0, 2 * math.pi, 13)]
    bronze = [('#5a3c14', '#5a3c14'), ('#b8862c', '#b8862c')]
    hoop = sculpt.shell(tkit.tube(line, 0.0015, 5, caps=False), bronze, 'metal', 1.0)
    plate = sculpt.shell(tkit.tube([tuple(low + out[1] * 0.0002 - along * 0.0088), tuple(low + along * 0.0088)], 0.0032, 6), bronze, 'metal', 0.8)
    return [('stone-leather', strap), ('stone-bronze', hoop), ('stone-bronze', plate)]


# -- lying down

CURLED = 0.110                                                        # how far down the root of one goes who curls up, and of the others (DOGS, sink): there is the ground it lies on
RING = np.array([0.030, -0.020])                                      # the middle of the ring, and how far out the back is
OUT = 0.116


def round_(a, out, y):
    """A spot of the ring: a degrees along it from the small of the back, toward the head, so far from its middle and so high over the ground."""
    a = math.radians(a)
    return (RING[0] - out * math.cos(a), y + CURLED, RING[1] + out * math.sin(a))


def throat_to(W, dog, first, radii):
    """The neck of a dog that lies, from first (its points so far) up into the strap where W has it, and a little way on inside. Gives (solid, the strap's middle, its way)."""
    N = np.array(W['neck'])
    at = N @ np.array([*(bent(dog, COLLAR[0][None])[0] * dog['size']), 1.0])
    at, way = at[:3] / dog['size'], heads.one(N[:3, :3] @ COLLAR[1])
    pts = [*first, tuple(at - way * 0.022), tuple(at), tuple(at + way * 0.030)]
    return path(curve(pts, 5), sculpt.along(radii, 5 * (len(pts) - 1) + 1)), at, way


def couched(dog, W, D, foot):
    """A dog lying on its belly, its elbows and its haunches on the ground D up, a hind foot beside each. Gives (solid, its legs, its feet, strap, way, spot of the common dog each spot is)."""
    g, long = dog['girth'], dog['longer']
    thick, tuck = 0.5 + 0.5 * g, dog['tuck']

    def on(x, y, z):
        return (x, y, z - long * float(ease(0.060, -0.100, z)))
    back = path([on(*p) for p in curve([(0, D + 0.074, -0.216), (0, D + 0.084, -0.150), (0, D + 0.083 + tuck * 0.3, -0.060), (0, D + 0.082, 0.040), (0, D + 0.076, 0.098)], 5)], [v * g for v in sculpt.along([0.0470, 0.0570, 0.0565, 0.0630, 0.0580], 21)])
    belly = ell(on(0, D + 0.044, -0.045), (0.0600 * g, 0.0580, 0.1500 + long * 0.4))
    hips = ell(on(0, D + 0.046, -0.180), (0.0560 * g, 0.0560, 0.0620))
    ribs = ell((0, D + 0.046, 0.074), (0.0560 * g, 0.0700, 0.1100))
    keel = blend(0.02, ell((0, D + 0.052, 0.160), (0.0370 * g, 0.0580, 0.0500)), ell((0, D + 0.066, 0.190), (0.0210 * g, 0.0270, 0.0220)))
    neck, at, way = throat_to(W, dog, [(0, D + 0.088, 0.088)], [v * thick for v in (0.0590, 0.0495, 0.0440, 0.0360)])
    tail = path(curve([on(*p) for p in ((0, D + 0.080, -0.205), (0.006, D + 0.050, -0.262), (0.030, D + 0.018, -0.318), (0.074, D + 0.011, -0.372), (0.128, D + 0.008, -0.396))], 4), sculpt.along([0.0290, 0.0180, 0.0128, 0.0090, 0.0036], 17))
    shoulder = ell((0.0440 * g, D + 0.066, 0.104), (0.0270, 0.0500, 0.0420), (14, 0, 0))
    arm = path(curve([(0.0540 * thick, D + 0.050, 0.092), (0.0600, D + 0.023, 0.080), (0.0590, D + 0.0185, 0.130), (0.0520, D + 0.0170, 0.180)], 4), sculpt.along([0.0290, 0.0225, 0.0180, 0.0165], 13))
    haunch = ell(on(0.0540 * thick, D + 0.048, -0.166), (0.0330, 0.0520, 0.0610), (-10, 0, 0))
    knee = ell(on(0.0660, D + 0.030, -0.112), (0.0230, 0.0310, 0.0360))
    heel = path([on(0.0760, D + 0.0150, -0.196), on(0.0800, D + 0.0150, -0.128)], [0.0140, 0.0145])
    front, hind = foot(0.0500, 0.176, 1.06, 8, D), foot(0.0800, on(0, 0, -0.124)[2], 0.90, 10, D)
    fore, back_leg = both(blend(0.012, arm, front)), both(blend(0.010, heel, hind))
    whole = blend(0.020, blend(0.016, blend(0.034, back, belly, hips, ribs, keel, tail), neck), both(shoulder), both(blend(0.020, haunch, knee)))
    whole = blend(0.009, whole, fore, back_leg)

    def common(P):
        q = np.array(P, dtype=float)
        q[:, 2] += long * ease(0.060, -0.100, q[:, 2])
        q[:, 1] += (0.215 - q[:, 1]) * ease(0.008, 0.002, tail.d(P.astype(F32))) * ease(-0.205, -0.235, q[:, 2])      # the tail is the back's colour
        return q
    return whole, both(blend(0.012, path([(0.0588, D + 0.0185, 0.140), (0.0520, D + 0.0170, 0.180)], [0.0180, 0.0165]), front)), back_leg, at, way, common, (0.0, on(0, 0, -0.03)[2], 0.105 * thick, 0.235 + long / 2)


def curled(dog, W, D, foot):
    """A dog asleep in a ring, its nose at the root of its tail and the tail round its nose; as couched()."""
    g = dog['girth']
    spine = [(-58, 0.110, 0.044), (-38, 0.114, 0.052), (-12, OUT, 0.053), (15, OUT, 0.050), (45, OUT, 0.049), (75, OUT, 0.056), (98, 0.114, 0.062)]
    back = path(curve([round_(*p) for p in spine], 4), [v * g for v in sculpt.along([0.0440, 0.0570, 0.0590, 0.0580, 0.0600, 0.0620, 0.0590], 25)])
    neck, at, way = throat_to(W, dog, [round_(98, 0.114, 0.060)], [0.0530, 0.0470, 0.0415, 0.0340])
    haunch = ell(round_(-34, 0.072, 0.056), (0.0640, 0.0620, 0.0700), (0, -34, 0))
    knee = ell(round_(10, 0.036, 0.044), (0.0400, 0.0420, 0.0480), (0, 10, 0))
    shoulder = ell(round_(88, 0.092, 0.050), (0.0360, 0.0500, 0.0440), (0, 88, 0))
    arm = path(curve([round_(84, 0.070, 0.030), round_(100, 0.048, 0.020), round_(135, 0.034, 0.018)], 4), sculpt.along([0.0260, 0.0200, 0.0160], 9))
    shin = path(curve([round_(6, 0.056, 0.026), round_(-20, 0.046, 0.018), round_(-52, 0.044, 0.016)], 4), sculpt.along([0.0220, 0.0170, 0.0140], 9))
    tail = path(curve([round_(*p) for p in ((-56, 0.112, 0.044), (-72, 0.122, 0.028), (-92, 0.128, 0.018), (-114, 0.134, 0.015), (-136, 0.146, 0.012), (-154, 0.158, 0.009))], 5), sculpt.along([0.0290, 0.0190, 0.0145, 0.0120, 0.0092, 0.0040], 26))
    lap = ell((float(RING[0]), D + 0.024, float(RING[1])), (0.0880, 0.0470, 0.0880))                            # its belly, drawn up into the ring: there is no hole in a dog
    tucked = ell(round_(226, 0.092, 0.006), (0.0460, 0.0230, 0.0620), (0, 226, 0))                              # its forepaws, drawn in under the chin
    legs = blend(0.012, arm, shin)
    whole = blend(0.010, blend(0.016, blend(0.016, back, neck), blend(0.022, haunch, knee, lap), shoulder, tail), legs, tucked)

    def common(P):
        """The spot of a dog that stands for each of one that lies on its side in a ring: along the back, and round the body from the ridge of it."""
        x, z = P[:, 0] - RING[0], P[:, 2] - RING[1]
        a, out, up = np.degrees(np.arctan2(z, -x)), np.hypot(x, z) - OUT, P[:, 1] - D - 0.052
        a = np.where(a < -100, a + 360 * (a < -165), a)
        c, s = math.cos(math.radians(38)), math.sin(math.radians(38))
        on_tail = ease(0.006, 0.001, tail.d(P.astype(F32))) * ease(-52, -72, np.where(a > 100, a - 360, a))
        along = -0.110 + np.radians(np.clip(a, -62, 112)) * OUT
        return np.stack([out * c - up * s, 0.178 + up * c + out * s, along * (1 - on_tail) - 0.36 * on_tail], axis=1)
    return whole, None, None, at, way, common, (float(RING[0]), float(RING[1]), 0.150, 0.150)


COLLAR = np.array([0, 0.2470, 0.1690]), heads.one(np.array([0, 0.074, 0.076]))      # where the strap goes round, and the way the neck runs there


def dachshund(name):
    dog = DOGS[name]
    r = dog_rig(name, dog)
    poses = dog_poses(r, name, dog)
    size, girth, tuck = dog['size'], dog['girth'], dog['tuck']
    thick = 0.5 + 0.5 * girth
    grow = np.diag([size, size, size, 1.0])
    parts = []

    # the trunk: a long barrel hung low between short legs, the breastbone out ahead of them
    trunk = path(curve([(0, 0.172, -0.212), (0, 0.178, -0.150), (0, 0.178 + tuck * 0.5, -0.060), (0, 0.174, 0.040), (0, 0.176, 0.116)], 5), [v * girth for v in sculpt.along([0.0480, 0.0570, 0.0560, 0.0640, 0.0620], 21)])
    ribs = ell((0, 0.130 + 0.2 * tuck, 0.074), (0.0530 * girth, 0.0760, 0.1180))
    belly = ell((0, 0.142 + tuck, -0.050), (0.0470 * girth, 0.0500 * girth, 0.1080))
    keel = blend(0.02, ell((0, 0.134, 0.166), (0.0360 * girth, 0.0600, 0.0500)), ell((0, 0.150, 0.196), (0.0200 * girth, 0.0260, 0.0220)))
    throat = path(curve([(0, 0.190, 0.100), (0, 0.226, 0.146), (0, 0.262, 0.184), (0, 0.292, 0.216)], 4), [v * thick for v in sculpt.along([0.0640, 0.0560, 0.0490, 0.0430], 13)])
    root = path(curve([(0, 0.188, -0.200), (0, 0.202, -0.260), (0, 0.212, -0.325), (0, 0.221, -0.395), (0, 0.244, -0.462)], 4), sculpt.along([0.0290, 0.0165, 0.0126, 0.0088, 0.0034], 17))
    # the legs: short; the front ones close at the elbow, bowed in to the wrist, the feet broad and a little turned out
    shoulder = blend(0.02, ell((0.0400 * girth, 0.160, 0.112), (0.0260, 0.0500, 0.0400), (16, 0, 0)), path(curve([(0.0460, 0.146, 0.114), (0.0510, 0.112, 0.100), (0.0500, 0.084, 0.092)], 4), sculpt.along([0.0300, 0.0260, 0.0205], 9)))
    fore = path(curve([(0.0500, 0.086, 0.092), (0.0485, 0.058, 0.099), (0.0470, 0.032, 0.108)], 4), sculpt.along([0.0205, 0.0178, 0.0165], 9))
    thigh = blend(0.02, ell((0.0400 * thick, 0.146, -0.178), (0.0270, 0.0520, 0.0500)), path(curve([(0.0420, 0.160, -0.180), (0.0530, 0.126, -0.162), (0.0550, 0.098, -0.142)], 4), sculpt.along([0.0380, 0.0320, 0.0220], 9)))
    shank = path(curve([(0.0550, 0.100, -0.143), (0.0555, 0.078, -0.176), (0.0520, 0.052, -0.204)], 4), sculpt.along([0.0220, 0.0172, 0.0125], 9))
    heel = path([(0.0520, 0.052, -0.204), (0.0525, 0.026, -0.202)], [0.0125, 0.0140])

    def paw(x, z, s, out, y=0.0):
        """A foot: a pad, and four toes arched over their nails."""
        M = np.eye(4)
        M[:3, :3] = sculpt.turned(0, out, 0)
        M[:3, 3] = (x, y, z)
        toes = [ell((0.0108 * k * s, 0.0116, 0.0330 - 0.0036 * abs(k) ** 2), (0.0070 * s, 0.0112 * s, 0.0165 * s), (0, 9 * k, 0)) for k in (-1.42, -0.48, 0.48, 1.42)]
        return blend(0.0045, path([(0, 0.0280, -0.002), (0.0004, 0.0180, 0.0170)], [0.0172 * s, 0.0186 * s]), *toes).through(M)
    front, back = blend(0.010, fore, paw(0.0475, 0.110, 1.06, 11)), blend(0.010, shank, heel, paw(0.0530, -0.204, 0.90, 5))
    legs = [both(blend(0.012, shoulder, front)), both(blend(0.012, thigh, back))]
    main = blend(0.034, trunk, belly, ribs, keel, throat, root)
    whole = blend(0.024, main, *legs)

    # the head: a long wedge, the skull hardly raised over the muzzle; brows; the upper lip hung over the jaw
    er, turn, wide, high, slant = dog['eye'][:5]
    e = EYE
    h = blend(0.026, ell((0, 0.0250, -0.0080), (0.0430, 0.0350, 0.0530)), ell((0, 0.0270, 0.0260), (0.0345, 0.0245, 0.0330)), path(curve([(0, 0.0170, 0.040), (0, 0.0115, 0.082), (0, 0.0090, 0.1200)], 4), sculpt.along([0.0260, 0.0192, 0.0158], 9)), both(ell((0.0270, 0.0060, 0.0040), (0.0185, 0.0245, 0.0340))))
    h = blend(0.010, h, both(path(curve([(0.0125, 0.0455, 0.0500), (0.0215, 0.0480, 0.0470), (0.0315, 0.0445, 0.0370)], 3), sculpt.along([0.0050, 0.0062, 0.0050], 7))), both(path([(0.0280, 0.0190, 0.0480), (0.0200, 0.0130, 0.0780)], [0.0075, 0.0045])))
    lip = both(path(curve([(0.0075, -0.0010, 0.1180), (0.0112, -0.0040, 0.1010), (0.0150, -0.0050, 0.0780), (0.0195, -0.0030, 0.0560)], 4), sculpt.along([0.0112, 0.0104, 0.0098, 0.0084], 13)))      # the pads the whiskers grow from, and the lip behind them
    h = blend(0.011, h, lip)
    fold = both(ell((0.0370, 0.0410, -0.0130), (0.0140, 0.0085, 0.0220), (0, 0, -18)))                          # where an ear grows out of the skull
    h = blend(0.012, h, fold)
    slit = opening(e, er, turn, wide, high, slant)
    h = carve(blend(0.007, h, both(ell(e, er + 0.0016))), slit, 0.0014)
    jaw = path(curve([(0, -0.0070, 0.030), (0, -0.0112, 0.066), (0, -0.0098, 0.1060)], 4), sculpt.along([0.0190, 0.0122, 0.0080], 9))
    H = np.eye(4)
    H[:3, 3] = HEAD
    muzzle = blend(0.0012, h, jaw)
    skull = blend(0.0012, carve(h, LIPS.fat(0.0002), 0.0024), jaw).through(H)
    upper = blend(0.020, skull, throat)
    slit, lips, eyes = slit.through(H), LIPS.through(H), both(ell(e, er + 0.0024)).through(H)
    rim = rgb(dog['rim'])

    mine = lambda P: np.clip((throat.d(np.asarray(P, dtype=F32)) - skull.d(np.asarray(P, dtype=F32))) / 0.030 + 0.5, 0, 1)      # noqa: E731  how much of a spot is the head's own shape, not the neck's
    on_head, on_trunk = painter(dog, heads.seat(h, [SPOT])[0][0])

    def face(P):
        q = P.astype(F32)
        d = lips.d(q)
        out = on_trunk(P)
        out = out + (on_head(P) - out) * mine(P)[:, None]
        out = mix(out, rim, np.maximum(0.78 * ease(0.0046, 0.0008, d), ease(0.0015, 0.0006, d)))             # the mouth, a soft dark line
        return mix(out, rim * 0.7, ease(0.0036, 0.0012, slit.d(q)) * (1 - 0.6 * ease(0.001, 0.005, P[:, 1] - HEAD[1] - e[1])))      # darkest below, where the lashes of a shut eye lie

    # -- which bone a spot goes with
    def step(t, names):
        """names, one after another as t goes from 0 to 1."""
        return np.array(names)[np.clip((np.asarray(t) * len(names)).astype(int), 0, len(names) - 1)]

    def hung(P):
        x, y, z, q = P[:, 0], P[:, 1], P[:, 2], P.astype(F32)
        side = np.where(x > 0, '.L', '.R')
        out = step((z + 0.075) / 0.125, ['body', 'chest~50', 'chest']).astype('U16')
        up = 0.90 * (y - 0.210) + 0.43 * (z - 0.128)
        n = step((up + 0.030) / 0.060, ['chest', 'neck~50', 'neck']).astype('U16')
        out = np.where((z > 0.05) & (n != 'chest'), n, out)
        k = np.clip((throat.d(q) - skull.d(q)) / 0.030 + 0.5, 0, 1)
        above = (P - COLLAR[0]) @ COLLAR[1] > 0.004                  # what is under the strap is never the head's
        out = np.where((n == 'neck') & above, step(k, ['neck', 'head~50', 'head']), out)
        tail = step((-0.216 - z) / 0.030, ['body', 'tail']).astype('U16')
        tail = np.where(z < -0.325, 'tail2', tail)
        out = np.where((z < -0.216) & (y > 0.150) & (np.abs(x) < 0.03), tail, out)
        for leg, at, limb, elbow, wrist_, wide in ((legs[0], z > 0.03, 'fore', 0.084, 0.031, 0.026), (legs[1], z < -0.10, 'hind', 0.096, 0.053, 0.040)):
            own = np.clip((main.d(q) - leg.d(q)) / wide + 0.40, 0, 1) * at * ease(0.196, 0.150, y)
            name = step(own, ['', 'fore'] if limb == 'fore' else ['', 'hind%s~33', 'hind%s~67', 'hind']).astype('U16')
            half = limb == 'fore' and ((np.abs(y - elbow) < 0.007) | (y < elbow) & (own < 0.66)) & (own > 0.36)
            name = np.where(half, 'fore-low%s~50', np.where((y < elbow) & (own > 0.5), limb + '-low', name))
            name = np.where((y < wrist_) & (own > 0.5), limb + '-paw', name)
            full = np.array([(n % sd if '%' in n else n + sd) if n else '' for n, sd in zip(name.tolist(), side.tolist())])
            out = np.where(full != '', full, out)
        return out

    def of_head(P):
        b = hung(P)
        return np.where(np.isin(b, ['head', 'head~50']), b, 'neck')

    def of_trunk(P):
        b = hung(P)
        return np.where(b == 'neck', 'neck~99', b)

    def add(field, step_, tris, tint, bones, cuts=(), light=None, dear=None, lines=(), head=False, hold=1.0, eps=0.003, lean=None):
        g = mould(field, step_, tris / sculpt.LEVEL * min(1.0, sculpt.LEVEL / 0.37), None, 'sleek', lines=[(f, 0.0) for f in lines], eps=eps, dear=dear, light=light, hold=hold)
        T_ = np.asarray(g.L).reshape(-1, 3)
        mid = np.asarray(g.V)[T_].mean(axis=1)
        keep = np.ones(len(T_), dtype=bool)
        for p, n in cuts:                                              # the face of a cut is inside the dog
            keep &= (mid - np.array(p)) @ heads.one(np.array(n, dtype=float)) < -0.0002
        g = Skin(g.V, T_[keep], g.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), np.zeros(int(keep.sum()) * 3), None, 'sleek')
        V = np.asarray(g.V, dtype=float)
        if lean:
            g.N = lean(V[np.asarray(g.L)], g.N)
        parts.append((bones(V) if callable(bones) else [bones] * len(V), moved(dog, g, head), tint(V)[np.asarray(g.L)]))

    def sliced(f, cuts):
        def d(P):
            out = f.d(P)
            for p, n in cuts:
                out = np.maximum(out, (P - np.array(p, dtype=F32)) @ heads.one(np.array(n, dtype=F32)).astype(F32))
            return out
        return sculpt.Field(d, f.lo, f.hi)
    def lidded(P, N):
        """The rim of an eye looks out and down, or the sky shone in it, and it read as a tear."""
        a = math.radians(turn)
        out = np.stack([np.sign(P[:, 0]) * math.sin(a), np.full(len(P), -0.55), np.full(len(P), math.cos(a))], axis=1)
        w = ease(0.0030, 0.0012, slit.d(P.astype(F32)))[:, None]
        return heads.one(N * (1 - w) + heads.one(out) * w)
    ring, way = COLLAR                                                 # head and trunk meet under the strap
    cut = [(ring - way * 0.0030, -way)]
    add(sliced(upper, cut), 0.0025, 1540, lambda P: face(P), of_head, cut, upper, lambda P: np.max([np.clip(1 - eyes.d(P) / 0.010, 0, 1), 0.6 * np.clip(1 - np.abs(lips.d(P)) / 0.007, 0, 1), 0.50 * ease(0.334, 0.350, P[:, 1])], axis=0), [lambda P: slit.d(P) - 0.0008], mine, 0.0002, 0.0018, lidded)
    wrist, hock = 0.050, 0.046
    cut = [(ring + way * 0.0030, way)]
    low = [((0, wrist - 0.002, 0), (0, -1, 0))]
    add(sliced(whole, cut + low), 0.0050, 1500, on_trunk, of_trunk, cut + low, whole)
    for f, (x, z), y, tris, bone in ((front, (0.047, 0.110), wrist, 150, 'fore'), (back, (0.053, -0.20), hock, 140, 'hind')):
        for side in 'LR':
            top = [((0, wrist + 0.001, 0), (0, 1, 0))]
            def which(V, bone=bone, side=side, y=y):                   # noqa: E306
                return np.where(V[:, 1] < (0.031 if bone == 'fore' else 0.053), bone + '-paw.' + side, bone + '-low.' + side)
            add(sliced(f if side == 'L' else mirrored(f), top), 0.0026, tris, on_trunk, which, top, f if side == 'L' else mirrored(f), eps=0.0020)

    def on(bone, material, g, head=True):
        r.add(bone, material, moved(dog, g, head).xf(grow))
    k, tone = dog['nose']
    on('head', 'stone-fur-black', heads.snout((0, 0.0132, 0.1318), 0.0120 * k / dog['muzzle'][1], 0.0096 * k, 0.0086 * k, tone, 10, 270).xf(H))
    fit = dog['head'] * (0.5 + 0.5 * dog['skull'])                      # a ball stays a ball: it is moved, not bent
    lash = rim * 0.7
    for sg in (-1, 1):
        at = bent(dog, np.array([[sg * e[0], e[1], e[2]]]) + HEAD, True)[0]
        r.add('head', 'stone-eye', ball(at, er * fit, (sg * (turn - 7), 9), dog['eye'][5]).xf(grow))
        g, c = lid(sg, (er + 0.0009) * fit, rgb(dog['coat'][0]) * 0.8, lash)
        parts.append((['lids'] * len(g.V), Skin(g.V + at, np.asarray(g.L).reshape(-1, 3), g.N, g.K, None, 'sleek'), c))
    g, c = lipped(muzzle, rim * 0.65 + rgb(dog['coat'][3 if dog['kind'] == 'points' else 0]) * 0.35)
    for g, c in ((g, c), flipped(g, c)):
        parts.append((['head'] * len(g.V), moved(dog, g.xf(H), True), c))
    # the ears
    outer = [rgb(c) for c in (dog['coat'][1], dog['coat'][0])] if dog['kind'] == 'points' else [rgb('#6a3e22'), rgb(dog['coat'][0])]
    ear = dog['ears']

    def coat(u, v, out):
        c = outer[1] + (outer[0] - outer[1]) * min(1.0, 0.10 + 0.7 * u)
        return c if out else c * 0.82

    def bare(u, v, out):
        """An ear thrown back: its bare side is out, dark along the edges and where the tip has turned over again."""
        c = coat(u, v, True)
        if not out:
            return c
        k = float(ease(0.96, 0.55, abs(v + 0.06 * math.sin(9 * u))) * ease(0.04, 0.20, u) * ease(0.80, 0.62, u + 0.10 * v))
        return c + (rgb('#ab7f74') * (1 - 0.18 * abs(v)) - c) * k
    for side in 'LR':
        if side == 'R' and ear['flip']:
            g, c, u = leaf([(0.0370, 0.0370, -0.004), (0.0470, 0.0350, -0.016), (0.0510, 0.0290, -0.032), (0.0500, 0.0190, -0.049), (0.0465, 0.0060, -0.062)], 0.0265, ((0.05, 1.0, 0.30), (-0.10, 0.80, -0.55)), bare, root=0.72, cup=0.003)
        else:
            g, c, u = leaf(ear['hang'], ear['wide'], ((-0.06, 0.06, 1.0), (-0.26, 0.04, 0.96)), coat, press=0.0065)
        g = g.xf(H)
        if side == 'R':
            g, c = flipped(g, c)
        parts.append((np.where(u < 0.13, 'head', 'ear.' + side), moved(dog, g, True), c))
    for material, g in collar(throat, dog):
        on('neck', material, g, mine)

    # the body it has lying down
    D = dog['sink']
    body, front_, hind_, at, way_, common, bed = (curled if dog['kind'] == 'red' else couched)(dog, r.matrices(poses['lie']), D, paw)
    ground = [((0, D - 0.0015, 0), (0, -1, 0))]
    rust, tan_ = rgb(dog['coat'][4]), rgb(dog['coat'][3])

    def asleep(P):
        q, base = P.astype(F32), on_trunk(common(P))
        if front_ is None:
            return base
        e_ = hairs(P, 0.008)
        out = mix(base, mix(np.tile(tan_, (len(P), 1)), rust, np.full(len(P), 0.3)), np.maximum(ease(0.006, -0.001, front_.d(q) + e_ + 0.4 * ease(0.128, 0.112, P[:, 2]) * 0.02), ease(0.005, -0.001, hind_.d(q) + 0.6 * e_)))
        toe = np.where(P[:, 2] > 0, P[:, 2] - 0.176, P[:, 2] + 0.124 + dog['longer'])
        low = (P[:, 1] < D + 0.030) & (np.where(P[:, 2] > 0, front_.d(q), hind_.d(q)) < 0.004)
        out = mix(out, rgb(dog['coat'][1]), 0.6 * ease(0.022, 0.034, toe) * ease(D + 0.012, D + 0.020, P[:, 1]) * low)
        return mix(out, rim * 0.7, ease(0.0455, 0.0480, toe) * low * (P[:, 1] < D + 0.014))
    g = mould(sliced(body, ground), 0.0050, 1050 / sculpt.LEVEL * min(1.0, sculpt.LEVEL / 0.37), None, 'sleek', eps=0.003, light=body)
    T_ = np.asarray(g.L).reshape(-1, 3)
    mid = np.asarray(g.V)[T_].mean(axis=1)
    keep = (mid[:, 1] > D - 0.0010) & (((mid - at) @ way_ < 0.006) | (np.linalg.norm(mid - at, axis=1) > (0.066 if front_ is not None else 0.046)))      # and what is within the neck past the strap
    g = Skin(g.V, T_[keep], g.N.reshape(-1, 3, 3)[keep].reshape(-1, 3), np.zeros(int(keep.sum()) * 3), None, 'sleek')
    parts.append((['laid'] * len(g.V), g, asleep(np.asarray(g.V, dtype=float))[np.asarray(g.L)]))
    poses['swap'] = 0.70 if front_ is None else 0.90                   # how far down it is when the one body gives way to the other: who curls up is all a twist after that
    poses['bed'] = [round(float(v) * size, 4) for v in bed]
    r.asked = parts
    grounded(name, dog, r, poses, np.asarray(g.V, dtype=float)[np.unique(g.L)], body)
    dyed(parts, r, grow, dog['wear'])
    r.kept = KEPT
    return r, poses


def grounded(name, dog, r, poses, laid, body):
    """Stops the build when a part that bears a resting dog is off the ground: elbows, breastbone, belly, haunches and hocks of one that lies (its body as it is laid; under
    its middle, which has no face there, the solid it was made from),
    paws and hocks of one that sits. In mm over the ground, under it below nought."""
    D, long, size = dog['sink'], dog['longer'], dog['size']
    if dog['kind'] == 'red':
        spots = {'elbow': round_(84, 0.070, 0), 'breastbone': round_(88, 0.100, 0), 'belly': round_(45, 0.090, 0), 'haunch': round_(-34, 0.080, 0), 'hock': round_(-45, 0.045, 0)}
    else:
        spots = {'breastbone': (0, 0, 0.150), 'belly': (0, 0, -0.045 - long * 0.5)}
        for side, sg in (('left', 1), ('right', -1)):
            spots.update({side + ' elbow': (sg * 0.060, 0, 0.085), side + ' haunch': (sg * 0.060, 0, -0.150 - long), side + ' hock': (sg * 0.077, 0, -0.185 - long)})
    off = {'lies, ' + n: (laid[np.hypot(laid[:, 0] - p[0], laid[:, 2] - p[2]) < 0.024][:, 1].min(initial=9.0) - D) * size * 1000 for n, p in spots.items()}
    for n in spots if dog['kind'] == 'red' else ('breastbone', 'belly'):
        off['lies, ' + n] = max(0.0, float(body.d(np.array([[spots[n][0], D, spots[n][2]]], dtype=F32))[0])) * size * 1000
    W = r.matrices(poses['sit'])
    for side in 'LR':
        for bone, n in (('fore-paw.', 'forepaw'), ('hind-paw.', 'hock')):
            V = np.concatenate([np.asarray(g.V, dtype=float)[np.asarray(b) == bone + side] for b, g, _ in r.asked])
            M = np.array(W[bone + side])
            off['sits, ' + n + ' ' + side] = ((V * size @ M[:3, :3].T + M[:3, 3])[:, 1].min() - poses['down']['sit'] * -1) * 1000
    print('GROUND', name, {n: round(float(v), 1) for n, v in off.items()})
    bad = [n for n, v in off.items() if abs(v) > (3.0 if n.startswith('lies') else 4.0)]
    if bad:
        raise SystemExit(f'{name} does not rest on the ground: ' + '; '.join(f'{n} {off[n]:.1f} mm' for n in bad))


def held(r, rest):
    """The rig with the one body that is seen in that rest, for whoever is made in one pose (the fold's pups, the study's bronzes)."""
    names, lies = list(r.bones), rest == 'lie'

    def seen(b, g):
        own = g.bones(names) if hasattr(g, 'B') else {b}
        return own <= KEPT if lies else own != {'laid'}
    r.parts = [(b, m, g) for b, m, g in r.parts if seen(b, g)]
    return r


# -- how a dog stands, sits, runs and lies: its paws put on the ground and the joints between worked out

def plant(r, pose, drop, z):
    """Turns each foreleg's three joints so its paw stands flat on the ground z ahead, the root let down by drop."""
    s = r.bones['body'][1][1] / BODY
    for side in 'LR':
        names = ['fore' + n + side for n in ('.', '-low.', '-paw.')]
        sole = np.array([*r.bones[names[2]][1], 1.0])
        sole[1] = 0.0
        x = np.zeros(3)

        def off(v):
            W = r.matrices({**pose, **{n: (float(a), 0, 0) for n, a in zip(names, v)}})
            M = np.array(W[names[2]])
            at = M @ sole
            flat = math.degrees(math.atan2(M[2, 1], M[1, 1]))
            return np.array([(at[2] / s - z) * 90, (at[1] / s + drop) * 90, flat * 0.06, v[0] * 0.004, max(0.0, v[1]) * 0.02, v[1] * 0.003])
        lam, now = 1.0, off(x)
        for _ in range(80):
            A = np.stack([(off(x + d) - now) / 0.5 for d in np.eye(3) * 0.5], axis=1)
            dx = np.clip(np.linalg.solve(A.T @ A + lam * 1e-4 * np.eye(3), -A.T @ now), -20, 20)
            new = off(x + dx)
            x, now, lam = (x + dx, new, lam * 0.5) if new @ new < now @ now else (x, now, lam * 3)
        for n, a in zip(names, x):
            pose[n] = (round(float(a), 1), 0, 0)
    return pose


def led(r, pose, goals, free):
    """The pose with the joints of free turned so that the spots of goals come where they are wanted: [(bone, spot of the rig at rest, where to, how much each way counts)]."""
    x = np.array([pose[b][k] for b, k in free], dtype=float)
    start = x.copy()

    def put(v):
        out = {b: list(a) for b, a in pose.items()}
        for (b, k), a in zip(free, v):
            out[b][k] = float(a)
        return out

    def off(v):
        W = r.matrices(put(v))
        return np.concatenate([*(((np.array(W[b]) @ np.array([*p, 1.0]))[:3] - np.array(to)) * 300 * np.array(w) for b, p, to, w in goals), (v - start) * 0.01])
    lam, now = 1.0, off(x)
    for _ in range(200):
        A = np.stack([(off(x + d) - now) / 0.5 for d in np.eye(len(x)) * 0.5], axis=1)
        dx = np.clip(np.linalg.solve(A.T @ A + lam * 1e-3 * np.eye(len(x)), -A.T @ now), -12, 12)
        new = off(x + dx)
        x, now, lam = (x + dx, new, lam * 0.5) if new @ new < now @ now else (x, now, min(lam * 3, 1e6))
    print('LED', r.name, np.round(now[:3 * len(goals)] / 300 * 1000, 1).tolist(), x.round().tolist())
    return {b: tuple(round(float(a), 1) for a in v) for b, v in put(x).items()}


def dog_poses(r, name, dog):
    def folded(pitch):                                                 # haunches down, the thigh along the ground, whatever the back does
        return {b + side: (a, 0, 0) for side in 'LR' for b, a in (('hind.', -62 - pitch), ('hind-low.', 92), ('hind-paw.', -30))}

    def ear(a, b=0):
        return {'ear.L': (a, 0, b), 'ear.R': (a, 0, -b)}
    stand = {'neck': (-4, 0, 0), 'head': (6, 0, 0), 'tail': (-12, 0, 0), 'tail2': (-10, 0, 0), **ear(0)}
    sit = {'body': (-27, 0, 0), 'chest': (9, 0, 0), 'neck': (2, 0, 0), 'head': (18, 0, 0), 'tail': (6, 0, 0), 'tail2': (4, 0, 0), **ear(0)}
    lie = {'body': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (6, 0, 0), 'tail': (-22, 22, 0), 'tail2': (-2, 30, 0), **ear(0)}
    run = {'neck': (13, 0, 0), 'head': (-10, 0, 0), 'tail': (-26, 0, 0), 'tail2': (-10, 0, 0), **ear(26, 16)}
    ahead = 0.215
    if name == 'dachshund-2':                                          # Moose: the chin down on whatever there is, or whoever, and half asleep
        lie.update({'neck': (16, 0, 0), 'head': (-8, 0, 0), 'lids': (50, 0, 0)})
        ahead = 0.190
    s, D = r.bones['body'][1][1] / BODY, dog['sink']
    if dog['kind'] == 'red':                                           # Poppy: round, nose to tail, asleep
        def rest(p):
            return bent(dog, np.array([p]) + HEAD, True)[0] * s
        lie.update({'body': (0, -20, 0), 'chest': (0, 60, 0), 'neck': (45, 45, 0), 'head': (-45, 55, 0), 'tail': (-30, -58, 0), 'tail2': (-6, -52, 0), 'lids': (SHUT, 0, 0), 'ear.L': (0, 0, 22)})
        joint, nape = np.array(round_(118, 0.112, 0.066)), 0.08 * np.array([0.5 * -math.cos(math.radians(140)), 0.866, 0.5 * math.sin(math.radians(140))])
        goals = [('neck', r.bones['neck'][1], joint * s, (1, 1, 1)), ('neck', np.array(r.bones['neck'][1]) + np.array([0, 0.0584, -0.0547]) * s, (joint + nape) * s, (0.5, 0.5, 0.5)), ('head', r.bones['head'][1], np.array(round_(192, 0.112, 0.038)) * s, (1, 1, 1)),
                 ('head', rest((0, 0.010, 0.128)), np.array(round_(262, 0.098, 0.040)) * s, (0.7, 1, 0.7)), ('head', rest((0, 0.100, 0)), (np.array(round_(192, 0.112, 0.038)) + np.array([0.030, 0.096, -0.020])) * s, (0.3, 0.6, 0.3))]
        lie = led(r, lie, goals, [('body', 1), ('body', 0), ('chest', 0), ('chest', 1), ('neck', 0), ('neck', 1), ('neck', 2), ('head', 0), ('head', 1), ('head', 2)])
        ahead = 0.190
    stand['lids'] = (0, 0, 0)
    for more in range(24):                                             # sitting, the chest goes down until the forepaws are on the ground: short legs, and a long back differs by dog
        up = plant(r, {**sit, 'chest': (9 + more, 0, 0), 'neck': (2 - 0.5 * more, 0, 0), 'head': (18 - 0.5 * more, 0, 0), **folded(-27)}, -0.074, 0.110)
        paw = r.bones['fore-paw.L'][1]
        if (np.array(r.matrices(up)['fore-paw.L']) @ np.array([paw[0], 0, paw[2], 1.0]))[1] < 0.074 * s + 0.0015:
            break
    lie = plant(r, {**lie, **{b + side: (a, 0, 0) for side in 'LR' for b, a in (('hind.', -40), ('hind-low.', 66), ('hind-paw.', -26))}}, -D, ahead)
    return {
        'stand': stand, 'run': run,
        'sit': up, 'lie': lie,
        'down': {'sit': round(-0.074 * s, 4), 'lie': round(-D * s, 4)},
    }
