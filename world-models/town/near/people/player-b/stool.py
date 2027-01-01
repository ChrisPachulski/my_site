# A tunic let down over somebody who sits down on one of the tavern's stools: tunic.py's own, but the stool comes in under them as their thighs come up, as the bench does in hearer/sit.py. For both players.
#   python3.11 people/player-b/stool.py -- MAKEHUMAN FIGURE.json OUT.npz MESH_MM      run from near/, as tunic.py is
# "seat" in person.json: {"kind": "round" or "square", "turn": degrees}, as polish/trades.py's stool() makes them and long_table() turns them. They sit on its middle.
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import tunic                                                 # noqa: E402
import numpy as np                                           # noqa: E402

at = sys.argv.index('--')
fig = json.load(open(sys.argv[at + 2]))
seat, lift = fig['person']['seat'], fig['lift']
HIGH, THICK, ROUND, GAP = 0.460, 0.044, 0.014, 0.014         # the seat's top over the ground, and how thick it is; its edge; what the cloth has between it and their flesh
IN, UP = 50, 26                                              # how many frames it takes to come in, and then to rise against them
FROM = 30 + round(0.6 * fig['person']['clothes']['tunic']['lowered'])
BACK, UNDER = 0.55, 0.060
TOP = HIGH - lift


def outline(n=72):
    """Its rim, seen from above, from its middle."""
    a = np.arange(n) * 2 * np.pi / n
    if seat['kind'] == 'round':
        return 0.187 * np.stack([np.sin(a), np.cos(a)], 1)
    k = 1 / np.maximum(np.abs(np.sin(a)) ** 9 + np.abs(np.cos(a)) ** 9, 1e-9) ** (1 / 9)      # a square with its corners worn
    t = np.radians(seat['turn'])
    p = 0.175 * k[:, None] * np.stack([np.sin(a), np.cos(a)], 1)
    return p @ np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])


def slab():
    """(V, triangles) of the seat, facing out."""
    rim = outline()
    n, rows = len(rim), []
    far = np.linalg.norm(rim, axis=1, keepdims=True)
    for a in np.linspace(0, np.pi / 2, 5):                    # round its upper edge, then its lower
        rows.append((rim * (1 - ROUND * (1 - np.sin(a)) / far), TOP - ROUND * (1 - np.cos(a))))
    rows += [(rim * (1 - ROUND * (1 - np.cos(a)) / far), TOP - THICK + ROUND * (1 - np.sin(a))) for a in np.linspace(0, np.pi / 2, 5)]
    inner = [(rows[0][0] * k, TOP) for k in (0.15, 0.4, 0.65, 0.85)]
    under = [(rows[-1][0] * k, TOP - THICK) for k in (0.85, 0.5, 0.15)]
    rows = inner + rows + under
    V = np.concatenate([np.stack([p[:, 0], np.full(n, y), p[:, 1]], 1) for p, y in rows] + [[[0, TOP, 0]], [[0, TOP - THICK, 0]]])
    i = np.arange(len(rows) * n).reshape(len(rows), n)
    a, b, c, d = i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]
    T = np.concatenate([np.stack([q.ravel() for q in k], 1) for k in ((a, d, c), (a, c, b))] + [np.stack([np.full(n, len(V) - 2), i[0], np.roll(i[0], -1)], 1), np.stack([np.full(n, len(V) - 1), np.roll(i[-1], -1), i[-1]], 1)])
    mid = np.array([0, TOP - THICK / 2, 0])
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    wrong = (f * (V[T].mean(1) - mid)).sum(1) < 0
    T[wrong] = T[wrong][:, ::-1]
    return V, T


V0, T0 = slab()
RIM = outline(720)
plain = tunic.cloth.Sheet


def pressed(V, off):
    """Their flesh, flat where the seat is under it, and round its edge."""
    q = V[:, [0, 2]] - off[[0, 2]]
    way = np.round(np.arctan2(q[:, 0], q[:, 1]) / (2 * np.pi) * 720).astype(int) % 720
    angle = np.arctan2(RIM[:, 0], RIM[:, 1]) % (2 * np.pi)
    far = np.interp(way * 2 * np.pi / 720, np.sort(angle), np.linalg.norm(RIM, axis=1)[np.argsort(angle)])
    past = np.clip(np.linalg.norm(q, axis=1) - (far - ROUND), 0, None)
    floor = TOP + off[1] + GAP - (ROUND - np.sqrt(np.clip(ROUND ** 2 - past ** 2, 0, None)))
    on = (past < ROUND) & (V[:, 1] > TOP - THICK + off[1])
    V = V.copy()
    V[on, 1] = np.maximum(V[on, 1], floor[on])
    return V


class Seated(plain):
    """A sheet that falls on the stool as well as on them."""
    gone = 0

    def run(self, frames, collider, *a, **k):
        begun = self.gone
        self.gone += frames

        def both(f):
            V, T = collider(f)
            f += begun
            off = np.array([0, -UNDER * (1 - float(tunic.smooth(f, FROM + IN, FROM + IN + UP))), -BACK * (1 - float(tunic.smooth(f, FROM, FROM + IN)))])
            return np.concatenate([pressed(V, off), V0 + off]), np.concatenate([T, T0 + len(V)])
        return super().run(frames, both, *a, **k)


tunic.cloth.Sheet = Seated
print('STOOL top', round(TOP, 3), 'from', V0.min(0).round(3), 'to', V0.max(0).round(3))
tunic.main(*sys.argv[at + 1:])
if sys.argv[at + 4] != '0':
    done = dict(np.load(sys.argv[at + 3], allow_pickle=True))
    np.savez_compressed(sys.argv[at + 3], **{**done, 'stone': V0, 'faces': T0})
