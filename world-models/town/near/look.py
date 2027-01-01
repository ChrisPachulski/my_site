# The fallen cloths in grey over the body they fell on, side by side from all round and from near by.
#   blender --background --factory-startup --python look.py -- OUT.png BODY.npz TUNIC.npz [MANTLE.npz]
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

import show                                                  # noqa: E402
import wear                                                  # noqa: E402

ROUND = [(20, 2.6, 0.95, 45), (-65, 2.6, 0.95, 45), (110, 2.6, 0.95, 45), (200, 2.6, 0.95, 45)]


def main(out, body, *cloths):
    b, worn = np.load(body), [np.load(c) for c in cloths]
    things = [dict(V=b['V'], F=b['F'], color=(0.36, 0.36, 0.36))]
    for c, grey in zip(worn, (0.42 if len(worn) > 1 else 0.55, 0.55)):
        things.append(dict(V=wear.eased(c['X'], wear.edges(c['quads']), 6), F=c['quads'], color=(grey, grey, grey), rough=0.95))
    if 'stone' in worn[0] and len(worn[0]['stone']):         # what they lean on
        things.append(dict(V=worn[0]['stone'], F=worn[0]['faces'], color=(0.25, 0.25, 0.25), rough=0.9))
    tall = b['V'][:13380, 1].max() / 1.75
    near = [(15, 0.9, 1.10 * tall, 45), (75, 1.0, 1.15 * tall, 45)] if len(worn) > 1 else [(5, 0.75, 1.38 * tall, 40), (-50, 0.85, 1.20 * tall, 40)]
    show.shots(things, out, [(a, d * max(tall, 0.75), y * tall, mm) for a, d, y, mm in ROUND] + near)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
