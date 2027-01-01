# What the old man at the tavern table has of his own: a belt, a purse behind his left hip, the white counter he has held over the board too long, a darn and the wine on his tunic, and his skin.
# Leather is made and painted as the smith's is (people/talk-b); what a face needs is the hearer's (people/hearer/face.py).
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SMITH = os.path.join(HERE, '..', 'talk-b')
sys.path[:0] = [os.path.join(HERE, '..', 'hearer')]
sys.path.append(SMITH)
import face                                                  # noqa: E402
import hair as hair_                                         # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from wear import smooth                                      # noqa: E402

spec = importlib.util.spec_from_file_location('smith', os.path.join(SMITH, 'own.py'))
smith = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smith)

UNDER = (0.40, 0.10, 0.70, 0.09)                             # where his under-tunic lies on the cloths' sheet, and how wide and tall
COUNTER, WIDE, THICK = (0.10, 0.10, 0.06), 0.0213, 0.0055    # on the cloths' sheet: where it begins, and how wide one of its two sides is there; half its width and half its thickness


def pad(V, J, f):
    """The corners of the last joint of his right hand's finger f."""
    a, c = J[f'finger{f}-2.R'], J[f'finger{f}-3.R']
    w = (c - a) / np.linalg.norm(c - a)
    d = (V - c) @ w
    return V[(d > 0.004) & (d < 0.026) & (np.linalg.norm(V - c - d[:, None] * w, axis=1) < 0.012)]


def counter(V, J):
    """A disc of bone, a little hollow on both sides, held by its rim between thumb and forefinger."""
    import wear                                              # Blender's: only shape.py has it
    t, q = pad(V, J, 1), pad(V, J, 2)
    far = np.linalg.norm(t[:, None] - q[None], axis=2)
    k = np.argsort(far.ravel())[:8]
    a, b = t[k // len(q)].mean(0), q[k % len(q)].mean(0)
    mid, x = (a + b) / 2, wear.unit(b - a)
    up = wear.unit(np.cross(x, J['wrist.R'] - mid))           # its flat sides look sideways out of the hand
    z = np.cross(up, x)
    prof = np.array([(0.0, 0.62), (0.45, 0.66), (0.72, 0.86), (0.86, 1.0), (0.95, 0.90), (1.0, 0.45), (1.0, 0.0)])
    prof = np.concatenate([prof, prof[-2::-1] * [1, -1]])
    turn = np.linspace(0, 2 * math.pi, 33)
    ring = np.outer(np.cos(turn), x) + np.outer(np.sin(turn), z)
    P = np.concatenate([mid + ring * r * WIDE + up * h * THICK for r, h in prof])
    flat = np.concatenate([np.stack([np.cos(turn), np.sin(turn)], 1) * r * 0.46 + [0.5 + (i > 6), 0.5] for i, (r, _) in enumerate(prof)])
    n = len(turn)
    I = np.arange(len(prof) * n).reshape(len(prof), n)        # noqa: E741
    c, d, e, f = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([c, d, e], 1), np.stack([c, e, f], 1)])
    T = T[np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-10]
    face_ = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (face_ * (P[T].mean(1) - mid)).sum() < 0:
        T = T[:, ::-1]
    N = wear.normals(P, T).reshape(len(prof), n, 3)
    N[:, 0] = N[:, -1] = wear.unit(N[:, 0] + N[:, -1])
    N[0], N[-1] = up, -up
    print('COUNTER between', round(float(np.sort(far.ravel())[:8].mean() * 1000), 1), 'mm; his skin in it at most', round(float(1000 * max(0, (WIDE - np.linalg.norm((V - mid) - ((V - mid) @ up)[:, None] * up, axis=1))[np.abs((V - mid) @ up) < THICK * 0.9].max(initial=0))), 1), 'mm')
    return wear.Piece(P, T, np.array(COUNTER[:2]) + flat * COUNTER[2], N.reshape(-1, 3))


def drawn_in(X, tie):
    """The cloth a belt draws in, without what hangs over it: gear.belt() goes round all there is at its height, and stood off him like a hoop where the tunic blouses."""
    near = X[np.abs(X[:, 1] - tie) < 0.018]
    mid = (near.max(0) + near.min(0))[[0, 2]] / 2
    way, far = np.arctan2(near[:, 0] - mid[0], near[:, 2] - mid[1]), np.hypot(near[:, 0] - mid[0], near[:, 2] - mid[1])
    at = np.linspace(-math.pi, math.pi, 73)
    least = np.array([far[np.abs((way - a + math.pi) % (2 * math.pi) - math.pi) < 0.07].min(initial=9) for a in at])
    return near[far < np.interp(way, at, least) + 0.006]


def pieces(b, J, share, X, Q, folder, size):
    import gear
    import wear
    from shape import ROLL, lent
    V, W, names = b['V'], b['W'].astype(float), [str(n) for n in b['names']]
    skin_ = np.arange(len(V)) < 13380
    tie = float(json.loads(str(np.load(folder + '/tunic.npz')['cut']))['at'])
    out = {}
    out['belt'], on = gear.belt(drawn_in(X[np.abs(X[:, 0]) < 0.235 * size], tie), tie)
    out['purse'] = gear.purse(on, wear.tree((X, Q)))
    out['counter'] = counter(V[:13380], J)
    out['belt'].W = lent(out['belt'].V, None, V, W, skin_ & (share('pelvis', 'spine', 'chest') > 0.9), 12)
    for n, bone in (('purse', 'pelvis'), ('counter', 'hand.R')):
        out[n].W = np.tile(np.eye(len(names))[names.index(bone)], (len(out[n].V), 1))
    out['counter'].kind[:] = ROLL
    out['lining'] = lining(b, J, share)
    for n, p in out.items():
        print('HIS', n, p.V.min(0).round(3), p.V.max(0).round(3), len(p.T))
    return out


def lining(b, J, share):
    """What one sees up his right sleeve as he reaches over the board: an under-tunic, as close to him as his skin, round the ribs and over the root of the arm. As the poet has it (people/speaker); its name says to check-person.py what it is."""
    import wear
    from shape import TABBY
    V, F = b['V'], b['F'][(b['F'] < 13380).all(1)]
    trunk, arm, neck = share('chest', 'spine', 'pelvis'), share('upperarm.R'), J['neck01'][1]
    near = np.linalg.norm(V - J['upperarm01.R'], axis=1) < 0.18
    on = (V[:, 1] > neck - 0.42) & (V[:, 1] < np.where(V[:, 0] < -0.140, neck - 0.01, neck - 0.07)) & ((trunk > 0.6) | ((arm > 0.3) & near) | ((trunk + arm > 0.8) & near)) & (V[:, 0] < np.where(V[:, 1] > neck - 0.28, -0.085, 0.04))
    N = wear.normals(V, wear.tris(F))
    F = F[on[F].all(1)]
    ids, back = np.unique(F, return_inverse=True)
    F, N = back.reshape(-1, 4), N[ids]
    P = V[ids] - N * 0.0030
    uv = np.stack([UNDER[0] + 0.01 + 1.6 * (P[:, 2] - P[:, 2].min()).clip(0, 0.42), UNDER[1] + 0.005 + 0.18 * (P[:, 1].max() - P[:, 1]).clip(0, 0.42)], 1)
    p = wear.Piece(P, wear.tris(F), uv, N, b['W'][ids].astype(float))
    p.kind[:] = TABBY
    return p


def mended(s, col, high, x, y):
    """Two darns in yarn that did not quite match, and wine down his lap."""
    from shape import TUNIC_AT
    room = float(s['room'])
    for side, a, b, wide, seed in ((0, 0.125, 0.335, 0.019, 1), (1, -0.115, 0.300, 0.024, 2)):
        u, v = (x - TUNIC_AT[side][0]) * room - a, (y - TUNIC_AT[side][1]) * room - b
        near = (np.abs(u) < 0.05) & (np.abs(v) < 0.05)
        u, v = u[near], v[near]
        edge = np.maximum(np.abs(u + 0.0012 * np.sin(v * 900)), np.abs(v + 0.0012 * np.sin(u * 800 + seed)) * 0.9)
        on = smooth(edge, wide, wide - 0.0015)
        over = np.sin(u * 2 * math.pi / 0.0034) * np.sin(v * 2 * math.pi / 0.0034)
        col[near] = col[near] * (1 - 0.8 * on)[:, None] + rgb('#a98a52') * ((1 + 0.16 * over) * 0.8 * on)[:, None]
        high[near] += on * (0.0005 + 0.0004 * over)
    a, b = (x - TUNIC_AT[0][0]) * room, (y - TUNIC_AT[0][1]) * room
    for u, v, r in ((-0.060, 0.700, 0.030), (-0.022, 0.742, 0.012), (-0.085, 0.760, 0.008), (0.040, 0.420, 0.006), (0.052, 0.452, 0.004)):
        d = np.hypot(a - u, (b - v) * 0.8) * (1 + 0.05 * np.sin(3 * np.arctan2(b - v, a - u) + 40 * r) + 0.03 * np.sin(5 * np.arctan2(b - v, a - u) + 90 * r))
        wet = 0.42 * smooth(d, r, r * 0.80) * (0.75 + 0.25 * smooth(d, r * 0.5, r * 0.9))
        col = col * (1 - wet[..., None] * [0.72, 1.05, 0.80])
    return col


def paint(s, col, high, x, y, k):
    from gear import BELT, PURSE, THONG
    col = mended(s, col, high, x, y)
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = smith.ground(col[room].shape[:2], k * 1.6, 500, 0.15)
    col[room], high[room] = c, up
    smith.strip(col, high, k, BELT, (1.52, 0.060), (1.00, 0.040), 510, 0.50)
    smith.strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 520, 0.50, press=False)
    r = (slice(int(PURSE[1] * k), int((PURSE[1] + 0.31) * k)), slice(int((PURSE[0] - 0.004) * k), int((PURSE[0] + 0.364) * k)))
    c, up, _ = smith.ground(col[r].shape[:2], k * 1.7, 530, 0.20, smith.rgb('#7a5236'))
    col[r], high[r] = c, up * 1.7
    r = (slice(int((COUNTER[1] - 0.005) * k), int((COUNTER[1] + COUNTER[2] + 0.005) * k)), slice(int((COUNTER[0] - 0.005) * k), int((COUNTER[0] + 2 * COUNTER[2] + 0.005) * k)))
    from_mid = np.hypot((x[r] - COUNTER[0]) / COUNTER[2] % 1 - 0.5, (y[r] - COUNTER[1]) / COUNTER[2] - 0.5) / 0.46
    cloud, pore = grain(col[r].shape[:2], 9, seed=541), grain(col[r].shape[:2], 1.2, seed=542)
    worn = 0.30 * smooth(from_mid, 0.90, 0.74) * smooth(from_mid, 0.55, 0.72) + 0.16 * smooth(pore, 1.3, 2.2)      # dirt where the hollow begins, and in the bone's pores
    col[r] = rgb('#e2d8c0') * (1 + 0.035 * cloud)[..., None] * (1 - worn[..., None] * [0.7, 1.0, 1.3])
    high[r] = 0.00003 * pore
    r = tuple(slice(int((UNDER[i] - 0.006) * k), int((UNDER[i] + UNDER[i + 2] + 0.006) * k)) for i in (1, 0))
    col[r] = rgb('#6e5636') * (1 + 0.05 * grain(col[r].shape[:2], 6, seed=551) + 0.04 * grain(col[r].shape[:2], 1.5, seed=552))[..., None]      # the same wool, older and in the shade
    high[r] = 0
    return col, high

LIDS = ((0.0150, (0.0246, 0.0118), '#a27a5e', 0.75), (0.0070, (0.0226, 0.0068), '#8f745f', 0.75), (-0.0070, (0.0197, 0.0040), '#95715b', 0.50))      # as people/chat-a/own.py has them, for a darker skin


def skin(R, N, W, names, J, here):
    """Thirty years of sun and salt: dark on brow, nose and cheekbones, pale in the folds he laughs with, veins; the roots of hair and beard; salt cracks and ground in dirt on his hands."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    m, ends = face.measured()
    how = json.loads(str(np.load(sys.argv[sys.argv.index('--') + 4])['person']))['hair']
    eye, nose, y, head = m['eye'], m['nose'], R[:, 1], share('head')
    x = np.abs(R[:, 0])
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    fine, cloud, veins = [grain(here.shape, s, seed=650 + i)[here] for i, s in enumerate((1.6, 14, 5))]
    grows = hair_.scalp(*R.T, m, how.get('line', 0.0)) * head
    brow = hair_.browed(*R.T, m, how['brows'], how.get('tilt', 0.0)) * head
    jaw = hair_.kept(*R.T, m) * head
    inner = sum(hair_.kept(R[:, 0], y + up, R[:, 2] - back, m) for up, back in ((0.007, 0), (0.014, 0), (0, 0.008), (0.005, 0.016))) / 4      # the paint is lost toward its edge, and the hairs make that
    over = np.max([hair_.kept(R[:, 0], y - d, R[:, 2], m) * (1 - d / 0.019) for d in (0.003, 0.006, 0.009, 0.012, 0.015)], 0) * head * (1 - jaw.clip(0, 1)) * (R[:, 2] < m['mouth'][2] - 0.012)
    strewn = over * smooth(fine + 0.35 * cloud, 0.1, 1.3)     # single hairs' roots on the cheek over it, fewer the higher, so that it does not end on a line
    ear = np.exp(-(((y - eye[1] + 0.030) / 0.022) ** 2 + ((R[:, 2] - m['ear'][2] - 0.022) / 0.011) ** 2)) * (x > 0.045) * head      # a little shaved hair before his ears, from his temple to the beard
    lip = ball((0.0, (nose[1] + m['mouth'][1]) / 2 - 0.0005, m['mouth'][2]), 0.027, 0.0062, 0.030)
    hand, shin = share('hand.L', 'hand.R'), share('shin.L', 'shin.R', 'foot.L', 'foot.R')
    much = np.stack([0.66 * smooth(grows + 0.10 * fine, 0.25, 0.85), 0.60 * brow, 0.28 * hand * smooth(cloud + 0.5 * fine, 0.0, 1.7) + 0.22 * shin * smooth(cloud, 0.0, 1.8), 0.85 * face.corners(R, ends) * head, 0.85 * lip, np.maximum(0.70 * smooth(jaw + 0.16 * fine, 0.35, 1.05) * (0.25 + 0.75 * inner), np.maximum(0.30 * ear * (1 + 0.3 * fine).clip(0.4, 1.4), 0.55 * strewn))], 1).clip(0, 0.85)
    laid = np.stack([rgb(c) for c in ('#47413b', '#3c342d', '#5a4230', '#7a4a3c', '#241f1c', '#383531')])[much.argmax(1)]
    much = much.max(1)
    for up, r, hue, most in LIDS:
        w = most * np.exp(-(((x - eye[0]) / r[0]) ** 2 + ((y - eye[1] - up) / r[1]) ** 2) ** 2) * head * (1 - 0.8 * np.clip(brow, 0, 1)) * (R[:, 2] > eye[2] - 0.03)
        far = much * (1 - w)
        laid = (laid * far[:, None] + rgb(hue) * (1 + 0.03 * fine)[:, None] * w[:, None]) / np.maximum(far + w, 1e-9)[:, None]
        much = far + w
    burnt = np.maximum.reduce([ball((0.0, eye[1] + 0.045, eye[2] + 0.02), 0.050, 0.022, 0.05), ball((0.0, nose[1] + 0.012, nose[2]), 0.017, 0.024, 0.035), ball((0.040, eye[1] - 0.026, eye[2] - 0.01), 0.022, 0.014, 0.04)])
    thread = smooth(np.abs(veins), 0.10, 0.02) * np.maximum(ball((0.040, eye[1] - 0.030, eye[2] - 0.01), 0.018, 0.014, 0.04), 0.8 * ball((0.008, nose[1] + 0.004, nose[2]), 0.010, 0.010, 0.02))
    tint = np.array([0.97, 1.00, 0.98]) ** head[:, None] * (1 - 0.10 * (burnt * (0.8 + 0.2 * cloud.clip(-1, 1)))[:, None] * [0.6, 1.0, 1.1]) * (1 - 0.12 * thread[:, None] * [0.2, 1.0, 1.0])
    print('SKIN his own: hair grows on', round(float((grows > 0.5).mean()), 3))
    return 0.00002 * fine * brow, tint, laid, much, 0.10 * hand
