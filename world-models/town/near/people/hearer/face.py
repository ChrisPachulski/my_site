# What the two on the bench both need of a face: where a mouth's corners are and how they are kept from being black, and lids in the cheek's own tone. For skin() in an own.py.
import sys

import numpy as np

import skin as skin_


def measured():
    """(landmarks as paint.py measures a head, half the breadth of the mouth, how high and how far forward its corners are), from paint.py's BODY.npz."""
    b, s = [np.load(sys.argv[sys.argv.index('--') + i]) for i in (3, 4)]
    rest, F, FT = b['rest'], s['skin'], s['skinT']
    lab = skin_.connected(FT, len(b['uv']))[FT[:, 0]]          # without the inside of the mouth, which skin.py leaves out just so
    dim = (s['sb'][F].mean(1) < 0.16) & (b['W'][F][..., list(b['names']).index('head')].mean(1) > 0.5)
    F = F[np.array([dim[lab == i].mean() < 0.6 for i in range(lab.max() + 1)])[lab]]
    m = skin_.landmarks(rest)
    less = float(m['eye'][0] / 0.030 + (m['crown'][1] - m['eye'][1]) / 0.114) / 2
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    k, many = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    rim = np.unique(k[(many == 1) & (k[:, 0] != k[:, 1])])      # the lips' rim, as skin.py's shut() finds it
    q = rest[rim] - [0, m['mouth'][1], m['mouth'][2]]
    q = rest[rim[(np.abs(q[:, 0]) < 0.040) & (np.abs(q[:, 1]) < 0.016) & (q[:, 2] > -0.050)]] / less
    ends = np.stack([q[q[:, 0].argmin()], q[q[:, 0].argmax()]])
    print('MOUTH half', round(float(np.ptp(ends[:, 0]) / 2), 4), 'corners at', ends.round(4).tolist())
    return skin_.landmarks(rest / less), ends


def corners(R, ends):
    """How much of the lip's colour each spot has at the two corners of the mouth, where the lips part over the dark inside: one saw a black pinhole at each."""
    return np.maximum.reduce([np.exp(-(((R[:, 0] - c[0] * 0.98) / 0.0050) ** 2 + ((R[:, 1] - c[1]) / 0.0036) ** 2 + ((R[:, 2] - c[2]) / 0.016) ** 2) ** 2) for c in ends])


def lids(R, m):
    """The upper lid, from the lashes to the fold."""
    x, y, z = np.abs(R[:, 0]) - m['eye'][0], R[:, 1] - m['eye'][1], R[:, 2] - m['eye'][2]
    return np.exp(-((x / 0.020) ** 2 + ((y - 0.0075) / 0.0075) ** 2) ** 2) * (z > -0.02)
