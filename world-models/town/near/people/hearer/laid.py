# The hearer's tunic let down on to the stone: sit.py keeps his flesh a finger's breadth over the bench, for the cloth to have room there as he sits down, and round his seat one saw into that gap.
#   python3.11 people/hearer/laid.py -- FIGURE.json TUNIC.npz OUT.npz      run from near/; once only, and the file says so
import json
import os
import sys

sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

HIGH, THIN, TIGHT, EDGE = 0.090, 0.04, 2.2, 0.035            # how far up it is felt; the cloth's own thickness of that; how soon it ends; how far before the bench's front edge it fades

figure, tunic, out = sys.argv[sys.argv.index('--') + 1:]
lift = json.load(open(figure))['lift']
t = dict(np.load(tunic, allow_pickle=True))
top, front, back = t['stone'][:, 1].max(), t['stone'][:, 2].max(), t['stone'][:, 2].min()
if 'laid' in t:
    raise SystemExit('Error: it has been let down already')
for k in ('X', 'act'):
    X = t[k].copy()
    s = np.clip((X[:, 1] - top) / HIGH, 0, 1)
    on = np.clip((front - X[:, 2]) / EDGE, 0, 1) * (X[:, 2] > back) * (X[:, 1] > top - 0.004)
    low = top + HIGH * (THIN + (1 - THIN) * s ** TIGHT)
    go = on * np.where(s < 1, np.minimum(low - X[:, 1], 0), 0)
    X[:, 1] += go
    print('LAID', k, int((go < -1e-3).sum()), 'corners, at most', round(-1000 * go.min(), 1), 'mm; stone at', round(top + lift, 3), 'over the ground')
    t[k] = X
np.savez_compressed(out, laid=True, **t)
