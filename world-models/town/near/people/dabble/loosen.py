"""Loosens the sharp fold on top of his left shoulder in the fallen tunic, into which one looked from before him as into a hole, and the ragged one under it on his breast.
fall.sh runs it after every fall, with TUNIC and BODY, the two .npz files of make-person.sh; it writes TUNIC anew, each place once only."""
###############
# imports
###############
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np  # noqa: E402
from scipy.sparse import coo_matrix, diags  # noqa: E402
from scipy.sparse import csr_matrix  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

###############
# where, and how much
###############
ACROSS, DOWN, SOFT = (0.020, 0.172), 0.066, 0.022         # metres of the cloth as it lies flat: from his middle, from the shoulder's seam, and how wide the edge of it is
CREASE, FAINT = ((0.040, 0.200), (0.040, 0.210)), 0.080   # the second place, on the front alone: from his middle, from the shoulder's seam; and how wide its lower edge is
TURNS, CREASE_TURNS, CLEAR = 300, 90, 0.0040              # rounds of evening in the one and the other; metres off the skin


###############
# functions
###############
def step(x: np.ndarray, low: float, high: float) -> np.ndarray:
    """0 below low, 1 above high, soft between."""
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def mean_of_neighbours(quads: np.ndarray, count: int) -> csr_matrix:
    """The matrix that puts each corner in the middle of those it is joined to."""
    a, b = quads.ravel(), np.roll(quads, -1, axis=1).ravel()
    link = ((coo_matrix((np.ones(len(a)), (a, b)), shape=(count, count)) + coo_matrix((np.ones(len(a)), (b, a)), shape=(count, count))).tocsr() > 0).astype(float)
    return diags(1 / np.maximum(np.asarray(link.sum(1)).ravel(), 1)) @ link


def skin_of(places: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """His skin's corners and which way each faces."""
    tri = np.concatenate([faces[:, [0, 1, 2]], faces[:, [0, 2, 3]]])
    flat = np.cross(places[tri[:, 1]] - places[tri[:, 0]], places[tri[:, 2]] - places[tri[:, 0]])
    out = sum(np.stack([np.bincount(tri[:, k], flat[:, c], len(places)) for c in range(3)], 1) for k in range(3))
    return places, out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def loosened(cloth: np.ndarray, much: np.ndarray, even: csr_matrix, skin: np.ndarray, out: np.ndarray, turns: int) -> np.ndarray:
    """The cloth evened where much says so, and kept off the skin."""
    now, tree, on = cloth.copy(), cKDTree(skin), np.flatnonzero(much > 0.01)
    for turn in range(turns):
        now = now + 0.5 * much[:, None] * (even @ now - now)
        if turn % 10 == 9:
            near = tree.query(now[on], k=6)[1]
            off = ((now[on][:, None] - skin[near]) * out[near]).sum(2).mean(1)
            way = out[near].mean(1)
            now[on] += way * (np.clip(CLEAR - off, 0, 0.002) * much[on])[:, None]
    return now


###############
# run
###############
tunic, body = dict(np.load(os.environ['TUNIC'])), np.load(os.environ['BODY'])
flat, whole = tunic['rest'], body['F'][(body['F'] < 13380).all(1)]      # MakeHuman's own skin comes first in its file
shoulder = step(flat[:, 0], ACROSS[0], ACROSS[0] + SOFT) * step(-flat[:, 0], -ACROSS[1], SOFT - ACROSS[1]) * step(flat[:, 1], -DOWN, SOFT - DOWN)
breast = (flat[:, 2] > 0) * step(flat[:, 0], CREASE[0][0], CREASE[0][0] + SOFT) * step(-flat[:, 0], -CREASE[0][1], SOFT - CREASE[0][1]) * step(-flat[:, 1], CREASE[1][0], CREASE[1][0] + SOFT) * step(flat[:, 1], -CREASE[1][1], FAINT - CREASE[1][1])
done = int(tunic.get('loosened', 0))                          # how many of the places are done in this file
now = tunic['X']
for much, turns in ((shoulder, TURNS), (breast, CREASE_TURNS))[done:]:
    now = loosened(now, much, mean_of_neighbours(tunic['quads'], len(flat)), *skin_of(body['V'][:13380], whole), turns)
moved = now - tunic['X']
np.savez_compressed(os.environ['TUNIC'], **{**tunic, 'X': now, 'act': tunic['act'] + moved, 'loosened': 2})
print('LOOSENED', 2 - done, 'places,', int((np.linalg.norm(moved, axis=1) > 0.0005).sum()), 'corners, at most', round(float(np.linalg.norm(moved, axis=1).max()) * 1000, 1), 'mm')
