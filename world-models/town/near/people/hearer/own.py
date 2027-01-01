# What the young shepherd on the bench has of his own: a narrow belt, a small purse of hide behind his right hip, and the stick his hands lie on. The belt, the purse and the way leather and wood are
# painted are the smith's (people/talk-b).
import importlib.util
import math
import os
import sys

import numpy as np

SMITH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'talk-b')
sys.path.append(SMITH)
import gear                                                  # noqa: E402
import wear                                                  # noqa: E402
from gear import BELT, PURSE, STAFF, THONG                   # noqa: E402
from shape import ROLL, lent                                 # noqa: E402
from wear import TAU, rod, unit                              # noqa: E402

spec = importlib.util.spec_from_file_location('smith', os.path.join(SMITH, 'own.py'))
smith = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smith)

KNOB, AT, FOOT = 0.0255, (0.015, 1.196, 0.588), 0.337        # the knob's half thickness and its middle, under his right palm; the ground, in his frame: he sits, and it is that much over nought


def stick():
    """A cut branch with the knot it grew from left on as its head."""
    low, high = np.array([0.024, FOOT + 0.003, 0.606]), np.array(AT)
    t = np.concatenate([[0, 0.002, 0.006, 0.012], np.linspace(0.03, 0.93, 34)])
    long = np.linalg.norm(high - low)
    way = (high - low) / long
    x = unit(np.cross(way, [0, 0, 1.0]))
    y = np.cross(way, x)
    a = np.linspace(-1.14, math.pi / 2, 15)                   # from where the shaft goes into the knob to its crown
    s = np.concatenate([t, 1 + np.sin(a) * KNOB * 0.94 / long])
    r = np.concatenate([np.interp(t, [0, 0.002, 0.006, 0.5, 0.93], [0.0070, 0.0090, 0.0100, 0.0108, 0.0112]), np.maximum(np.cos(a) * KNOB, 0.0006)])
    bow = np.sin(math.pi * np.clip(s, 0, 1))
    c = low + (high - low) * s[:, None] + x * (0.0050 * bow + 0.0016 * np.sin(8 * s) * bow)[:, None] + y * (0.0026 * np.sin(5 * s) * bow)[:, None]
    p = rod(c, r, STAFF, (1.52, 0.130), 14)
    many = len(c) * 15
    mid, turn, up = np.repeat(c, 15, 0), np.tile(np.linspace(0, TAU, 15), len(c)), np.repeat(s, 15)
    swell = 1 + 0.030 * np.sin(2 * turn + 3 * up) + 0.05 * np.sin(3 * turn + 1) * (up > 0.95)
    for h, g in ((0.17, 1.0), (0.36, 3.6), (0.555, 5.2), (0.83, 2.3)):      # where smith.staff() paints the knots of its twigs
        swell += 0.30 * np.exp(-(((up - h) / 0.016) ** 2)) * np.exp(-(((turn - g + math.pi) % TAU - math.pi) / 0.75) ** 2)
    p.V[:many] = mid + (p.V[:many] - mid) * swell[:, None]
    n = wear.normals(p.V[:many], p.T[(p.T < many).all(1)])
    n = n * np.sign((n * p.N[:many]).sum(1))[:, None]
    n[0::15] = n[14::15] = unit(n[0::15] + n[14::15])
    p.N[:many] = n
    p.kind[:] = ROLL
    return p


def pieces(b, J, share, X, Q, folder, size):
    V, W, names = b['V'], b['W'].astype(float), [str(n) for n in b['names']]
    hips = np.eye(len(names))[names.index('pelvis')]
    skin = np.arange(len(V)) < 13380
    tie = float(__import__('json').loads(str(np.load(folder + '/tunic.npz')['cut']))['at'])
    out = {}
    out['belt'], on = gear.belt(X[np.abs(X[:, 0]) < 0.235 * size], tie)
    cloth = wear.tree((X, Q))
    out['purse'] = gear.purse(lambda d, off, dy=0.0: on(-d, off, dy), cloth)
    out['stick'] = stick()
    out['belt'].W = lent(out['belt'].V, None, V, W, skin & (share('pelvis', 'spine', 'chest') > 0.9), 12)
    for n in ('purse', 'stick'):
        out[n].W = np.tile(hips, (len(out[n].V), 1))
    for n, p in out.items():
        print('HIS', n, p.V.min(0).round(3), p.V.max(0).round(3), len(p.T))
    return out


def paint(s, col, high, x, y, k):
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = smith.ground(col[room].shape[:2], k * 1.6, 300, 0.15)
    col[room], high[room] = c, up
    smith.strip(col, high, k, BELT, (1.52, 0.060), (1.00, 0.040), 310, 0.34)
    smith.strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 320, 0.45, press=False)
    r = (slice(int(PURSE[1] * k), int((PURSE[1] + 0.31) * k)), slice(int((PURSE[0] - 0.004) * k), int((PURSE[0] + 0.364) * k)))
    c, up, _ = smith.ground(col[r].shape[:2], k * 1.7, 330, 0.06, smith.rgb('#8a6645'))
    col[r], high[r] = c, up * 1.7
    return smith.staff(col, high, k)
