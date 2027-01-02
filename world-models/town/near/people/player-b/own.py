# What the young man at the tavern table has of his own: a belt, a band on his right wrist, the yellow edge of his tunic, and his skin. Leather is the smith's (people/talk-b), the edge the teller's.
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'hearer')]
sys.path.append(os.path.join(HERE, '..', 'talk-b'))
import face                                                  # noqa: E402
import hair as hair_                                         # noqa: E402
from paint import grain, rgb                                 # noqa: E402
from wear import smooth                                      # noqa: E402



def theirs(who):
    """Another one's own.py."""
    spec = importlib.util.spec_from_file_location('own_of_' + who.replace('-', '_'), os.path.join(HERE, '..', who, 'own.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pieces(b, J, share, X, Q, folder, size):
    import gear
    import wear
    from shape import lent
    V, W, names = b['V'], b['W'].astype(float), [str(n) for n in b['names']]
    tie = float(json.loads(str(np.load(folder + '/tunic.npz')['cut']))['at'])
    out = {'belt': gear.belt(theirs('player-a').drawn_in(X[np.abs(X[:, 0]) < 0.235 * size], tie), tie)[0]}
    out['belt'].W = lent(out['belt'].V, None, V, W, (np.arange(len(V)) < 13380) & (share('pelvis', 'spine', 'chest') > 0.9), 12)
    out['band'] = gear.band(wear.tree((V[:13380], b['F'][(share('forearm.R', 'hand.R')[b['F']] > 0.3).all(1)])), J, 'R', 0)
    out['band'].W = np.tile(np.eye(len(names))[names.index('forearm.R')], (len(out['band'].V), 1))
    for n, p in out.items():
        print('HIS', n, p.V.min(0).round(3), p.V.max(0).round(3), len(p.T))
    return out


def paint(s, col, high, x, y, k):
    from gear import BAND, BELT, THONG
    smith, teller = theirs('talk-b'), theirs('teller')
    col = teller.border(s, col, x, y, '#c9ae68', 0.0)
    room = (slice(0, int(1.35 * k)), slice(0, col.shape[1]))
    c, up, _ = smith.ground(col[room].shape[:2], k * 1.6, 600, 0.15)
    col[room], high[room] = c, up
    smith.strip(col, high, k, BELT, (1.52, 0.060), (1.00, 0.040), 610, 0.55)
    smith.strip(col, high, k, THONG, (0.60, 0.018), (0.60, 0.012), 620, 0.45, press=False)
    smith.strip(col, high, k, BAND, (0.44, 0.092), (0.200, 0.055), 630, 0.30)
    return col, high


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
