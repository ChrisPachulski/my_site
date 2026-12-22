# A seat at the duelling table (station table, src/world/stations/table.js, used twice): a stone
# seat on four square posts, the back posts running up into a back with a deep top rail and a
# lower rail, stretchers low between the posts, and the room's violet hairline under the seat's
# front lip. The sitter faces +z; the station turns each copy to face the table.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

SEAT = 0.45                                                 # the seat's upper face
HALF_W, HALF_D = 0.23, 0.21                                 # the seat
POST = 0.05                                                 # square posts
PX, PZ = 0.19, 0.165                                        # the posts' centres
BACK = 0.88                                                 # the back posts' tops
RAIL = 0.06                                                 # the rails' dice: their ends are buried in the posts, so undiced they bake dark all along


def build(prop):
    prop.add('stone-trim', kit.dice(kit.block(-HALF_W, HALF_W, SEAT - 0.05, SEAT, -HALF_D, HALF_D, bevel=0.007), 0.12))
    for sx in (-1, 1):
        x = sx * PX
        prop.add('stone-seam', kit.dice(kit.block(x - POST / 2, x + POST / 2, -0.01, SEAT - 0.045, PZ - POST / 2, PZ + POST / 2, bevel=0.004), 0.12))
        prop.add('stone-seam', kit.dice(kit.block(x - POST / 2, x + POST / 2, -0.01, BACK, -PZ - POST / 2, -PZ + POST / 2, bevel=0.004), 0.12))
        prop.add('stone-seam', kit.dice(kit.block(x - 0.016, x + 0.016, 0.12, 0.155, -PZ, PZ, bevel=0.003), RAIL))
    prop.add('stone-trim', kit.dice(kit.block(-PX - 0.005, PX + 0.005, 0.70, BACK - 0.02, -PZ - 0.02, -PZ + 0.015, bevel=0.005), 0.12))
    prop.add('stone-seam', kit.dice(kit.block(-PX, PX, 0.56, 0.6, -PZ - 0.014, -PZ + 0.014, bevel=0.003), RAIL))
    prop.add('stone-seam', kit.dice(kit.block(-PX, PX, 0.09, 0.125, PZ - 0.016, PZ + 0.016, bevel=0.003), RAIL))
    prop.add('lit-violet', kit.block(-HALF_W + 0.02, HALF_W - 0.02, SEAT - 0.056, SEAT - 0.05, HALF_D - 0.012, HALF_D - 0.006, bevel=0))


if __name__ == '__main__':
    kit.run('chair', build, ['stone-trim', 'stone-seam', 'lit-violet'],
            views={'quarter': ((1.3, 1.2, 1.6), (0, 0.45, 0), 40), 'back': ((-1.1, 1.1, -1.5), (0, 0.5, 0), 40)},
            shade={'rays': 24, 'reach': 0.2, 'floor': 0.08})
