# A head cloth: a length of wool laid over the hair, held by a pin or two over the brow, let go, and left to fall on the shoulders, as the old man's mantle was.
#   python3.11 veil.py -- FIGURE.json BODY.npz OUT.npz      not in Blender: numba cannot compile in there on every machine
#   person.json: "plain": {"veil": its colour, "wide": 0.90, "long": 0.64, "back": 0.03}      metres on a grown one; back: how far behind the hair's line it begins
import json
import math
import os
import sys
from unittest.mock import MagicMock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
for blenders in ('bpy', 'mathutils', 'mathutils.bvhtree'):   # wear.py and skin.py ask for them; nothing that is used of theirs here does
    sys.modules.setdefault(blenders, MagicMock())
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402
import hair as hairs                                         # noqa: E402
import skin                                                  # noqa: E402
import wear                                                  # noqa: E402
from wear import unit                                        # noqa: E402


def fallen(b, share, J, size, how, m0, less):
    """A length of wool laid over the head, let go, and left to fall over hair, shoulders and tunic: (corners, squares, each corner's place on the cloth)."""
    V, F = b['V'][:13380].copy(), wear.tris(b['F'])
    x, y, z = (b['rest'][:13380] / less).T
    V += wear.normals(V, F) * (0.0095 * less * hairs.scalp(x, y, z, m0) + 0.002)[:, None]      # over the hair, not over the skull
    N = wear.normals(V, F)
    V += N * (0.024 * size * (1 - share('head', 'neck')[:13380]).clip(0, 1))[:, None]      # and over what is worn on the shoulders
    body_, T = V, F
    A = b['JM'][list(b['jnames']).index('head')][:3]
    turn = A[:, :3] / np.linalg.norm(A[:, 0])
    at = lambda p: A[:, :3] @ (np.asarray(p, float) * less) + A[:, 3]      # noqa: E731
    ahead = unit(turn[:, 2] * [1, 0, 1])
    side = np.array([ahead[2], 0, -ahead[0]])
    h, wide, long = 0.0085 * size, how.get('wide', 0.90) * size, how.get('long', 0.64) * size
    nu, nv = 2 * round(wide / h / 2), round(long / h)
    u, v = (np.arange(nu + 1) - nu / 2) * h, np.arange(nv + 1) * h
    # it begins as hands hold it: over the crown in a round, its sides held out over the shoulders, its back held out behind
    rr, down = 0.118 * size, math.radians(32)
    a = np.abs(u) / rr
    bow = math.pi / 2 - down
    over = np.maximum(np.abs(u) - rr * bow, 0)
    X = np.sign(u) * (rr * np.sin(np.minimum(a, bow)) + over * math.cos(down))
    Y = rr * (np.cos(np.minimum(a, bow)) - 1) - over * math.sin(down)
    r2, flat = 0.105 * size, 0.085 * size                     # and from front to back
    b_ = np.clip((v - flat) / r2, 0, math.radians(58))
    on = np.maximum(v - flat - r2 * math.radians(58), 0)
    Z = -np.minimum(v, flat) - r2 * np.sin(b_) - on * math.cos(math.radians(58))
    D = r2 * (np.cos(b_) - 1) - on * math.sin(math.radians(58))
    top = at(m0['crown'])
    brow = at([0, m0['eye'][1] + 0.060, m0['eye'][2] - 0.012])
    start = np.array([top[0], top[1] + 0.020 * size, 0]) + ahead * ((brow - top) @ ahead - how.get('back', 0.030) * size) + [0, 0, top[2]]
    G = start + X[:, None, None] * side + Y[:, None, None] * np.array([0, 1.0, 0]) + Z[None, :, None] * ahead + D[None, :, None] * np.array([0, 1.0, 0])
    ids = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    U_, V_ = np.meshgrid(u, v, indexing='ij')
    rest = np.stack([U_.ravel(), -V_.ravel(), 0 * U_.ravel()], 1)
    pair = lambda p, q: np.stack([p.ravel(), q.ravel()], 1)      # noqa: E731
    links = np.concatenate([pair(ids[:-1], ids[1:]), pair(ids[:, :-1], ids[:, 1:])])
    across = np.concatenate([pair(ids[:-1, :-1], ids[1:, 1:]), pair(ids[1:, :-1], ids[:-1, 1:])])
    runs = np.concatenate([np.stack([p.ravel(), q.ravel(), r.ravel()], 1) for p, q, r in ((ids[:-2], ids[1:-1], ids[2:]), (ids[:, :-2], ids[:, 1:-1], ids[:, 2:]))])
    Q = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], -1).reshape(-1, 4)
    s = cloth.Sheet(G.reshape(-1, 3), rest, links, runs, across, h, weight=0.26, bend=1.6e-5, skew=1.0e-2)
    held = ids[np.abs(u) < 0.055 * size][:, :3].ravel()       # a pin or two in the hair over the brow
    to = s.X[held] - [0, 0.012 * size, 0]
    still = lambda f: (body_, T)                              # noqa: E731
    for firm, many, damp in ((0.25, 60, 0.997), (0.12, 110, 0.9992), (0.05, 60, 0.996)):
        s.run(many, still, lambda f, k=firm: (held, to, np.full(len(held), k)), lift=0.0040, mu=0.55, say=40, steps=30, damp=damp)
    P = wear.eased(s.X, wear.edges(Q), 5)
    n = wear.normals(P, wear.tris(Q))
    if (n * (P - J['head'])).sum() < 0:
        Q = Q[:, ::-1]
    print('VEIL', len(Q), 'squares, down to', P[:, 1].min().round(3), 'of', round(J['head'][1], 3))
    return P, Q, np.stack([U_.ravel(), V_.ravel()], 1)


def main(figure, body_, out):
    how = json.load(open(figure))['person'].get('plain', {})
    b = dict(np.load(body_))
    names, W = [str(n) for n in b['names']], b['W'].astype(float)
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    m0 = skin.landmarks(b['rest'])
    less = float(m0['eye'][0] / 0.030 + (m0['crown'][1] - m0['eye'][1]) / 0.114) / 2      # how much smaller than a grown one's this head is, as in skin.py
    P, Q, on = fallen(b, lambda *q: W[:, [names.index(i) for i in q]].sum(1), J, J['head'][1] / 1.60, how, {k: np.asarray(v) / less for k, v in m0.items()}, less)
    np.savez_compressed(out, P=P, Q=Q, on=on)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
