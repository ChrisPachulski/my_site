# What is hers on her skin: nails, flour to above the wrists and in every crease, knuckles red from the washing. The nails are the porter's (people/knot-b/own.py), paler.
import numpy as np

from paint import grain, rgb
from wear import smooth, unit


def nails(R, N, i, J, s, out, K, mid, laid, much, tint, more, dull):
    for f in range(1, 6):
        a, c = J[f'finger{f}-2.{s}'], J[f'finger{f}-3.{s}']
        way = unit(c - a)
        r = R[i] - c
        u = r @ way
        mine = (u > 0.002) & (np.linalg.norm(r - u[:, None] * way, axis=1) < 0.0115)
        if mine.sum() < 50:
            continue
        tip = np.percentile(u[mine], 99.5)
        up = unit(out - way * (out @ way))
        if f == 1:                                            # the thumb's looks to its own side
            to = unit(np.cross(way, np.cross(out, way)) - 0.9 * unit(K[3] - K[0]))
            at = mine & (N[i] @ to > 0.8)
            up = unit(np.mean(N[i][at], axis=0)) if at.any() else up
        side = np.cross(way, up)
        wide, long = ((0.0054, 0.0068), (0.0046, 0.0057), (0.0048, 0.0061), (0.0045, 0.0058), (0.0037, 0.0047))[f - 1]
        m, w = (u - (tip - long * 1.08)) / long, (r @ side) / wide
        box = (np.abs(np.clip(m, -1.5, 1.5)) ** 2.6 + np.abs(w) ** 3.2) ** (1 / 2.9)
        face = smooth(N[i] @ up, -0.05, 0.25) * mine
        nail, fold = smooth(box, 1.03, 0.94) * face, np.exp(-((box - 1.08) / 0.09) ** 2) * face
        hue = rgb('#a87866') * (1 + 0.04 * mid[i])[:, None]
        for on, dye in ((0.40 * smooth(np.hypot((m + 1.0) / 0.62, w / 0.75), 1.0, 0.8), '#bb9584'), (0.65 * smooth(m, 0.76, 0.88), '#c2ae98')):
            hue = hue * (1 - on[:, None]) + rgb(dye) * on[:, None]
        laid[i] = laid[i] * (1 - nail)[:, None] + hue * nail[:, None]
        much[i] = np.maximum(much[i] * (1 - nail), 0.80 * nail)
        tint[i] *= 1 - 0.24 * fold[:, None]
        more[i] += 0.00020 * nail + nail * 0.00006 * np.sin(w * 11) - 0.00026 * fold      # with the years they get ridges
        dull[i] -= 0.18 * nail


def skin(R, N, W, names, J, here):
    n = len(R)
    noise = lambda *q, seed: grain(here.shape, *q, seed=seed)[here]      # noqa: E731
    slow, mid, fine, dot = noise(30, seed=271), noise(7, seed=272), noise(2.2, seed=273), noise(1.0, seed=274)
    on = lambda *q: W[:, [names.index(b) for b in q]].sum(1)      # noqa: E731
    more, tint, laid, much, dull = np.zeros(n), np.ones((n, 3)), np.broadcast_to(rgb('#cfc4b0'), (n, 3)).copy(), np.zeros(n), np.zeros(n)
    for s in 'LR':
        hand = on('hand.' + s)
        i = np.flatnonzero(hand > 0.3)
        wrist, K = J['wrist.' + s], [J[f'finger{f}-1.{s}'] for f in (2, 3, 4, 5)]
        ahead = unit((K[1] + K[2]) / 2 - wrist)
        out = unit(np.cross(K[0] - K[3], ahead))
        out = out * -np.sign(out @ (J['finger3-3.' + s] - K[1]))
        back = smooth(N[i] @ out, -0.05, 0.45)
        red = np.zeros(len(i))
        for f in range(2, 6):
            for j in (1, 2):
                red = np.maximum(red, np.exp(-(np.linalg.norm(R[i] - J[f'finger{f}-{j}.{s}'], axis=1) / 0.012) ** 2))
        tint[i] *= 1 - (0.75 * red * back)[:, None] * [0.04, 0.24, 0.22]
        # flour: thick in the creases, thin on what is rubbed, ending in a ragged line above the wrist
        up = -(R - wrist) @ ahead
        flour = on('hand.' + s, 'forearm.' + s) * smooth(up + 0.014 * slow + 0.006 * mid, 0.095, 0.020) * smooth(slow + 0.8 * mid + 0.5 * fine, -0.9, 1.7) * smooth(dot + 0.5 * fine, -1.4, 0.8)
        flour[i] *= 0.55 + 0.45 * (1 - back) + 0.35 * red * back
        much = np.maximum(much, 0.50 * np.clip(flour, 0, 1))
        dull += 0.16 * np.clip(flour, 0, 1)
        nails(R, N, i, J, s, out, K, mid, laid, much, tint, more, dull)
    for s in 'LR':                                            # the picture's lids are as brown as if they were painted
        e = R - J['eye.' + s]
        lid = np.exp(-(e[:, 0] / 0.022) ** 2 - ((e[:, 1] - 0.017) / 0.012) ** 2) * (e[:, 2] > -0.02) * on('head')
        tint *= 1 + lid[:, None] * [0.17, 0.38, 0.75]
    for s in 'LR':                                            # and grey brows leave the skin under them blue
        e = R - J['eye.' + s]
        brow = np.exp(-(e[:, 0] / 0.026) ** 4 - ((e[:, 1] - 0.031) / 0.011) ** 2) * (e[:, 2] > -0.02) * on('head')
        tint *= 1 - brow[:, None] * [0.02, 0.10, 0.23]
    # one smear where she put back a hair with the back of her hand
    e = J['eye.R']
    smear = np.exp(-(((R[:, 0] - e[0] + 0.026) * 0.8 + (R[:, 1] - e[1] - 0.030) * 0.6) / 0.017) ** 2 - ((-(R[:, 0] - e[0] + 0.026) * 0.6 + (R[:, 1] - e[1] - 0.030) * 0.8) / 0.0055) ** 2) * (R[:, 2] > e[2] - 0.05) * on('head')
    smear *= smooth(mid + 0.7 * fine, -1.0, 1.2)
    much = np.maximum(much, 0.55 * smear)
    dull += 0.12 * smear
    return more, tint, laid, much, dull
