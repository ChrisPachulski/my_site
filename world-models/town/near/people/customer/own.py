# What the woman at the baker's loaves has of her own. Her clothes lie and go as the young woman's with the basket do, who stands the same way (people/chat-b/own.py), but they are of linen that was never dyed, with an olive girdle;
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
import skin as skin_                                         # noqa: E402
import straw                                                 # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from wear import TAU, smooth                                 # noqa: E402

carried = like.carried
carried.basket = straw.basket
pieces = like.pieces
# her dyes in the place of the other's: head cloth, where the sun has bleached it, its stitches, its worn edge, girdle, its tufts, rods
DYES = {'#74413a': '#a89d87', '#936056': '#c2b8a2', '#b09a80': '#857a63', '#a07468': '#c9c0ac', '#a3946f': '#5e6241', '#ab9c77': '#6f724c', '#9a7146': '#a98548'}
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
    return col, high, blue


def skin(R, N, W, names, J, here):
    """Dark, and older than it looks at first: a shade under the eyes and beside the mouth, a few small dark moles high on the cheeks, the knuckles darker and the palms much paler than the backs of her hands."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    rest = np.load(sys.argv[sys.argv.index('--') + 3])['rest']      # paint.py's BODY.npz
    m = skin_.landmarks(rest)
    m = skin_.landmarks(rest / (float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2))
    eye, x = m['eye'], np.abs(R[:, 0])
    head = share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((R[:, 1] - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    shade = 0.5 * ball((0.028, eye[1] - 0.014, eye[2]), 0.017, 0.007, 0.03) + 0.35 * ball((0.030, m['nose'][1] - 0.030, eye[2]), 0.012, 0.016, 0.04)
    warm = ball((0.042, eye[1] - 0.030, eye[2] - 0.01), 0.018, 0.015, 0.04)
    q = np.random.default_rng(740)
    spots = np.zeros(n)
    for _ in range(11):
        side, at = q.choice([-1, 1]), np.array([q.uniform(0.030, 0.058), eye[1] + q.uniform(-0.034, 0.006)])
        d = np.hypot(R[:, 0] - side * at[0], R[:, 1] - at[1]) + 9 * (head < 0.5) + 9 * (R[:, 2] < eye[2] - 0.06)
        spots = np.maximum(spots, q.uniform(0.35, 0.8) * np.exp(-(d / q.uniform(0.0005, 0.0010)) ** 2))
    knuckles = np.zeros(n)
    for f in [f for f in J if f.startswith(('finger2', 'finger3', 'finger4', 'finger5')) and f[7:9] in ('-1', '-2')]:
        knuckles = np.maximum(knuckles, 0.6 * np.exp(-(np.linalg.norm(R - J[f], axis=1) / 0.010) ** 2))
    tint = (1 - 0.20 * shade[:, None]) * (1 - spots[:, None] * [0.55, 0.60, 0.60]) * (1 - 0.16 * knuckles[:, None]) * (1 + warm[:, None] * [0.06, 0.0, -0.02])
    print('MOLES', int((spots > 0.3).sum()), 'corners')
    return 0.0004 * spots, tint, np.zeros((n, 3)), np.zeros(n), np.zeros(n)
