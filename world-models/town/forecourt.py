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
import layout
import people as P_
from people import GRIP, IRON, PINCH, TIP, WOOD, Person, held, person
from tkit import RAD, block, cylinder, geo, join, move, place, prism, tube, turn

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

def old_player(M):
    p = Person('player-d1', lift=layout.where('tavern-table', 'seat1')[1] - 0.845)
    seated(p, ((7, 10), (-9, -16)), (17, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (4, 0, 0)})
    rests(p, 'L', spot(M, 'tavern-table', (0.5, 0.835, 0.2)), (-0.062, -0.088, 0.006), [((-1, 0, 0), (-0.95, 0, -0.3), 0.9), ((0, -1, 0), (-0.30, -0.15, 0.93), 0.7)], elbow=(0.34, 0.86, 0.28))      # round his cup
    aim = [((0, -1, 0), (0.05, -0.80, 0.60), 0.7), ((1, 0, 0), (0.3, -0.5, -0.4), 0.3)]
    both_ends(p, 'R', (((-0.06, 0.93, 0.80), (0.066, -0.122, 0.036), aim), {}), (((0.03, 0.80, 0.84), (0.066, -0.122, 0.036), aim), {}))
    person(p, ('human', dict(skin='c', hair='grey', cut='fringe', beard='full', years=66, iris='grey', nose=1.25, look=(0, -8))), {'L': 'cup', 'R': 'pinch'}, 'lap', 'ochre', girth=0.94, belly=0.35)
    c = geo(counter()).xf(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]]))
    held(p, 'R', 'stone-fur-white', c, CREAM, at=(-0.064, -0.124, 0.036), tint=1.0)
    return p


def young_player(M):
    p = Person('player-d0', calm=0.3, lift=layout.where('tavern-table', 'seat0')[1] - 0.845)
    seated(p, ((9, -20), (-6, 6)), (21, 0, 0))
    p.pose.update({'chest': (13, 4, 0), 'head': (-12, 6, 3)})
    rests(p, 'L', chin(p) + np.array([0.012, -0.020, 0.006]), (-0.012, -0.092, 0.0), [((0, 0, 1), (-0.8, 0.2, 0.2), 0.5), ((0, -1, 0), (-0.45, 0.85, -0.1), 0.4)], elbow=(0.24, 0.80, 0.44))
    aim = [((1, 0, 0), (0, -1, 0.0), 0.9), ((0, -1, 0), (0.35, -0.1, 0.9), 0.7)]
    both_ends(p, 'R', (((-0.20, 0.790, 0.58), (0.012, -0.09, 0), aim), dict(elbow=(-0.36, 0.86, 0.30))), (((-0.10, 0.800, 0.68), (0.012, -0.09, 0), aim), {}))
    person(p, ('human', dict(skin='a', hair='black', cut='curls', beard='stubble', years=27, nose=1.0, look=(0, -8))), {'L': 'fist', 'R': 'flat'}, 'lap', 'red', girth=1.05)
    return p


def watcher(M):
    p = Person('watcher-d')
    p.pose.update({'spine': (3, 0, 0), 'chest': (2, 0, 0), 'head': (13, 0, 0), 'thigh.R': (-7, 0, -2), 'shin.R': (10, 0, 0), 'foot.R': (-3, -12, 0), 'foot.L': (0, 10, 0)})
    rests(p, 'L', (0.17, 1.075, 0.245), (-0.02, -0.085, 0), [((0, -1, 0), (-0.55, 0.05, 0.80), 0.6), ((-1, 0, 0), (-0.6, 0.5, -0.5), 0.5)], elbow=(0.27, 1.10, 0.0))
    aim = [((0, -1, 0), (0.25, 0.25, 0.9), 0.6), ((1, 0, 0), (0.35, 0.9, 0.1), 0.6)]
    both_ends(p, 'R', (((-0.23, 1.10, 0.36), (0.01, -0.10, 0), aim), {}), (((-0.22, 1.21, 0.42), (0.01, -0.10, 0), aim), {}))
    person(p, ('human', dict(skin='a', hair='brown', cut='crop', years=47, iris='grey', nose=1.2, brow=1.05, look=(0, -10))), {'L': 'fist', 'R': 'cup'}, 'long', 'cream', toga='toga', shoe='boot', stripes=True)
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


def pump(p, M, first, second, lean, tilt):
    """The right hand on the bellows' pole, the other on the hip; the back gives with the pull."""
    p.pose.update({'spine': (4, 12, tilt), 'chest': (2, 8, tilt * 0.6), 'head': (0, -8, -tilt), 'thigh.R': (-14, 0, -4), 'shin.R': (16, 0, 0), 'thigh.L': (10, 0, 4), 'shin.L': (4, 0, 0), 'foot.L': (-14, 10, 0)})
    p.act.update({'spine': (lean, 14, tilt * 0.8), 'chest': (5, 8, tilt * 0.6)})
    x = [-60, 0, -80, -40, 0, 0, 0, 0]
    over = p.at('upperarm.R', -0.13, 0.225, 0.02) + np.array([0, p.lift, 0])       # the bellows' own end is under the pole: the arm goes over it
    for t, ends in ((first, p.pose), (second, p.act)):
        at, way = pole(M, t)
        a, x = p.reach('R', at, (-GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), way, 0.4), ((1, 0, 0), (0, -1, 0), 0.4)], elbow=over, start=x, pose={**p.pose, **{b: p.act[b] for b in ('spine', 'chest') if ends is p.act}})
        ends.update(a)
    rests(p, 'L', p.at('pelvis', 0.150, 0.075, 0.055) + np.array([0, p.lift, 0]), (-0.02, -0.075, 0.0), [((0, -1, 0), (-0.55, -0.35, 0.75), 0.5), ((-1, 0, 0), (-0.8, 0, -0.5), 0.6)], elbow=p.at('upperarm.L', 0.13, -0.22, -0.10) + np.array([0, p.lift, 0]))


def boy(M):
    p = Person('caster-boy', h=1.3)
    pump(p, M, 0.08, 0.03, 9, 9)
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
    person(p, ('human', dict(skin='c', hair='white', cut='fringe', years=70, iris='brown', nose=1.45, jaw=0.95, look=(0, -12))), {'L': 'point', 'R': 'pinch'}, 'lap', 'green', girth=0.9, belly=0.6)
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
    person(p, ('human', dict(skin='b', hair='black', cut='crop', beard='short', years=36, nose=1.0, look=(0, -6))), {'L': 'fist', 'R': 'point'}, 'long', 'cream', toga='blue', shoe='boot')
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
    'day': {'dachshund-1': (-0.95, 34.5, 160), 'dachshund-2': (-1.95, 34.75, 118), 'dachshund-3': (-1.60, 35.75, 172)},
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
    for name, (rig, *_) in out.items():
        print('FIGURE %s: %d triangles' % (name, rig.tris()), flush=True)
    return out
