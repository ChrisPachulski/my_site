"""What the smith at the anvil has: his fellow's apron, straps, belt, purse and bands (people/talk-b), in a redder hide with other scars; a hand hammer in his right hand; tongs with a hot iron in his left;
a patch on his tunic's right side. shape.py's first lines say how this is called."""

###############
# imports
###############
import importlib.util
import json
import math
import os
from types import SimpleNamespace

import numpy as np
from body import town_bones
from paint import grain, rgb
from shape import BRONZE, ROLL, TUNIC_AT, held
from wear import TAU, Piece, joined, normals, rod, smooth, unit

PEOPLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location('the_other_smiths_own', os.path.join(PEOPLE, 'talk-b', 'own.py'))
like = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(like)
gear, over = like.gear, like.over

###############
# places on the sheet, metres: where his fellow's staff lies; x, y, along, round
###############
HAFT = (1.270, 0.700, 0.560, 0.100)
HEAD = (1.850, 0.700, 0.300, 0.130)
REINS = (2.170, 0.700, 0.600, 0.056)
HOT = (2.170, 0.766, 0.300, 0.064)
PATCH = (-0.345, 0.760, 0.047, 0.088)  # on his tunic: metres from his middle (his right is below 0) and down from the shoulder; half its width and height
LONG = 0.409                           # metres of tongs before his fist, as forecourt.py has them
NEARER = np.array([-0.050, 0.0, -0.025])
THICK, FACE = 0.0125, 0.0565           # metres from the iron's middle to its top, and from the middle of the hammer's head to its face
TAN, BROWN, SEEDS = rgb('#86593a'), rgb('#452c1f'), 3000


###############
# his fellow's hide, with other marks
###############
class Others:
    """numpy, but for its dice, which fall otherwise than the other smith's."""

    random = SimpleNamespace(default_rng=lambda n: np.random.default_rng(n + SEEDS))

    def __getattr__(self, name: str) -> object:
        return getattr(np, name)


def otherwise() -> None:
    """Talk-b's own.py drawn with other dyes, other grain and other sparks."""
    plain = like.ground
    like.np, like.BROWN = Others(), BROWN
    like.grain = lambda *a, seed=0, **k: grain(*a, seed=seed + SEEDS, **k)
    like.ground = lambda shape, px, seed, used=0.0, tan=TAN: plain(shape, px, seed, used, tan)
    like.staff = tools


###############
# shapes
###############
def frame(J: dict, g: str) -> tuple:
    """The middle of his fist, the way a handle lies in it, toward the thumb, and the way his knuckles look."""
    c, a, wide = held(J, g)
    out = (J[f'finger3-1.{g}'] + J[f'finger4-1.{g}']) / 2 - J[f'wrist.{g}']
    out = unit(out - a * (out @ a))
    print('FIST', g, c.round(3), 'handle along', a.round(2), 'knuckles', out.round(2), 'room', np.round(wide, 4))
    return c, a, out


def lofted(c: np.ndarray, way: np.ndarray, x: np.ndarray, rows: list, place: tuple, sides: int = 28) -> Piece:
    """A forged block: cross sections along way, each (how far, half as wide, half as high, how round: 2 a round, 8 nearly square), closed at both ends."""
    y = np.cross(way, x)
    t = np.linspace(0, TAU, sides + 1)
    V, uv = [], []
    far = np.array([r[0] for r in rows])
    for at, w, h, square in [(rows[0][0], 0.0002, 0.0002, 2), *rows, (rows[-1][0], 0.0002, 0.0002, 2)]:
        r = (np.abs(np.cos(t)) ** square + np.abs(np.sin(t)) ** square) ** (-1 / square)
        V.append(c + way * at + np.outer(r * np.cos(t) * w, x) + np.outer(r * np.sin(t) * h, y))
        along = np.full(sides + 1, place[0] + place[2] * (0.06 + 0.88 * (at - far[0]) / (far[-1] - far[0])))
        uv.append(np.stack([along, place[1] + place[3] * t / TAU], 1))
    uv[0][:, 0], uv[-1][:, 0] = place[0], place[0] + place[2]
    ids = np.arange(len(V) * (sides + 1)).reshape(len(V), -1)
    a, b, d, e = ids[:-1, :-1].ravel(), ids[:-1, 1:].ravel(), ids[1:, 1:].ravel(), ids[1:, :-1].ravel()
    V, T = np.concatenate(V), np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f * (V[T].mean(1) - c - way * far.mean())).sum() < 0:
        T = T[:, ::-1]
    N = normals(V, T).reshape(len(ids), -1, 3)
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])
    N[0], N[-1] = -way, way
    return Piece(V, T, np.concatenate(uv), N.reshape(-1, 3))


def work(J: dict, fig: dict) -> tuple:
    """Where his tongs point: the middle of his left fist, the way, and how far it is to the end of the jaws. The iron lies on the anvil a little nearer him than the town's own smith has it, where his hammer comes down."""
    c, fist, _ = frame(J, 'L')
    H = np.array(next(b[2] for b in fig['bones'] if b[0] == 'hand.L'))
    tip = (town_bones(fig)['hand.L'] @ [*(H + [-0.034, -0.088, 0.004 + LONG + 0.050]), 1])[:3] + NEARER
    way = unit(tip - c)
    print('TONGS turned from the fist', turned(way, fist), 'degrees; the iron at', tip.round(3))
    return c, way, float((tip - c) @ way) - 0.050


def turned(a: np.ndarray, b: np.ndarray) -> float:
    """Degrees between two ways."""
    return round(math.degrees(math.acos(float(np.clip(a @ b, -1, 1)))), 1)


def blow(J: dict, fig: dict) -> tuple:
    """The hammer as it has to lie in his right fist for its face to come down flat on the iron at the end of the blow: the fist's middle, the way of the haft, the way the face looks, and how far off the head is."""
    c, fist, _ = frame(J, 'R')
    swing = town_bones(fig, 1.0)['hand.R'] @ np.linalg.inv(town_bones(fig)['hand.R'])
    at, along, long = work(J, fig)
    end = (swing @ [*c, 1])[:3]
    up = unit(np.array([0, 1.0, 0]) - along * along[1])
    best = None
    for s in np.linspace(0.026, 0.110, 43):                  # along the iron, from the jaws to its end
        mid = at + along * (long + s) + up * (THICK + FACE)
        way = unit(mid - end)
        back = swing[:3, :3].T @ way
        odd = turned(back, fist) + 400 * max(0.0, np.linalg.norm(mid - end) - 0.235) + 400 * max(0.0, 0.195 - np.linalg.norm(mid - end))
        if best is None or odd < best[0]:
            best = (odd, back, float(np.linalg.norm(mid - end)), s)
    _, a, reach, s = best
    out = swing[:3, :3].T @ -up
    print('HAMMER turned from the fist', turned(a, fist), 'degrees, its head', round(reach, 3), 'off; it strikes', round(s, 3), 'before the jaws, the haft', round(90 - turned(a, out), 1), 'degrees out of square')
    return c, a, unit(out - a * (out @ a)), reach


def hammer(J: dict, fig: dict) -> Piece:
    """A kilo and a half at the end of an ash haft that swells in the hand and stands a little through the eye, with an iron wedge in it."""
    c, a, out, reach = blow(J, fig)
    side = np.cross(a, out)
    t = np.linspace(-0.105, reach + 0.027, 30)
    r = np.interp(t, [-0.105, -0.102, -0.094, -0.070, 0.0, 0.105, reach - 0.022, reach + 0.020, reach + 0.026, reach + 0.027], [0.0060, 0.0118, 0.0150, 0.0156, 0.0140, 0.0112, 0.0118, 0.0118, 0.0112, 0.0095])
    haft = rod(c + np.outer(t, a) + np.outer(0.0012 * np.sin(t * 17), side), r, HAFT[:2], HAFT[2:], 16)
    # oval in the hand, the long way toward the blow
    off = haft.V - c - np.outer((haft.V - c) @ a, a)
    haft.V = haft.V + np.outer(off @ out, out) * 0.14 - np.outer(off @ side, side) * 0.10
    mid = c + a * reach
    # from the face, a little round, past the waist and the cheeks to the peen
    rows = [(-0.0565, 0.0100, 0.0100, 2), (-0.0553, 0.0150, 0.0150, 2), (-0.0530, 0.0180, 0.0180, 2), (-0.0490, 0.0194, 0.0194, 2), (-0.0400, 0.0194, 0.0194, 2.2), (-0.0330, 0.0172, 0.0172, 2.6), (-0.0250, 0.0172, 0.0176, 4), (-0.0180, 0.0192, 0.0192, 6),
            (0.0, 0.0200, 0.0196, 6), (0.0140, 0.0190, 0.0190, 6), (0.0220, 0.0160, 0.0184, 5), (0.0360, 0.0100, 0.0180, 4.5), (0.0480, 0.0056, 0.0176, 4), (0.0520, 0.0036, 0.0168, 3.4), (0.0535, 0.0014, 0.0150, 3)]
    head = lofted(mid, -out, side, rows, HEAD)
    wedge = lofted(mid + a * 0.0240, a, out, [(0.0, 0.0086, 0.0014, 5), (0.0040, 0.0086, 0.0014, 5), (0.0046, 0.0078, 0.0010, 4)], HEAD, 12)
    haft.kind[:], head.kind[:], wedge.kind[:] = ROLL, BRONZE, BRONZE
    return joined([haft, head, wedge])


def tongs(J: dict, fig: dict) -> tuple:
    """Two reins riveted across each other, a ring pushed up over them so that they hold by themselves, and the iron in their jaws, lying on the anvil where the town's own smith has it."""
    c, way, long = work(J, fig)
    # the reins lie one above the other in his fist and across each other at the rivet
    up = unit(np.array([0, 1.0, 0]) - way * way[1])
    x = np.cross(up, way)
    rivet, parts = long - 0.088, []
    for g in (-1, 1):
        s = np.array([-0.135, -0.131, -0.10, 0.0, 0.07, rivet - 0.050, rivet, rivet + 0.030, rivet + 0.055, long])
        d = g * np.array([0.0125, 0.0125, 0.0120, 0.0092, 0.0086, 0.0075, 0.0, -0.0125, -0.0170, -0.0155])
        flat = g * np.interp(s, [0, rivet - 0.05, rivet, rivet + 0.05], [0, 0.0015, 0.0036, 0.0])
        q = np.linspace(s[0], s[-1], 44)
        P = c + np.outer(q, way) + np.outer(np.interp(q, s, d), x) + np.outer(np.interp(q, s, flat), up)
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        r = np.interp(q, [-0.135, -0.131, -0.05, 0.10, rivet - 0.03, rivet, rivet + 0.03, long], [0.0040, 0.0054, 0.0053, 0.0056, 0.0066, 0.0088, 0.0074, 0.0060])
        bar = rod(P, r, REINS[:2], REINS[2:], 10)
        parts.append(bar)
    parts.append(rod(c + way * rivet + np.outer([-0.0125, -0.0115, -0.0100, 0.0100, 0.0115, 0.0125], up), [0.0030, 0.0062, 0.0070, 0.0070, 0.0062, 0.0030], REINS[:2], (0.04, 0.05), 12))
    th, at = np.linspace(0, TAU, 27), 0.105
    wide = float(np.interp(at, [0.07, rivet - 0.05], [0.0086, 0.0075])) + 0.0084
    parts.append(rod(c + way * at + np.outer(np.cos(th) * wide, x) + np.outer(np.sin(th) * 0.0092, up) + np.outer(0.004 * np.sin(th), way), 0.0026, REINS[:2], (0.20, 0.05), 8, False))
    iron = joined(parts)
    half = [(-0.034, 0.0092, 0.0104, 7), (-0.031, 0.0108, 0.0120, 8), (0.060, 0.0110, 0.0122, 8), (0.100, 0.0118, 0.0112, 8), (0.124, 0.0124, 0.0096, 7), (0.130, 0.0108, 0.0078, 5)]
    hot = lofted(c + way * long, way, x, half, HOT, 32)
    iron.kind[:], hot.kind[:] = BRONZE, ROLL
    return iron, hot


def pieces(b: dict, J: dict, share: object, X: np.ndarray, Q: np.ndarray, folder: str, size: float) -> dict:
    """The gear of a smith, his hammer where the other has his staff, and the tongs."""
    with open(folder + '/fig.json') as f:
        fig = json.load(f)
    gear.staff = lambda _size, joints: hammer(joints, fig)
    out = gear.pieces(b, J, share, X, Q, dict(np.load(folder + '/apron.npz')), size)
    out['hammer'] = out.pop('staff')
    row = np.eye(len(b['names']))[[str(n) for n in b['names']].index('hand.L')]
    for name, p in zip(('tongs', 'iron'), tongs(J, fig)):
        p.W = np.tile(row, (len(p.V), 1))
        out[name] = p
        print('GEAR', name, len(p.V), 'corners', len(p.T), 'triangles')
    return out


###############
# his skin
###############
def skin(P: np.ndarray, N: np.ndarray, W: np.ndarray, names: list, J: dict, on: np.ndarray) -> tuple:
    """Soot on his hands as on the other's; cheeks and brow reddened by the fire; a smear where he wiped his forehead; small old burns on both forearms."""
    up, tint, laid, much, dull = like.skin(P, N, W, names, J, on)
    cloud, fine = grain(on.shape, 18, seed=SEEDS + 1)[on], grain(on.shape, 3, seed=SEEDS + 2)[on]
    eye, head = J['eye.L'], W[:, names.index('head')]
    face = head * smooth(P[:, 2], eye[2] - 0.05, eye[2] - 0.02)
    x, y = P[:, 0], P[:, 1] - eye[1]
    warm = face * (np.exp(-(((np.abs(x) - 0.040) / 0.022) ** 2 + ((y + 0.034) / 0.018) ** 2)) + 0.45 * np.exp(-((x / 0.05) ** 2 + ((y - 0.048) / 0.018) ** 2)))
    tint = tint * (1 - warm[:, None] * [0.01, 0.10, 0.09] * (0.85 + 0.15 * smooth(cloud, -1, 1))[:, None])
    smear = face * np.exp(-(((x + 0.026 + 0.35 * (y - 0.050)) / 0.024) ** 2 + ((y - 0.050 - 0.20 * x) / 0.0065) ** 2)) * smooth(fine + 0.6 * cloud, -1.2, 1.2)
    much = np.maximum(much, 0.30 * smear)
    q = np.random.default_rng(SEEDS + 3)
    for g in 'LR':
        E, H = J['lowerarm01.' + g], J['wrist.' + g]
        arm = P[W[:, names.index('forearm.' + g)] > 0.8]
        t = ((arm - E) @ (H - E)) / ((H - E) @ (H - E))
        arm = arm[(t > 0.25) & (t < 0.72)]
        for c in arm[q.integers(0, len(arm), 9)]:
            d = np.linalg.norm(P - c, axis=1) / q.uniform(0.0016, 0.0042) + 0.12 * fine
            spot = smooth(d, 1.1, 0.7) * W[:, names.index('forearm.' + g)]
            tint = tint * (1 + spot[:, None] * [0.10, 0.03, 0.02] - (smooth(d, 1.7, 1.1) * (d > 1.0))[:, None] * [0.05, 0.13, 0.13])
    return up, tint, laid, much.clip(0, 0.6), dull


###############
# the sheet
###############
def spot_of(place: tuple, k: float, past: float = 0.004) -> tuple:
    """Rows and columns of a place on the sheet, how far along it (0 to 1) and how far round (radians)."""
    x0, y0, long, round_ = place
    r = (slice(int((y0 - past) * k), math.ceil((y0 + round_ + past) * k)), slice(int((x0 - past) * k), math.ceil((x0 + long + past) * k)))
    y, x = np.mgrid[r]
    return r, ((x + 0.5) / k - x0) / long, ((y + 0.5) / k - y0) / round_ * TAU


def tools(col: np.ndarray, high: np.ndarray, k: float) -> tuple:
    """The ash of the haft, black where he holds it; iron with its scale on, bright where it strikes and is struck; the bar from yellow heat to black."""
    r, t, turn = spot_of(HAFT, k)
    line, long, cloud = grain(t.shape, (0.8, 30), seed=SEEDS + 11), grain(t.shape, (2.4, 80), seed=SEEDS + 12), grain(t.shape, 9, seed=SEEDS + 13)
    c = rgb('#96754d') * (1 + 0.09 * line + 0.08 * long + 0.05 * cloud)[..., None]
    fist = smooth(t + 0.02 * cloud, 0.03, 0.10) * smooth(t + 0.02 * cloud, 0.66, 0.50)
    c = over(c, 0.62 * fist, rgb('#40291a') * (1 + 0.07 * line)[..., None])
    c = over(c, 0.40 * smooth(t, 0.78, 0.86), rgb('#3a2c22'))
    col[r], high[r] = c, 0.00016 * line * (1 - 0.7 * fist)
    r, t, turn = spot_of(HEAD, k)
    scale, pit, rough = grain(t.shape, 7, seed=SEEDS + 21), grain(t.shape, 1.6, seed=SEEDS + 22), grain(t.shape, (0.9, 7), seed=SEEDS + 23)
    c = rgb('#4b4541') * (1 + 0.10 * scale + 0.07 * pit)[..., None]
    c = over(c, 0.34 * smooth(scale + 0.5 * pit, 0.5, 1.8), rgb('#5a4133'))
    worn = np.maximum(smooth(t, 0.86, 0.92), smooth(t, 0.16, 0.10))
    c = over(c, 0.85 * worn, rgb('#a39c93') * (1 + 0.07 * rough + 0.05 * pit)[..., None])
    c = over(c, 0.35 * smooth(np.abs(np.cos(2 * turn)), 0.16, 0.02) * smooth(rough, -0.8, 1.2), rgb('#857c73'))
    col[r], high[r] = c, 0.00016 * pit * (1 - 0.5 * worn)
    r, t, turn = spot_of(REINS, k)
    scale, pit = grain(t.shape, (5, 14), seed=SEEDS + 31), grain(t.shape, 1.3, seed=SEEDS + 32)
    c = rgb('#48423e') * (1 + 0.11 * scale + 0.06 * pit)[..., None]
    c = over(c, 0.50 * smooth(t, 0.02, 0.08) * smooth(t, 0.46, 0.34), rgb('#6d645c'))
    c = over(c, 0.45 * smooth(t, 0.90, 1.0), rgb('#2c2724'))
    col[r], high[r] = c, 0.00014 * pit
    r, t, turn = spot_of(HOT, k)
    scale, pit = grain(t.shape, 6, seed=SEEDS + 41), grain(t.shape, 1.4, seed=SEEDS + 42)
    warm = (t + 0.04 * scale).clip(0, 1)
    stops = [0.0, 0.10, 0.24, 0.45, 0.72, 1.0]
    dyes = np.array([rgb(q) for q in ('#3a2c27', '#7a2a18', '#d8431a', '#ff7a2c', '#ffa94a', '#ffc873')])
    c = np.stack([np.interp(warm, stops, dyes[:, q]) for q in range(3)], -1)
    flake = smooth(scale + 0.8 * pit, 1.5, 2.3) * smooth(t, 1.0, 0.7)
    col[r], high[r] = over(c, 0.55 * flake, rgb('#6b2a1a')), 0.00018 * flake
    return col, high


def patched(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """A piece of brown cloth sewn on at his right side, where he leans on the block."""
    room, (cx, top), (px, py, hx, hy) = float(s['room']), TUNIC_AT[0], PATCH
    r = (slice(int((top + (py - hy - 0.02) / room) * k), int((top + (py + hy + 0.02) / room) * k)), slice(int((cx + (px - hx - 0.02) / room) * k), int((cx + (px + hx + 0.02) / room) * k)))
    a, b = (x[r] - cx) * room - px, (y[r] - top) * room - py
    slow, fine = grain(a.shape, 20, seed=SEEDS + 51), grain(a.shape, (1.1, 5), (5, 1.1), seed=SEEDS + 52)
    u, v = a - 0.04 * b + 0.0016 * np.sin(b * 70), b + 0.04 * a + 0.0015 * np.sin(a * 90)
    d = np.maximum(np.abs(u) - hx, np.abs(v) - hy)
    on, there = smooth(d, 0.0008, -0.0008), (col[r].sum(-1) > 0.01)
    c = over(col[r], on * there, rgb('#5d4433') * (1 + 0.07 * slow + 0.07 * fine)[..., None])
    step = np.where(np.abs(u) - hx > np.abs(v) - hy, v, u) / 0.0105 + 0.14 * slow
    row = np.exp(-(((d + 0.0050) / 0.0010) ** 2))
    stitch = row * smooth(np.abs(step % 1 - 0.5), 0.20, 0.30)
    col[r] = over(c * (1 - 0.25 * np.exp(-(((d - 0.0012) / 0.0016) ** 2)) * there)[..., None], 0.80 * stitch * there, rgb('#b3a386'))
    high[r] += (0.0011 * on + 0.0006 * stitch) * there


def paint(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> tuple:
    """The patch first, for the sparks fell on it too; then all that is leather, and the tools in the staff's place."""
    patched(s, col, high, x, y, k)
    return like.paint(s, col, high, x, y, k)


otherwise()
