# The reader's book: a sheet of papyrus open between two rolls, one in each fist, wound on rods; and the pale wool of his cloak, which the shared scripts dye as the old man's.
import math
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from hair import scalp
from paint import grain, rgb
from shape import DROP, ROLL, SIDE, held
from wear import Piece, TAU, joined, normals, rod, smooth, unit

LINE = 0.010                                                 # as person.json has it: how much higher his hair begins
TALL, THICK = 0.236, 0.0005                                  # the sheet from edge to edge, metres, and its own thickness
LEFT, RIGHT, STICK = 0.0170, 0.0150, 0.0052                  # how thick what he has read and what is still to come are wound, and the rods in them
SLIDE = np.array([-0.0028, -0.025, -0.0010])                 # half the way his right hand goes as he follows the lines (the pose's act)
PAGE = (SIDE + 0.004, 1.889 + DROP, 0.797, 0.452)            # the written side's place on the sheet: x, y, across, down
BACK = (SIDE + 0.004, 2.346 + DROP, 0.797, 0.110)            # the side without writing, and the rolls' outside
WOOD, ENDS = (SIDE + 0.004, 1.175 + DROP, 0.500, 0.045), (SIDE + 0.560, 1.172 + DROP, 0.120, 0.120)


def between(J):
    """The book's own frame: the middles of both rolls, which way they stand, and the way out to the reader."""
    (a, wa, ra), (b, wb, rb) = held(J, 'L'), held(J, 'R')
    b = b + SLIDE
    up = unit(wa * np.sign(wa[1]) + wb * np.sign(wb[1]))
    across = b - a
    n = unit(np.cross(up, across))
    n = n * np.sign(n[1])
    b = b - up * ((b - a) @ up)                               # level with one another along the rods
    print('BOOK rolls', a.round(3), b.round(3), 'stand', up.round(2), 'left hand', wa.round(2), 'right', wb.round(2), 'open', round(float(np.linalg.norm(b - a)), 3), 'room', np.round(ra, 3), np.round(rb, 3))
    return a, b, up, n


def grid(P, uv, out):
    """A net of places as triangles that look toward out."""
    r, c = P.shape[:2]
    I = np.arange(r * c).reshape(r, c)                        # noqa: E741
    a, b, d, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    V, T = P.reshape(-1, 3), np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f * np.broadcast_to(out, P.shape).reshape(-1, 3)[T].mean(1)).sum() < 0:
        T = T[:, ::-1]
    return Piece(V, T, uv.reshape(-1, 2), normals(V, T), None, ROLL)


def roll(c, up, n, toward, r, seed):
    """What is wound on one rod: not quite round, its turns' edges standing out unevenly at both ends, the rod with a knob at each."""
    side = unit(np.cross(up, n))
    side = side * np.sign(side @ toward)
    th, t = np.linspace(0, TAU, 41), np.linspace(-0.5, 0.5, 9)
    ring = lambda q: np.cos(q)[..., None] * n + np.sin(q)[..., None] * side      # noqa: E731
    wob = 1 + 0.035 * np.sin(2 * th + seed) + 0.018 * np.sin(3 * th + 2 * seed)
    rr = r * wob[None] * (1 + 0.03 * np.sin(5 * t[:, None] + seed))
    edge = 0.0016 * np.sin(3 * th + seed) + 0.0010 * np.sin(7 * th + 2)
    P = c + up * (TALL * t[:, None] + edge[None] * (2 * t[:, None]) ** 3)[..., None] + ring(np.broadcast_to(th, rr.shape)) * rr[..., None]
    uv = np.stack([BACK[0] + BACK[2] * (t[:, None] + 0.5) * np.ones_like(rr), BACK[1] + BACK[3] * np.broadcast_to(th / TAU, rr.shape)], -1)
    parts = [grid(P, uv, ring(np.broadcast_to(th, rr.shape)))]
    for g in (-1, 1):                                         # the turns seen from the end, a shallow cone
        f = np.array([1.0, 0.8, 0.55, STICK / r])
        q = (f[:, None] * wob[None]) * r
        Q = c + up * (g * (TALL / 2 + 0.0035 * (1 - f[:, None]) + 0.0010 * np.sin(9 * f[:, None] + th[None])) + (edge * f[:, None] ** 2))[..., None] + ring(np.broadcast_to(th, q.shape)) * q[..., None]
        mid = np.array(ENDS[:2]) + ENDS[2] / 2
        parts.append(grid(Q, mid + 0.46 * ENDS[2] * f[:, None, None] * np.stack([np.cos(th), np.sin(th)], -1)[None], np.broadcast_to(up * g, Q.shape)))
        z = np.array([-0.004, 0.012, 0.014, 0.0165, 0.019, 0.026, 0.033, 0.037, 0.0385])
        parts.append(rod(c + up * (g * (TALL / 2 + z))[:, None], np.array([1, 1, 1.45, 1.5, 1.05, 1.55, 1.6, 1.0, 0.1]) * STICK, WOOD[:2], WOOD[2:], 12, False))
    return joined([with_none(p) for p in parts])


def with_none(p):
    p.W = np.zeros((len(p.V), 1))
    return p


def pieces(b, J, share, X, Q, folder, size):
    a, e, up, n = between(J)
    names = [str(q) for q in b['names']]
    row = lambda *q: sum(w * np.eye(len(names))[names.index(i)] for i, w in q)      # noqa: E731
    wl, wr = row(('hand.L', 1.0)), row(('hand.L', 0.62), ('hand.R', 0.38))      # the far roll gives a little with the hand that slides on it
    left, right = roll(a, up, n, e - a, LEFT, 1.0), roll(e, up, n, a - e, RIGHT, 2.6)
    left.W, right.W = np.tile(wl, (len(left.V), 1)), np.tile(wr, (len(right.V), 1))
    # the sheet: off the reader's side of one roll and onto the other's, hollow between them, its long edges in waves
    s, v = np.linspace(0, 1, 41), np.linspace(-0.5, 0.5, 23)
    s_, v_ = np.meshgrid(s, v)
    base = a + (e - a) * s_[..., None] + n * (LEFT * (1 - s_) + RIGHT * s_)[..., None]
    hang = 0.021 * np.sin(math.pi * s_) ** 0.8 * (1 + 0.35 * v_ * np.sin(4 * s_ + 1)) + 0.0032 * np.sin(9.5 * s_ + 3 * v_) * np.abs(2 * v_) ** 1.5 * np.sin(math.pi * s_)
    edge = 0.0013 * np.sin(23 * s_ + 1) + 0.0009 * np.sin(51 * s_)
    P = base - n * hang[..., None] + up * (TALL * v_ + edge * (2 * v_) ** 5)[..., None]
    page = np.stack([PAGE[0] + PAGE[2] * s_, PAGE[1] + PAGE[3] * (0.5 - v_)], -1)      # his left is where the lines begin
    dull = np.stack([BACK[0] + BACK[2] * (v_ + 0.5), BACK[1] + BACK[3] * (0.08 + 0.84 * s_)], -1)
    front, back = grid(P, page, n), grid(P - n * THICK, dull, -n)
    for q in (front, back):
        t = s_.ravel()[:, None]
        q.W = wl * (1 - t) + wr * t
    return {'page': front, 'verso': back, 'rollL': left, 'rollR': right}


def papyrus(shape, k, seed, along=0):
    """Two layers of reed laid across one another, k texels to a metre: colour and relief. along: which way the upper one runs."""
    q = (0.9, 0.022 * k) if along == 0 else (0.022 * k, 0.9)
    up, down = grain(shape, q, seed=seed), grain(shape, q[::-1], seed=seed + 1)
    broad = grain(shape, (0.004 * k, 0.05 * k) if along == 0 else (0.05 * k, 0.004 * k), seed=seed + 2)
    cloud, speck = grain(shape, 0.020 * k, seed=seed + 3), grain(shape, 0.8, seed=seed + 4)
    c = rgb('#b3a07c') * (1 + 0.045 * up + 0.030 * down + 0.030 * broad + 0.045 * cloud)[..., None]
    dark = smooth(up + 0.5 * speck, 2.0, 3.0)
    return c * (1 - 0.35 * dark)[..., None], 0.00010 * up + 0.00005 * down


def skin(R, N, W, names, J, here):
    """His skin less red than the pictures it is made of; and under his cropped hair what is too fine to grow: coils 2 to 3 mm wide, grey and dark, with the shade between them, single ones where it begins."""
    from skin import landmarks                                # it reads this file, so not before
    n = len(R)
    more, tint, laid_, much, dull = np.zeros(n), np.tile([0.74, 0.87, 0.95], (n, 1)), np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    rest = np.load(sys.argv[sys.argv.index('--') + 3])['rest']      # paint.py's BODY.npz
    m = landmarks(rest)
    m = landmarks(rest / (float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2))
    # in the shade of the porch there is no sun to tell brow from eye from cheek: what stands out is a little paler and shines with the sky, what lies in a little darker
    head, x = W[:, names.index('head')], np.abs(R[:, 0])
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((R[:, 1] - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    eye, nose, mouth, chin = (m[q] for q in ('eye', 'nose', 'mouth', 'chin'))
    out = np.max([0.9 * ball((0.018, eye[1] + 0.040, eye[2] + 0.02), 0.030, 0.020, 0.04), 0.8 * ball((0.030, eye[1] + 0.020, eye[2] + 0.01), 0.020, 0.006, 0.03), ball((0.046, eye[1] - 0.026, eye[2] - 0.004), 0.017, 0.012, 0.03), ball((0.0, nose[1] + 0.018, nose[2] - 0.006), 0.007, 0.026, 0.03), 0.8 * ball((0.0, chin[1] + 0.018, mouth[2]), 0.018, 0.012, 0.03)], axis=0)
    lies_in = np.maximum(ball((0.020, eye[1] + 0.008, eye[2]), 0.016, 0.006, 0.03), 0.8 * ball((0.048, mouth[1] + 0.008, mouth[2] - 0.03), 0.014, 0.020, 0.04))
    tint *= (1.04 + 0.30 * out - 0.16 * lies_in)[:, None] * (1 + out[:, None] * [-0.06, 0.02, 0.06])
    dull -= 0.06 * head + 0.15 * out
    on = np.flatnonzero((R[:, 1] > m['ear'][1] - 0.06) & (W[:, names.index('head')] > 0.3))
    hairy = nd.gaussian_filter1d(scalp(*R[on].T, m, LINE).astype(float), 0.1)
    on, hairy = on[hairy > 0.01], hairy[hairy > 0.01]
    P, q, wide = R[on], np.random.default_rng(77), 0.0025
    low = P.min(0) - wide
    net = np.stack(np.meshgrid(*[np.arange(a, b + wide, wide) for a, b in zip(low, P.max(0) + wide)], indexing='ij'), -1).reshape(-1, 3)
    net = net[cKDTree(P[::7]).query(net)[0] < 1.5 * wide]
    net = net + q.uniform(-0.38, 0.38, net.shape) * wide
    far, i = cKDTree(net).query(P, k=2)
    side = unit(np.cross(N[on], [0.3, 1.0, 0.2]))
    v = P - net[i[:, 0]]
    a = np.arctan2((v * side).sum(1), (v * np.cross(N[on], side)).sum(1))
    own = q.random((len(net), 3))[i[:, 0]]
    turns = 0.5 + 0.5 * np.sin(TAU * far[:, 0] / 0.0013 + a * np.sign(own[:, 1] - 0.5) + TAU * own[:, 2])
    lies = smooth((far[:, 1] - far[:, 0]) / wide, 0.02, 0.40)      # 0 between two coils
    there = smooth(hairy, 0.75 * own[:, 0], 0.75 * own[:, 0] + 0.22)
    grey = np.where(own[:, 1] < 0.42, 0.62, 0.32) + 0.20 * (own[:, 2] - 0.5)
    dark, pale = rgb('#171311'), rgb('#6c655f')
    laid_[on] = dark + (pale - dark) * ((0.45 + 0.55 * turns) * lies * grey)[:, None]
    much[on], dull[on] = there * (0.90 + 0.10 * lies), 0.45 * there
    more[on] = there * (0.00040 * lies + 0.00008 * turns)
    tint[on] = 1 - (1 - tint[on]) * (1 - there[:, None])
    print('COILS', len(net))
    return more, tint, laid_, much, dull


def written(h, w, across, down, seed=5):
    """How much ink there is: columns of a book hand that says nothing: every letter a few strokes, like Greek capitals from an arm's length."""
    f, q = 4, np.random.default_rng(seed)
    kx, ky = w * f / across, h * f / down                      # fine texels to a metre
    ink = np.zeros((h * f, w * f), np.float32)

    def stroke(x0, y0, x1, y1, fat):
        many = int(max(abs(x1 - x0) * kx, abs(y1 - y0) * ky) * 1.5) + 2
        for t in np.linspace(0, 1, many):
            i, j = int((y0 + (y1 - y0) * t) * ky), int((x0 + (x1 - x0) * t) * kx)
            a, b = max(1, round(fat * ky)), max(1, round(fat * kx))
            ink[max(i - a // 2, 0):i + a - a // 2, max(j - b // 2, 0):j + b - b // 2] = 1
    forms = [[(0, 1, 0, 0), (1, 1, 1, 0)], [(0, 1, .5, 0), (.5, 0, 1, 1)], [(0, 0, 1, 0), (.5, 0, .5, 1)], [(0, 0, 0, 1), (0, 1, 1, 1), (0, .5, .8, .5)], [(.1, .1, .1, .9), (.1, .9, .9, .9), (.1, .1, .9, .1)],
             [(0, 0, 1, 1), (1, 0, 0, 1)], [(.5, 0, .5, 1)], [(0, 1, 0, 0), (0, 0, 1, 1), (1, 1, 1, 0)], [(0, 1, .5, .1), (.5, .1, 1, 1), (.2, .65, .8, .65)], [(0, 0, 0, 1), (0, 0, .8, .25), (.8, .25, 0, .5)]]
    for c0 in np.arange(-0.031, across, 0.079):              # a column and the gap beside it
        for i, y in enumerate(np.arange(0.026, down - 0.030, 0.0068)):
            x, end = c0 + 0.0006 * i / 5, c0 + 0.064 + q.uniform(-0.004, 0.003)
            while x < end:
                wide, tall = q.uniform(0.0020, 0.0031), q.uniform(0.0029, 0.0036)
                if 0.002 < x < across - 0.005:
                    for x0, y0, x1, y1 in forms[q.integers(len(forms))]:
                        j = q.normal(0, 0.00012, 4)
                        stroke(x + x0 * wide + j[0], y + y0 * tall + j[1], x + x1 * wide + j[2], y + y1 * tall + j[3], 0.00055)
                x += wide + 0.0009
    return ink.reshape(h, f, w, f).mean((1, 3))


def elbows(s):
    """The bend of his elbows: shut so far that no light was worked out for it at all, it lay as a black band across the arm. It has no less than three fifths of the light that the skin round it has."""
    b = np.load(sys.argv[sys.argv.index('--') + 3])           # paint.py's BODY.npz
    at = dict(zip([str(n) for n in b['jnames']], b['J']))
    for side in 'LR':
        far = np.linalg.norm(b['V'] - at['lowerarm01.' + side], axis=1)
        arm = b['W'][:, [list(b['names']).index(n + side) for n in ('upperarm.', 'forearm.')]].sum(1) > 0.9
        near, ring = arm & (far < 0.065), arm & (far > 0.065) & (far < 0.10)
        s['sb'][near] = np.maximum(s['sb'][near], 0.60 * np.median(s['sb'][ring]))


def paint(s, col, high, x, y, k):
    elbows(s)                                                 # skin.py is given the same s after this
    area = lambda q: (slice(int((q[1] - 0.003) * k), int((q[1] + q[3] + 0.003) * k)), slice(int((q[0] - 0.003) * k), min(col.shape[1], int((q[0] + q[2] + 0.003) * k))))      # noqa: E731
    r = area(PAGE)
    h, w = col[r].shape[:2]
    c, up = papyrus((h, w), PAGE[2] / 0.285 * k * 0.3, 301)
    ink = written(h, w, 0.285 * w / (PAGE[2] * k), TALL * h / (PAGE[3] * k))
    worn = 0.55 + 0.45 * smooth(grain((h, w), 9, seed=311) + 0.5 * grain((h, w), 1.0, seed=312), -1.6, 0.2)
    c = c * (1 - 0.86 * (ink * worn)[..., None] * [1.0, 1.0, 0.97])
    down = (y[r] - PAGE[1]) / PAGE[3]
    grime = smooth(np.minimum(down, 1 - down), 0.10, 0.0) * smooth(grain((h, w), 14, seed=313), -1.0, 1.4)
    col[r], high[r] = c * (1 - 0.22 * grime)[..., None], up * 2
    r = area(BACK)
    h, w = col[r].shape[:2]                                   # its reeds stand upright here; a texel is 0.4 mm up and 4 mm across
    reeds, fine, under, cloud = grain((h, 1), 1.6, seed=321), grain((h, w), (0.8, 60), seed=322), grain((h, w), (30, 1.1), seed=323), grain((h, w), (5, 50), seed=324)
    seam = smooth(np.abs(np.diff(reeds, axis=0, prepend=reeds[:1])), 0.9, 1.6)
    hand = np.exp(-(((x[r] - BACK[0]) / BACK[2] - 0.5) / 0.20) ** 2)      # brown where hands have had it
    c = rgb('#a89a7e') * (1 + 0.030 * reeds + 0.026 * fine + 0.008 * under + 0.030 * cloud)[..., None] * (1 - 0.07 * seam)[..., None]
    col[r], high[r] = c * (0.95 - 0.17 * hand)[..., None] * [1.0, 0.985, 0.95], 0.00008 * fine
    r = area(WOOD)
    line = grain(col[r].shape[:2], (1.0, 18), seed=331)
    col[r], high[r] = rgb('#4a2d1b') * (1 + 0.16 * line)[..., None], 0.0002 * line
    r = area(ENDS)
    u, v = x[r] - ENDS[0] - ENDS[2] / 2, y[r] - ENDS[1] - ENDS[3] / 2
    q = np.hypot(u, v) / (0.46 * ENDS[2])
    turn = 0.5 + 0.5 * np.sin(TAU * (q * 9 + np.arctan2(v, u) / TAU) + 0.5 * grain(q.shape, 4, seed=341))
    col[r], high[r] = rgb('#a8977a') * (0.35 + 0.70 * turn)[..., None], 0
    # his cloak: undyed, creamy, the bands across its ends in the red of his tunic
    if 'idm' in s:
        m = np.asarray(s['idm']).shape
        room, hm = float(s['room']), float(s['hm'])
        r = (slice(0, math.ceil(((m[1] - 1) * hm / room + 0.02) * k)), slice(0, math.ceil(((m[0] - 1) * hm / room + 0.02) * k)))
        light = col[r].mean(-1)
        even = light / nd.gaussian_filter(light, 40)
        cream = rgb('#b3a482') * (1 + 0.045 * grain(light.shape, (3, 40), seed=351) + 0.030 * grain(light.shape, 18, seed=352))[..., None]
        band = smooth(even, 0.74, 0.60)[..., None]
        col[r] = cream * (0.55 + 0.45 * even.clip(0.5, 1.5))[..., None] * (1 - band) + rgb('#6a3a2a') * band
        r = (slice(int((2.530 + DROP) * k), int((2.558 + DROP) * k)), slice(int(SIDE * k), col.shape[1]))
        col[r] = rgb('#a89a7a') * (col[r].mean(-1) / col[r].mean())[..., None]
    return col, high
