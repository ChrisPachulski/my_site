# What the young shepherd on the bench has of his own: a narrow belt, a small purse of hide behind his right hip, and the stick his hands lie on. The belt, the purse and the way leather and wood are
# painted are the smith's (people/talk-b).
import importlib.util
import json
import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

SMITH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'talk-b')
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
sys.path.append(SMITH)
import gear                                                  # noqa: E402
import face                                                  # noqa: E402
import hair as hair_                                         # noqa: E402
import wear                                                  # noqa: E402
from gear import BELT, PURSE, STAFF, THONG                   # noqa: E402
from shape import ROLL, lent                                 # noqa: E402
from wear import TAU, rod, smooth, unit                      # noqa: E402

spec = importlib.util.spec_from_file_location('smith', os.path.join(SMITH, 'own.py'))
smith = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smith)

KNOB, AT, FOOT = 0.0255, (0.015, 1.196, 0.588), 0.337        # the knob's half thickness and its middle, under his right palm; the ground, in his frame: he sits, and it is that much over nought

MOUTH, LIPS = ((-0.0238, 1.4891, 0.1418), (0.0238, 1.4891, 0.1418)), (0.60, 0.10, 0.05)      # the corners of his mouth, as face.measured() prints them; and a place on the cloths' sheet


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
    tie = float(json.loads(str(np.load(folder + '/tunic.npz')['cut']))['at'])
    out = {}
    out['belt'], on = gear.belt(X[np.abs(X[:, 0]) < 0.235 * size], tie)
    cloth = wear.tree((X, Q))
    out['purse'] = gear.purse(lambda d, off, dy=0.0: on(-d, off, dy), cloth)
    out['stick'] = stick()
    out['belt'].W = lent(out['belt'].V, None, V, W, skin & (share('pelvis', 'spine', 'chest') > 0.9), 12)
    for n in ('purse', 'stick'):
        out[n].W = np.tile(hips, (len(out[n].V), 1))
    out['lips'] = face.plugs(b, MOUTH, 0.987, LIPS)
    out['lips'].W, out['lips'].kind[:] = np.tile(np.eye(len(names))[names.index('head')], (len(out['lips'].V), 1)), ROLL
    for n, p in out.items():
        print('HIS', n, p.V.min(0).round(3), p.V.max(0).round(3), len(p.T))
    return out


def skin(R, N, W, names, J, here):
    """Brown skin where his hair and brows grow, so that neither stands on white; the first down on lip and jaw; freckles and burnt cheeks, for he is out all day; the red outside his eyes taken back; dirt on hands and shins."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    m, ends = face.measured()
    how = json.loads(str(np.load(sys.argv[sys.argv.index('--') + 4])['person']))['hair']
    eye, nose, x, head = m['eye'], m['nose'], np.abs(R[:, 0]), share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((R[:, 1] - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    fine, cloud = [smith.grain(here.shape, s, seed=350 + i)[here] for i, s in enumerate((1.6, 14))]
    grows = hair_.scalp(*R.T, m, how.get('line', 0.0)) * head
    brow = hair_.browed(*R.T, m, how['brows'], how.get('tilt', 0.0)) * head
    lip = ball((0.0, (nose[1] + m['mouth'][1]) / 2 - 0.002, m['mouth'][2]), 0.024, 0.0065, 0.030)
    down = np.maximum(0.75 * lip, 0.55 * hair_.jaw(*R.T, m) * head) * (0.75 + 0.25 * fine.clip(-1, 1))
    much = np.stack([0.72 * smooth(grows + 0.10 * fine, 0.25, 0.85), 0.62 * brow, 0.20 * down, 0.30 * share('hand.L', 'hand.R') * smooth(cloud + 0.5 * fine, 0.1, 1.8) + 0.26 * share('shin.L', 'shin.R') * smooth(cloud, 0.0, 1.8), 0.85 * face.corners(R, ends) * head], 1).clip(0, 0.85)
    most = much.argmax(1)
    laid = np.stack([smith.rgb(c) for c in ('#76552f', '#5c4022', '#8a6a42', '#8a7050', '#9a6455')])[most]
    spots, near = np.zeros(n), np.maximum.reduce([ball((0.026, eye[1] - 0.026, eye[2]), 0.026, 0.016, 0.05), ball((0.0, nose[1] + 0.014, nose[2]), 0.016, 0.020, 0.04), 0.4 * ball((0.0, eye[1] + 0.036, eye[2] + 0.02), 0.045, 0.022, 0.05)])
    q, on = np.random.default_rng(360), np.flatnonzero(near > 0.03)
    at = on[q.random(len(on)) < 0.014 * near[on]]
    at = at[np.unique(np.floor(R[at] / 0.0032).astype(int), axis=0, return_index=True)[1]]
    d, i = cKDTree(R[at]).query(R[on], k=3)
    size, dark = 0.0004 + 0.0008 * q.random(len(at)) ** 2, 0.10 + 0.36 * q.random(len(at)) ** 1.6
    spots[on] = (dark[i] * np.exp(-(d / size[i]) ** 2)).max(1)
    burnt = ball((0.036, eye[1] - 0.030, eye[2] - 0.01), 0.018, 0.014, 0.04) - 1.2 * ball((0.0, nose[1] + 0.004, nose[2]), 0.016, 0.016, 0.024)
    corner = np.maximum(ball((eye[0] + 0.017, eye[1] - 0.001, eye[2] - 0.008), 0.011, 0.010, 0.018), 0.55 * ball((eye[0], eye[1], eye[2]), 0.024, 0.014, 0.020))
    tint = (1 - 0.035 * burnt[:, None] * [0.1, 1.0, 1.0]) * (1 - spots[:, None] * [0.22, 0.38, 0.50]) * (1 + corner[:, None] * [0.03, 0.24, 0.28])
    tint = tint * (1 + 0.55 * (face.lids(R, m) * head)[:, None] * [0.06, 0.26, 0.30])
    print('SKIN his own: freckles', len(at), 'hair grows on', round(float((grows > 0.5).mean()), 3))
    return 0.00002 * fine * brow, tint, laid, much.max(1), 0.10 * share('hand.L', 'hand.R')


def paint(s, col, high, x, y, k):
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = smith.ground(col[room].shape[:2], k * 1.6, 300, 0.15)
    col[room], high[room] = c, up
    smith.strip(col, high, k, BELT, (1.52, 0.060), (1.00, 0.040), 310, 0.34)
    smith.strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 320, 0.45, press=False)
    r = (slice(int(PURSE[1] * k), int((PURSE[1] + 0.31) * k)), slice(int((PURSE[0] - 0.004) * k), int((PURSE[0] + 0.364) * k)))
    c, up, _ = smith.ground(col[r].shape[:2], k * 1.7, 330, 0.06, smith.rgb('#8a6645'))
    col[r], high[r] = c, up * 1.7
    r = tuple(slice(int((LIPS[i] - 0.006) * k), int((LIPS[i] + LIPS[2] + 0.006) * k)) for i in (1, 0))
    col[r], high[r] = smith.rgb('#c98275'), 0
    return smith.staff(col, high, k)
