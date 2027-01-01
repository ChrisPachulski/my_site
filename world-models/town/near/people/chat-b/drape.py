# Her head cloth and her tunic under the girdle: the way of the woman with the jar (people/water/drape.py), without a jar.
#   python3.11 people/chat-b/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
import os
import sys
import types

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), os.path.join(os.path.dirname(HERE), 'water')]
import drape                                                 # noqa: E402
import numpy as np                                           # noqa: E402


def stands(fig, *_):
    """Where there would be a jar there is one triangle a millimetre wide, deep in her trunk: no cloth ever meets it."""
    M = np.eye(4)
    M[:3, 3] = [0, dict((b[0], b[2][1]) for b in fig['bones'])['spine'], 0.02]
    return M


drape.jar = types.SimpleNamespace(stands=stands, jar=lambda *_: (np.array([[0, 0, 0], [0.001, 0, 0], [0, 0.001, 0]]), np.array([[0, 1, 2]]), None, None))
drape.main(*sys.argv[sys.argv.index('--') + 1:])
