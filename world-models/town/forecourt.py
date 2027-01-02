# Who the visitor meets in the forecourt: the eight of each register, each set to its work.
#
#   people(layer)   {figure id: (Person, 4x4)}: the bodies are people.py's, the dogs dachshunds.py's; where each
#                   stands is layout.py's, as cast_place.py has it for the boards
#
# Office hours: two at the board game and one looking on, a smith and his boy, a money changer and a client.
# After hours a cat and a boar at cards with a mouse on her toes to see, a badger smith and a mouse on a box
# at the bellows, a raccoon counting for a fox.
import math
import os
import pickle
import types

import numpy as np

import cast as C
import companions
import heads
import layout
import people as P_
import sculpt
from people import GRIP, IRON, PINCH, TIP, WOOD, Person, held, person
from tkit import Geo, RAD, block, cylinder, geo, join, move, place, prism, tube, turn

SEAT = 0.46


def stand(key, anchor):
    x, y, z, yaw = layout.where(key, anchor)
    return place(x, 0.0, z, yaw)


def spot(M, key, at):
    """A place on what they work at, as the figure at M sees it."""
    return (np.linalg.inv(M) @ (np.array(layout.M_of(key)) @ np.array([*at, 1.0])))[:3]


def seated(p, feet=((4, -10), (-4, 14)), lean=(8, 0, 0)):
    """Hips on a stool, soles on the ground. feet: how far out each knee is, how far forward its foot."""
    hip = 0.93 * p.s + p.lift
    for side, (out, fwd) in zip('LR', feet):
        drop = (hip - (0.08 + 0.42 * math.cos(fwd * RAD)) * p.s) / (0.43 * p.s)
        pitch = 90 - math.degrees(math.asin(max(-0.5, min(0.9, drop))))
        p.pose['thigh.' + side] = (-pitch, 0, out)
        p.pose['shin.' + side] = (pitch - fwd, 0, 0)
        p.pose['foot.' + side] = (fwd, 0, 0)
    p.pose['spine'] = lean


def both_ends(p, side, first, then):
    """A hand's two ends of one movement: the pose holds the first, act the other."""
    a, x = p.reach(side, *first[0], **first[1])
    p.pose.update(a)
    b, _ = p.reach(side, *then[0], **{'start': x, **then[1]})
    p.act.update(b)


def rests(p, side, goal, local, aims=(), **k):
    p.pose.update(p.reach(side, goal, local, aims, **k)[0])


CREAM = [('#8a7c5e', '#7a7086'), ('#efe6cf', '#e6dfe6')]


def counter():
    return cylinder(0.021, 0.012, (0, 0, 0), 12, 0.003)


def cards(n=5, sweep=62):
    """A hand of cards, fanned: they stand along +y, their backs toward -z."""
    faces, backs = [], []
    for k in range(n):
        a = (k - (n - 1) / 2) * sweep / (n - 1)
        for z, into in ((0.0008, faces), (-0.0008, backs)):
            c = block(-0.031, 0.031, 0.0, 0.092, z - 0.0007, z + 0.0007, bevel=0)
            move(c, 0, 0.018, 0.0022 * k)
            turn(c, 'z', -a)
            into.append(c)
    return join(*faces), join(*backs)


def fan(p, side, tilt):
    """Cards in a hand, turned so their faces look back at whose hand it is. tilt: a 3x3 in the hand's own frame."""
    front, back = cards()
    M = np.eye(4)
    M[:3, :3] = tilt
    for bm, ramp in ((front, [('#cfc6ae', '#d6cfe0'), ('#f3ecd9', '#f1ecf6')]), (back, [('#5a2a86', '#5a2a96'), ('#8a4ab8', '#8a4ad0')])):
        held(p, side, 'stone-cloth-cream', geo(bm).xf(M), ramp, 'plain', 1.0, at=(-0.050, -0.098, 0.030))


HEAD = (0.056, 0.206)                                                 # a hand hammer's face and its head's middle, off where it is held: down, and along the haft


def hammer():
    """A smith's hand hammer, a kilo and a half: a haft swelling at its end, driven through the head and wedged; the striking face a little round, the
    other end drawn to a peen."""
    z = HEAD[1]
    wood = join(tube([(0, 0, -0.105), (0, 0, -0.080), (0, 0, 0.0), (0, 0, 0.105), (0, 0, z + 0.026)], [0.0130, 0.0158, 0.0138, 0.0108, 0.0122], 10), block(-0.0025, 0.0025, -0.0100, 0.0100, z + 0.022, z + 0.029, bevel=0))
    peen = prism([(-0.0165, 0.010), (0.0165, 0.010), (0.0050, 0.052), (-0.0050, 0.052)], z - 0.0165, z + 0.0165, 'z')
    head = join(block(-0.0190, 0.0190, -0.022, 0.018, z - 0.0190, z + 0.0190, bevel=0.005), tube([(0, -HEAD[0], z), (0, -HEAD[0] + 0.003, z), (0, -HEAD[0] + 0.016, z), (0, -0.030, z), (0, -0.018, z)], [0.0160, 0.0190, 0.0195, 0.0160, 0.0165], 12), peen)
    return wood, head


def tongs(long):
    a = [tube([(sg * 0.013, 0, -0.10), (sg * 0.012, 0, 0.06), (-sg * 0.004, 0, 0.16), (-sg * 0.016, 0, long - 0.07), (-sg * 0.007, 0, long)], [0.0060, 0.0062, 0.0075, 0.0060, 0.0065], 6) for sg in (-1, 1)]
    return join(*a), block(-0.011, 0.011, -0.012, 0.012, long - 0.03, long + 0.13, bevel=0.003)


def frame(z, y):
    """A turn that takes +z to z and +y as near y as it can."""
    z = np.array(z, dtype=float) / np.linalg.norm(z)
    x = np.cross(y, z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], axis=1)


def chin(p):
    return p.at('head', 0, -0.040, 0.076) + np.array([0, p.lift, 0])


# -- Office hours

def reaching(p, M):
    """Across a board game on the table, a counter in the right hand, the left round a cup."""
    seated(p, FEET['player-d1'], (17, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (4, 0, 0)})
    rests(p, 'L', spot(M, 'tavern-table', (0.57, 0.835, 0.2)), (-0.062, -0.088, 0.006), [((-1, 0, 0), (-0.95, 0, -0.3), 0.9), ((0, -1, 0), (-0.30, -0.15, 0.93), 0.7)], elbow=(0.34, 0.86, 0.28))      # round his cup
    aim = [((0, -1, 0), (0.05, -0.80, 0.60), 0.7), ((1, 0, 0), (0.3, -0.5, -0.4), 0.3)]
    both_ends(p, 'R', (((-0.06, 0.93, 0.80), (0.066, -0.122, 0.036), aim), {}), (((0.03, 0.80, 0.84), (0.066, -0.122, 0.036), aim), {}))


def old_player(M):
    """He lends his body and his bald head, and is not seen himself: who sits there is player-a-d (grey_player()), with a head of hair."""
    p = Person('player-d1', lift=layout.where('tavern-table', 'seat1')[1] - 0.845)
    reaching(p, M)
    person(p, ('human', dict(skin='d', hair='grey', cut='fringe', beard='full', years=66, iris='grey', nose=1.25, look=(0, -8))), {'L': 'cup', 'R': 'pinch'}, 'lap', 'ochre', girth=0.94, belly=0.35)
    counter_in_hand(p)
    return p


def counter_in_hand(p):
    c = geo(counter()).xf(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]]))
    held(p, 'R', 'stone-fur-white', c, CREAM, at=(-0.064, -0.124, 0.036), tint=1.0)


def grey_player(M):
    p = Person('player-a-d', lift=layout.where('tavern-table', 'seat1')[1] - 0.845)
    reaching(p, M)
    p.pose.update({'upperarm.L': (-61.0, -1.1, 20.1), 'forearm.L': (-52.5, 15.8, 0), 'hand.L': (3.2, 25.4, -7.8)})      # looked for with the near one's hand: it lies against the cup all round, and was in it
    like(p, 'player-d1', 'caster', skin='d', hair=IRON_GREY, years=0.85, mien=(1.0, 0.97, 1.0, 0.05))
    counter_in_hand(p)
    return p


def young_player(M):
    p = Person('player-d0', calm=0.65, lift=layout.where('tavern-table', 'seat0')[1] - 0.845)
    seated(p, FEET['player-d0'], (29, 0, 0))
    p.pose.update({'chest': (13, 4, 0), 'head': (-6, 6, 3)})
    # his elbow on the table, his chin on the back of his fingers: looked for in the joints themselves, with the near one's chin and hand (reach() would have the hand so only with the elbow under the table)
    p.pose.update({'upperarm.L': (-79.3, -4.8, 84.5), 'forearm.L': (-116.7, 13.8, 0), 'hand.L': (-46.7, -8.7, -24.2)})      # bent further than the near one's, which hangs lower under a longer face: that is let down by "up" in his person.json
    aim = [((1, 0, 0), (0, -1, 0.0), 0.9), ((0, -1, 0), (0.35, -0.1, 0.9), 0.7)]
    both_ends(p, 'R', (((-0.20, 0.790, 0.58), (0.012, -0.09, 0), aim), dict(elbow=(-0.36, 0.86, 0.30))), (((-0.10, 0.800, 0.68), (0.012, -0.09, 0), aim), {}))
    person(p, ('human', dict(skin='c', hair='black', cut='curls', beard='stubble', years=27, nose=1.0, look=(0, -8))), {'L': 'fist', 'R': 'flat'}, 'lap', 'red', girth=1.05)
    return p


def watcher(M):
    p = Person('watcher-d')
    p.pose.update({'spine': (3, 0, 0), 'chest': (2, 0, 0), 'head': (13, 0, 0), 'thigh.R': (-7, 0, -2), 'shin.R': (10, 0, 0), 'foot.R': (-3, -12, 0), 'foot.L': (0, 10, 0)})
    rests(p, 'L', (0.17, 1.075, 0.245), (-0.02, -0.085, 0), [((0, -1, 0), (-0.55, 0.05, 0.80), 0.6), ((-1, 0, 0), (-0.6, 0.5, -0.5), 0.5)], elbow=(0.27, 1.10, 0.0))
    aim = [((0, -1, 0), (0.25, 0.25, 0.9), 0.6), ((1, 0, 0), (0.35, 0.9, 0.1), 0.6)]
    both_ends(p, 'R', (((-0.23, 1.10, 0.36), (0.01, -0.10, 0), aim), {}), (((-0.22, 1.21, 0.42), (0.01, -0.10, 0), aim), {}))
    person(p, ('human', dict(skin='d', hair='brown', cut='crop', years=47, iris='grey', nose=1.2, brow=1.05, look=(0, -10))), {'L': 'fist', 'R': 'cup'}, 'long', 'cream', toga='toga', shoe='boot', stripes=True)
    return p


def anvil(M):
    return spot(M, 'forge', (0.27, 0.84, 1.5))


def strike(p, M):
    """The hammer up behind the shoulder, and down on the iron."""
    top = anvil(M) + np.array([0, 0.030, 0])
    face = (0.034, -0.088 - HEAD[0], 0.004 + HEAD[1])                   # the hammer's face, off the wrist
    p.act.update({'spine': (17, 12, 0), 'chest': (9, 0, 0)})
    p.pose.update({'spine': (-3, -14, 0), 'chest': (-2, -6, 0), 'head': (10, 10, 0), 'thigh.L': (-15, 0, 4), 'shin.L': (16, 0, 0), 'foot.L': (-1, 6, 0), 'thigh.R': (8, 0, -5), 'shin.R': (4, 0, 0), 'foot.R': (-10, -16, 0)})
    a, x = p.reach('R', p.at('upperarm.R', -0.19, 0.17, 0.10), (0.034, -0.088, 0.004), [((0, 0, 1), (0.05, 0.72, -0.70), 0.8), ((0, -1, 0), (0.1, 0.70, 0.70), 0.3)], start=[-120, 0, -20, -90, 0, 0, 0, 0])
    p.pose.update(a)
    b, _ = p.reach('R', top, face, [((0, -1, 0), (0, -1, 0.0), 0.8), ((0, 0, 1), (0.30, 0, 0.95), 0.4)], start=[-60, 0, -5, -50, 0, 10, 0, 0], pose={**p.pose, 'spine': p.act['spine'], 'chest': p.act['chest']})
    p.act.update(b)
    # the other hand holds the work on the anvil: its place is the same at both ends, so it is solved for each
    grip = np.array([top[0] + 0.20, 1.00, top[2] - 0.40])
    way = top + np.array([0.02, -0.005, 0]) - grip
    aims = [((0, 0, 1), way, 1.2)]
    c, x = p.reach('L', grip, (-0.034, -0.088, 0.004), aims, start=[-30, 0, 10, -60, 0, 0, 0, 0])
    p.pose.update(c)
    d, _ = p.reach('L', grip, (-0.034, -0.088, 0.004), aims, start=x, pose={**p.pose, 'spine': p.act['spine'], 'chest': p.act['chest']})
    p.act.update(d)
    return float(np.linalg.norm(way)) / p.s


def tools(p, long):
    wood, head = hammer()
    held(p, 'R', 'stone-timber', wood, WOOD, 'wood', 0.7)
    held(p, 'R', 'stone-iron', head, IRON, 'metal', 0.6, smooth=25)
    iron, hot = tongs(long - 0.05)
    held(p, 'L', 'stone-iron', iron, IRON, 'metal', 0.45)
    held(p, 'L', 'lit-ember', hot, [('#ff8a3a', '#ff8a3a'), ('#ffc070', '#ffc070')], 'lit', 0.6)


def smith(M):
    p = Person('caster', bulk=1.12)
    long = strike(p, M)
    person(p, ('human', dict(skin='b', hair='black', cut='shorn', beard='full', years=41, jaw=1.10, brow=1.2, wide=1.05, look=(0, -10))), {'L': 'grip', 'R': 'grip'}, 'tunic', 'cream', girth=1.26, belly=0.2, leather='leather', sleeves=0.42)
    tools(p, long)
    return p


def pole(M, t):
    a, b = spot(M, 'forge', (2.9, 1.25, -0.4)), spot(M, 'forge', (1.5, 1.5, -0.4))
    return a + (b - a) * t, (b - a) / np.linalg.norm(b - a)


def pump(p, M, first, second, lean, tilt, arm=None):
    """The right hand on the bellows' pole, the other on the hip; the back gives with the pull. arm: the right arm's angles at both ends, if they were looked for in the joints themselves."""
    p.pose.update({'spine': (4, 12, tilt), 'chest': (2, 8, tilt * 0.6), 'head': (0, -8, -tilt), 'thigh.R': (-14, 0, -4), 'shin.R': (16, 0, 0), 'thigh.L': (10, 0, 4), 'shin.L': (4, 0, 0), 'foot.L': (-14, 10, 0)})
    p.act.update({'spine': (lean, 14, tilt * 0.8), 'chest': (5, 8, tilt * 0.6)})
    x = [-60, 0, -80, -40, 0, 0, 0, 0]
    over = p.at('upperarm.R', -0.13, 0.225, 0.02) + np.array([0, p.lift, 0])       # the bellows' own end is under the pole: the arm goes over it
    for t, ends in ((first, p.pose), (second, p.act)) if arm is None else ():
        at, way = pole(M, t)
        a, x = p.reach('R', at, (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), way, 0.4), ((1, 0, 0), (0, -1, 0), 0.4)], elbow=over, start=x, pose={**p.pose, **{b: p.act[b] for b in ('spine', 'chest') if ends is p.act}})
        ends.update(a)
    if arm is not None:
        p.pose.update(arm[0])
        p.act.update(arm[1])
    rests(p, 'L', p.at('pelvis', 0.150, 0.075, 0.055) + np.array([0, p.lift, 0]), (-0.02, -0.075, 0.0), [((0, -1, 0), (-0.55, -0.35, 0.75), 0.5), ((-1, 0, 0), (-0.8, 0, -0.5), 0.6)], elbow=p.at('upperarm.L', 0.13, -0.22, -0.10) + np.array([0, p.lift, 0]))


def boy(M):
    p = Person('caster-boy', h=1.3)
    # reach() left his hand 4 cm off the pole at the end of the pull. So both ends were looked for together with what lies between them: the middle of his fist stays within 5 mm of the pole's, at one place of it, his thumb toward him, and the arm goes over the bellows (near/check-hold.mjs, check-inside.mjs)
    pump(p, M, 0.08, 0.03, 9, 9, arm=({'upperarm.R': (-139.1, -41.5, -4.9), 'forearm.R': (-49.1, -70.1, 0), 'hand.R': (-6.4, 12.8, -9.7)}, {'upperarm.R': (-141.5, -59, -5.3), 'forearm.R': (-50.2, -79.9, 0), 'hand.R': (-3.8, 9.6, -21.3)}))
    person(p, ('human', dict(skin='c', hair='brown', cut='boy', years=11, iris='brown', child=True, nose=0.32, jaw=0.72, brow=0.5, wide=1.04, smile=0.8)), {'L': 'relax', 'R': 'grip'}, 'tunic', 'red', girth=0.92, head_size=1.16, hem=0.54)
    return p


def changer(M):
    p = Person('changer', lift=SEAT - 0.845)
    seated(p, ((8, 4), (-8, -12)), (13, 0, 0))
    p.pose.update({'chest': (11, 0, 0), 'head': (6, -6, 0)})
    c0, c1 = spot(M, 'mensa', (-0.30, 0.925, -0.21)), spot(M, 'mensa', (-0.10, 0.905, -0.20))
    aim = [((0, -1, 0), (0.0, -0.82, 0.55), 0.7)]
    both_ends(p, 'R', ((c0, (-PINCH[0], PINCH[1], PINCH[2]), aim), {}), ((c1, (-PINCH[0], PINCH[1], PINCH[2]), aim), {}))
    rests(p, 'L', spot(M, 'mensa', (0.16, 0.925, -0.12)), TIP, [((0, -1, 0), (-0.05, -0.55, 0.85), 0.8), ((-1, 0, 0), (-0.3, -0.9, -0.3), 0.6)], elbow=(0.27, 0.95, 0.26))
    person(p, ('human', dict(skin='a', hair='white', cut='fringe', years=70, iris='brown', nose=1.45, jaw=0.95, look=(0, -12), smile=0.12, form='elder')), {'L': 'point', 'R': 'pinch'}, 'lap', 'green', girth=0.9, belly=0.6)
    coin = geo(cylinder(0.024, 0.005, (0, 0, 0), 14, 0.001)).xf(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]]))
    held(p, 'R', 'stone-gold', coin, P_.GOLD, 'metal', 1.0, at=(-0.064, -0.124, 0.036))
    return p


def client(M):
    p = Person('client-d')
    p.pose.update({'spine': (5, -6, 0), 'chest': (3, 0, 0), 'head': (8, 4, 0), 'thigh.L': (-9, 0, 2), 'shin.L': (12, 0, 0), 'foot.L': (-3, 12, 0), 'foot.R': (0, -12, 0)})
    on = spot(M, 'mensa', (0.36, 0.95, 0.02))
    base = p.at('upperarm.R')
    way = on - base
    way = way / np.linalg.norm(way)
    aims = [((0, -1, 0), way, 1.0), ((1, 0, 0), (0.5, -0.8, 0), 0.3)]
    both_ends(p, 'R', ((base + way * 0.50 + np.array([0, 0.10, 0]), (0.004, -0.176, 0.031), aims), dict(start=[-55, 0, 5, -45, 0, 0, 0, 0])), ((base + way * 0.62, (0.004, -0.176, 0.031), aims), {}))
    rests(p, 'L', (0.17, 1.09, 0.235), (-0.02, -0.085, 0), [((0, -1, 0), (-0.55, 0.1, 0.80), 0.6), ((-1, 0, 0), (-0.6, 0.3, -0.6), 0.5)], elbow=(0.27, 1.12, 0.0))
    person(p, ('human', dict(skin='e', hair='black', cut='crop', beard='short', years=36, nose=1.0, look=(0, -6))), {'L': 'fist', 'R': 'point'}, 'long', 'cream', toga='blue', shoe='boot')
    return p


# -- After hours

def cat(M):
    h = 1.55
    p = Person('player-n1', h=h, lift=layout.where('tavern-table', 'seat1')[1] - 0.845 * h / 1.72)
    seated(p, ((3, 14), (-10, -14)), (12, 0, 0))
    p.pose.update({'chest': (8, 0, 0), 'head': (2, -5, 0)})
    rests(p, 'L', (0.215, 0.955, 0.47), GRIP, [((0, 0, 1), (-0.15, 0.95, 0.2), 0.8), ((0, -1, 0), (-0.45, 0.25, 0.85), 0.5)], elbow=(0.33, 0.82, 0.28))
    aim = [((0, -1, 0), (0.05, -0.72, 0.68), 0.7)]
    both_ends(p, 'R', (((-0.10, 0.96, 0.62), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}), (((-0.02, 0.815, 0.74), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}))
    person(p, ('cat', dict(look=(0, -4))), {'L': 'pinch', 'R': 'pinch'}, 'lap', 'violet', girth=0.86, sash='red', sleeves=1.55, head_size=1.12)
    fan(p, 'L', frame((-0.75, 0.62, 0.0), (0, 0, 1)))
    c = geo(block(-0.031, 0.031, -0.001, 0.001, -0.046, 0.046, bevel=0)).xf(np.array([[0, 1, 0, 0], [1, 0, 0, -0.030], [0, 0, 1, 0.012], [0, 0, 0, 1.0]]))
    held(p, 'R', 'stone-cloth-cream', c, [('#cfc6ae', '#ff7ad8'), ('#f3ecd9', '#ffb0ea')], 'plain', 0.6, at=(-0.064, -0.124, 0.036))
    return p


def boar(M):
    p = Person('player-n0', bulk=1.3, lift=layout.where('tavern-table', 'seat0')[1] - 0.845)
    seated(p, ((12, -6), (-12, 8)), (14, 0, 0))
    p.pose.update({'chest': (8, 0, 0), 'head': (0, 4, 0)})
    rests(p, 'L', (0.225, 0.955, 0.52), GRIP, [((0, 0, 1), (-0.15, 0.95, 0.2), 0.8), ((0, -1, 0), (-0.45, 0.25, 0.85), 0.5)], elbow=(0.36, 0.84, 0.32))
    aim = [((1, 0, 0), (0.25, -1, 0.0), 0.8), ((0, -1, 0), (0.45, -0.1, 0.85), 0.6)]
    both_ends(p, 'R', (((-0.22, 0.815, 0.56), (0.02, -0.08, 0), aim), dict(elbow=(-0.42, 0.86, 0.26))), (((-0.20, 0.875, 0.58), (0.02, -0.08, 0), aim), {}))
    person(p, ('boar', dict(look=(0, -4))), {'L': 'pinch', 'R': 'fist'}, 'lap', 'red', girth=1.30, belly=1.0, head_size=1.14, sleeves=0.60)
    fan(p, 'L', frame((-0.75, 0.62, 0.0), (0, 0, 1)))
    return p


def mouse(M):
    h = 1.0
    p = Person('watcher-n', h=h)
    p.pose.update({'spine': (7, 0, 0), 'chest': (3, 0, 0), 'head': (-4, 0, 0), 'foot.L': (0, 12, 0), 'foot.R': (0, -12, 0)})
    rests(p, 'L', (0.030, 0.655, 0.175), (-0.02, -0.08, 0), [((0, -1, 0), (-0.75, 0.35, 0.35), 0.6), ((-1, 0, 0), (-0.3, 0.0, -0.9), 0.5)], elbow=(0.185, 0.62, 0.04))
    aim = [((0, -1, 0), (0.75, 0.35, 0.35), 0.6), ((1, 0, 0), (0.3, 0.0, -0.9), 0.5)]
    both_ends(p, 'R', (((-0.022, 0.625, 0.190), (0.02, -0.08, 0), aim), dict(elbow=(-0.185, 0.62, 0.04))), (((-0.016, 0.655, 0.200), (0.02, -0.08, 0), aim), {}))
    person(p, ('mouse', {}), {'L': 'cup', 'R': 'cup'}, 'long', 'blue', girth=0.92, head_size=1.42, hem=0.16, sash='cream', sleeves=0.80)
    return p


def badger(M):
    p = Person('badger-smith', bulk=1.25)
    long = strike(p, M)
    person(p, ('badger', dict(look=(0, -8))), {'L': 'grip', 'R': 'grip'}, 'tunic', 'red', girth=1.30, belly=0.9, leather='leather', head_size=1.18, sleeves=0.46)
    tools(p, long)
    return p


def bellows_mouse(M):
    box = 0.36
    p = Person('bellows-mouse', h=1.0, lift=box)
    pump(p, M, 0.06, 0.02, 8, 16)
    person(p, ('mouse', {}), {'L': 'relax', 'R': 'grip'}, 'tunic', 'ochre', girth=0.92, head_size=1.42, sash='red')
    high = (box - 0.028) / 3
    sides = [block(-0.24, 0.24, -box + 0.006 + high * k, -box + high - 0.004 + high * k, sz * 0.17 - 0.011, sz * 0.17 + 0.011, bevel=0.004) for k in range(3) for sz in (-1, 1)]
    ends = [block(sx * 0.225 - 0.011, sx * 0.225 + 0.011, -box + 0.006 + high * k, -box + high - 0.004 + high * k, -0.16, 0.16, bevel=0.004) for k in range(3) for sx in (-1, 1)]
    top = [block(-0.245, 0.245, -0.024, -0.004, -0.180 + 0.092 * k, -0.092 + 0.092 * k, bevel=0.004) for k in range(4)]
    p.rig.add('pelvis', 'stone-timber', P_.shell(join(*sides, *ends, *top), WOOD, 'wood', 0.75, 25))
    return p


def raccoon(M):
    h = 1.5
    p = Person('raccoon-banker', h=h, lift=SEAT - 0.845 * h / 1.72)
    seated(p, ((8, 4), (-8, -12)), (12, 0, 0))
    p.pose.update({'chest': (7, 0, 0), 'head': (2, -6, 0)})
    c0, c1 = spot(M, 'mensa', (-0.26, 0.965, -0.23)), spot(M, 'mensa', (-0.08, 0.910, -0.22))
    aim = [((0, -1, 0), (0.0, -0.80, 0.60), 0.7)]
    both_ends(p, 'R', ((c0, (-PINCH[0], PINCH[1], PINCH[2]), aim), {}), ((c1, (-PINCH[0], PINCH[1], PINCH[2]), aim), {}))
    rests(p, 'L', spot(M, 'mensa', (0.12, 0.925, -0.18)), (-0.004, -0.150, 0.031), [((0, -1, 0), (-0.05, -0.55, 0.85), 0.8), ((-1, 0, 0), (-0.3, -0.9, -0.3), 0.6)], elbow=(0.28, 0.93, 0.18))
    person(p, ('raccoon', dict(look=(0, -8))), {'L': 'point', 'R': 'pinch'}, 'lap', 'green', girth=0.98, belly=0.4, head_size=1.16, sash='red')
    glasses(p, 1.16)
    coin = geo(cylinder(0.026, 0.005, (0, 0, 0), 14, 0.001)).xf(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]]))
    held(p, 'R', 'stone-gold', coin, P_.GOLD, 'metal', 1.0, at=(-0.064, -0.124, 0.036))
    return p


def glasses(p, size):
    """Spectacles, low on the nose."""
    ring = [tube([(sg * 0.036 + 0.0235 * math.cos(a), 0.079 + 0.0235 * math.sin(a), 0.1005 - 0.008 * abs(math.cos(a) * 0.0235 + 0.036) / 0.036) for a in np.linspace(0, 2 * math.pi, 19)], 0.0017, 5) for sg in (-1, 1)]
    arms = [tube([(sg * 0.0595, 0.081, 0.090), (sg * 0.088, 0.088, 0.045), (sg * 0.098, 0.092, 0.0)], 0.0015, 4) for sg in (-1, 1)]
    bridge = tube([(-0.0125, 0.080, 0.099), (0, 0.085, 0.104), (0.0125, 0.080, 0.099)], 0.0017, 5)
    s = p.s * size
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    p.rig.add('head', 'stone-gold', P_.shell(join(*ring, *arms, bridge), P_.GOLD, 'metal', 0.9).xf(M))


def fox(M):
    p = Person('client-n')
    p.pose.update({'spine': (6, -6, 0), 'chest': (3, 0, 0), 'head': (6, 4, 0), 'thigh.L': (-9, 0, 2), 'shin.L': (12, 0, 0), 'foot.L': (-3, 12, 0), 'foot.R': (0, -12, 0)})
    on = spot(M, 'mensa', (0.36, 0.95, 0.02))
    base = p.at('upperarm.R')
    way = on - base
    way = way / np.linalg.norm(way)
    aims = [((0, -1, 0), way, 1.0), ((1, 0, 0), (0.5, -0.8, 0), 0.3)]
    both_ends(p, 'R', ((base + way * 0.48 + np.array([0, 0.10, 0]), (0.004, -0.150, 0.031), aims), dict(start=[-55, 0, 5, -45, 0, 0, 0, 0])), ((base + way * 0.60, (0.004, -0.150, 0.031), aims), {}))
    rests(p, 'L', (0.145, 1.02, 0.185), (-0.02, -0.08, 0), [((0, -1, 0), (-0.75, 0.05, 0.60), 0.6), ((-1, 0, 0), (-0.1, 0.1, -1), 0.5)], elbow=(0.30, 1.12, -0.05))
    person(p, ('fox', dict(look=(0, -4))), {'L': 'fist', 'R': 'point'}, 'long', 'teal', girth=0.90, cape='brown', head_size=1.16, sleeves=1.60, hem=0.16)
    return p


# -- the pigeons

# What a pigeon is painted with, dark to light and then its neck: near black (the bars, the bill), slate (the head, the ends of its feathers), blue-grey, the pale
# grey of a closed wing, the neck's green, its violet, white. figures.js has the same seven places for the other coats (COATS).
PLUME = [('#17181d', '#17181d'), ('#474c58', '#474c58'), ('#7f8794', '#7f8794'), ('#adb2ba', '#adb2ba'), ('#3c6a5a', '#3c6a5a'), ('#54405f', '#54405f'), ('#e4e2dc', '#e4e2dc')]
SHANK = [('#7a2f2a', '#7a2f2a'), ('#c4584a', '#c4584a')]
BEAD = [('#0b0808', '#0b0808'), ('#c9611c', '#c9611c')]
APART = 3.0                                                          # the open wings are made this far to either side, or they would lie in the closed ones' light; figures.js hangs them on the shoulder


def pigeon():
    """One rock dove, 0.31 m from its bill to its tail, standing, facing +z: the dovecote's bird (polish/south/gate.py dove()) with its neck, its closed wings, its
    legs and a pair of open wings each on a bone. figures.js makes the flock of it."""
    e, q, b = sculpt.ell, sculpt.path, sculpt.blend
    r = C.Rig('pigeon')
    for name, head in (('body', (0, 0.078, 0.004)), ('head', (0, 0.140, 0.064)), ('fold', (0, 0.118, 0.0)), ('leg.L', (0.021, 0.058, 0.006)), ('leg.R', (-0.021, 0.058, 0.006)),
                       ('wing.L', (APART + 0.036, 0.134, 0.040)), ('tip.L', (APART + 0.170, 0.138, 0.052)), ('wing.R', (-APART - 0.036, 0.134, 0.040)), ('tip.R', (-APART - 0.170, 0.138, 0.052))):
        r.bone(name, 'body' if name in ('head', 'fold') else None, head)
    speck = lambda P, s, k: 0.16 * sculpt.noise(P, s, k)      # noqa: E731

    trunk = b(0.05, e((0, 0.106, -0.004), (0.056, 0.058, 0.102), (-17, 0, 0)), e((0, 0.119, 0.054), (0.050, 0.057, 0.052)))
    tail = q([(0, 0.088, -0.070), (0, 0.070, -0.135), (0, 0.060, -0.182)], [0.030, 0.034, 0.039], ((0, 1, 0.24), 0.16))
    trunk = b(0.022, trunk, tail)

    def coat(P):                                                     # slate on the breast, violet where the neck begins, paler to the vent, the tail's end dark
        k = 2.0 - 0.75 * heads.ease(0.02, 0.09, P[:, 2]) + 0.45 * heads.ease(0.085, 0.055, P[:, 1]) + speck(P, 0.012, 3)
        k = np.where((P[:, 2] > 0.052) & (P[:, 1] > 0.128), 5.0 - 0.5 * (P[:, 2] > 0.085), k)
        return np.where(P[:, 2] < -0.088, 1.75 + speck(P, 0.02, 4), k)
    r.add('body', 'stone-fur-grey', sculpt.mould(trunk, 0.0070, 860, PLUME, 'plain', coat, [(lambda P: -0.158 - P[:, 2], 0.35)], eps=0.005))

    neck = b(0.020, q([(0, 0.132, 0.056), (0, 0.166, 0.076), (0, 0.196, 0.084)], [0.043, 0.030, 0.0215]), e((0, 0.212, 0.092), (0.0215, 0.0215, 0.0255)))
    neck = b(0.008, neck, e((0, 0.209, 0.110), (0.0105, 0.0100, 0.0150)))

    def sheen(P):
        y = P[:, 1] + 0.10 * (P[:, 2] - 0.08) + 0.006 * sculpt.noise(P, 0.013, 7)
        return np.where(y > 0.187, 1.15 + speck(P, 0.01, 5), np.where(y > 0.160, 4.0 + 0.35 * np.clip((0.176 - y) / 0.012, 0, 1), 5.0 - 0.45 * np.clip((y - 0.148) / 0.012, 0, 1)))
    r.add('head', 'stone-fur-grey', sculpt.mould(neck, 0.0056, 600, PLUME, 'coat', sheen, eps=0.004))
    r.add('head', 'stone-fur-grey', sculpt.shell(tube([(0, 0.2090, 0.119), (0, 0.2070, 0.131), (0, 0.2035, 0.139), (0, 0.1995, 0.142)], [0.0056, 0.0042, 0.0028, 0.0008], 6), PLUME, 'plain', 0.5))
    r.add('head', 'stone-fur-grey', sculpt.shell(join(*[turn(block(-0.0032, 0.0032, -0.0019, 0.0019, -0.0052, 0.0052, bevel=0.0012), 'x', 14) for _ in range(1)]), PLUME, 'plain', 6.0).xf(place(0, 0.2146, 0.1235)))      # the white at the root of the bill
    for s in (-1, 1):
        for rad, out, k in ((0.0046, 0.0186, 1.0), (0.0026, 0.0208, 0.0)):
            r.add('head', 'stone-eye', sculpt.shell(sculpt_ball(rad, (s * out, 0.2158, 0.1005)), BEAD, 'eye', k))

    # closed: a long shield along each flank, its two bars, and the dark ends of the long feathers crossed over the tail's root
    shield = b(0.006, e((0.047, 0.119, -0.012), (0.0150, 0.043, 0.080), (-15, 8, 0)), q([(0.047, 0.118, -0.050), (0.033, 0.098, -0.108), (0.015, 0.084, -0.158)], [0.026, 0.017, 0.006], ((1, 0.35, 0), 0.34)))
    slant = lambda P: P[:, 2] + 0.62 * (P[:, 1] - 0.110)      # noqa: E731

    def wing(P):
        rows = 0.30 * np.sin(slant(P) * 470 + 2.5 * np.sin(P[:, 1] * 160))      # coverts, row over row
        return np.where(slant(P) < -0.082, 0.95 + speck(P, 0.02, 8), 2.62 + 0.5 * np.minimum(rows, 0) + speck(P, 0.014, 6))
    bars = [(lambda P, a=a, w=w: w - np.abs(slant(P) - a - 0.004 * np.sin(P[:, 1] * 330)), 0.15) for a, w in ((-0.040, 0.0052), (-0.068, 0.0066))]
    r.add('fold', 'stone-fur-grey', sculpt.mould(shield, 0.0062, 490, PLUME, 'plain', wing, bars, eps=0.004))

    for side, s in (('L', 1), ('R', -1)):
        foot = b(0.0, q([(0.021, 0.060, 0.004), (0.023, 0.007, 0.010)], [0.0062, 0.0042]), *[q([(0.023, 0.005, 0.010), (0.023 + 0.015 * t, 0.0034, 0.038 - 0.006 * abs(t))], [0.0044, 0.0028]) for t in (-1, 0, 1)], q([(0.023, 0.005, 0.010), (0.023, 0.0034, -0.010)], [0.0040, 0.0026]))
        if s < 0:
            break                                                    # the left leg and wing are the right ones too, and the closed one: figures.js, flock() turns them over
        r.add('leg.' + side, 'stone-fruit-rose', sculpt.mould(foot if s > 0 else sculpt.mirrored(foot), 0.0030, 300, SHANK, 'plain', lambda P: np.clip(0.75 + sculpt.noise(P, 0.006, 2), 0, 1)))
        quill(r, side, s)
    return r


def sculpt_ball(r, at):
    import tkit
    return tkit.ball(r, at, 1)


def quill(r, side, s):
    """An open wing: the arm's coverts, nine flight feathers behind them, pale grey with two dark bars across, and on the next bone the hand's nine, longest at the outer
    edge, darkening to their points. Each lies half over the next, its outer edge up and its inner edge in the other's shade; nearly white underneath."""
    CUTS = ((0.0, 0.70), (0.30, 1.0), (0.42, 1.0), (0.56, 1.0), (0.84, 0.94), (0.94, 0.70), (1.0, 0.20))

    def feather(root, way, long, wide, y, tones, droop=0.10):
        d = np.array(way, dtype=float) / np.linalg.norm(way)
        n = np.array([d[1], -d[0]])
        V, K, N = [], [], []
        for (t, w), k in zip(CUTS, tones):
            for g in (-1, 0, 1):                                     # the edge that is seen, the shaft, the edge that is covered
                at = np.array(root) + d * long * t + n * wide * 0.5 * w * g
                V.append((s * (APART + at[0]), y - droop * long * t ** 2 + (0.0022 if g == 0 else 0.0), at[1]))
                K.append(k - (0.45 if g == 1 else 0.12 if g == 0 else 0.0))
                N.append(np.array([s * n[0] * g * 0.55, 1.0, n[1] * g * 0.55]))
        T = np.array([t for i in range(len(CUTS) - 1) for c in (0, 1) for a in (3 * i + c,) for t in ((a, a + 1, a + 4), (a, a + 4, a + 3))])
        V, K, N = np.array(V), np.array(K, dtype=float), np.array(N)
        N /= np.linalg.norm(N, axis=1)[:, None]
        up = float(np.cross(V[T[0][1]] - V[T[0][0]], V[T[0][2]] - V[T[0][0]])[1]) > 0
        top = T if up else T[:, ::-1]
        low = top[:, ::-1]
        return sculpt.Skin(V, np.concatenate([top, low]), np.concatenate([N[top].reshape(-1, 3), -N[low].reshape(-1, 3)]), np.clip(np.concatenate([K[top].ravel(), 2.55 + 0.35 * K[low].ravel() / 3]), 0, 3.0), PLUME, 'plain')
    for k in range(9):
        t = k / 8
        r.add('wing.' + side, 'stone-fur-grey', feather((0.034 + 0.136 * t, 0.030 + 0.010 * t), (0.05 + 0.16 * t, -1), 0.122 + 0.010 * t, 0.034, 0.1340 + 0.0010 * k, (2.75, 2.70, 0.35, 2.60, 2.50, 0.60, 1.60)))
    for k in range(9):
        t = k / 8
        a = math.radians(-76 + 82 * t)
        r.add('tip.' + side, 'stone-fur-grey', feather((0.164 + 0.040 * t, 0.030 + 0.026 * t), (math.cos(a), math.sin(a)), 0.126 + 0.056 * min(1.0, 1.5 * t) - 0.012 * (k == 8), 0.034 - 0.013 * t, 0.1362 + 0.0011 * k, (2.60, 2.50, 2.35, 2.10, 1.45, 1.10, 0.85), 0.14))
    q, b = sculpt.path, sculpt.blend
    arm = b(0.014, q([(APART + 0.022, 0.133, 0.026), (APART + 0.095, 0.139, 0.044), (APART + 0.172, 0.139, 0.040)], [0.032, 0.030, 0.022], ((0, 1, 0), 0.22)))
    hand = q([(APART + 0.156, 0.139, 0.042), (APART + 0.215, 0.140, 0.052), (APART + 0.262, 0.139, 0.036)], [0.021, 0.015, 0.006], ((0, 1, 0), 0.26))
    scales = lambda P: 2.62 + 0.32 * np.sin(P[:, 2] * 420 + 2.2 * np.sin(P[:, 0] * 190)) + 0.15 * sculpt.noise(P, 0.015, 9)      # noqa: E731    coverts, row over row
    for bone, f, tris in (('wing.', arm, 260), ('tip.', hand, 150)):
        r.add(bone + side, 'stone-fur-grey', sculpt.mould(f if s > 0 else sculpt.mirrored(f), 0.0075, tris, PLUME, 'plain', scales))


# -- the company: who stands about the piazza and the street besides the keepers
#
# A person is forty to eighty kilobytes, so these fetch no body of their own: each is a pose and what is in its hands, and says whose body and whose head
# the site is to lend it (figures.js, lent()): two figures of the same file, in other cloth, at another size.
#   like(p, body, head, dye, less, limbs)   dye: {the cloth it was: the cloth it is}; less: cloths, hides and metals of the body's that are left off

# What most of a town wears: wool and linen as they came, or dyed once and washed since. By day dull; after hours the register's violet, teal and lamp-gold are in them.
# In the folds as a built file has them, on the light, the border: [[day, night], ...]
WORN = {
    'linen': [['#756d5f', '#625a6c'], ['#c3baa8', '#a09aa8'], ['#a5997f', '#988c9c']],
    'flax': [['#665d4c', '#5c5262'], ['#aea38b', '#b4a69c'], ['#8a7a5f', '#84728a']],
    'wool': [['#443c35', '#40364a'], ['#84786c', '#8c8090'], ['#a49784', '#a898a8']],
    'dun': [['#4e4030', '#503e3e'], ['#8f7b5c', '#a48464'], ['#64503a', '#66504c']],
    'ochre': [['#5c4829', '#684c30'], ['#a68a5a', '#b48e5c'], ['#765242', '#7c4244']],
    'rust': [['#463025', '#50283a'], ['#87614c', '#b0604c'], ['#a98f6a', '#c8a060']],
    'russet': [['#3b281d', '#46282c'], ['#7a5039', '#9c5a44'], ['#64422f', '#84503e']],
    'madder': [['#4e3431', '#541f3a'], ['#926a5f', '#b05064'], ['#bda891', '#cca880']],
    'woad': [['#303a41', '#243264'], ['#6b7a81', '#5c78b0'], ['#b1a997', '#b8acb4']],
    'olive': [['#3a3b2b', '#1e4644'], ['#717259', '#4c9880'], ['#a1946a', '#ccaa6c']],
    'chalk': [['#8f897c', '#777082'], ['#e2dccd', '#b6b1c0'], ['#cfc8b8', '#a8a2b4']],
    'plum': [['#38303a', '#3e2a78'], ['#6d5f69', '#8462c0'], ['#a99983', '#ccaa70']],
}


def ramp_of(cloth):
    """A cloth's colours as a built file has them: polish/folk.py leaves the hollows of those in people.py a fifth darker."""
    if cloth in WORN:
        return WORN[cloth]
    low = lambda c: '#%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * 0.8) for i in (1, 3, 5))      # noqa: E731
    c = P_.CLOTH[cloth]
    return [[low(c[0][0]), low(c[0][1])], *[list(v) for v in c[1:]]]


# the reader's: a skin darker than the five, and black hair gone grey, cropped
DARK = [('#1f1613', '#2a1f26'), ('#402d25', '#48353a'), ('#38211d', '#40292f')]
PEPPER = [('#1d1a17', '#1a1820'), ('#5f5a52', '#4c4a56')]
IRON_GREY = [('#2c2b2a', '#26252e'), ('#85827c', '#6a6874')]           # player-a's

PLUMB = {'client-n': 'brown'}                                        # whose cloak was draped on one who bends over a table: on another it is turned to hang as it did (figures.js, lent())


def like(p, body, head, dye=None, less=(), size=1.0, limbs=None, holds=None, skin=None, hair=None, build=None, mien=None, years=None, bent=False, hem=None, low=None, clean=False, beard=None, palm=None):
    """size: the head's, against the body it is on. limbs: whose arms, hands and feet, where the body lent has none of its own. holds: who has the same thing in the same
    hand, and lends that too: it is in the file once. skin, hair: of heads.SKINS and heads.HAIRS, or a ramp of its own, instead of what that head has.
    build: (how broad, how deep, how far the belly stands out in metres, how thick the limbs, and for a child the neck) against the body lent
    (figures.js, built()).
    palm: 1 (districts/east_cast.py), the left hand is the lent body's right one, in a mirror; 'R' (districts/south_people.py), the right hand is its left one.
    mien: (how broad, how high, how deep, how much broader at the jaw) the head against the one lent; years: how old its face is drawn, 0 to 1.
    bent: who leans far over from the waist: the belt and the blouse's edge stay with the hips, and the blouse bends above them (figures.js, girded()).
    hem: (where the skirt or cloak lent ends, where it ends here, how much higher that is a metre to the left, and for a cloak where the tunic under it ends), metres at 1.72 m (figures.js, hemmed()).
    low: (how high a toga's upper edge is at the right hip, before the belly and at the left forearm, how far to the left the end over the shoulder lies), metres at 1.72 m: it is round the waist, with
    the tunic seen over it (figures.js, lowered()).
    beard: how dark the face's stubble is drawn, 0 to 0.85, instead of that head's.
    clean: no dust of the street on the legs and feet of limbs: it is paler than a dark skin.
    less: 'feet' with limbs: of those limbs the legs, feet and sandals alone."""
    p.like = {**{k: v for k, v in (('body', body), ('head', head), ('limbs', limbs)) if v}, 'size': size, 'dye': [[P_.CLOTH[a][1][0], ramp_of(b)] for a, b in (dye or {}).items()], 'less': [P_.CLOTH[c][1][0] if c in P_.CLOTH else c for c in less], **({'holds': holds} if holds else {}), **({'plumb': P_.CLOTH[PLUMB[body]][1][0]} if body in PLUMB else {})}
    if build:
        p.like['build'] = list(build)
    if mien:
        p.like['mien'] = list(mien)
    if years is not None:
        p.like['years'] = years
    if bent:
        p.like['bent'] = True
    if beard is not None:
        p.like['beard'] = beard
    if clean:
        p.like['clean'] = True
    if palm:
        p.like['palm'] = palm
    if hem:
        p.like['hem'] = list(hem)
    if low:
        p.like['low'] = list(low)
    if skin:
        p.like['skin'] = [list(c) for c in (heads.SKINS[skin] if isinstance(skin, str) else skin)]
        if not isinstance(skin, str) or skin in 'be':              # with brown eyes, whatever that head's are
            p.like['iris'] = [list(c) for c in heads.IRIS['brown']]
    if hair:
        p.like['hair'] = [list(c) for c in (heads.HAIRS[hair] if isinstance(hair, str) else hair)]
    return p


APPLE = [('#5a1410', '#3a1024'), ('#b83a24', '#803048')]
CLAY = [('#5e2c18', '#38222c'), ('#b8683c', '#7e5248'), ('#d99468', '#a87c6c')]
CRUST = [('#5a3014', '#33202a'), ('#b0763c', '#6e4c42')]
SACK = [('#6b5838', '#463c50'), ('#b89c6c', '#80748c'), ('#d8c496', '#a89cb0')]
WICKER = [('#4a2c14', '#33223a'), ('#a8743c', '#74566a'), ('#d0a066', '#a08094')]


def put(p, bone, material, g, ramp, finish, tint, at, smooth=40.0):
    """A thing made in metres about its own origin, laid at a 4x4 of the pose, rigid to a bone."""
    p.hang(bone, material, P_.shell(g, ramp, finish, tint, smooth).xf(at))


def standing(p, wide=11):
    p.pose.update({'foot.L': (0, wide, 0), 'foot.R': (0, -wide, 0), 'thigh.L': (-3, 0, 3), 'thigh.R': (3, 0, -3)})


def on_hip(p, side):
    s = 1 if side == 'L' else -1
    rests(p, side, p.at('pelvis', s * 0.165 * p.b, 0.080, 0.050) + np.array([0, p.lift, 0]), (-0.02 * s, -0.075, 0.0), [((0, -1, 0), (-0.55 * s, -0.35, 0.75), 0.5), ((-s, 0, 0), (-0.8 * s, 0, -0.5), 0.6)], elbow=p.at('upperarm.' + side, s * 0.15, -0.22, -0.10) + np.array([0, p.lift, 0]))


def jar(high=0.42, wide=0.135):
    """A water jar: a foot, a belly high up, a narrow neck, a rolled lip and two handles from the neck to the shoulder."""
    h, w = high, wide
    pts = [(0, 0), (0.38 * w, 0), (0.37 * w, 0.05 * h), (0.70 * w, 0.24 * h), (0.95 * w, 0.44 * h), (w, 0.56 * h), (0.90 * w, 0.68 * h), (0.55 * w, 0.78 * h), (0.34 * w, 0.90 * h), (0.46 * w, 0.97 * h), (0.47 * w, h), (0.34 * w, 0.98 * h)]
    from tkit import lathe
    ears = [tube([(s * 0.33 * w, 0.93 * h, 0), (s * 0.66 * w, 0.95 * h, 0), (s * 0.80 * w, 0.84 * h, 0), (s * 0.78 * w, 0.72 * h, 0)], 0.0095, 4) for s in (-1, 1)]
    return join(lathe(pts, 12), *ears)


def jar_on_shoulder(p):
    """The full jar on the left shoulder, a hand up to its neck; the other on the hip."""
    standing(p, 9)
    b, s = p.b, p.s
    p.pose.update({'spine': (0, 0, -3), 'chest': (2, 0, -3), 'head': (4, 14, 5), 'thigh.R': (-12, 0, -3), 'shin.R': (14, 0, 0), 'foot.R': (-2, -14, 0)})
    M = place(*(p.at('chest', 0.205 * b, 0.205, -0.030)), 90, s) @ rot_('x', 16) @ rot_('y', 0)
    top = (M @ np.array([0, 0.335, 0.0, 1]))[:3]
    goal = top + np.array([0.075, 0.0, 0.055]) * s
    rests(p, 'L', goal, (-0.020, -0.085, 0.0), [((-1, 0, 0), (-0.8, -0.1, -0.5), 0.7), ((0, -1, 0), (-0.45, 0.75, 0.2), 0.5)], elbow=p.at('upperarm.L', 0.24, 0.05, 0.10))
    on_hip(p, 'R')
    put(p, 'chest', 'stone-clay', jar(), CLAY, 'plain', 1.05, M)


def rot_(axis, deg):
    import tkit
    return np.array(tkit.rot(axis, deg))


def dabbling(p):
    """Bent over the basin's rim, one palm flat on it, and with the other hand a dipper in the water beyond, back and forth. The rim (polish/square.py) is 1.16 m high and 0.54 across, and
    begins 0.14 before who stands at 3.66; the water is 0.18 lower. Whoever does this is 1.2 m high, or their arm does not come across."""
    standing(p, 6)
    p.pose.update({'spine': (34, 0, 0), 'chest': (16, 0, 0), 'head': (-20, 12, 0)})
    rim = 1.16
    aim = [((0, -1, 0), (0, -1, 0.05), 0.5), ((1, 0, 0), (1, 0, 0), 0.4), ((0, 0, 1), (0, 0, 1), 0.7)]
    both_ends(p, 'R', (((-0.17, rim + 0.045, 0.50), (-GRIP[0], GRIP[1], GRIP[2]), aim), {}), (((-0.02, rim + 0.045, 0.50), (-GRIP[0], GRIP[1], GRIP[2]), aim), {}))
    rests(p, 'L', (0.21, rim - 0.006, 0.34), (-0.012, -0.090, 0.0), [((0, -1, 0), (-0.25, 0, 0.95), 0.6), ((-1, 0, 0), (0, -1, 0), 0.8)], elbow=(0.30, rim + 0.10, 0.12))
    ladle = join(tube([(0, 0, -0.07), (0, 0.004, 0.10), (0, 0.002, 0.27), (0, -0.018, 0.330), (0, -0.065, 0.370), (0, -0.16, 0.396), (0, -0.31, 0.416)], [0.010, 0.008, 0.008, 0.008, 0.008, 0.008, 0.010], 6), move(bowl(0.55), 0, -0.355, 0.478))
    held(p, 'R', 'stone-timber', turn(ladle, 'x', 14), WOOD, 'wood', 1.0)      # the wrist does not bend so far: it lies aslant in the fist, its handle level


def calling(p):
    """The wares cried: an open hand out toward who comes, the other on the hip."""
    standing(p, 13)
    h, y = p.s, p.lift
    p.pose.update({'spine': (-2, 8, 0), 'chest': (-2, 6, 0), 'head': (-4, -8, 0)})
    aim = [((0, -1, 0), (-0.35, 0.25, 0.90), 0.7), ((1, 0, 0), (0.2, 0.95, 0.1), 0.7)]
    from tkit import ball
    held(p, 'R', 'stone-fruit-red', join(ball(0.036, (0, 0, 0), 2), tube([(0, 0.030, 0), (0.006, 0.052, 0.004)], 0.0025, 4)), APPLE, 'plain', 0.9, at=(-0.050, -0.080, 0.010))
    both_ends(p, 'R', (((-0.34 * h, 1.12 * h + y, 0.36 * h), (0, -0.09, 0), aim), {}), (((-0.44 * h, 1.27 * h + y, 0.34 * h), (0, -0.09, 0), aim), {}))
    on_hip(p, 'L')


def bowl(size=1.0):
    from tkit import lathe
    return lathe([(r * size, y * size) for r, y in ((0, 0), (0.045, 0), (0.050, 0.012), (0.095, 0.045), (0.120, 0.090), (0.113, 0.090), (0.088, 0.050), (0.0, 0.020))], 13 if size > 0.6 else 9)


def showing(p, ramp=CLAY):
    """A bowl held out in both hands, turned to be looked at."""
    standing(p, 10)
    h, y = p.s, p.lift
    p.pose.update({'spine': (3, 0, 0), 'chest': (3, 0, 0), 'head': (12, -6, 0)})
    for side, s in (('L', 1), ('R', -1)):
        aim = [((0, -1, 0), (-0.45 * s, 0.05, 0.9), 0.6), ((-s, 0, 0), (-0.75 * s, 0.55, 0.1), 0.7)]
        both_ends(p, side, (((s * 0.115 * h, 1.085 * h + y, 0.350 * h), (-0.030 * s, -0.085, 0.0), aim), {}), (((s * 0.115 * h, 1.165 * h + y, 0.385 * h), (-0.030 * s, -0.085, 0.0), aim), {}))
    M = place(*(p.at('hand.R') + (p.at('hand.L') - p.at('hand.R')) * 0.5 + np.array([0, -0.020, 0.075]) * h), 0, h)
    put(p, 'hand.R', 'stone-clay', bowl(), ramp, 'plain', 1.2, M)


def folded(p):
    """Arms folded, weight on one leg: nobody is buying."""
    standing(p, 14)
    h, y = p.s, p.lift
    p.pose.update({'spine': (-3, 0, 2), 'chest': (0, 0, 2), 'head': (6, 20, 0), 'thigh.L': (-13, 0, 4), 'shin.L': (15, 0, 0)})
    rests(p, 'L', (-0.115 * h * p.b, 1.150 * h + y, 0.235 * h * p.b), (-0.01, -0.07, 0), [((0, -1, 0), (-0.95, 0.15, -0.10), 0.8), ((-1, 0, 0), (0, 0, -1), 0.6)], elbow=(0.285 * h * p.b, 1.120 * h + y, 0.12 * h))
    rests(p, 'R', (0.125 * h * p.b, 1.205 * h + y, 0.245 * h * p.b), (0.01, -0.07, 0), [((0, -1, 0), (0.95, 0.25, -0.15), 0.8), ((1, 0, 0), (0, 0, -1), 0.6)], elbow=(-0.285 * h * p.b, 1.150 * h + y, 0.14 * h))
    b = p.b                                                          # a cloth over the shoulder, to wipe the ware with
    line = [(0.128 * b, 1.175, 0.150), (0.136 * b, 1.300, 0.146), (0.142 * b, 1.420, 0.098), (0.146 * b, 1.472, 0.010), (0.142 * b, 1.420, -0.092), (0.138 * b, 1.290, -0.134)]
    cloth = [sculpt.path(sculpt.curve([(x + d, q, z * b) for x, q, z in line], 4), 0.020, ((0, 0.5, 1), 0.34)) for d in (-0.026, 0.004, 0.032)]
    p.hang('chest', 'stone-cloth-cream', sculpt.mould(p.u('chest', sculpt.blend(0.014, *cloth)), 0.0085, 640, P_.CLOTH['cream'], 'weave', lambda P: np.clip(0.8 + 0.5 * sculpt.noise(P, 0.03, 4), 0, 1)))


def telling(p, feet, ramp=CREAM, clear=0.0):
    """On the bench, telling it: a hand opened toward the other. clear: how much nearer to himself it stays, metres, for who hears it has his own hands there."""
    seated(p, feet, (5, -8, 0))
    p.pose.update({'chest': (3, -12, 0), 'head': (0, -30, 0)})
    h = p.s
    aim = [((0, -1, 0), (-0.35, 0.10, 0.9), 0.6), ((1, 0, 0), (0.5, 0.8, 0.2), 0.7)]
    both_ends(p, 'R', (((-0.24 * h + clear, 0.70, 0.40), (0, -0.09, 0), aim), {}), (((-0.34 * h + clear, 0.86, 0.42), (0, -0.09, 0), aim), {}))
    over = 0.132 if p.like['body'] == 'player-d0' else 0.178              # the fist lies on the cloth of the lap, not in it: a robe's is the thicker
    rests(p, 'L', p.at('shin.L', 0.0, over, -0.05) + np.array([0, p.lift, 0]), (-0.015, -0.085, 0), [((-1, 0, 0), (0, -1, 0.1), 0.8), ((0, -1, 0), (-0.1, -0.15, 1), 0.6)])
    held(p, 'L', 'stone-cloth-cream', turn(join(cylinder(0.014, 0.17, (0, -0.085, 0), 9, 0.002)), 'x', 90), ramp, 'plain', 0.9)


def hearing(p, feet, tall=0.80):
    """And hearing it out, both hands on the head of a stick, so tall."""
    seated(p, feet, (12, 6, 0))
    p.pose.update({'chest': (6, 8, 0), 'head': (-6, 32, 4)})
    top = np.array([0.015, tall + 0.04, 0.60 * p.s])
    for side, s, up in (('L', 1, 0.030), ('R', -1, 0.0)):
        rests(p, side, top + [0.012 * s, up, 0], (-0.022 * s, -0.080, 0), [((-s, 0, 0), (0, -1, 0.1), 0.8), ((0, -1, 0), (-0.45 * s, -0.1, 0.8), 0.6)])
    p.hang('pelvis', 'stone-timber', P_.shell(join(tube([(0, 0.004, 0.02), (0.004, 0.40, 0.0), (0, tall, 0)], [0.0105, 0.0115, 0.0135], 8), cylinder(0.022, 0.034, (0, tall, 0), 10, 0.008)), WOOD, 'wood', 0.7).xf(place(top[0], -p.lift, top[2])))


# How each body that is lent with a toga or a cloak holds its left arm: its cloth was laid for that and no other. hand, elbow, where the fingers and the palm look.
DRAPED = {
    'client-d': ((0.17, 1.09, 0.235), (0.27, 1.12, 0.0), (-0.55, 0.1, 0.80), (-0.6, 0.3, -0.6)),
    'watcher-d': ((0.17, 1.075, 0.245), (0.27, 1.10, 0.0), (-0.55, 0.05, 0.80), (-0.6, 0.5, -0.5)),
    'client-n': ((0.145, 1.02, 0.185), (0.30, 1.12, -0.05), (-0.75, 0.05, 0.60), (-0.1, 0.1, -1)),
}


def draped(p, body):
    """Weight on the right leg, the left arm under its cloth."""
    h, up = p.s, np.array([0, p.lift, 0])
    hand, elbow, way, palm = DRAPED[body]
    p.pose.update({'spine': (4, -6, 0), 'chest': (3, 0, 0), 'thigh.L': (-9, 0, 2), 'shin.L': (12, 0, 0), 'foot.L': (-3, 12, 0), 'foot.R': (0, -12, 0)})
    rests(p, 'L', np.array(hand) * h + up, (-0.02, -0.085, 0), [((0, -1, 0), way, 0.6), ((-1, 0, 0), palm, 0.5)], elbow=np.array(elbow) * h + up)


def scroll(p, side, open_=0.0):
    """A roll in a fist, upright; open_: how much of it is unrolled."""
    from tkit import lathe
    rod = lambda r, x: move(lathe([(0, -0.125), (0.005, -0.125), (0.005, -0.105), (r, -0.103), (r, 0.103), (0.005, 0.105), (0.005, 0.125), (0, 0.125)], 8), x, 0, 0)      # noqa: E731
    parts_ = [rod(0.014, 0)] + ([rod(0.012, -open_), block(-open_, 0, -0.100, 0.100, -0.0012, 0.0012, bevel=0)] if open_ else [])
    at = p.at('hand.' + side, *(GRIP if side == 'L' else (-GRIP[0], GRIP[1], GRIP[2])))
    put(p, 'hand.' + side, 'stone-cloth-cream', join(*parts_), CREAM, 'plain', 0.9, place(*at, 0, p.s) @ rot_('x', -28))


def reading(p, body):
    """On the Workshop's steps, a roll open in the fist its toga lies over, a finger going down it."""
    draped(p, body)
    h, y = p.s, p.lift
    p.pose['head'] = (17, 10, 0)
    aim = [((0, -1, 0), (0.80, 0.05, 0.60), 0.9), ((1, 0, 0), (0.3, -0.8, 0.4), 0.3)]
    both_ends(p, 'R', (((-0.050 * h, 1.170 * h + y, 0.300 * h), (0.004, -0.170, 0.031), aim), {}), (((-0.045 * h, 1.090 * h + y, 0.310 * h), (0.004, -0.170, 0.031), aim), {}))
    scroll(p, 'L', 0.15 * h)


OPEN = {                                                             # how he holds it, degrees: 36 cm from his eyes, 54 under level, as he does from near
    'upperarm.L': (-19.95, 0.3, 6.4), 'forearm.L': (-97.6, -6.8, -1.1), 'hand.L': (0, 0, 0),
    'upperarm.R': (-34.95, 6.1, -22.7), 'forearm.R': (-85.5, 23.2, -2.0), 'hand.R': (0, 0, 0),
}
PAPYRUS = [('#54452c', '#463c50'), ('#957c54', '#80748c')]


def reading_open(p, body):
    """On the temple's steps, a roll open between his two fists before his breast, the right one going a little down it."""
    from tkit import lathe
    draped(p, body)
    p.pose.update({'head': (17, 10, 0), **OPEN})
    p.act.update({'upperarm.R': (-36.7, 8.1, -20.6), 'forearm.R': (-82.6, 23.8, -7.1), 'hand.R': (0.2, 0, -0.3)})
    left, right = p.at('hand.L', *GRIP), p.at('hand.R', -GRIP[0], *GRIP[1:])
    wide = float(np.linalg.norm(left - right)) / p.s
    along = (left - right) / np.linalg.norm(left - right)
    up = np.array([0, math.cos(25 * RAD), -math.sin(25 * RAD)])
    up -= along * (up @ along)
    up /= np.linalg.norm(up)
    at = np.eye(4)
    at[:3, 0], at[:3, 1], at[:3, 2], at[:3, 3] = along * p.s, up * p.s, np.cross(along, up) * p.s, (left + right) / 2
    rod = [(0, -0.150), (0.006, -0.150), (0.006, -0.122), (0.015, -0.120), (0.015, 0.120), (0.006, 0.122), (0.006, 0.150), (0, 0.150)]
    sheet = block(-wide / 2, wide / 2, -0.118, 0.118, -0.0012, 0.0012, bevel=0)
    put(p, 'hand.L', 'stone-cloth-cream', join(*[move(lathe(rod, 8), x, 0, 0) for x in (-wide / 2, wide / 2)], sheet), PAPYRUS, 'plain', 0.9, at)


def saying(p, body, up=0.0, turn_=0, has='roll', out=0.0):
    """One of two who talk: the right hand out with what is said. up: how high it goes, metres; turn_: the head's, toward the other; has: what is in the left fist, a
    roll, a purse hung by its strings, two wax tablets or a lantern; out: how far to the side the hand is, clear of the face."""
    draped(p, body)
    h, y = p.s, p.lift
    p.pose['head'] = (-2 - 14 * up, turn_, 0)
    base = p.at('upperarm.R') + np.array([0, y, 0])
    aim = [((0, -1, 0), (-0.05, 0.10 + up, 0.90), 0.8), ((1, 0, 0), (0.7, 0.3, 0.0), 0.4)]
    both_ends(p, 'R', ((base + np.array([-0.02 - 0.8 * out, -0.16 + 0.5 * up, 0.44 - 0.4 * out]) * h, (0.0, -0.090, 0), aim), dict(start=[-55, 0, 5, -45, 0, 0, 0, 0])), ((base + np.array([-0.07 - out, -0.02 + up, 0.42 - 0.4 * out]) * h, (0.0, -0.090, 0), aim), {}))
    if has == 'roll':
        return scroll(p, 'L')
    from tkit import lathe
    M = place(*p.at('hand.L', *GRIP), 25, h)
    if has == 'purse':
        bag = lathe([(0, -0.170), (0.034, -0.166), (0.050, -0.140), (0.046, -0.108), (0.020, -0.078), (0.014, -0.066), (0.024, -0.046), (0.006, -0.050), (0, -0.052)], 10)
        put(p, 'hand.L', 'stone-cloth-brown', join(bag, tube([(0.004, -0.060, 0), (0.003, 0.012, 0)], 0.0035, 4)), P_.CLOTH['leather'], 'hide', 0.9, M)
    elif has == 'lantern':
        lantern(p, 'L')
    elif has == 'tablets':
        put(p, 'hand.L', 'stone-timber', join(*[move(block(-0.062, 0.062, -0.030, 0.150, -0.005, 0.005, bevel=0.002), 0, 0, 0.012 * k) for k in range(2)]), WOOD, 'wood', 1.0, M @ rot_('x', -30))


def orating(p, body, orb):
    """From the library's porch: the right hand raised, by Office hours to be heard, after hours with a light over it."""
    saying(p, body, 0.26, -6, None if orb else 'roll', out=0.24)
    if orb:
        from tkit import ball
        put(p, 'hand.R', 'lit-wisp', ball(0.062, (0, 0, 0), 2), [('#8fd4ff', '#74c8ff'), ('#d8f2ff', '#bfeaff')], 'lit', 0.5, place(*(p.at('hand.R') + np.array([0, 0.235, 0.02]) * p.s)))
        return
    blade = np.array([(-0.004, 0.0, 0), (0.004, 0.0, 0), (0.0125, 0.024, 0), (0, 0.054, 0), (-0.0125, 0.024, 0)])
    pair = np.concatenate([Geo(np.concatenate([blade, blade - [0, 0, 0.0012]]), None, None).V @ np.array(rot_('x', a))[:3, :3].T for a in (-20, 34)])
    leaf = Geo(pair, np.concatenate([np.array([0, 1, 2, 3, 4, 9, 8, 7, 6, 5]) + 10 * k for k in range(2)]), np.full(4, 5))
    ring = []
    for k in range(-7, 8):                                           # a wreath, open over the brow
        a = math.pi + k * 0.375
        M = place(0.094 * math.sin(a), 0.148 - 0.018 * math.cos(a), -0.012 + 0.111 * math.cos(a), math.degrees(a) + (90 if k < 0 else -90)) @ rot_('z', 0) @ rot_('x', 62)
        ring += [P_.shell(leaf, [('#26331c', '#1c2c28'), ('#5d7238', '#3c6850'), ('#9aa65a', '#6c9870')], 'plain', 0.9 + 0.5 * (k % 3 == 0), 20).xf(M)]
    size = np.diag([p.s, p.s, p.s, 1.0])
    size[:3, 3] = p.J['head']
    for g in ring:
        p.rig.add('head', 'stone-leaf-olive', g.xf(size))


def leaning(p):
    """Hearing somebody out, both hands on a staff, the weight on it."""
    standing(p, 14)
    h, y = p.s, p.lift
    p.pose.update({'spine': (9, 0, 3), 'chest': (5, 0, 2), 'head': (-10, 6, 5), 'thigh.L': (-14, 0, 3), 'shin.L': (16, 0, 0)})
    foot = np.array([-0.10, 0, 0.40]) * h
    top = np.array([-0.06, 1.30, 0.27]) * h
    way = (top - foot) / np.linalg.norm(top - foot)
    for side, s, at in (('R', -1, 0.80), ('L', 1, 0.885)):
        rests(p, side, foot + (top - foot) * at + [0, y, 0], (GRIP[0] * s, GRIP[1], GRIP[2]), [((0, 0, 1), way, 0.8), ((0, -1, 0), (-0.75 * s, 0.05, 0.6), 0.5)])
    put(p, 'hand.R', 'stone-timber', tube([tuple(foot + [0, 0.012, 0]), tuple(foot + (top - foot) * 0.5 + np.array([0.006, 0, 0.004])), tuple(top)], [0.0125 * h, 0.0135 * h, 0.0165 * h], 7), WOOD, 'wood', 0.75, place(0, -y, 0))


def clasped(p, up=0):
    """Hearing it with a loaf held to the breast. up: how far the head is thrown back."""
    standing(p, 8)
    h, y = p.s, p.lift
    p.pose.update({'spine': (-1, 0, -2), 'chest': (0, 0, -1), 'head': (-up, 5, 3)})
    for side, s, high in (('L', 1, 1.055), ('R', -1, 1.000)):
        rests(p, side, np.array([0.010 * s, high, 0.250 + 0.022 * s]) * h * [p.b, 1, p.b ** 0.5] + [0, y, 0], (0.0, -0.095, 0), [((0, -1, 0), (-0.95 * s, 0.10, 0.25), 0.7), ((-s, 0, 0), (0, 0.45, -0.9), 0.6)], elbow=np.array([0.265 * s * p.b, 1.06, 0.03]) * h + [0, y, 0])
    from tkit import lathe
    loaf = lathe([(0.0, -0.030), (0.064, -0.030), (0.086, -0.012), (0.088, 0.006), (0.070, 0.034), (0.036, 0.050), (0, 0.054)], 11)
    put(p, 'chest', 'stone-clay', loaf, CRUST, 'plain', 0.95, place(0, (1.075) * h, 0.262 * h * p.b ** 0.5 + 0.02 * h, 0, h) @ rot_('x', 38))


def idling(p, look_up=0, purse=True):
    """Standing about in talk: a hand on the hip, the other arm hanging, the weight on one leg."""
    standing(p, 15)
    p.pose.update({'spine': (-1, 0, -4), 'chest': (0, 0, 3), 'head': (2 - look_up, -6, 4), 'thigh.R': (-10, 0, -4), 'shin.R': (13, 0, 0), 'upperarm.R': (3, 0, -9), 'forearm.R': (-14, 0, 0), 'hand.R': (0, 0, 0)})
    p.act.update({'forearm.R': (-34, 0, 0), 'upperarm.R': (-6, 0, -11)})
    on_hip(p, 'L')
    from tkit import lathe
    bag = lathe([(0, -0.110), (0.030, -0.106), (0.043, -0.084), (0.038, -0.056), (0.016, -0.034), (0.012, -0.024), (0.021, -0.008), (0, -0.012)], 9)
    if purse:
        put(p, 'pelvis', 'stone-cloth-brown', join(bag, tube([(0.004, -0.018, 0), (0.0, 0.055, 0)], 0.004, 4)), P_.CLOTH['leather'], 'hide', 0.9, place(*p.at('pelvis', -0.165 * p.b, 0.030, 0.062), 20, p.s))


def tray_on_head(p):
    """A flat basket of loaves on a pad on the head, a hand up to its rim."""
    standing(p, 6)
    h, y = p.s, 0.215
    p.pose.update({'spine': (-1, 0, 0), 'chest': (-1, 0, 0), 'head': (0, 0, 0), 'upperarm.L': (4, 0, 7), 'forearm.L': (-16, 0, 0)})
    from tkit import lathe
    M = place(*p.at('head', 0, y, -0.015), 20, h)
    put(p, 'head', 'stone-wicker', lathe([(0.150, 0.014), (0.198, 0.030), (0.232, 0.090), (0.206, 0.072), (0, 0.055)], 14), WICKER, 'wood', 0.95, M)
    loaf = [(0.0, -0.030), (0.062, -0.028), (0.080, -0.010), (0.078, 0.010), (0.052, 0.034), (0, 0.044)]
    put(p, 'head', 'stone-clay', join(*[move(lathe(loaf, 8), x, 0.092 + q, z) for x, q, z in ((0.09, 0, 0.06), (-0.08, 0, 0.08), (0.01, 0, -0.10), (-0.10, 0, -0.06), (0.11, 0, -0.07))]), CRUST, 'plain', 0.95, M)
    put(p, 'head', 'stone-cloth-red', tube([(0.062 * math.sin(a), 0.0, 0.062 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.020, 4), [tuple(c) for c in ramp_of('madder')], 'plain', 0.9, M)
    rests(p, 'R', p.at('head', -0.215, y + 0.045, 0.045), (0.02, -0.085, 0), [((1, 0, 0), (0.95, 0, -0.2), 0.7), ((0, -1, 0), (0.15, 0.9, 0.2), 0.5)], elbow=p.at('upperarm.R', -0.24, 0.08, 0.06))


def buying(p, ware=True):
    """At a stall, a basket on the arm: a finger, or a coin, held out over the wares."""
    standing(p, 11)
    h, y = p.s, p.lift
    p.pose.update({'spine': (6, 0, 0), 'chest': (4, 0, 0), 'head': (10, -6, 0), 'thigh.R': (-9, 0, -3), 'shin.R': (11, 0, 0)})
    aim = [((0, -1, 0), (0.1, -0.30, 0.95), 0.8), ((1, 0, 0), (0.6, 0.5, 0), 0.3)]
    both_ends(p, 'R', (((-0.14 * h, 1.10 * h + y, 0.46 * h), (0.0, -0.10, 0.0), aim), {}), (((-0.03 * h, 1.16 * h + y, 0.50 * h), (0.0, -0.10, 0.0), aim), {}))
    on_arm(p)


def on_arm(p):
    """A basket in the crook of the left arm."""
    h, y = p.s, p.lift
    rests(p, 'L', (0.17 * h, 1.02 * h + y, 0.27 * h), (-0.02, -0.085, 0), [((0, -1, 0), (-0.65, 0.05, 0.75), 0.7), ((-1, 0, 0), (-0.2, 0.7, -0.4), 0.5)], elbow=(0.30 * h * max(1, p.b), 1.02 * h + y, 0.04 * h))
    basket(p, 'L')


def strolling(p, light=False):
    """Across the square: a basket on the left arm, after hours a lantern in that hand; the right one swings (figures.js, 'walk')."""
    p.pose.update({'spine': (3, 0, 0), 'chest': (1, 0, 0), 'head': (0, 4, 0), 'upperarm.R': (4, 0, -8), 'forearm.R': (-20, 0, 0), 'hand.R': (0, 0, 0)})
    if not light:
        return on_arm(p)
    h, y = p.s, p.lift
    rests(p, 'L', (0.20 * h, 1.12 * h + y, 0.36 * h), GRIP, [((0, 0, 1), (0.1, 0.1, 1), 0.7), ((0, -1, 0), (-0.75, 0.15, 0.5), 0.5)])
    lantern(p, 'L')


def lantern(p, side):
    """Four lit panes in a frame under a peaked lid, hung from a fist by its ring."""
    s = 1 if side == 'L' else -1
    at = p.at('hand.' + side, GRIP[0] * s, GRIP[1], GRIP[2])
    M = place(*at, 20, p.s)
    from tkit import lathe
    low = -0.250
    put(p, 'hand.' + side, 'lit-lamp', block(-0.040, 0.040, low + 0.010, low + 0.118, -0.040, 0.040, bevel=0), [('#ffdf9c', '#ffcf80'), ('#fff3cf', '#ffe9b4')], 'lit', 0.6, M)
    posts_ = [block(sx * 0.043 - 0.006, sx * 0.043 + 0.006, low, low + 0.124, sz * 0.043 - 0.006, sz * 0.043 + 0.006, bevel=0) for sx in (-1, 1) for sz in (-1, 1)]
    lid = turn(lathe([(0.074, low + 0.120), (0.070, low + 0.132), (0.026, low + 0.166), (0.012, low + 0.180), (0, low + 0.182)], 4), 'y', 45)
    ring = tube([(0.026 * math.sin(a), low + 0.205 + 0.028 * math.cos(a), 0) for a in np.linspace(0, 2 * math.pi, 9)], 0.0035, 4)
    line = tube([(0, 0.004, 0), (0, low + 0.230, 0)], 0.0035, 4)
    put(p, 'hand.' + side, 'stone-iron', join(block(-0.052, 0.052, low - 0.010, low + 0.004, -0.052, 0.052, bevel=0), *posts_, lid, ring, line), IRON, 'metal', 0.8, M)


def shouldering(p):
    """Walking with a sack on the right shoulder: that arm up over it, the other swinging (figures.js, 'walk')."""
    p.pose.update({'spine': (7, 0, 5), 'chest': (4, 0, 6), 'head': (-6, 6, -5), 'upperarm.L': (4, 0, 8), 'forearm.L': (-22, 0, 0), 'hand.L': (0, 0, 0)})
    h, b = p.s, p.b
    rests(p, 'R', p.at('chest', -0.185 * b, 0.400, 0.165), (0.02, -0.085, 0), [((0, -1, 0), (0.35, 0.60, -0.55), 0.6), ((1, 0, 0), (0.1, -0.7, -0.6), 0.5)], elbow=p.at('upperarm.R', -0.15, 0.03, 0.22))
    c = p.at('chest', -0.185 * b, 0.310, -0.035)
    bag = sculpt.blend(0.05, sculpt.ell(c, (0.125 * h, 0.105 * h, 0.265 * h), (8, 6, 0)), sculpt.ell(c + np.array([0.005, 0.03, -0.20]) * h, (0.105 * h, 0.095 * h, 0.110 * h)))
    neck = sculpt.path([c + np.array([0.0, 0.01, 0.23]) * h, c + np.array([0.0, 0.035, 0.300]) * h, c + np.array([0.0, 0.045, 0.350]) * h], [0.060 * h, 0.024 * h, 0.052 * h])
    bag = sculpt.blend(0.03, bag, neck).shifted(lambda P: -P_.creases(P, 0.055 * h, 0.012 * h, 5, (1, 1, 0.35)))
    p.hang('chest', 'stone-cloth-cream', sculpt.mould(bag, 0.013, 760, SACK, 'weave', lambda P: np.clip(1.0 + 0.5 * sculpt.noise(P, 0.05, 3), 0, 2)))


def jar_on_head(p):
    """A jar on a pad on her head, one hand up to steady it."""
    standing(p, 6)
    p.pose.update({'spine': (-1, 0, 0), 'chest': (-1, 0, 0), 'head': (0, 0, 0)})
    h = p.s
    y = p.like_crown if hasattr(p, 'like_crown') else 0.215
    M = place(*p.at('head', 0, y, -0.015), 90, h)
    put(p, 'head', 'stone-cloth-red', tube([(0.062 * math.sin(a), 0.0, 0.062 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.020, 4), P_.CLOTH['red'], 'plain', 0.9, M)
    put(p, 'head', 'stone-clay', jar(0.40, 0.140), CLAY, 'plain', 1.05, M @ np.array(place(0, 0.004, 0)))
    rests(p, 'R', p.at('head', -0.105, y + 0.115, 0.045), (0.02, -0.085, 0), [((1, 0, 0), (0.95, 0, -0.2), 0.7), ((0, -1, 0), (0.15, 0.9, 0.2), 0.5)], elbow=p.at('upperarm.R', -0.24, 0.10, 0.06))
    p.pose.update({'upperarm.L': (4, 0, 7), 'forearm.L': (-16, 0, 0)})


def choosing(p):
    """Bent over the tray of cards, a finger going from one to the next; a basket on the other arm."""
    standing(p, 9)
    h = p.s
    p.pose.update({'spine': (5, 0, 0), 'chest': (3, 0, 0), 'head': (24, -4, 0), 'thigh.R': (-8, 0, -3), 'shin.R': (10, 0, 0)})      # no lower: the cloak is the chest's, and swung clear of a back that was made to be covered
    aim = [((0, -1, 0), (0.1, -0.72, 0.68), 0.9), ((1, 0, 0), (0.4, -0.8, 0), 0.3)]
    both_ends(p, 'R', (((-0.20, 1.02, 0.56), (0.004, -0.170, 0.031), aim), {}), (((0.02, 1.03, 0.60), (0.004, -0.170, 0.031), aim), {}))
    rests(p, 'L', (0.17 * h, 1.02 * h, 0.27 * h), (-0.02, -0.085, 0), [((0, -1, 0), (-0.65, 0.05, 0.75), 0.7), ((-1, 0, 0), (-0.2, 0.7, -0.4), 0.5)], elbow=(0.30 * h, 1.02 * h, 0.04 * h))
    basket(p, 'L')


def basket(p, side):
    """Hung in the crook of an arm: a woven tub with a hoop for a handle, a loaf in it."""
    from tkit import lathe
    h = p.s
    arm = p.at('forearm.' + side) * 0.52 + p.at('hand.' + side) * 0.48
    M = place(arm[0], arm[1] - 0.285 * h, arm[2], 30, h)
    tub = lathe([(0, 0), (0.088, 0), (0.104, 0.034), (0.099, 0.042), (0.119, 0.078), (0.114, 0.086), (0.136, 0.126), (0.140, 0.140), (0.126, 0.140), (0.108, 0.100), (0, 0.095)], 12)
    hoop = tube([(0.132 * math.cos(a), 0.135 + 0.175 * math.sin(a), 0) for a in np.linspace(0, math.pi, 9)], 0.0085, 4)
    put(p, 'forearm.' + side, 'stone-wicker', join(tub, hoop), WICKER, 'wood', 0.95, M)
    put(p, 'forearm.' + side, 'stone-clay', lathe([(0.112, 0.112), (0.100, 0.146), (0.058, 0.172), (0, 0.180)], 11), [('#5a3014', '#3a2030'), ('#c08040', '#8a6050')], 'plain', 0.9, M)      # a loaf


def bowling(p, lit=False):
    """A hoop kept going with a stick: the hoop is a bone of its own, which figures.js rolls."""
    h = p.s
    p.pose.update({'spine': (13, 0, 0), 'chest': (6, 0, 0), 'head': (-8, 0, 0), 'upperarm.L': (18, 0, 12), 'forearm.L': (-62, 0, 0)})
    c = np.array([-0.16 * h, 0.40, 0.66 * h])
    aim = [((0, 0, 1), (0.05, -0.45, 0.88), 0.9), ((0, -1, 0), (0.2, -0.6, 0.3), 0.3)]
    both_ends(p, 'R', (((-0.17 * h, 0.98 * h, 0.30 * h), (-GRIP[0], GRIP[1], GRIP[2]), aim), {}), (((-0.17 * h, 0.92 * h, 0.35 * h), (-GRIP[0], GRIP[1], GRIP[2]), aim), {}))
    held(p, 'R', 'stone-timber', tube([(0, 0, -0.06), (0, 0, 0.30)], [0.0085, 0.0065], 6), WOOD, 'wood', 1.0)
    p.rig.bone('hoop', None, tuple(c))
    ring = tube([(0.0, 0.385 * math.cos(a), 0.385 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 31)], 0.0115, 4)
    ramp, finish = ([('#ffd884', '#ffc868'), ('#fff0c0', '#ffe6a8')], 'lit') if lit else (WOOD, 'wood')
    p.rig.add('hoop', 'lit-lamp' if lit else 'stone-timber', P_.shell(ring, ramp, finish, 1.0).xf(place(*c)))


def chasing(p):
    """After it, both arms up."""
    h = p.s
    p.pose.update({'spine': (10, 0, 0), 'chest': (4, 0, 0), 'head': (-10, 0, 0), 'forearm.L': (-28, 0, 0), 'forearm.R': (-40, 0, 0), 'upperarm.L': (-150, 0, 16), 'upperarm.R': (-128, 0, -20)})
    p.act.update({'upperarm.L': (-132, 0, 24), 'upperarm.R': (-150, 0, -14)})
    held(p, 'L', 'stone-cloth-red', block(-0.002, 0.002, -0.10, 0.03, -0.05, 0.24, bevel=0), P_.CLOTH['red'], 'plain', 1.0)


def shelling(p, feet):
    """On a stool by the wall, a bowl of beans in the lap."""
    seated(p, feet, (13, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (12, -5, 0)})
    h = p.s
    aim = [((0, -1, 0), (0.45, -0.55, 0.65), 0.7)]
    both_ends(p, 'R', (((-0.10 * h, 0.80, 0.36), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}), (((-0.03 * h, 0.72, 0.38), (-PINCH[0], PINCH[1], PINCH[2]), aim), {}))
    rests(p, 'L', (0.15 * h, 0.70, 0.34), (-0.03, -0.085, 0), [((0, -1, 0), (-0.5, -0.15, 0.85), 0.6), ((-1, 0, 0), (-0.6, 0.6, -0.1), 0.6)])
    put(p, 'pelvis', 'stone-clay', bowl(), CLAY, 'plain', 1.2, place(0.02, 0.60 - p.lift, 0.36, 0, 1.15))
    top = 0.44 - p.lift
    legs_ = [tube([(sx * 0.10, top - 0.03, sz * 0.10), (sx * 0.15, -p.lift, sz * 0.15)], 0.016, 4) for sx in (-1, 1) for sz in (-1, 1)]
    p.rig.add('pelvis', 'stone-timber', P_.shell(join(cylinder(0.175, 0.035, (0, top - 0.0175, 0), 12, 0), *legs_), WOOD, 'wood', 0.8, 30))


def unseen(g, keep):
    """A skin without the faces that are not kept: keep is one truth to a triangle."""
    corners = np.repeat(keep, 3)
    return sculpt.Skin(g.V, g.L.reshape(-1, 3)[keep], g.N[corners], g.K[corners], g.ramp, g.finish)


def pieces(g):
    """Which of a skin's loose pieces each triangle is of: a number, the lowest corner of it."""
    T, low = g.L.reshape(-1, 3), np.arange(len(g.V))
    while True:
        least = low[T].min(axis=1)
        new = low.copy()
        for k in range(3):
            np.minimum.at(new, T[:, k], least)
        if (new == low).all():
            return low[T[:, 0]]
        low = new


def eyes_out(p):
    """An eyeball's half that is in the head is not kept."""
    mid = np.array(p.J['head']) + np.array([0, 0.095, -0.020]) * p.s
    for i, (bone, material, g) in enumerate(p.rig.parts):
        if bone != 'head' or material != 'stone-eye':
            continue
        C, side = g.V[g.L].reshape(-1, 3, 3).mean(axis=1), g.V[g.L].reshape(-1, 3, 3).mean(axis=1)[:, 0] > 0
        keep = np.ones(len(C), dtype=bool)
        for one in (side, ~side):
            if not one.any():
                continue
            c = C[one].mean(axis=0)
            out = (c - mid) * [1, 0.4, 1] + np.array([0, 0, 0.03]) * p.s
            away = (C[one] - c) @ (out / np.linalg.norm(out))
            keep[one] = away > -0.30 * np.abs(away).max()
        p.rig.parts[i] = (bone, material, unseen(g, keep))


def head_of(p, creature, size):
    """A head of its own on a lent body: one of the south's creatures (districts/south_people.py), which this register's file has not, at half
    the triangles it has there."""
    import people
    from districts import south_people as south
    was, rich, sculpt.LEVEL, people.RICH, south.FACE[0] = sculpt.LEVEL, people.RICH, 0.105, 0.10, 0.105 if creature == 'frog' else 0.15
    try:
        for material, g in getattr(south, creature)():
            for x in g if isinstance(g, list) else [g]:
                if creature == 'owl' and material == 'stone-fur-brown':      # its nape is to the library's wall: a third of the feathers there
                    of = pieces(x)
                    Z = x.V[x.L].reshape(-1, 3, 3)[:, :, 2].mean(axis=1)
                    small = {k for n, k in enumerate(np.unique(of)) if n % 3 and (of == k).sum() < 14 and Z[of == k].mean() < (0.0 if n % 3 == 1 else 0.03)}
                    x = unseen(x, np.array([k not in small for k in of]))
                p.rig.add('head', material, x.xf(south.about_head(p, size)))
    finally:
        sculpt.LEVEL, people.RICH = was, rich
    eyes_out(p)


def face_of(p, size, who):
    """A person's head of its own on a lent body, at half the triangles of a keeper's."""
    import people
    from polish import faces
    was, rich, sculpt.LEVEL, people.RICH = sculpt.LEVEL, people.RICH, 0.16, 0.50
    try:
        M = np.diag([p.s * size, p.s * size, p.s * size, 1.0])
        M[:3, 3] = p.J['head']
        for material, g in heads.human(**who):
            for x in g if isinstance(g, list) else [g]:
                p.rig.add('head', material, x.xf(M))
    finally:
        sculpt.LEVEL, people.RICH = was, rich
    eyes_out(p)
    p.rig.face = {**faces.card(who, p.rig.name), 'head': [round(float(v), 4) for v in (*p.J['head'], p.s * size)]}


def wings_of(p, hands):
    """An owl's arms and feet on a lent body, whose own are left off (less: 'arms', 'feet')."""
    import people
    from polish import cloth
    from districts import south_people as south
    was, rich, sculpt.LEVEL, people.RICH = sculpt.LEVEL, people.RICH, 0.105, 0.30
    try:
        P_.arms(p, south.OWL_SKIN[0], south.OWL_SKIN[1], south.OWL_SKIN[2], hands, 0.9, south.OWL_SKIN[3], bare=False, paw='wing')
        for side in 'LR':
            kn, an = [np.array([abs(v[0]), v[1], v[2]]) for v in (p.j('shin.' + side), p.j('foot.' + side))]
            cloth.bird_foot(p, side, an, kn, south.OWL_SHANK, np.diag([1.0 if side == 'L' else -1.0, 1.0, 1.0, 1.0]))
    finally:
        sculpt.LEVEL, people.RICH = was, rich


def somebody(name, h, bulk, pose, lend, lift=0.0, own=None, calm=1.0, wings=None, stoop=0, frame=(0, 0), face=None, **k):
    """own: (creature, size), a head that is not lent; wings: how the hands of a bird's own arms are held; stoop: how far an old back is bent, degrees; frame: (how much longer the neck
    is than most, how much lower the shoulders hang), at 1.72 m; face: (size, heads.human()'s words) for a head of its own that is a person's; calm: how much of their head they give a visitor who comes by, 1 for all."""
    def make(M):
        p = Person(name, h=h, bulk=bulk, lift=lift, calm=calm)
        for bone, (parent, head) in p.rig.bones.items():              # to the millimetre: thirty skeletons are three kilobytes
            up = frame[0] if bone == 'head' else -frame[1] if bone.split('.')[0] in ('upperarm', 'forearm', 'hand') else 0.0
            p.rig.bones[bone] = (parent, type(head)([round(head[0], 3), round(head[1] + up * p.s, 3), round(head[2], 3)]))
            if up:
                p.J[bone] = (p.J[bone][0], p.J[bone][1] + up * p.s, p.J[bone][2])
        like(p, **{'head': None, **lend})
        pose(p, **k)
        if stoop:                                                    # from the hips up, the head lifted again to see who is there, the knees a little bent; the arms go with it
            for bone, by in (('spine', 0.40), ('chest', 0.60), ('neck', 0.35), ('head', -0.95), ('thigh.L', -0.30), ('thigh.R', -0.30), ('shin.L', 0.55), ('shin.R', 0.55), ('foot.L', -0.25), ('foot.R', -0.25), ('upperarm.L', -0.45), ('upperarm.R', -0.45)):
                a = p.pose.get(bone, (0, 0, 0))
                p.pose[bone] = (a[0] + by * stoop, a[1], a[2])
        if not p.rig.parts:
            raise SystemExit(name + ' has nothing of its own in its hands')
        if lend.get('holds'):
            p.rig.parts.clear()
        if own:
            head_of(p, *own)
            if wings:
                wings_of(p, wings)
        if face:
            face_of(p, *face)
        elif not p.rig.parts:                                        # one small face inside the breast: a figure's node cannot be written without any
            p.hang('chest', 'stone-cloth-brown', sculpt.Skin(np.array([(0, 0, 0), (0.004, 0, 0), (0, 0.004, 0)]) + p.at('chest'), np.array([(0, 1, 2)]), np.array([(0, 0, 1.0)] * 3), np.zeros(3), P_.CLOTH['leather'], 'hide'))
        return p
    return make


def water_woman(M):
    """The one new body the piazza fetches: a woman in a long dress with a cloth over her hair, at a district's share of triangles. The clothes-seller has it too."""
    import people
    from polish import cloth
    p = Person('water-d', h=1.62, bulk=0.90, lift=0.16)
    jar_on_shoulder(p)
    like(p, None, None, limbs='caster-boy')
    p.paw = False
    was, rich, human, arms, legs = sculpt.LEVEL, people.RICH, heads.human, P_.arms, P_.legs
    P_.arms = P_.legs = lambda *a, **k: None
    sculpt.LEVEL, people.RICH = 0.122, 0.37

    def finer(*a, **k):
        low, sculpt.LEVEL = sculpt.LEVEL, 0.27
        try:
            return human(*a, **k)
        finally:
            sculpt.LEVEL = low
    heads.human = finer
    try:
        person(p, ('human', dict(skin='c', hair='black', cut='none', years=31, iris='brown', nose=0.84, jaw=0.86, brow=0.66, wide=0.97, smile=0.7)), {'L': 'cup', 'R': 'relax'}, 'long', 'cream', girth=0.86, sash='red', sleeves=0.90, shoe='boot')
        size = np.diag([p.s, p.s, p.s, 1.0])
        size[:3, 3] = p.J['head']
        back = p.J['head'][2] - 0.022 * p.s                          # the back of the head and its hair are under the cloth, whoever they are lent to
        for i, (bone, material, g) in enumerate(p.rig.parts):
            if bone == 'head' and material in ('stone-skin', 'stone-hair'):
                seen = (g.V[g.L].reshape(-1, 3, 3)[:, :, 2] > back).any(axis=1)
                p.rig.parts[i] = (bone, material, unseen(g, seen))
        eyes_out(p)
        cloth.veil(p, 'sage', size)
    finally:
        sculpt.LEVEL, people.RICH, heads.human, P_.arms, P_.legs = was, rich, human, arms, legs
    return p


# {figure: (x, z, the spot it faces, how it is made)}. plan.js has the same in CAST. What walks is put where it is in something solid already: plan.js has its way.
FEET = {'player-d0': ((9, -20), (-9, 28)), 'player-d1': ((10, 28), (-9, -20)), 'changer': ((8, 4), (-8, -12)), 'player-n1': ((3, 14), (-10, -14)), 'player-n0': ((12, -6), (-12, 8))}      # how the bodies that sit were made to
SITS = SEAT - 0.845
ON_IT = SEAT + 0.028          # the day's two sit on the stone, which is 0.52 high, and near its edge; lower they were cut by it, higher one sees under them
COMPANY = {
    'day': {
        'water-d': (4.34, 55.85, (2.0, 53.6), water_woman),
        'player-a-d': (-23.6, 46.23, (-23.6, 47.4), grey_player),
        'dabble-d': (3.66, 54.15, (0.0, 54.15), somebody('dabble-d', 1.20, 1.0, dabbling, dict(body='caster-boy', head='caster-boy', skin='b', hair='black', dye={'red': 'dun', 'ochre': 'linen', 'cream': 'flax'}, size=1.12, build=(1.0, 1.08, 0.020, 1.0, 0.80), bent=True, hem=(0.54, 0.40)), 0.34, calm=0.35)),
        'talk-a-d': (3.4, 46.6, (4.5, 45.4), somebody('talk-a-d', 1.80, 0.95, saying, dict(body='client-d', head='player-d1', limbs='caster', less=('feet',), skin='a', hair='white', dye={'blue': 'rust', 'cream': 'linen'}, hem=(0.16, 0.50, 0.9, 0.20), build=(0.90, 0.90, 0.0, 0.88), mien=(0.95, 1.04, 1.0, -0.04)), body='client-d', up=0.05, turn_=4, frame=(0.018, 0.012))),
        'talk-b-d': (4.5, 45.4, (3.4, 46.6), somebody('talk-b-d', 1.72, 1.12, leaning, dict(body='caster', head='client-d', skin='b', hair='brown', dye={'cream': 'flax', 'brown': 'dun'}, less=('#6a6a70', '#8a5f38'), build=(1.10, 1.14, 0.050, 1.05), mien=(1.05, 0.97, 1.02, 0.06)))),
        'chat-a-d': (-9.6, 40.6, (-8.2, 41.3), somebody('chat-a-d', 1.68, 1.06, saying, dict(body='watcher-d', head='caster', skin='c', hair='brown', dye={'toga': 'wool', 'cream': 'linen'}, low=(1.05, 1.01, 1.10, 0.080), hem=(0.16, 0.36, 0.3, 0.16), build=(1.14, 1.16, 0.060, 1.08), mien=(1.04, 0.98, 1.0, 0.05)), body='watcher-d', turn_=-4, has='purse', frame=(-0.010, 0.0))),
        'chat-b-d': (-8.2, 41.3, (-9.6, 40.6), somebody('chat-b-d', 1.65, 0.90, buying, dict(body='water-d', head='water-d', skin='a', limbs='caster-boy', dye={'cream': 'madder', 'red': 'flax', 'sage': 'madder'}, less=('#b8683c',), build=(0.92, 0.92, 0.0, 0.90), mien=(0.95, 1.03, 1.0, -0.05)), frame=(0.016, 0.010))),
        'seller-a-d': (-13.90, 44.30, (-15.88, 46.64), somebody('seller-a-d', 1.66, 1.16, calling, dict(body='caster', head='watcher-d', skin='c', hair='black', dye={'cream': 'ochre', 'leather': 'flax'}, less=('#6a6a70', '#8a5f38'), build=(1.08, 1.16, 0.080, 1.10), mien=(1.05, 0.96, 1.02, 0.05)), frame=(-0.015, 0.0))),
        'seller-b-d': (-16.41, 64.9, (-15.38, 62.08), somebody('seller-b-d', 1.77, 0.94, folded, dict(body='caster-boy', head='player-d1', skin='e', dye={'red': 'olive', 'cream': 'flax'}, size=0.92, build=(0.90, 0.88, 0.0, 0.88), mien=(0.94, 1.04, 1.0, -0.04)), frame=(0.014, 0.012))),
        'seller-c-d': (13.08, 66.95, (12.05, 64.13), somebody('seller-c-d', 1.52, 0.94, showing, dict(body='water-d', head='water-d', skin='d', limbs='caster-boy', dye={'cream': 'dun', 'sage': 'dun', 'red': 'olive'}, less=('#b8683c',), build=(1.02, 1.06, 0.030, 0.92), mien=(0.97, 1.0, 1.0, -0.04), hair='grey', years=0.95), frame=(-0.006, 0.014), stoop=14)),
        'buyer-a-d': (-15.88, 46.64, (-13.90, 44.30), somebody('buyer-a-d', 1.58, 1.12, buying, dict(holds='chat-b-d', body='water-d', head='water-d', skin='b', limbs='caster-boy', dye={'cream': 'olive', 'red': 'ochre', 'sage': 'olive'}, less=('#b8683c',), build=(1.14, 1.20, 0.080, 1.10), mien=(1.06, 0.97, 1.03, 0.09)), calm=0.3, frame=(-0.014, 0.0))),
        'buyer-b-d': (-12.75, 65.45, (-14.5, 65.55), somebody('buyer-b-d', 1.64, 1.02, buying, dict(holds='chat-b-d', body='caster-boy', head='changer', skin='d', hair='grey', dye={'red': 'wool', 'cream': 'linen'}, size=0.92, build=(1.06, 1.12, 0.070, 0.90), mien=(1.05, 0.97, 1.0, 0.06)), calm=0.3, frame=(-0.008, 0.014), stoop=12)),
        'buyer-c-d': (15.08, 64.36, (14.6, 66.1), somebody('buyer-c-d', 1.81, 1.08, saying, dict(holds='chat-a-d', body='watcher-d', head='client-d', skin='a', dye={'toga': 'olive', 'cream': 'flax'}, build=(1.06, 1.0, 0.0, 1.06), mien=(1.0, 1.02, 1.0, 0.03)), body='watcher-d', turn_=5, has='purse', calm=0.3, frame=(0.008, -0.008))),
        'knot-a-d': (-3.62, 44.55, (-4.65, 44.4), somebody('knot-a-d', 1.68, 0.96, saying, dict(holds='talk-a-d', body='watcher-d', head='changer', skin='c', dye={'toga': 'linen', 'cream': 'dun'}, build=(0.94, 0.94, 0.0, 0.84)), body='watcher-d', turn_=6, stoop=9, frame=(-0.004, 0.008))),
        'knot-b-d': (-4.45, 43.38, (-4.65, 44.4), somebody('knot-b-d', 1.72, 1.12, idling, dict(body='caster-boy', head='player-d0', skin='e', dye={'red': 'rust', 'ochre': 'flax', 'cream': 'wool'}, size=0.96, build=(1.13, 1.20, 0.085, 1.12), mien=(1.05, 0.97, 1.02, 0.07)), frame=(-0.010, 0.0))),
        'knot-c-d': (-5.65, 44.25, (-4.65, 44.4), somebody('knot-c-d', 1.69, 0.90, clasped, dict(body='water-d', head='water-d', skin='a', limbs='caster-boy', dye={'cream': 'flax', 'red': 'madder', 'sage': 'dun'}, less=('#b8683c',), build=(0.88, 0.90, 0.0, 0.86), mien=(0.95, 1.03, 1.0, -0.04)), frame=(0.020, 0.012))),
        'knot-d-d': (-4.8, 45.42, (-4.6, 44.4), somebody('knot-d-d', 1.10, 1.0, idling, dict(holds='knot-b-d', body='caster-boy', head='caster-boy', skin='d', hair='sandy', dye={'red': 'wool', 'ochre': 'dun', 'cream': 'linen'}, size=1.24, build=(0.94, 1.06, 0.022, 0.92, 0.74)), look_up=14)),
        'mouth-a-d': (-4.4, 72.6, (-5.6, 71.7), somebody('mouth-a-d', 1.84, 1.0, saying, dict(holds='chat-a-d', body='client-d', head='watcher-d', skin='b', hair='black', dye={'blue': 'madder', 'cream': 'flax'}, low=(1.07, 1.02, 1.10, 0.085), hem=(0.16, 0.30, 0.5, 0.15), build=(0.95, 0.92, 0.0, 0.95), mien=(0.97, 1.03, 1.0, 0.0)), body='client-d', turn_=-5, has='purse', frame=(0.012, 0.004))),
        'mouth-b-d': (-5.6, 71.7, (-4.4, 72.6), somebody('mouth-b-d', 1.64, 1.10, leaning, dict(holds='talk-b-d', body='caster', head='player-d1', skin='d', hair='brown', dye={'cream': 'dun', 'brown': 'linen'}, less=('#6a6a70', '#8a5f38'), build=(1.16, 1.22, 0.090, 1.12), mien=(1.06, 0.97, 1.02, 0.07)), frame=(-0.014, 0.0))),
        'customer-d': (22.7, 70.6, (22.8, 69.3), somebody('customer-d', 1.54, 1.02, buying, dict(holds='chat-b-d', body='water-d', head='water-d', skin='e', limbs='caster-boy', dye={'cream': 'linen', 'red': 'olive', 'sage': 'linen'}, less=('#b8683c',), build=(1.14, 1.14, 0.040, 1.12), mien=(1.04, 0.98, 1.0, 0.05), years=0.45), calm=0.3, frame=(-0.010, 0.004))),
        'shopper-d': (-23.1, 65.6, (-26.0, 65.9), somebody('shopper-d', 1.83, 0.88, idling, dict(holds='knot-b-d', body='caster-boy', head='client-d', skin='c', dye={'red': 'linen', 'ochre': 'rust', 'cream': 'dun'}, size=0.91, build=(0.90, 0.86, 0.0, 0.86, 0.84), mien=(0.94, 1.04, 1.0, -0.05)), frame=(0.012, 0.014), calm=0.4)),
        'comer-d': (3.3, 84.4, (3.3, 85.4), somebody('comer-d', 1.64, 1.06, tray_on_head, dict(body='caster', head='changer', skin='b', hair='grey', dye={'cream': 'linen', 'brown': 'rust'}, less=('#6a6a70', '#8a5f38'), build=(0.98, 1.0, 0.0, 1.0), mien=(1.02, 0.98, 1.0, 0.03)), frame=(-0.006, 0.0))),
        'teller-d': (-7.4, 54.42, (0.0, 54.42), somebody('teller-d', 1.72, 1.0, telling, dict(body='player-d0', head='client-d', skin='c', hair=PEPPER, years=0.6, dye={'red': 'woad'}, build=(1.10, 1.12, 0.050, 1.08), mien=(1.03, 0.98, 1.0, 0.05)), ON_IT - 0.845, feet=((9, -20), (-6, 6)), ramp=PAPYRUS, clear=0.06)),
        'hearer-d': (-7.4, 55.03, (0.0, 55.03), somebody('hearer-d', 1.68, 1.0, hearing, dict(body='changer', head='player-d0', skin='a', hair='sandy', years=0.0, beard=0.10, dye={'green': 'ochre', 'red': 'leather'}, build=(0.90, 0.88, -0.02, 0.88), mien=(0.95, 1.03, 1.0, -0.03)), ON_IT - 0.845 * 1.68 / 1.72, feet=FEET['changer'], tall=0.84)),
        'reader-d': (-6.2, 33.0, (-4.8, 40.0), somebody('reader-d', 1.70, 0.95, reading_open, dict(body='client-d', head='watcher-d', limbs='caster', less=('arms', 'feet'), skin=DARK, clean=True, hair=PEPPER, years=0.7, dye={'blue': 'linen', 'cream': 'russet'}, hem=(0.16, 0.50, 0.9, 0.22), build=(0.90, 0.92, 0.0, 0.85), mien=(0.96, 1.02, 1.0, -0.03)), 0.0, body='client-d', frame=(0.004, 0.016), stoop=9)),
        'porter-d': (-14.6, 65.4, (-14.6, 66.4), somebody('porter-d', 1.72, 1.14, shouldering, dict(body='caster', head='player-d0', skin='b', dye={'cream': 'wool'}, less=('#6a6a70', '#8a5f38'), build=(1.06, 1.04, 0.0, 1.14), mien=(1.03, 0.98, 1.02, 0.05)), frame=(-0.014, -0.008))),
        'stroller-d': (7.5, 55.0, (7.5, 56.0), somebody('stroller-d', 1.70, 0.92, strolling, dict(holds='chat-b-d', body='water-d', head='water-d', skin='b', limbs='caster-boy', dye={'cream': 'woad', 'red': 'ochre', 'sage': 'woad'}, less=('#b8683c',), build=(0.95, 0.95, 0.0, 0.92), mien=(0.98, 1.02, 1.0, -0.02)), frame=(0.014, 0.006))),
        'speaker-d': (-16.7, 77.2, (-19.5, 73.6), somebody('speaker-d', 1.78, 1.06, orating, dict(body='watcher-d', head='watcher-d', skin='a', hair='white', years=0.8, dye={'toga': 'chalk', 'cream': 'chalk'}, build=(1.10, 1.10, 0.050, 1.05), mien=(0.97, 1.05, 1.0, -0.02)), body='watcher-d', orb=False, frame=(-0.004, 0.0))),
        'listen-a-d': (-20.2, 72.8, (-16.7, 77.2), somebody('listen-a-d', 1.65, 1.0, saying, dict(body='client-d', head='caster', skin='d', hair='brown', dye={'blue': 'woad', 'cream': 'flax'}, build=(1.05, 1.08, 0.040, 1.0), mien=(1.02, 0.97, 1.0, 0.03)), body='client-d', turn_=-6, has='tablets', frame=(-0.008, 0.006))),
        'listen-b-d': (-18.2, 73.0, (-16.7, 77.2), somebody('listen-b-d', 1.79, 1.02, leaning, dict(holds='talk-b-d', body='caster', head='watcher-d', skin='c', hair='black', dye={'cream': 'rust', 'brown': 'flax'}, less=('#6a6a70', '#8a5f38'), build=(0.92, 0.92, 0.0, 0.95), mien=(0.96, 1.04, 1.0, -0.03)), frame=(0.010, 0.004))),
        'listen-c-d': (-16.4, 73.7, (-16.7, 77.2), somebody('listen-c-d', 1.22, 0.96, clasped, dict(holds='knot-c-d', body='caster-boy', head='caster-boy', skin='e', dye={'red': 'linen', 'ochre': 'rust', 'cream': 'flax'}, size=1.16, build=(0.90, 0.95, 0.0, 0.86, 0.74)), up=16, frame=(0.004, 0.0))),
    },
    'night': {
        'water-n': (4.34, 55.85, (2.0, 53.6), somebody('water-n', 1.50, 1.0, jar_on_shoulder, dict(body='watcher-n', head='player-n1', dye={'blue': 'ochre', 'cream': 'plum'}, size=0.80), 0.16)),
        'dabble-n': (3.66, 54.15, (0.0, 54.15), somebody('dabble-n', 1.20, 1.0, dabbling, dict(body='bellows-mouse', head='bellows-mouse', dye={'ochre': 'olive', 'red': 'ochre'}, less=('#8a5f38',), bent=True), 0.34, calm=0.35)),
        'talk-a-n': (3.4, 46.6, (4.5, 45.4), somebody('talk-a-n', 1.66, 1.0, saying, dict(less=('tail',), body='client-n', head='client-n', dye={'teal': 'teal', 'brown': 'ochre'}), body='client-n', up=0.05, turn_=4)),
        'talk-b-n': (4.5, 45.4, (3.4, 46.6), somebody('talk-b-n', 1.82, 1.25, leaning, dict(body='bellows-mouse', head='player-n0', dye={'ochre': 'red', 'red': 'ochre'}, less=('#8a5f38',)))),
        'chat-a-n': (-9.6, 40.6, (-8.2, 41.3), somebody('chat-a-n', 1.52, 1.0, saying, dict(less=('tail',), body='client-n', head='raccoon-banker', dye={'teal': 'olive', 'brown': 'rust'}), body='client-n', turn_=-4, has='purse')),
        'chat-b-n': (-8.2, 41.3, (-9.6, 40.6), somebody('chat-b-n', 1.54, 1.0, buying, dict(body='watcher-n', head='player-n1', dye={'blue': 'plum', 'cream': 'woad'}, size=0.80))),
        'seller-a-n': (-13.90, 44.30, (-15.88, 46.64), somebody('seller-a-n', 1.62, 1.12, calling, dict(body='badger-smith', head='client-n', dye={'red': 'linen'}, less=('#6a6a70', '#8a5f38')))),
        'seller-b-n': (-16.41, 64.9, (-15.38, 62.08), somebody('seller-b-n', 1.64, 1.15, folded, dict(body='bellows-mouse', head='badger-smith', dye={'ochre': 'olive', 'red': 'flax'}, less=('#8a5f38', 'tail')))),
        'seller-c-n': (13.08, 66.95, (12.05, 64.13), somebody('seller-c-n', 1.46, 1.0, showing, dict(body='watcher-n', head='raccoon-banker', dye={'blue': 'plum', 'cream': 'linen'}, size=0.80))),
        'buyer-a-n': (-15.88, 46.64, (-13.90, 44.30), somebody('buyer-a-n', 1.22, 1.0, buying, dict(holds='chat-b-n', body='watcher-n', head='bellows-mouse', dye={'blue': 'madder', 'cream': 'flax'}), calm=0.3)),
        'buyer-b-n': (-12.75, 65.45, (-14.5, 65.55), somebody('buyer-b-n', 1.36, 1.0, saying, dict(holds='chat-a-n', body='client-n', head='watcher-n', dye={'teal': 'woad', 'brown': 'ochre'}, size=0.86), body='client-n', turn_=4, has='purse', calm=0.3)),
        'buyer-c-n': (15.08, 64.36, (14.6, 66.1), somebody('buyer-c-n', 1.72, 1.25, buying, dict(holds='chat-b-n', body='bellows-mouse', head='player-n0', dye={'ochre': 'olive', 'red': 'rust'}, less=('#8a5f38', 'tail')), calm=0.3)),
        'knot-a-n': (-3.62, 44.55, (-4.65, 44.4), somebody('knot-a-n', 1.60, 1.0, saying, dict(less=('tail',), body='client-n', head='player-n1', dye={'teal': 'madder', 'brown': 'flax'}, size=0.88), body='client-n', turn_=6, has='lantern')),
        'knot-b-n': (-4.45, 43.38, (-4.65, 44.4), somebody('knot-b-n', 1.70, 1.20, idling, dict(body='bellows-mouse', head='badger-smith', dye={'ochre': 'ochre', 'red': 'plum'}, less=('#8a5f38', 'tail')))),
        'knot-c-n': (-5.65, 44.25, (-4.65, 44.4), somebody('knot-c-n', 1.28, 1.0, clasped, dict(body='watcher-n', head='watcher-n', dye={'blue': 'olive', 'cream': 'ochre'}))),
        'knot-d-n': (-4.8, 45.42, (-4.6, 44.4), somebody('knot-d-n', 0.88, 1.0, idling, dict(holds='knot-b-n', body='bellows-mouse', head='bellows-mouse', dye={'ochre': 'plum', 'red': 'flax'}, less=('#8a5f38',)), look_up=14)),
        'mouth-a-n': (-4.4, 72.6, (-5.6, 71.7), somebody('mouth-a-n', 1.38, 1.0, saying, dict(holds='knot-a-n', body='client-n', head='bellows-mouse', dye={'teal': 'ochre', 'brown': 'plum'}, size=0.86), body='client-n', turn_=-5, has='lantern')),
        'mouth-b-n': (-5.6, 71.7, (-4.4, 72.6), somebody('mouth-b-n', 1.66, 1.05, leaning, dict(holds='talk-b-n', body='bellows-mouse', head='player-n1', dye={'ochre': 'linen', 'red': 'madder'}, less=('#8a5f38',)))),
        'customer-n': (22.7, 70.6, (22.8, 69.3), somebody('customer-n', 1.44, 1.0, buying, dict(holds='chat-b-n', body='watcher-n', head='raccoon-banker', dye={'blue': 'rust', 'cream': 'linen'}, size=0.80), calm=0.3)),
        'shopper-n': (-23.1, 65.6, (-26.0, 65.9), somebody('shopper-n', 1.74, 1.25, idling, dict(holds='knot-b-n', body='bellows-mouse', head='player-n0', dye={'ochre': 'flax', 'red': 'woad'}, less=('#8a5f38', 'tail')), calm=0.4)),
        'comer-n': (3.3, 84.4, (3.3, 85.4), somebody('comer-n', 1.56, 1.12, tray_on_head, dict(body='badger-smith', head='raccoon-banker', dye={'red': 'linen'}, less=('#6a6a70', '#8a5f38')))),
        'teller-n': (-7.4, 54.42, (0.0, 54.42), somebody('teller-n', 1.48, 1.0, telling, dict(body='player-n1', head='bellows-mouse', dye={'violet': 'olive', 'red': 'ochre'}, size=0.88), SEAT - 0.845 * 1.48 / 1.72, feet=FEET['player-n1'])),
        'hearer-n': (-7.4, 55.03, (0.0, 55.03), somebody('hearer-n', 1.60, 1.30, hearing, dict(body='player-n0', head='badger-smith', dye={'red': 'woad'}), SEAT - 0.845 * 1.60 / 1.72, feet=FEET['player-n0'])),
        'reader-n': (-6.2, 33.0, (-4.8, 40.0), somebody('reader-n', 1.62, 1.0, reading, dict(body='client-n', head='watcher-n', dye={'teal': 'linen', 'brown': 'plum'}, size=0.86), 0.0, body='client-n')),
        'porter-n': (-14.6, 65.4, (-14.6, 66.4), somebody('porter-n', 1.60, 1.25, shouldering, dict(body='badger-smith', head='player-n0', dye={'red': 'rust'}, less=('#6a6a70', '#8a5f38', 'tail')))),
        'stroller-n': (7.5, 55.0, (7.5, 56.0), somebody('stroller-n', 1.52, 1.10, strolling, dict(holds='knot-a-n', body='watcher-n', head='badger-smith', dye={'blue': 'woad', 'cream': 'madder'}, less=('tail',), size=0.80), light=True)),
        'speaker-n': (-16.7, 77.2, (-19.5, 73.6), somebody('speaker-n', 1.62, 1.0, orating, dict(less=('arms', 'feet'), body='client-n', dye={'teal': 'woad', 'brown': 'dun'}), own=('owl', 1.28), wings={'L': 'flat', 'R': 'cup'}, body='client-n', orb=True)),
        'listen-a-n': (-20.2, 72.8, (-16.7, 77.2), somebody('listen-a-n', 1.40, 1.12, clasped, dict(holds='knot-c-n', body='watcher-n', dye={'blue': 'madder', 'cream': 'ochre'}), own=('frog', 1.42), up=10)),
        'listen-b-n': (-18.2, 73.0, (-16.7, 77.2), somebody('listen-b-n', 1.68, 1.0, leaning, dict(holds='talk-b-n', body='bellows-mouse', head='client-n', dye={'ochre': 'teal', 'red': 'plum'}, less=('#8a5f38',)))),
        'listen-c-n': (-16.4, 73.7, (-16.7, 77.2), somebody('listen-c-n', 0.96, 1.0, clasped, dict(holds='knot-c-n', body='bellows-mouse', head='bellows-mouse', dye={'ochre': 'woad', 'red': 'linen'}, less=('#8a5f38',)), up=16)),
    },
}


def company(layer, only, out, them=None):
    """Those of COMPANY there are, as cast() gives everybody. them: a district's own."""
    for name, (x, z, (fx, fz), make) in (them or COMPANY)[layer].items():
        if only and name not in only:
            continue
        M = place(x, 0.0, z, math.degrees(math.atan2(fx - x, fz - z)))
        p = make(M)
        out[name] = (p.rig, M, p.pose, p.lift, {'act': p.act, **({'like': p.like} if hasattr(p, 'like') else {}), **({'calm': p.calm} if p.calm < 1 else {})})


FLOCK = {'day': {'pigeon': (7.5, 55.0)}, 'night': {}}                # by the bench: what is one of the cast is solid (ground.js), and the bench is so already. Where they walk is plan.js's


DAY = {
    'player-d1': (('tavern-table', 'seat1'), old_player), 'player-d0': (('tavern-table', 'seat0'), young_player), 'watcher-d': (('tavern-table', 'seat2'), watcher),
    'caster': (('forge', 'smith'), smith), 'caster-boy': (('forge', 'bellows'), boy), 'changer': (('mensa', 'banker'), changer), 'client-d': (('mensa', 'client'), client),
}
NIGHT = {
    'player-n1': (('tavern-table', 'seat1'), cat), 'player-n0': (('tavern-table', 'seat0'), boar), 'watcher-n': (('tavern-table', 'seat2'), mouse),
    'badger-smith': (('forge', 'smith'), badger), 'bellows-mouse': (('forge', 'bellows'), bellows_mouse), 'raccoon-banker': (('mensa', 'banker'), raccoon), 'client-n': (('mensa', 'client'), fox),
}
TOWN = {'day': DAY, 'night': NIGHT}


# Where the companion waits by the steps, which way it looks (degrees), and by Office hours its two friends with it.
PETS = {
    'day': {'dachshund-1': (-0.95, 34.5, 160), 'dachshund-2': (-1.273, 34.414, 70), 'dachshund-3': (-0.827, 34.587, 325)},        # by day the three lie together: Moose with the chin on Ruby's back, Poppy asleep along her other flank
    'night': {'wyrmling-wait': (-0.95, 34.5, 160)},
}


def laid_out(kept):
    """Where they work is known once the town has been laid out, which takes minutes: kept, a file, holds that for a second look at a figure."""
    if 'forge' in layout._cache:
        return
    if kept and os.path.exists(kept):
        with open(kept, 'rb') as f:
            for key, (anchors, M) in pickle.load(f).items():
                layout._cache[key] = types.SimpleNamespace(anchors=anchors)
                layout._placed[id(layout._cache[key])] = M
        return
    layout.town()
    if kept:
        with open(kept, 'wb') as f:
            pickle.dump({key: (dict(layout._cache[key].anchors), np.array(layout.M_of(key))) for key in ('forge', 'mensa', 'tavern-table')}, f)


def bared(out, only=None):
    """Everybody without what nobody sees of them (polish/unseen.py). Not for a few made alone: what is hidden depends on who borrows from whom."""
    if not only:
        from polish import unseen as nobody
        nobody.bared(out)


def cast(layer, only=None):
    """{figure id: (rig, 4x4, the pose it holds, how high it is over the ground, what else figures.js is told)}"""
    laid_out(os.environ.get('TOWN_LAID'))
    out = {}
    for name, (x, z, yaw) in PETS[layer].items():
        if only and name not in only:
            continue
        rig, poses = companions.dachshund(name) if layer == 'day' else (companions.wyrmling(name), None)
        out[name] = (rig, place(x, 0.0, z, yaw), poses['stand'] if poses else dict(C.D_STAND), 0.0, {'poses': poses} if poses else {})
    for name, ((key, anchor), make) in TOWN[layer].items():
        if only and name not in only:
            continue
        M = stand(key, anchor)
        p = make(M)
        out[name] = (p.rig, M, p.pose, p.lift, {'act': p.act, **({'calm': p.calm} if p.calm < 1 else {})})
    company(layer, only, out)
    for name, (x, z) in FLOCK[layer].items():
        if not only or name in only:
            out[name] = (pigeon(), place(x, 0.0, z), {}, 0.0, {})
    bared(out, only)
    for name, (rig, *_) in out.items():
        print('FIGURE %s: %d triangles' % (name, rig.tris()), flush=True)
    return out
