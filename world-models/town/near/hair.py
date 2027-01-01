# Hair that is not the old man's: each head of it by a style, as guides that near.js grows the single hairs round. All of it is worked out on a grown head at rest (skin.py scales).
#   person.json: "hair": {"style": "short", "colour": "#3a2618", "grey": 0, "beard": "stubble", "arms": 1, "line": 0}
#   style  short, tied (long, drawn back into a knot), curly, covered (what a veil or a hood leaves to be seen), bald (short from ear to ear round the back, nothing over it), woolly (cropped close, each hair a small coil), none
#   ring   of a bald one: how much higher his hair reaches than most, in metres; colour and grey as for all: "#cfc8bb" is white, and grey then says how many hairs are dark still
#   curl   of curly hair, how wide a curl is, in metres, 0.017 if it is not said; long: how often it goes round, 1 as most (of short hair: how long it was cut); lock: how wide the band of hairs is, in metres
#   grey   draws that share of the hairs darker, not lighter: for grey hair it is the colour that is grey            temples   0 to 1, how grey it is first over and before the ears, lighter locks: not with a full beard
#   ears   true: the skull round the ears has the tone of cropped hair. Without it an oval round each ear is left as bare skin, with a hard edge, which shows under dark short hair from 0.5 m; for who is made new, and not
#   the standing rule only because those who are signed would come out otherwise
#   part   where the parting is, in metres to their left of the middle, or null for none           bulk   how far it stands off the skull, 1 as most
#   A lock of short or tied hair is followed over a surface that stands off the skull, and sent as several guides one after another; each has a level, how deep in the hair it lies (1 to 3), and the last
#   of a lock says so, for it ends in a point.
#   edge   0 to 1, how fine it begins along the brow: narrower locks, shorter and lighter down; 0 if it is not said       away   how many single hairs have got away, 1 as most
#   hairs  how many to a lock, and fat: how thick each is, in millimetres, if not as the style has them: fewer and thicker take less to draw
#   brows  how thick they are, 1 as most           tilt   how much higher their outer ends are than most, in metres; or two numbers, [-0.005, 0]: how much higher all of it sits, and the outer ends besides
#   beard  none, stubble, full (short, with its moustache); the old man's is his own, in skin.py; beard_long: how long a full one is at the chin, in metres, 0.022 if it is not said; beard_thick: how many locks it has, 1 as most; beard_square: true if it is cut level below the chin; beard_edge: 0 to 1, how far its upper edge on the cheek thins out over 18 mm, into fewer and shorter locks and single hairs, on a line uneven by some millimetres: 0 if it is not said, and then it begins on one line; the paint under it is own.py's          line   how much higher the brow is than most, in metres
import numpy as np
from scipy.spatial import cKDTree

import wear
from wear import smooth, unit

# What grows round a guide of each sort, as GROWN in near.js has it for the old man: beard, moustache, head, brows, lashes, arms.
LASHES = dict(flat=0, hairs=2, steps=3, wide=1.0, long=[0.70, 1.10], fat=0.07, wave=0.0, tone=[0.03, 0.22], odd=0)
ARMS = dict(flat=0, hairs=3, steps=2, wide=1.6, long=[0.55, 1.15], fat=0.045, wave=0.050, tone=[0.25, 0.65], odd=0)
STUBBLE = dict(flat=0, hairs=7, steps=1, wide=2.6, long=[0.5, 1.2], fat=0.09, wave=0.0, tone=[0.10, 0.55], odd=0)
# A short full beard: dark at its roots, thin hairs over them that bend, and its moustache.
BEARD = dict(flat=1, hairs=12, steps=2, wide=1.90, long=[0.60, 1.25], fat=0.115, wave=0.070, tone=[0.22, 0.85], odd=0, stray=0.60)
LIP = dict(flat=1, hairs=11, steps=2, wide=1.60, long=[0.70, 1.15], fat=0.120, wave=0.035, tone=[0.20, 0.75], odd=0, stray=0.40)
LOOSE = dict(flat=0, hairs=2, steps=5, wide=1.0, long=[0.75, 1.10], fat=0.050, wave=0.030, tone=[0.35, 0.95], odd=0, stray=0.5)      # single hairs that have got away
HEADS = {
    'short': dict(flat=1, hairs=11, steps=3, wide=1.25, long=[0.85, 1.12], fat=0.075, wave=0.020, tone=[0.22, 0.85], odd=0, stray=0.30),
    'tied': dict(flat=1, hairs=6, steps=3, wide=1.20, long=[1.0, 1.12], fat=0.088, wave=0.010, tone=[0.20, 0.90], odd=0, stray=0.14),
    'bald': dict(flat=1, hairs=10, steps=3, wide=1.65, long=[0.60, 1.35], fat=0.070, wave=0.055, tone=[0.50, 1.0], odd=0, stray=0.65),
    'woolly': dict(flat=0, hairs=9, steps=4, wide=1.7, long=[0.60, 1.10], fat=0.165, wave=0.42, tone=[0.08, 0.60], odd=0, stray=0.9),
    'curly': dict(flat=2, hairs=5, steps=4, wide=1.15, long=[0.97, 1.08], fat=0.085, wave=0.012, tone=[0.15, 0.85], odd=0, stray=0.10),
}
HEADS['covered'] = HEADS['tied']
UNDER = dict(flat=1, hairs=0, steps=1, wide=1.0, long=[1, 1], fat=0.08, wave=0.0, tone=[0.2, 0.5], odd=0)      # what is dark between curls


def table(who):
    how = who.get('hair', {})
    grey = how.get('grey', 0)
    head = dict(HEADS.get(how.get('style', 'short'), HEADS['short']))
    head['odd'], head['stray'] = grey, head['stray'] * how.get('away', 1.0)
    head.update({q: how[q] for q in ('hairs', 'fat') if q in how})
    brow = dict(flat=0, hairs=8, steps=2, wide=1.9, long=[0.55, 1.05], fat=0.055, wave=0.020, tone=[0.12, 0.50], odd=grey, stray=0.5)
    own = [dict(BEARD, odd=grey * 2.5), dict(LIP, odd=grey)] if how.get('beard') == 'full' else [STUBBLE, STUBBLE]      # it greys before the head does
    if how.get('beard_square'):
        own[0]['long'] = [0.80, 1.08]                         # cut, so no hair far past its neighbours
    edge = how.get('edge', 0)
    single = dict(LOOSE, odd=grey, fat=0.050 * (1 - 0.40 * edge), tone=[0.35 + 0.15 * edge, 0.95 + 0.05 * edge]) if edge else dict(LOOSE, odd=grey)
    if how.get('temples'):                                    # the moustache's row is free where nobody has a full beard: a tone over 1 is lighter than the lightest dye, and the odd ones keep the head's own
        if how.get('beard') == 'full':
            raise SystemExit('Error: "temples" and a full beard want the same row of the table')
        own[1] = dict(head, flat=0, hairs=head['hairs'] + 5, tone=[1.45, 1.95], odd=round(1 - how['temples'], 3))      # no broad dark lock under them
    return [*own, head, brow, LASHES, ARMS, single, UNDER]


def dyes(who):
    """Its darkest, its own and its lightest colour, in the light's own numbers."""
    h = who.get('hair', {}).get('colour', '#3a2618')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
    light = c * 1.55 + 0.025
    if who.get('hair', {}).get('temples'):                    # as much lighter, but without its hue: the temples' tone goes on that way past the lightest, to grey
        light = c + np.array([0.085, 0.088, 0.088])
    return [np.round(q, 4).tolist() for q in (c * 0.28, c, np.minimum(light, 0.9))]


def scalp(x, y, z, m, line=0.0):
    """Where hair grows on a head that has it all, 0 to 1."""
    ear, eye = m['ear'], m['eye']
    ax = np.abs(x)
    front = smooth(z, ear[2] + 0.018, ear[2] + 0.062)
    brow = eye[1] + 0.060 + line - 0.010 * smooth(ax, 0.015, 0.045) + 0.004 * np.sin(ax * 210)
    side = np.where(z > ear[2] + 0.004, ear[1] - 0.004, ear[1] - 0.004 - 0.046 * smooth(z, ear[2] + 0.002, ear[2] - 0.045))
    edge = side * (1 - front) + brow * front
    k = smooth(y + 0.0035 * np.sin(x * 900) * np.sin(z * 1100 + x * 300), edge - 0.004, edge + 0.013) * smooth(z, ear[2] + 0.120, ear[2] + 0.112)
    pinna = (((ax - ear[0]) / 0.014) ** 2 < 1) & (((y - ear[1]) / 0.037) ** 2 + ((z - ear[2]) / 0.025) ** 2 < 1)
    return k * ~pinna


def skulled(x, y, z, m, line=0.0):
    """scalp()'s hair on the skull beside and behind the ears too, where that leaves out a whole oval, 0 to 1; the ears themselves, which stand off the skull, have none."""
    ear, ax, out = m['ear'], np.abs(x), np.zeros(len(x))
    r = np.sqrt(((y - ear[1]) / 0.037) ** 2 + ((z - ear[2]) / 0.025) ** 2)
    flat = np.c_[np.ones(len(x)), y - ear[1], z - ear[2], (y - ear[1]) ** 2, (z - ear[2]) ** 2]
    for side in (-1, 1):                                      # the skull goes on under the ear as it lies round it
        mine = (np.sign(x) == side) & (ax > ear[0] - 0.022)
        ring = mine & (r > 1.05) & (r < 1.4) & (z < ear[2] + 0.020)
        if ring.sum() > 50:
            out = np.maximum(out, mine * (r < 1.25) * smooth(ax - flat @ np.linalg.lstsq(flat[ring], ax[ring], rcond=None)[0], 0.0050, 0.0025))
    return out * scalp(np.full(len(x), 0.03), y, z, m, line)      # as far before the ear as it may be, so that nothing is left out


def browed(x, y, z, m, thickly=1.0, tilt=0.0):
    """The brows, 0 to 1: on the edge of the bone, wherever this face has it (skin.py, ridge), a little above it in their outer half."""
    eye, ax = m['eye'], np.abs(x)
    all_, tilt = tilt if isinstance(tilt, (list, tuple)) else (0.0, tilt)      # two numbers: how much higher all of it sits, and its outer end besides
    t = np.clip((ax - 0.012) / 0.036, 0, 1)
    arch = eye[1] + np.interp(ax, *m['brow']) + 0.0012 + all_ + t * (0.0075 - 0.0068 * t ** 2 + tilt)      # lowest at its inner end, highest two thirds out
    return np.exp(-((y - arch) / (0.0022 + 0.0010 * thickly) / (1.1 - 0.45 * t)) ** 2) * smooth(ax, 0.009, 0.014) * smooth(ax, 0.050, 0.045) * (z > eye[2] - 0.02)


def parting(z, m, at=0.0):
    """Where across the head the parting runs, and how much there is of one: from the brow to a little behind the crown."""
    return at + 0.0035 * np.sin((z - m['crown'][2]) * 55), smooth(z, m['crown'][2] - 0.030, m['crown'][2] - 0.010)


def ringed(x, y, z, m, how):
    """What a bald man still has, 0 to 1: a ring from before one ear round the back to the other, its upper edge lost little by little, higher behind, no two sides alike."""
    ear, eye = m['ear'], m['eye']
    top = eye[1] + 0.029 + how.get('ring', 0.0) + 0.013 * smooth(z, ear[2] - 0.020, ear[2] - 0.090) + 0.0045 * np.sin(z * 95 + np.sign(x) * 1.3) + 0.0030 * np.sin(x * 140 + 2)
    top = top + 0.0050 * np.sin(z * 310 + x * 90) * np.sin(x * 260 + 1)
    return smooth(y, top + 0.024, top - 0.020) * smooth(z, ear[2] + 0.046, ear[2] + 0.018)


def unparted(x, y, z, m, how):
    """1 where the skin has hair over it, less along the parting, where it is seen, and nothing on a bald crown."""
    if how.get('style') == 'bald':
        return ringed(x, y, z, m, how)
    if how.get('style') not in ('tied', 'covered') and how.get('part') is None:
        return 1.0
    at, much = parting(z, m, how.get('part', 0.004))
    return 1 - 0.80 * much * smooth(np.abs(x - at), 0.0024, 0.0010) * (y > m['ear'][1] + 0.05)


def jaw(x, y, z, m):
    """Where a beard would grow, for stubble and its shade: softer edged than one that is kept."""
    from skin import beard
    return beard(x, y, z, m)


def scattered(R, F, m, q, many=70000):
    T = wear.tris(F)
    T = T[(R[T][..., 1] > m['chin'][1] - 0.06).all(1)]
    A = np.linalg.norm(np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]), axis=1)
    t = T[q.choice(len(T), many, p=A / A.sum())]
    w = q.dirichlet([1, 1, 1], many)
    NR = wear.normals(R[:13380], wear.tris(F))
    return (R[t] * w[..., None]).sum(1), unit((NR[t] * w[..., None]).sum(1))


def even(P, d, n, q):
    """n of the spots where d is, as far from one another as they come."""
    i = np.flatnonzero(d > q.random(len(d)) * 0.9 + 0.05)
    if len(i) > 24 * n:
        i = q.choice(i, 24 * n, replace=False)
    pick, far = [i[0]], np.linalg.norm(P[i] - P[i[0]], axis=1)
    for _ in range(min(n, len(i)) - 1):
        j = far.argmax()
        pick.append(i[j])
        far = np.minimum(far, np.linalg.norm(P[i] - P[i[j]], axis=1))
    return np.array(pick)


def combed(P, D, m, how, q, put):
    """Hair that lies: each lock followed from its root over a surface that stands off the skull, to the knot, or as long as it was cut."""
    style, line, bulk = how.get('style', 'short'), how.get('line', 0.0), how.get('bulk', 1.0)
    tied, edge, away = style in ('tied', 'covered'), how.get('edge', 0.0), how.get('away', 1.0)
    part = how.get('part', 0.004 if tied else None)
    ear, eye, crown = m['ear'], m['eye'], m['crown']
    x, y, z = P.T
    ax = np.abs(x)
    d = scalp(x, y, z, m, line)
    pinna = ((ax - ear[0]) / 0.024 > -1) & (((y - ear[1]) / 0.040) ** 2 + ((z - ear[2]) / 0.028) ** 2 < 1)      # the skull goes on under the ear
    bone, B = P[~pinna], D[~pinna]
    skull, bare = cKDTree(bone), cKDTree(P[(d < 0.5) & ~pinna])

    def foot(p):
        far, i = skull.query(p, k=10)
        w = 1 / (far + 0.003) ** 2
        w = w / w.sum(1, keepdims=True)
        s, n = (bone[i] * w[..., None]).sum(1), unit((B[i] * w[..., None]).sum(1))
        return p - n * ((p - s) * n).sum(1, keepdims=True), n
    knot, out_ = foot(np.array([[0.0, ear[1] + how.get('knot', 0.012), ear[2] - 0.13]]))
    knot, out_ = knot[0], out_[0]
    whorl, wn = foot(np.array([[-0.014, crown[1] - 0.012, crown[2] - 0.050]]))
    whorl, wn = whorl[0], wn[0]
    bands = q.uniform(-1, 1, (70, 3)) * [0.09, 0.09, 0.10] + [0, crown[1] - 0.07, crown[2]]
    of = cKDTree(bands)
    tall, phase = q.uniform(0.55, 1.20, 70), q.uniform(0, 2 * np.pi, 70)

    def beside(f):
        """How far f is to its left of the parting, and how much of a parting there is."""
        if part is None:
            return np.full(len(f), 1.0), np.zeros(len(f))
        at, much = parting(f[:, 2], m, part)
        return f[:, 0] - at, much * smooth(f[:, 1], ear[1] + 0.03, ear[1] + 0.06)

    def stands(f):
        """How far the hair's outside is from the skull there."""
        dx, much = beside(f)
        over = 0.0165 * smooth(f[:, 1], ear[1] + 0.01, crown[1] - 0.02) + 0.0090 * (1 - smooth(f[:, 1], ear[1] + 0.01, crown[1] - 0.02))
        h = over * bulk * (0.55 if style == 'covered' else 1.0) * (0.10 + 0.90 * smooth(bare.query(f)[0], 0.0, 0.030)) if tied else over * bulk
        if tied:
            h = h * (1 - 0.35 * smooth(np.linalg.norm(f - knot, axis=1), 0.07, 0.03))
        return h * (1 - much * (0.35 * smooth(np.abs(dx), 0.007, 0.001)))

    def flow(f, n, own):
        if tied:
            dx, much = beside(f)
            side = np.where(dx >= 0, 1.0, -1.0)
            aim = unit(knot - f) + np.stack([side * 1.15 * much * np.exp(-np.abs(dx) / 0.045), -0.25 * much, 0 * dx], 1)
            return unit(aim - n * (aim * n).sum(1, keepdims=True))
        away = f - whorl
        near = np.exp(-np.linalg.norm(away, axis=1) / 0.03)[:, None]
        aim = unit(away) + np.cross(wn, unit(away)) * (0.25 + 0.8 * near) + own * 0.35 + np.array([0, -0.55, 0]) * smooth(f[:, 1], crown[1] - 0.01, ear[1] + 0.03)[:, None]
        brow = smooth(f[:, 2], eye[2] - 0.035, eye[2] - 0.010)[:, None]      # over the brow it is swept to one side
        aim = aim + brow * [how.get('sweep', 0.45), -0.30, 0]
        return unit(aim - n * (aim * n).sum(1, keepdims=True))

    def followed(root, long, share, step=0.005):
        """The lock's points: (points, ways out of the skull, how many of them there are). share: how high in the hair it lies, 0 to 1."""
        f, n = foot(root)
        k = len(f)
        b = of.query(f)[1]
        own = q.standard_normal((k, 3))
        dx, much = beside(f)
        risen = 0.80 * much * smooth(np.abs(dx), 0.030, 0.008) if tied else 0.0      # beside the parting it stands up at once, or there is a valley there
        most = int(long.max() / step) + 1
        path, ups, gone, count = np.zeros((k, most, 3)), np.zeros((k, most, 3)), np.zeros(k, bool), np.full(k, most)
        for i in range(most):
            s = i * step
            up = stands(f) * share * tall[b] * np.maximum(smooth(s, -0.004, 0.022 if tied else 0.034), risen) + 0.0008
            way = flow(f, n, own)
            wave = how.get('wave', 1.0) * (0.0036 * np.sin(2 * np.pi * s / 0.075 + phase[b]) + 0.0014 * np.sin(2 * np.pi * s / 0.031 + own[:, 0] * 2)) * smooth(s, 0.0, 0.03) if tied else 0.0022 * np.sin(2 * np.pi * s / 0.045 + phase[b])
            path[:, i], ups[:, i] = f + n * up[:, None] + np.cross(n, way) * wave[:, None], n
            end = s >= long
            if tied:
                end |= np.linalg.norm(f - knot, axis=1) < 0.020
            else:                                             # no lock hangs in the eyes or over the ears' holes
                end |= (f[:, 2] > ear[2] + 0.045) & (f[:, 1] < eye[1] + 0.030 + 0.013 * own[:, 1].clip(-1, 1.6) + 0.010 * np.sin(phase[b])) | (np.abs(f[:, 2] - ear[2]) < 0.034) & (f[:, 1] < ear[1] + 0.018 + 0.006 * own[:, 1]) | (f[:, 1] < ear[1] - 0.060 + 0.008 * own[:, 1])
            new = end & ~gone
            count[new] = i + 1
            gone |= end
            if gone.all():
                break
            f, n = foot(f + way * step)
        return path, ups, count

    def told(path, ups, count, wide, level, span, sort=2, lap=0.35, coil=False):
        """Points of a lock as guides, one after another; dark where they go in under the knot."""
        rows = [[] for _ in range(7)]
        for j in range(len(path)):
            last = count[j] - 1
            i = 0
            while i < last:
                e = min(i + span, last)
                if last - e < span * 0.45:
                    e = last
                if e - i < 2:
                    break
                a, b, c, u = path[j, i], path[j, (i + e) // 2], path[j, e], unit(ups[j, i:e + 1].mean(0))
                thin = 1 - 0.55 * smooth(i / max(last, 1), 0.55, 1.0) if not tied else 1.0
                for r_, v in zip(rows, (a, 2 * b - (a + c) / 2, c, u, unit(np.cross(u, c - a)), wide[j] * thin, sort + 8 * (min(level[j], 1) if sort == 2 and tied and np.linalg.norm(c - knot) < 0.046 and not coil else level[j] if np.ndim(level[j]) == 0 else level[j][(i + e) // 2]) + 32 * (e == last))):
                    r_.append(v)
                i = e if e == last else i + max(1, int(span * (1 - lap)))
        if rows[0]:
            put(*[np.array(r_) for r_ in rows])
        return len(rows[0])

    def loose(root, way, up, long, bow):
        """Single hairs: from root along way, bowed toward up."""
        mid = root + unit(way + up * bow[:, None]) * long[:, None] * 0.55
        tip = root + way * long[:, None]
        put(root, mid, tip, up, unit(np.cross(up, way) + 1e-6), 0.0030, 6)
    rim = d * (1 - scalp(x, y - 0.012, z, m, line)) * (z > ear[2] - 0.02) * (y > ear[1] - 0.01) + d * (1 - scalp(x, y - 0.010, z, m, line)) * (z <= ear[2] - 0.02)
    many = {}
    if tied:
        front = d * smooth(bare.query(P)[0], 0.060, 0.045) * smooth(z, ear[2] - 0.01, ear[2] + 0.01) if style == 'covered' else d
        inner = d * (bare.query(P)[0] > 0.009)                # what lies under begins further in, or its dark ends show along the brow
        roots = [(even(P, rim * (front > 0), 105, q), 1.0, 3), (even(P, inner * (front > 0), 60, q), 0.70, 2), (even(P, front * (inner > 0), 80, q), 0.55, 1), (even(P, front, 60, q), 0.95, 3)]
        if part is not None:
            dx, much = beside(P)
            roots.append((even(P, d * much * (np.abs(dx) < 0.007) * (front > 0), 50, q), 1.0, 3))
        for c, share, level in roots:
            k = len(c)
            path, ups, count = followed(P[c], np.full(k, 0.050 if style == 'covered' else 0.30), q.uniform(share - 0.16, share, k))
            level = np.where(q.random(k) < 0.25, max(1, level - 1), level)
            many[len(many)] = told(path, ups, count, q.uniform(0.0120, 0.0185, k) * (1 - 0.50 * edge * smooth(bare.query(P[c])[0], 0.016, 0.004)), level, 11, lap=0.30)
    else:
        cut = how.get('long', 1.0)
        for n_, share, level in ((230, 0.45, 1), (260, 0.75, 2), (330, 1.0, 3)):
            c = np.concatenate([even(P, d, n_, q), even(P, rim, n_ // 5, q)])
            if how.get('beard_thick', 1.0) > 1:               # what such a beard takes to draw comes off the back of the head, from under the rest
                c = c[~((P[c][:, 2] < ear[2] - 0.02) & (np.arange(len(c)) % 2 == 1) & (level < 3))]
            k = len(c)
            top = smooth(P[c][:, 1], ear[1] + 0.03, crown[1] - 0.03)
            path, ups, count = followed(P[c], cut * (0.034 + 0.042 * top) * q.uniform(0.75, 1.2, k), q.uniform(share - 0.2, share, k))
            many[level] = told(path, ups, count, q.uniform(0.0090, 0.0150, k), np.where(q.random(k) < 0.25, max(1, level - 1), level), 9)
    # a down of fine hairs along its line, and those that have got away
    c = even(P, np.exp(-((d - 0.35) / 0.25) ** 2) * (d > 0.02) * (z > ear[2] - 0.03), int(170 * (1 + 0.6 * edge)), q)
    w = flow(P[c], D[c], q.standard_normal((len(c), 3)))
    loose(P[c] - D[c] * 0.0003, unit(w + 0.35 * q.standard_normal((len(c), 3)) * [1, 1, 0.3]), D[c], q.uniform(0.006, 0.016, len(c)) * (1 - 0.40 * edge), q.uniform(0.1, 0.4, len(c)))
    c = even(P, d, max(1, round((90 if style != 'covered' else 30) * away)), q)
    up = stands(P[c])
    w = flow(P[c], D[c], q.standard_normal((len(c), 3)))
    loose(P[c] + D[c] * (up * 0.85)[:, None], unit(w + 0.25 * D[c] + 0.30 * q.standard_normal((len(c), 3))), D[c], q.uniform(0.025, 0.055, len(c)), q.uniform(0.15, 0.45, len(c)))
    if tied:
        for lo, hi, zs, n_, long in ((0.000, 0.045, (0.012, 0.045), 26, (0.045, 0.085)), (-0.058, -0.030, (-0.075, -0.030), 30 if style == 'tied' else 0, (0.020, 0.045))):
            n_ = round(n_ * away)
            on = np.exp(-((d - 0.5) / 0.35) ** 2) * (y > ear[1] + lo) * (y < ear[1] + hi) * (z > ear[2] + zs[0]) * (z < ear[2] + zs[1]) * (ax > 0.03)
            if not n_ or not (on > 0.05).any():
                continue
            c = even(P, on, n_, q)
            k = len(c)
            side = np.sign(P[c][:, :1])
            w = unit(np.c_[side * 0.10, np.full((k, 1), -1.0), q.uniform(-0.15, 0.30, (k, 1))] + 0.12 * q.standard_normal((k, 3)))
            loose(P[c], w, D[c], q.uniform(*long, k), q.uniform(0.15, 0.55, k))
    if style == 'tied':                                       # the knot: a rope of it turned round itself and laid in a coil
        u = unit(np.cross(out_, [0, 1.0, 0]))
        v = np.cross(out_, u)
        th = np.linspace(0.3, 0.3 + 2 * np.pi * 2.5, 88)
        t = np.linspace(0, 1, 88)
        big = how.get('big', 1.0) * (0.85 + 0.15 * bulk)
        r = big * (0.0315 - 0.0265 * t + 0.0022 * (1 - t) * np.sin(2.3 * th + 1))
        ring = np.outer(np.cos(th), u) + np.outer(np.sin(th), v)
        core = knot + out_ * 0.019 + ring * r[:, None] + np.outer(big * (0.004 + 0.014 * t ** 1.5 + 0.002 * np.sin(1.7 * th)), out_)
        fat = big * (0.0150 - 0.0060 * t) * (1 + 0.14 * np.sin(3.1 * th))
        k = 30
        ph = np.arange(k) / k * 2 * np.pi
        path, ups, lies = np.zeros((k, 88, 3)), np.zeros((k, 88, 3)), np.zeros((k, 88), int)
        for j in range(k):
            a = ph[j] + 3.4 * t * 2.5 + 0.12 * np.sin(5 * th + j)
            e = ring * np.cos(a)[:, None] + np.outer(np.sin(a), out_)
            path[j], ups[j] = core + e * (fat * (0.93 + 0.12 * q.random()))[:, None], e
            lies[j] = np.select([t > 0.84, np.sin(a) > 0.35, np.sin(a) > -0.15], [1, 3, 2], 1)      # dark where one turn goes down beside the next, and at its end in the middle
        many['knot'] = told(path, ups, np.full(k, 88), q.uniform(0.0070, 0.0105, k), lies, 9, lap=0.4, coil=True)
        turn = np.arange(14) / 14 * np.pi
        way = np.outer(np.cos(turn), u) + np.outer(np.sin(turn), v)      # and dark hair under its middle, or the head shows through
        o = np.tile(out_, (14, 1))
        put(knot - way * 0.026 * big + o * 0.006, knot + o * 0.022 * big, knot + way * 0.026 * big + o * 0.006, o, unit(np.cross(o, way)), 0.0120, 2 + 8 + 32)
        c = q.integers(0, k, 26)
        i = q.integers(4, 78, 26)
        loose(path[c, i], unit(np.gradient(core, axis=0)[i] * 60 + ups[c, i] * 0.7 + 0.5 * q.standard_normal((26, 3))), ups[c, i], q.uniform(0.012, 0.032, 26), q.uniform(0.1, 0.5, 26))
    print('COMBED', style, many)


def kept(x, y, z, m):
    """Where a beard that is kept short grows: not down the neck, but to a finger under the jaw, thinning out."""
    chin, ear, mouth = m['chin'], m['ear'], m['mouth']
    under = chin[1] - 0.013 + 0.043 * smooth(z, mouth[2] - 0.022, ear[2] + 0.012)
    return jaw(x, y, z, m) * smooth(y, under - 0.011, under + 0.009)


def shaded(x, y, z, m):
    """How much darker the skin is under such a beard, 0 to 1: most at the chin, little on the cheek, and lost upward over two fingers, so that the hairs make its edge and not the paint."""
    chin, ear, mouth = m['chin'], m['ear'], m['mouth']
    lip = (y > mouth[1] + 0.002) & (np.abs(x) < 0.036) & (z > mouth[2] - 0.035)
    grown = kept(x, y, z, m)
    up = [kept(x, y + h, z, m) * ~((y + h > mouth[1] + 0.002) & (np.abs(x) < 0.036) & (z > mouth[2] - 0.035)) for h in (0.006, 0.012, 0.018, 0.024)]
    fore = smooth(z, ear[2] + 0.030, mouth[2] - 0.012) * smooth(y, mouth[1] + 0.004, chin[1] + 0.006)
    deep = (grown + sum(up)) / 5
    return np.where(lip, 0.42 * grown, grown * np.maximum(deep * 0.55, 0.80 * fore))


def bearded(P, D, m, how, q, put):
    """A short full beard: down and back on the cheek, down and forward at the chin, longest there, thin and short along its edges; the moustache out from under the nose and down into it."""
    x, y, z = P.T
    ear, mouth, nose, chin = m['ear'], m['mouth'], m['nose'], m['chin']
    ax, much = np.abs(x), kept(x, y, z, m)
    lip = (y > mouth[1] + 0.002) & (ax < 0.036) & (z > mouth[2] - 0.035)
    longest = how.get('beard_long', 0.022)
    tangent = lambda v, n: unit(v - n * (v * n).sum(1, keepdims=True))      # noqa: E731
    many, square = how.get('beard_thick', 1.0), how.get('beard_square', False)
    d = much * ~lip
    cheek = d * (1 - smooth(y, mouth[1] + 0.004, chin[1] + 0.006) * smooth(z, ear[2] + 0.030, mouth[2] - 0.012))      # short there, so more of them
    c = np.concatenate([even(P, np.where(d > 0.45, 1.0, 0), round(265 * many), q), even(P, np.where(cheek > 0.55, 1.0, 0), round(115 * many), q), even(P, d * (d < 0.75), 75, q)])
    edge, thin = how.get('beard_edge', 0), None
    if edge:                                                  # how deep each spot lies under the line on the cheek: beside the mouth and under the lip there is none
        deep = 0.002 * np.cumprod([kept(x, y + h, z, m) > 0.5 for h in np.arange(0, 0.026, 0.002)], axis=0).sum(0)
        deep = deep + 0.0040 * np.sin(z * 290 + np.sign(x) * 1.7) + 0.0032 * np.sin(z * 710 + x * 130)
        cheeks = edge * smooth(z, mouth[2] - 0.012, mouth[2] - 0.030) * ~lip
        thin = cheeks * (1 - smooth(deep, 0.001, 0.018))
        c = c[q.random(len(c)) > 0.92 * thin[c] ** 0.8]
    p, n, k = P[c], D[c], len(c)
    # thick: thin and short where it begins; fore: 0 on the cheek's back, 1 at the chin
    thick = 0.30 + 0.70 * smooth(d[c], 0.25, 0.95)
    fore = smooth(p[:, 2], ear[2] + 0.030, mouth[2] - 0.012)
    low = smooth(p[:, 1], mouth[1] + 0.004, chin[1] + 0.006)
    long = longest * (0.40 + 0.60 * low * fore) * thick * q.uniform(0.78, 1.22, k)
    if square:                                                # from the jaw as far down as from the chin: every lock there ends at about one height
        level = chin[1] - 0.80 * longest + 0.0015 * q.standard_normal(k)
        below = smooth(p[:, 1], mouth[1] - 0.004, chin[1] + 0.012) * smooth(p[:, 2], ear[2] + 0.022, ear[2] + 0.046) * smooth(d[c], 0.30, 0.70)
        long = long * (1 - below) + np.clip((p[:, 1] - level) / 0.86, 0.3 * longest, 1.45 * longest) * np.where(q.random(k) < 0.3, 0.72, 1.0) * below
    if edge:
        long = long * (1 - 0.60 * thin[c])
    way = np.stack([0.30 * np.sign(p[:, 0]) * (1 - fore) - 0.25 * p[:, 0] / 0.05 * fore, np.full(k, -1.0), -0.45 * (1 - fore) + 0.40 * fore], 1)
    way = way + (0.20 if square else 0.30) * q.standard_normal((k, 3))
    way = unit(way - n * np.minimum((way * n).sum(1, keepdims=True), 0))      # along the skin, or straight off it where that looks down
    side = unit(np.cross(n, way) + [1e-4, 0, 0])
    lift, bend, long = (0.30 + 0.35 * fore * low)[:, None] * q.uniform(0.7, 1.3, (k, 1)), q.uniform(-0.55, 0.55, (k, 1)), long[:, None]
    root = p - n * 0.0009
    mid = root + unit(way + n * lift) * long * 0.52 + n * long * 0.08 + side * bend * long * 0.30
    tip = root + unit(way + n * lift * 0.35 + [0, -0.20, 0]) * long * 0.96 - side * bend * long * 0.12
    full = low * fore * thick + 0.07 * q.standard_normal(k)   # dark locks only where they lie over one another, narrower toward the edge of that: one alone among short hairs stood there as a spot
    put(root, mid, tip, unit(n + 0.25 * way), side, np.where(full > 0.56, 0.0060 + 0.0034 * smooth(full, 0.56, 0.86), 0.0054), 0)
    d = much * lip
    c = even(P, np.where(d > 0.22, 1.0, 0), round(118 * many), q)
    p, n, k = P[c], D[c], len(c)
    out_ = smooth(np.abs(p[:, 0]), 0.001, 0.024)
    way = tangent(np.stack([np.sign(p[:, 0]) * (0.45 + 0.85 * out_ - 0.75 * smooth(np.abs(p[:, 0]), 0.022, 0.034)), np.full(k, -0.95), 0.1 - 0.3 * out_], 1) + (0.08 if square else 0.16) * q.standard_normal((k, 3)), n)
    long = (q.uniform(0.0105, 0.0150, k) * (0.76 + 0.40 * out_) * min(1.25, 0.5 + 0.5 * many))[:, None]
    root = p - n * 0.0006
    put(root, root + unit(way + 0.55 * n) * long * 0.54, root + unit(way + 0.24 * n) * long, n, unit(np.cross(n, way)), np.where(q.random(k) < 0.35 * many, 0.0060, 0.0054), 1)      # a dark lock under every third only, or it is a painted one
    # single hairs beyond its edge, on the cheek and on the neck
    c = even(P, np.exp(-((much - 0.18) / 0.16) ** 2) * (much > 0.015) * ~lip, 50, q)
    if edge:                                                  # a row of them along the line is a line too
        c = c[q.random(len(c)) > 0.8 * (cheeks[c] > 0.05)]
    p, n = P[c], D[c]
    way = tangent(np.array([[0, -1.0, -0.15]]) + 0.40 * q.standard_normal((len(c), 3)), n)
    long = q.uniform(0.0035, 0.0080, len(c))[:, None]
    put(p - n * 0.0003, p + unit(way + 0.45 * n) * long * 0.55, p + unit(way + 0.15 * n) * long, n, unit(np.cross(n, way)), 0.0040, 6)
    if edge:                                                  # and between the locks that are left, hairs one by one, shorter the higher
        c = even(P, (much > 0.04) * (thin > 0.08) * smooth(deep, -0.001, 0.012), round(170 * edge), q)
        p, n = P[c], D[c]
        way = tangent(np.stack([0.30 * np.sign(p[:, 0]), np.full(len(c), -1.0), np.full(len(c), -0.45)], 1) + 0.38 * q.standard_normal((len(c), 3)), n)
        long = (q.uniform(0.0050, 0.0110, len(c)) * (1 - 0.45 * thin[c]))[:, None]
        put(p - n * 0.0003, p + unit(way + 0.50 * n) * long * 0.55, p + unit(way + 0.22 * n) * long, n, unit(np.cross(n, way)), 0.0042, 6)
        print('BEARD EDGE', len(c), 'single hairs and groups of them on the cheeks')
    print('BEARDED, at the chin', longest)


def curled(P, D, m, how, q, put):
    """Hair that curls: each lock a coil from its root, lying on the head at a tilt of its own, sent as three guides one after another."""
    line, bulk, curl = how.get('line', 0.0), how.get('bulk', 1.0), how.get('curl', 0.017)
    ear, eye, crown = m['ear'], m['eye'], m['crown']
    d = scalp(*P.T, m, line)
    d = d * ~((np.abs(P[:, 0]) > ear[0] - 0.017) & (((P[:, 1] - ear[1]) / 0.043) ** 2 + ((P[:, 2] - ear[2]) / 0.032) ** 2 < 1))      # none that would lie on the ear
    skull = cKDTree(P)
    many = int(np.clip(265 * (0.017 / curl) ** 1.4, 150, 340))
    front = d * (1 - scalp(P[:, 0], P[:, 1] - 0.011, P[:, 2], m, line))      # along its line, before and behind, they stand closer
    c = np.concatenate([even(P, np.where(d > 0.8, 1.0, 0), many, q), even(P, np.where((front > 0.05) & (d > 0.55), 1.0, 0), many // 4, q)])
    rim = np.r_[np.zeros(many), np.ones(len(c) - many)]
    if how.get('beard') == 'full':                            # what his beard takes to draw comes off the back of his head
        stay = ~((P[c][:, 2] < ear[2] - 0.035) & (np.arange(len(c)) % 4 == 3))
        c, rim = c[stay], rim[stay]
    k = len(c)
    p, n = P[c], D[c]
    flat = lambda v, n_: unit(v - n_ * (v * n_).sum(1, keepdims=True))      # noqa: E731
    r = lambda lo, hi: q.uniform(lo, hi, k)[:, None]      # noqa: E731
    whorl = crown + [-0.014, 0, -0.050]
    way = flat(unit(p - whorl) + [0, -0.5, 0] + 0.9 * q.standard_normal((k, 3)) * (1 - 0.6 * rim[:, None]), n)      # away from the whorl and down, but no two alike
    side = np.cross(n, way) * np.where(q.random(k) < 0.5, 1, -1)[:, None]
    tilt = np.radians(np.where(rim[:, None] > 0, r(40, 78), r(12, 62)))      # at the line one sees them from the side, as hooks
    up_ = side * np.cos(tilt) + n * np.sin(tilt)
    small = 0.62 + 0.38 * smooth(p[:, 1], ear[1] - 0.030, ear[1] + 0.035)[:, None]      # smaller toward the ears and the nape
    big = curl / 2 * r(0.72, 1.22) * small
    deep = q.random(k) < 0.30                                 # these lie under the others
    high = np.where(deep[:, None], r(0.0015, 0.0040), r(0.0030, 0.0095)) * bulk * small
    steps = 41
    t = np.linspace(0, 1, steps)
    turn = 2 * np.pi * how.get('long', 1.0) * r(0.84, 1.20)
    a = np.pi + turn * t                                      # it begins at the root's side
    small_ = 1 - 0.18 * rim[:, None]
    big = big * small_
    middle = p + way * big * np.where(rim[:, None] > 0, 0.35, 0.8) + n * high
    rr = big * (1 - 0.34 * t)
    path = middle[:, None] + rr[..., None] * (np.cos(a)[..., None] * way[:, None] + np.sin(a)[..., None] * up_[:, None])
    path += (t * 0.0035)[None, :, None] * way[:, None] + (t * 0.0030)[None, :, None] * n[:, None]
    path = p[:, None] + (path - p[:, None]) * smooth(t, -0.02, 0.24)[None, :, None]
    flat_ = path.reshape(-1, 3)                               # and nowhere through the skull
    far, i = skull.query(flat_, k=4)
    s, ns = P[i].mean(1), unit(D[i].mean(1))
    over = ((flat_ - s) * ns).sum(1, keepdims=True)
    path = (flat_ + ns * np.maximum(0.0012 + 0.002 * np.tile(t, k)[:, None] - over, 0)).reshape(k, steps, 3)
    ns = ns.reshape(k, steps, 3)
    band = how.get('lock', 0.0076) * np.where(deep, 0.95, 1.22) * q.uniform(0.92, 1.15, k)      # broader in those one sees against the sky
    parts = 3
    for g in range(parts):
        i0, i2 = round(g * (steps - 1) / parts) - (2 if g else 0), min(steps - 1, round((g + 1.22) * (steps - 1) / parts))
        i1 = (i0 + i2) // 2
        A, B, C = path[:, i0], path[:, i1], path[:, i2]
        out_ = unit(ns[:, i1] + 0.75 * unit(B - middle))      # its light goes round with it
        level = np.where(deep, 1, 1 if g == 0 else np.where(q.random(k) < 0.5, 3, 2))
        level = np.where(~deep & (g > 0) & (((B - middle) * n).sum(1) < -0.0005), 2, level)
        put(A, 2 * B - (A + C) / 2, C, out_, unit(np.cross(out_, C - A) + 1e-6), band, 2 + 8 * level + 32)      # each runs out to points over the beginning of the next
    c = even(P, np.where((d > 0.9) & (scalp(P[:, 0], P[:, 1] - 0.007, P[:, 2], m, line) > 0.9), 1.0, 0), 230, q)      # dark hair under it all, or the head shows between the curls; in small pieces at no one height, or it is a cap
    p, n = P[c], D[c]
    w = flat(q.standard_normal((len(c), 3)), n)
    long, high = q.uniform(0.011, 0.018, len(c))[:, None], q.uniform(0.0025, 0.0085, len(c))[:, None]
    put(p - w * long + n * 0.0006, p + n * high, p + w * long + n * 0.0010, n, unit(np.cross(n, w)), 0.0190, 7 + 8 + 32)
    # fine short hairs before its line, and bent ones that have got away
    c = even(P, np.exp(-((d - 0.30) / 0.25) ** 2) * (d > 0.02) * (P[:, 2] > ear[2] - 0.03), 50, q)
    p, n = P[c], D[c]
    w = flat(np.stack([0.5 * np.sign(p[:, 0]), np.full(len(c), -0.4), 0 * p[:, 0]], 1) + 0.8 * q.standard_normal((len(c), 3)), n)
    long = q.uniform(0.004, 0.009, len(c))[:, None]
    put(p - n * 0.0003, p + unit(w + 0.6 * n) * long * 0.6, p + unit(w + 0.1 * n) * long, n, unit(np.cross(n, w)), 0.0030, 6)
    c = q.integers(0, k, 30)
    i = q.integers(14, steps - 12, 30)
    A, n = path[c, i], ns[c, i]
    w, x = unit(path[c, i + 3] - path[c, i - 3]), q.uniform(0.006, 0.011, 30)[:, None]
    put(A, A + w * x * 0.9 + n * x * 0.55, A + w * x * 0.9 + n * x * 0.1 + unit(np.cross(n, w)) * x * 0.9, n, unit(np.cross(n, w)), 0.0026, 6)
    print('CURLED', k, 'curls of', curl)


def woolly(P, D, m, how, q, put):
    """Hair cropped to a finger's breadth or less, so tightly coiled that it stands: small tufts all over, lower toward the ears and the nape, thin where it begins. how['cut']: how long it is, metres."""
    d = scalp(*P.T, m, how.get('line', 0.0))
    ear, crown = m['ear'], m['crown']
    c = np.concatenate([even(P, np.where(d > 0.5, 1.0, 0), 860, q), even(P, d * (d < 0.8), 170, q)])
    p, n, k = P[c], D[c], len(c)
    cut = how.get('cut', 0.0075) * (0.55 + 0.45 * smooth(p[:, 1], ear[1] - 0.030, crown[1] - 0.030)) * (0.45 + 0.55 * smooth(d[c], 0.2, 0.95)) * q.uniform(0.75, 1.25, k)
    lean = q.standard_normal((k, 3))
    lean = unit(lean - n * (lean * n).sum(1, keepdims=True))
    side, long = unit(np.cross(n, lean)), cut[:, None]
    put(p - n * 0.0004, p + n * long * 0.85 + lean * long * 0.85, p + n * long * 0.28 + lean * long * 0.30 + side * long * 0.75, n, side, 0.0064, 2 + 8 * np.where(q.random(k) < 0.45, 3, 2))
    print('WOOLLY', k)


def ring(P, D, m, how, q, put):
    """The hair of a bald man: fine and short, lying down and back over the ears, down behind, thin where it begins; and a few hairs left on the crown."""
    x, y, z = P.T
    ear, bulk, cut = m['ear'], how.get('bulk', 1.0), how.get('long', 1.0)
    d = scalp(x, y, z, m) * ringed(x, y, z, m, how)
    tangent = lambda v, n: unit(v - n * (v * n).sum(1, keepdims=True))      # noqa: E731
    c = np.concatenate([even(P, np.where(d > 0.5, 1.0, 0), 270, q), even(P, d * (d < 0.8), 90, q)])
    p, n, k = P[c], D[c], len(c)
    thick = 0.40 + 0.60 * smooth(d[c], 0.15, 0.85)
    behind = smooth(p[:, 2], ear[2] - 0.020, ear[2] - 0.075)
    way = np.stack([-0.30 * np.sign(p[:, 0]) * behind, np.full(k, -1.0), -0.95 * (1 - behind)], 1)
    way = tangent(way + 0.22 * q.standard_normal((k, 3)), n)
    long = (cut * q.uniform(0.022, 0.036, k) * (0.55 + 0.45 * thick))[:, None]
    lift, bend, side = bulk * q.uniform(0.10, 0.36, (k, 1)), q.uniform(-0.45, 0.45, (k, 1)), unit(np.cross(n, way))
    root = p - n * 0.0008
    mid = root + unit(way + n * lift) * long * 0.52 + n * long * 0.09 + side * bend * long * 0.22
    put(root, mid, root + unit(way + n * lift * 0.45) * long + side * bend * long * 0.10, unit(n + 0.15 * way), side, np.where(thick > 0.8, 0.0115, 0.0070) * q.uniform(0.9, 1.15, k), 2)
    c = even(P, np.exp(-((d - 0.16) / 0.15) ** 2) * (d > 0.01) * (scalp(x, y, z, m) > 0.5), 80, q)      # single ones past its upper edge
    p, n, k = P[c], D[c], len(c)
    way = tangent(np.stack([0 * p[:, 0], np.full(k, -0.5), np.full(k, -0.8)], 1) + 0.40 * q.standard_normal((k, 3)), n)
    long = cut * q.uniform(0.010, 0.022, (k, 1))
    put(p - n * 0.0004, p + unit(way + 0.40 * n) * long * 0.55, p + unit(way + 0.12 * n) * long, n, unit(np.cross(n, way)), 0.0034, 6)
    c = even(P, scalp(x, y, z, m) * (1 - ringed(x, y, z, m, how)), 34, q)      # and on the crown a down, combed back
    p, n, k = P[c], D[c], len(c)
    way = tangent(np.tile([0.0, 0.0, -1.0], (k, 1)) + 0.45 * q.standard_normal((k, 3)), n)
    long = cut * q.uniform(0.008, 0.020, (k, 1))
    put(p - n * 0.0004, p + unit(way + 0.28 * n) * long * 0.55, p + unit(way + 0.05 * n) * long, n, unit(np.cross(n, way)), 0.0030, 6)
    print('RING of', len(P[d > 0.5]))


def guides(R, F, M, m, who):
    """Head, brows and stubble: three points each, and what locks() in skin.py gives besides."""
    how = who.get('hair', {})
    style, line = how.get('style', 'short'), how.get('line', 0.0)
    q = np.random.default_rng(how.get('seed', 11))
    P, D = scattered(R, F, m, q)
    x, y, z = P.T
    ear, eye, crown = m['ear'], m['eye'], m['crown']
    skull = cKDTree(P)
    out = {k: [] for k in ('root', 'mid', 'tip', 'side', 'wide', 'sort', 'up')}

    def outside(p, high, most):
        """p, no nearer the skull than high and no farther than most: a straight lock leaves a round head."""
        near = skull.query(p, k=6)[1]
        s, n = P[near].mean(1), unit(D[near].mean(1))
        far = ((p - s) * n).sum(1, keepdims=True)
        return p + n * (np.clip(far, high, np.maximum(high, most)) - far), n

    def put(root, mid, tip, up, across, wide, sort):
        o = np.ones(len(root))[:, None]
        for k, v in (('root', root), ('mid', mid), ('tip', tip)):
            out[k].append(np.c_[v, o] @ M[:3].T)
        turn = M[:3, :3] / np.linalg.norm(M[:3, 0])
        out['side'].append(across @ turn.T)
        out['up'].append(up @ turn.T)
        out['wide'].append(np.broadcast_to(wide, (len(root),)).astype(float))
        out['sort'].append(np.full(len(root), sort))
    tangent = lambda v, n: unit(v - n * (v * n).sum(1, keepdims=True))      # noqa: E731
    if style == 'curly':
        curled(P, D, m, how, q, put)
    elif style == 'woolly':
        woolly(P, D, m, how, q, put)
    elif style == 'bald':
        ring(P, D, m, how, q, put)
    elif style != 'none':
        combed(P, D, m, how, q, put)
    thickly = how.get('brows', 1.0)
    c = even(P, browed(x, y, z, m, thickly, how.get('tilt', 0.0)), int(210 * min(1.3, thickly)), q)
    p, n, k = P[c], D[c], len(c)
    tt = np.clip((np.abs(p[:, 0]) - 0.012) / 0.036, 0, 1)
    way = tangent(np.stack([np.sign(p[:, 0]) * (0.55 + 0.6 * tt), 0.80 - 1.10 * tt, 0.2 + 0 * tt], 1) + 0.12 * q.standard_normal((k, 3)), n)
    long = q.uniform(0.0060, 0.0090, k)[:, None] * (1 - 0.35 * tt[:, None])
    put(p - n * 0.0004, p + unit(way + 0.16 * n) * long * 0.5, p + unit(way + 0.03 * n) * long, n, unit(np.cross(n, way)), 0.0024, 3)
    if how.get('beard') == 'full':
        bearded(P, D, m, how, q, put)
    if how.get('beard') == 'stubble':
        d = jaw(x, y, z, m)
        c = even(P, d, 620, q)
        p, n, k = P[c], D[c], len(c)
        way = tangent(np.array([[0, -1.0, 0.1]]) + 0.35 * q.standard_normal((k, 3)), n)
        long = q.uniform(0.0016, 0.0032, k)[:, None]
        put(p - n * 0.0003, p + unit(way + 0.7 * n) * long * 0.5, p + unit(way + 0.6 * n) * long, n, unit(np.cross(n, way)), 0.0046, 0)
    print('HAIR', style, [len(v) for v in out['root']])
    done = {k: np.concatenate(v) for k, v in out.items()}
    if how.get('temples'):                                    # grey first over and before the ears
        root = np.c_[done['root'], np.ones(len(done['root']))] @ np.linalg.inv(np.vstack([M[:3], [0, 0, 0, 1]])).T
        sort = done['sort'].astype(int)
        high = smooth(root[:, 1], ear[1] - 0.02, ear[1] + 0.005) * smooth(root[:, 1], ear[1] + 0.065, ear[1] + 0.035)
        side = smooth(np.abs(root[:, 0]), 0.045, 0.062) * smooth(root[:, 2], ear[2] - 0.035, ear[2] - 0.010)
        on = ((sort & 7) == 2) & (high * side > np.random.default_rng(5).random(len(sort)))
        done['sort'] = np.where(on, sort - 1, sort).astype(done['sort'].dtype)
        print('TEMPLES', int(on.sum()), 'locks')
    return done
