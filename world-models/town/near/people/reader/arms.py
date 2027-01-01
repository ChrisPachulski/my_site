# How the reader holds his book. The town's bones hold it at his belt, 17 cm too near him for his eyes: the plain figure has one closed roll there and does not mind. From near his
# arms reach further out and up: the book stands 36 cm from his eyes, 54 degrees below level, and his head is bent by 27 of them. near.js turns every part from how the town holds it, so nothing else need know.
#   python3.11 people/reader/arms.py -- FIGURE.json HELD.json               run from near/; HELD.json is for what falls on him: body.py, tunic.py, mantle.py
#   python3.11 people/reader/arms.py -- FIGURE.json HELD.json BODY.npz      and then the way his hand goes is the town's own again in BODY.npz
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
sys.path.append(os.environ.get('NEAR_LIBS', ''))
import body                                                  # noqa: E402
import numpy as np                                           # noqa: E402

# degrees, as the town's poses are; the hands go on straight from the forearms, and person.json bends them at the wrists
ARMS = {'upperarm.L': (-24.0, 0.3, 6.4), 'forearm.L': (-97.6, -6.8, -1.1), 'hand.L': (0, 0, 0), 'upperarm.R': (-39.0, 6.1, -22.7), 'forearm.R': (-85.5, 23.2, -2.0), 'hand.R': (0, 0, 0)}


def main(figure, held, made=None):
    fig = json.load(open(figure))
    if made:
        b = dict(np.load(made))
        at, then = body.town_bones(fig), body.town_bones(fig, 1.0)
        b['act'] = np.stack([then[str(n)] @ np.linalg.inv(at[str(n)]) for n in b['names']])
        np.savez_compressed(made, **b)
        return
    was = fig['pose']
    fig['act'] = {n: [p + q - w for p, q, w in zip(ARMS.get(n, was[n]), a, was[n])] for n, a in fig['act'].items()}
    fig['pose'] = {**was, **{n: list(a) for n, a in ARMS.items()}}
    json.dump(fig, open(held, 'w'))


main(*sys.argv[sys.argv.index('--') + 1:])
