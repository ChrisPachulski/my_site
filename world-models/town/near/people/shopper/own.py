# What the tall man before the shops has of his own. Belt, purse and the ring they hang by are made as the porter's (people/knot-b/own.py), who stands the same way; he has a purse at each hip and a plaited thong round
# the wrist in the place of a bangle. His own are the linen, the patch of rust-brown wool low on his left side, the cleaner wear of somebody who carries nothing, and his skin.
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('own_of_his_like', os.path.join(os.path.dirname(HERE), 'knot-b', 'own.py'))
like = importlib.util.module_from_spec(spec)
spec.loader.exec_module(like)
from paint import grain, rgb                                 # noqa: E402
from shape import HIDE                                       # noqa: E402
from wear import TAU, Piece, smooth                          # noqa: E402

# the patch, its soil; the band along hem and sleeves
DYES = {'#80745d': '#74432f', '#4f3f2e': '#4a3022', '#8f7355': '#c9c0ab'}
like.rgb = lambda h: rgb(DYES.get(h, h))
like.worn = lambda *_: None                                  # no sacks have lain on his shoulder
like.PATCH.update(a=0.105, b=0.965, wide=0.135, tall=0.215)
BAGS = (40.0, -47.0)                                         # degrees round from his front: a purse at each hip


def pieces(b, J, share, X, Q, folder, size):
    like.BAG = BAGS[0]
    out = like.pieces(b, J, share, X, Q, folder, size)
    like.BAG = BAGS[1]
    out['pouch'] = like.pieces(b, J, share, X, Q, folder, size)['purse']
    cuff = out.pop('bangle')                                  # of leather, a little fatter, on the sheet where the purse's thong lies
    (x0, y0), (wide, tall) = like.METAL
    (x1, y1), (w, h) = like.THONG
    u = (cuff.uv - [x0, y0 + 0.07]) / [wide, tall]
    V = cuff.V + cuff.N * 0.0006
    thong = Piece(V, cuff.T, np.array([x1, y1]) + u * [w, h], cuff.N, cuff.W)
    thong.kind[:] = HIDE
    out['cuff'] = thong
    return out


def paint(s, col, high, x, y, k):
    col, high = like.paint(s, col, high, x, y, k)
    r, a, b = like.place(like.THONG, x, y, k, 0.004)
    strand = 0.5 + 0.5 * np.cos(TAU * (a / 0.0075 + b / like.THONG[1][1] * 2))
    col[r] = col[r] * (0.72 + 0.40 * np.sqrt(strand))[..., None]
    high[r] += 0.0005 * np.sqrt(strand)
    return col, high


def skin(R, N, W, names, J, here):
    """Thirty summers out of doors: brow, nose, cheekbones and the backs of his forearms browner, his nape too, and a shade of beard where the beard thins out on the neck."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    eye, head, x = J['eye.L'], share('head'), np.abs(R[:, 0])
    ball = lambda c, r, d=0.04: np.exp(-(((x - c[0]) / r[0]) ** 2 + ((R[:, 1] - eye[1] - c[1]) / r[1]) ** 2 + ((R[:, 2] - eye[2] - c[2]) / d) ** 2)) * head      # noqa: E731
    mid = grain(here.shape, 7, seed=801)[here]
    burnt = np.clip(0.55 * ball((0.0, -0.030, 0.03), (0.014, 0.020)) + 0.5 * ball((0.046, -0.020, 0.0), (0.022, 0.014)) + 0.4 * ball((0.0, 0.045, 0.02), (0.045, 0.020), 0.05) + 0.45 * smooth(share('forearm.L', 'forearm.R'), 0.3, 0.9), 0, 1)
    tint = 1 - (burnt * (0.8 + 0.2 * smooth(mid, -1, 1)))[:, None] * [0.07, 0.15, 0.17]
    return np.zeros(n), tint, np.zeros((n, 3)), np.zeros(n), 0.03 * burnt
