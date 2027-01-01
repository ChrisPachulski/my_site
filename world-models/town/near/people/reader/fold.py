# The bend of his elbows: shut so far that no light was worked out for it at all, it lay as a black band across the arm. It has no less than three fifths of the light that the skin round it has.
#   python3.11 people/reader/fold.py -- BODY.npz SHAPE.npz      run from near/, between shape.py and paint.py
import os
import sys

sys.dont_write_bytecode = True
sys.path.append(os.environ.get('NEAR_LIBS', ''))
import numpy as np                                           # noqa: E402

body_, shape_ = sys.argv[sys.argv.index('--') + 1:]
b, s = np.load(body_), dict(np.load(shape_))
at = dict(zip([str(n) for n in b['jnames']], b['J']))
for side in 'LR':
    far = np.linalg.norm(b['V'] - at['lowerarm01.' + side], axis=1)
    arm = b['W'][:, [list(b['names']).index(n + side) for n in ('upperarm.', 'forearm.')]].sum(1) > 0.9
    near, ring = arm & (far < 0.065), arm & (far > 0.065) & (far < 0.10)
    least = 0.60 * np.median(s['sb'][ring])
    print('FOLD', side, int((s['sb'][near] < least).sum()), 'corners lighter, to', round(float(least), 2))
    s['sb'][near] = np.maximum(s['sb'][near], least)
np.savez_compressed(shape_, **s)
