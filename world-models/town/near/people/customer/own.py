# What the woman at the baker's loaves has of her own. Her clothes lie and go as the young woman's with the basket do, who stands the same way (people/chat-b/own.py), but her tunic is of linen that was never dyed, her head cloth of madder gone to rose, her girdle olive;
# her own are the straw basket and what is in it (straw.py), and her skin.
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'chat-b')]
spec = importlib.util.spec_from_file_location('own_of_her_like', os.path.join(os.path.dirname(HERE), 'chat-b', 'own.py'))
like = importlib.util.module_from_spec(spec)
spec.loader.exec_module(like)
import hair as hairs                                         # noqa: E402
import skin as skin_                                         # noqa: E402
import plaits                                                # noqa: E402
import straw                                                 # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from wear import TAU, smooth, unit                           # noqa: E402

carried = like.carried
carried.basket = straw.basket
pieces = like.pieces
# her dyes in the place of the other's: head cloth, where the sun has bleached it, its stitches, its worn edge, girdle, its tufts, rods
DYES = {'#74413a': '#a58176', '#936056': '#b18f85', '#b09a80': '#cbb9a2', '#a07468': '#b99a8f', '#a3946f': '#5e6241', '#ab9c77': '#6f724c', '#9a7146': '#a98548'}
like.rgb = lambda h: rgb(DYES.get(h, h))


def coiled(shape, a, b, row, twist, seed):
    """Straw in coils, bound with split palm: colour, relief, how open. row: how high a coil is; twist: from one stitch to the next, metres."""
    line, v = np.floor(b / row), (b / row) % 1
    bulge = np.sqrt(np.clip(1 - ((v - 0.5) / 0.5) ** 2, 0, 1))
    u = (a / twist + 0.55 * v + 0.37 * line) % 1              # the stitches lean, each row's between those under it
    bind = smooth(np.abs(u - 0.5), 0.34, 0.24)
    q = np.random.default_rng(seed)
    tone = q.normal(0, 0.07, (64, 97))[line.astype(int).clip(0, 63), np.floor(a / twist + 0.55 * v + 0.37 * line).astype(int) % 97]
    c = rgb('#a5834a') * (1 + 0.10 * grain(shape, (1.0, 24), seed=seed + 1))[..., None]
    c = c * (1 - bind[..., None]) + rgb('#b99a63') * (1 + tone + 0.05 * grain(shape, 1.2, seed=seed + 2))[..., None] * bind[..., None]
    return c * (0.38 + 0.62 * smooth(bulge, 0.10, 0.85))[..., None], 0.0017 * bulge + 0.0005 * bind, 0.35 + 0.65 * smooth(bulge, 0.0, 0.7)


def paint(s, col, high, x, y, k):
    col, high, blue = like.paint(s, col, high, x, y, k)
    for at, row, seed in ((carried.WALL, carried.WALL[3] / straw.ROWS, 700), (carried.RIM, carried.RIM[3], 704), (carried.HOOP, carried.HOOP[3], 708)):
        r, a, b = like.patch(x, y, k, at)
        col[r], high[r], blue[r] = coiled(a.shape, a, b, row, 0.0105, seed)
        if at is carried.WALL:                                # two coils of darker palm, and the dirt of its foot
            n = np.floor(b / row)
            dark = ((n == 3) | (n == 5)).astype(float) * smooth(np.abs((a / 0.042 + 0.5 * n) % 1 - 0.5), 0.36, 0.30)
            col[r] = col[r] * (1 - 0.45 * dark[..., None] * [0.9, 1.0, 1.0]) * (1 - 0.22 * smooth(b / at[3], 0.80, 1.0))[..., None]
    r, a, b = like.patch(x, y, k, straw.LINING)
    fold = grain(a.shape, 16, seed=720)
    col[r] = rgb('#aba08a') * (1 + 0.05 * fold + 0.05 * grain(a.shape, (1.2, 30), seed=721) + 0.05 * grain(a.shape, (30, 1.2), seed=722))[..., None]
    crumbs = smooth(grain(a.shape, 1.3, seed=723), 2.2, 2.7)[..., None]
    col[r] = col[r] * (1 - 0.7 * crumbs) + rgb('#8a6238') * 0.7 * crumbs
    high[r], blue[r] = 0.0004 * fold + 0.0008 * crumbs[..., 0], 1.0
    r, a, b = like.patch(x, y, k, straw.ONIONS)
    t, along = b / straw.ONIONS[3], a / straw.ONIONS[2]
    vein = 0.5 + 0.5 * np.cos(TAU * (along * 22 + 0.25 * grain(a.shape, (30, 6), seed=730)))
    c = rgb('#9c6a35') * (1 + 0.14 * grain(a.shape, 9, seed=731) + 0.05 * grain(a.shape, 1.5, seed=732))[..., None] * (0.84 + 0.20 * vein)[..., None]
    peeled = smooth(grain(a.shape, (16, 10), seed=733), 0.9, 1.3)[..., None]      # where the dry skin has come off
    c = c * (1 - 0.75 * peeled) + rgb('#b98a63') * 0.75 * peeled
    neck = smooth(t, 0.34, 0.16)[..., None]
    c = c * (1 - 0.7 * neck) + rgb('#a48a5e') * (0.7 + 0.5 * vein)[..., None] * 0.7 * neck
    root = smooth(t, 0.90, 0.98)[..., None]
    col[r] = c * (1 - 0.6 * root) + rgb('#5f4b34') * 0.6 * root
    high[r], blue[r] = 0.0003 * vein + 0.0004 * peeled[..., 0], 1.0
    for cx, cy, far in (carried.baked.TOP, carried.baked.FOOT):      # the baker's own, baked to gold as those on his board
        r, a, b = like.patch(x, y, k, (cx - far, cy - far, 2 * far, 2 * far), 0)
        on = (np.hypot(a - far, b - far) < far)[..., None]
        col[r] = np.where(on, col[r] * [2.6, 2.2, 1.5] / (1 + 2.6 * col[r]), col[r])
    return col, high, blue


def skin(R, N, W, names, J, here):
    """Dark and warm, and lit by the sky alone, for she stands with her back to the sun under a cloth: brow, cheekbones, nose and lower lip shine. Her years are pressed in and not painted on: lines beside her eyes and mouth, across brow and neck.
    A few small moles high on the cheeks; her knuckles are darker."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    rest = np.load(sys.argv[sys.argv.index('--') + 3])['rest']      # paint.py's BODY.npz
    m = skin_.landmarks(rest)
    m = skin_.landmarks(rest / (float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2))
    eye, nose, mouth, chin, ear = (m[q] for q in ('eye', 'nose', 'mouth', 'chin', 'ear'))
    y, z, x = R[:, 1], R[:, 2], np.abs(R[:, 0])
    head = share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((z - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    noise = lambda *q, seed: grain(here.shape, *q, seed=seed)[here]      # noqa: E731
    cloud, fine = noise(30, seed=741), noise(2.2, seed=742)
    out = np.max([0.9 * ball((0.016, eye[1] + 0.042, eye[2] + 0.02), 0.030, 0.018, 0.05), ball((0.046, eye[1] - 0.020, eye[2] - 0.002), 0.017, 0.012, 0.03), ball((0.0, nose[1] + 0.016, nose[2] - 0.006), 0.007, 0.024, 0.03), 0.8 * ball((0.0, chin[1] + 0.018, mouth[2]), 0.016, 0.012, 0.03)], axis=0)
    lies_in = np.maximum(0.7 * ball((0.022, eye[1] + 0.008, eye[2]), 0.016, 0.006, 0.03), 0.5 * ball((0.048, mouth[1] + 0.006, mouth[2] - 0.03), 0.014, 0.020, 0.04))
    tint = np.tile([0.88, 1.00, 1.02], (n, 1)) * (1 + 0.03 * cloud + 0.02 * fine)[:, None]
    tint *= (1 + 0.18 * head + 0.32 * out - 0.08 * lies_in)[:, None] * (1 + out[:, None] * [0.03, 0.02, -0.03])
    lip = np.exp(-((x / 0.018) ** 2 + ((y - mouth[1] + 0.0065) / 0.0040) ** 2) ** 2) * smooth(z, eye[2] + 0.010, eye[2] + 0.020) * head
    gloss = 0.05 * head + 0.19 * out + 0.20 * lip
    # her years
    crease = np.zeros(n)
    wob = 0.0020 * np.sin(R[:, 0] * 95 + 1.1) + 0.0012 * np.sin(R[:, 0] * 190 + 0.4)
    for i, (h, deep) in enumerate(((0.0330, 0.45), (0.0425, 0.70), (0.0515, 0.45))):
        d = y - (eye[1] + h - 1.5 * x ** 2 + wob * (1 if i % 2 else -0.7))
        crease = np.maximum(crease, deep * (0.6 * np.exp(-(d / 0.0011) ** 2) + 0.4 * np.exp(-(d / 0.0030) ** 2)) * smooth(x, 0.044 - 0.004 * i, 0.018) * smooth(z, eye[2] - 0.03, eye[2] - 0.005))
    a, b = x - eye[0] - 0.017, y - eye[1] + 0.002
    far, turn = np.hypot(a, b), np.arctan2(b, np.maximum(a, 1e-5))
    crow = np.maximum(0, np.cos(turn * 8.0 + 0.5 + 26 * far + 0.5 * np.sin(far * 420))) ** 7 * smooth(far, 0.004, 0.009) * smooth(far, 0.022, 0.009) * (a > 0) * smooth(z, ear[2] + 0.02, ear[2] + 0.05)
    under = np.exp(-((y - eye[1] + 0.0125 - 7.0 * (x - eye[0] + 0.002) ** 2) / 0.0014) ** 2) * smooth(np.abs(x - eye[0]), 0.016, 0.007) * smooth(z, eye[2] - 0.02, eye[2])
    crease = np.max([crease, 0.9 * crow, 0.6 * under, 1.1 * skin_.smiled(R[:, 0], y, z, m, cloud)], axis=0) * smooth(head, 0.4, 0.8)
    for i, h in enumerate((0.040, 0.068)):
        d = y - (chin[1] - h + 0.30 * (z - eye[2]) + 0.0016 * np.sin(R[:, 0] * 60 + i * 2))
        crease = np.maximum(crease, 0.6 * (0.5 * np.exp(-(d / 0.0013) ** 2) + 0.5 * np.exp(-(d / 0.0040) ** 2)) * share('neck') * smooth(z, ear[2] - 0.03, ear[2] + 0.01))
    _, off = plaits.rows(R[:, 0], y, z, m)                    # dark under each plait, her own skin in a narrow line between two
    hairy = smooth(hairs.scalp(R[:, 0], y, z, m), 0.3, 0.9) * smooth(head, 0.4, 0.8)
    between = smooth(np.abs(off), 0.0050, 0.0058) * hairy
    roots = hairy * (1 - 0.75 * between)
    q = np.random.default_rng(740)
    spots = np.zeros(n)
    for _ in range(11):
        side, at = q.choice([-1, 1]), np.array([q.uniform(0.030, 0.058), eye[1] + q.uniform(-0.034, 0.006)])
        d = np.hypot(R[:, 0] - side * at[0], y - at[1]) + 9 * (head < 0.5) + 9 * (z < eye[2] - 0.06)
        spots = np.maximum(spots, q.uniform(0.35, 0.8) * np.exp(-(d / q.uniform(0.0005, 0.0010)) ** 2))
    knuckles = np.zeros(n)
    for f in [f for f in J if f.startswith(('finger2', 'finger3', 'finger4', 'finger5')) and f[7:9] in ('-1', '-2')]:
        knuckles = np.maximum(knuckles, 0.6 * np.exp(-(np.linalg.norm(R - J[f], axis=1) / 0.010) ** 2))
    tint *= (1 - spots[:, None] * [0.55, 0.60, 0.60]) * (1 - 0.16 * knuckles[:, None])
    print('MOLES', int((spots > 0.3).sum()), 'LINES', int((crease > 0.3).sum()), 'of', n, 'spots of the sheet')
    return 0.0004 * spots - 0.00050 * crease, tint, rgb('#85483f') * (1 - hairy[:, None]) + (rgb('#15100d') * (1 - between[:, None]) + rgb('#4a3226') * between[:, None]) * hairy[:, None], np.maximum(0.34 * lip, 0.92 * hairy), 0.12 * roots - gloss * (1 - hairy) * (0.85 + 0.15 * smooth(fine, -1, 1))


def dull(who):
    """Black that gives little of the light back: its lightest hairs are hardly lighter than the rest."""
    c = np.array(DYED(who)[1])
    return [np.round(v, 4).tolist() for v in (c * 0.35, c, c * 1.35 + 0.006)]


def curled(R, F, M, m, who):
    """Brows and lashes as hairs.guides() lays them, her plaits (plaits.py), and what has sprung out of it before her ears and along her temples: fine curls 4 to 7 mm across."""
    done = LAID(R, F, M, m, who)
    lies = np.isin(done['sort'].astype(int) & 7, (2, 6))      # what was combed to a parting gives way to her plaits
    done = {i: g[~lies] for i, g in done.items()}
    q = np.random.default_rng(750)
    P, D = hairs.scattered(R, F, m, q)
    x, y, z = P.T
    d = hairs.scalp(x, y, z, m)
    where = np.exp(-((d - 0.35) / 0.25) ** 2) * (d > 0.02) * (np.abs(x) > 0.030) * (z > m['ear'][2] + 0.012) * (y > m['ear'][1] + 0.004)
    c = hairs.even(P, where, 45, q)
    p, n, k = P[c], D[c], len(c)
    u = unit(np.stack([0 * p[:, 0], np.full(k, -0.6), np.full(k, 0.8)], 1) + 0.5 * q.standard_normal((k, 3)))
    u = unit(u - n * (u * n).sum(1, keepdims=True))
    v = np.cross(n, u) * q.choice([-1, 1], (k, 1))
    r = q.uniform(0.0020, 0.0035, (k, 1))
    spot = lambda t: p + n * (0.0006 + 0.45 * r * t / 3) + r * (1 - 0.10 * t) * (u * np.sin(t) + v * (1 - np.cos(t)))      # noqa: E731
    o, turn = np.ones((k, 1)), M[:3, :3] / np.linalg.norm(M[:3, 0])
    made = plaits.plaited(P, D, m, q)
    one = np.ones((len(made['root']), 1))
    parts = [{**{i: np.c_[made[i], one] @ M[:3].T for i in ('root', 'mid', 'tip')}, 'side': made['across'] @ turn.T, 'up': made['up'] @ turn.T, 'wide': made['wide'], 'sort': made['sort']}]
    print('PLAITS', len(one), 'crossings')
    for a, b in ((0.0, 1.5), (1.5, 3.0), (3.0, 4.4)):
        s, e = spot(a), spot(b)
        w = {'root': s, 'mid': 2 * spot((a + b) / 2) - (s + e) / 2, 'tip': e}
        w = {i: np.c_[g, o] @ M[:3].T for i, g in w.items()}
        parts.append({**w, 'side': unit(np.cross(n, e - s)) @ turn.T, 'up': n @ turn.T, 'wide': np.full(k, 0.0030), 'sort': np.full(k, 6)})
    print('CURLS', k)
    return {i: np.concatenate([g] + [w[i] for w in parts]).astype(g.dtype) for i, g in done.items()}


LAID, DYED = getattr(hairs.guides, 'laid', hairs.guides), getattr(hairs.dyes, 'laid', hairs.dyes)      # skin.py asks for both when it has read this file
curled.laid, dull.laid = LAID, DYED
hairs.guides, hairs.dyes = curled, dull
