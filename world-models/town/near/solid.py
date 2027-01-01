# What stands about somebody and does not give: a fountain's rim they lean over, a counter, a bench. Their cloths fall on it as they fall on their body.
#   "rests" in person.json: [{"from": [-0.7, 0, 0.137], "to": [0.7, 0.82, 0.68], "round": 0.03}, ...]      boxes in their own frame: metres, y up from under their feet, z the way they face, x their left
#   "round": how round its edges are, 0.02 if it is not said      "comes": [0, 0, 0.35], from where it is moved up to them while they still stand straight (before them; for a bench behind them z is below 0)
import numpy as np


def box(low, high, r, step=0.04):
    """(V, triangles) of a box with round edges, facing out."""
    low, high = np.array(low, float), np.array(high, float)
    if (high <= low).any():
        raise SystemExit(f'rests: {low.tolist()} is not below {high.tolist()}')
    r = min(r, (high - low).min() / 2 - 1e-4)
    bend = r * (1 - np.cos(np.linspace(0, np.pi / 2, 5)))
    ticks = [np.unique(np.round(np.concatenate([a + bend, np.linspace(a + r, b - r, max(2, int((b - a) / step))), b - bend]), 6)) for a, b in zip(low, high)]
    V, T = [], []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        for end, out in ((low[k], -1), (high[k], 1)):
            A, B = np.meshgrid(ticks[i], ticks[j], indexing='ij')
            p = np.zeros((A.size, 3))
            p[:, i], p[:, j], p[:, k] = A.ravel(), B.ravel(), end
            I = np.arange(A.size).reshape(A.shape) + sum(len(v) for v in V)      # noqa: E741
            a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
            t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
            V.append(p)
            T.append(t if out > 0 else t[:, ::-1])
    V, T = np.concatenate(V), np.concatenate(T)
    core = np.clip(V, low + r, high - r)                      # every point of the square box drawn in to the round one
    way = V - core
    V = core + way / np.linalg.norm(way, axis=1, keepdims=True) * r
    _, first, same = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True)
    return V[first], same.ravel()[T]


def rests(person):
    """(V, triangles, how far each corner is moved off at the beginning), all of it empty for whoever has nothing by them."""
    V, T, off = [np.zeros((0, 3))], [np.zeros((0, 3), int)], [np.zeros((0, 3))]
    for one in person.get('rests', []):
        v, t = box(one['from'], one['to'], one.get('round', 0.02))
        T.append(t + sum(len(q) for q in V))
        V.append(v)
        off.append(np.tile(np.array(one.get('comes', [0, 0, 0.35]), float), (len(v), 1)))
    return np.concatenate(V), np.concatenate(T), np.concatenate(off)
