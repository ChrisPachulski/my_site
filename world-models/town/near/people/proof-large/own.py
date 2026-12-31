# The least somebody can have of their own (shape.py's first lines): a cut stick in the right hand, and its wood on the sheet.
import numpy as np

from paint import grain, rgb
from shape import ROLL, held
from wear import rod

AT, WIDE = (0.05, 0.10), (1.20, 0.12)                        # where its wood lies on the sheet: the mantle's place, for he has none


def pieces(b, J, share, X, Q, folder, size):
    c, way, _ = held(J, 'R')
    way = way * np.sign(way[1])
    t = np.linspace(-0.55, 0.45, 24)
    p = rod(c + np.outer(t, way), np.interp(t, [-0.55, 0.45], [0.013, 0.017]), AT, WIDE, 12)
    p.kind = np.full(len(p.V), ROLL)
    p.W = np.tile(np.eye(len(b['names']))[[str(n) for n in b['names']].index('hand.R')], (len(p.V), 1))
    return {'stick': p}


def paint(s, col, high, x, y, k):
    r = (slice(int((AT[1] - 0.02) * k), int((AT[1] + WIDE[1] + 0.02) * k)), slice(int((AT[0] - 0.02) * k), int((AT[0] + WIDE[0] + 0.02) * k)))
    line = grain(col[r].shape[:2], (1.2, 40), seed=71)
    col[r] = rgb('#6d5236') * (1 + 0.14 * line)[..., None]
    high[r] = 0.0002 * line
    return col, high
