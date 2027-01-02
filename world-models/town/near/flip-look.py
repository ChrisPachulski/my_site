"""What an eye can tell between two pictures (Nvidia's FLIP, LDR): a list of pairs as JSON on stdin, each {a, b, box, out}; gives for each the mean over the box and the worst patch of 8 by 8 dots, 0 to 1, as JSON."""
############### imports
import json
import sys

import numpy as np
from PIL import Image

############### constants
LOOK = {'vc': [0.6, 1920, 0.53]}                              # metres from the screen, its dots across, its metres across: a 24 inch screen on a desk
ROUND = 24                                                    # dots round the box that are looked at with it, for FLIP weighs a dot by its neighbours
PATCH = 8


############### functions
def cut(path: str, box: list[int]) -> np.ndarray:
    """A piece of a picture, 0 to 1."""
    return np.asarray(Image.open(path).convert('RGB').crop(box)).astype(np.float32) / 255


def looked(one: dict) -> dict:
    """Mean and worst patch of one pair, leaving out the boxes in out."""
    import flip_evaluator                                    # uv run --with flip-evaluator brings it
    w, h = Image.open(one['a']).size
    x0, y0, x1, y1 = one['box']
    wide = [max(0, x0 - ROUND), max(0, y0 - ROUND), min(w, x1 + ROUND), min(h, y1 + ROUND)]
    error = flip_evaluator.evaluate(cut(one['a'], wide), cut(one['b'], wide), 'LDR', applyMagma=False, computeMeanError=False, parameters=dict(LOOK))[0]
    e = np.asarray(error, dtype=np.float64).reshape(wide[3] - wide[1], wide[2] - wide[0], -1)[..., 0]
    free = np.ones_like(e)
    for a, b, c, d in one.get('out', []):
        free[max(0, b - wide[1]):max(0, d - wide[1]), max(0, a - wide[0]):max(0, c - wide[0])] = 0
    inside = (slice(y0 - wide[1], y1 - wide[1]), slice(x0 - wide[0], x1 - wide[0]))
    e, free = (e * free)[inside], free[inside]
    if free.sum() < 0.3 * free.size or min(e.shape) < PATCH:
        return {'mean': None, 'worst': None, 'at': None}
    s = np.pad(e, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    patch = (s[PATCH:, PATCH:] - s[:-PATCH, PATCH:] - s[PATCH:, :-PATCH] + s[:-PATCH, :-PATCH]) / PATCH ** 2
    i = np.unravel_index(patch.argmax(), patch.shape)
    return {'mean': float(e.sum() / free.sum()), 'worst': float(patch.max()), 'at': [int(i[1]) + x0, int(i[0]) + y0]}


############### run
ASKED = '' if sys.stdin.isatty() else sys.stdin.read()
print(json.dumps([looked(q) for q in json.loads(ASKED)]) if ASKED.strip() else __doc__)
