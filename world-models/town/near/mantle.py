# His mantle: one oblong of wool, laid round him over the tunic as a philosopher wore it: over the left shoulder and arm, across the back, under the right arm, its upper
# part turned down over the hips, up to the left forearm and over it. It is laid roughly where it goes, and falls into its folds by its own weight.
#   blender --background --factory-startup --python mantle.py -- BODY.npz TUNIC.npz OUT.npz MESH_MM [LOOK.png]
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402

WIDE = float(os.environ.get('WIDE', 1.08))  # metres of it from edge to edge
BEGIN, OFF = 64, 372                        # degrees round him from the front by his left: where it begins, and where it leaves him for the forearm
OVER, HANG = 0.50, 0.52                     # metres of it from there to the forearm's top, and down the other side
# how high its upper edge is, by degrees round
EDGE = [(64, 1.40), (72, 1.46), (84, 1.525), (100, 1.545), (118, 1.50), (140, 1.41), (165, 1.33), (190, 1.26), (225, 1.15), (270, 1.075), (320, 1.050), (360, 1.055), (380, 1.075)]
HEM = 0.30


def smooth(x, a=0.0, b=1.0):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cloth_unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def hull(P, mid, ys, m=120):
    """How far out P reaches at each height and angle: r[height, angle]."""
    a = np.degrees(np.arctan2(P[:, 0] - mid[0], P[:, 2] - mid[1])) % 360
    r = np.hypot(P[:, 0] - mid[0], P[:, 2] - mid[1])
    j, i = np.round((P[:, 1] - ys[0]) / (ys[1] - ys[0])).astype(int), np.round(a / 360 * m).astype(int) % m
    out = np.zeros((len(ys), m))
    ok = (j >= 0) & (j < len(ys))
    for dj in range(-2, 3):
        for di in range(-2, 3):
            np.maximum.at(out, ((j[ok] + dj).clip(0, len(ys) - 1), (i[ok] + di) % m), r[ok])
    for _ in range(3):
        out = (np.roll(out, 1, 1) + 2 * out + np.roll(out, -1, 1)) / 4
    return out


def main(body_, tunic_, out, mm, look=None):
    h = float(mm) / 1000
    b, t = np.load(body_), np.load(tunic_)
    names, W, V = list(b['names']), b['W'], b['V']
    J = dict(zip(b['jnames'], b['J']))
    F = cloth.tris(b['F'])
    share = lambda *who: W[:, [names.index(w) for w in who]].sum(axis=1)      # noqa: E731
    X, rest = t['X'], t['rest']
    skin = np.arange(len(V)) < 13380
    mid = np.array([0.0, float(X[np.abs(X[:, 1] - 1.0) < 0.05][:, 2].mean())])
    ys = np.arange(0.0, 1.62, 0.01)
    sleeve = (np.abs(rest[:, 0]) > 0.27) & (rest[:, 1] > -0.30)
    trunk = np.concatenate([V[skin & (share('upperarm.R', 'forearm.R', 'hand.R', 'upperarm.L', 'forearm.L', 'hand.L', 'head') < 0.4)], X[~sleeve]])
    left = np.concatenate([trunk, V[skin & (share('upperarm.L', 'forearm.L') > 0.5)], X[sleeve & (rest[:, 0] > 0)]])
    outer = lambda H: np.maximum.accumulate(H[::-1], axis=0)[::-1]           # noqa: E731    what hangs from above is as far out as whatever it passed
    A, B = hull(trunk, mid, ys), hull(left, mid, ys)
    print('MID', mid, 'ELBOW', J['lowerarm01.L'].round(3), 'WRIST', J['wrist.L'].round(3), 'SHOULDER', J['upperarm01.L'].round(3))

    nv = round(WIDE / h)
    v = np.arange(nv + 1) * h

    def column(deg):
        """The sheet's points down one column, degrees round him: from its upper edge to its lower."""
        top = float(np.interp(deg, *zip(*EDGE)))
        i = deg / 360 * A.shape[1]
        k = float(smooth(deg, 170, 145)) if deg < 200 else 0.0
        at = lambda H: H[:, int(i) % 120] * (1 - i % 1) + H[:, (int(i) + 1) % 120] * (i % 1)      # noqa: E731
        r = at(A) * (1 - k) + at(B) * k
        r[ys > top] = 0
        r = outer(r[:, None])[:, 0] + float(os.environ.get('LOOSE', 0.014))
        y = np.linspace(top, 0, 400)
        rr = np.interp(y, ys, r)
        rr = np.convolve(np.pad(rr, 6, 'edge'), np.ones(13) / 13, 'valid')
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(rr)))])
        down = float(np.interp(HEM, y[::-1], s[::-1]))
        turned = max(0.0, WIDE - down) * float(smooth(deg, 130, 215))        # what is over is turned down outside
        q = v - turned
        yy, r_ = np.interp(np.abs(q), s, y), np.interp(np.abs(q), s, rr)
        r_ = r_ + np.where(q < 0, 0.014, 0.0) * smooth(np.abs(q), 0, 0.02)
        a = math.radians(deg)
        return np.stack([mid[0] + np.sin(a) * r_, yy, mid[1] + np.cos(a) * r_], 1), turned

    # how far it is round him, at the hips, so that no thread begins stretched
    degs = np.linspace(BEGIN, OFF, 316)
    cols = [column(d) for d in degs]
    C = np.array([c for c, _ in cols])
    k = np.exp(-0.5 * (np.arange(-15, 16) / 6.0) ** 2)      # the bins it was measured in leave no teeth
    pad = np.concatenate([np.repeat(C[:1], 15, 0), C, np.repeat(C[-1:], 15, 0)])
    C = sum(w * pad[i:i + len(C)] for i, w in enumerate(k / k.sum()))
    step = np.linalg.norm(np.diff(C, axis=0), axis=2)
    pace = np.percentile(step, 60, axis=1)
    # more of it than goes round him, most over the shoulder and the back: that is what its folds are made of
    slack = float(os.environ.get('EASE', 1.02)) + float(os.environ.get('SLACK', 0.50)) * smooth(degs, 170, 135) * smooth(degs, 64, 88) + 0.07 * smooth(degs, 285, 310) * smooth(degs, 372, 340)
    far = np.concatenate([[0], np.cumsum(pace * slack[1:])])
    nu = round(far[-1] / h)
    P = np.zeros((nu + 1, nv + 1, 3))
    for i in range(nu + 1):
        k = np.interp(i * h, far, np.arange(len(degs)))
        k0 = min(int(k), len(degs) - 2)
        P[i] = C[k0] * (1 - (k - k0)) + C[k0 + 1] * (k - k0)
    # that much more lies in folds that run down from his shoulder, no two of a width
    q = np.random.default_rng(8)
    turn = np.cumsum(np.concatenate([[0], np.repeat(1 / q.uniform(0.075, 0.150, 60), round(0.10 / h)) * h]))[:nu + 1]
    period = 1 / np.gradient(turn, h)
    near = np.linalg.norm(np.gradient(P, axis=0), axis=2) / h
    near = np.minimum(near, 1)
    deep = np.sqrt(1 - near ** 2) * period[:, None] / 2 * 0.85
    a = np.radians(np.interp(np.arange(nu + 1) * h, far, degs))
    P += ((0.5 - 0.5 * np.cos(2 * math.pi * turn))[:, None] * deep)[..., None] * np.stack([np.sin(a), 0 * a, np.cos(a)], 1)[:, None, :]
    # from him to the forearm and over it, gathered
    E, Wr = J['lowerarm01.L'], J['wrist.L']
    more = round((OVER + HANG) / h)
    along = Wr - E
    aside = np.cross(along, [0, 1.0, 0])
    aside /= np.linalg.norm(aside)
    aside *= np.sign(aside[0])                                # out from him
    last = P[-1]
    q = np.random.default_rng(5)
    n = 9
    tri = lambda x: 2 * np.abs(x - np.floor(x + 0.5)) - 0.5   # noqa: E731
    wave = 1 + 0.35 * (np.interp(v, np.linspace(0, WIDE, 12), q.random(12)) - 0.5)
    phase = np.cumsum(wave) / wave.sum() * n
    lay = 0.92 - 0.62 * (v / WIDE)                            # its upper edge by the wrist, its lower by the elbow
    spot = E + along * lay[:, None]
    base, way = np.zeros((more, nv + 1, 3)), np.zeros((more, 3))
    out_ = np.array([math.sin(math.radians(OFF)), 0, math.cos(math.radians(OFF))])
    for i in range(more):
        u = (i + 1) * h
        if u < OVER:
            k = float(smooth(u / OVER))
            base[i] = last * (1 - k) + (spot - aside * 0.045 + np.array([0, 0.058, 0])) * k
            way[i] = out_ * (1 - k) + np.array([0, 1.0, 0]) * k
        else:
            a = u - OVER
            over = min(a / 0.10, 1.0)
            base[i] = spot + aside * (-0.045 + 0.105 * over) + np.array([0, 0.058 + 0.018 * math.sin(math.pi * over) - max(0.0, a - 0.10), 0])
            way[i] = np.array([0, 1.0, 0]) * (1 - over) + aside * over
    # what is drawn together goes up and down in pleats, as deep as it has to be for no thread to be pressed
    near = np.linalg.norm(np.gradient(base, axis=1), axis=2) / h
    deep = np.sqrt(np.clip(1 - near ** 2, 0, 1)) * (WIDE / n / 2)
    Q = base + (tri(phase)[None] * deep)[..., None] * cloth_unit(way)[:, None, :]
    Q[..., 1] += np.where(np.arange(more) * h < OVER + 0.05, deep.max(axis=1) * 0.5, 0)[:, None] * smooth(np.arange(more) * h, 0.1, OVER)[:, None]
    G = np.concatenate([P, Q])
    nu = len(G) - 1
    ids = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    flat = np.stack(np.meshgrid(np.arange(nu + 1) * h, v, indexing='ij'), -1).reshape(-1, 2)
    flat = np.concatenate([flat, np.zeros((len(flat), 1))], 1)
    links = np.concatenate([np.stack([ids[:-1].ravel(), ids[1:].ravel()], 1), np.stack([ids[:, :-1].ravel(), ids[:, 1:].ravel()], 1)])
    runs = np.concatenate([np.stack([ids[:-2].ravel(), ids[1:-1].ravel(), ids[2:].ravel()], 1), np.stack([ids[:, :-2].ravel(), ids[:, 1:-1].ravel(), ids[:, 2:].ravel()], 1)])
    across = np.concatenate([np.stack([ids[:-1, :-1].ravel(), ids[1:, 1:].ravel()], 1), np.stack([ids[1:, :-1].ravel(), ids[:-1, 1:].ravel()], 1)])
    quads = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], -1).reshape(-1, 4)
    print('MANTLE %.2f by %.2f m' % (nu * h, WIDE), len(flat), 'corners')
    s = cloth.Sheet(G.reshape(-1, 3), flat, links, runs, across, h, weight=0.30, bend=float(os.environ.get('BEND', 4e-5)), skew=1.2e-2)
    Vs = np.concatenate([V, X])
    Fs = np.concatenate([F, cloth.tris(t['quads']) + len(V)])
    # what holds it: the shoulder it lies on and the arm it is thrown over
    first = np.flatnonzero((np.interp(np.arange(nu + 1) * h, far, degs) > 88) & (np.interp(np.arange(nu + 1) * h, far, degs) < 108) & (np.arange(nu + 1) * h < far[-1]))
    hold = ids[first][:, :round(0.035 / h)].ravel()
    ridge = round((far[-1] + OVER) / h) + round(0.03 / h)
    arm = ids[ridge:ridge + round(0.04 / h)].ravel()
    # and the belt, where a turn of it is tucked in at his right side and behind
    tuck = np.concatenate([ids[i - 1:i + 2, j - 1:j + 2].ravel() for d in map(int, os.environ.get('TUCK', '268,290').split(',')) for i in [int(np.interp(d, degs, far) / h)] for j in [round(np.interp(d, degs, [w for _, w in cols]) / h)]])
    pin = np.concatenate([hold, arm, tuck])
    goal = s.X[pin].copy()
    firm = np.concatenate([np.full(len(hold), 0.10), np.full(len(arm), 0.02), np.full(len(tuck), 0.03)])
    pins = lambda f: (pin, goal, firm)                       # noqa: E731
    still = lambda f: (Vs, Fs)                               # noqa: E731
    from_ = os.environ.get('FROM')                           # one that has fallen already: only its turned part is laid again
    if from_:
        s.X = np.load(from_)['X']
    elif os.environ.get('ROUGH') != '1':
        # stiff as felt at first and softer step by step, so that it finds its broad folds before its small ones and is nowhere crushed
        soft = s.aB.copy()
        for stiff, many, damp in ((float(os.environ.get('STIFF', 10)), 30, 0.997), (4, 30, 0.998), (1, 100, 0.9995), (1, 50, 0.996)):
            s.aB = soft / stiff
            s.run(many, still, pins, lift=0.006, mu=0.3 if stiff > 1 else 0.55, say=25, steps=30, damp=damp)
    if os.environ.get('ROUGH') != '1':
        # what is turned down lay partly in what it lies on: that is held still now, and is met from outside as he is
        j0 = np.interp(np.interp(np.arange(len(P)) * h, far, degs), degs, [w for _, w in cols]) / h
        depth = np.full((nu + 1, nv + 1), -1.0)
        depth[:len(P)] = (j0[:, None] - np.arange(nv + 1)) * h
        depth[:len(P)][j0 * h < 0.05] = -1
        tail = np.arange(len(P), min(nu + 1, len(P) + round(0.16 / h)))      # and on into where it is gathered
        depth[tail] = (j0[-1] - np.arange(nv + 1)) * h
        loose = (depth > 0.012).ravel()
        s.w = np.where(loose, s.w, 0.0)
        s.U[:] = 0
        under = quads[~loose[quads].any(1)]
        Vu, Fu = np.concatenate([Vs, s.X]), np.concatenate([Fs, cloth.tris(under) + len(Vs)])
        lift = 0.0065 * smooth(depth.ravel(), 0.006, 0.030)
        lo, hi = s.X[loose].min(0) - 0.05, s.X[loose].max(0) + 0.05
        Fu = Fu[((Vu[Fu] > lo) & (Vu[Fu] < hi)).all(2).any(1)]
        s.run(80, lambda f: (Vu, Fu), None, lift=np.maximum(lift, 0.0005), mu=0.5, say=10, steps=30, damp=0.998, reach=0.022)
        print('TURNED', int(loose.sum()))
    np.savez_compressed(out, X=s.X, rest=flat, quads=quads, ids=ids, h=h)
    if look:
        import show
        show.shots([dict(V=V, F=b['F'], color=(0.62, 0.42, 0.32)), dict(V=X, F=t['quads'], color=(0.72, 0.66, 0.54), rough=0.95), dict(V=s.X, F=quads, color=(0.30, 0.10, 0.055), rough=0.95)], look)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
