# What the young man at the tavern table has of his own: so far his skin. His face first (the lead's order), his cloth and his wrist band after it.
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

LIDS = ((0.0150, (0.0246, 0.0118), '#a9805f', 0.80), (0.0070, (0.0226, 0.0068), '#967a62', 0.80), (-0.0070, (0.0197, 0.0040), '#9c7860', 0.55))


def skin(R, N, W, names, J, here):
    """Dark where his hair, brows and beard grow, the brows all but met; olive, browner on nose and cheekbones; his lids painted against the orange that the light in the sockets makes, as people/chat-a/own.py has it; harness oil in his hands."""
    share = lambda *q: W[:, [names.index(i) for i in q]].sum(1)      # noqa: E731
    m, ends = face.measured()
    how = json.loads(str(np.load(sys.argv[sys.argv.index('--') + 4])['person']))['hair']
    eye, nose, x, y, head = m['eye'], m['nose'], np.abs(R[:, 0]), R[:, 1], share('head')
    ball = lambda at, *r: np.exp(-(((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((R[:, 2] - at[2]) / r[2]) ** 2)) * head      # noqa: E731
    fine, cloud = [grain(here.shape, s, seed=550 + i)[here] for i, s in enumerate((1.6, 14))]
    grows = hair_.scalp(*R.T, m, how.get('line', 0.0)) * head
    brow = hair_.browed(*R.T, m, how['brows'], how.get('tilt', 0.0)) * head
    meet = ball((0.0, eye[1] + 0.017, nose[2]), 0.009, 0.0055, 0.04)
    jaw = hair_.jaw(*R.T, m) * head
    lip = ball((0.0, (nose[1] + m['mouth'][1]) / 2 - 0.001, m['mouth'][2]), 0.026, 0.0065, 0.030)
    shaved = np.maximum(jaw, 0.9 * lip) * (0.80 + 0.20 * fine.clip(-1, 1))
    hand = share('hand.L', 'hand.R')
    much = np.stack([0.94 * smooth(grows + 0.10 * fine, 0.25, 0.80), 0.55 * np.maximum(brow, 0.45 * meet), 0.34 * shaved, 0.22 * hand * smooth(cloud + 0.5 * fine, 0.1, 1.8) + 0.20 * share('shin.L', 'shin.R') * smooth(cloud, 0.0, 1.8), 0.85 * face.corners(R, ends) * head], 1).clip(0, 0.94)
    laid = np.stack([rgb(c) for c in ('#1b130f', '#2a1c14', '#4a3a30', '#5c4632', '#8a5244')])[much.argmax(1)]
    much = much.max(1)
    for up, r, hue, most in LIDS:
        w = most * np.exp(-(((x - eye[0]) / r[0]) ** 2 + ((y - eye[1] - up) / r[1]) ** 2) ** 2) * head * (1 - 0.8 * np.clip(brow, 0, 1)) * (R[:, 2] > eye[2] - 0.03)
        far = much * (1 - w)
        laid = (laid * far[:, None] + rgb(hue) * (1 + 0.03 * fine)[:, None] * w[:, None]) / np.maximum(far + w, 1e-9)[:, None]
        much = far + w
    sun = np.maximum(ball((0.0, nose[1] + 0.014, nose[2]), 0.015, 0.024, 0.035), ball((0.038, eye[1] - 0.028, eye[2] - 0.01), 0.022, 0.014, 0.04))
    tint = np.array([0.97, 1.01, 0.97]) ** head[:, None] * (1 - 0.07 * (sun * (0.8 + 0.2 * cloud.clip(-1, 1)))[:, None] * [0.7, 1.0, 1.1])
    print('SKIN his own: hair grows on', round(float((grows > 0.5).mean()), 3))
    return 0.00002 * fine * brow, tint, laid, much, 0.08 * hand
