"""The owner's dachshunds as they are, hair by hair: a still in Blender's Cycles, not yet for the site.
blender -b --python dogs_real.py -- --dog poppy --shot clay-side,fur-1-head --out DIR [--size 1600] [--samples 160] [--hair 1.0] [--cache DIR]
Millimetres in the making, metres in the scene. x is ahead, y the dog's left, z up; 0 is the ground under the withers.
"""
###############  what each dog is  ###############
import argparse
import math
import os
import sys
import time
import zlib

import bpy
import numpy as np
import openvdb
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

F32 = np.float32

DOGS = {
    'poppy': {
        'girth': 1.03, 'longer': 0.0, 'tuck': 4.0,                                      # width of the trunk; mm more of back; mm the loin is drawn up
        'skull': 0.97, 'dome': 2.5, 'muzzle': (1.03, 0.95, 0.95),                       # width; mm more of crown; the muzzle's length, width, depth
        'eye': {'r': 10.6, 'wide': 7.7, 'up': 5.9, 'down': 5.0, 'turn': 40.0, 'lift': 5.0, 'slant': 9.0,
                'iris': ('#1d0e08', '#3a1e10', '#080403'), 'white': '#8d7466'},           # iris: its middle, its light part, its edge
        'ear': {'line': [(-22, 24, 24), (-25, 34, 29.5), (-23, 43.5, 26), (-18, 50, 10), (-11, 50.5, -13), (-4, 47, -35), (-1, 44.5, -54)], 'wide': 28.5, 'roll': 7.0},
        'nose': ('#0d0c0d', '#1b191a'), 'rim': '#140c0a',
        'coat': {'body': '#9a5e39', 'back': '#814a2c', 'light': '#ab7349', 'pale': '#b8895d', 'face': '#a36a42', 'soot': '#2a1b15', 'ear': '#814a2b', 'tail': '#3d281c'},
        'soot': [(-58, 30, 42, 0.62), (-92, -28, 38, 0.60), (-150, 24, 34, 0.45), (-24, -26, 36, 0.62), (-205, -10, 36, 0.32), (-122, 4, 34, 0.42), (-2, 32, 26, 0.36)],
        'grey': 0.0,
    },
}

HEAD = np.array([122.0, 0.0, 262.0])                                                    # the head's own middle, under the crown
CUT_AT, CUT_WAY = np.array([84.0, 0.0, 224.0]), np.array([0.70, 0.0, 0.714])            # the plane across the neck between the fine mesh and the coarse
FINE, COARSE = 0.5, 1.0                                                                 # mm of grid for the head and for the rest


###############  small sums  ###############
def ease(a: float, b: float, v: np.ndarray) -> np.ndarray:
    """0 at a, 1 at b, smooth between; a may be the greater."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def one(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smin(a: np.ndarray, b: np.ndarray, k: np.ndarray | float) -> np.ndarray:
    e = np.maximum(k - np.abs(a - b), 0) / np.maximum(k, 1e-6)
    return np.minimum(a, b) - e * e * k * 0.25


def noise(P: np.ndarray, size: float, seed: int = 0) -> np.ndarray:
    """Smooth random numbers, -1 to 1, that change over size mm."""
    q = P / size + seed * 17.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P))
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                n = (i[:, 0] + x) * 73856093 ^ (i[:, 1] + y) * 19349663 ^ (i[:, 2] + z) * 83492791
                n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
                out += ((n % 10007) / 5003.0 - 1.0) * np.where(x, f[:, 0], 1 - f[:, 0]) * np.where(y, f[:, 1], 1 - f[:, 1]) * np.where(z, f[:, 2], 1 - f[:, 2])
    return out


def curve(pts: list, n: int = 10) -> np.ndarray:
    """Points along a smooth line through pts."""
    P = [np.array(p, dtype=float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = [0.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3)
           for i in range(1, len(P) - 2) for t in np.arange(n) / n]
    return np.array(out + [P[-2]])


def linear(c: str) -> np.ndarray:
    """A written colour as light."""
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def turned(rx: float, ry: float, rz: float) -> np.ndarray:
    return np.array(Euler([math.radians(v) for v in (rx, ry, rz)], 'XYZ').to_matrix())


###############  solids: (distance of points, low corner, high corner)  ###############
def ball(c: tuple, r: tuple, turn: tuple = (0, 0, 0)) -> tuple:
    c, r, R = np.array(c, dtype=F32), np.array(r, dtype=F32), turned(*turn).astype(F32)

    def d(P: np.ndarray) -> np.ndarray:
        q = (P - c) @ R
        a = np.sqrt(((q / r) ** 2).sum(axis=1))
        return a * (a - 1) / np.maximum(np.sqrt(((q / (r * r)) ** 2).sum(axis=1)), 1e-6)
    m = np.sqrt(((R * r) ** 2).sum(axis=1))
    return d, c - m, c + m


def bar(pts: list, radii: list, smooth: int = 0) -> tuple:
    """A round bar through points, smooth: so many steps between them on a curve."""
    A, r = np.array(pts, dtype=float), np.array(radii, dtype=float)
    if smooth:
        both = curve(np.column_stack([A, r]), smooth)
        A, r = both[:, :3], both[:, 3]
    A, r = A.astype(F32), r.astype(F32)

    def d(P: np.ndarray) -> np.ndarray:
        out = np.full(len(P), 1e3, dtype=F32)
        for a, b, ra, rb in zip(A, A[1:], r, r[1:]):
            ab = b - a
            t = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
            out = np.minimum(out, np.sqrt(((P - a - t[:, None] * ab) ** 2).sum(axis=1)) - (ra + (rb - ra) * t))
        return out
    return d, A.min(axis=0) - r.max(), A.max(axis=0) + r.max()


def loft(rows: list, power: float = 2.2) -> tuple:
    """A body along x from sections (x, top, bottom, half width, egg): egg above 0 is wider at the top than below."""
    T = np.array(rows, dtype=float)
    T = T[np.argsort(T[:, 0])]
    S = curve(T, 12)
    S = S[np.argsort(S[:, 0])]

    def d(P: np.ndarray) -> np.ndarray:
        x = np.clip(P[:, 0], S[0, 0], S[-1, 0])
        top, bot, w, egg = (np.interp(x, S[:, 0], S[:, i]).astype(F32) for i in (1, 2, 3, 4))
        h, zc = np.maximum((top - bot) / 2, 0.5), (top + bot) / 2
        qz = (P[:, 2] - zc) / h
        w = w * (1 + egg * 1.2 * np.tanh(qz / 1.2))
        qy = np.abs(P[:, 1]) / w
        r = (qy ** power + np.abs(qz) ** power) ** (1 / power)
        r_ = np.maximum(r, 0.2)
        g = np.sqrt((qy ** (power - 1) / w) ** 2 + (np.abs(qz) ** (power - 1) / h) ** 2) * r_ ** (1 - power)
        v = (r - 1) / np.maximum(g, 1 / (3 * np.maximum(w, h)))
        dx = np.abs(P[:, 0] - x)
        v = np.where(v > 0, v, np.maximum(v, -np.maximum(np.minimum(P[:, 0] - S[0, 0], S[-1, 0] - P[:, 0]), 0)))       # an end buried in another part must be deeper than the seam is round
        return np.where(dx > 0, np.sqrt(np.maximum(v, 0) ** 2 + dx ** 2), v).astype(F32)
    w = (S[:, 3] * (1 + np.abs(S[:, 4]) * 1.2)).max()
    return d, np.array([S[0, 0], -w, S[:, 2].min()]), np.array([S[-1, 0], w, S[:, 1].max()])


def moved(solid: tuple, by: np.ndarray) -> tuple:
    d, lo, hi = solid
    return lambda P: d(P - by.astype(F32)), lo + by, hi + by


###############  the body, part by part: (join or cut, how round the seam, solid)  ###############
def trunk(dog: dict) -> list:
    g, t, more = dog['girth'], dog['tuck'], dog['longer']
    rows = [(64, 140, 117, 9, 0.0), (52, 166, 98, 31 * g, 0.05), (32, 186, 79, 43 * g, 0.10), (2, 200, 65, 52 * g, 0.14), (-40, 201, 60, 58 * g, 0.12), (-90, 199, 65, 59 * g, 0.08),
            (-140, 199, 78 + t, 54 * g, 0.02), (-185, 200, 94 + t, 49 * g, 0.0), (-228, 198, 108, 47 * g, 0.0), (-265, 193, 120, 42 * g, 0.0), (-293, 184, 134, 28 * g, 0.0), (-304, 174, 148, 14, 0.0)]
    rows = [(x - more * float(ease(-20, -200, np.array(x))), *r) for x, *r in rows]
    long_back = [(-10, 13, 192), (-70, 15, 189), (-140, 16, 188), (-200, 15, 188), (-245, 12, 183)]
    return [
        ('add', 0, loft(rows)),
        ('add', 10, ball((50, 0, 122), (19, 16, 27), (0, -14, 0))),                       # the point of the breastbone
        ('add', 12, bar([(48, 0, 98), (15, 0, 73), (-25, 0, 68), (-70, 0, 73), (-120, 0, 90)], [10, 11, 11, 11, 9], 6)),      # and its keel
        ('add', 10, ball((40, 25, 118), (18, 17, 30), (0, -12, -20))),                    # breast muscle
        ('add', 14, bar(long_back, [9, 11, 11.5, 11, 8], 6)),                              # the long muscles of the back
        ('add', 8, ball((14, 42 * g, 160), (17, 12, 42), (8, 24, 0))),                    # shoulder blade
        ('add', 6, bar([(-1, 19, 199), (12, 35, 176), (32, 45, 142)], [6, 7, 9], 6)),     # its spine, to the point of the shoulder
        ('add', 8, ball((-12, 49 * g, 122), (27, 12, 32), (4, -32, 0))),                  # triceps
        ('add', 14, bar([(38, 39, 134), (20, 45, 110), (-2, 48, 93)], [15, 15, 13], 6)),   # upper arm
        ('add', 14, ball((-246, 28, 154), (40, 21, 34), (0, 20, 0))),                     # rump
        ('add', 8, ball((-243, 37, 128), (36, 17, 42), (3, 22, -4))),                     # thigh, the outer muscle
        ('add', 8, ball((-216, 38, 122), (17, 14, 36), (0, -8, 0))),                      # and the one before it
        ('add', 7, ball((-272, 28, 128), (17, 14, 32), (0, -16, 0))),                     # hamstrings
        ('add', 20, bar([(-135, 28, 104), (-172, 37, 106), (-206, 40, 112)], [6, 9, 10], 6)),               # the fold of the flank
        ('add', 18, bar([(-278, 0, 173), (-312, 0, 167), (-350, 0, 151), (-395, 0, 134), (-442, 0, 126), (-486, 0, 131)], [18, 13, 9.8, 7.4, 5.2, 2.6], 8)),
    ]


def legs(dog: dict) -> list:
    out = [
        ('add', 7, bar([(-6, 50, 92), (4, 47, 64), (11, 42, 38), (13, 41, 28)], [17, 14.5, 12, 11.5], 6)),
        ('add', 5, bar([(-16, 50, 97), (-13, 50, 84), (-2, 47, 58)], [8, 8.5, 6], 6)),    # the elbow and the bone behind
        ('add', 5, ball((14, 41, 29), (11.6, 11.2, 13))),                                 # wrist
        ('add', 3, ball((1, 42, 25), (5, 5.5, 5))),                                       # the pad behind it
        ('add', 7, bar([(-204, 42, 104), (-222, 43, 86), (-250, 41, 66), (-271, 39, 56)], [19, 17, 11.5, 9], 6)),
        ('add', 4, bar([(-262, 41, 100), (-276, 40, 74), (-283, 39, 57)], [7, 4.2, 6.5], 6)),              # the heel's cord
        ('add', 5, bar([(-279, 39, 55), (-277, 39, 34), (-270, 40, 16)], [9.5, 8.6, 9.5], 6)),
    ]
    for at, size, heading in PAWS:
        out += paw(np.array(at), size, heading)
    return out


PAWS = [((20.0, 42.5, 0.0), 1.04, 9.0), ((-263.0, 40.5, 0.0), 0.90, 5.0)]
TOES = [(-12.4, -3.5, 0.94), (-4.3, 2.8, 1.0), (4.3, 2.8, 1.0), (12.4, -3.5, 0.94)]       # across, ahead, size


def toe_at(at: np.ndarray, size: float, heading: float, p: tuple) -> np.ndarray:
    return at + turned(0, 0, heading) @ (np.array(p, dtype=float) * size)


def paw(at: np.ndarray, size: float, heading: float) -> list:
    out = [('add', 6, bar([toe_at(at, size, heading, p) for p in ((-7, -1, 30), (-4, 0, 21), (1, 0, 14))], [10.5 * size, 11.8 * size, 11.8 * size])),
           ('add', 5, ball(toe_at(at, size, heading, (1, 0, 9)), (13 * size, 14.5 * size, 9 * size), (0, 0, heading)))]
    for o, l, s in TOES:
        pts = [(-1 + l, o * 0.75, 14.5), (9 + l, o, 15.0), (17 + l, o * 1.05, 10), (19.5 + l, o * 1.05, 6.5)]
        out.append(('add', 1.6, bar([toe_at(at, size, heading, p) for p in pts], [5.4 * s * size, 5.7 * s * size, 5.2 * s * size, 4.6 * s * size], 5)))
    return out


def neck(dog: dict) -> list:
    k = lambda P: 5 + 13 * ease(150, 118, P[:, 0])                                       # noqa: E731
    return [
        ('add', 20, bar([(4, 0, 160), (38, 0, 182), (70, 0, 211), (97, 0, 240), (112, 0, 256)], [45, 41, 35.5, 31, 28], 8)),
        ('add', 12, bar([(58, 0, 140), (76, 0, 172), (98, 0, 206), (122, 0, 230)], [13, 15, 16, 14], 6)),  # throat
        ('add', 9, bar([(108, 26, 252), (78, 32, 214), (52, 34, 178), (38, 28, 150)], [9, 10, 11, 9], 6)),  # the long muscle of the neck's side
        ('add', 14, bar([(88, 0, 273), (62, 0, 246), (30, 0, 213), (-4, 0, 198)], [18, 19, 17, 9], 6)),       # and its crest
    ], k


def eye_frame(dog: dict) -> tuple:
    """Its left eye: the ball's middle, then the ways across (to the outer corner), up and out."""
    e = dog['eye']
    c = np.array([33.0, 21.2 * dog['skull'], 13.5])
    a, b = math.radians(e['turn']), math.radians(e['lift'])
    out = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)])
    side = one(np.cross(np.array([0, 0, 1.0]), out))                                     # toward its left and back
    up = np.cross(out, side)
    s = math.radians(e['slant'])
    return c, side * math.cos(s) + up * math.sin(s), up * math.cos(s) - side * math.sin(s), out


def slit(dog: dict, P: np.ndarray) -> tuple:
    """How far each spot (from the head's middle, y made the left's) is outside the opening between the lids, mm; and how far out along its look."""
    e = dog['eye']
    c, side, up, out = eye_frame(dog)
    q = P - c
    u, v, w = q @ side, q @ up, q @ out
    ru, rd = ((e['wide'] ** 2 + h * h) / (2 * h) for h in (e['up'], e['down']))
    return np.maximum(np.sqrt(u * u + (v + ru - e['up']) ** 2) - ru, np.sqrt(u * u + (v - rd + e['down']) ** 2) - rd), w


def head(dog: dict) -> list:
    s, dome, e = dog['skull'], dog['dome'], dog['eye']
    ml, mw, md = dog['muzzle']
    X = lambda x: 40 + (x - 40) * ml if x > 40 else x                                    # noqa: E731
    Z = lambda z: 1 + (z - 1) * md                                                       # noqa: E731
    eye = eye_frame(dog)[0]

    def opened(P: np.ndarray) -> np.ndarray:
        o, w = slit(dog, P)
        return np.maximum(o, 3 - w)
    upper = [(-16, 20, -10, 17 * mw, 0.0), (0, 25, -13, 22 * mw, -0.04), (18, 30, -15, 27 * mw, -0.08), (34, 27, -18, 26.0 * mw, -0.12), (50, 21.8, -19, 21.5 * mw, -0.16), (66, 17.8, -19.0, 18.0 * mw, -0.16), (84, 14.4, -18.3, 15.6 * mw, -0.13),
             (98, 11.6, -17.0, 14.0 * mw, -0.08), (107, 8.6, -15.8, 12.0 * mw, 0.0), (113, 3.6, -14.2, 9.0 * mw, 0.0), (116.5, -1, -11.5, 5.5 * mw, 0.0)]
    jaw = [(-14, -14, -33, 23, 0.1), (6, -13, -36, 24, 0.14), (24, -12, -35.5, 22.5, 0.18), (42, -12, -33, 18.5, 0.2), (62, -12, -30, 14.6, 0.2), (80, -12, -27, 11.6, 0.2), (92, -13, -24.4, 9.4, 0.2), (100, -15, -21.6, 6, 0.1)]
    near = lambda P: 1.0 + 11 * ease(48, 26, P[:, 0])                                    # noqa: E731
    parts = [
        ('add', 0, ball((-9, 0, 11 + dome / 2), (45, 32.5 * s, 30 + dome / 2))),
        ('add', 12, ball((15, 0, 14 + dome), (30, 25.5 * s, 21.5))),                      # the forehead
        ('add', 10, ball((-46, 0, 18), (12, 11, 11))),                                    # the bump at the back of it
        ('add', 10, ball((-6, 25 * s, 12), (29, 11, 20), (0, 0, -6))),                    # temples
        ('add', 7, bar([(40, 22 * s, 0), (20, 28 * s, -2), (-6, 31 * s, 1), (-22, 28 * s, 6)], [6.5, 7, 6.5, 5], 6)),      # cheekbone
        ('add', 9, ball((5, 24.5 * s, -12), (25, 10.5, 17), (0, -14, -6))),               # the jaw's muscle
        ('add', 7, ball((29, 17.5 * s, 22.0), (15, 9, 7.5), (0, 14, 26))),                # brow
        ('add', 10, loft([(X(x), Z(a), Z(b), w, eg) for x, a, b, w, eg in upper], 2.3)),
        ('add', 6, ball((X(94), 7.6 * mw, Z(-8.5)), (15, 7.0 * mw, 8.6 * md), (0, 3, -10))),                             # the pad the whiskers stand in
        ('add', near, loft([(X(x), Z(a), Z(b), w * mw, eg) for x, a, b, w, eg in jaw], 2.2)),
        ('add', 8, ball(eye, (e['r'] + 1.15,) * 3)),                                       # the lids, over the ball
        ('cut', 2.2, bar([(X(111), 0, Z(-3)), (X(110), 0, Z(-10)), (X(106.5), 0, Z(-16.5))], [0.7, 0.7, 0.6])),             # the cleft under the nose
        ('cut', 1.2, (opened, eye - 13, eye + 14)),
        ('cut', 0.0, ball(eye, (e['r'] + 0.12,) * 3)),
    ]
    return parts


def nose(dog: dict) -> list:
    ml, mw, md = dog['muzzle']
    at = np.array([40 + 71 * ml, 0, 1 + 0.6 * md])
    n = lambda x, y, z: at + np.array([x, y, z])                                         # noqa: E731
    return [
        ('add', 1.5, ball(n(-0.6, 0, 1.4), (11.0, 9.9, 6.5), (0, 11, 0))),
        ('add', 3.0, ball(n(0.5, 6.5, -0.4), (8.6, 5.1, 6.6), (0, 0, -14))),  # the wings
        ('add', 3.0, ball(n(0.4, 0, -3.8), (8.2, 5.2, 5.0), (0, -14, 0))),    # the column between
        ('cut', 1.2, bar([n(10.5, 4.6, 0.4), n(6.5, 5.6, 0.2), n(0, 5.2, 0.6), n(-6, 4.2, 1.0)], [2.1, 2.6, 2.2, 1.5], 4)),
        ('cut', 0.9, bar([n(9.0, 6.2, -1.0), n(6.2, 10.0, -2.8), n(0.5, 13.0, -3.8)], [1.5, 1.15, 0.7], 4)),              # and the slit that runs out from each
        ('cut', 0.9, bar([n(11.0, 0, 1.5), n(9.4, 0, -4.5), n(7.6, 0, -13.0)], [0.42, 0.55, 0.75], 4)),
    ], at


###############  an ear: a leaf of skin with a fold  ###############
def ear(dog: dict) -> tuple:
    """Its left ear, from the head's middle: the two sides of the leaf as (rows, columns, 3), how far along and across each spot is."""
    e = dog['ear']
    us, vs = np.sin(np.linspace(0, math.pi / 2, 120)), np.sin(np.linspace(-math.pi / 2, math.pi / 2, 61))
    P = curve(e['line'], 16)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / 1.0
    mid = np.stack([np.interp(us * s[-1], s, P[:, i]) for i in range(3)], axis=1)
    way = one(np.gradient(mid, axis=0))
    half = e['wide'] * np.where(us < 0.62, 0.44 + 0.56 * ease(0.05, 0.62, us), np.sqrt(np.maximum(0, 1 - (np.maximum(us - 0.62, 0) / 0.3805) ** 3.2)))
    set_ = np.array([1.0, -0.15, 0.05]) + ease(0.45, 0.0, us)[:, None] * np.array([0, 0.10, 0.50]) + ease(0.05, 0.5, us)[:, None] * np.array([0, -0.45, 0])      # its front edge lies in to the cheek
    across = one(set_ - way * (way * set_).sum(axis=1)[:, None])
    out = np.cross(way, across)
    out = out * np.sign(out[60, 1])
    U, V = np.meshgrid(us, vs, indexing='ij')
    front, back = np.maximum(V, 0), np.maximum(-V, 0)
    lean = -e['roll'] * front ** 2.4 * ease(0.05, 0.45, U) * 1.9 - e['roll'] * 0.8 * back ** 2.5 * ease(0.2, 0.7, U)      # both edges turn in toward the cheek
    lean += 2.6 * np.sin(2.6 * V + 4.5 * U + 0.4) * ease(0.15, 0.8, U) + 1.1 * np.sin(6.0 * V - 5.0 * U) * ease(0.3, 0.9, U)
    lean += 1.6 * np.exp(-((V - 0.30 + 0.5 * (U - 0.2)) / 0.35) ** 2) * ease(0.50, 0.12, U)                                # the ridge where it folds over
    lean *= (half / e['wide'])[:, None] ** 0.8
    G = mid[:, None] + across[:, None] * (half[:, None] * V)[..., None] + out[:, None] * lean[..., None]
    N = one(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
    N = N * np.sign(N[60, 30, 1])
    edge = np.sqrt(np.maximum(0, 1 - np.abs(V) ** 6)) * np.sqrt(np.maximum(0, 1 - np.clip((U - 0.8) / 0.2, 0, 1) ** 6))
    thick = (1.05 + 2.2 * ease(0.30, 0.0, U)) * (0.35 + 0.65 * edge)
    return G + N * thick[..., None], G - N * thick[..., None], U, V


def ear_grid(dog: dict, lo: np.ndarray, shape: tuple, step: float) -> np.ndarray:
    """The leaf as distances on the head's grid."""
    A, B, U, _ = ear(dog)
    n, m = U.shape
    V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)])
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'))
    a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
    Q = [np.stack([a, b, c, d], axis=1), np.stack([a, d, c, b], axis=1) + n * m]
    ring = np.concatenate([np.arange(m), np.arange(1, n) * m + m - 1, (n - 1) * m + np.arange(m - 2, -1, -1), np.arange(n - 2, 0, -1) * m])
    nxt = np.roll(ring, -1)
    Q.append(np.stack([ring, ring + n * m, nxt + n * m, nxt], axis=1))
    g = openvdb.FloatGrid.createLevelSetFromPolygons(((V - lo) / step).astype(np.float64), quads=np.concatenate(Q).astype(np.uint32), transform=openvdb.createLinearTransform(1.0), halfWidth=27.0)
    out = np.full(shape, 27.0, dtype=F32)
    g.copyToArray(out, ijk=(0, 0, 0))
    return out * step


###############  from solids to a skin  ###############
def grid(lo: np.ndarray, hi: np.ndarray, step: float) -> np.ndarray:
    return np.stack(np.meshgrid(*(a + np.arange(int(np.ceil((b - a) / step)) + 1) * step for a, b in zip(lo, hi)), indexing='ij'), axis=-1).astype(F32)


def sculpted(parts: list, lo: np.ndarray, hi: np.ndarray, step: float) -> np.ndarray:
    """Distances on a grid over the left half, each part worked out only where it is."""
    shape = tuple(np.ceil((hi - lo) / step).astype(int) + 1)
    D = np.full(shape, 60.0, dtype=F32)
    axes = [lo[i] + np.arange(shape[i]) * step for i in range(3)]
    for how, k, (d, a, b) in parts:
        pad = 44 if how == 'add' else 10                                                  # wide, whatever its own seam: a later part blends with this one as far as that part's seam is round
        i0 = np.clip(np.floor((a - pad - lo) / step).astype(int), 0, shape)
        i1 = np.clip(np.ceil((b + pad - lo) / step).astype(int) + 1, 0, shape)
        if (i1 <= i0).any():
            continue
        cut = tuple(slice(p, q) for p, q in zip(i0, i1))
        P = np.stack(np.meshgrid(*(ax[c] for ax, c in zip(axes, cut)), indexing='ij'), axis=-1).reshape(-1, 3).astype(F32)
        was, now = D[cut].ravel(), d(P).astype(F32)
        kk = k(P).astype(F32) if callable(k) else k
        D[cut] = (smin(was, now, kk) if how == 'add' else -smin(-was, now, kk)).reshape(D[cut].shape)
    return D


def skinned(D: np.ndarray, lo: np.ndarray, step: float) -> tuple:
    """The surface of a half and its mirror image, as corners in mm and four-cornered faces. lo's y is 0."""
    full = np.concatenate([D[:, :0:-1], D], axis=1)
    g = openvdb.FloatGrid(60.0)
    g.copyFromArray(full.astype(np.float64))
    V, Q = g.convertToQuads(isovalue=0.0)
    V, Q = np.asarray(V, dtype=float) * step + lo - np.array([0, (D.shape[1] - 1) * step, 0]), np.asarray(Q, dtype=np.int64)
    m = V[Q].mean(axis=1) - V.mean(axis=0)
    outward = (m * np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]])).sum() > 0
    return V, Q if outward else Q[:, ::-1]


def kept(V: np.ndarray, Q: np.ndarray, keep: np.ndarray) -> tuple:
    Q = Q[keep[Q].all(axis=1)]
    used, at = np.unique(Q, return_inverse=True)
    return V[used], at.reshape(-1, 4)


def largest(V: np.ndarray, Q: np.ndarray) -> tuple:
    """The biggest piece alone, without what is loose inside."""
    lab = np.arange(len(V))
    E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]])
        new = lab.copy()
        np.minimum.at(new, E[:, 0], m)
        np.minimum.at(new, E[:, 1], m)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    ids, n = np.unique(lab, return_counts=True)
    return kept(V, Q, lab == ids[n.argmax()])


def normals(V: np.ndarray, Q: np.ndarray) -> np.ndarray:
    F = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]])
    N = np.stack([np.bincount(Q.ravel(), np.repeat(F[:, i], 4), len(V)) for i in range(3)], axis=1)
    return one(N)


def smoothed(Q: np.ndarray, A: np.ndarray, times: int, share: float = 0.5, hold: np.ndarray | None = None) -> np.ndarray:
    """Values at corners, each drawn toward the mean of its neighbours. hold: how much of itself a corner keeps."""
    E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    n = np.maximum(np.bincount(E.ravel(), minlength=len(A)), 1)[:, None]
    w = share if hold is None else share * (1 - hold[:, None])
    for _ in range(times):
        S = np.stack([np.bincount(E[:, 0], A[E[:, 1], i], len(A)) + np.bincount(E[:, 1], A[E[:, 0], i], len(A)) for i in range(A.shape[1])], axis=1)
        A = A + (S / n - A) * w
    return A


def creased(dog: dict, V: np.ndarray, N: np.ndarray) -> np.ndarray:
    """What the solids are too coarse for: the lids' folds, loose skin at the wrist, elbow and throat, and nothing quite even."""
    h = V - HEAD
    L = np.stack([h[:, 0], np.abs(h[:, 1]), h[:, 2]], axis=1)
    o, w = slit(dog, L)
    lid = (w > 2) * (np.linalg.norm(L - eye_frame(dog)[0], axis=1) < 22)
    over = ease(-3, 4, (L - eye_frame(dog)[0]) @ eye_frame(dog)[2])                      # above the eye the lid folds, below it hardly does
    out = lid * (0.30 * np.exp(-((o - 0.9) / 0.8) ** 2) - (0.12 + 0.42 * over) * np.exp(-((o - 3.2) / 0.9) ** 2) - 0.18 * (1 - over) * np.exp(-((o - 6.5) / 1.4) ** 2))
    x, y, z = V[:, 0], np.abs(V[:, 1]), V[:, 2]
    n1, n2, n3 = noise(V, 9.0, 1), noise(V, 28.0, 2), noise(V, 4.5, 3)
    fore = (x > -30) * (x < 40) * (y > 22) * ease(28, 38, z) * ease(74, 48, z)
    out += fore * ease(62, 36, z) * 0.22 * np.maximum(np.sin((z + 0.45 * (x - 10) + 5.0 * n2 + 1.5 * n1) * 2 * math.pi / 10.5) + 0.4 * n1, -0.75)        # rings of loose skin over the wrist
    hock = (x < -240) * ease(20, 30, z) * ease(66, 52, z) * (y > 20)
    out += hock * 0.10 * np.sin((z - 0.4 * x + 2 * n2) * 2 * math.pi / 9)
    elbow = np.exp(-((x + 27 + 0.25 * (z - 90)) / 5.0) ** 2) * ease(74, 84, z) * ease(126, 100, z) * ease(30, 40, y)
    out -= 1.8 * elbow
    side = (x + 20) * 0.55 + (z - 200) * 0.83
    nape = ease(8, 30, x) * ease(92, 70, x) * ease(120, 150, z) * (h[:, 0] < -28)
    out += nape * 0.20 * (0.5 + 0.8 * noise(V, 45.0, 6)) * np.sin((side + 9 * n2) * 2 * math.pi / 21) * ease(8, 30, y)                                     # folds round the neck
    ribs = ease(-20, -45, x) * ease(-150, -120, x) * ease(80, 100, z) * ease(176, 150, z) * ease(35, 45, y)
    out += ribs * 0.05 * np.sin((x + 0.45 * (z - 130)) * 2 * math.pi / 15)
    trunk_ = (h @ CUT_WAY + (HEAD - CUT_AT) @ CUT_WAY < 5)
    out += trunk_ * ease(28, 60, z) * (0.55 * n2 + 0.12 * n1)
    brow = np.exp(-((h[:, 0] - 24) / 9) ** 2) * np.exp(-((L[:, 1] - 7.5 - 0.12 * (h[:, 0] - 24)) / 2.6) ** 2) * ease(12, 22, h[:, 2])
    out -= 0.45 * brow                                                                   # the little furrows between the brows
    return V + N * (out + 0.10 * n3 * (~lid.astype(bool)) * (np.linalg.norm(h - [112, 0, 1], axis=1) > 18))[:, None]


def body(dog: dict) -> dict:
    """The whole skin of a dog standing square: V corners in mm, Q faces, N normals, fine: which are of the head's mesh."""
    neck_, near = neck(dog)
    nose_, tip = nose(dog)
    rest = trunk(dog) + legs(dog) + neck_
    skull = [(how, (lambda P, k=k: k(P - HEAD)) if callable(k) else k, moved(s, HEAD)) for how, k, s in head(dog) + nose_]
    lo, hi = np.array([-506.0, 0, -4]), np.array([150.0, 76, 312])
    X = grid(lo, hi, COARSE)
    D = smin(sculpted(skull, lo, hi, COARSE), sculpted(rest, lo, hi, COARSE), near(X.reshape(-1, 3)).reshape(X.shape[:3]).astype(F32))
    Vb, Qb = skinned(D, lo, COARSE)
    Vb, Qb = kept(Vb, Qb, (Vb - CUT_AT) @ CUT_WAY < 1.2)
    lo, hi = np.array([30.0, 0, 176]), np.array([250.0, 82, 312])
    shape = tuple(np.ceil((hi - lo) / FINE).astype(int) + 1)
    leaf = ear_grid(dog, lo - HEAD, shape, FINE)
    neckfirst = sculpted(trunk(dog) + neck_, lo, hi, FINE)
    face = sculpted(skull, lo, hi, FINE)
    X = grid(lo, hi, FINE)
    D = smin(face, neckfirst, near(X.reshape(-1, 3)).reshape(shape).astype(F32))
    root = np.linalg.norm(X - (HEAD + dog['ear']['line'][0]).astype(F32), axis=-1)
    D = smin(D, leaf, 0.5 + 12 * ease(32, 8, root))
    Vh, Qh = skinned(D, lo, FINE)
    Vh, Qh = kept(Vh, Qh, (Vh - CUT_AT) @ CUT_WAY > -1.2)
    (Vb, Qb), (Vh, Qh) = largest(Vb, Qb), largest(Vh, Qh)
    V, Q = np.concatenate([Vb, Vh]), np.concatenate([Qb, Qh + len(Vb)])
    N = normals(V, Q)
    V = creased(dog, V, N)
    V[:, 2] = np.maximum(V[:, 2], 0.4)
    return {'V': V, 'Q': Q, 'N': normals(V, Q), 'fine': np.arange(len(V)) >= len(Vb)}


###############  how it stands  ###############
STANCE = {'head': (0, 12, -22), 'neck': (0, 2, -12), 'fore': (10, -9), 'hind': (-10, 13)}       # degrees (roll, nose down, to its left); mm a paw is ahead, left and right


def spun(P: np.ndarray, at: np.ndarray, angles: tuple, w: np.ndarray) -> np.ndarray:
    """Points turned about at, each by its own share w of the turn."""
    q = Euler([math.radians(v) for v in angles], 'XYZ').to_quaternion()
    axis, angle = np.array(q.axis), q.angle * w[:, None]
    r = P - at
    return at + r * np.cos(angle) + np.cross(np.broadcast_to(axis, r.shape), r) * np.sin(angle) + axis * (r @ axis)[:, None] * (1 - np.cos(angle))


def posed(P: np.ndarray, root: np.ndarray, leaf: np.ndarray, stance: dict) -> np.ndarray:
    """Points of the square-standing dog where the stance has them, each going with the spot of skin it is of. leaf: 1 for an ear."""
    s = (root - CUT_AT) @ CUT_WAY
    wh = np.maximum(ease(-26, 30, s), leaf)
    wn = np.maximum(ease(-14, 70, (root - np.array([18.0, 0, 168])) @ CUT_WAY), leaf)
    P = spun(P, HEAD + [-26, 0, -6], stance['head'], wh)
    P = spun(P, np.array([22.0, 0, 172]), stance['neck'], wn)
    low, y = ease(118, 8, root[:, 2]), root[:, 1]
    dx = np.zeros(len(P))
    for at, name in ((20, 'fore'), (-263, 'hind')):
        near = ease(75, 45, np.abs(root[:, 0] - at)) * low
        dx += near * (stance[name][0] * ease(8, 26, y) + stance[name][1] * ease(-8, -26, y))
    return P + np.stack([dx, 0 * dx, 0 * dx], axis=1)


###############  small parts: eyes, nails  ###############
def eyeball(dog: dict, sg: int, aim: np.ndarray, stance: dict) -> tuple:
    """A ball with the cornea's bulge: corners in mm (posed), faces, colours. aim: where it looks, mm."""
    e = dog['eye']
    c, _, _, out = eye_frame(dog)
    flip = np.array([1, sg, 1])
    c, out = c * flip + HEAD, out * flip
    one_ = np.ones(1)
    c2, tip = posed(c[None], c[None], one_, stance)[0], posed((c + out)[None], c[None], one_, stance)[0]
    axis, want = one(tip - c2), one(aim - c2)
    ang = math.acos(np.clip(axis @ want, -1, 1))
    t = min(1.0, math.radians(15) / max(ang, 1e-6))
    look = one(axis * (1 - t) + want * t)
    a = one(np.cross(np.array([0, 0, 1.0]), look))
    b = np.cross(look, a)
    th, ph = np.linspace(0, math.pi * 0.8, 170), np.arange(240) * 2 * math.pi / 240
    T, H = np.meshgrid(th, ph, indexing='ij')
    r = e['r'] + 0.85 * ease(0.86, 0.15, T)
    V = c2 + (look * np.cos(T)[..., None] + (a * np.cos(H)[..., None] + b * np.sin(H)[..., None]) * np.sin(T)[..., None]) * r[..., None]
    deep, light, edge = (linear(k) for k in e['iris'])
    ray = noise(np.stack([np.cos(H).ravel() * 9, np.sin(H).ravel() * 9, T.ravel() * 3], axis=1), 1.0, 11).reshape(T.shape)
    ray2 = noise(np.stack([np.cos(H).ravel() * 26, np.sin(H).ravel() * 26, T.ravel() * 5], axis=1), 1.0, 12).reshape(T.shape)
    mixed = np.clip(ease(0.36, 0.62, T) * 0.75 + 0.30 * ray + 0.22 * ray2, 0, 1)[..., None]
    C = deep * (1 - mixed) + light * mixed
    C = C * (1 - ease(0.66, 0.80, T)[..., None]) + edge * ease(0.66, 0.80, T)[..., None]
    white = linear(e['white']) * (0.9 + 0.12 * ray[..., None])
    C = C + (white - C) * ease(0.84, 0.93, T)[..., None]
    C = C * ease(0.345, 0.385, T + 0.012 * ray2)[..., None] + 0.0012
    n, m = T.shape
    i, j = (k.ravel() for k in np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'))
    j2 = (j + 1) % m
    return V.reshape(-1, 3), np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j2, i * m + j2], axis=1), C.reshape(-1, 3)


def nails(dog: dict) -> tuple:
    VV, QQ, n = [], [], 0
    for at, size, heading in PAWS:
        for o, l, s in TOES:
            for sg in (1, -1):
                line = curve([toe_at(np.array(at), size, heading, p) for p in ((16 + l, o * 1.05, 9.0), (21.5 + l, o * 1.07, 8.2), (25.2 + l, o * 1.09, 5.2), (27.0 + l, o * 1.10, 2.0))], 6)
                r = np.interp(np.linspace(0, 1, len(line)), [0, 0.6, 1], [2.1, 1.5, 0.5]) * s * size
                way = one(np.gradient(line, axis=0))
                a = one(np.cross(way, np.array([0, 0, 1.0])))
                b = np.cross(a, way)
                ph = np.arange(14) * 2 * math.pi / 14
                V = line[:, None] + (a[:, None] * np.cos(ph)[None, :, None] * 0.82 + b[:, None] * np.sin(ph)[None, :, None] * 1.15) * r[:, None, None]
                V = V.reshape(-1, 3) * [1, sg, 1]
                i, j = (k.ravel() for k in np.meshgrid(np.arange(len(line) - 1), np.arange(14), indexing='ij'))
                q = np.stack([i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j], axis=1)
                VV.append(V)
                QQ.append((q if sg > 0 else q[:, ::-1]) + n)
                n += len(V)
    return np.concatenate(VV), np.concatenate(QQ)


###############  the coat: colour, length and lie at each spot of the skin  ###############
def leafed(dog: dict, b: dict) -> dict:
    """What is ear: how near (1 on it), how far along it, whether its outer side, and which way its hair runs."""
    A, B, U, V = ear(dog)
    G = (A + B) / 2 + HEAD
    n, m = U.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'))
    tree = BVHTree.FromPolygons([tuple(p) for p in G.reshape(-1, 3)], [(int(p), int(p + 1), int(p + m + 1), int(p + m)) for p in i * m + j])
    way = one(np.gradient(G, axis=0) + 0.35 * np.gradient(G, axis=1) * n / m * V[..., None] * U[..., None])
    N = one((A - B))
    leaf, along, outer, lie = np.zeros(len(b['V'])), np.zeros(len(b['V'])), np.zeros(len(b['V'])), np.zeros((len(b['V']), 3))
    L = b['V'] * [1, 0, 1] + np.abs(b['V']) * [0, 1, 0]
    ask = np.nonzero(b['fine'] & (L[:, 1] > 20) & (L[:, 0] < HEAD[0] + 40) & (L[:, 0] > HEAD[0] - 55))[0]
    for v in ask:
        _, _, f, d = tree.find_nearest(Vector(L[v]), 4.5)
        if f is None:
            continue
        r, c = divmod(f, m - 1)
        leaf[v] = 1 if d < 1.75 + 2.2 * max(0.0, 0.30 - U[r, 0]) / 0.30 else 0
        along[v] = U[r, 0]
        outer[v] = 1 if (b['N'][v] * [1, 1 if b['V'][v, 1] > 0 else -1, 1]) @ N[r, c] > 0 else -1
        lie[v] = way[r, c]
    lie[:, 1] *= np.where(b['V'][:, 1] > 0, 1, -1)
    return {'leaf': leaf * ease(0.02, 0.10, along), 'along': along, 'outer': outer * leaf, 'lie': lie}


def combed(dog: dict, b: dict, e: dict) -> np.ndarray:
    """Which way the hair lies at each corner, along the skin."""
    V, N = b['V'], b['N']
    x, y, z, side = V[:, 0], np.abs(V[:, 1]), V[:, 2], np.where(V[:, 1] > 0, 1.0, -1.0)
    h = V - HEAD
    W = np.zeros_like(V)

    def lay(w: np.ndarray, dx: float | np.ndarray, dy: float | np.ndarray, dz: float | np.ndarray) -> None:
        d = one(np.stack([np.broadcast_to(dx, x.shape), np.broadcast_to(dy, x.shape) * side, np.broadcast_to(dz, x.shape)], axis=1).astype(float))
        W[:] = W * (1 - w[:, None]) + d * w[:, None]
    lay(np.ones(len(V)), -1.0, 0.0, -0.75 * ease(196, 120, z) - 0.1)
    lay(ease(90, 70, z) * ease(0.3, 0.8, -N[:, 2]), -1.0, -0.25, 0.0)                    # under the belly
    lay(ease(-40, 5, x) * ease(196, 165, z), -0.55, 0.05, -1.0)                          # shoulder
    lay(ease(-200, -235, x) * ease(190, 150, z), -0.75, 0.0, -1.0)                       # thigh
    lay(ease(28, 52, x) * ease(175, 150, z), -0.05, 0.45, -1.0)                          # breast
    s = (V - np.array([18.0, 0, 168])) @ CUT_WAY
    lay(ease(5, 45, s), -0.70, 0.02, -0.68)                                              # neck
    lay(ease(84, 60, z) * ((y > 24) | (z < 50)), -0.14, 0.0, -1.0)                       # legs
    lay(ease(48, 30, z), -0.14 + 1.3 * ease(48, 10, z), 0.0, -1.0)                       # and gently forward over the feet
    lay(ease(-296, -312, x) * ease(120, 135, z), -1.0, 0.0, -0.22)                       # tail
    head_ = b['fine'] * ease(-52, -30, h[:, 0] + 0.5 * h[:, 2])
    lay(head_, -1.0, 0.10, -0.55 * ease(12, -14, h[:, 2]) + 0.12)
    lay(head_ * ease(30, 60, h[:, 0]) * ease(0, 14, h[:, 2]), -1.0, 0.30, 0.10)
    L = np.stack([h[:, 0], y, h[:, 2]], axis=1)
    c = eye_frame(dog)[0]
    r = L - c
    ring = np.exp(-(np.maximum(np.linalg.norm(r, axis=1) - 11, 0) / 5.5) ** 2) * (y > 5) * b['fine']
    r = one(r) + np.array([-0.75, 0, 0.0])
    W += (one(r) * np.stack([np.ones(len(V)), side, np.ones(len(V))], axis=1) - W) * (0.6 * ring)[:, None]
    for at, turn, wide in ((np.array([52.0, 19, 128]), 1.0, 17.0), (np.array([-288.0, 24, 122]), -1.0, 15.0)):           # the whorls
        q = np.stack([x, y, z], axis=1) - at
        w = np.exp(-(np.linalg.norm(q, axis=1) / wide) ** 2)
        swirl = one(np.cross(N, q * np.stack([np.ones(len(V)), side, np.ones(len(V))], axis=1)) * (turn * side)[:, None] + 0.55 * q * np.stack([np.ones(len(V)), side, np.ones(len(V))], axis=1))
        W += (swirl - W) * (0.40 * w)[:, None]
    W = np.where((e['leaf'] > 0.3)[:, None], e['lie'], W)
    n1, n2 = noise(V, 34.0, 21), noise(V, 11.0, 22)
    W += np.cross(N, W) * (0.10 * n1 + 0.07 * n2)[:, None] * (1 - 0.5 * b['fine'])[:, None]
    W = one(W - N * (W * N).sum(axis=1)[:, None])
    W = smoothed(b['Q'], W, 60, 0.6)
    return one(W - N * (W * N).sum(axis=1)[:, None])


def coated(dog: dict, b: dict) -> dict:
    """At each corner of the skin: colour (as light), length of hair mm, hairs a square cm (0 is bare), how far it stands up, how sooty."""
    e = leafed(dog, b)
    V, N = b['V'], b['N']
    x, y, z = V[:, 0], np.abs(V[:, 1]), V[:, 2]
    h = V - HEAD
    L = np.stack([h[:, 0], y, h[:, 2]], axis=1)
    col = {k: linear(v) for k, v in dog['coat'].items()}
    C = np.tile(col['body'], (len(V), 1))
    n1, n2, n3 = noise(V, 30.0, 31), noise(V, 9.0, 32), noise(V * [0.4, 1, 1], 3.0, 33)

    def dye(c: np.ndarray, w: np.ndarray) -> None:
        C[:] = C + (c - C) * np.clip(w, 0, 1)[:, None]
    head_ = b['fine'] * ease(-40, -18, h[:, 0] + 0.4 * h[:, 2]) * (1 - e['leaf'])
    dye(col['back'], 0.55 * ease(165, 198, z + 6 * n1) * (1 - b['fine']))
    dye(col['light'], (0.30 + 0.35 * n1) * ease(170, 120, z) * (1 - b['fine']))
    dye(col['pale'], 0.70 * ease(20, 52, x + 5 * n2) * ease(190, 150, z) * ease(60, 85, z))  # breast
    dye(col['pale'], 0.55 * ease(95, 72, z + 4 * n2) * ease(0.0, 0.7, -N[:, 2]))             # belly
    dye(col['light'], 0.60 * ease(66, 28, z) * ((y > 22) | (z < 50)))
    dye(col['pale'], 0.35 * ease(-262, -290, x) * ease(180, 160, z) * ease(90, 115, z) * ease(26, 14, y))
    dye(col['face'], 0.60 * head_)
    dye(col['pale'], head_ * (0.45 * ease(4, -14, h[:, 2]) + 0.20 * np.maximum(n1, 0)))
    dye(col['light'], 0.45 * ease(0, 45, (V - np.array([30.0, 0, 175])) @ CUT_WAY) * (1 - head_) * (1 - e['leaf']) * ease(-0.5, 0.6, N[:, 0]))      # the throat goes over into the face
    dye(col['back'], head_ * 0.60 * ease(20, 40, h[:, 2]) * ease(34, 4, h[:, 0]))
    dye(col['back'], head_ * 0.40 * np.exp(-((L[:, 1] - 4) / 5.5) ** 2) * ease(20, 40, h[:, 0]) * ease(100, 60, h[:, 0]) * (h[:, 2] > 8))
    c, *_ = eye_frame(dog)
    o, w = slit(dog, L)
    lid = (w > 2) * (np.linalg.norm(L - c, axis=1) < 18)
    dye(col['soot'], 0.85 * lid * ease(4.4, 1.0, o + 0.6 * n2))
    nose_, tip = nose(dog)
    dn = np.full(len(V), 60.0)
    ask = np.linalg.norm(L - tip, axis=1) < 40
    for how, k, s in nose_:
        if how == 'add':
            dn[ask] = smin(dn[ask], s[0](L[ask].astype(F32)), k)
    dye(col['soot'], head_ * (0.62 * ease(20, 1, dn + 2.5 * n2) + 0.30 * ease(46, 10, dn) * ease(0, 8, h[:, 2])))         # dusk toward the nose
    dye(col['ear'], 0.80 * (e['leaf'] > 0.2) * (e['outer'] > 0))
    dye(col['soot'], 0.35 * (e['outer'] > 0) * ease(0.55, 1.0, e['along'] + 0.1 * n2))
    dye(col['face'], 0.6 * (e['outer'] < 0) * ease(0.2, 0.4, e['along']))
    dye(col['ear'], 0.7 * (e['outer'] < 0) * ease(0.4, 0.2, e['along']))
    dye(col['tail'], 0.72 * ease(-370, -480, x + 14 * n2))
    dye(col['tail'], 0.35 * ease(-312, -340, x) * ease(0.1, 0.8, N[:, 2]))
    soot = np.zeros(len(V))
    for sx, sy, r, k in dog['soot']:                                                    # patches, seen from above: from the middle of the back round its side
        a = np.sqrt((x - sx) ** 2 * 0.7 + (V[:, 1] - sy) ** 2)
        soot = np.maximum(soot, k * ease(r, r * 0.15, a + 15 * n1 + 9 * n2 + 5 * n3) * ease(128, 178, z + 8 * n2))
    soot = np.maximum(soot, 0.10 * ease(160, 195, z))
    if dog['grey']:
        dye(linear('#b9b2a8'), dog['grey'] * ease(60, 90, h[:, 0]) * head_)

    long = np.full(len(V), 9.5)
    set_ = lambda v, w_: long + (v - long) * np.clip(w_, 0, 1)                           # noqa: E731
    long = set_(12.0, ease(20, 50, x) * ease(180, 150, z))
    long = set_(10.0, ease(90, 72, z))
    long = set_(15.0, ease(-262, -285, x) * ease(95, 115, z) * ease(185, 165, z))
    long = set_(13.0, ease(-300, -315, x))
    long = set_(7.0, ease(80, 45, z) * ((y > 22) | (z < 50)))
    long = set_(4.6, ease(34, 18, z))
    long = set_(6.0, head_)
    long = set_(4.2, head_ * ease(0, 36, h[:, 0]))
    long = set_(2.7, head_ * ease(45, 85, h[:, 0]))
    long = set_(2.0, head_ * ease(12, 2, dn))
    long = set_(3.0, lid * ease(6, 1.5, o))
    long = set_(6.5, e['outer'] > 0)
    long = set_(3.6, e['outer'] < 0)
    many = np.where(b['fine'], 1500.0, 620.0)
    many = many * np.where(e['outer'] < 0, 0.40, np.clip(np.where(b['fine'], 6.0, 11.0) / long, 1.0, 3.6) ** 1.35)       # the shorter, the closer they must stand to hide the skin
    lips = lipline(dog, L)
    many = many * ease(0.5, 1.3, dn) * np.where(lid, ease(0.7, 1.3, o) * (1 + 0.9 * ease(9, 4, o)), 1.0) * ease(0.8, 1.8, lips) * ease(2.0, 4.0, z)
    many = many * np.where((np.linalg.norm(L - c, axis=1) < dog['eye']['r'] + 0.5), 0, 1)
    stand = 0.13 - 0.04 * ease(0.6, 0.95, N[:, 2]) + 0.05 * ease(20, 50, x) * (1 - b['fine']) + 0.06 * np.maximum(n1, 0)
    stand = np.where(e['leaf'] > 0.3, 0.14, stand)
    dark = np.maximum(np.maximum(ease(1.1, 0.4, dn), 0.9 * lid * ease(1.9, 0.9, o)), 0.85 * ease(1.6, 0.5, lips))
    wet = np.where(lid, 0.35 * dark, dark)
    skin_ = (C * 0.6 + C.mean(axis=1)[:, None] * 0.4) * 0.42                             # hide under hair: duller than the hair is
    skin_ = skin_ + (linear(dog['rim']) - skin_) * np.clip(np.maximum(dark, 0.6 * (z < 3)), 0, 1)[:, None]
    skin_ = skin_ + (linear('#b98a78') * 0.8 - skin_) * (0.55 * (e['outer'] < 0))[:, None]
    return {'colour': np.clip(C, 0.001, 1), 'skin': np.clip(skin_, 0.001, 1), 'long': long, 'many': many, 'stand': stand, 'soot': soot, 'wet': wet, 'pad': ease(1.0, 0.4, dn), 'leaf': e['leaf'], 'lie': combed(dog, b, e)}


def lipline(dog: dict, L: np.ndarray) -> np.ndarray:
    """How far each spot of the head is from the edge of the upper lip, mm."""
    ml, mw, md = dog['muzzle']
    X = lambda x: 40 + (x - 40) * ml                                                     # noqa: E731
    Z = lambda z: 1 + (z - 1) * md                                                       # noqa: E731
    pts = [(X(111), 0, Z(-14.6)), (X(107), 7.0 * mw, Z(-16.2)), (X(97), 10.5 * mw, Z(-17.8)), (X(80), 13.0 * mw, Z(-19.2)), (X(62), 16.2 * mw, Z(-19.6)), (X(48), 19.5 * mw, Z(-19.0)), (X(38), 22.0 * mw, Z(-17.0))]
    d = np.full(len(L), 60.0)
    ask = (L[:, 0] > 20) & (L[:, 2] < 10)
    d[ask] = bar(pts, [0.8] * 6 + [0.4], 8)[0](L[ask].astype(F32))
    return d


###############  the hairs  ###############
STEPS = 7                                                                               # points of one hair


def bending(b: dict, way: np.ndarray) -> np.ndarray:
    """How the skin curves away along the hair at each corner, 1/mm."""
    V, Q = b['V'], b['Q']
    N = smoothed(Q, b['N'], 3)
    N = one(N)
    E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    e, dN = V[E[:, 1]] - V[E[:, 0]], N[E[:, 1]] - N[E[:, 0]]
    a = (e * way[E[:, 0]]).sum(axis=1)
    num = np.bincount(E[:, 0], (dN * way[E[:, 0]]).sum(axis=1) * a, len(V))
    k = num / np.maximum(np.bincount(E[:, 0], a * a, len(V)), 1e-6)
    return smoothed(Q, k[:, None], 6)[:, 0]


def grown(b: dict, coat: dict, share: float, stance: dict, seen: np.ndarray, rng: np.random.Generator) -> dict:
    """Every hair: points in mm where the stance has them, colour, half its thickness mm. seen: which corners of the skin the camera has near."""
    V, Q = b['V'], b['Q']
    T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    T = T[seen[T].any(axis=1)]
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 200
    want = area * coat['many'][T].mean(axis=1) * share
    each = rng.poisson(want)
    t = np.repeat(np.arange(len(T)), each)
    u, v = rng.random(len(t)), rng.random(len(t))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    w = np.stack([1 - u - v, u, v], axis=1)
    at = lambda A: (A[T[t]] * (w[..., None] if A.ndim == 2 else w)).sum(axis=1)          # noqa: E731
    kappa = np.clip(bending(b, coat['lie']), -0.03, 0.16)
    root, n, d = at(V), one(at(b['N'])), at(coat['lie'])
    d = one(d - n * (d * n).sum(axis=1)[:, None])
    k, long, stand, soot, leaf, C = at(kappa), at(coat['long']), at(coat['stand']), at(coat['soot']), at(coat['leaf']), at(coat['colour'])
    N = len(root)
    print('  hairs', N, flush=True)
    # tufts: one hair in so many leads those round it
    lead = rng.choice(N, max(N // 16, 1), replace=False)
    tree = KDTree(len(lead))
    for i, p in enumerate(root[lead]):
        tree.insert(p, i)
    tree.balance()
    near = np.array([tree.find(p)[1] for p in root])
    c = root[lead][near]
    tuft = rng.random(len(lead))[near]
    stray = rng.random(N) < 0.022
    a = rng.normal(0, 0.10, N) + (tuft - 0.5) * 0.34 + stray * rng.normal(0, 0.45, N)
    s = np.cross(n, d)
    d = d * np.cos(a)[:, None] + s * np.sin(a)[:, None]
    long = long * np.clip(rng.normal(0.95, 0.15, N), 0.45, 1.35) * (0.88 + 0.24 * tuft) * np.where(stray, 1.15, 1)
    lift = stand * np.clip(rng.normal(1, 0.3, N), 0.2, 2.2) * (0.75 + 0.5 * rng.random(len(lead))[near]) * np.where(stray, 2.0, 1)
    pull = np.clip(rng.normal(0.42, 0.18, N), 0, 0.85) * (~stray)
    gap = (c - root)
    gap = gap - n * (gap * n).sum(axis=1)[:, None]
    sway = rng.normal(0, 0.05, N)
    P = np.zeros((N, STEPS, 3), dtype=F32)
    f = np.linspace(0, 1, STEPS)
    kk = np.where(np.abs(k) < 1e-4, 1e-4, k)
    for i, q in enumerate(f):
        g = q * long
        on, off = np.sin(kk * g) / kk, -(1 - np.cos(kk * g)) / kk
        up = long * lift * (1.9 * q - 0.95 * q * q) - 0.25
        P[:, i] = root + d * on[:, None] + n * (off + up)[:, None] + gap * (pull * q ** 1.4)[:, None] + s * (sway * long * q * q)[:, None]
    for i in range(0, N, 100000):
        m = slice(i, i + 100000)
        P[m] = posed(P[m].reshape(-1, 3).astype(float), np.repeat(root[m], STEPS, axis=0), np.repeat(leaf[m], STEPS), stance).reshape(-1, STEPS, 3)
    shade = np.clip(rng.normal(1, 0.16, N), 0.5, 1.6) * (0.92 + 0.16 * rng.random(len(lead))[near])
    C = C * shade[:, None] * np.stack([np.ones(N), 1 + rng.normal(0, 0.03, N), 1 + rng.normal(0, 0.06, N)], axis=1)
    dark = rng.random(N) < soot * (0.80 + 0.35 * (tuft - 0.5)) + 0.004
    C[dark] = linear('#1d120c') * (0.6 + 0.9 * rng.random(dark.sum()))[:, None]
    pale = (rng.random(N) < 0.03) & ~dark
    C[pale] = C[pale] * 1.5
    thick = np.interp(long, [2, 6, 14], [0.030, 0.034, 0.042]) * np.clip(rng.normal(1, 0.15, N), 0.6, 1.5) / math.sqrt(min(1.0, share))
    return {'P': P, 'C': np.clip(C, 0.002, 0.95), 'r': thick}


def bristles(dog: dict, b: dict, coat: dict, stance: dict, rng: np.random.Generator) -> dict:
    """Whiskers, the long hairs over the eyes and on the cheek, and the lashes."""
    ml, mw, md = dog['muzzle']
    X = lambda x: 40 + (x - 40) * ml                                                     # noqa: E731
    seeds = []                                                                          # (spot from the head's middle, way, length, thickness, droop, colour)
    dark, light = linear('#1a110c'), linear('#c9a884')
    for row in range(4):
        for i in range(6 - row // 2):
            x, z = 101 - i * 5.0 - row * 1.8, -1.5 - row * 3.2 - i * 0.5
            seeds.append(((X(x), 10 * mw, z), (-0.35 - 0.10 * i, 1.0, 0.10 - 0.24 * row), 17 + 4.2 * i + 2 * rng.random(), 0.075, 0.20, dark if rng.random() < 0.72 else light))
    for i in range(7):
        seeds.append(((X(92 - 7 * i), 4.0, -23), (-0.5, 0.35, -1.0), 9 + 5 * rng.random(), 0.05, 0.1, dark))
    for i in range(5):
        seeds.append(((27 + 2.3 * i, 17.5 - 0.6 * i, 28), (0.15 - 0.22 * (4 - i) * 0.5, 0.35, 1.0), 13 + 7 * rng.random(), 0.055, 0.35, dark))
    for i in range(3):
        seeds.append(((20 - 3 * i, 32, -9 - 2 * i), (-0.5, 1.0, -0.35), 18 + 6 * rng.random(), 0.055, 0.2, dark))
    c, side, up, out = eye_frame(dog)
    for i in range(34):
        u = -6.4 + 13.0 * (i + rng.random()) / 34
        e = dog['eye']
        ru = (e['wide'] ** 2 + e['up'] ** 2) / (2 * e['up'])
        v = math.sqrt(max(ru * ru - u * u, 0)) - ru + e['up'] + 0.5
        w = math.sqrt(max((e['r'] + 1.3) ** 2 - u * u - v * v, 1))
        seeds.append((tuple(c + side * u + up * v + out * w), tuple(out * 0.9 + up * (0.35 + 0.2 * rng.random()) + side * (0.05 * u + 0.1 * rng.normal())), 3.6 + 1.6 * rng.random(), 0.034, -0.35, dark))
    tree = BVHTree.FromPolygons([tuple(p) for p in b['V'][b['fine']] - HEAD], [tuple(int(i) for i in q) for q in b['Q'][b['fine'][b['Q']].all(axis=1)] - np.argmax(b['fine'])])
    P, C, r = [], [], []
    f = np.linspace(0, 1, STEPS)[:, None]
    for sg in (1, -1):
        for at, way, long, thick, droop, colour in seeds:
            flip = np.array([1, sg, 1])
            spot = np.array(tree.find_nearest(Vector(np.array(at) * flip))[0])
            w = one(np.array(way) * flip + rng.normal(0, 0.07, 3))
            line = spot + w * long * f * (1 + rng.normal(0, 0.06)) - np.array([0, 0, 1.0]) * long * droop * f * f - np.array([1.0, 0, 0]) * long * 0.12 * f * f - w * 0.6
            P.append(posed(line + HEAD, np.repeat((spot + HEAD)[None], STEPS, axis=0), np.ones(STEPS), stance))
            C.append(colour)
            r.append(thick)
    return {'P': np.array(P), 'C': np.array(C), 'r': np.array(r)}


###############  into Blender  ###############
def attribute(data: bpy.types.ID, name: str, kind: str, where: str, field: str, A: np.ndarray) -> None:
    a = data.attributes.get(name) or data.attributes.new(name, kind, where)
    a.data.foreach_set(field, np.asarray(A, dtype=F32).ravel())


def meshed(name: str, V: np.ndarray, Q: np.ndarray, material: bpy.types.Material, **values: np.ndarray) -> bpy.types.Object:
    m = bpy.data.meshes.new(name)
    m.from_pydata((V / 1000).tolist(), [], Q.tolist())
    m.shade_smooth()
    for k, A in values.items():
        if A.ndim == 2:
            attribute(m, k, 'FLOAT_COLOR', 'POINT', 'color', np.column_stack([A, np.ones(len(A))]))
        else:
            attribute(m, k, 'FLOAT', 'POINT', 'value', A)
    m.materials.append(material)
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def stranded(name: str, g: dict, material: bpy.types.Material, taper: float = 0.25) -> bpy.types.Object:
    c = bpy.data.hair_curves.new(name)
    n = len(g['P'])
    c.add_curves([STEPS] * n)
    attribute(c, 'position', 'FLOAT_VECTOR', 'POINT', 'vector', g['P'] / 1000)
    shape = np.interp(np.linspace(0, 1, STEPS), [0, 0.45, 1], [0.9, 1.0, taper])
    attribute(c, 'radius', 'FLOAT', 'POINT', 'value', (g['r'][:, None] * shape[None]) / 1000)
    attribute(c, 'tint', 'FLOAT_COLOR', 'CURVE', 'color', np.column_stack([g['C'], np.ones(n)]))
    c.materials.append(material)
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    return o


def material(name: str) -> tuple:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')

    def node(kind: str, **inputs: object) -> bpy.types.Node:
        n = t.nodes.new(kind)
        for k, v in inputs.items():
            s = n.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket):
                t.links.new(v, s)
            else:
                s.default_value = v
        return n
    return m, t, out, node


def named(node: object, name: str) -> bpy.types.Node:
    a = node('ShaderNodeAttribute')
    a.attribute_name = name
    return a


def hair_material(name: str, rough: float, round_: float, coat: float = 0.0) -> bpy.types.Material:
    m, t, out, node = material(name)
    h = node('ShaderNodeBsdfHairPrincipled')
    h.model = 'CHIANG'
    h.parametrization = 'COLOR'
    tint, info = named(node, 'tint'), node('ShaderNodeHairInfo')
    ramp = node('ShaderNodeMapRange', Value=info.outputs['Intercept'])
    ramp.inputs['To Min'].default_value, ramp.inputs['To Max'].default_value = 0.62, 1.12     # darker at the root than at its tip
    mul = node('ShaderNodeVectorMath')
    mul.operation = 'SCALE'
    t.links.new(tint.outputs['Color'], mul.inputs[0])
    t.links.new(ramp.outputs[0], mul.inputs['Scale'])
    t.links.new(mul.outputs[0], h.inputs['Color'])
    for k, v in (('Roughness', rough), ('Radial Roughness', round_), ('Coat', coat), ('Random Roughness', 0.3)):
        h.inputs[k].default_value = v
    t.links.new(h.outputs[0], out.inputs['Surface'])
    return m


def skin_material() -> bpy.types.Material:
    m, t, out, node = material('hide')
    pad, wet = named(node, 'pad'), named(node, 'wet')
    where = node('ShaderNodeTexCoord')
    cells = node('ShaderNodeTexVoronoi', Vector=where.outputs['Object'], Scale=980.0)
    cells.feature = 'DISTANCE_TO_EDGE'
    fine = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=2600.0)
    grain = node('ShaderNodeMapRange', Value=cells.outputs['Distance'])
    grain.inputs['From Max'].default_value = 0.28
    both = node('ShaderNodeMath')
    both.operation = 'MULTIPLY_ADD'
    t.links.new(fine.outputs[0], both.inputs[0])
    both.inputs[1].default_value = 0.35
    t.links.new(grain.outputs[0], both.inputs[2])
    bump = node('ShaderNodeBump', Height=both.outputs[0], Distance=0.00011)
    t.links.new(pad.outputs['Fac'], bump.inputs['Strength'])
    rough = node('ShaderNodeMapRange', Value=wet.outputs['Fac'])
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.62, 0.40
    s = node('ShaderNodeBsdfPrincipled', Base_Color=named(node, 'skin').outputs['Color'], Roughness=rough.outputs[0], Normal=bump.outputs[0])
    s.inputs['Subsurface Weight'].default_value = 0.12
    s.inputs['Subsurface Radius'].default_value = (0.0016, 0.0007, 0.0004)
    s.inputs['Subsurface Scale'].default_value = 1.0
    t.links.new(s.outputs[0], out.inputs['Surface'])
    return m


def plain(name: str, colour: str, rough: float, coat: float = 0.0, attr: str = '') -> bpy.types.Material:
    m, t, out, node = material(name)
    s = node('ShaderNodeBsdfPrincipled', Roughness=rough)
    if attr:
        t.links.new(named(node, attr).outputs['Color'], s.inputs['Base Color'])
    else:
        s.inputs['Base Color'].default_value = (*linear(colour), 1)
    s.inputs['Coat Weight'].default_value, s.inputs['Coat Roughness'].default_value = coat, 0.015
    s.inputs['Coat IOR'].default_value = 1.42
    s.inputs['Specular IOR Level'].default_value = 0.0 if attr else 0.5                 # an eye shines on its cornea alone
    t.links.new(s.outputs[0], out.inputs['Surface'])
    return m


###############  light and stage  ###############
def aimed(o: bpy.types.Object, at: np.ndarray, to: np.ndarray) -> bpy.types.Object:
    o.location = Vector(np.asarray(at) / 1000)
    o.rotation_euler = Vector((np.asarray(to) - np.asarray(at)) / 1000).to_track_quat('-Z', 'Y').to_euler()
    return o


def lamp(name: str, at: np.ndarray, to: np.ndarray, size: tuple, watts: float, colour: tuple, mirrored: bool = True) -> None:
    d = bpy.data.lights.new(name, 'AREA')
    d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', size[0] / 1000, size[1] / 1000, watts, colour
    o = aimed(bpy.data.objects.new(name, d), at, to)
    o.visible_glossy = mirrored
    bpy.context.scene.collection.objects.link(o)


def sky(colour: tuple, strength: float) -> None:
    w = bpy.data.worlds.new('sky')
    w.use_nodes = True
    n = w.node_tree.nodes['Background']
    n.inputs[0].default_value, n.inputs[1].default_value = (*colour, 1), strength
    bpy.context.scene.world = w


def studio(to: np.ndarray, view: np.ndarray, grey: str) -> None:
    """A grey sheet, a window's light from the front, a cool edge from behind. view: from the dog to the camera, level."""
    side = np.array([-view[1], view[0], 0])
    prof = [(1500, 0), (0, 0), (-900, 0)] + [(-900 - 700 * math.sin(a), 700 - 700 * math.cos(a)) for a in np.linspace(0.1, math.pi / 2, 14)] + [(-1600, 3500)]
    V = np.array([to * [1, 1, 0] + view * p + side * s + np.array([0, 0, z]) for p, z in prof for s in (-4500, 4500)])
    Q = np.array([(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
    meshed('sheet', V, Q, plain('sheet', grey, 0.85))
    lamp('window', to + view * 900 - side * 800 + [0, 0, 850], to, (620, 820), 26, (1.0, 0.965, 0.92))
    lamp('fill', to + view * 1100 + side * 1200 + [0, 0, 250], to, (1300, 1300), 7, (0.90, 0.95, 1.0), False)
    lamp('edge', to - view * 900 + side * 800 + [0, 0, 700], to, (350, 1000), 14, (0.96, 0.98, 1.0))
    sky((0.55, 0.6, 0.65), 0.10)


def terrace(to: np.ndarray) -> None:
    """The town's pale paving under its sun."""
    m, t, out, node = material('paving')
    where = node('ShaderNodeTexCoord')
    big = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=5.0, Detail=9.0)
    pits = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=160.0, Detail=8.0, Roughness=0.7)
    ramp = node('ShaderNodeMix', Factor=big.outputs[0])
    ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value, ramp.inputs[7].default_value = (*linear('#94846a'), 1), (*linear('#c9baa0'), 1)
    ramp2 = node('ShaderNodeMapRange', Value=pits.outputs[0])
    ramp2.inputs['From Min'].default_value, ramp2.inputs['From Max'].default_value = 0.30, 0.52
    ramp2.inputs['To Min'].default_value = 0.72
    mul = node('ShaderNodeVectorMath')
    mul.operation = 'SCALE'
    t.links.new(ramp.outputs[2], mul.inputs[0])
    t.links.new(ramp2.outputs[0], mul.inputs['Scale'])
    bump = node('ShaderNodeBump', Height=pits.outputs[0], Distance=0.0010, Strength=0.45)
    s = node('ShaderNodeBsdfPrincipled', Roughness=0.8, Normal=bump.outputs[0])
    t.links.new(mul.outputs[0], s.inputs['Base Color'])
    t.links.new(s.outputs[0], out.inputs['Surface'])
    rng = np.random.default_rng(4)
    V, Q = [], []
    for i in range(-9, 10):                                                             # slabs with open joints, none quite level
        for j in range(-6, 14):
            x, y = i * 520 - 60 + (j % 2) * 260, j * 390 + 60
            up, lean = rng.normal(0, 0.8), rng.normal(0, 0.0012, 2)
            for inset, z in ((3.0, -16), (3.0, -4), (7.0, 0)):
                V += [(x + sx * (260 - inset), y + sy * (195 - inset), z + up - 0.9 + lean[0] * sx * 260 + lean[1] * sy * 195) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            b = len(V) - 12
            Q += [(b + 4 * r + k, b + 4 * r + (k + 1) % 4, b + 4 * r + 4 + (k + 1) % 4, b + 4 * r + 4 + k) for r in range(2) for k in range(4)] + [(b + 8, b + 9, b + 10, b + 11)]
    meshed('slabs', np.array(V, dtype=float), np.array(Q), m)
    meshed('joints', np.array([(-4000, -4000, -9), (4000, -4000, -9), (4000, 4000, -9), (-4000, 4000, -9)], dtype=float), np.array([[0, 1, 2, 3]]), plain('joints', '#6d6049', 0.95))
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy, d.angle, d.color = 5.2, math.radians(0.6), (1.0, 0.90, 0.76)
    o = aimed(bpy.data.objects.new('sun', d), to + np.array([500, -1300, 1500]), to)
    bpy.context.scene.collection.objects.link(o)
    sky((0.50, 0.66, 0.95), 0.62)


UP = {'head': (0, -14, -14), 'neck': (0, -10, -10), 'fore': (10, -9), 'hind': (-10, 13)}
SHOTS = {                                                                               # stance, camera round from the way its nose points (degrees), up (degrees), how far mm, lens mm, what is in the middle, stage, high by wide
    'fur-1-head': ({'head': (0, 6, -16), 'neck': (0, 0, -12), 'fore': (0, 0), 'hind': (0, 0)}, -31, 6, 540, 100, 'head', 'studio', 0.85),
    'fur-2-standing-side': (STANCE, None, 7, 2300, 100, 'body', 'studio', 0.62),
    'fur-3-from-above': (UP, -38, 52, 1500, 60, 'body', 'studio', 0.75),
    'fur-5-profile': ({'head': (0, 0, 0), 'neck': (0, 0, 0), 'fore': (0, 0), 'hind': (0, 0)}, -90, 2, 700, 100, 'head', 'studio', 0.85),       # these two are for judging by, not for showing
    'fur-6-front': ({'head': (0, 0, 0), 'neck': (0, 0, 0), 'fore': (0, 0), 'hind': (0, 0)}, 0, 4, 1100, 100, 'head', 'studio', 1.2),
    'fur-4-stone': (STANCE, -30, 16, 1900, 85, 'body', 'stone', 0.70),
}


###############  the pictures  ###############
def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--dog', default='poppy')
    p.add_argument('--shot', default='clay-1-head')
    p.add_argument('--out', required=True)
    p.add_argument('--size', type=int, default=1600)
    p.add_argument('--samples', type=int, default=160)
    p.add_argument('--hair', type=float, default=1.0)
    p.add_argument('--cache', default='')
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


def made(dog: dict, cache: str) -> dict:
    """The skin, kept in cache for as long as the lines that make it stay as they are."""
    text = open(__file__).read()
    text = text[text.index('DOGS = {'):text.index('###############  how it stands')] + repr(dog)
    name = os.path.join(cache, 'skin-%x.npz' % (zlib.crc32(text.encode()))) if cache else ''
    if name and os.path.exists(name):
        return dict(np.load(name))
    b = body(dog)
    if name:
        np.savez(name, **b)
    return b


def shot(name: str, args: argparse.Namespace, dog: dict, b: dict, coat: dict) -> None:
    clay = name.startswith('clay')
    stance, turn, lift, far, lens, mid, stage, tall = SHOTS['fur' + name[4:]] if clay else SHOTS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    P0 = np.stack([HEAD, HEAD + [60, 0, 0]])
    h0, h1 = posed(P0, P0, np.ones(2), stance)
    ahead = one((h1 - h0) * [1, 1, 0])
    to = {'head': h0 + (h1 - h0) * 0.50 + [0, 0, -7], 'body': np.array([-105.0, 0, 148])}[mid]
    a = math.radians(-90 if turn is None else turn) + (0 if turn is None else math.atan2(ahead[1], ahead[0]))
    view = np.array([math.cos(a), math.sin(a), 0])
    eye = to + (view * math.cos(math.radians(lift)) + np.array([0, 0, math.sin(math.radians(lift))])) * far
    cam = bpy.data.cameras.new('camera')
    cam.lens, cam.clip_start, cam.clip_end = lens, 0.01, 50
    cam.dof.use_dof, cam.dof.aperture_fstop = not clay, 16.0 if mid == 'head' else 8.0
    aim = posed((HEAD + [48, -20, 8])[None], (HEAD + [48, -20, 8])[None], np.ones(1), stance)[0]
    cam.dof.focus_distance = float((aim - eye) @ one(to - eye)) / 1000
    o = aimed(bpy.data.objects.new('camera', cam), eye, to)
    sc.collection.objects.link(o)
    sc.camera = o
    if stage == 'studio':
        studio(to * [1, 1, 0] + [0, 0, 180], view, '#5d605f')
    else:
        terrace(np.array([-100.0, 0, 100]))
    V = posed(b['V'], b['V'], coat['leaf'], stance)
    grey = plain('clay', '#9a938b', 0.55)
    meshed('hide', V, b['Q'], grey if clay else skin_material(), skin=coat['skin'], wet=coat['wet'], pad=coat['pad'])
    NV, NQ = nails(dog)
    meshed('nails', posed(NV, NV * [1, 1, 0] + [0, 0, 10], np.zeros(len(NV)), stance), NQ, plain('horn', '#17110e', 0.35))
    for sg in (1, -1):
        EV, EQ, EC = eyeball(dog, sg, eye, stance)
        meshed('eye', EV, EQ, plain('eye', '', 0.5, 1.0, 'iris'), iris=EC)
    if not clay:
        rng = np.random.default_rng(7)
        s = np.linalg.norm(V - to, axis=1)
        seen = s < 330 if mid == 'head' else np.ones(len(V), dtype=bool)
        stranded('coat', grown(b, coat, args.hair, stance, seen, rng), hair_material('coat', 0.31, 0.45))
        stranded('bristles', bristles(dog, b, coat, stance, rng), hair_material('bristle', 0.25, 0.35), 0.12)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'GPU', 48 if clay else args.samples, True, 0.015
    cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 14, 4, 6, 12, 8
    sc.cycles_curves.shape = 'RIBBONS'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.resolution_x, sc.render.resolution_y = args.size, int(args.size * tall)
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 93
    sc.render.filepath = os.path.join(args.out, name + '.jpg')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('  %s in %.0f s' % (sc.render.filepath, time.time() - t), flush=True)


ARGS = asked()
DOG = DOGS[ARGS.dog]
np.seterr(invalid='ignore')
T0 = time.time()
SKIN = made(DOG, ARGS.cache)
print('skin', len(SKIN['V']), 'corners', len(SKIN['Q']), 'faces, %.0f s' % (time.time() - T0), flush=True)
COAT = coated(DOG, SKIN)
print('coat, %.0f s' % (time.time() - T0), flush=True)
for each in ARGS.shot.split(','):
    shot(each, ARGS, DOG, SKIN, COAT)
