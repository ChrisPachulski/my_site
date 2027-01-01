# What the young woman who bargains has of her own: a head cloth, a linen girdle, a willow basket with a loaf and two skeins of wool in it, the coin she holds out; their paint, and her freckles.
import json
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import griddata
from scipy.spatial import cKDTree

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'water'))
import girdle                                                # noqa: E402
import plain                                                 # noqa: E402
import skin as skin_                                         # noqa: E402
import wear                                                  # noqa: E402
from girdle import BAND, ENDS, TUFT                          # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from shape import ROLL, TUNIC_AT, TWILL, lent        # noqa: E402
from wear import smooth, unit                                # noqa: E402

import basket as carried                                     # noqa: E402

girdle.CLOTH, girdle.TIED = 0.012, 3.0                       # she is slim, and it is tied close: a hand went in between it and her
VEIL = (0.400, 0.020)                                        # the middle of the head cloth's front edge on the sheet; it is as large as it is


def pieces(b, J, share, X, Q, folder, size):
    names, W, V = [str(n) for n in b['names']], b['W'].astype(float), b['V']
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    f, fell = np.load(folder + '/veil.npz'), np.load(folder + '/tunic.npz')
    at, loose = json.loads(str(fell['cut']))['at'], fell['loose']
    body = np.arange(len(V)) < 13380
    # the head cloth goes with the head round the face, with the shoulders where it lies on them
    A = b['JM'][list(b['jnames']).index('head')]
    eye = (A[:3, :3] @ np.asarray(skin_.landmarks(b['rest'])['eye']) + A[:3, 3])[1]
    veil = plain.sewn(f['P'], f['Q'], 8000, (f['on'] + VEIL)[f['Q']], b, share, body & (share('head', 'neck', 'chest', 'upperarm.L', 'upperarm.R') > 0.9))
    off = cKDTree(V[body & (share('head') > 0.5)]).query(veil.V)[0]
    go = smooth(veil.V[:, 1], J['neck01'][1] - 0.12 * size, eye + 0.03 * size) * smooth(off, 0.34 * size, 0.02 * size)
    go = go * smooth(cKDTree(np.concatenate([V[body & (share('chest', 'upperarm.L', 'upperarm.R') > 0.5)], X])).query(veil.V)[0], 0.015, 0.090)
    veil.W = veil.W * (1 - go[:, None]) + row('head') * go[:, None]
    # the girdle goes with the waist, its ends with the hips
    mid = np.array([0.0, float(loose[np.abs(loose[:, 1] - at) < 0.02][:, 2].mean())])
    tie = girdle.girdle(X, Q, girdle.windings(loose, mid, at, V[body & (share('pelvis', 'spine', 'chest') > 0.9)]), mid)
    N = wear.normals(f['P'], wear.tris(f['Q']))               # behind her it lies under the head cloth
    for _ in range(6):
        far, i = cKDTree(f['P']).query(tie.V)
        tie.V = tie.V - N[i] * np.where(far < 0.070, np.maximum(((tie.V - f['P'][i]) * N[i]).sum(1) + 0.008, 0), 0)[:, None]
    hang = smooth(tie.V[:, 1], at - 0.03, at - 0.09)[:, None]
    # its ends lie on the folds of her skirt: what of a fold stands out past them is laid back behind them
    ends = tie.V[hang[:, 0] > 0.5]
    far, i = cKDTree(ends[:, :2]).query(X[:, :2])
    back = np.where(X[:, 2] > mid[1], np.maximum(X[:, 2] - ends[i][:, 2] + 0.0045, 0) * (X[:, 2] - ends[i][:, 2] < 0.045), 0) * smooth(far, 0.030, 0.008)
    X[:, 2] -= wear.eased(back[:, None], wear.edges(Q), 2)[:, 0]      # shape.py goes on with these corners
    # where the head cloth has pressed a sleeve into her arm it is lifted out again
    hers, NS = body & (share('chest', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R') > 0.9), wear.normals(V, wear.tris(b['F']))
    for _ in range(4):
        far, i = cKDTree(V[hers]).query(X)
        lift = np.where(far < 0.025, np.maximum(0.0045 - ((X - V[hers][i]) * NS[hers][i]).sum(1), 0), 0)
        X += wear.eased(NS[hers][i] * lift[:, None], wear.edges(Q), 1)
    print('LAID BACK', int((back > 0.001).sum()), 'LIFTED', int((lift > 0.001).sum()), 'left of it')
    tie.W = lent(tie.V, None, V, W, body & (share('pelvis', 'spine', 'chest') > 0.95), 12) * (1 - hang) + row('pelvis') * hang
    # the basket hangs on her forearm a little below the crook; the tunic is what it lies against
    E, H = J['lowerarm01.L'], J['wrist.L']
    along, arm = unit(H - E), V[body & (share('forearm.L') > 0.6)]
    hung = E + (H - E) * 0.50
    here = arm[np.abs((arm - hung) @ along) < 0.014]
    hung = np.array([hung[0], here[:, 1].max() + 0.0068, hung[2]])
    tree, NX = cKDTree(X), wear.normals(X, wear.tris(Q))

    def clear(P):
        d, i = tree.query(P)
        return float(np.percentile(np.where(d < 0.10, -((P - X[i]) * NX[i]).sum(1), -1), 99.5))
    out = {'veil': veil, 'girdle': tie}
    for n, p in carried.basket(hung, along, clear).items():
        p.W, p.kind[:] = np.tile(row('forearm.L'), (len(p.V), 1)), TWILL if n in ('red', 'gold') else ROLL
        out[n] = p
    # the coin lies between the tips of thumb and first finger
    tips = [V[body][(share('hand.R')[body] > 0.5) & (np.linalg.norm(V[body] - J[q], axis=1) < 0.030)] for q in ('finger1-3.R', 'finger2-3.R')]
    way = [unit(J[f'finger{i}-3.R'] - J[f'finger{i}-2.R']) for i in (1, 2)]
    ends = [t[(t @ w).argsort()[-12:]].mean(0) for t, w in zip(tips, way)]
    c = carried.coin((ends[0] + ends[1]) / 2 + unit(way[0] + way[1]) * 0.006, ends[1] - ends[0])
    print('COIN', c.V.mean(0).round(3), 'thumb and finger', round(float(np.linalg.norm(ends[0] - ends[1])), 4), 'apart')
    c.W, c.kind[:] = np.tile(row('hand.R'), (len(c.V), 1)), ROLL      # as metal it gave back the dark side of the square, and was black
    return {**out, 'coin': c}


def patch(x, y, k, at, past=0.006):
    x0, y0, wide, tall = at
    r = (slice(max(0, int((y0 - past) * k)), math.ceil((y0 + tall + past) * k)), slice(max(0, int((x0 - past) * k)), min(x.shape[1], math.ceil((x0 + wide + past) * k))))
    return r, x[r] - x0, y[r] - y0


def cloth(s, col, high, blue, x, y, k, cloud, fine):
    """Her head cloth: the tunic's madder, a second bath, so a little darker; gone pale on the crown."""
    uv = s['veil.uv'] - VEIL
    wide, tall = np.ptp(uv, axis=0)
    r, a, b = patch(x, y, k, (VEIL[0] - wide / 2, VEIL[1], wide, tall))
    a = a - wide / 2
    uv, one = np.unique(np.round(uv, 5), axis=0, return_index=True)
    all_ = griddata(uv, np.column_stack([s['veil.N'], s['veil.open']])[one], (a.clip(-0.499 * wide, 0.499 * wide), b.clip(0.001 * tall, 0.999 * tall)))
    all_ = np.where(np.isfinite(all_), all_, np.nanmean(all_, axis=(0, 1)))
    n, blue[r] = all_[..., :3], all_[..., 3]
    base = np.broadcast_to(rgb('#74413a'), n.shape) * (1 + 0.045 * nd.gaussian_filter(cloud[r], 12) + 0.020 * fine[r] + 0.018 * grain(a.shape, (1.6, 60), seed=403) + 0.018 * grain(a.shape, (60, 1.6), seed=404))[..., None]
    sun = (smooth(unit(n)[..., 1], 0.05, 0.85) * (0.6 + 0.4 * smooth(fine[r] + cloud[r], -1, 1.2)))[..., None]
    base = base * (1 - 0.40 * sun) + rgb('#936056') * 0.40 * sun
    ends = wide / 2 - np.abs(a)
    edge = np.minimum(ends, np.minimum(b, tall - b))
    along = np.where(ends < np.minimum(b, tall - b), b, a)
    stitch = np.exp(-((edge - 0.0090) / 0.0010) ** 2) * smooth(np.abs((along / 0.0085) % 1 - 0.5), 0.30, 0.18)
    base = base * (1 - 0.14 * np.exp(-((edge - 0.0112) / 0.0012) ** 2) - 0.10 * smooth(edge, 0.003, 0.0))[..., None] * (1 - 0.5 * stitch[..., None]) + rgb('#b09a80') * 0.5 * stitch[..., None]
    worn = smooth(edge, 0.014, 0.0) * smooth(fine[r] + 0.5 * cloud[r], 0.2, 1.6)
    col[r] = base * (1 - 0.35 * worn[..., None]) + rgb('#a07468') * 0.35 * worn[..., None]
    m = grain(a.shape, (6, 16), seed=406) * 0.5 + grain(a.shape, (16, 6), seed=407) * 0.5
    high[r] = 0.0010 * smooth(edge, 0.0105, 0.0090) - 0.0007 * stitch + 0.0007 * np.exp(-(m / 0.35) ** 2) * smooth(cloud[r], -0.2, 1.2) + 0.00016 * grain(a.shape, 4, seed=408)


def willow(shape, seed, dark=0.0):
    """Peeled rods, no two of one brown, and a few with the bark on."""
    g = grain(shape, (1.0, 30), seed=seed)
    return rgb('#9a7146') * (1 - dark) * (1 + 0.10 * g + 0.05 * grain(shape, 1.0, seed=seed + 1))[..., None]


def paint(s, col, high, x, y, k):
    shape = col.shape[:2]
    cloud, fine, blue = grain(shape, 90, 40, seed=401), grain(shape, 11, 5, seed=402), np.ones(shape)
    cloth(s, col, high, blue, x, y, k, cloud, fine)
    # -- her tunic: the dust of the road not as paint.py lays it, for on dark wool it looked like mould, and then like damp
    cut, room, wool = json.loads(str(s['cut'])), float(s['room']), rgb(json.loads(str(s['person']))['clothes']['wool'])
    for c, t in TUNIC_AT:
        r, _, _ = patch(x, y, k, (c - cut['sleeve'] / room, t, 2 * cut['sleeve'] / room, cut['long'] / room), 0)
        own = col[r].mean(-1)                                 # the weave alone; the dust anew, even, and thinner the higher it is
        dust = 0.20 * smooth(y[r] - t, cut['long'] / room - 0.22, cut['long'] / room)[..., None]
        col[r] = (wool * (1 - dust) + rgb('#7d6a50') * dust) * (own / nd.gaussian_filter(own, 3))[..., None].clip(0.7, 1.4) * (1 + 0.05 * cloud[r])[..., None]
    # -- the girdle: flax, bleached by washing, creased where it is tied every day
    for kind, at in enumerate((BAND, *ENDS)):
        r, a, b = patch(x, y, k, at)
        t = b / at[3]
        run = grain(a.shape, (2.6, 50), seed=420) if kind == 0 else 0.35 * grain(a.shape, (3, 30), seed=420 + kind)
        c = rgb('#a3946f') * (1 + 0.07 * run + 0.04 * fine[r] + 0.05 * cloud[r])[..., None]
        edge = smooth(np.minimum(t, 1 - t), 0.10, 0.0)[..., None]
        col[r], high[r] = c * (1 - 0.14 * edge * [0.8, 1, 1.2]), 0.0011 * run
    r, a, b = patch(x, y, k, TUFT)
    t = 0.5 + 0.5 * np.cos(2 * math.pi * (a / 0.0090 + b / 0.025))
    col[r], high[r] = rgb('#ab9c77') * (0.76 + 0.30 * np.sqrt(t))[..., None], 0.0006 * np.sqrt(t)
    # -- the basket's wall: rods in and out of its staves, two at a time, each row the other way round
    r, a, b = patch(x, y, k, carried.WALL)
    rows, staves = 23, carried.STAVES
    u, v = a / carried.WALL[2] * staves, b / carried.WALL[3] * rows + 0.10 * np.sin(a * 9)
    line, in_row = np.floor(v), v % 1
    over = np.cos(math.pi * (u + line))                       # 1: before the stave, -1: behind it
    bulge = np.sqrt(np.clip(1 - ((in_row - 0.5) / 0.5) ** 2, 0, 1))
    stave = np.sqrt(np.clip(1 - (((u + 0.5) % 1 - 0.5) / 0.13) ** 2, 0, 1))
    up = np.maximum(bulge * (0.55 + 0.45 * over), 0.62 * stave * (over < 0.1))
    q = np.random.default_rng(430)
    tone = q.normal(0, 0.09, (rows + 4, 8))[line.astype(int).clip(0, rows + 3), (np.floor(u / 5 + line * 0.37) % 8).astype(int)]
    bark = q.random((rows + 4, 8))[line.astype(int).clip(0, rows + 3), (np.floor(u / 7 + line * 0.61) % 8).astype(int)] > 0.86
    c = willow(a.shape, 431) * (1 + tone)[..., None] * (0.34 + 0.66 * smooth(up, 0.05, 0.75))[..., None]
    col[r] = np.where(bark[..., None], c * [0.62, 0.52, 0.46], c) * (1 - 0.14 * smooth(b / carried.WALL[3], 0.82, 1.0) * smooth(fine[r], -1, 1))[..., None]
    high[r], blue[r] = 0.0022 * up, 0.35 + 0.65 * smooth(up, 0.0, 0.6)
    for at, seed in ((carried.RIM, 440), (carried.HOOP, 444)):
        r, a, b = patch(x, y, k, at)
        col[r], high[r] = willow(a.shape, seed), 0.00015 * grain(a.shape, (1.0, 30), seed=seed)
        if at is carried.HOOP:                                # bound round with a split rod, turn on turn, polished where it is carried
            turn = (a / 0.0135 + 0.9 * b / at[3]) % 1
            col[r] = col[r] * (1 - 0.55 * smooth(np.abs(turn - 0.5), 0.40, 0.5))[..., None] * (1 - 0.22 * np.exp(-((a / at[2] - 0.5) / 0.16) ** 2))[..., None]
            high[r] = 0.0010 * np.sqrt(np.clip(1 - ((turn - 0.5) / 0.5) ** 2, 0, 1))
    r, a, b = patch(x, y, k, carried.BASE)
    d = np.hypot(a - 0.15, b - 0.15) / 0.15
    col[r] = willow(a.shape, 448, 0.25) * (0.6 + 0.4 * np.abs(np.sin(d * 42)))[..., None]
    high[r] = 0.0008 * np.abs(np.sin(d * 42))
    # -- the loaf: brown on top, pale and floury in the cuts
    r, a, b = patch(x, y, k, carried.LOAF)
    a, b = a - 0.15, b - 0.15
    d, th = np.hypot(a, b) / 0.141, np.arctan2(b, a)
    cut = np.exp(-((np.abs((th * 8 / math.tau) % 1 - 0.5) - 0.5) * d / 0.055) ** 2) * smooth(d, 0.06, 0.22)
    baked = smooth(1.0 - 0.75 * d + 0.16 * fine[r] + 0.16 * cloud[r], 0.15, 1.0)[..., None]
    c = rgb('#b07a3e') * (1 - baked) + rgb('#74421c') * baked
    c = c * (1 - 0.75 * cut[..., None]) + rgb('#c9a878') * 0.75 * cut[..., None]
    flour = 0.35 * smooth(grain(a.shape, 7, 2, seed=451), 0.6, 1.9)[..., None]
    col[r], high[r] = c * (1 - flour) + rgb('#cdbd9f') * flour, 0.0004 * grain(a.shape, 3, 9, seed=452) - 0.0010 * cut
    # -- the wool: eleven yarns side by side in a cord, going round it aslant
    for at, dye, seed in ((carried.SKEINS[0], '#7c3024', 460), (carried.SKEINS[1], '#97783a', 464)):
        r, a, b = patch(x, y, k, at)
        ply = (b / at[3] * 11 + a / 0.030 + 0.25 * grain(a.shape, (4, 24), seed=seed)) % 1
        t = np.sqrt(np.clip(1 - ((ply - 0.5) / 0.5) ** 2, 0, 1))
        col[r] = rgb(dye) * (1 + 0.10 * grain(a.shape, 12, seed=seed + 1) + 0.05 * grain(a.shape, 1.2, seed=seed + 2))[..., None] * (0.50 + 0.50 * t)[..., None]
        high[r] = 0.0014 * t
    # -- the coin: a head nobody knows, a ring of dots, brown in its hollows
    r, a, b = patch(x, y, k, carried.COIN)
    a, b = (a - 0.03) / 0.0276, (b - 0.03) / 0.0276
    d = np.hypot(a, b)
    head = np.maximum(smooth(np.hypot(a / 0.36, (b + 0.12) / 0.44), 1.05, 0.85), smooth(np.hypot((a + 0.05) / 0.44, (b - 0.62) / 0.28), 1.05, 0.85))
    dots = smooth(np.abs(d - 0.86), 0.06, 0.02) * (0.5 + 0.5 * np.cos(np.arctan2(b, a) * 36))
    up = np.maximum(head, dots)
    col[r] = (rgb('#7d5c2e') * (1 - 0.75 * up[..., None]) + rgb('#c79a56') * 0.75 * up[..., None]) * (1 + 0.06 * fine[r])[..., None]
    high[r] = 0.0006 * up
    return col, high, blue


def skin(R, N, W, names, J, here):
    """Freckles over the nose, the cheeks and the brow, fewer on her forearms; cheeks, nose and knuckles a little red. She is pale, and has walked here in the sun."""
    n, share = len(R), lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    rest = np.load(sys.argv[sys.argv.index('--') + 3])['rest']      # paint.py's BODY.npz
    m = skin_.landmarks(rest)
    m = skin_.landmarks(rest / (float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2))
    eye, nose, x = m['eye'], m['nose'], np.abs(R[:, 0])
    head = share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((R[:, 1] - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    most = np.maximum.reduce([ball((0.026, eye[1] - 0.026, eye[2]), 0.026, 0.016, 0.05), ball((0.0, nose[1] + 0.014, nose[2]), 0.016, 0.020, 0.04), 0.35 * ball((0.0, eye[1] + 0.036, eye[2] + 0.02), 0.045, 0.022, 0.05), 0.30 * smooth(share('forearm.L', 'forearm.R'), 0.4, 0.8)])
    q, on = np.random.default_rng(470), np.flatnonzero(most > 0.03)
    at = on[q.random(len(on)) < 0.020 * most[on]]             # where one lies; no two nearer than they fall
    at = at[np.unique(np.floor(R[at] / 0.0030).astype(int), axis=0, return_index=True)[1]]
    size = 0.00035 + 0.00085 * q.random(len(at)) ** 2 * (1 + 0.5 * (W[at][:, names.index('head')] < 0.5))
    much = 0.12 + 0.50 * q.random(len(at)) ** 1.6
    d, i = cKDTree(R[at]).query(R[on], k=3)
    spots = np.zeros(n)
    spots[on] = (much[i] * np.exp(-(d / size[i]) ** 2)).max(1)
    red = np.maximum(ball((0.040, eye[1] - 0.034, eye[2] - 0.01), 0.018, 0.015, 0.04), 0.6 * ball((0.0, nose[1], nose[2]), 0.010, 0.010, 0.02))
    for f in [f for f in J if f.startswith(('finger2', 'finger3', 'finger4', 'finger5')) and f[7:9] in ('-1', '-2')]:
        red = np.maximum(red, 0.5 * np.exp(-(np.linalg.norm(R - J[f], axis=1) / 0.011) ** 2))
    tint = (1 - 0.15 * red[:, None] * [0.05, 1.0, 0.90]) * (1 - spots[:, None] * [0.20, 0.38, 0.50])
    print('FRECKLES', len(at))
    return np.zeros(n), tint, np.zeros((n, 3)), np.zeros(n), np.zeros(n)
