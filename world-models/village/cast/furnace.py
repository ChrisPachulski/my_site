# The smithy's furnace: a stepped stone hearth against the house wall, an arched mouth with the coals in
# it, a bronze-edged hood, a chimney past the eaves. Front (the mouth) toward +z.
import math
import os
import sys

import bpy  # noqa: F401  (runs only inside Blender)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as k                                            # noqa: E402

W, D, H = 2.2, 1.6, 2.1
MOUTH, SILL, SPRING = 0.62, 0.78, 1.20                      # the opening's half width, its sill, where its arch starts


def arch(half, sill, spring, n=8):
    return [(half, sill)] + [(half * math.cos(math.pi * i / n), spring + half * math.sin(math.pi * i / n) * 0.72) for i in range(n + 1)] + [(-half, sill)]


def tunnel(half, sill, spring, z0, z1):
    return k.loft([[k.Vector((x, y, z)) for x, y in arch(half, sill, spring)] for z in (z0, z1)])


def build(f):
    b, dice = k.kit.block, k.kit.dice
    f.node('shell')
    f.node('ember-0', 'shell', (0, 0.95, 0.42))
    f.add('shell', 'stone-seam', dice(b(-W / 2 - 0.10, W / 2 + 0.10, -0.02, 0.20, -D / 2, D / 2 + 0.10, 0.02), 0.5))
    body = k.kit.carve(b(-W / 2, W / 2, 0.18, H, -D / 2, D / 2, 0.03), tunnel(MOUTH, SILL, SPRING, -0.30, D / 2 + 0.2))
    f.add('shell', 'stone-wall', dice(body, 0.45))
    # A ring of voussoirs round the mouth, each a stone, and a sill that stands out to rest tongs on.
    inner, outer = arch(MOUTH + 0.004, SILL, SPRING, 7)[1:-1], arch(MOUTH + 0.20, SILL, SPRING, 7)[1:-1]
    for i in range(7):
        q = [inner[i], outer[i], outer[i + 1], inner[i + 1]]
        cx, cy = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        q = [(cx + (x - cx) * 0.965, cy + (y - cy) * 0.985) for x, y in q]
        proud = 0.075 if i == 3 else 0.045
        f.add('shell', 'stone-trim', k.hull([(x, y, z) for x, y in q for z in (D / 2 - 0.05, D / 2 + proud)]))
    for s in (-1, 1):
        x0, x1 = sorted((s * (MOUTH + 0.004), s * (MOUTH + 0.20)))
        f.add('shell', 'stone-trim', b(x0, x1, SILL, SPRING - 0.008, D / 2 - 0.05, D / 2 + 0.045, 0.012))
    f.add('shell', 'stone-trim', dice(b(-MOUTH - 0.28, MOUTH + 0.28, SILL - 0.13, SILL + 0.004, D / 2 - 0.30, D / 2 + 0.17, 0.016), 0.4))
    f.add('shell', 'paint-void', b(-0.30, 0.30, 0.28, 0.56, D / 2 - 0.02, D / 2 + 0.006, 0))
    f.add('shell', 'stone-trim', b(-0.36, 0.36, 0.555, 0.615, D / 2 - 0.02, D / 2 + 0.05, 0.01))
    # The top: a cornice, two shoulders stepping in to the chimney, its cap.
    f.add('shell', 'stone-trim', dice(b(-W / 2 - 0.06, W / 2 + 0.06, H - 0.02, H + 0.14, -D / 2, D / 2 + 0.06, 0.018), 0.5))
    f.add('shell', 'stone-wall', dice(b(-0.80, 0.80, H + 0.12, H + 0.42, -D / 2, 0.40, 0.03), 0.45))
    f.add('shell', 'stone-wall', dice(b(-0.52, 0.52, H + 0.40, 6.42, -D / 2, 0.20, 0.03), 0.9))
    f.add('shell', 'stone-trim', b(-0.58, 0.58, 4.10, 4.24, -D / 2, 0.26, 0.016))
    f.add('shell', 'stone-trim', b(-0.60, 0.60, 6.40, 6.58, -D / 2, 0.28, 0.02))
    f.add('shell', 'paint-void', b(-0.36, 0.36, 6.57, 6.60, -D / 2 + 0.2, 0.06, 0))
    # Inside: soot behind, the bed of coals.
    f.add('shell', 'paint-void', k.kit.move(tunnel(MOUTH - 0.006, SILL + 0.004, SPRING, -0.296, -0.27), 0, 0, 0))
    for i, (x, z, r) in enumerate(((-0.40, 0.18, 0.15), (-0.16, 0.36, 0.17), (0.10, 0.20, 0.18), (0.34, 0.38, 0.15), (0.42, 0.08, 0.14), (-0.10, 0.04, 0.17), (-0.36, 0.48, 0.11), (0.12, 0.52, 0.12))):
        f.add('ember-0', 'glow-ember' if i % 4 != 3 else 'paint-dark', k.kit.move(k.kit.turn(k.bead((r, r * 0.62, r * 0.9), (0, 0, 0), 6, 4), 'y', 37 * i), x, SILL + 0.07, z))
    f.add('ember-0', 'glow-ember', b(-MOUTH + 0.02, MOUTH - 0.02, SILL + 0.002, SILL + 0.06, -0.26, 0.56, 0.02))


if __name__ == '__main__':
    k.run('furnace', build, 3000, {'quarter': ((3.4, 1.8, 5.0), (0, 1.6, 0), 44)}, reach=0.8, ground=True, near={'ember-0': []}, least=0.35)
