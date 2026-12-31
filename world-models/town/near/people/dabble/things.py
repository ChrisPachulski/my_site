# What the child at the fountain has that nobody else has: a ladle of turned wood in his right hand and two turns of twisted cord round his left wrist.
#   ladle(hand, wrist, s), cord(wrist, way, thick) -> wear.Piece      hand: 4x4, how the town's hand.R goes from rest to his pose (body.town_bones); wrist: that bone's place at rest
#   blender --background --factory-startup --python things.py -- FIGURE.json BODY.npz LOOK.png      draws them alone, from as near as one comes
# The ladle's line is the plain one's (dabbling() in forecourt.py), so that nothing jumps where near and far change places.
import json
import math
import os
import sys

import bpy                                                   # noqa: F401
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.append(os.environ['NEAR_LIBS'])
import body                                                  # noqa: E402
from shape import ROLL, SIDE                                 # noqa: E402
from wear import Piece, TAU, joined, normals, rod, unit      # noqa: E402

GRIP = np.array([0.034, -0.088, 0.004])                      # from the wrist to what the right hand holds, at 1.72 m; people.py's GRIP in a mirror
LINE = [(0, 0, -0.070), (0, 0.004, 0.10), (0, 0.002, 0.27), (0, -0.018, 0.330), (0, -0.065, 0.370), (0, -0.16, 0.394), (0, -0.285, 0.4085), (0, -0.310, 0.4110), (0, -0.328, 0.4215), (0, -0.340, 0.4380)]      # its end lies along the bowl's outside, as one piece with it
THICK = [0.0128, 0.0108, 0.0092, 0.0088, 0.0088, 0.0092, 0.0112, 0.0116, 0.0100, 0.0040]
SLANT = math.radians(14)
BOWL = np.array([0, -0.355, 0.478])
# the bowl from the middle of its foot out, over its rim and in again, in thousandths at 1.72 m; one row in three of its inside stands proud: the turner's tool
CUP = [(0, 0.0), (21, 0.0), (24.5, 1.5), (27, 5.5), (32.5, 8.3), (38, 11.8), (44, 16.6), (50, 22.5), (55, 28.6), (59, 35), (62, 41), (63.5, 46), (66.0, 49.2), (66.4, 51.2), (65.0, 52.6), (62.6, 52.2), (61.0, 49.5), (57.0, 38.0), (54.6, 33.4), (54.0, 32.2), (47.5, 24.0), (44.6, 21.2), (43.6, 20.6), (34, 14.0), (30.6, 12.3), (29.4, 12.0), (15, 8.0), (0, 7.2)]
WOOD_AT = (SIDE + 0.02, 1.90)                                # its strip of the sheet, where the old man's roll has its own: grain along the handle, and round the bowl


def curved(P, n):
    """n points evenly along a smooth line through P, and how far along it each lies, 0 to 1."""
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    t = np.linspace(0, 1, 24, endpoint=False)[:, None]
    fine = np.concatenate([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]) / 1.0
    at = np.linspace(0, s[-1], n)
    return np.stack([np.interp(at, s, fine[:, k]) for k in range(3)], 1), np.interp(at, s, np.linspace(0, len(P) - 1, len(fine)))


def lathed(profile, sides, uv0, uvs):
    """A profile (from the axis, up) turned about y: a piece with its normals from its own form."""
    R = np.asarray(profile, float)
    th = np.linspace(0, TAU, sides + 1)
    V = np.stack([R[:, :1] * np.sin(th), np.repeat(R[:, 1:], sides + 1, 1), R[:, :1] * np.cos(th)], -1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays(uv0[0] + uvs[0] * th[None] / TAU, uv0[1] + uvs[1] * (s / s[-1])[:, None]), -1)
    I = np.arange(len(R) * (sides + 1)).reshape(len(R), -1)   # noqa: E741
    a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    V = V.reshape(-1, 3)
    T = T[np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-12]
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if f[:, 1][V[T][:, :, 1].max(1) < R[1, 1] + 1e-6].sum() > 0:      # its foot looks down
        T = T[:, ::-1]
    N = normals(V, T).reshape(len(R), sides + 1, 3)
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])             # no seam where it closes
    N[0], N[-1] = (0, -1, 0), (0, 1, 0)
    return Piece(V, T, uv.reshape(-1, 2), N.reshape(-1, 3))


def hollow(J, side):
    """The middle of what a closed hand goes round: of the circles through its fingers' three joints, between the forefinger and the little one."""
    a = unit(J['finger2-2.' + side] - J['finger5-2.' + side])
    out = []
    for f in (2, 3, 4, 5):
        p, q, r = [v - a * (v @ a) for v in (J['finger%d-%d.%s' % (f, k, side)] for k in (1, 2, 3))]
        u, v = q - p, r - p
        n = np.cross(u, v)
        out.append(p + (np.cross(n, u) * (v @ v) + np.cross(v, n) * (u @ u)) / (2 * n @ n))
    return np.mean(out, 0) + a * np.mean([J['finger%d-1.%s' % (f, side)] @ a for f in (2, 3, 4, 5)])


def ladle(hand, wrist, s, fist):
    """hand, wrist: the town's; fist: hollow() of his own hand, which the handle is moved sideways into, a centimetre or so."""
    P, at = curved(LINE, 46)
    P[:, 0] += 0.0016 * np.sin(at * 2.1)                      # cut from a branch: it is not quite straight
    handle = rod(P, np.interp(at, range(len(THICK)), THICK) * (1 + 0.03 * np.sin(at * 7.0)), WOOD_AT, (0.42, 0.05), 18)
    end = lathed([(0, -0.0060), (0.0075, -0.0052), (0.0120, -0.0018), (0.0136, 0.0020), (0.0128, 0.0060)], 18, (WOOD_AT[0], WOOD_AT[1] + 0.055), (0.05, 0.02))
    end.V, end.N = end.V[:, [0, 2, 1]] * [1, -1, 1] + P[0], end.N[:, [0, 2, 1]] * [1, -1, 1]      # the knob it is hung up by
    cup = lathed(np.array(CUP) / 1000, 44, (WOOD_AT[0], WOOD_AT[1] + 0.06), (0.42, 0.075))
    th = np.arctan2(cup.V[:, 0], cup.V[:, 2])
    cup.V = cup.V * [1.03, 1, 0.98] + np.stack([0 * th, 0.0012 * np.sin(2 * th + 0.7) * (cup.V[:, 1] / 0.05), 0 * th], 1) + BOWL      # wood goes a little out of round as it dries
    out = joined([handle, end, cup])
    c, d = math.cos(SLANT), math.sin(SLANT)
    lean = np.array([[1, 0, 0], [0, c, -d], [0, d, c]])
    out.V = ((out.V @ lean.T + GRIP) * s + wrist) @ hand[:3, :3].T + hand[:3, 3]
    out.N = unit(out.N @ lean.T @ hand[:3, :3].T)
    line = ((P[:24] @ lean.T + GRIP) * s + wrist) @ hand[:3, :3].T + hand[:3, 3]
    off = fist - line[np.linalg.norm(line - fist, axis=1).argmin()]
    print('LADLE moved into his fist by, mm', np.round(off * 1000, 1))
    out.V = out.V + off
    out.kind[:] = ROLL
    return out


def cord(wrist, way, thick):
    """Two turns of cord of two strands, knotted, the ends left: wrist, its middle; way, along the arm; thick, how far its skin is from the middle, by angle."""
    way = unit(way)
    x = unit(np.cross(way, [0.2, 0.9, 0.1]))
    y = np.cross(way, x)
    n = 104
    a = np.linspace(0, 2 * TAU, n)
    own = np.interp(a % TAU, np.linspace(0, TAU, len(thick)), thick)
    mid = wrist + (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) * (own + 0.0016)[:, None] + np.outer(0.0036 * (a / TAU - 1) + 0.0008 * np.sin(a * 1.5), way)
    along = unit(np.gradient(mid, axis=0))
    off = unit(np.cross(along, way))
    up = np.cross(along, off)
    turn = np.linspace(0, TAU * 26, n)
    strands = [rod(mid + (off * np.cos(turn + k)[:, None] + up * np.sin(turn + k)[:, None]) * 0.00085, 0.00105, (SIDE + 0.005, 2.26), (0.20, 0.010), 4, False) for k in (0, math.pi)]
    knot = mid[0] * 0.5 + mid[-1] * 0.5 + off[0] * np.sign(off[0] @ (mid[0] - wrist)) * 0.0012
    side = along[0]
    ends = [rod(np.array([knot, knot + side * g * 0.004 - way * 0.002, knot + side * g * 0.007 + [0, -0.004, 0], knot + side * g * 0.008 + [0, -0.013, 0]]), [0.0018, 0.0014, 0.0012, 0.0016], (SIDE + 0.005, 2.26), (0.03, 0.010), 6) for g in (-1, 1)]
    out = joined(strands + ends)
    out.kind[:] = 1
    return out


def main(figure, body_, look):
    with open(figure) as f:
        fig = json.load(f)
    b = np.load(body_)
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    rest = {n: np.array(h, float) for n, _, h in fig['bones']}
    held = ladle(body.town_bones(fig)['hand.R'], rest['hand.R'], 1.20 / 1.72, hollow(J, 'R'))
    way = unit(J['wrist.L'] - J['lowerarm02.L'])
    at = J['wrist.L'] - way * 0.014
    V = b['V'][:13380]
    flat = V - at - np.outer((V - at) @ way, way)
    r = np.linalg.norm(flat, axis=1)
    near = (np.abs((V - at) @ way) < 0.006) & (r < 0.05)
    x = unit(np.cross(way, [0.2, 0.9, 0.1]))
    y = np.cross(way, x)
    ang = np.arctan2(flat[near] @ y, flat[near] @ x) % TAU
    o = np.argsort(ang)
    band = cord(at, way, np.interp(np.linspace(0, TAU, 25), ang[o], r[near][o], period=TAU))
    print('LADLE', len(held.T), 'CORD', len(band.T), 'triangles; lowest', held.V[:, 1].min().round(3), 'farthest', held.V[:, 2].max().round(3))
    F, names = b['F'], [str(n) for n in b['names']]
    arm = b['W'][:, [names.index(n + s) for n in ('forearm.', 'hand.') for s in 'LR']].sum(1) > 0.6      # his forearms and hands alone, on the rim they lean on
    arm[13380:] = False
    q = [J['finger%d-2.R' % i] for i in (2, 3, 4, 5)]
    print('LEFT over the rim, mm', {k: round(float(J[k][1] - 0.82) * 1000) for k in ['wrist.L'] + ['finger%d-%d.L' % (f, j) for f in range(1, 6) for j in (1, 2, 3)]})
    print('FIST from', np.round(q[0], 3), 'to', np.round(q[-1], 3), 'handle', np.round(held.V[:19].mean(0), 3), np.round(held.V[19 * 14:19 * 15].mean(0), 3), 'left hand, lowest', b['V'][arm & (b['V'][:, 0] > 0), 1].min().round(3))
    import show
    rim = np.array([(x_, y_, z_) for x_ in (-0.6, 0.6) for z_, y_ in ((0.14, 0.70), (0.14, 0.79), (0.17, 0.82), (0.65, 0.82), (0.68, 0.79), (0.68, 0.70))])
    side = [(k, k + 1, k + 7, k + 6) for k in range(5)]
    c, w, g = held.V[-1], J['wrist.L'], J['wrist.R']
    show.shots([dict(V=held.V, F=held.T, color=(0.33, 0.17, 0.08), rough=0.5), dict(V=band.V, F=band.T, color=(0.6, 0.55, 0.42)), dict(V=b['V'], F=F[arm[F].all(1)], color=(0.45, 0.42, 0.40)), dict(V=rim, F=side, color=(0.5, 0.5, 0.48))], look,
               [(-60, 0.45, float(g[1]), 50, float(g[0]), float(g[2]) + 0.05), (60, 0.45, float(g[1]), 50, float(g[0]), float(g[2]) + 0.05), (0, 0.45, float(g[1]) + 0.03, 50, float(g[0]), float(g[2])), (60, 0.42, float(w[1]), 50, float(w[0]), float(w[2])), (-30, 0.42, float(w[1]) + 0.02, 50, float(w[0]), float(w[2])), (-70, 1.1, 0.78, 50, 0.0, 0.5)], (800, 800))

if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
