# The smith's hammer. Its origin is the grip: +y runs up the handle to the head and the striking face
# looks to +z, so hung unturned on the biped's gripR it is held.
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402


def build(f):
    f.node('hammer')
    f.add('hammer', 'paint-wood', k.tube([(0, -0.085, 0), (0, -0.07, 0), (0, 0.0, 0), (0, 0.12, 0), (0, 0.300, 0)], [0.013, (0.0175, 0.021), (0.0145, 0.018), (0.012, 0.016), (0.0125, 0.017)], 8))
    y = 0.262
    # The head: a square striking face on a necked body, a wedge-shaped peen behind, the handle through it.
    def ring(z, w, h):
        return [k.Vector((x * w, y + s * h, z)) for x, s in ((1, 0.5), (0.5, 1), (-0.5, 1), (-1, 0.5), (-1, -0.5), (-0.5, -1), (0.5, -1), (1, -0.5))]
    f.add('hammer', 'paint-iron', k.loft([ring(z, w, h) for z, w, h in ((0.092, 0.026, 0.026), (0.084, 0.032, 0.032), (0.056, 0.032, 0.032), (0.046, 0.025, 0.026), (0.026, 0.031, 0.034), (-0.028, 0.031, 0.034), (-0.050, 0.026, 0.026), (-0.096, 0.028, 0.007))]))


if __name__ == '__main__':
    k.run('hammer', build, 400, {'quarter': ((0.5, 0.5, 0.7), (0, 0.1, 0), 34)}, reach=0.05)
