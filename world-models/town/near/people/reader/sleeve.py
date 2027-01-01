# His right arm came through the edge of its sleeve as his hand goes down the roll: the cloth is lifted off the arm, in the pose he holds and at the other end of what he does.
#   python3.11 people/reader/sleeve.py -- BODY.npz TUNIC.npz      run from near/
import sys

import numpy as np
from scipy.spatial import cKDTree

OFF, NEAR, ROUNDS = 0.006, 0.030, 6                          # metres: how far off the arm it lies at least, and how near it has to be to count as on it


def normals(V: np.ndarray, T: np.ndarray) -> np.ndarray:
    n, out = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), np.zeros_like(V)
    for k in range(3):
        np.add.at(out, T[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def eased(X: np.ndarray, E: np.ndarray, times: int) -> np.ndarray:
    n = np.maximum(np.bincount(E.ravel(), minlength=len(X)), 1)[:, None]
    for _ in range(times):
        s = np.zeros_like(X)
        np.add.at(s, E[:, 0], X[E[:, 1]])
        np.add.at(s, E[:, 1], X[E[:, 0]])
        X = X + 0.35 * (s / n - X)
    return X


def lifted(X: np.ndarray, V: np.ndarray, T: np.ndarray, arm: np.ndarray, E: np.ndarray) -> np.ndarray:
    N, tree, X = normals(V, T)[arm], cKDTree(V[arm]), X.copy()
    for _ in range(ROUNDS):
        far, i = tree.query(X)
        short = np.where(far < NEAR, np.maximum(OFF - ((X - V[arm][i]) * N[i]).sum(1), 0), 0)
        X += eased(N[i] * short[:, None], E, 1)
    print('SLEEVE', int((short > 0.001).sum()), 'corners still nearer than', OFF - 0.001)
    return X


body, tunic = sys.argv[sys.argv.index('--') + 1:]
b, t = dict(np.load(body)), dict(np.load(tunic, allow_pickle=True))
names, W = [str(n) for n in b['names']], b['W'].astype(float)
F = np.asarray(b['F'])
T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F
E = np.unique(np.sort(np.concatenate([t['quads'][:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0)
arm = np.flatnonzero((np.arange(len(W)) < 13380) & (W[:, [names.index('upperarm.R'), names.index('forearm.R')]].sum(1) > 0.9))
M = np.einsum('ij,jkl->ikl', W, b['act'])
then = (M[:, :3, :3] @ b['V'][..., None])[..., 0] + M[:, :3, 3]
t['X'], t['act'] = lifted(t['X'], b['V'], T, arm, E), lifted(t['act'], then, T, arm, E)
np.savez_compressed(tunic, **t)
