# What the two on the bench both need of a face: where a mouth's corners are and how they are kept from being black, and lids in the cheek's own tone. For skin() in an own.py.
import sys

import numpy as np

import skin as skin_


def seen():
    """(his corners at rest in the size paint.py measures a head in, landmarks, the squares of skin it keeps), from paint.py's BODY.npz and SHAPE.npz."""
    b, s = [np.load(sys.argv[sys.argv.index('--') + i]) for i in (3, 4)]
    rest, F, FT = b['rest'], s['skin'], s['skinT']
    lab = skin_.connected(FT, len(b['uv']))[FT[:, 0]]          # without the inside of the mouth, which skin.py leaves out just so
    dim = (s['sb'][F].mean(1) < 0.16) & (b['W'][F][..., list(b['names']).index('head')].mean(1) > 0.5)
    F = F[np.array([dim[lab == i].mean() < 0.6 for i in range(lab.max() + 1)])[lab]]
    m = skin_.landmarks(rest)
    less = float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2
    return rest / less, skin_.landmarks(rest / less), F


def measured():
    """(landmarks as paint.py measures a head, where the two corners of the mouth are)."""
    rest, m, F = seen()
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    k, many = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    rim = np.unique(k[(many == 1) & (k[:, 0] != k[:, 1])])      # the lips' rim, as skin.py's shut() finds it
    q = rest[rim] - [0, m['mouth'][1], m['mouth'][2]]
    q = rest[rim[(np.abs(q[:, 0]) < 0.040) & (np.abs(q[:, 1]) < 0.016) & (q[:, 2] > -0.050)]]
    ends = np.stack([q[q[:, 0].argmin()], q[q[:, 0].argmax()]])
    print('MOUTH half', round(float(np.ptp(ends[:, 0]) / 2), 4), 'corners at', ends.round(4).tolist())
    return m, ends


def corners(R, ends):
    """How much of the lip's colour each spot has at the two corners of the mouth, where the lips part over the dark inside: one saw a black pinhole at each."""
    return np.maximum.reduce([np.exp(-(((R[:, 0] - c[0] * 0.98) / 0.0050) ** 2 + ((R[:, 1] - c[1]) / 0.0036) ** 2 + ((R[:, 2] - c[2]) / 0.016) ** 2) ** 2) for c in ends])


def speaking(R, ends):
    """How dark each spot is where the lips of one who is talking stand a little apart: skin.py shuts everybody's, so it is drawn, widest in the middle and lost before the corners."""
    rest, m, F = seen()
    shut = skin_.shut(rest, F, m)
    off, _ = shut[1](*R.T)
    x = np.abs(R[:, 0]) / (np.ptp(ends[:, 0]) / 2)
    return np.exp(-(off / (0.0003 + 0.0011 * np.clip(1 - x ** 2, 0, 1))) ** 4) * np.clip((0.86 - x) / 0.22, 0, 1)


def plugs(b, ends, less, place):
    """Two small cushions of lip behind the corners of the mouth, where between the lips one saw through to the dark of the head. ends, less: what measured() and skin.py's SCALE say of him; place: (x, y, how large) on the cloths' sheet."""
    import wear                                              # Blender's, and only shape.py is there when this is asked
    u, v = np.meshgrid(np.linspace(0, np.pi, 7), np.linspace(0, 2 * np.pi, 11), indexing='ij')
    ball = np.stack([np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)], -1).reshape(-1, 3)
    I = np.arange(77).reshape(7, 11)                          # noqa: E741
    p, q, r, s = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    T = np.concatenate([np.stack([p, q, r], 1), np.stack([p, r, s], 1)])
    A, out = b['JM'][[str(n) for n in b['jnames']].index('head')], []
    for c in np.asarray(ends):
        at = (c + [-0.0038 * np.sign(c[0]), -0.0004, 0.0015]) * less      # the rim of the opening is 4 to 6 mm before the corner that measured() finds
        V = (ball * [0.0036, 0.0022, 0.0026] + at) @ A[:3, :3].T + A[:3, 3]
        N = ball @ A[:3, :3].T
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        t = T if (f * N[T].sum(1)).sum() > 0 else T[:, ::-1]
        out.append(wear.Piece(V, t, np.stack([place[0] + place[2] * (0.5 + 0.4 * ball[:, 0]), place[1] + place[2] * (0.5 + 0.4 * ball[:, 1])], 1), N, np.zeros((77, 1))))
    return wear.joined(out)


def lids(R, m):
    """The upper lid, from the lashes to the fold."""
    x, y, z = np.abs(R[:, 0]) - m['eye'][0], R[:, 1] - m['eye'][1], R[:, 2] - m['eye'][2]
    return np.exp(-((x / 0.020) ** 2 + ((y - 0.0075) / 0.0075) ** 2) ** 2) * (z > -0.02)
