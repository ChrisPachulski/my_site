# What the child at the fountain has that nobody else has (shape.py's first lines say how it is asked for): a ladle of turned wood in his right hand, two turns of twisted cord round his left
# wrist, a strap for a belt, knotted and slid round to his left side, and on the sheet a patch, the wet of the basin, and the wood itself.
# The ladle's line is the plain one's (dabbling() in forecourt.py), so that nothing jumps where near and far change places.
import json
import math

import numpy as np
from scipy import ndimage as nd

import body
from paint import grain, rgb
from shape import HIDE, ROLL, TABBY, TUNIC_AT, held, lent
from wear import Piece, TAU, joined, normals, rod, smooth, swept, unit

GRIP = np.array([0.034, -0.088, 0.004])                      # from the wrist to what the right hand holds, at 1.72 m; people.py's GRIP in a mirror
LINE = [(0, 0, -0.070), (0, 0.004, 0.10), (0, 0.002, 0.27), (0, -0.018, 0.330), (0, -0.065, 0.370), (0, -0.16, 0.394), (0, -0.285, 0.4085), (0, -0.310, 0.4110), (0, -0.328, 0.4215), (0, -0.340, 0.4380)]      # its end lies along the bowl's outside, as one piece with it
THICK = [0.0128, 0.0108, 0.0092, 0.0088, 0.0088, 0.0092, 0.0112, 0.0116, 0.0100, 0.0040]
SLANT = math.radians(14)
BOWL = np.array([0, -0.355, 0.478])
# the bowl from the middle of its foot out, over its rim and in again, in thousandths at 1.72 m; one row in three of its inside stands proud: the turner's tool
CUP = [(0, 0.0), (21, 0.0), (24.5, 1.5), (27, 5.5), (32.5, 8.3), (38, 11.8), (44, 16.6), (50, 22.5), (55, 28.6), (59, 35), (62, 41), (63.5, 46), (66.0, 49.2), (66.4, 51.2), (65.0, 52.6), (62.6, 52.2), (61.0, 49.5), (57.0, 38.0), (54.6, 33.4), (54.0, 32.2), (47.5, 24.0), (44.6, 21.2), (43.6, 20.6), (34, 14.0), (30.6, 12.3), (29.4, 12.0), (15, 8.0), (0, 7.2)]
# where his things lie on the sheet, in the mantle's place, for he has none: handle, bowl, wrist cord, belt and the belt's ends, each (across, down) and how large
WOOD, CUPS, STRING, STRAP, TAILS = ((0.05, 0.06), (0.60, 0.06)), ((0.05, 0.16), (0.60, 0.16)), ((0.05, 0.38), (0.30, 0.02)), ((0.05, 0.44), (0.80, 0.05)), ((0.05, 0.53), (0.30, 0.04))
WOOL_PATCH = (0.185, 0.625, 0.048, 0.060)                     # sewn on the tunic's front, low at his left: how far left, how far down from the shoulder, half its breadth and height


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


def ladle(hand, wrist, s, fist):
    """hand, wrist: the town's; fist: the hollow of his own hand (shape.held()), which the handle is moved sideways into, a centimetre or so."""
    P, at = curved(LINE, 46)
    P[:, 0] += 0.0016 * np.sin(at * 2.1)                      # cut from a branch: it is not quite straight
    handle = rod(P, np.interp(at, range(len(THICK)), THICK) * (1 + 0.03 * np.sin(at * 7.0)), *WOOD, 18)
    end = lathed([(0, -0.0060), (0.0075, -0.0052), (0.0120, -0.0018), (0.0136, 0.0020), (0.0128, 0.0060)], 18, WOOD[0], (0.05, 0.05))
    end.V, end.N = end.V[:, [0, 2, 1]] * [1, -1, 1] + P[0], end.N[:, [0, 2, 1]] * [1, -1, 1]      # the knob it is hung up by
    cup = lathed(np.array(CUP) / 1000, 44, *CUPS)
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
    strands = [rod(mid + (off * np.cos(turn + k)[:, None] + up * np.sin(turn + k)[:, None]) * 0.00085, 0.00105, STRING[0], STRING[1], 4, False) for k in (0, math.pi)]
    knot = mid[0] * 0.5 + mid[-1] * 0.5 + off[0] * np.sign(off[0] @ (mid[0] - wrist)) * 0.0012
    side = along[0]
    ends = [rod(np.array([knot, knot + side * g * 0.004 - way * 0.002, knot + side * g * 0.007 + [0, -0.004, 0], knot + side * g * 0.008 + [0, -0.013, 0]]), [0.0018, 0.0014, 0.0012, 0.0016], STRING[0], (0.03, 0.02), 6) for g in (-1, 1)]
    out = joined(strands + ends)
    out.kind[:] = TABBY
    return out


def strap(X, at):
    """A strip of leather round the tunic at height at, over the pleats and not into them; its knot at his left side, a little before the hip, and two ends that hang."""
    near = X[np.abs(X[:, 1] - at) < 0.012]
    mid = np.array([0.0, (near[:, 2].max() + near[:, 2].min()) / 2])
    deg = np.linspace(0, 360, 97)[:-1]
    a, r = np.degrees(np.arctan2(near[:, 0], near[:, 2] - mid[1])) % 360, np.hypot(near[:, 0], near[:, 2] - mid[1])
    out = np.array([np.percentile(r[np.abs((a - d + 180) % 360 - 180) < 6], 95) for d in deg])
    out = nd.gaussian_filter1d(np.maximum(out, nd.gaussian_filter1d(out, 3, mode='wrap')), 2.2, mode='wrap') + 0.0022

    def on(d, off=0.0, dy=0.0):
        far, t = np.interp(d % 360, deg, out, period=360) + off, np.radians(d)
        return np.array([math.sin(t) * far, at - 0.006 * math.cos(t) + 0.0025 * math.sin(3 * t + 1) + dy, mid[1] + math.cos(t) * far])
    P = np.array([on(d) for d in deg])
    O = np.stack([np.sin(np.radians(deg)), 0 * deg, np.cos(np.radians(deg))], 1)
    parts = [swept(P, O, 0.021 + 0.0012 * np.sin(np.radians(deg * 5)), 0.0028, *STRAP, True, bow=0.10)]
    B = 62.0
    o = np.array([math.sin(math.radians(B)), 0, math.cos(math.radians(B))])
    side, Y = np.array([o[2], 0, -o[0]]), np.array([0, 1.0, 0])
    c = on(B, 0.004)
    turn = np.linspace(-0.62 * math.pi, 0.62 * math.pi, 15)   # the knot: the strap passed over itself, drawn tight, thick in the middle
    loop = np.array([c + o * (0.0085 * math.cos(t) ** 2 + 0.001) + Y * 0.0135 * math.sin(t) + side * 0.003 * math.sin(2 * t) for t in turn])
    parts.append(swept(loop, unit(np.array([o * math.cos(t) + Y * math.sin(t) for t in turn])), 0.0165, 0.0030, TAILS[0], (0.08, 0.04)))
    for g, long, lean in ((-1, 0.115, 0.018), (1, 0.082, 0.026)):
        t = np.linspace(0, 1, 16)
        q = c + np.outer(0.0060 + 0.004 * np.sin(t * math.pi) - 0.003 * t, o) + np.outer(-0.004 - long * t ** 1.15, Y) + np.outer(g * (0.004 + lean * np.sqrt(t)), side)
        face = unit(o + np.outer(0.35 * g * np.sin(t * 2.6), side))
        parts.append(swept(q, face, np.interp(t, [0, 0.12, 0.9, 1], [0.012, 0.0165, 0.0150, 0.0070]), 0.0024, (TAILS[0][0] + (0.10 if g < 0 else 0.20), TAILS[0][1]), (0.09, 0.04)))
    out_ = joined(parts)
    out_.kind[:] = HIDE
    return out_


def pieces(b, J, share, X, Q, folder, size):
    with open(folder + '/fig.json') as f:
        fig = json.load(f)
    names, skin = [str(n) for n in b['names']], np.arange(len(b['V'])) < 13380
    rest = {n: np.array(h, float) for n, _, h in fig['bones']}
    wood = ladle(body.town_bones(fig)['hand.R'], rest['hand.R'], 1.20 / 1.72, held(J, 'R')[0])
    wood.W = np.tile(np.eye(len(names))[names.index('hand.R')], (len(wood.V), 1))
    way = unit(J['wrist.L'] - J['lowerarm02.L'])
    at = J['wrist.L'] - way * 0.014
    V = b['V'][:13380]
    flat = V - at - np.outer((V - at) @ way, way)
    r = np.linalg.norm(flat, axis=1)
    near = (np.abs((V - at) @ way) < 0.006) & (r < 0.05)
    x = unit(np.cross(way, [0.2, 0.9, 0.1]))
    ang = np.arctan2(flat[near] @ np.cross(way, x), flat[near] @ x) % TAU
    o = np.argsort(ang)
    string = cord(at, way, np.interp(np.linspace(0, TAU, 25), ang[o], r[near][o], period=TAU))
    W = b['W'].astype(float)
    string.W = lent(string.V, None, b['V'], W, skin & (share('forearm.L', 'hand.L') > 0.9), 8)
    belt = strap(X, fig['person']['clothes']['tunic']['at'])
    belt.W = lent(belt.V, None, b['V'], W, skin & (share('pelvis', 'spine', 'chest') > 0.95), 12)
    return {'ladle': wood, 'string': string, 'strap': belt}


def paint(s, col, high, x, y, k):
    def at(place, wide, past=0.012):
        r = (slice(int((place[1] - past) * k), int((place[1] + wide[1] + past) * k)), slice(int((place[0] - past) * k), int((place[0] + wide[0] + past) * k)))
        return r, (x[r] - place[0]) / wide[0], (y[r] - place[1]) / wide[1]
    # the ladle: olive wood, dark where it is wet and where hands have been
    r, u, v = at(*WOOD)
    line = grain(u.shape, (1.3, 55), seed=71)
    base = rgb('#7a5534') * (1 + 0.13 * line + 0.07 * grain(u.shape, (5, 120), seed=72))[..., None]
    hand = smooth(u, 0.30, 0.10)
    base = base * (1 - 0.26 * hand - 0.38 * smooth(u, 0.80, 0.93))[..., None]
    col[r], high[r] = base, 0.00018 * line
    r, u, v = at(*CUPS)                                       # round it the grain comes twice to its ends; down it, foot, outside, rim, inside
    ends = np.cos(2 * TAU * u)
    ring = np.sin(TAU * (v * 26 + 1.6 * ends + 0.35 * grain(u.shape, (30, 60), seed=73)))
    tool = np.sin(TAU * v * 58)
    base = rgb('#80593a') * (1 + 0.09 * ring - 0.10 * ends + 0.05 * grain(u.shape, 1.2, seed=74))[..., None]
    wet = np.maximum(smooth(v, 0.42, 0.36), smooth(v, 0.60, 0.68)) * smooth(grain(u.shape, (6, 30), seed=75), -2.6, -1.2)
    lip = np.exp(-((v - 0.50) / 0.035) ** 2)
    base = base * (1 - 0.42 * wet)[..., None] * (1 + 0.20 * lip)[..., None]
    col[r], high[r] = base, 0.00010 * ring + 0.00022 * tool * smooth(v, 0.55, 0.60)
    r, u, v = at(*STRING)
    t = 0.5 + 0.5 * np.cos(TAU * (u * 24 + v * 2))
    col[r], high[r] = rgb('#a8977a') * (0.72 + 0.30 * t + 0.07 * grain(u.shape, 1.0, seed=76))[..., None], 0.0003 * t
    for place, wide in (STRAP, TAILS):
        r, u, v = at(place, wide)
        d = np.minimum(v, 1 - v).clip(0, 1)
        base = rgb('#5e3521') * (1 + 0.08 * grain(u.shape, 1.0, seed=77) + 0.10 * grain(u.shape, (4, 26), seed=78))[..., None]
        rub = np.clip(smooth(d, 0.17, 0.04) * 0.6 + 0.35 * smooth(grain(u.shape, (2, 24), seed=79), 0.6, 1.8), 0, 0.7)[..., None]
        crack = smooth(grain(u.shape, (9, 0.9), seed=80), 1.5, 2.6)
        col[r] = (base * (1 - rub) + rgb('#93663f') * rub) * (1 - 0.35 * crack)[..., None]
        high[r] = -0.0004 * crack + 0.00015 * grain(u.shape, 1.1, seed=81)
    # the tunic: metres left and down from the middle of the shoulder, before and behind
    cut, room = json.loads(str(s['cut'])), float(s['room'])
    for front, (c, t) in zip((True, False), TUNIC_AT):
        r = (slice(int(t * k), int((t + cut['long'] / room) * k)), slice(int((c - cut['sleeve'] / room) * k), int((c + cut['sleeve'] / room) * k)))
        a, b = (x[r] - c) * (1 if front else -1) * room, (y[r] - t) * room
        cloud, fine = grain(a.shape, 60, seed=90 + front), grain(a.shape, 9, seed=92 + front)
        base, up = col[r], high[r]
        if front:
            px, py, hx, hy = WOOL_PATCH
            u, v = (a - px) + 0.105 * (b - py), (b - py) - 0.105 * (a - px)
            u, v = u + 0.0016 * np.sin(v * 90), v + 0.0014 * np.sin(u * 110 + 1)
            d = np.maximum(np.abs(u) - hx, np.abs(v) - hy)      # nought at its edge, less inside
            on = smooth(d, 0.0008, -0.0008)
            bar = nd.gaussian_filter1d(np.random.default_rng(95).standard_normal(a.shape[1]), 1.4)[None] / 0.45      # its own threads run the other way
            rag = rgb('#8f7d62') * (1 + 0.045 * bar + 0.03 * cloud + 0.03 * fine)[..., None]
            base = base * (1 - on[..., None]) + rag * on[..., None]
            up = up + 0.0011 * on
            along = np.where(np.abs(u) - hx > np.abs(v) - hy, v, u)
            step = along / 0.0115 + 0.12 * fine
            stitch = np.exp(-((d + 0.0052) / 0.0011) ** 2) * smooth(np.abs(step % 1 - 0.5), 0.20, 0.30)
            hole = np.exp(-((d + 0.0052) / 0.0014) ** 2) * smooth(np.abs(step % 1 - 0.5), 0.30, 0.12)
            pull = np.exp(-(d / 0.009) ** 2) * np.cos(TAU * step)      # the cloth is drawn together from stitch to stitch
            base = base * (1 - 0.75 * stitch[..., None]) + rgb('#4a3726') * 0.75 * stitch[..., None]
            base = base * (1 - 0.30 * hole - 0.22 * np.exp(-((d - 0.0010) / 0.0016) ** 2))[..., None]
            up = up + 0.0006 * stitch - 0.0005 * hole + 0.0004 * pull
        # wet: the right sleeve's end, and in front the breast he lies on the stone with, and splashes; darker and flatter, with a rim where it dries
        sleeve = (-a - (cut['sleeve'] - 0.060) + 0.010 * cloud + 0.005 * fine) / 0.030
        much = smooth(sleeve, 0.0, 0.7) * (b < cut['deep'] + 0.004)
        rim = np.exp(-((sleeve + 0.10) / 0.16) ** 2) * (b < cut['deep'])
        if front:
            lain = 1 - np.hypot((a + 0.02) / 0.115, (b - 0.215) / 0.085) + 0.13 * cloud + 0.06 * fine
            much, rim = np.maximum(much, 0.85 * smooth(lain, 0.0, 0.22)), np.maximum(rim, np.exp(-((lain + 0.02) / 0.05) ** 2))
            q = np.random.default_rng(97)
            for _ in range(46):
                sx, sy, big = q.normal(-0.06, 0.09), q.uniform(0.08, 0.62), q.uniform(0.0025, 0.0095)
                drop = 1 - np.hypot(a - sx, (b - sy) * 0.85) / big + 0.22 * fine + 0.12 * cloud
                much = np.maximum(much, q.uniform(0.18, 0.5) * smooth(drop, -0.1, 0.7))
        base = base * (1 - 0.46 * much)[..., None] * (1 - 0.10 * rim * (1 - much))[..., None]
        col[r], high[r] = base, up * (1 - 0.35 * much)
    return col, high
