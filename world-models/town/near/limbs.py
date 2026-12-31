# What years have done to a pair of arms and hands, worked out on the body in its rest: the cords from the wrist to the knuckles, the veins, the stacked creases over each joint,
# the folds of the wrist, the loose skin of the elbow, and brown spots. For skin.py; nothing here is one man's own.
import numpy as np

from paint import grain, rgb
from wear import smooth, unit


def along(q, line):
    """How far each spot of a plane is from a bent line, and how far along that line it lies, 0 to 1."""
    line = np.asarray(line, float)
    steps = np.linalg.norm(np.diff(line, axis=0), axis=1)
    best, at = np.full(len(q), 9.0), np.zeros(len(q))
    done = 0.0
    for a, b, long in zip(line, line[1:], steps):
        t = np.clip(((q - a) @ (b - a)) / long ** 2, 0, 1)
        d = np.linalg.norm(q - a - t[:, None] * (b - a), axis=1)
        near = d < best
        best, at = np.where(near, d, best), np.where(near, (done + t * long) / steps.sum(), at)
        done += long
    return best, at


# on the back of a hand: across from the thumb's side to the little finger's, 0 to 1, and from the wrist to the knuckles, 0 to 1; below 0 it is the forearm
VEINS = (((0.36, 0.98), (0.40, 0.74), (0.30, 0.50), (0.12, 0.22), (-0.02, -0.12), (0.05, -0.60), (0.22, -1.2), (0.30, -1.9)),
         ((0.66, 1.00), (0.64, 0.78), (0.52, 0.58), (0.30, 0.50)),
         ((0.66, 0.80), (0.74, 0.55), (0.66, 0.28), (0.72, 0.02), (0.88, -0.35), (0.80, -0.95), (0.55, -1.5)),
         ((0.93, 0.94), (0.86, 0.70), (0.74, 0.55)),
         ((0.52, 0.58), (0.60, 0.42), (0.66, 0.28)))


def limbs(P, N, W, names, J, on, seed=90):
    """For every texel that is on him: how much higher it stands, what its colour is multiplied by, how much it is a spot, and how much less it shines."""
    n = len(P)
    high, tint, spot, dull = np.zeros(n), np.ones((n, 3)), np.zeros(n), np.zeros(n)
    noise = lambda *s, k: grain(on.shape, *s, seed=seed + k)[on]      # noqa: E731
    cloud, fine = noise(26, k=0), noise(5, k=1)
    wander = np.stack([noise(22, k=2), noise(22, k=3)], 1)
    net = [np.exp(-(noise(s, k=4 + i) / 0.22) ** 2) for i, s in enumerate(((2.2, 5.0), (5.0, 2.4), (3.0, 3.0)))]
    freck = 0.8 * smooth(noise(4.6, k=8) + 0.25 * cloud, 1.9, 2.7) + 0.7 * smooth(noise(2.6, k=9) + 0.3 * cloud, 2.0, 2.8)
    for s in ('L', 'R'):
        mine = W[:, [names.index(q + s) for q in ('upperarm.', 'forearm.', 'hand.')]].sum(1)
        i = np.flatnonzero(mine > 0.4)
        p, u = P[i], N[i]
        hand, fore = W[i, names.index('hand.' + s)], W[i, names.index('forearm.' + s)]
        E, wrist, knuckle = J['lowerarm01.' + s], J['wrist.' + s], [J[f'finger{k}-1.{s}'] for k in (2, 3, 4, 5)]
        ahead = unit((knuckle[1] + knuckle[2]) / 2 - wrist)
        out = unit(np.cross(knuckle[0] - knuckle[3], ahead))
        out = out * -np.sign(out @ (J['finger3-3.' + s] - knuckle[1]))      # the fingers bend toward the palm
        side = unit(knuckle[3] - knuckle[0] - ahead * ((knuckle[3] - knuckle[0]) @ ahead))
        across = np.linalg.norm(knuckle[3] - knuckle[0]) * 1.25
        long = np.linalg.norm((knuckle[1] + knuckle[2]) / 2 - wrist)
        # up the forearm the frame goes over into the arm's own
        arm = unit(wrist - E)
        r = p - wrist
        v = np.where(r @ ahead > 0, (r @ ahead) / long, (r @ arm) / long)
        w = (r @ side) / across + 0.5
        back = smooth(u @ out, 0.05, 0.45)
        q = np.stack([w * across, v * long], 1) + wander[i] * [0.0016, 0.0030]
        up = np.zeros(len(i))
        # cords
        for k, K in enumerate(knuckle):
            to = np.array([((K - wrist) @ side / across + 0.5) * across, ((K - wrist) @ ahead)])
            d, t = along(q, [[(0.36 + 0.10 * k) * across, 0.10 * long], to])
            up += 0.00095 * np.exp(-(d / 0.0024) ** 2) * smooth(t, 0.05, 0.35) * smooth(t, 1.05, 0.90) * back
            up += 0.0013 * np.exp(-(np.linalg.norm(p - K, axis=1) / 0.0085) ** 2) * back
        cord = up.copy()
        # veins over them
        blue = np.zeros(len(i))
        for k, line in enumerate(VEINS):
            d, t = along(q, np.array(line) * [across, long])
            wide = 0.0019 + 0.0005 * np.sin(9 * t + k)
            one = np.exp(-(d / wide) ** 2) * back * (0.75 + 0.25 * smooth(cloud[i], -1, 1)) * smooth(v, -2.0, -1.3)
            blue = np.maximum(blue, one)
        up = np.maximum(up, 0.6 * up + 0.00145 * blue)
        # skin too large for what is under it
        loose = back * smooth(v, -0.15, 0.10) * smooth(v, 1.15, 0.95) + 0.15 * fore
        crumple = np.max([m[i] for m in net], axis=0)
        up -= 0.00020 * crumple * np.clip(loose, 0, 1)
        fold = np.zeros(len(i))
        # the joints of the fingers
        red = np.zeros(len(i))
        for f in range(1, 6):
            for j in ((2, 3) if f > 1 else (2, 3)):
                a, b, c = J[f'finger{f}-{j - 1}.{s}'], J[f'finger{f}-{j}.{s}'], J.get(f'finger{f}-{j + 1}.{s}')
                way = unit(b - a) if c is None else unit(unit(b - a) + unit(c - b))
                o = p - b
                x = o @ way + 0.0006 * wander[i, 0]
                near = np.exp(-(np.linalg.norm(o, axis=1) / 0.0115) ** 4) * hand
                top = unit(out - way * (out @ way))
                here = near * smooth(u @ top, 0.0, 0.5)
                big = 1.0 if j == 2 else 0.6
                fold = np.maximum(fold, big * here * np.maximum(0, np.cos(6.283 * x / 0.0024 + 0.9 * np.sin(x * 900))) ** 3 * np.exp(-(x / 0.0050) ** 2))
                fold = np.maximum(fold, 0.8 * near * smooth(u @ top, 0.0, -0.5) * np.exp(-(x / 0.0007) ** 2))      # and one line inside the finger
                up += 0.00070 * big * here * np.exp(-(x / 0.0055) ** 2)
                red = np.maximum(red, here * np.exp(-(x / 0.0070) ** 2))
        # the palm: the line round the thumb, the two across it, and the finer ones
        flat = smooth(u @ -out, 0.15, 0.55) * hand
        wob = wander[i, 1] * 0.0006
        for line, deep in ((((0.02, 0.92), (0.22, 0.80), (0.36, 0.55), (0.40, 0.28), (0.34, 0.06)), 1.0), (((0.02, 0.88), (0.35, 0.72), (0.66, 0.56), (0.92, 0.34)), 0.9), (((1.0, 0.70), (0.72, 0.76), (0.45, 0.86), (0.30, 1.00)), 0.9), (((0.62, 0.72), (0.55, 0.45), (0.50, 0.15)), 0.45)):
            d, t = along(q, np.array(line) * [across, long])
            fold = np.maximum(fold, deep * np.exp(-((d + wob) / 0.0009) ** 2) * flat * smooth(t, 0.0, 0.08) * smooth(t, 1.0, 0.85))
        up -= 0.00016 * crumple * flat
        # inside the wrist two cords, and the thin skin all along the arm
        for at_ in (0.42, 0.56):
            up += 0.0011 * np.exp(-(((w - at_) * across) / 0.0026) ** 2) * smooth(u @ -out, 0.2, 0.7) * smooth(v, -1.0, -0.5) * smooth(v, 0.02, -0.12)
        up -= 0.00007 * crumple * fore
        # the wrist, bent back a little
        x = r @ unit(arm + ahead) + 0.0012 * wander[i, 1]
        for at_, deep in ((-0.010, 0.8), (-0.003, 1.0), (0.0055, 0.7)):
            fold = np.maximum(fold, deep * np.exp(-((x - at_) / 0.00085) ** 2) * smooth(np.abs(w - 0.5), 0.75, 0.45) * (0.6 + 0.4 * smooth(cloud[i], -0.8, 0.6)))
        # the elbow's loose skin
        shoulder = J['upperarm01.' + s]
        point = E + unit(E - (shoulder + wrist) / 2) * 0.030
        o = p - point
        knob = np.exp(-(np.linalg.norm(o, axis=1) / 0.036) ** 4)
        x = o @ unit(wrist - shoulder) + 0.0030 * wander[i, 0]
        fold = np.maximum(fold, 0.9 * knob * np.maximum(0, np.cos(6.283 * x / 0.0060 + 1.3 * fine[i] * 0.4)) ** 5)
        up -= 0.00025 * crumple * knob
        red = np.maximum(red, 0.8 * knob)
        up -= 0.00060 * fold
        # colour
        c = np.ones((len(i), 3))
        c *= 1 - 0.13 * blue[:, None] ** 2 * [1.0, 0.55, 0.42]
        c *= 1 + 0.10 * (cord / 0.0013).clip(0, 1)[:, None] * [1.0, 0.9, 0.8]
        c *= 1 - red[:, None] * [0.06, 0.22, 0.24]
        c *= 1 - 0.17 * fold[:, None] * [0.7, 1.0, 1.1]
        c *= 1 - 0.09 * (crumple * np.clip(loose + knob + 0.5 * flat + 0.2 * fore, 0, 1))[:, None]
        c *= 1 + (0.035 * cloud[i] + 0.022 * fine[i])[:, None] * [0.7, 1.0, 1.1]
        high[i], tint[i], dull[i] = up, c, 0.10 * np.clip(knob + 0.5 * fold, 0, 1)
        sunned = smooth(u @ out, -0.25, 0.4) * smooth(v, 1.1, 0.9) * smooth(mine[i], 0.5, 0.9)
        spot[i] = np.clip(freck[i], 0, 1) * sunned
    return high, tint, spot, dull



# how long and how wide the nail of each toe is, from the great one on, in metres
TOENAILS = ((0.0135, 0.0155), (0.0085, 0.0095), (0.0080, 0.0088), (0.0075, 0.0082), (0.0062, 0.0074))


def feet(P, N, W, names, J, on, seed=140):
    """The same for his feet: the cords from the ankle to each toe, veins, creases over the toes' joints, thick yellow nails, hard skin at the heel."""
    n = len(P)
    high, tint, dull = np.zeros(n), np.ones((n, 3)), np.zeros(n)
    noise = lambda *s, k: grain(on.shape, *s, seed=seed + k)[on]      # noqa: E731
    cloud, fine = noise(26, k=0), noise(5, k=1)
    wander = np.stack([noise(22, k=2), noise(22, k=3)], 1)
    net = [np.exp(-(noise(s, k=4 + i) / 0.22) ** 2) for i, s in enumerate(((2.2, 5.0), (5.0, 2.4), (3.0, 3.0)))]
    Y = np.array([0, 1.0, 0])
    for s in ('L', 'R'):
        i = np.flatnonzero(W[:, names.index('foot.' + s)] > 0.4)
        if not len(i):
            continue
        p, u = P[i], N[i]
        root = [J[f'toe{k}-1.{s}'] for k in range(1, 6)]
        last = [J[f'toe{k}-{2 if k == 1 else 3}.{s}'] for k in range(1, 6)]
        ank = J['foot.' + s]
        ahead = unit((root[2] - ank) * [1, 0, 1])
        side = np.cross(Y, ahead)
        flat = lambda a: np.stack([(a - ank) @ side, (a - ank) @ ahead], -1)      # noqa: E731
        top = smooth(u @ Y, 0.10, 0.55)
        q = flat(p) + wander[i] * [0.0012, 0.0025]
        up, red, blue, fold, nail, rim = [np.zeros(len(i)) for _ in range(6)]
        for k, K in enumerate(root):
            b = flat(K)
            d, t = along(q, np.array([[b[0] * 0.28, 0.030], [b[0] * 0.62, b[1] * 0.55], b]))
            up += (0.0016 if k == 0 else 0.0011) * np.exp(-(d / 0.0030) ** 2) * smooth(t, 0.05, 0.3) * smooth(t, 1.05, 0.85) * top
        across = np.linalg.norm(flat(root[4]) - flat(root[0]))
        far = np.linalg.norm(flat(root[2]))
        way0 = np.sign(flat(root[4])[0] - flat(root[0])[0])
        for line in (((-0.36, 0.95), (-0.20, 0.72), (-0.30, 0.45), (-0.42, 0.15)), ((0.02, 0.90), (0.10, 0.70), (-0.20, 0.72)), ((0.30, 0.92), (0.26, 0.66), (0.36, 0.40), (0.30, 0.10))):
            d, t = along(q, np.array(line) * [across * way0, far])
            blue = np.maximum(blue, np.exp(-(d / 0.0021) ** 2) * top * (0.7 + 0.3 * smooth(cloud[i], -1, 1)))
        up = np.maximum(up, 0.6 * up + 0.0013 * blue)
        crumple = np.max([m[i] for m in net], axis=0)
        up -= 0.00018 * crumple * top
        near = np.stack([along3(p, a, b) for a, b in zip(root, last)], 1)
        mine = near.argmin(1)
        for k in range(5):
            a, b = root[k], last[k]
            d = unit(b - a)
            toe = (mine == k) & (near[:, k] < 0.020)
            for at_ in ((b,) if k == 0 else (J[f'toe{k + 1}-2.{s}'], b)):
                x = (p - at_) @ d + 0.0006 * wander[i, 0]
                here = toe * top * np.exp(-(x / 0.0060) ** 2)
                fold = np.maximum(fold, 0.8 * here * np.maximum(0, np.cos(6.283 * x / 0.0026)) ** 3)
                up += 0.0005 * here
                red = np.maximum(red, 0.8 * here)
            if not toe.any():
                continue
            long, wide = TOENAILS[k]
            x = (p - b) @ d
            tip = np.percentile(x[toe], 99.5)
            across_ = unit(np.cross(Y, d))
            face = unit(np.cross(d, across_))
            z = (p - b) @ across_
            c = np.median(z[toe & (x > tip - long) & (u @ face > 0.6)]) if (toe & (x > tip - long) & (u @ face > 0.6)).any() else 0.0
            e = np.maximum(((np.abs(x - (tip - (0.0015 if k == 0 else 0.0030) - long / 2)) / (long / 2)) ** 4 + (np.abs(z - c) / (wide / 2)) ** 4), 0) ** 0.25
            on_ = toe * smooth(u @ face, 0.0, 0.25)
            nail = np.maximum(nail, on_ * smooth(e, 1.04, 0.94))
            rim = np.maximum(rim, on_ * np.exp(-((e - 1.06) / 0.075) ** 2))
            up += 0.00010 * nail * np.cos(6.283 * (z - c) / 0.0011) * (mine == k)
        fold *= 1 - np.clip(nail + rim, 0, 1)
        up += 0.00045 * nail - 0.00055 * rim - 0.00050 * fold
        heel = smooth((p - ank) @ ahead, -0.015, -0.045) * smooth(p[:, 1] - P[i, 1].min(), 0.040, 0.012)
        up -= 0.0004 * heel * np.max([m[i] for m in net[:1]], axis=0)
        c = np.ones((len(i), 3))
        c *= 1 - 0.14 * blue[:, None] ** 2 * [1.0, 0.55, 0.42]
        c *= 1 - red[:, None] * [0.04, 0.17, 0.20]
        c *= 1 - 0.18 * fold[:, None] * [0.7, 1.0, 1.1]
        c *= 1 - 0.30 * rim[:, None] * [0.75, 1.0, 1.1]
        c *= 1 + nail[:, None] * [0.16, 0.15, 0.04]
        c *= 1 - 0.09 * (crumple * top * (1 - nail))[:, None]
        c *= 1 + (0.05 * cloud[i] + 0.03 * fine[i])[:, None] * [0.7, 1.0, 1.1]
        c *= 1 + 0.10 * heel[:, None] * [1.0, 0.9, 0.7]
        dusty = smooth(p[:, 1] - P[i, 1].min(), 0.030, 0.0) * 0.16 + 0.10 * rim
        c *= 1 - dusty[:, None] * [0.8, 0.95, 1.1]
        high[i], tint[i], dull[i] = up, c, 0.12 * heel - 0.16 * nail
    return high, tint, dull


def along3(p, a, b):
    """How far p is from the line between a and b, carried on past b."""
    d = b - a
    t = np.maximum((p - a) @ d / (d @ d), 0)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1)


BROWN = rgb('#6d452c')
