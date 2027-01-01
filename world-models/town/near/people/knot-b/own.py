# What the porter has that nobody else has (shape.py's first lines say how it is called): a belt closed with a bronze ring, a purse of goat leather on it, a bronze bangle on the left wrist, and
# on his tunic a pale patch. With no mantle the upper left of the sheet is free: belt, purse and bronze lie there.
import json
import math

import numpy as np
from scipy import ndimage as nd

from paint import grain, rgb
from shape import BRONZE, HIDE, TUNIC_AT, lent
from wear import TAU, Piece, joined, rod, smooth, swept, unit

BELT = ((0.05, 0.05), (1.10, 0.060))                         # where each lies on the sheet, metres, and how large
TAIL = ((0.05, 0.14), (0.40, 0.050))
PURSE = ((0.05, 0.22), (0.30, 0.150))
THONG = ((0.40, 0.22), (0.20, 0.030))
METAL = ((0.40, 0.28), (0.40, 0.060))
Y = np.array([0, 1.0, 0])
RING, BAG = -12.0, 37.0                                       # degrees round from his front to his left: the ring, and the purse
PATCH = dict(a=0.078, b=0.880, wide=0.150, tall=0.165, turn=math.radians(3.5))


def girth(X, mid, at):
    """How far the tunic is from his middle at the belt, by degrees, evened as a strap lies: (degrees, metres)."""
    deg = np.linspace(-180, 180, 73)[:-1]
    a, r = np.degrees(np.arctan2(X[:, 0] - mid[0], X[:, 2] - mid[2])), np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[2])
    near = np.abs(X[:, 1] - at) < 0.017
    d = np.abs((a[None, near] - deg[:, None] + 180) % 360 - 180)
    far = np.array([np.percentile(r[near][k < 7], 80) if (k < 7).any() else np.nan for k in d])
    far = np.where(np.isfinite(far), far, np.nanmedian(far))
    k = np.exp(-0.5 * (np.arange(-6, 7) / 2.6) ** 2)
    even = lambda q: np.convolve(np.pad(q, 6, 'wrap'), k / k.sum(), 'valid')      # noqa: E731
    return deg, even(np.maximum(far, even(far))) + 0.0015


def soft(P, n, times=1.3):
    """A line through P with n corners, its bends rounded."""
    t = np.linspace(0, len(P) - 1, n)
    P = np.asarray(P, float)
    return np.stack([nd.gaussian_filter1d(np.interp(t, np.arange(len(P)), P[:, c]), times, mode='nearest') for c in range(3)], 1)


def girdle(X, at):
    """The strap goes round him, its one end sewn round a ring; the other comes through the ring from behind, back over itself, is tucked under the strap and hangs."""
    waist = X[np.abs(X[:, 1] - at) < 0.02]
    mid = np.array([0.0, at, float(waist[:, 2].mean())])
    deg, far = girth(X, mid, at)

    def on(d, off=0.0, dy=0.0):
        a, r = math.radians(d), np.interp(d, deg, far) + off
        return np.array([mid[0] + math.sin(a) * r, at - 0.012 * math.cos(a) + dy, mid[2] + math.cos(a) * r])
    out = lambda d: np.array([math.sin(math.radians(d)), 0, math.cos(math.radians(d))])      # noqa: E731
    around = np.linspace(RING + 5.0, RING + 355.0, 76)
    wrap = (around + 180) % 360 - 180
    strap = swept([on(d, 0.0003) for d in wrap], [out(d) for d in wrap], 0.037, 0.0040, *BELT, bow=0.12)
    n, s = out(RING), np.array([math.cos(math.radians(RING)), 0, -math.sin(math.radians(RING))])
    c = on(RING, 0.0065)
    a = np.linspace(0, TAU, 37)
    ring = rod(c + np.outer(np.cos(a), s) * 0.0245 + np.outer(np.sin(a), Y) * 0.0250, 0.0031 + 0.0003 * np.sin(3 * a + 1), *METAL, 9, False)
    # the end that is sewn round the ring, on his left of it
    sewn = [on(RING + 13, 0.0044), on(RING + 9, 0.0052), on(RING + 6.8, 0.0100), on(RING + 5.4, 0.0122), on(RING + 4.4, 0.0096), on(RING + 4.6, 0.0040)]
    turned = swept(soft(sewn, 22, 1.0), np.tile(out(RING + 7), (22, 1)) + 1e-3 * n, 0.030, 0.0030, (TAIL[0][0] + 0.30, TAIL[0][1]), (0.08, 0.05))
    # the free end: over the ring on his right side, down behind the strap, and out under it
    d = RING - 8.5
    drop = [(0.0040, 0.000), (0.0085, 0.004), (0.0092, 0.012), (0.0080, 0.021), (0.0096, 0.0245), (0.0128, 0.018), (0.0134, 0.004), (0.0128, -0.012), (0.0112, -0.030), (0.0110, -0.055), (0.0130, -0.085), (0.0150, -0.115), (0.0160, -0.140), (0.0175, -0.163), (0.0190, -0.176)]
    q = soft([on(d + (4.6 if i == 0 else 2.2 if i == 1 else 0) - 16 * max(0, -y), o, y) for i, (o, y) in enumerate(drop)], 48)
    way = unit(np.gradient(q, axis=0))
    side = np.array([math.cos(math.radians(d)), 0, -math.sin(math.radians(d))])
    face = np.cross(side, way)
    face *= np.sign((face @ out(d))[32])
    tail = swept(q, face, np.interp(np.linspace(0, 1, 48), [0, 0.80, 0.93, 1], [0.029, 0.027, 0.021, 0.008]), 0.0031, *TAIL)
    hide = joined([strap, turned, tail])
    hide.kind[:], ring.kind[:] = HIDE, BRONZE
    return joined([hide, ring]), on, out


def purse(on, out):
    """A round of goat leather drawn together with a thong and hung on the belt: pleats at its neck, heavy below."""
    q = np.random.default_rng(5)
    n = out(BAG)
    s = np.cross(Y, n)
    top = on(BAG, 0.0160, -0.034)
    sides, rows = 40, np.array([(0.0135, 0.0165), (0.0120, 0.0120), (0.0092, 0.0050), (0.0080, 0.0000), (0.0100, -0.0045), (0.0165, -0.0110), (0.0240, -0.0210), (0.0282, -0.0340), (0.0318, -0.0490), (0.0326, -0.0620), (0.0282, -0.0735), (0.0160, -0.0790), (0.0010, -0.0800)])
    fine = np.linspace(0, len(rows) - 1, 30)
    r, y = [np.interp(fine, np.arange(len(rows)), rows[:, c]) for c in (0, 1)]
    r = nd.gaussian_filter1d(r, 0.8, mode='nearest')
    th = np.linspace(0, TAU, sides + 1)
    pleat = np.cos(9 * th + 0.7 * np.sin(2 * th + 1)) + 0.4 * np.cos(5 * th + 2)
    deep = 0.24 * smooth(y, -0.034, -0.006) + 0.055 * smooth(y, -0.070, -0.030)
    dents = nd.gaussian_filter(q.standard_normal((30, sides)), (3, 4), mode=('nearest', 'wrap'))
    dents = np.c_[dents, dents[:, :1]] / dents.std() * 0.0021 * smooth(y, -0.006, -0.03)[:, None]
    R = r[:, None] * (1 + deep[:, None] * pleat) + dents
    lean = 0.0050 * smooth(-y, 0.0, 0.05)                     # what is in it lies to one side
    V = top + (np.cos(th) * R + lean[:, None])[..., None] * s + (np.sin(th) * R * 0.70)[..., None] * n + (y[:, None] + 0.0012 * np.sin(th * 2 + 1))[..., None] * Y
    I = np.arange(30 * (sides + 1)).reshape(30, -1)          # noqa: E741
    a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)])
    P = V.reshape(-1, 3)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f * (P[T].mean(1) - top + 0.03 * Y)).sum() < 0:
        T = T[:, ::-1]
    uv = np.stack(np.broadcast_arrays(PURSE[0][0] + PURSE[1][0] * th / TAU, PURSE[0][1] + PURSE[1][1] * (0.0165 - y[:, None]) / 0.0965), -1).reshape(-1, 2)
    N = Piece(P, T, uv).N.reshape(30, -1, 3)
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])
    bag = Piece(P, T, uv, N.reshape(-1, 3))
    turn = np.linspace(0, 2.15 * TAU, 50)                     # the thong: twice round its neck, a knot, two ends, and up over the belt
    parts = [rod(top + np.outer(np.cos(turn), s) * 0.0098 + np.outer(np.sin(turn), n) * 0.0074 + np.outer(np.linspace(0.0022, -0.0022, 50), Y), 0.0016, *THONG, 6)]
    k = top + n * 0.0095
    for g, long in ((-1, 0.040), (1, 0.031)):
        parts.append(rod(soft([k, k + s * g * 0.005 + n * 0.003 - Y * 0.002, k + s * g * 0.009 + n * 0.007 - Y * 0.45 * long, k + s * g * 0.010 + n * 0.013 - Y * long], 12, 0.8), np.r_[np.full(10, 0.0015), 0.0021, 0.0012], *THONG, 6))
        parts.append(rod(soft([top + s * g * 0.008 + Y * 0.001, top + s * g * 0.009 + Y * 0.014 - n * 0.002, on(BAG + g * 2.4, 0.0075, -0.010), on(BAG + g * 2.0, 0.0072, 0.012), on(BAG + g * 1.8, 0.0040, 0.0215), on(BAG + g * 1.8, -0.0020, 0.0200)], 18, 0.9), 0.0017, *THONG, 6))
    parts.append(rod(np.stack([k + s * 0.0040 * t for t in np.linspace(-1, 1, 5)]), [0.0016, 0.0032, 0.0036, 0.0031, 0.0015], *THONG, 8))
    p = joined([bag, *parts])
    p.kind[:] = HIDE
    return p


def bangle(b, J, hand):
    """A rod of bronze bent round the wrist, its ends lapped, lying where the arm's slope has let it slide: against the root of the hand below, off the arm above."""
    wrist, elbow = J['wrist.L'], J['lowerarm01.L']
    a = unit(elbow - wrist)
    c = wrist + a * 0.022
    near = hand > 0.5
    V = b['V'][:13380][near[:13380]]
    ring = V[np.abs((V - c) @ a) < 0.007]
    c = c + (ring - c).mean(0) - a * ((ring - c).mean(0) @ a)
    down = unit(-Y + a * (Y @ a))
    side = np.cross(a, down)
    x, y = (ring - c) @ side, (ring - c) @ down
    wide, tall = np.ptp(x) / 2, np.ptp(y) / 2
    c = c + side * (x.max() + x.min()) / 2 + down * (y.max() + y.min()) / 2
    t = np.linspace(-0.12 * math.pi, 2.10 * math.pi, 60) + 0.9
    lap = 0.0030 * (np.linspace(-1, 1, 60)) ** 3
    grow = 0.0048
    P = c + np.outer(np.cos(t), side) * (wide + grow) + np.outer(np.sin(t), down) * (tall + grow) + down * (grow - 0.0024) + np.outer(lap - 0.0075 * np.sin(t), a)
    end = np.minimum(np.arange(60), np.arange(60)[::-1])
    p = rod(P, 0.0024 * np.interp(end, [0, 1, 3, 8], [0.75, 1.22, 1.18, 1.0]), (METAL[0][0], METAL[0][1] + 0.07), (0.40, 0.060), 9)
    p.kind[:] = BRONZE
    return p


def pieces(b, J, share, X, Q, folder, size):
    at = 1.085 * size
    hip = (J['upperleg01.L'][1] + J['upperleg01.R'][1]) / 2
    shoulder = (J['upperarm01.L'][1] + J['upperarm01.R'][1]) / 2
    at = hip + (1.085 - 0.973) * (shoulder - hip) / (1.4615 - 0.973)      # measures.py: where the tunic is tied
    strap, on, out = girdle(X, at)
    bag = purse(on, out)
    trunk = (np.arange(len(b['V'])) < 13380) & (share('pelvis', 'spine', 'chest') > 0.95)
    W = b['W'].astype(float)
    strap.W, bag.W = lent(strap.V, None, b['V'], W, trunk, 12), np.tile(lent(on(BAG)[None], None, b['V'], W, trunk, 12), (len(bag.V), 1))
    ring = bangle(b, J, share('forearm.L', 'hand.L'))
    ring.W = np.tile(np.eye(len(b['names']))[[str(n) for n in b['names']].index('forearm.L')], (len(ring.V), 1))
    return {'girdle': strap, 'purse': bag, 'bangle': ring}


def place(at, x, y, k, more=0.012):
    """The sheet's rows and columns of a place, and metres along and down in it."""
    (x0, y0), (w, h) = at
    r = (slice(max(0, int((y0 - more) * k)), int((y0 + h + more) * k)), slice(max(0, int((x0 - more) * k)), int((x0 + w + more) * k)))
    return r, x[r] - x0, y[r] - y0


def patched(col, high, x, y, s, k):
    """The pale patch: linen-coloured wool, its edge turned under, sewn on by somebody in a hurry with dark thread; the cloth round it is drawn into small puckers."""
    room = float(s['room'])
    c, t = TUNIC_AT[0]
    w, h = PATCH['wide'] / 2, PATCH['tall'] / 2
    r = (slice(int((t + (PATCH['b'] - h - 0.04) / room) * k), int((t + (PATCH['b'] + h + 0.04) / room) * k)), slice(int((c + (PATCH['a'] - w - 0.04) / room) * k), int((c + (PATCH['a'] + w + 0.04) / room) * k)))
    a, b = (x[r] - c) * room - PATCH['a'], (y[r] - t) * room - PATCH['b']
    u, v = a * math.cos(PATCH['turn']) + b * math.sin(PATCH['turn']), b * math.cos(PATCH['turn']) - a * math.sin(PATCH['turn'])
    slow, fine = grain(a.shape, 24, seed=71), grain(a.shape, (1.2, 6), (6, 1.2), seed=72)
    u, v = u + 0.0022 * np.sin(v * 31 + 1) + 0.0008 * slow, v + 0.0025 * np.sin(u * 27) + 0.0008 * slow
    inside = np.minimum(w - np.abs(u), h - np.abs(v))
    on = smooth(inside, -0.0010, 0.0010)
    wool = rgb('#80745d') * (1 + 0.05 * slow + 0.055 * fine)[..., None]
    fold = np.exp(-((inside - 0.0085) / 0.0016) ** 2)         # where the edge turned under ends
    wool *= (1 - 0.13 * fold - 0.10 * smooth(inside, 0.0025, 0.0))[..., None]
    soil = 0.30 * smooth(v, -0.02, h) * smooth(slow + 0.7 * grain(a.shape, 6, seed=73), -0.8, 1.4) + 0.20 * np.exp(-(((u + 0.030) / 0.022) ** 2 + ((v + 0.035) / 0.030) ** 2))      # it has been on for two winters
    wool = wool * (1 - soil[..., None]) + rgb('#4f3f2e') * soil[..., None]
    col[r] = col[r] * (1 - on[..., None]) + wool * on[..., None]
    col[r] *= (1 - 0.34 * np.exp(-((inside + 0.0022) / 0.0020) ** 2))[..., None]      # its shade on the ground
    high[r] = high[r] * (1 - 0.35 * on) + on * (0.0013 + 0.0007 * smooth(inside, 0.0095, 0.0070) * smooth(inside, 0.0, 0.0020))
    q = np.random.default_rng(9)
    for side in range(4):                                     # over the edge, each slanting as it comes
        long = h if side % 2 else w
        g = -long + 0.006
        while g < long - 0.004:
            along, off = (v, u) if side % 2 else (u, v)
            edge = (w if side % 2 else h) * (1 if side < 2 else -1)
            lean, deep, thick = q.uniform(-0.55, 0.75), q.uniform(0.0055, 0.0095), q.uniform(0.00075, 0.00105)
            d = (off - edge) * (-1 if side < 2 else 1)         # into the patch
            line = np.exp(-(((along - g - lean * (d - 0.002)) / thick) ** 2)) * smooth(d, -0.0045, -0.0028) * smooth(d, deep + 0.0012, deep)
            col[r] = col[r] * (1 - 0.92 * line[..., None]) + rgb('#33241a') * 0.92 * line[..., None]
            high[r] += 0.0010 * line
            pull = np.exp(-(((along - g) / 0.0030) ** 2)) * np.exp(-np.maximum(np.abs(d) - 0.002, 0) / 0.007)
            high[r] -= 0.00085 * pull
            col[r] *= (1 - 0.07 * pull)[..., None]
            g += q.uniform(0.0085, 0.0135)
    return r, u, v, inside


def edged(col, high, x, y, s, k):
    """A band woven in along neck, sleeves and hem, of the same fleece before it was dyed; it wavers as the loom did."""
    cut, room = json.loads(str(s['cut'])), float(s['room'])
    for c, t in TUNIC_AT:
        r = (slice(int((t - 0.008) * k), int((t + cut['long'] / room + 0.012) * k)), slice(int((c - cut['sleeve'] / room - 0.002) * k), int((c + cut['sleeve'] / room + 0.002) * k)))
        a, b = np.abs(x[r] - c) * room, (y[r] - t) * room
        slow, fine = grain(a.shape, 30, seed=74), grain(a.shape, 1.4, seed=75)
        neck = np.hypot(np.maximum(a - cut['slit'], 0), b)
        sleeve = np.where(b < cut['deep'] + 0.005, cut['sleeve'] - a, 9)
        near = np.minimum(np.minimum(neck / 0.85, sleeve), cut['long'] - b) + 0.0006 * slow
        band = smooth(near, 0.0165, 0.0150) * smooth(near, 0.0040, 0.0055)
        rib = 0.5 + 0.5 * np.cos(TAU * near / 0.0034)
        dye = rgb('#8f7355') * (0.90 + 0.14 * rib + 0.04 * slow + 0.05 * fine)[..., None]
        much = 0.80 * band[..., None]
        col[r] = col[r] * (1 - much) + dye * much
        high[r] += 0.00035 * band * rib


def worn(col, high, x, y, s, k):
    """Twenty years of sacks: his right shoulder rubbed thin and floury, salt where he sweats, a darn, threads out of the hem, soot and oil where his hands go."""
    cut, room = json.loads(str(s['cut'])), float(s['room'])
    for side, (c, t) in enumerate(TUNIC_AT):
        g = 1 if side == 0 else -1
        r = (slice(int((t - 0.008) * k), int((t + cut['long'] / room + 0.012) * k)), slice(int((c - cut['sleeve'] / room - 0.002) * k), int((c + cut['sleeve'] / room + 0.002) * k)))
        a, b = (x[r] - c) * g * room, (y[r] - t) * room
        slow, mid, fine = grain(a.shape, 26, seed=91 + side), grain(a.shape, 7, seed=93 + side), grain(a.shape, (1, 5), (5, 1), seed=95 + side)
        # the sack's place: from the neck to the arm, further down behind
        rub = np.exp(-(((a + 0.205) / 0.105) ** 2 + (b / (0.13 if side == 0 else 0.20)) ** 2) ** 1.5) * (0.65 + 0.35 * smooth(mid + 0.6 * slow, -1, 1))
        thin = rub * smooth(fine + 0.4 * mid, 0.2, 1.6)
        col[r] = col[r] * (1 - 0.42 * rub[..., None]) + rgb('#8b745f') * 0.42 * rub[..., None]
        col[r] = col[r] * (1 - 0.35 * thin[..., None]) + rgb('#a8957c') * 0.35 * thin[..., None]
        flour = np.exp(-(((a + 0.17) / 0.17) ** 2 + ((b - 0.05) / (0.20 if side == 0 else 0.34)) ** 2)) * smooth(grain(a.shape, (5, 9), seed=97 + side) + 0.5 * slow, 0.7, 2.0)
        col[r] = col[r] * (1 - 0.20 * flour[..., None]) + rgb('#a89880') * 0.20 * flour[..., None]
        # salt: a wandering pale line round each arm's pit, a second one inside it, and one below the neck behind
        for at_, much in ((1.0, 1.0), (0.80, 0.55)):
            d = np.hypot((np.abs(a) - 0.415) / 0.105, (b - 0.235) / 0.150) + 0.075 * slow + 0.030 * mid
            line = np.exp(-((d - at_) / 0.035) ** 2) * smooth(mid, -1.6, 0.6)
            col[r] = col[r] * (1 - 0.30 * much * line[..., None]) + rgb('#a99682') * 0.30 * much * line[..., None]
        col[r] *= (1 - 0.14 * smooth(np.hypot((np.abs(a) - 0.415) / 0.105, (b - 0.235) / 0.150) + 0.075 * slow, 1.0, 0.7))[..., None]
        if side:
            d = np.hypot(a / 0.115, (b - 0.10) / 0.24) + 0.09 * slow + 0.03 * mid
            line = np.exp(-((d - 1.0) / 0.03) ** 2) * smooth(mid, -1.4, 0.8)
            col[r] = col[r] * (1 - 0.26 * line[..., None]) + rgb('#a99682') * 0.26 * line[..., None]
        else:                                                # where he wipes his right hand, and oil from a jar
            wipe = np.exp(-(((a + 0.20) / 0.050) ** 2 + ((b - 0.73) / 0.085) ** 2)) * smooth(slow + mid, -1.5, 1.0)
            col[r] *= (1 - 0.30 * wipe)[..., None]
            for u, v, w in ((-0.045, 0.70, 0.020), (-0.028, 0.742, 0.009), (0.170, 0.33, 0.012)):
                d = np.hypot(a - u, (b - v) * 0.8) / w + 0.15 * slow + 0.10 * mid
                col[r] *= (1 - 0.24 * smooth(d, 1.05, 0.85))[..., None]
            u, v = (a + 0.165) + 0.10 * (b - 0.235), b - 0.235     # the darn: wool that was at hand
            box = smooth(np.maximum(np.abs(u + 0.0015 * np.sin(v * 1900)) / 0.017, np.abs(v + 0.0015 * np.sin(u * 1700)) / 0.013), 1.08, 0.86)
            over = (np.sin(u * TAU / 0.0042) * np.sin(v * TAU / 0.0042) > 0) * 1.0
            col[r] = col[r] * (1 - box[..., None]) + rgb('#66523e') * (0.80 + 0.20 * nd.gaussian_filter(over, 0.6))[..., None] * box[..., None]
            high[r] += box * (0.0006 + 0.0005 * nd.gaussian_filter(over, 0.8))
            high[r] -= 0.0008 * np.exp(-((np.maximum(np.abs(u) / 0.017, np.abs(v) / 0.013) - 1.25) / 0.16) ** 2)
        if side:                                             # the thread that draws the slit together behind
            run = np.exp(-((b - 0.0175) / 0.0011) ** 2) * (np.abs(a) < cut['slit']) * smooth(np.abs((a / 0.0120) % 1 - 0.5), 0.12, 0.20)
            col[r] = col[r] * (1 - 0.85 * run[..., None]) + rgb('#33241a') * 0.85 * run[..., None]
            high[r] -= 0.0006 * run
        low = cut['long'] - b                                 # its hem is going
        gone = smooth(grain(a.shape, (2, 9), seed=99 + side) + 0.5 * slow, 1.1, 1.9) * smooth(low, 0.016, 0.004)
        col[r] = col[r] * (1 - 0.55 * gone[..., None]) + rgb('#3a2b20') * 0.55 * gone[..., None]
        high[r] -= 0.0007 * gone


def used(col, high, x, y, k):
    """Belt and purse: bent white at the holes, black with hands at the thong."""
    r, a, b = place(TAIL, x, y, k)
    t = b / TAIL[1][1]
    for at in (0.150, 0.182, 0.214, 0.246):
        d = np.hypot((a - at) / (1.35 if at == 0.182 else 1.0), (t - 0.5) * 0.029)
        hole = smooth(d, 0.0031, 0.0021)
        col[r] *= (1 - 0.82 * hole - 0.16 * smooth(d, 0.008, 0.003) * (1 - hole))[..., None]
        high[r] -= 0.0012 * hole
    for at in (BELT, TAIL):
        r, a, b = place(at, x, y, k)
        t = np.minimum(b / at[1][1], 1 - b / at[1][1])
        rub = 0.55 * smooth(t, 0.10, 0.02) * smooth(grain(a.shape, (3, 16), seed=111), -0.5, 1.2) + 0.45 * smooth(grain(a.shape, (12, 1.2), seed=112), 1.5, 2.6)
        col[r] = col[r] * (1 - rub[..., None]) + rgb('#94714b') * rub[..., None]
    r, a, b = place(PURSE, x, y, k, 0.008)
    grime = np.clip(smooth(b, 0.050, 0.012) * 0.55 + 0.30 * smooth(grain(a.shape, 11, seed=113), 0.5, 1.8), 0, 0.7)
    col[r] *= (1 - 0.55 * grime)[..., None]
    pale = smooth(b, 0.055, 0.085) * smooth(grain(a.shape, (3, 5), seed=114), 0.6, 1.8)      # what knocks on everything
    col[r] = col[r] * (1 - 0.40 * pale[..., None]) + rgb('#7d5e40') * 0.40 * pale[..., None]


def skin(R, N, W, names, J, here):
    """What very dark skin has that the shared marks leave out: the light goes along its bones as gloss, and it is darker over joints, round the eyes and along the hair. Measures are a grown head's (skin.py)."""
    n = len(R)
    x, y, z = R.T
    more, tint, laid, much, dull = np.zeros(n), np.ones((n, 3)), np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    noise = lambda *q, seed: grain(here.shape, *q, seed=seed)[here]      # noqa: E731
    slow, mid, fine, dot = noise(30, seed=171), noise(7, seed=172), noise(2.2, seed=173), noise(1.0, seed=174)
    on = lambda *q: W[:, [names.index(b) for b in q]].sum(1)      # noqa: E731
    tint *= [0.93, 1.03, 1.11]                                # less red than the photograph: in the shade it burned
    tint *= 1 + (0.045 * slow + 0.028 * mid)[:, None] * [0.8, 1.0, 1.05]
    # the head
    eye = J['eye.L']
    head = smooth(on('head'), 0.4, 0.8) * smooth(z, eye[2] - 0.115, eye[2] - 0.075)
    ball = lambda c, r, d=0.03: np.exp(-(((np.abs(x) - c[0]) / r[0]) ** 2 + ((y - eye[1] - c[1]) / r[1]) ** 2 + ((z - eye[2] - c[2]) / d) ** 2)) * head      # noqa: E731
    socket = ball((0.030, -0.002, 0.0), (0.021, 0.015))
    tint *= 1 - 0.17 * socket[:, None] * [0.85, 1.0, 1.05]
    tint *= 1 + ball((0.043, -0.030, 0.02), (0.017, 0.016))[:, None] * [-0.05, 0.05, 0.06]
    tint *= 1 + ball((0.0, -0.043, 0.04), (0.014, 0.014))[:, None] * [-0.06, 0.05, 0.05]
    tint *= 1 - 0.10 * smooth(np.abs(x), 0.052, 0.070)[:, None] * head[:, None]      # toward the ears and the jaw's corner
    lip = np.exp(-((x / 0.017) ** 2 + ((y - eye[1] + 0.0745) / 0.0038) ** 2) ** 2) * smooth(z, eye[2] + 0.015, eye[2] + 0.025)
    crease = np.maximum(np.sin(x * 2600 + 2 * np.sin(y * 700)), 0) ** 3
    laid += rgb('#7d463e')
    much += 0.42 * lip * (1 - 0.35 * crease)
    more -= 0.00010 * lip * crease
    gloss = 0.05 * head + 0.15 * ball((0.014, 0.043, 0.02), (0.026, 0.017), 0.05) + 0.17 * ball((0.046, -0.017, 0.0), (0.015, 0.011)) + 0.10 * ball((0.0, -0.028, 0.04), (0.006, 0.020)) + 0.20 * lip + 0.07 * ball((0.0, -0.100, 0.02), (0.014, 0.012))
    pore = smooth(dot, 1.3, 2.4)
    open_ = np.clip(ball((0.0, -0.040, 0.04), (0.020, 0.018)) + 0.8 * ball((0.034, -0.040, 0.02), (0.018, 0.020)) + 0.35 * ball((0.0, 0.045, 0.02), (0.045, 0.018), 0.05), 0, 1)
    more -= 0.00007 * pore * open_
    tint *= 1 - 0.09 * (pore * open_)[:, None]
    more += 0.00016 * smooth(noise(1.7, seed=175), 2.5, 3.2) * ball((0.052, -0.080, -0.02), (0.022, 0.026), 0.05)      # where he shaves
    # hands: over every joint of the fingers it is darkest, and the back is darker toward the knuckles
    for s in 'LR':
        hand = on('hand.' + s)
        i = np.flatnonzero(hand > 0.3)
        wrist, K = J['wrist.' + s], [J[f'finger{f}-1.{s}'] for f in (2, 3, 4, 5)]
        ahead = unit((K[1] + K[2]) / 2 - wrist)
        out = unit(np.cross(K[0] - K[3], ahead))
        out = out * -np.sign(out @ (J['finger3-3.' + s] - K[1]))
        back = smooth(N[i] @ out, -0.05, 0.45)
        joint = np.zeros(len(i))
        for f in range(1, 6):
            for j in (1, 2, 3) if f > 1 else (2, 3):
                joint = np.maximum(joint, (0.55 if j == 1 else 1.0) * np.exp(-(np.linalg.norm(R[i] - J[f'finger{f}-{j}.{s}'], axis=1) / 0.0125) ** 4))
        joint *= back * (0.85 + 0.15 * smooth(mid[i], -1, 1))
        tint[i] *= 1 - 0.34 * joint[:, None] * [0.88, 1.0, 1.05]
        dull[i] += 0.05 * joint - 0.06 * back * (1 - joint)
        for f in range(1, 6):                                # the nails: rose under a clear plate, a paler moon and edge, the skin's fold round them
            a, c = J[f'finger{f}-2.{s}'], J[f'finger{f}-3.{s}']
            way = unit(c - a)
            r = R[i] - c
            u = r @ way
            mine = (u > 0.002) & (np.linalg.norm(r - u[:, None] * way, axis=1) < 0.0125)
            if mine.sum() < 50:
                continue
            tip = np.percentile(u[mine], 99.5)
            up = unit(out - way * (out @ way)) if f > 1 else unit(np.mean(N[i][mine & (np.abs(u - tip + 0.007) < 0.003) & (N[i] @ unit(np.cross(way, np.cross(out, way)) + 0.9 * unit(K[3] - K[0]) * -1) > 0.8)], axis=0) if (mine & (N[i] @ unit(np.cross(way, np.cross(out, way)) - 0.9 * unit(K[3] - K[0])) > 0.8)).any() else out)
            side = np.cross(way, up)
            wide = (0.0058, 0.0050, 0.0052, 0.0049, 0.0040)[f - 1]
            long = (0.0074, 0.0062, 0.0066, 0.0063, 0.0051)[f - 1]
            m, w = (u - (tip - long * 1.08)) / long, (r @ side) / wide
            box = (np.abs(np.clip(m, -1.5, 1.5)) ** 2.6 + np.abs(w) ** 3.2) ** (1 / 2.9)
            face = smooth(N[i] @ up, -0.05, 0.25) * mine
            nail = smooth(box, 1.03, 0.94) * face
            fold = np.exp(-((box - 1.08) / 0.09) ** 2) * face
            hue = rgb('#815a4e') * (1 + 0.04 * mid[i])[:, None]
            moon = 0.40 * smooth(np.hypot((m + 1.0) / 0.62, w / 0.75), 1.0, 0.8)[:, None]
            edge = 0.65 * smooth(m, 0.70, 0.84)[:, None]
            hue = hue * (1 - moon) + rgb('#b08c7c') * moon
            hue = hue * (1 - edge) + rgb('#b9a48e') * edge
            laid[i] = laid[i] * (1 - nail)[:, None] + hue * nail[:, None]
            much[i] = np.maximum(much[i] * (1 - nail), 0.86 * nail)
            tint[i] *= 1 - 0.30 * fold[:, None]
            more[i] += 0.00022 * nail - 0.00028 * fold
            dull[i] -= 0.22 * nail
        # the elbow, and the light along the arm
        E, S = J['lowerarm01.' + s], J['upperarm01.' + s]
        point = E + unit(E - (S + wrist) / 2) * 0.030
        dry = np.exp(-(np.linalg.norm(R - point, axis=1) / 0.036) ** 4) * (0.7 + 0.3 * smooth(mid, -1, 1))
        # knee, shin, heel
        A, B = J['lowerleg01.' + s], J['foot.' + s]
        leg = on('thigh.' + s, 'shin.' + s, 'foot.' + s)
        knee = np.exp(-(np.linalg.norm((R - A - [0, 0.005, 0.050]) * [1.0, 0.85, 0.8], axis=1) / 0.040) ** 4) * leg
        heel = np.exp(-(np.linalg.norm(R - B - [0, -0.055, -0.045], axis=1) / 0.034) ** 4) * leg
        dry = np.clip(dry + knee + heel, 0, 1)
        tint *= 1 - 0.20 * dry[:, None] * [0.9, 1.0, 1.05]
        ash = 0.17 * dry * smooth(fine + 0.5 * mid, 0.0, 1.6)      # dry skin goes grey
        laid = laid * (1 - np.clip(ash * 5, 0, 1))[:, None] + rgb('#84736a') * np.clip(ash * 5, 0, 1)[:, None]
        much = np.maximum(much, ash)
        dull += 0.13 * dry
        way = unit(B - A)
        r = R - A
        off = np.linalg.norm(r - (r @ way)[:, None] * way, axis=1)
        gloss = gloss + 0.20 * leg * smooth(N[:, 2], 0.55, 0.95) * smooth(r @ way, 0.06, 0.12) * smooth(r @ way, 0.36, 0.28) * smooth(off, 0.09, 0.05)
        gloss = gloss + 0.07 * on('upperarm.' + s, 'forearm.' + s) * (1 - dry) * smooth(slow, -1.5, 0.5)
    # what his work has done: an old cut across the right forearm and one down the left shin, healed paler and smooth, and road dust to the knee
    def scar(p0, p1, wide, away):
        q = R - p0
        long = np.linalg.norm(p1 - p0)
        to = (p1 - p0) / long
        u = q @ to
        off = np.linalg.norm(q - u[:, None] * to, axis=1) if away is None else np.abs((q - u[:, None] * to) @ away + 0.0018 * np.sin(u * 170))
        near = np.linalg.norm(q - u[:, None] * to, axis=1) < 0.045
        t = u / long
        return np.exp(-(off / (wide * (0.55 + 0.45 * np.sin(np.clip(t, 0, 1) * math.pi)))) ** 2) * smooth(t, -0.02, 0.06) * smooth(t, 1.02, 0.94) * near
    E, H = J['lowerarm01.R'], J['wrist.R']
    arm = unit(H - E)
    up = unit(np.cross(arm, [0, 0, 1.0]))
    cut = scar(E + arm * 0.105 - up * 0.028, E + arm * 0.150 + up * 0.028, 0.0017, unit(np.cross(unit(arm * 0.045 + up * 0.056), np.cross(arm, up)))) * on('forearm.R') * smooth(N @ np.cross(arm, up) * np.sign(np.cross(arm, up)[2]), 0.0, 0.4)
    A, B = J['lowerleg01.L'], J['foot.L']
    way = unit(B - A)
    shin = scar(A + way * 0.150 + [0.012, 0, 0], A + way * 0.215 + [0.004, 0, 0], 0.0022, np.array([1.0, 0, 0])) * on('shin.L') * smooth(N[:, 2], 0.1, 0.5)
    old = np.clip(cut + shin, 0, 1) * (0.8 + 0.2 * smooth(mid, -1, 1))
    laid = laid * (1 - old[:, None]) + rgb('#8a5a4a') * old[:, None]
    much = np.maximum(much, 0.62 * old)
    more += 0.00035 * old
    gloss = gloss + 0.16 * old
    legs = on('shin.L', 'shin.R', 'foot.L', 'foot.R')
    dust = 0.44 * legs * smooth(y, J['lowerleg01.L'][1] - 0.06, J['foot.L'][1] - 0.02) * smooth(mid + 0.7 * slow + 0.3 * fine, -0.9, 1.6)
    laid = laid * (1 - np.clip(dust * 4, 0, 1))[:, None] + rgb('#8d7a62') * np.clip(dust * 4, 0, 1)[:, None]
    much = np.maximum(much, dust)
    dull += 0.30 * dust
    return more, tint, laid, much, dull - gloss * (0.8 + 0.2 * smooth(fine, -1, 1))


def paint(s, col, high, x, y, k):
    edged(col, high, x, y, s, k)
    worn(col, high, x, y, s, k)
    patched(col, high, x, y, s, k)
    hide = rgb('#5a3a22')
    for at, seed in ((BELT, 81), (TAIL, 82)):
        r, a, b = place(at, x, y, k)
        t = b / at[1][1]
        d = np.minimum(t, 1 - t)
        c = hide * (1 + 0.07 * grain(a.shape, 1.0, seed=seed) + 0.09 * grain(a.shape, (5, 40), seed=seed + 5))[..., None]
        line = np.exp(-((d - 0.17) / 0.022) ** 2)
        c = c * (1 - 0.40 * line - 0.30 * smooth(d, 0.10, 0.02))[..., None]
        col[r], high[r] = c, 0.00014 * grain(a.shape, 1.1, seed=seed + 9) - 0.0007 * line
    for at, dye, seed in ((PURSE, '#51361f', 84), (THONG, '#3d2718', 85)):
        r, a, b = place(at, x, y, k, 0.008)
        ray = grain(a.shape, (16, 1.6), seed=seed + 2) * smooth(b, 0.075, 0.015)      # drawn together it creases from the neck down
        col[r] = rgb(dye) * (1 + 0.030 * grain(a.shape, 1.1, seed=seed) + 0.075 * grain(a.shape, 14, seed=seed + 5) - 0.09 * np.maximum(ray, 0))[..., None]
        high[r] = 0.00008 * grain(a.shape, 1.3, seed=seed + 9) - 0.00045 * np.maximum(ray, 0)
    for up in (0.0, 0.07):
        r, a, b = place(((METAL[0][0], METAL[0][1] + up), METAL[1]), x, y, k, 0.004)
        old = smooth(grain(a.shape, (3, 9), seed=89), 0.2, 1.5)[..., None]      # brown where nothing rubs it
        col[r] = (rgb('#93703f') * (1 - 0.62 * old) + rgb('#4a4030') * 0.62 * old) * (1 + 0.05 * grain(a.shape, 1.5, seed=86))[..., None]
        high[r] = 0.00006 * grain(a.shape, 3, seed=88)
    used(col, high, x, y, k)
    return col, high
