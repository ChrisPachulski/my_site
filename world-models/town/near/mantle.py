# His mantle: one oblong of wool, laid round him over the tunic as a philosopher wore it: over the left shoulder and arm, across the back, under the right arm, its upper
# edge gathered into a thick loose roll over the hips, up to the left forearm and over it. It is laid roughly where it goes, and falls into its folds by its own weight.
#   blender --background --factory-startup --python mantle.py -- BODY.npz TUNIC.npz OUT.npz MESH_MM [LOOK.png]
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

import cloth                                                 # noqa: E402

WIDE = float(os.environ.get('WIDE', 1.30))  # metres of it from edge to edge
BEGIN, OFF = 76, 372                        # degrees round him from the front by his left: where it begins, and where it leaves him for the forearm
OVER, HANG = 0.50, 0.52                     # metres of it from there to the forearm's top, and down the other side
# how high its upper edge is, by degrees round
EDGE = [(64, 1.40), (72, 1.46), (84, 1.525), (100, 1.545), (118, 1.50), (140, 1.41), (165, 1.33), (190, 1.26), (225, 1.15), (270, 1.075), (320, 1.050), (360, 1.055), (380, 1.075)]
HEM = 0.36
ROPE, PLEATS = 0.15, 4                      # how deep the gathered part is as it lies, and in how many folds
GREY = [(20, 2.6, 0.95, 45), (-65, 2.6, 0.95, 45), (110, 2.6, 0.95, 45), (200, 2.6, 0.95, 45), (15, 0.9, 1.10, 45), (75, 1.0, 1.15, 45)]      # all round; the roll across his belly; his left arm and what hangs from it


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
        # what is over lies in thick pleats along the upper edge: a loose rope of them
        spare, rope = max(0.0, WIDE - down), ROPE
        long = rope + spare
        part = v / long * PLEATS + 0.10 * np.sin(v / long * 9 + deg / 47)
        wave = 0.5 - 0.5 * np.cos(2 * math.pi * np.clip(part, 0, PLEATS))
        thick = math.sqrt(max(0.0, 1 - (rope / long) ** 2)) * long / PLEATS / 2 * 0.90
        q = np.where(v < long, v * rope / long, v - spare)
        yy, r_ = np.interp(q, s, y), np.interp(q, s, rr)
        r_ = r_ + np.where(v < long, wave * thick, 0)
        turned = 0.0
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
    slack = float(os.environ.get('EASE', 1.02)) + float(os.environ.get('SLACK', 0.50)) * smooth(degs, 170, 135) * smooth(degs, 64, 88) + 0.34 * smooth(degs, 135, 160) * smooth(degs, 275, 245) + 0.07 * smooth(degs, 285, 310) * smooth(degs, 372, 340)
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
    n = 6
    tri = lambda x: 2 * np.abs(x - np.floor(x + 0.5)) - 0.5   # noqa: E731
    wave = 1 + 1.1 * (np.interp(v, np.linspace(0, WIDE, 12), q.random(12)) - 0.5)
    phase = np.cumsum(wave) / wave.sum() * n
    lay = 0.98 - 0.42 * (v / WIDE)                            # its upper edge by the wrist, its lower short of the elbow, where the other fall hangs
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
            a = u - OVER - 0.20 * (v / WIDE - 0.5) * float(smooth(u - OVER, 0, 0.2))      # laid aslant: its edge goes down in steps to a point
            over = np.clip(a / 0.10, 0, 1)
            base[i] = spot + aside * (-0.045 + 0.105 * over)[:, None]
            base[i, :, 1] += 0.058 + 0.018 * np.sin(math.pi * over) - np.maximum(0.0, a - 0.10)
            o = min((u - OVER) / 0.10, 1.0)
            way[i] = np.array([0, 1.0, 0]) * (1 - o) + aside * o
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
    tight = []
    held = []                                                # the hollows of its pleats, where shoulder and belt keep them
    for d in (100, 120, 140, 160, 180, 200, 220, 245, 268, 290, 325):
        i, c = int(np.interp(d, degs, far) / h), column(d)[0]
        gap = np.hypot(c[:, 0] - mid[0], c[:, 2] - mid[1])[:round(0.6 / h)]
        low = [j for j in range(2, len(gap) - 2) if gap[j] == gap[j - 2:j + 3].min() and c[j, 1] > c[0, 1] - ROPE - 0.02]
        held += [ids[i - 1:i + 2, j - 1:j + 2].ravel() for j in low]
        tight += [0.10 if 95 < d < 250 else 0.03] * len(low)
    deg_ = np.interp(np.arange(len(P)) * h, far, degs)
    for i in range(2, len(P) - 2):                           # and the hollows of the long folds behind, where they come out from under the gathers
        if 138 < deg_[i] < 262 and math.floor(turn[i]) != math.floor(turn[i - 1]):
            c = column(deg_[i])[0]
            j = int(np.argmin(np.abs(c[:, 1] - (c[0, 1] - ROPE - 0.05)) + (np.arange(nv + 1) < 2)))
            held.append(ids[i - 1:i + 2, j - 1:j + 2].ravel())
            tight.append(0.10)
    print('HELD', len(held))
    tuck = np.concatenate(held)
    pin = np.concatenate([hold, arm, tuck])
    goal = s.X[pin].copy()
    firm = np.concatenate([np.full(len(hold), 0.10), np.full(len(arm), 0.02), np.repeat(tight, 9)])
    pins = lambda f: (pin, goal, firm)                       # noqa: E731
    still = lambda f: (Vs, Fs)                               # noqa: E731
    from_ = os.environ.get('FROM')                           # one that has fallen already
    if from_:                                                # only looked at again
        s.X = np.load(from_)['X']
    elif os.environ.get('ROUGH') != '1':
        # stiff as felt at first and softer step by step, so that it finds its broad folds before its small ones and is nowhere crushed
        soft = s.aB.copy()
        for stiff, many, damp in ((float(os.environ.get('STIFF', 10)), 30, 0.997), (4, 30, 0.998), (1, 100, 0.9995), (1, 50, 0.996)):
            s.aB = soft / stiff
            s.run(many, still, pins, lift=0.006, mu=0.3 if stiff > 1 else 0.55, say=25, steps=30, damp=damp)
    np.savez_compressed(out, X=s.X, rest=flat, quads=quads, ids=ids, h=h)
    if look:
        import show
        import wear
        show.shots([dict(V=V, F=b['F'], color=(0.36, 0.36, 0.36)), dict(V=X, F=t['quads'], color=(0.42, 0.42, 0.42), rough=0.95), dict(V=wear.eased(s.X, wear.edges(quads), 6), F=quads, color=(0.55, 0.55, 0.55), rough=0.95)], look, GREY)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
