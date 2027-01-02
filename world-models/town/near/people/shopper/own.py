# What the tall man before the shops has of his own. Belt, purse and the ring they hang by are made as the porter's (people/knot-b/own.py), who stands the same way; he has a purse at each hip and a plaited thong round
# the wrist in the place of a bangle. His own are the linen, the patch of rust-brown wool low on his left side, the cleaner wear of somebody who carries nothing, and his skin.
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('own_of_his_like', os.path.join(os.path.dirname(HERE), 'knot-b', 'own.py'))
like = importlib.util.module_from_spec(spec)
spec.loader.exec_module(like)
import hair as hairs                                         # noqa: E402
import skin as skin_                                         # noqa: E402
import wear                                                  # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402
from shape import HIDE                                       # noqa: E402
from wear import TAU, Piece, smooth                          # noqa: E402

# the patch, its soil; the band along hem and sleeves
DYES = {'#80745d': '#8a4f36', '#4f3f2e': '#5a3a28', '#8f7355': '#aca189'}
like.rgb = lambda h: rgb(DYES.get(h, h))
like.worn = lambda *_: None                                  # no sacks have lain on his shoulder
like.PATCH.update(a=0.105, b=0.965, wide=0.135, tall=0.215)
BAGS = (40.0, -47.0)                                         # degrees round from his front: a purse at each hip


def pressed(b, share, X, Q):
    """The hand on his hip lies on his blouse and presses it in, down to him if it must, as the greengrocer's does (people/seller-a/own.py); and what had still sunk into hand or forearm is brought off it."""
    V, links = b['V'][:13380], wear.edges(Q)
    N, was = wear.normals(b['V'], wear.tris(b['F']))[:13380], X.copy()
    part = lambda *q: share(*q)[:13380]                       # noqa: E731
    hand, him = V[part('hand.L') > 0.5], V[part('pelvis', 'spine', 'chest') > 0.9]
    mid = np.array([0.0, X[np.abs(X[:, 1] - hand[:, 1].mean()) < 0.06][:, 2].mean()])
    flat = lambda K: np.stack([np.arctan2(K[:, 0] - mid[0], K[:, 2] - mid[1]) * 0.17, K[:, 1]], 1)      # noqa: E731
    out = lambda K: np.hypot(K[:, 0] - mid[0], K[:, 2] - mid[1])      # noqa: E731
    bare, r = out(him)[cKDTree(flat(him)).query(flat(X), k=3)[1]].max(1), out(hand)
    at, round_ = flat(X), cKDTree(flat(hand))
    may, by = np.full(len(X), 9.0), round_.query(at)[0]
    for i in np.flatnonzero(by < 0.065):                      # as far out as the nearest of the hand lets it, and out to its own hang again over two fingers' breadth
        near = round_.query_ball_point(at[i], 0.070)
        may[i] = (r[near] + 1.6 * np.maximum(np.linalg.norm(flat(hand[near]) - at[i], axis=1) - 0.014, 0)).min() - 0.0075
    may, far = np.maximum(may, bare - 0.0010 + 0.0060 * smooth(by, 0.006, 0.020)), out(X)
    low = (X[:, 1] > hand[:, 1].min() - 0.02) & (by < 0.065)
    much = low * smooth(by, 0.065, 0.030)                                  # less and less toward its edge, or the cloth is torn along it
    soft = (X[:, 1] > hand[:, 1].min() - 0.02) * smooth(by, 0.110, 0.045)  # the folds above it, which had lain over the hand, hang smooth too
    for _ in range(45):                                                    # the crumpled cloth smooths itself under it; what lay outermost stays so
        now = out(X)
        to = now + much * (np.where(now > may, may - 0.0030 * np.exp(-np.maximum(now - may, 0) / 0.010), now) - now)
        X[:, [0, 2]] = mid + (X[:, [0, 2]] - mid) * (to / now)[:, None]
        X += (wear.eased(X, links, 2) - X) * soft[:, None]
    now = out(X)
    X[:, [0, 2]] = mid + (X[:, [0, 2]] - mid) * ((now + much * (np.minimum(now, may) - now)) / now)[:, None]
    print('PRESSED IN', int((far - out(X) > 0.001).sum()), 'corners, at most', (far - out(X)).max().round(4))
    arm = np.flatnonzero(part('forearm.L') > 0.7)
    tree = cKDTree(V[arm])
    for _ in range(6):
        d, i = tree.query(X)
        need = np.where(d < 0.025, np.maximum(0.0040 - ((X - V[arm][i]) * N[arm][i]).sum(1), 0), 0)
        need *= cKDTree(X[need > 0.0040]).query(X)[0] < 0.020 if (need > 0.0040).any() else 0
        X += wear.eased(N[arm][i] * need[:, None], links, 1)
    print('MOVED', int((np.linalg.norm(X - was, axis=1) > 0.001).sum()), 'corners, at most', np.linalg.norm(X - was, axis=1).max().round(4))


def pieces(b, J, share, X, Q, folder, size):
    pressed(b, share, X, Q)                                   # shape.py goes on with these corners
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
    """Thirty summers out of doors: brow, nose, cheekbones and the backs of his forearms browner, his nape too, and a shade of beard where the beard thins out on the neck. His scalp is as dark as his hair, or it shows red between the curls."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    eye, head, x = J['eye.L'], share('head'), np.abs(R[:, 0])
    ball = lambda c, r, d=0.04: np.exp(-(((x - c[0]) / r[0]) ** 2 + ((R[:, 1] - eye[1] - c[1]) / r[1]) ** 2 + ((R[:, 2] - eye[2] - c[2]) / d) ** 2)) * head      # noqa: E731
    mid = grain(here.shape, 7, seed=801)[here]
    burnt = np.clip(0.25 * ball((0.0, -0.030, 0.03), (0.014, 0.020)) + 0.5 * ball((0.046, -0.020, 0.0), (0.022, 0.014)) + 0.4 * ball((0.0, 0.045, 0.02), (0.045, 0.020), 0.05) + 0.45 * smooth(share('forearm.L', 'forearm.R'), 0.3, 0.9), 0, 1)
    tint = 1 - (burnt * (0.8 + 0.2 * smooth(mid, -1, 1)))[:, None] * [0.07, 0.15, 0.17]
    rest = np.load(sys.argv[sys.argv.index('--') + 3])['rest']      # paint.py's BODY.npz
    m = skin_.landmarks(rest)
    m = skin_.landmarks(rest / (float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2))
    under = np.maximum(0.80 * smooth(hairs.scalp(*R.T, m, 0.001), 0.25, 1.0), 0.45 * hairs.shaded(*R.T, m)) * smooth(head, 0.3, 0.7) * (0.92 + 0.08 * smooth(mid, -1, 1))
    return np.zeros(n), tint, np.tile(rgb('#1d1510'), (n, 1)), under, 0.03 * burnt + 0.10 * under
