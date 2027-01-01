# What the bargeman on the bench has of his own: a belt with a bronze ring, a band on his right wrist, and the letter he waves about: rolled, tied with a red thread, its seal broken. Leather is made and painted as the smith's
# is (people/talk-b); what a face needs here is beside his neighbour (people/hearer/face.py).
import importlib.util
import json
import math
import os
import sys

import numpy as np

PEOPLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PEOPLE + '/talk-b')
sys.path.append(PEOPLE + '/hearer')
import face                                                  # noqa: E402
import gear                                                  # noqa: E402
import hair as hair_                                         # noqa: E402
import wear                                                  # noqa: E402
from gear import BAND, BELT, THONG                           # noqa: E402
from shape import BRONZE, ROLL, TUNIC_AT, held, lent         # noqa: E402
from wear import TAU, Piece, joined, rod, smooth, unit       # noqa: E402

spec = importlib.util.spec_from_file_location('smith', PEOPLE + '/talk-b/own.py')
smith = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smith)
rgb, grain = smith.rgb, smith.grain

SHEET, THREAD, SEAL, RING = (0.10, 0.10, 0.40, 0.34), (0.60, 0.10, 0.30, 0.03), (0.60, 0.20, 0.06, 0.06), (0.75, 0.20, 0.10, 0.04)      # on the cloths' sheet: where each begins, how wide and tall
LONG, THICK = 0.170, 0.0135                                  # the letter, and half its thickness
EDGE = 0.026                                                 # the pale border of his tunic


def letter(J):
    """One sheet of papyrus rolled up with no rod in it: two turns and a half, looser at one end, its last edge standing off."""
    c, a, _ = held(J, 'L')
    c = c - a * 0.040
    x = unit(np.cross(a, [0.2, 0.1, 1.0]))
    y = np.cross(a, x)
    n, zs = 78, np.array([-1, -0.96, -0.6, -0.2, 0.2, 0.6, 0.96, 1.0])
    turn = np.linspace(0, TAU * 2.55, n)
    V, uv = [], []
    for z in zs:
        r = THICK * (0.58 + 0.42 * turn / turn[-1]) + 0.0012 * smooth(turn, TAU * 2.45, TAU * 2.55) + 0.0010 * smooth(abs(z), 0.5, 1.0) * turn / turn[-1]
        r = r * (1 + 0.035 * np.sin(2 * turn + 2 * z))
        V.append(c + np.outer(LONG / 2 * z + 0.0030 * turn / TAU * np.sign(z) * (abs(z) > 0.9), a) + np.outer(np.cos(turn) * r, x) + np.outer(np.sin(turn) * r, y))
        uv.append(np.stack([SHEET[0] + SHEET[2] * (z * 0.5 + 0.5) * np.ones(n), SHEET[1] + SHEET[3] * turn / turn[-1]], 1))
    I = np.arange(len(zs) * n).reshape(len(zs), n)           # noqa: E741
    p, q, r_, s = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    V, T = np.concatenate(V), np.concatenate([np.stack([p, q, r_], 1), np.stack([p, r_, s], 1)])
    N = wear.normals(V, T)
    out = V - c - np.outer((V - c) @ a, a)
    if (N * out).sum() < 0:
        T, N = T[:, ::-1], -N
    return Piece(V, T, np.concatenate(uv), N), c, a, x, y


def tied(c, a, x, y):
    """The thread, twice round its free end and hanging, and what is left of the seal on it."""
    at = c - a * LONG * 0.34
    t = np.linspace(0, TAU * 2, 41)
    r = THICK + 0.0032
    P = at + np.outer(np.cos(t) * r, x) + np.outer(np.sin(t) * r, y) + np.outer(0.0035 * t / t[-1], a)
    end = P[-1]
    drop = np.array([end + x * 0.002 * k + np.array([0, -1.0, 0]) * 0.011 * k + a * 0.002 * math.sin(k * 1.4) for k in range(1, 5)])
    line = rod(np.concatenate([P, drop]), 0.0009, THREAD[:2], (THREAD[2], THREAD[3]), 6)
    m, n = 7, 16                                             # a lump of clay, pressed flat and broken across
    u, v = np.meshgrid(np.linspace(0, math.pi, m), np.linspace(0, TAU, n), indexing='ij')
    out = unit(x + y)
    side = np.cross(out, a)
    wide = 0.0078 * (1 + 0.14 * np.sin(3 * v + 1)) * np.where(np.cos(v) > 0.35, 0.72, 1.0)
    V = (at + out * (r + 0.0012) + (np.sin(u) * np.cos(v) * wide)[..., None] * a + (np.sin(u) * np.sin(v) * wide)[..., None] * side + (np.cos(u) * 0.0026)[..., None] * out).reshape(-1, 3)
    I = np.arange(m * n).reshape(m, n)                       # noqa: E741
    p, q, r_, s = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([p, r_, q], 1), np.stack([p, s, r_], 1)])
    N = wear.normals(V, T)
    if (N * (V - V.mean(0))).sum() < 0:
        T, N = T[:, ::-1], -N
    uv = np.stack([SEAL[0] + SEAL[2] * (0.5 + 0.46 * np.sin(u) * np.cos(v)), SEAL[1] + SEAL[3] * (0.5 + 0.46 * np.sin(u) * np.sin(v))], -1).reshape(-1, 2)
    return [line, Piece(V, T, uv, N)]


def ring(on):
    """The bronze ring his belt goes through, in front and a little to his left."""
    d = 14.0
    c, out = on(d, 0.0068), unit((on(d, 0.05) - on(d, 0.0)) * [1, 0, 1])
    side, t = np.cross([0, 1.0, 0], out), np.linspace(0, TAU, 29)
    p = rod(np.stack([c + side * math.cos(q) * 0.0235 + np.array([0, 1.0, 0]) * math.sin(q) * 0.0245 + out * 0.0016 * math.cos(q) for q in t]), 0.0029, RING[:2], RING[2:], 8, False)
    p.kind[:] = BRONZE
    return p


def pieces(b, J, share, X, Q, folder, size):
    V, W, names = b['V'], b['W'].astype(float), [str(n) for n in b['names']]
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    skin = np.arange(len(V)) < 13380
    tie = float(json.loads(str(np.load(folder + '/tunic.npz')['cut']))['at'])
    out = {}
    out['belt'], on = gear.belt(X[np.abs(X[:, 0]) < 0.235 * size], tie)
    out['ring'] = ring(on)
    for n in ('belt', 'ring'):
        out[n].W = lent(out[n].V, None, V, W, skin & (share('pelvis', 'spine', 'chest') > 0.9), 12)
    arms = wear.tree((V[:13380], b['F'][(share('forearm.R', 'hand.R')[b['F']] > 0.3).all(1)]))
    out['band'] = gear.band(arms, J, 'R', 0)
    out['band'].W = np.tile(row('forearm.R'), (len(out['band'].V), 1))
    roll, *frame = letter(J)
    out['letter'] = joined([roll, *tied(*frame)])
    out['letter'].W = np.tile(row('hand.L'), (len(out['letter'].V), 1))
    out['letter'].kind[:] = ROLL
    for n, p in out.items():
        print('HIS', n, p.V.min(0).round(3), p.V.max(0).round(3), len(p.T))
    return out


def skin(R, N, W, names, J, here):
    """Forty years of sun off the water: darker on brow, nose and the top of his cheeks, pale in the lines beside his eyes, broken veins; the roots of his hair; scars of rope across both palms and the backs of his hands."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    m, ends = face.measured()
    how = json.loads(str(np.load(sys.argv[sys.argv.index('--') + 4])['person']))['hair']
    eye, nose, x, head = m['eye'], m['nose'], np.abs(R[:, 0]), share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((R[:, 1] - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    fine, cloud, veins = [grain(here.shape, s, seed=450 + i)[here] for i, s in enumerate((1.6, 14, 5))]
    grows = hair_.scalp(*R.T, m, how.get('line', 0.0)) * head
    brow = hair_.browed(*R.T, m, how['brows'], how.get('tilt', 0.0)) * head
    hand, shin = share('hand.L', 'hand.R'), share('shin.L', 'shin.R', 'foot.L', 'foot.R')
    much = np.stack([0.60 * smooth(grows + 0.10 * fine, 0.25, 0.85), 0.45 * brow, 0.24 * hand * smooth(cloud + 0.5 * fine, 0.1, 1.8) + 0.22 * shin * smooth(cloud, 0.0, 1.8), 0.85 * face.corners(R, ends) * head, 0.88 * face.speaking(R, ends) * head], 1).clip(0, 0.88)
    laid = np.stack([rgb(c) for c in ('#4a4038', '#3a2c22', '#6a5138', '#7c4c3c', '#2a130f')])[much.argmax(1)]
    burnt = np.maximum.reduce([ball((0.0, eye[1] + 0.045, eye[2] + 0.02), 0.050, 0.022, 0.05), ball((0.0, nose[1] + 0.012, nose[2]), 0.015, 0.024, 0.035), ball((0.038, eye[1] - 0.026, eye[2] - 0.01), 0.022, 0.014, 0.04)])
    thread = smooth(np.abs(veins), 0.10, 0.02) * ball((0.036, eye[1] - 0.032, eye[2] - 0.01), 0.018, 0.014, 0.04)
    tint = np.array([0.95, 1.05, 1.06]) ** (head[:, None] * 0.8) * (1 - 0.08 * (burnt * (0.8 + 0.2 * cloud.clip(-1, 1)))[:, None] * [0.55, 1.0, 1.1]) * (1 - 0.10 * thread[:, None] * [0.2, 1.0, 1.0])
    tint = tint * (1 + 0.45 * (face.lids(R, m) * head)[:, None] * [0.05, 0.16, 0.18])
    return 0.00002 * fine * brow, tint, laid, much.max(1), 0.10 * hand


def border(s, col, x, y, hue='#c4b898', river=0.26):
    """The pale woven edge of his tunic, as the town's figure has it: at the neck, the sleeves and the hem. And the river in the hem."""
    cut, room = json.loads(str(s['cut'])), float(s['room'])
    for c, t in TUNIC_AT:
        a, b = np.abs(x - c) * room, (y - t) * room
        on = (b > -0.004) & (b < cut['long'] + 0.004) & (a < cut['sleeve'] + 0.004)
        d = np.minimum(np.where(b < cut['deep'], cut['sleeve'] - a, 9), cut['long'] - b)
        d = np.minimum(d, np.where(a < cut['slit'] + 0.004, b, 9))
        wet = river * smooth(cut['long'] - b + 0.018 * np.sin(x * 23) + 0.011 * np.sin(x * 61 + 1), 0.115, 0.100) * smooth(d, 0.0, 0.05)
        pale = on * smooth(d, EDGE + 0.0008, EDGE - 0.0008)
        weave = 0.95 + 0.07 * np.sin(y * 2600) * np.sin(x * 2600)
        col = col * (1 - (wet * on)[..., None] * [1.0, 0.95, 0.85])
        col = col * (1 - 0.9 * pale[..., None]) + rgb(hue) * weave[..., None] * 0.9 * pale[..., None]
    return col


def paint(s, col, high, x, y, k):
    col = border(s, col, x, y)
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = smith.ground(col[room].shape[:2], k * 1.6, 400, 0.15)
    col[room], high[room] = c, up
    smith.strip(col, high, k, BELT, (1.52, 0.060), (1.12, 0.040), 410, 0.42)
    smith.strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 420, 0.45, press=False)
    r, a, t = smith.strip(col, high, k, BAND, (0.44, 0.092), (0.200, 0.055), 430, 0.36)
    at = lambda q, past=0.006: (slice(max(0, int((q[1] - past) * k)), int((q[1] + q[3] + past) * k)), slice(max(0, int((q[0] - past) * k)), int((q[0] + q[2] + past) * k)))      # noqa: E731
    r = at(SHEET)
    shape = col[r].shape[:2]
    across, down, cloud, fine = grain(shape, (0.8, 40), seed=440), grain(shape, (40, 0.8), seed=441), grain(shape, 30, seed=442), grain(shape, 1.5, seed=443)
    edge = smooth(np.minimum(x[r] - SHEET[0], SHEET[0] + SHEET[2] - x[r]), 0.012, 0.0)
    c = rgb('#b49b6c') * (1 + 0.07 * across + 0.06 * down + 0.06 * cloud + 0.02 * fine)[..., None]
    grip = np.exp(-((x[r] - SHEET[0] - SHEET[2] * 0.38) / 0.10) ** 2) * smooth(cloud, -1.0, 1.0)
    col[r], high[r] = c * (1 - 0.28 * edge[..., None] * [0.8, 1, 1.2]) * (1 - 0.20 * grip[..., None] * [0.8, 1, 1.1]), 0.00010 * (across + down)
    r = at(THREAD)
    col[r], high[r] = rgb('#7a2a24') * (0.85 + 0.20 * np.sin(x[r] * 1800 + y[r] * 900))[..., None], 0
    r = at(SEAL)
    col[r], high[r] = rgb('#5f4032') * (1 + 0.08 * grain(col[r].shape[:2], 3, seed=444))[..., None], 0.0005 * grain(col[r].shape[:2], 5, seed=445)
    r = at(RING)
    col[r], high[r] = rgb('#8f6b38') * (1 + 0.10 * grain(col[r].shape[:2], 1.5, seed=446))[..., None], 0
    return col, high
