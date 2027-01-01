# What the old man at the tavern table has of his own: so far his skin. His face first (the lead's order), his cloth, purse and counter after it.
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'hearer')]
import face                                                  # noqa: E402
import hair as hair_                                         # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from wear import smooth                                      # noqa: E402

LIDS = ((0.0150, (0.0246, 0.0118), '#a27a5e', 0.75), (0.0070, (0.0226, 0.0068), '#8f745f', 0.75), (-0.0070, (0.0197, 0.0040), '#95715b', 0.50))      # as people/chat-a/own.py has them, for a darker skin


def skin(R, N, W, names, J, here):
    """Thirty years of sun and salt: dark on brow, nose and cheekbones, pale in the folds he laughs with, veins; a white scar down through his left eyebrow; the roots of hair and beard; salt cracks and ground in dirt on his hands."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    m, ends = face.measured()
    how = json.loads(str(np.load(sys.argv[sys.argv.index('--') + 4])['person']))['hair']
    eye, nose, side, y, head = m['eye'], m['nose'], R[:, 0], R[:, 1], share('head')
    x = np.abs(side)
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    fine, cloud, veins = [grain(here.shape, s, seed=650 + i)[here] for i, s in enumerate((1.6, 14, 5))]
    grows = hair_.scalp(*R.T, m, how.get('line', 0.0)) * head
    brow = hair_.browed(*R.T, m, how['brows'], how.get('tilt', 0.0)) * head
    scar = np.exp(-((side - eye[0] - 0.006 - 0.35 * (y - eye[1] - 0.020) - 0.0011 * np.sin(y * 420)) / (0.0010 + 0.0005 * np.sin(y * 260))) ** 2) * smooth(np.abs(y - eye[1] - 0.019), 0.013, 0.006) * head * (R[:, 2] > eye[2] - 0.03)
    lip = ball((0.0, (nose[1] + m['mouth'][1]) / 2 - 0.0005, m['mouth'][2]), 0.027, 0.0062, 0.030)
    hand, shin = share('hand.L', 'hand.R'), share('shin.L', 'shin.R', 'foot.L', 'foot.R')
    much = np.stack([0.66 * smooth(grows + 0.10 * fine, 0.25, 0.85), 0.60 * brow * (1 - scar), 0.28 * hand * smooth(cloud + 0.5 * fine, 0.0, 1.7) + 0.22 * shin * smooth(cloud, 0.0, 1.8), 0.85 * face.corners(R, ends) * head, 0.78 * lip], 1).clip(0, 0.85)
    laid = np.stack([rgb(c) for c in ('#47413b', '#3c342d', '#5a4230', '#7a4a3c', '#2a2420')])[much.argmax(1)]
    much = much.max(1)
    for up, r, hue, most in LIDS:
        w = most * np.exp(-(((x - eye[0]) / r[0]) ** 2 + ((y - eye[1] - up) / r[1]) ** 2) ** 2) * head * (1 - 0.8 * np.clip(brow, 0, 1)) * (R[:, 2] > eye[2] - 0.03)
        far = much * (1 - w)
        laid = (laid * far[:, None] + rgb(hue) * (1 + 0.03 * fine)[:, None] * w[:, None]) / np.maximum(far + w, 1e-9)[:, None]
        much = far + w
    w = 0.42 * scar
    laid, much = (laid * (much * (1 - w))[:, None] + rgb('#b98f78') * w[:, None]) / np.maximum(much * (1 - w) + w, 1e-9)[:, None], much * (1 - w) + w
    burnt = np.maximum.reduce([ball((0.0, eye[1] + 0.045, eye[2] + 0.02), 0.050, 0.022, 0.05), ball((0.0, nose[1] + 0.012, nose[2]), 0.017, 0.024, 0.035), ball((0.040, eye[1] - 0.026, eye[2] - 0.01), 0.022, 0.014, 0.04)])
    thread = smooth(np.abs(veins), 0.10, 0.02) * np.maximum(ball((0.040, eye[1] - 0.030, eye[2] - 0.01), 0.018, 0.014, 0.04), 0.8 * ball((0.008, nose[1] + 0.004, nose[2]), 0.010, 0.010, 0.02))
    tint = np.array([0.97, 1.00, 0.98]) ** head[:, None] * (1 - 0.10 * (burnt * (0.8 + 0.2 * cloud.clip(-1, 1)))[:, None] * [0.6, 1.0, 1.1]) * (1 - 0.12 * thread[:, None] * [0.2, 1.0, 1.0])
    print('SKIN his own: hair grows on', round(float((grows > 0.5).mean()), 3))
    return 0.00002 * fine * brow - 0.0003 * scar, tint, laid, much, 0.10 * hand
