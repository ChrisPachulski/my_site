"""Lays the fallen tunic over both his shoulders beside the slit: his skin came through there in two small places.
fall.sh runs it after every fall, with TUNIC and BODY, the two .npz files of make-person.sh; it writes TUNIC anew, once only."""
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
ACROSS, DOWN, SOFT = (0.048, 0.165), 0.080, 0.026             # metres of the cloth as it lies flat: to either side of his middle, from the shoulder's seam, and how wide the edge of it is
TURNS, CLEAR = 600, 0.0060                                    # rounds of evening; metres off the skin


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


def loosened(cloth: np.ndarray, much: np.ndarray, even: csr_matrix, skin: np.ndarray, out: np.ndarray) -> np.ndarray:
    """The cloth evened where much says so, and kept off the skin."""
    now, tree, on = cloth.copy(), cKDTree(skin), np.flatnonzero(much > 0.01)
    for turn in range(TURNS):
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
if 'loosened' not in tunic:
    flat = tunic['rest']
    much = step(np.abs(flat[:, 0]), ACROSS[0], ACROSS[0] + SOFT) * step(-np.abs(flat[:, 0]), -ACROSS[1], SOFT - ACROSS[1]) * step(flat[:, 1], -DOWN, SOFT - DOWN)
    nape = (flat[:, 2] < -0.1) * step(-np.abs(flat[:, 0]), -0.060, -0.040) * step(flat[:, 1], -0.055, -0.030) * step(-flat[:, 1], 0.004, 0.012)
    much = np.maximum(much, nape)
    whole = body['F'][(body['F'] < 13380).all(1)]             # MakeHuman's own skin comes first in its file
    moved = loosened(tunic['X'], much, mean_of_neighbours(tunic['quads'], len(flat)), *skin_of(body['V'][:13380], whole)) - tunic['X']
    np.savez_compressed(os.environ['TUNIC'], **{**tunic, 'X': tunic['X'] + moved, 'act': tunic['act'] + moved, 'loosened': True})
    print('LOOSENED', int((np.linalg.norm(moved, axis=1) > 0.0005).sum()), 'corners, at most', round(float(np.linalg.norm(moved, axis=1).max()) * 1000, 1), 'mm')
else:
    print('LOOSENED before')
