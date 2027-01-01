# What she has of her own (shape.py's first lines say how it is called): the round loaf on her two hands, a head cloth that fell on her (drape.py), a woven girdle; and their paint.
import json
import math
import sys

import numpy as np
from scipy.interpolate import griddata
from scipy.spatial import cKDTree

import girdle
import loaf
from apart import apart, whole
import marks
import plain
import wear
from paint import grain, rgb
from shape import TUNIC_AT, lent
from wear import TAU, smooth, unit

CLAY = 7                                                     # near.js: its gloss is in the picture
VEIL = (0.455, 0.020)                                        # the middle of the head cloth's front edge on the sheet
TILT = math.radians(9)                                       # the loaf leans a little away from her


def untied(*a):
    return untied.all(*a)[:-2]


def thinned(*a, thin=wear.thin):
    """With fewer corners the folds of her head cloth go through each other again: taken apart before its hem is made."""
    p, t, u, _ = thin(*a)
    first, back = whole(p, u)
    q = apart(p[first], back[t], np.column_stack([u[first], np.zeros(len(first))]), rounds=200, step=0.004, say='veil as sent')
    return q[back], t, u, wear.normals(q, back[t])[back]


def pieces(b, J, share, X, Q, folder, size):
    names, W, V = [str(n) for n in b['names']], b['W'].astype(float), b['V']
    row = lambda n: np.eye(len(names))[names.index(n)]        # noqa: E731
    f, fell = np.load(folder + '/veil.npz'), np.load(folder + '/tunic.npz')
    at, was, body = json.loads(str(fell['cut']))['at'], fell['loose'], np.arange(len(V)) < 13380
    shape = sys.modules['__main__']
    if hasattr(shape, 'cords') and shape.cords is not untied:      # the two ties at her neck: of one the tassel looked out from under the head cloth like a scrap
        untied.all = shape.cords
        shape.cords = untied
    # the loaf lies as low as her palms let it, and touches the tunic behind
    v, t, uv, n = loaf.loaf()
    turn = np.array([[1, 0, 0], [0, math.cos(TILT), -math.sin(TILT)], [0, math.sin(TILT), math.cos(TILT)]]) @ np.array([[math.cos(0.5), 0, math.sin(0.5)], [0, 1, 0], [-math.sin(0.5), 0, math.cos(0.5)]])
    v, n = v @ turn.T, n @ turn.T
    hands = V[body & (share('hand.L', 'hand.R', 'forearm.L', 'forearm.R') > 0.6)]
    belly = X[(np.abs(X[:, 0]) < 0.07) & (np.abs(X[:, 1] - 1.12 * size) < 0.05)][:, 2]
    middle = np.array([(J['finger3-1.L'][0] + J['finger3-1.R'][0]) / 2, 0, np.percentile(belly, 90) + loaf.R - 0.006])
    under = hands[np.linalg.norm((hands - middle)[:, [0, 2]], axis=1) < 0.90 * loaf.R]
    middle[1] = np.percentile(under[:, 1] + (under[:, 2] - middle[2]) * math.tan(TILT), 96)
    print('LOAF at', middle.round(3), 'over', len(under), 'corners of her hands')
    bread = wear.Piece(v + middle, t, uv, n, np.tile(row('chest'), (len(v), 1)), CLAY)      # as the plain figure's: both arms go with the breast
    light, wear.thin = wear.thin, thinned
    veil = plain.sewn(f['P'], f['Q'], 11000, (f['on'] + VEIL)[f['Q']], b, share, body & (share('head', 'neck', 'chest', 'upperarm.R', 'upperarm.L') > 0.9))
    wear.thin = light
    # It is twisted between her shoulders and her head, by height alone, as far as she turns to a visitor: by what lay nearest, two layers of a fold went different ways and came out through each other.
    wide = smooth(np.hypot(veil.V[:, 0] - J['neck01'][0], veil.V[:, 2] - J['neck01'][2]), 0.13, 0.20)
    low = J['neck01'][1] + (0.05 * wide - 0.04) * size
    go = smooth((veil.V[:, 1] - low) / (J['neck01'][1] + 0.10 * size - low), 0, 1)
    top = [names.index(n) for n in ('head', 'neck')]
    veil.W[:, names.index('chest')] += veil.W[:, top].sum(1)
    veil.W[:, top] = 0
    veil.W = veil.W * (1 - go[:, None]) + row('head') * go[:, None]
    # the girdle goes with the waist, its ends with the hips
    mid = np.array([0.0, float(was[np.abs(was[:, 1] - at) < 0.02][:, 2].mean())])
    (high, out), (a, r) = girdle.lies(was, mid, at), girdle.about(X, mid)      # as she wears it now the tunic stands a little further out in places: the band lies over it, all round, but for what hangs over the band
    rows = np.abs(X[:, 1] - np.interp(a, girdle.DEG, high, period=360)) < 0.016
    past = np.interp(a, girdle.DEG, out, period=360) + 0.020
    for k, d in enumerate(girdle.DEG):
        on = rows & (np.abs((a - d + 180) % 360 - 180) < 5) & (r < past)
        out[k] = max(out[k], np.percentile(r[on], 95) + 0.0035) if on.any() else out[k]
    for _ in range(2):
        out = np.maximum(out, np.convolve(np.pad(out, 7, 'wrap'), girdle.K, 'valid'))
    tie = girdle.band(X, Q, (high, out), mid)
    N = wear.normals(f['P'], wear.tris(f['Q']))
    for _ in range(6):                                        # behind her it lies under the head cloth
        far, i = cKDTree(f['P']).query(tie.V)
        tie.V = tie.V - N[i] * np.where(far < 0.070, np.maximum(((tie.V - f['P'][i]) * N[i]).sum(1) + 0.008, 0), 0)[:, None]
    hang = smooth(tie.V[:, 1], at - 0.03, at - 0.09)[:, None]
    tie.W = lent(tie.V, None, V, W, body & (share('pelvis', 'spine', 'chest') > 0.95), 12) * (1 - hang) + row('pelvis') * hang
    return {'veil': veil, 'girdle': tie, 'loaf': bread}


def patch(x, y, k, at, past=0.006):
    x0, y0, wide, tall = at
    r = (slice(max(0, int((y0 - past) * k)), math.ceil((y0 + tall + past) * k)), slice(max(0, int((x0 - past) * k)), min(x.shape[1], math.ceil((x0 + wide + past) * k))))
    return r, x[r] - x0, y[r] - y0


def veiled(s, col, high, blue, x, y, k):
    """The head cloth: walnut on grey fleece, faded where the sun lies on it, a narrow hem sewn by hand."""
    uv = s['veil.uv'] - VEIL
    wide, tall = np.ptp(uv, axis=0)
    r, a, b = patch(x, y, k, (VEIL[0] - wide / 2, VEIL[1], wide, tall))
    a = a - wide / 2
    cloud, fine = grain(a.shape, 60, 26, seed=221), grain(a.shape, 9, 4, seed=222)
    uv, one = np.unique(np.round(uv, 5), axis=0, return_index=True)
    all_ = griddata(uv, np.column_stack([s['veil.V'], s['veil.N'], s['veil.open']])[one], (a.clip(-0.499 * wide, 0.499 * wide), b.clip(0.001 * tall, 0.999 * tall)))
    all_ = np.where(np.isfinite(all_), all_, np.nanmean(all_, axis=(0, 1)))
    n, blue[r] = all_[..., 3:6], all_[..., 6]
    base = np.broadcast_to(rgb('#4c4132'), n.shape) * (1 + 0.05 * cloud + 0.03 * fine + 0.02 * grain(a.shape, (1.6, 60), seed=223) + 0.02 * grain(a.shape, (60, 1.6), seed=224))[..., None]
    sun = (smooth(unit(n)[..., 1], 0.05, 0.85) * (0.6 + 0.4 * smooth(fine + cloud, -1, 1.2)))[..., None]
    base = base * (1 - 0.45 * sun) + rgb('#6f6450') * 0.45 * sun
    ends = wide / 2 - np.abs(a)
    edge = np.minimum(ends, np.minimum(b, tall - b))
    along = np.where(ends < np.minimum(b, tall - b), b, a)
    stitch = np.exp(-((edge - 0.0085) / 0.0010) ** 2) * smooth(np.abs((along / 0.0078) % 1 - 0.5), 0.30, 0.18)
    base = base * (1 - 0.16 * np.exp(-((edge - 0.0106) / 0.0012) ** 2))[..., None] * (1 - 0.5 * stitch[..., None]) + rgb('#84775e') * 0.5 * stitch[..., None]
    worn = smooth(edge, 0.012, 0.0) * smooth(fine + 0.5 * cloud, 0.0, 1.5)
    col[r] = base * (1 - 0.45 * worn[..., None]) + rgb('#83775f') * 0.45 * worn[..., None]
    m = grain(a.shape, (6, 16), seed=226) * 0.5 + grain(a.shape, (16, 6), seed=227) * 0.5
    high[r] = 0.0010 * smooth(edge, 0.0100, 0.0085) - 0.0006 * stitch + 0.0007 * np.exp(-(m / 0.35) ** 2) * smooth(cloud, -0.2, 1.2) + 0.00016 * grain(a.shape, 4, seed=228)


def girded(col, high, blue, x, y, k):
    """Madder, with a dark middle of small lozenges between two pale threads, as on the old woven band in refs/."""
    for j, at in enumerate((girdle.BAND, *girdle.ENDS)):
        r, a, b = patch(x, y, k, at)
        t = b / at[3] - 0.5
        long = 0.90 if j == 0 else at[2] / (0.330 if j == 1 else 0.265) * 0.34 / 0.42      # sheet to band, along it
        u = a / long
        c = np.broadcast_to(rgb('#4f2320'), (*a.shape, 3)) * (1 + 0.08 * grain(a.shape, (1, 14), seed=241 + j) + 0.05 * grain(a.shape, 9, seed=245 + j))[..., None]
        dark = smooth(np.abs(t), 0.225, 0.195)
        loz = np.abs((u / 0.0125) % 1 - 0.5) * 2 + np.abs(t) / 0.20
        c = c * (1 - dark[..., None]) + rgb('#2b2320') * dark[..., None]
        red = dark * smooth(np.abs(loz - 0.75), 0.20, 0.10)
        c = c * (1 - 0.8 * red[..., None]) + rgb('#6a3327') * 0.8 * red[..., None]
        pale = np.exp(-((np.abs(t) - 0.235) / 0.020) ** 2) * smooth(np.abs((u / 0.0052) % 1 - 0.5), 0.40, 0.25)
        c = c * (1 - 0.8 * pale[..., None]) + rgb('#a08a62') * 0.8 * pale[..., None]
        rub = 0.40 * smooth(np.abs(t), 0.40, 0.50) * smooth(grain(a.shape, 6, seed=251 + j), -0.6, 1.2)
        col[r] = c * (1 - rub[..., None]) + rgb('#7a4f42') * rub[..., None]
        high[r] = 0.00022 * np.cos(TAU * u / 0.0026) + 0.0003 * dark
        blue[r] = 1.0
    r, a, b = patch(x, y, k, girdle.TUFT)
    t = 0.5 + 0.5 * np.cos(TAU * (a / 0.0090 + b / 0.025))
    col[r], high[r] = rgb('#4b221c') * (0.74 + 0.34 * np.sqrt(t))[..., None], 0.0006 * np.sqrt(t)


def worked(s, col, high, blue, x, y, k):
    """Her tunic: a tuck over the hem, flour down the front of it where the loaf and her hands have been, and how open it lies, which is the sheet's third colour."""
    ids, H, cut, nx, room = s['ids'], float(s['h']), json.loads(str(s['cut'])), int(s['nx']), float(s['room'])
    from scipy import ndimage as nd
    for side in (0, 1):
        I = ids[side]                                        # noqa: E741
        far = nd.distance_transform_edt(I < 0, return_distances=False, return_indices=True)
        c, t = TUNIC_AT[side]
        long, g = (len(I) - 1) * H, 1 if side == 0 else -1
        r, _, _ = patch(x, y, k, (c - cut['sleeve'] / room, t, 2 * cut['sleeve'] / room, long / room))
        a, b = (x[r] - c) * g * room, (y[r] - t) * room
        J = I[far[0], far[1]]                                # noqa: N806
        blue[r] = nd.map_coordinates(s['sx'][J], [b / H, a / H + nx], order=1, mode='nearest')
        p = np.stack([nd.map_coordinates(s['X'][J][..., q], [b / H, a / H + nx], order=1, mode='nearest') for q in range(3)], -1)
        slow, mid, fine = grain(a.shape, 24, seed=261 + side), grain(a.shape, 6, seed=263 + side), grain(a.shape, 1.6, seed=265 + side)
        tuck = long - b - 0.105 - 0.0014 * np.sin(a * 21)
        high[r] += 0.0012 * smooth(tuck, 0.0, 0.0015) * smooth(tuck, 0.012, 0.0105)
        col[r] *= (1 - 0.13 * (np.exp(-((tuck - 0.0115) / 0.0013) ** 2) + 0.6 * np.exp(-(tuck / 0.0012) ** 2)))[..., None]
        if side == 0:
            foot = s['loaf.V'].mean(0)
            d = np.hypot((p[..., 0] - foot[0]) / 0.135, (p[..., 1] - foot[1] + 0.02) / 0.115)
            wiped = np.exp(-(((p[..., 0] - 0.02) / 0.15) ** 2 + ((p[..., 1] - 0.80) / 0.11) ** 2))      # and where she wipes her hands
            flour = np.clip(smooth(d, 1.15, 0.45) + 0.55 * wiped, 0, 1) * smooth(slow + 0.8 * mid + 0.5 * fine, -0.4, 1.8)
            col[r] = col[r] * (1 - 0.42 * flour[..., None]) + rgb('#c4bba8') * 0.42 * flour[..., None]


def paint(s, col, high, x, y, k):
    blue = np.ones(col.shape[:2])
    worked(s, col, high, blue, x, y, k)
    veiled(s, col, high, blue, x, y, k)
    girded(col, high, blue, x, y, k)
    for at, (cx, cy, far) in enumerate((loaf.TOP, loaf.FOOT)):
        r, _, _ = patch(x, y, k, (cx - far, cy - far, 2 * far, 2 * far), 0)
        on, c, h, shine = loaf.painted(x[r], y[r])[at]
        col[r], high[r], blue[r] = np.where(on[..., None], c, col[r]), np.where(on, h, high[r]), np.where(on, shine, blue[r])
    return col, high, blue


skin = marks.skin
