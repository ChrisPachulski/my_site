# Her head cloth and her tunic under the girdle: the way of the woman with the jar (people/water/drape.py), without a jar.
#   python3.11 people/chat-b/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
import os
import sys
import types

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), os.path.join(os.path.dirname(HERE), 'water'), HERE]
import drape                                                 # noqa: E402
import numpy as np                                           # noqa: E402
import steady                                                # noqa: E402
import still                                                 # noqa: E402


def stands(fig, *_):
    """Where there would be a jar there is one triangle a millimetre wide, deep in her trunk: no cloth ever meets it."""
    M = np.eye(4)
    M[:3, 3] = [0, dict((b[0], b[2][1]) for b in fig['bones'])['spine'], 0.02]
    return M


drape.jar = types.SimpleNamespace(stands=stands, jar=lambda *_: (np.array([[0, 0, 0], [0.001, 0, 0], [0, 0.001, 0]]), np.array([[0, 1, 2]]), None, None))
# The jar woman's right hand lies on her hip, and her tunic is drawn in under it. This one holds hers out before her: for these scripts she has an arm with no hand, and nothing is drawn in.
figure, body_, tunic, out = sys.argv[sys.argv.index('--') + 1:]
b = dict(np.load(body_))
names, W = [str(n) for n in b['names']], b['W'].copy()
for n in ('forearm.R', 'hand.R'):
    W[:, names.index('upperarm.R')] += W[:, names.index(n)]
    W[:, names.index(n)] = 0
b['W'] = W
mine, beneath = out.replace('.npz', '-body.npz'), drape.girdle.beneath
np.savez_compressed(mine, **b)
drape.girdle.beneath = lambda P, hand, mid, gap: beneath(P, hand, mid, gap) if len(hand) else P
drape.girdle.CLOTH, drape.girdle.TIED = 0.012, 3.0          # as own.py has them
drape.main(figure, mine, tunic, out)
steady.steadied(tunic)
still.stilled(tunic, body_)
