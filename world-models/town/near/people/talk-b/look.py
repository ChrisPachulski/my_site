# The apron in grey over the tunic he wears, from all round and from near by, for the rounds of form.
#   blender --background --factory-startup --python look.py -- OUT.png BODY.npz TUNIC.npz APRON.npz
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.environ['NEAR_LIBS'])
import bpy                                                   # noqa: E402, F401
import numpy as np                                           # noqa: E402

import show                                                  # noqa: E402

out, body, tunic, apron = sys.argv[sys.argv.index('--') + 1:]
b, t, a = np.load(body), np.load(tunic), np.load(apron)
X, Q = (t['X'], t['quads']) if 'X' in t.files else (t['tunic.V'], t['tunic.T'])
show.shots([dict(V=b['V'][:13380], F=b['F'], color=(0.36, 0.36, 0.36)), dict(V=X, F=Q, color=(0.62, 0.62, 0.62), rough=0.95), dict(V=a['X'], F=a['quads'], color=(0.30, 0.30, 0.30), rough=0.8)], out,
           [(0, 2.6, 0.95, 45), (40, 2.6, 0.95, 45), (-60, 2.6, 0.95, 45), (90, 2.6, 0.95, 45), (12, 1.0, 1.15, 45), (25, 1.1, 0.70, 45)])
