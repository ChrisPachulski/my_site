"""One pinch of the teller's tunic drawn out: at his left armpit the top of a fold stood open, and close by it looked like a torn hole.

python3.11 people/teller/ease.py -- TUNIC.npz BODY.npz OUT.npz X Y Z ROUND      run from near/, after laid.py; place and round in metres, in the cloth's own frame
"""
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

OFF, TIMES = 0.006, 60                                       # metres kept between his skin and the cloth; how often each corner goes toward the middle of its neighbours


def eased(at, edges, much, times=TIMES):
    """The corners drawn toward their neighbours' middle, each by as much as it may go."""
    many = np.maximum(np.bincount(edges.ravel(), minlength=len(at)), 1)[:, None]
    for _ in range(times):
        s = np.zeros_like(at)
        np.add.at(s, edges[:, 0], at[edges[:, 1]])
        np.add.at(s, edges[:, 1], at[edges[:, 0]])
        at = at + 0.5 * much[:, None] * (s / many - at)
    return at


def doubled(at, quads, place, round_):
    """How many edges near the place have the cloth turned back on itself."""
    f = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    n = np.cross(at[f[:, 1]] - at[f[:, 0]], at[f[:, 2]] - at[f[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    who, order = np.tile(np.arange(len(f)), 3), np.lexsort((e[:, 1], e[:, 0]))
    e, who = e[order], who[order]
    same = np.flatnonzero((e[1:] == e[:-1]).all(1))
    near = np.linalg.norm(at[e[same]].mean(1) - place, axis=1) < round_
    return int(((n[who[same]] * n[who[same + 1]]).sum(1)[near] < -0.3).sum())


if __name__ == '__main__':
    tunic, body, out, *where = sys.argv[sys.argv.index('--') + 1:]
    *place, round_ = map(float, where)
    t, b = dict(np.load(tunic, allow_pickle=True)), np.load(body)
    quads, skin = t['quads'], b['V']
    edges = np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]])
    far = np.linalg.norm(t['X'] - place, axis=1) / round_
    much = np.clip(2 * (1 - far), 0, 1)
    much[t['pin']] = 0
    faces = np.concatenate([b['F'][:, [0, 1, 2]], b['F'][:, [0, 2, 3]]])
    out_ = np.zeros_like(skin)
    for k in range(3):
        np.add.at(out_, faces[:, k], np.cross(skin[faces[:, 1]] - skin[faces[:, 0]], skin[faces[:, 2]] - skin[faces[:, 0]]))
    out_ /= np.maximum(np.linalg.norm(out_, axis=1), 1e-12)[:, None]
    went = eased(t['X'], edges, much) - t['X']
    new = t['X'] + went
    d, i = cKDTree(skin).query(new)
    over = ((new - skin[i]) * out_[i]).sum(1)
    short = np.where((much > 0) & (d < 0.03), np.maximum(OFF - over, 0), 0)
    new += short[:, None] * out_[i]
    print('EASED', int((much > 0).sum()), 'corners, at most', round(1000 * np.linalg.norm(new - t['X'], axis=1).max(), 1), 'mm; doubled', doubled(t['X'], quads, place, round_), 'then', doubled(new, quads, place, round_),
          '; held off his skin', int((short > 0).sum()))
    t['act'] = t['act'] + (new - t['X'])
    t['X'] = new
    np.savez(out, **t)
