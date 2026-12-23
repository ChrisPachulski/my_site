# The stand of the owner's card in the contact bay (station contact, src/world/stations/contact.js): a round marble
# pedestal, an attic base, a fluted drum, a bronze necking and a moulded top with the groove the station's violet
# ring lies in. Its other part, 'clamp', is the bronze shoe on the card's foot, about the middle of the card's
# lower edge, x along it, the card's faces at z = 0.0235 each side: it turns with the card.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                  # noqa: E402

TOP = 0.695                                                 # the top's face
R = 0.72                                                    # its edge


def build(prop):
    prop.fold('main', 'xz')
    prop.fold('clamp', 'xz')
    drum = kit.prof((0.820, -0.004), (0.820, 0.048), ('v', 0.808, 0.058), (0.786, 0.058), (0.786, 0.062), ('t', 0.770, 0.128, 0.026), (0.744, 0.128), (0.744, 0.138), ('h', 0.690, 0.166), (0.690, 0.172), (0.700, 0.172), ('t', 0.686, 0.214, 0.018), (0.660, 0.214), (0.660, 0.224), ('h', 0.612, 0.246))
    prop.add('marble', kit.turned(drum, 56))
    prop.add('marble', kit.fluted(0.604, 0.604, 0.236, 0.560, 28, 0.020, across=4))
    prop.add('bronze', kit.turned(kit.prof((0.598, 0.548), (0.616, 0.552), ('t', 0.616, 0.580, 0.010), (0.598, 0.584)), 56))
    prop.add('marble', kit.turned(kit.prof((0.596, 0.578), (0.606, 0.578), (0.606, 0.590), ('v', 0.690, 0.632), (0.694, 0.632), (0.694, 0.642), (R, 0.642), (R, 0.674), (R - 0.008, 0.678), (R - 0.008, 0.687), (R - 0.002, 0.690), (R - 0.006, TOP), (R - 0.070, TOP), (R - 0.076, TOP - 0.004), (R - 0.088, TOP - 0.004), (R - 0.094, TOP)), 56))
    P = 'clamp'
    prop.add('bronze', kit.block(-0.580, 0.580, -0.060, -0.012, -0.075, 0.075, bevel=0.006), P, dice_to=0.4)
    prop.add('bronze', kit.ring(kit.prof((0.0, -0.016), (0.0, -0.010), ('h', -0.020, 0.010), (-0.026, 0.010), (-0.026, 0.016), (-0.036, 0.030)), 1.16, 0.15, back=0.006), P)
    for s in (-1, 1):
        for z in (-1, 1):
            prop.add('brass', kit.boss(0.017, 0.022, (s * 0.400, 0.004, z * 0.056), 'z' if z > 0 else '-z', n=12, waist=1), P)
        roll = kit.turned(kit.prof((0.020, -0.070), (0.026, -0.066), (0.026, -0.040), (0.021, 0.0), (0.026, 0.040), (0.026, 0.066), (0.020, 0.070)), 14)
        prop.add('bronze', kit.move(kit.turn(roll, 'x', 90), s * 0.592, -0.028, 0), P)


if __name__ == '__main__':
    kit.run('pedestal', build,
            views={'main': ((1.0, 1.1, 1.7), (0, 0.33, 0), 45, 'main'), 'clamp': ((0.6, 0.3, 0.8), (0.2, 0, 0), 45, 'clamp')},
            shade={'reach': 0.2, 'free': ('clamp',)})
