# Who is met in the east: a player on the stage with the fourth mask, two on the seats, one who draws water at the trough and one who joins
# its pipes; the same places after hours, a cat, a badger, a young dragon, a mouse and a raccoon. Made with the forecourt's own hands and
# heads (forecourt.py, people.py); where each stands is SPOTS, which src/world/village/districts/east.js has too.
import math

import numpy as np

import cast as C
import companions
import forecourt as F
import heads
import people as P_
import props
import tkit
from districts.east_parts import coarse
from districts.east_stage import mask
from forecourt import both_ends, rests
from people import GRIP, IRON, WOOD, Person, held
from sculpt import blend, curve, ell, mould, noise, path
from polish import folk
from tkit import RAD, ball, block, cylinder, geo, join, move, place, tube, turn

P_.LIMB.update(badger=1.10, raccoon=1.0)                                # their arms and feet, black as people.py has them after hours, with the pale tips of the hair
RISE = 0.42                                                             # a row of seats over the one before it


def row(tier, degrees, toward=(41.0, 14.0)):
    """Where one sits on a row, and which way: tier from 0, degrees from south toward east round the orchestra."""
    r = 4.2 + 0.95 * tier + 0.21
    x, z = 46.5 + r * math.sin(degrees * RAD), 14.0 + r * math.cos(degrees * RAD)
    inward = math.degrees(math.atan2(46.5 - x, 14.0 - z))
    look = math.degrees(math.atan2(toward[0] - x, toward[1] - z))
    turn_ = (look - inward + 180) % 360 - 180
    return x, z, inward + max(-18.0, min(18.0, turn_))                   # the knees go over the edge, the head does the rest


SPOTS = {'player': (40.5, 12.7, 80.0), 'first': row(1, 25), 'second': row(1, 70), 'drawer': (52.36, 61.42, 4.0), 'joiner': (52.98, 70.18, 270.0)}


def seated(p, feet=((4, -10), (-4, 14)), lean=(8, 0, 0)):
    """Hips on the edge of a row, soles on the one below."""
    hip = 0.93 * p.s + p.lift + RISE
    for side, (out, fwd) in zip('LR', feet):
        drop = (hip - (0.08 + 0.42 * math.cos(fwd * RAD)) * p.s) / (0.43 * p.s)
        pitch = 90 - math.degrees(math.asin(max(-0.5, min(0.9, drop))))
        p.pose['thigh.' + side] = (-pitch, 0, out)
        p.pose['shin.' + side] = (pitch - fwd, 0, 0)
        p.pose['foot.' + side] = (fwd, 0, 0)
    p.pose['spine'] = lean


def show(p, reach_to, wide):
    """One arm out over the rows, the other holding a mask up beside the face."""
    p.pose.update({'spine': (-3, 6, 0), 'chest': (-3, 8, 0), 'head': (13, -4, 0), 'thigh.R': (-7, 0, -3), 'shin.R': (6, 0, 0), 'foot.R': (1, -16, 0), 'thigh.L': (3, 0, 3), 'shin.L': (3, 0, 0), 'foot.L': (-6, 16, 0)})
    rests(p, 'L', reach_to, GRIP, [((0, 0, 1), (0.10, 1.0, 0.05), 0.9), ((0, -1, 0), (-0.10, 0.0, 1.0), 0.5)], elbow=(0.36 * wide, 1.12 * p.s, 0.06))
    base = p.at('upperarm.R')
    way = lambda up, out: base + np.array([-0.36 * out, up, 0.42]) * p.s      # noqa: E731
    aims = [((0, -1, 0), (-0.55, 0.30, 0.78), 0.7), ((1, 0, 0), (0.35, 0.90, 0.0), 0.6)]
    both_ends(p, 'R', ((way(-0.02, 1.0), (0.012, -0.10, 0), aims), {}), ((way(0.18, 1.25), (0.012, -0.10, 0), aims), {}))


def mask_up(p, kind, size=1.0):
    """The stage front's mask, painted, on the short stick it is held up by."""
    held(p, 'L', 'stone-timber', tube([(0, 0, -0.09), (0, 0, 0.16)], [0.0125, 0.0105], 7), WOOD, 'wood', 0.6)
    w = np.eye(4)
    w[:3, 3] = p.j('hand.L') * p.s
    w[:3, :3] *= p.s
    p.rig.add('hand.L', 'stone-fur-white', coarse(0.9, lambda: mask(kind)).xf(w @ frame_to((0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (GRIP[0], GRIP[1] - 0.022, 0.315)) @ np.diag([0.86 * size, 0.86 * size, 0.86 * size, 1.0])))


def frame_to(z, y, at):
    """A thing's +z along z and its +y along y, its middle at at."""
    z, y = np.array(z, dtype=float), np.array(y, dtype=float)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z), y, z, at
    return M


# -- Office hours

def actor(M):
    p = Person('east-actor', calm=0.35)
    show(p, (0.33, 1.36, 0.30), 1.0)
    P_.person(p, ('human', dict(skin='c', hair='black', cut='curls', beard='short', years=34, nose=1.1, brow=1.1, smile=0.8, look=(0, 2))), {'L': 'grip', 'R': 'flat'}, 'long', 'cream', toga='violet')
    mask_up(p, 'comic')
    return p


def leaning(M):
    """Elbows on his knees, hands clasped, all ears."""
    p = Person('east-first', lift=-0.845, calm=0.8)
    seated(p, ((10, 6), (-10, -8)), (17, 0, 0))
    p.pose.update({'chest': (15, 0, 0), 'head': (-20, 0, 0)})
    rests(p, 'L', (0.030, 0.10, 0.60), (-0.015, -0.085, 0), [((0, -1, 0), (-0.75, 0.10, 0.62), 0.5), ((-1, 0, 0), (-0.45, -0.75, -0.45), 0.3)], elbow=(0.20, 0.20, 0.40))
    rests(p, 'R', (-0.022, 0.14, 0.615), (0.015, -0.085, 0), [((0, -1, 0), (0.75, 0.10, 0.62), 0.5), ((1, 0, 0), (0.45, -0.75, -0.45), 0.3)], elbow=(-0.20, 0.20, 0.40))
    P_.person(p, ('human', dict(skin='b', hair='black', cut='crop', beard='stubble', years=29, nose=1.0, smile=0.7)), {'L': 'cup', 'R': 'cup'}, 'lap', 'red', girth=1.0, sleeves=1.42)
    return p


def elder(M):
    """An old man with a stick, one hand opening toward the stage as he says who is good and who is not."""
    p = Person('east-second', lift=-0.845, calm=0.7)
    seated(p, ((8, -6), (-7, 10)), (9, 0, 0))
    p.pose.update({'chest': (5, 0, 0), 'head': (-4, 0, 0)})
    rests(p, 'L', (0.235, 0.28, 0.46), GRIP, [((0, 0, 1), (0.02, 1.0, -0.06), 0.9), ((0, -1, 0), (-0.45, -0.2, 0.85), 0.4)], elbow=(0.32, 0.20, 0.14))
    aim = [((0, -1, 0), (0.20, 0.25, 0.94), 0.6), ((1, 0, 0), (0.35, 0.90, 0.10), 0.6)]
    both_ends(p, 'R', (((-0.21, 0.19, 0.48), (0.01, -0.10, 0), aim), {}), (((-0.22, 0.31, 0.54), (0.01, -0.10, 0), aim), {}))
    P_.person(p, ('human', dict(skin='a', hair='white', cut='fringe', beard='full', years=68, iris='grey', nose=1.25, look=(0, 0))), {'L': 'grip', 'R': 'cup'}, 'lap', 'cream', girth=0.94, belly=0.4, sleeves=1.5)
    stick = join(tube([(0, 0, 0.16), (0, 0, -0.20), (0.004, 0, -0.62)], [0.015, 0.0135, 0.011], 7), ball(0.026, (0, 0, 0.17), 1))
    held(p, 'L', 'stone-timber', stick, WOOD, 'wood', 0.6)
    return p


RIM = (0.0, 0.62, 0.45)                                                  # the trough's end wall, from where the drawer stands


def steady(p, size, lean=-10):
    """A jar just drawn, stood on the trough's rim, a hand on each of its handles."""
    s, k = p.s, size / 0.9
    p.pose.update({'spine': (9, 0, 0), 'chest': (6, 0, 0), 'head': (4, 0, 0), 'thigh.L': (-10, 0, 3), 'shin.L': (14, 0, 0), 'foot.L': (-4, 10, 0), 'thigh.R': (4, 0, -3), 'shin.R': (4, 0, 0), 'foot.R': (-8, -12, 0)})
    p.jar = tkit.shift(*RIM) @ tkit.rot('x', lean) @ tkit.shift(0, -0.005, 0)
    for side, sg in (('L', 1), ('R', -1)):
        goal = (p.jar @ np.array([sg * 0.205 * k, 0.73 * k, 0.0, 1.0]))[:3]
        rests(p, side, tuple(goal), (sg * GRIP[0], GRIP[1], GRIP[2]), [((0, 0, 1), (0.0, 1.0, 0.0), 0.9), ((0, -1, 0), (-0.35 * sg, -0.12, 0.93), 0.5)], elbow=(sg * 0.33 * s, 0.93 * s, 0.10))
    p.size = size


def jar_in(p):
    """The jar itself, rigid to the left hand."""
    jar = P_.shell(props.amphora_shape(p.size), [('#5a2e1c', '#3c2830'), ('#b0643e', '#6e4a50')], 'plain', 0.85).xf(p.jar)
    p.rig.add('hand.L', 'stone-clay', jar.xf(np.linalg.inv(P_.turns(p.rig, p.pose)['hand.L'])))


def dressed_hair(p, colour='brown'):
    """A woman's hair as the portraits have it: a plait laid round the head like a wreath, the rest coiled at the nape, a curl let down before each
    ear; pearls at her ears."""
    s = p.s
    M = np.diag([s, s, s, 1.0])
    M[:3, 3] = p.J['head']
    ring = np.array(curve([(0, 0.197, 0.052), (0.052, 0.186, 0.030), (0.084, 0.148, -0.018), (0.070, 0.112, -0.082), (0, 0.098, -0.116), (-0.070, 0.112, -0.082), (-0.084, 0.148, -0.018), (-0.052, 0.186, 0.030), (0, 0.197, 0.052)], 7))
    way = folk.unit(np.gradient(ring, axis=0))
    out = folk.unit(ring - np.array([0, 0.10, -0.02]))
    side = np.cross(way, out)
    ramp, turns = heads.HAIRS[colour], 15.0
    for k in range(3):                                                  # three strands, each over the next by turns
        a = np.linspace(0, turns * 2 * math.pi, len(ring)) + k * 2 * math.pi / 3
        line = ring + side * (0.0088 * np.sin(a))[:, None] + out * (0.0045 * np.sin(2 * a) + 0.0035)[:, None]
        p.rig.add('head', 'stone-hair', folk.bar(line, 0.0074, 6, 0.42 + 0.34 * np.sin(2 * a), ramp, 'hair').xf(M))
    for k, (r, z) in enumerate(((0.036, -0.112), (0.026, -0.124), (0.014, -0.132))):
        a = np.linspace(0, 2 * math.pi, 15)
        p.rig.add('head', 'stone-hair', folk.bar(np.stack([np.sin(a) * r, 0.082 + np.cos(a) * r * 0.9, 0 * a + z], 1), 0.0128, 7, 0.55 + 0.25 * np.sin(a * 3 + k), ramp, 'hair').xf(M))
    for sg in (-1, 1):
        a = np.linspace(0, 1, 9)
        curl = np.stack([sg * (0.0735 + 0.0030 * np.sin(a * 11)), 0.112 - 0.068 * a, 0.026 + 0.0035 * np.cos(a * 11)], 1)
        p.rig.add('head', 'stone-hair', folk.bar(curl, np.interp(a, [0, 0.5, 1], [0.0034, 0.0042, 0.0008]), 5, 0.35 + 0.5 * a, ramp, 'hair').xf(M))
        p.rig.add('head', 'stone-gold', folk.bar([(sg * 0.0825, 0.0560, -0.0010), (sg * 0.0835, 0.0480, 0.0)], 0.0011, 4, 0.9, P_.GOLD, 'metal').xf(M))
        p.rig.add('head', 'stone-fur-white', P_.shell(ball(0.0058, (sg * 0.0838, 0.0425, 0.0), 2), [('#cfc4ae', '#a8a2b8'), ('#fbf4e6', '#e6e2f2')], 'plain', 0.9).xf(M))


def drawer(M):
    p = Person('east-drawer', h=1.62)
    steady(p, 0.66)
    dressed_hair(p)
    P_.person(p, ('human', dict(skin='c', hair='brown', cut='parted', years=22, iris='brown', nose=0.70, jaw=0.72, brow=0.45, wide=1.04, smile=0.9, look=(0, -4))), {'L': 'grip', 'R': 'grip'}, 'long', 'teal', girth=0.88, sash='red', sleeves=0.5, hem=0.16)
    jar_in(p)
    return p


def join_pipe(p, h=1.0):
    """The left hand on the pipe, the right drawing the iron along the joint."""
    p.pose.update({'spine': (17, 0, 0), 'chest': (10, 0, 0), 'head': (12, 0, 0), 'foot.L': (0, 12, 0), 'foot.R': (0, -12, 0), 'thigh.L': (-6, 0, 4), 'shin.L': (8, 0, 0)})
    pipe = 0.86 + 0.062
    rests(p, 'L', (0.25, pipe + 0.020, 0.560), (-0.024, -0.085, 0.0), [((-1, 0, 0), (0, -1, 0), 0.5), ((0, -1, 0), (-0.15, -0.35, 0.92), 0.3)], elbow=(0.36, 1.03 * p.s, 0.24))
    tip = lambda x: tuple(np.array([x, pipe + 0.045, 0.600]) - 0.262 * p.s * np.array([0.62, -0.56, 0.55]))      # noqa: E731 (where the hand is with the iron's tip on the collar there)
    aim = [((0, 0, 1), (0.62, -0.56, 0.55), 2.5)]
    both_ends(p, 'R', ((tip(-0.045), (-GRIP[0], GRIP[1], GRIP[2]), aim), dict(elbow=(-0.40, 1.10 * p.s, 0.10))), ((tip(-0.015), (-GRIP[0], GRIP[1], GRIP[2]), aim), dict(elbow=(-0.38, 1.10 * p.s, 0.10))))


def iron_in(p):
    held(p, 'R', 'stone-timber', tube([(0, 0, -0.10), (0, 0, 0.07)], [0.017, 0.014], 7), WOOD, 'wood', 0.6)
    held(p, 'R', 'stone-iron', join(tube([(0, 0, 0.07), (0, 0, 0.205)], 0.0062, 6), tube([(0, 0, 0.195), (0, 0, 0.275)], [0.019, 0.010], 6)), IRON, 'metal', 0.5)


def joiner(M):
    p = Person('east-joiner', bulk=1.06)
    join_pipe(p)
    P_.person(p, ('human', dict(skin='b', hair='brown', cut='crop', beard='short', years=44, nose=1.15, brow=1.1, look=(0, -14))), {'L': 'cup', 'R': 'grip'}, 'tunic', 'ochre', girth=1.18, belly=0.3, leather='leather', sleeves=0.44)
    iron_in(p)
    return p


# -- After hours

def conjurer(M):
    h = 1.58
    p = Person('east-cat', h=h, calm=0.35)
    show(p, (0.31, 1.24, 0.28), 0.95)
    P_.person(p, ('cat', dict(look=(0, 2), coat='cream')), {'L': 'grip', 'R': 'cup'}, 'long', 'cream', girth=0.92, cape='violet', sash='red', head_size=1.14, sleeves=1.35)
    mask_up(p, 'comic', 1.05)
    # The lights over the open paw, a bone each: figures.js moves them round it and gives each a glow of the colour its underside has.
    for k, (x, y, z, r, tone, core) in enumerate(((0.150, -0.105, 0.010, 0.026, '#ffb84a', '#fff8e0'), (0.235, -0.200, 0.080, 0.016, '#2ce0f0', '#e4ffff'), (0.215, -0.050, -0.090, 0.014, '#ff5cc8', '#ffe8f8'))):
        at = np.array(p.J['hand.R']) + np.array([x, y, z]) * p.s
        p.rig.bone('orb%d' % k, 'hand.R', tuple(at))
        light = P_.shell(ball(r * p.s, tuple(at), 2), [(tone, tone), (core, core)], 'lit')
        light.K = np.clip((light.V[:, 1] - at[1]) / (r * p.s) + 1.15, 0, 1)
        p.rig.add('orb%d' % k, 'lit-wisp', light)
    p.glows = 0.5                                                    # at 1 the light before the face burns it white from 1 m, at 0.3 they hardly glow from 5 m (figures.js dims them close by)
    return p


def badger(M):
    p = Person('east-badger', bulk=1.22, lift=-0.845, calm=0.8)
    seated(p, ((-1, 4), (1, -7)), (17, 0, 0))
    p.pose.update({'chest': (9, 0, 0), 'head': (-13, 0, 0)})
    rests(p, 'L', (0.055, 0.14, 0.55), (-0.015, -0.085, 0), [((0, -1, 0), (-0.70, 0.10, 0.68), 0.6), ((-1, 0, 0), (-0.45, -0.75, -0.45), 0.4)], elbow=(0.29, 0.22, 0.34))
    rests(p, 'R', (-0.035, 0.185, 0.565), (0.015, -0.085, 0), [((0, -1, 0), (0.70, 0.10, 0.68), 0.6), ((1, 0, 0), (0.45, -0.75, -0.45), 0.4)], elbow=(-0.29, 0.22, 0.34))
    P_.person(p, ('badger', dict(look=(0, 2))), {'L': 'cup', 'R': 'cup'}, 'lap', 'brown', girth=1.24, belly=0.9, head_size=1.18, sleeves=1.55, hem=1.24)      # a robe to the ankles
    return p


# -- the rest of the audience: who sits there besides the two who can be asked. Their bodies are the two's (forecourt.py, like()), so their legs are too: a lap's
#    cloth was laid over those and no others.

FEET = {'east-first': ((10, 6), (-10, -8)), 'east-second': ((8, -6), (-7, 10)), 'east-badger': ((-1, 4), (1, -7))}
ROWS = {'pair-a': row(0, 118), 'pair-b': row(0, 126), 'kin-a': row(2, 60), 'kin-b': row(2, 65.5), 'kin-c': row(2, 71), 'chin': row(1, 156), 'asleep': row(2, 162), 'back': row(3, 108)}


def cushion(p, cloth):
    """What each of them has of their own, and sits on."""
    ramp = [tuple(c) for c in F.ramp_of(cloth)]
    F.put(p, 'pelvis', 'stone-cloth-cream', join(ball(0.21, (0, 0, 0), 2, (1.0, 0.17, 0.94))), ramp, 'weave', 1.0, place(0, 0.034 - p.lift, -0.075, 7))


def listener(name, h, body, lend, pose, seat='madder', calm=0.6, **k):      # calm 0: asleep
    """One of them. pose works in a standing figure's metres, let down on to the row."""
    def make(M):
        p = Person(name, h=h, bulk=1.22 if body == 'east-badger' else 1.0, lift=0.085 - 0.93 * h / 1.72, calm=calm)
        F.like(p, body, **lend)
        if body == 'east-second':                                    # his left is closed round his stick: a stump on another's knee
            p.like['palm'] = 1
        if not calm:
            p.like['shut'] = 1
        if body == 'east-badger':                                    # the lanterns are behind them: a robe as pale as those on the piazza was a hole in the dark
            p.like['dye'] = [[a, [[day, '#%02x%02x%02x' % tuple(int(int(late[i:i + 2], 16) * 0.62) for i in (1, 3, 5))] for day, late in ramp]] for a, ramp in p.like['dye']]
        pose(p, **k)
        whole = Person('lender', lift=-0.845)
        seated(whole, FEET[body])
        p.pose.update({b: v for b, v in whole.pose.items() if b != 'spine'})
        cushion(p, seat)
        return p
    return make


def clapping(p):
    h, y = p.s, p.lift
    p.pose.update({'spine': (2, 0, 0), 'chest': (2, 0, 0), 'head': (-4, 0, 3)})
    for side, s in (('L', 1), ('R', -1)):
        aim = [((-s, 0, 0), (-s, 0.0, 0.10), 0.8), ((0, -1, 0), (-0.10 * s, 0.72 if s > 0 else 0.55, 0.70), 0.6)]
        both_ends(p, side, (((s * 0.024 * h, 1.235 * h + y, 0.350 * h), (-0.004 * s, -0.085, 0), aim), {}), (((s * 0.150 * h, 1.250 * h + y, 0.335 * h), (-0.004 * s, -0.085, 0), aim), {}))


def on_knee(p, side, over=0.0):
    s = 1 if side == 'L' else -1
    rests(p, side, (s * 0.125 * p.b, (0.192 + 0.06 * (p.b - 1)) * p.s, 0.425 * p.s), (0, -0.075, 0), [((-s, 0, 0), (0, -1, 0.1), 0.8), ((0, -1, 0), (-0.25 * s, -0.25, 0.9), 0.5)], elbow=(s * 0.275 * p.b, 0.27 * p.s, 0.12))


def pointing(p):
    """Did you see that? A finger to the stage, the head to whoever sits beside."""
    h, y = p.s, p.lift
    p.pose.update({'spine': (7, 0, 0), 'chest': (4, 0, 0), 'head': (-4, 38, 0)})
    aim = [((0, -1, 0), (-0.10, 0.10, 1.0), 0.8), ((-1, 0, 0), (-0.6, -0.6, 0), 0.3)]
    both_ends(p, 'R', (((-0.17 * h, 1.24 * h + y, 0.46 * h), (0, -0.10, 0), aim), {}), (((-0.19 * h, 1.33 * h + y, 0.48 * h), (0, -0.10, 0), aim), {}))
    on_knee(p, 'L')


def chin_in_hand(p):
    """An elbow on the knee and the chin in that hand."""
    p.pose.update({'spine': (17, 0, 0), 'chest': (13, 0, 0), 'head': (-12, 0, -4)})
    rests(p, 'R', p.at('head', -0.022, -0.030, 0.085) + np.array([0, p.lift, 0]), (0.012, -0.075, 0), [((0, -1, 0), (0.25, 0.75, -0.25), 0.6), ((1, 0, 0), (0.2, 0.55, -0.8), 0.5)], elbow=(-0.150 * p.b, 0.215 * p.s, 0.40 * p.s))
    on_knee(p, 'L')


def dozing(p):
    """Gone to sleep over it, hands in the lap."""
    h = p.s
    p.pose.update({'spine': (9, 0, 5), 'chest': (9, 0, 6), 'head': (32, 6, 9)})
    for side, s in (('L', 1), ('R', -1)):
        rests(p, side, (0.035 * s, 0.180 + 0.012 * s + 0.15 * (p.b - 1), (0.215 + 0.60 * (p.b - 1)) * h), (0, -0.075, 0), [((0, -1, 0), (-0.80 * s, -0.10, 0.55), 0.6), ((-s, 0, 0), (0, -0.75, -0.5), 0.5)], elbow=(s * 0.27 * p.b, 0.26 * h, 0.03))


def arm_round(p):
    """An arm behind the child on the right, the other hand on the knee."""
    h, y = p.s, p.lift
    p.pose.update({'spine': (3, 0, 3), 'chest': (2, 0, 3), 'head': (4, -26, 5)})
    rests(p, 'R', (-0.48 * h, 1.10 * h + y, -0.21 * h), (0.01, -0.085, 0), [((0, -1, 0), (-0.95, -0.20, 0.02), 0.6), ((1, 0, 0), (0.0, -0.2, 0.9), 0.4)], elbow=(-0.34 * h, 1.15 * h + y, -0.20 * h))      # behind the child: further forward it came out of the child's belly
    on_knee(p, 'L')


def cheering(p):
    """Both arms up."""
    h, y = p.s, p.lift
    p.pose.update({'spine': (7, 0, 0), 'chest': (8, 0, 0), 'head': (-28, 0, 0)})      # up from a seat, forward: thrown back, the blouse stood off from the belt of one who leans
    for side, s in (('L', 1), ('R', -1)):
        aim = [((0, -1, 0), (0.25 * s, 0.95, 0.15), 0.7), ((-s, 0, 0), (-0.5 * s, 0, 0.8), 0.4)]
        both_ends(p, side, (((s * 0.27 * h, 1.66 * h + y, 0.13 * h), (0, -0.085, 0), aim), {}), (((s * 0.20 * h, 1.74 * h + y, 0.17 * h), (0, -0.085, 0), aim), {}))


def pup(M):
    """The young dragon on the second row, lying along it with its chin on its claws, one eye on the stage."""
    was, companions.HIDE = companions.HIDE, [('#1e2a10', '#0e160a'), ('#5c7024', '#36481a'), ('#a8a848', '#6e7030'), ('#e0c070', '#a08048')]      # moss and old gold, with a frill like a fan: not the visitor's own
    rig = coarse(0.21, lambda: companions.wyrmling('east-pup', 0.44, 1.45, 1.35, [('#4a1c10', '#260c0a'), ('#b8602c', '#7c3820'), ('#f0b858', '#c88844')]))
    companions.HIDE = was
    lift = -0.150
    pose = {'body': (0, -78, 0), 'tail0': (-6, -34, 0), 'tail1': (4, -46, 0), 'tail2': (-58, 0, 0), 'tail3': (-24, 0, 12), **companions.shut_wings()}
    for side in 'LR':                                                # along the stone, the hind ones doubled up under it
        pose.update({'fore.' + side: (42, 0, 0), 'fore-low.' + side: (-128, 0, 0), 'fore-paw.' + side: (86, 0, 0), 'hind.' + side: (-58, 0, 0), 'hind-low.' + side: (136, 0, 0), 'hind-paw.' + side: (-78, 0, 0)})
    low = lambda bone, q: min((np.array(rig.matrices(q)[b])[:3, :3] @ g.V.T).T[:, 1].min() + np.array(rig.matrices(q)[b])[1, 3] for b, _, g in rig.parts if b == bone)      # noqa: E731
    lift = 0.004 - low('body', pose)
    claws = max(0.03, low('fore-paw.L', pose) + lift + 0.05)
    chin = lambda a, b: {**pose, 'neck0': (a, 14, 0), 'neck1': (b, 16, 0), 'neck2': (-0.35 * a, 14, 0), 'neck3': (-0.35 * a, 8, 0), 'head': (4 - 0.3 * a - b, 18, 6)}      # noqa: E731  the neck down in a bow, the head level, round to the stage
    pose = min((chin(a, b) for a in range(40, 111, 5) for b in range(-20, 31, 5)), key=lambda q: abs(low('jaw', q) + lift - claws))
    print('PUP lies at %.3f, its chin at %.3f, claws %.3f, its tail to %.3f' % (lift, low('jaw', pose) + lift, claws, low('tail3', pose) + lift), flush=True)
    return rig, pose, lift


def mouse(M):
    p = Person('east-mouse', h=1.28)
    steady(p, 0.52)
    P_.person(p, ('mouse', dict(look=(0, -6))), {'L': 'grip', 'R': 'grip'}, 'long', 'blue', girth=0.92, head_size=1.34, sash='cream', sleeves=0.7, hem=0.15)
    jar_in(p)
    return p


def raccoon(M):
    p = Person('east-raccoon', h=1.56)
    join_pipe(p)
    was = heads.creature
    heads.creature = lambda *a, **k: was(*a[:7], 'black', *a[8:], **k)      # a raccoon's eyes are small, dark and wet in the mask, not amber
    try:
        P_.person(p, ('raccoon', dict(look=(0, -12))), {'L': 'cup', 'R': 'grip'}, 'tunic', 'green', girth=1.02, belly=0.4, leather='leather', head_size=1.16, sleeves=0.5)
    finally:
        heads.creature = was
    iron_in(p)
    return p


def at_seat(key, make):
    x, z, yaw = ROWS[key]
    return x, z, (x + math.sin(yaw * RAD), z + math.cos(yaw * RAD)), make


# {figure: where, how made}, as forecourt.py's; src/world/village/districts/east.js has the same in LISTENERS. After hours one is a second young dragon.
COMPANY = {
    'day': {
        'pair-a-d': at_seat('pair-a', listener('pair-a-d', 1.74, 'east-first', dict(head='east-actor', dye={'red': 'woad'}), clapping, 'ochre')),
        'pair-b-d': at_seat('pair-b', listener('pair-b-d', 1.68, 'east-second', dict(head='east-second', dye={'cream': 'rust'}), pointing, 'olive')),
        'kin-a-d': at_seat('kin-a', listener('kin-a-d', 1.76, 'east-second', dict(head='east-joiner', dye={'cream': 'olive'}), arm_round, 'plum')),
        'kin-b-d': at_seat('kin-b', listener('kin-b-d', 1.14, 'east-first', dict(head='east-drawer', dye={'red': 'linen'}, size=1.10), cheering, 'madder')),
        'kin-c-d': at_seat('kin-c', listener('kin-c-d', 1.60, 'east-second', dict(head='east-drawer', dye={'cream': 'ochre'}), F.clasped, 'woad')),
        'chin-d': at_seat('chin', listener('chin-d', 1.72, 'east-first', dict(head='east-joiner', dye={'red': 'wool'}), chin_in_hand, 'madder')),
        'asleep-d': at_seat('asleep', listener('asleep-d', 1.70, 'east-second', dict(head='east-second', dye={'cream': 'dun'}), dozing, 'woad', 0.0)),
        'back-d': at_seat('back', listener('back-d', 1.78, 'east-first', dict(head='east-first', dye={'red': 'plum'}), F.folded, 'linen')),
    },
    'night': {
        'pair-a-n': at_seat('pair-a', listener('pair-a-n', 1.56, 'east-badger', dict(head='east-cat', dye={'brown': 'woad'}), clapping, 'ochre')),
        'pair-b-n': at_seat('pair-b', listener('pair-b-n', 1.50, 'east-badger', dict(head='east-raccoon', dye={'brown': 'rust'}), pointing, 'olive')),
        'kin-a-n': at_seat('kin-a', listener('kin-a-n', 1.62, 'east-badger', dict(head='east-badger', dye={'brown': 'olive'}), arm_round, 'plum')),
        'kin-b-n': at_seat('kin-b', listener('kin-b-n', 1.02, 'east-badger', dict(head='east-badger', dye={'brown': 'ochre'}, size=1.08), cheering, 'madder')),
        'kin-c-n': at_seat('kin-c', listener('kin-c-n', 1.48, 'east-badger', dict(head='east-badger', dye={'brown': 'madder'}, size=0.95), F.clasped, 'woad')),
        'chin-n': at_seat('chin', listener('chin-n', 1.36, 'east-badger', dict(head='east-mouse', dye={'brown': 'plum'}), chin_in_hand, 'madder')),
        'asleep-n': at_seat('asleep', listener('asleep-n', 1.52, 'east-badger', dict(head='east-raccoon', dye={'brown': 'dun'}), dozing, 'woad', 0.0)),
    },
}


DAY = {'east-actor': ('player', actor), 'east-first': ('first', leaning), 'east-second': ('second', elder), 'east-drawer': ('drawer', drawer), 'east-joiner': ('joiner', joiner)}
NIGHT = {'east-cat': ('player', conjurer), 'east-badger': ('first', badger), 'east-pup': ('second', pup), 'east-mouse': ('drawer', mouse), 'east-raccoon': ('joiner', raccoon)}
BETTER = {'east-actor': {'legs': 0.20, 'drape': 0.23}, 'east-cat': {'legs': 0.26}, 'east-badger': {'legs': 0.28, 'arms': 0.32}, 'east-raccoon': {'legs': 0.30, 'arms': 0.32}, 'east-mouse': {'arms': 0.32}}      # whose feet are bare, or furred
FINER = {'sleeve': 0.56, 'lap': 0.36, 'tunic_top': 0.28, 'arms': 0.26, 'skirt': 0.23, 'drape': 0.22, 'legs': 0.14}
LEVEL = 0.20                                                            # of the triangles their parts ask for: the forecourt's have 0.37


def finer(level, fn):
    """fn, its parts at a level of their own: a sleeve asks for little, and at the figure's level it is a box."""
    return lambda *a, **k: coarse(level, lambda: fn(*a, **k))


def made(name_, make, M):
    """A figure, its triangles where they are seen: sleeves, the lap's folds and the arms above the rest, sandals below it."""
    was = {name: getattr(P_, name) for name in FINER}
    for name, level in {**FINER, **BETTER.get(name_, {})}.items():
        setattr(P_, name, finer(level, was[name]))
    try:
        return coarse(LEVEL, lambda: make(M))
    finally:
        for name, fn in was.items():
            setattr(P_, name, fn)


def cast(layer, only=None):
    out = {}
    for name, (spot, make) in {'day': DAY, 'night': NIGHT}.get(layer, {}).items():
        if only and name not in only:
            continue
        x, z, yaw = SPOTS[spot]
        M = place(x, 0.0, z, yaw)
        p = made(name, make, M)
        if isinstance(p, tuple):
            out[name] = (p[0], M, p[1], p[2], {'calm': 0.2})
        else:
            out[name] = (p.rig, M, p.pose, p.lift, {'act': p.act, **({'calm': p.calm} if p.calm < 1 else {}), **({'glows': p.glows} if hasattr(p, 'glows') else {})})
        print('FIGURE %s: %d triangles at %.2f, %.2f' % (name, out[name][0].tris(), x, z), flush=True)
    if layer in COMPANY:
        coarse(LEVEL, lambda: F.company(layer, only, out, COMPANY))
    F.bared(out, only)
    return out
