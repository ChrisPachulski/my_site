# The duelling table (station table, src/world/stations/table.js): an oak trestle table. A top of boards with a cross
# board at each end, a leather bed let into it for the playmat, bronze straps on its corners; a moulding, the room's
# violet hairline and an apron under it; two waisted trestles on sledge feet with bronze shoes, a stretcher through
# both and a wedge outside each. The playmat, the cards, the decks and every word are the station's.
#
# The station's measures: the bed the mat lies on at y = 0.68, the top 1.9 x 1.15, the mat 1.74 x 1.0. +z is the
# visitor's side; a hand of cards stands on the rim at z = 0.545.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

BED = 0.68                                                  # the station's playing surface
RIM = BED + 0.006                                           # the boards round it, 6 mm above
W, D = 1.9, 1.15                                            # the top
BED_W, BED_D = 1.78, 1.04                                   # the bed: the mat and 2 cm round it
UNDER = RIM - 0.030                                         # the boards' underside
LEG_X = 0.66                                                # the trestles' centres


def build(prop):
    prop.fold('main', 'xz')
    prop.add('leather', kit.block(-BED_W / 2 - 0.01, BED_W / 2 + 0.01, UNDER, BED, -BED_D / 2 - 0.01, BED_D / 2 + 0.01, bevel=0))
    for s in (-1, 1):
        prop.add('oak', kit.block(-BED_W / 2 + 0.0004, BED_W / 2 - 0.0004, UNDER, RIM, *sorted((s * BED_D / 2, s * D / 2)), bevel=0.004), grain='x', dice_to=0.7)
        prop.add('oak', kit.block(*sorted((s * BED_W / 2, s * W / 2)), UNDER, RIM, -D / 2, D / 2, bevel=0.004), grain='z')
    prop.add('lit-violet', kit.block(-W / 2 + 0.004, W / 2 - 0.004, UNDER - 0.006, UNDER + 0.002, -D / 2 + 0.004, D / 2 - 0.004, bevel=0))

    # The moulding, let in 3 cm, and the apron behind it.
    low = UNDER - 0.040
    for grain, side in kit.ring(kit.prof((0, low), (0.004, low), (0.004, low + 0.006), ('v', 0.022, low + 0.030), (0.026, low + 0.030), (0.026, UNDER - 0.004)), W - 0.07, D - 0.07, sides=True):
        prop.add('oak', side, grain=grain)
    foot = low - 0.056
    for s in (-1, 1):
        prop.add('oak', kit.block(-W / 2 + 0.05, W / 2 - 0.05, foot, low + 0.004, *sorted((s * (D / 2 - 0.068), s * (D / 2 - 0.045))), bevel=0.003), grain='x', dice_to=0.6)
        prop.add('oak', kit.block(*sorted((s * (W / 2 - 0.068), s * (W / 2 - 0.045))), foot, low + 0.004, -D / 2 + 0.068, D / 2 - 0.068, bevel=0.003), grain='z')
        for x in (-LEG_X, 0, LEG_X):
            prop.add('bronze', kit.boss(0.017, 0.010, (x, (foot + low) / 2, s * (D / 2 - 0.045)), 'z' if s > 0 else '-z', n=12, waist=1))

    for sx in (-1, 1):                                       # the pegs that hold the cross boards on, sawn off flush
        for z in (-0.40, -0.25, -0.09, 0.09, 0.25, 0.40):
            prop.add('walnut', kit.move(kit.lathe([(0, -0.002), (0.0068, -0.002), (0.0068, 0.0006), (0, 0.0009)], 8), sx * (BED_W / 2 + 0.026), RIM, z), grain='y')

    # The straps: a plate over each corner, turned down both edges, three nails.
    for sx in (-1, 1):
        for sz in (-1, 1):
            corner = [(W / 2 + 0.0015, D / 2 + 0.0015), (W / 2 - 0.095, D / 2 + 0.0015), (W / 2 - 0.110, D / 2 - 0.018), (W / 2 - 0.095, D / 2 - 0.040), (W / 2 - 0.044, D / 2 - 0.040), (W / 2 - 0.044, D / 2 - 0.095), (W / 2 - 0.018, D / 2 - 0.110), (W / 2 + 0.0015, D / 2 - 0.095)]
            plate = kit.prism(corner, 0.0036, bevel=0.0010, axis='y')
            skirt = kit.join(kit.block(W / 2 - 0.095, W / 2 + 0.0015, RIM - 0.026, RIM, D / 2 - 0.004, D / 2 + 0.0015, bevel=0.0012), kit.block(W / 2 - 0.004, W / 2 + 0.0015, RIM - 0.026, RIM, D / 2 - 0.095, D / 2 + 0.0015, bevel=0.0012))
            for part in (kit.move(plate, y=RIM), skirt, *[kit.boss(0.0055, 0.004, (x, RIM + 0.0016, z), 'y', n=7) for x, z in ((W / 2 - 0.090, D / 2 - 0.019), (W / 2 - 0.021, D / 2 - 0.021), (W / 2 - 0.021, D / 2 - 0.090))]):
                if sx < 0:
                    kit.mirror(part, 'x')
                if sz < 0:
                    kit.mirror(part, 'z')
                prop.add('bronze', part)

    # The trestles.
    half = kit.spline([(0.215, 0.078), (0.190, 0.115), (0.130, 0.190), (0.112, 0.285), (0.128, 0.385), (0.190, 0.470), (0.315, 0.545)], 3)
    post = [(p.x, p.y) for p in half]
    foot_half = [(0.460, -0.004), (0.460, 0.026), (0.452, 0.040), (0.430, 0.050), (0.400, 0.054), (0.345, 0.057), (0.300, 0.066), (0.270, 0.084), (0.262, 0.086)]
    sole = [(-0.335, -0.004), (-0.300, 0.014), (0.300, 0.014), (0.335, -0.004)]
    for s in (-1, 1):
        x = s * LEG_X
        for sz in (-1, 1):                                   # two boards, side by side
            board = kit.prism(post + [(0.0002, post[-1][1]), (0.0002, post[0][1])], 0.052, bevel=0.005, axis='x')
            prop.add('oak', kit.move(board if sz > 0 else kit.mirror(board, 'z'), x=x), grain='y', dice_to=0.24)
        prop.add('oak', kit.move(kit.prism(foot_half + [(-z, y) for z, y in reversed(foot_half)] + sole, 0.098, bevel=0.005, axis='x'), x=x), grain='z', dice_to=0.3)
        prop.add('oak', kit.block(x - 0.040, x + 0.040, 0.538, UNDER, -0.50, 0.50, bevel=0.006), grain='z')
        for sz in (-1, 1):
            shoe = kit.block(x - 0.0515, x + 0.0515, -0.004, 0.022, *sorted((sz * 0.405, sz * 0.4625)), bevel=0.002)
            prop.add('bronze', shoe)
        out = s * (LEG_X + 0.026)
        prop.add('bronze', kit.boss(0.036, 0.016, (out - s * 0.001, 0.430, 0), 'x' if s > 0 else '-x', n=16, waist=1))
        prop.add('oak', kit.block(*sorted((s * (LEG_X - 0.06), s * (LEG_X + 0.085))), 0.248, 0.306, -0.017, 0.017, bevel=0.004), grain='x')
        wedge = kit.prism([(-0.010, 0.215), (0.010, 0.215), (0.014, 0.335), (-0.010, 0.335)], 0.030, bevel=0.002)
        prop.add('oak', kit.move(wedge if s > 0 else kit.mirror(wedge, 'x'), x=s * (LEG_X + 0.0365)), grain='y')
    prop.add('oak', kit.block(-LEG_X + 0.024, LEG_X - 0.024, 0.234, 0.320, -0.0225, 0.0225, bevel=0.007), grain='x', dice_to=0.5)


if __name__ == '__main__':
    kit.run('table', build,
            views={'walk': ((1.9, 1.5, 2.5), (-0.05, 0.4, -0.1), 45), 'close': ((-1.4, 1.0, 1.2), (-0.75, 0.62, 0.4), 40), 'low': ((2.1, 0.45, 1.5), (0.3, 0.33, 0), 40)},
            shade={'rays': 28, 'reach': 0.3})
