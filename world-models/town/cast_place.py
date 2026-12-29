# Who stands where. Every slot of the storyboard's cast table has two occupants, one a register,
# on the same spot, facing the same way, doing the same thing.
#
#   cast()            [(model, 4x4, only, tag)] to add to layout.town()
#   visible(board)    the tags a board shows: the companion and the sky's resident move between boards
import math

import bpy  # noqa: F401
import numpy as np
from mathutils import Vector

import cast as C
import layout
import parts
import props
import tkit
from tkit import TAU, RAD, ball, block, cone, cylinder, geo, join, lathe, move, place, prism, tube, turn

H_FIG = 1.72


# -- what a hand holds: geometry about the grip, [(material, bmesh)]
def staff(length=1.75, crook=False, lit=None):
    out = [('stone-timber', tube([(0, -1.02, 0), (0, length - 1.02, 0)], 0.02, 6))]
    top = length - 1.02
    if crook:
        out.append(('stone-timber', tube([(0, top, 0)] + [(0.1 - 0.1 * math.cos(a), top + 0.1 * math.sin(a), 0) for a in [0.4 * k for k in range(1, 9)]], 0.018, 6)))
    if lit:
        out.append((lit, ball(0.075, (0.1 if crook else 0.0, top + (0.0 if crook else 0.1), 0), 2)))
        out.append(('stone-iron', lathe([(0.05, top - 0.02), (0.09, top + 0.02), (0.085, top + 0.04), (0.04, top)], 8)))
    return out


def hammer():
    return [('stone-timber', tube([(0, -0.1, 0), (0, 0.42, 0)], 0.016, 6)), ('stone-iron', block(-0.035, 0.035, 0.38, 0.46, -0.08, 0.08, bevel=0.008))]


def spear():
    return [('stone-timber', tube([(0, -1.0, 0), (0, 1.15, 0)], 0.016, 6)), ('stone-iron', move(cone(0.035, 0.26, (0, 0, 0), 4), 0, 1.15, 0)), ('stone-iron', move(cone(0.02, -0.1, (0, 0, 0), 4), 0, -1.0, 0))]


def shield():
    bm = prism([(0.36 * math.sin(a * RAD), 0.1 - 0.1 * math.cos(a * RAD)) for a in range(-60, 61, 15)] + [(0.36 * math.sin(a * RAD), 0.13 - 0.1 * math.cos(a * RAD)) for a in range(60, -61, -15)], -0.55, 0.55, 'y')
    boss = ball(0.09, (0, 0, 0.06), 1, (1, 1, 0.6))
    return [('stone-cloth-red', move(bm, 0, 0.1, 0.02)), ('stone-bronze', move(boss, 0, 0.1, 0.02)), ('stone-bronze', move(block(-0.3, 0.3, -0.02, 0.02, 0.035, 0.05, bevel=0), 0, 0.1, 0.02))]


def lyre():
    arms = [tube([(sg * 0.05, 0.0, 0), (sg * 0.16, 0.16, 0), (sg * 0.11, 0.36, 0)], 0.014, 5) for sg in (-1, 1)]
    return [('stone-timber', join(ball(0.1, (0, -0.02, 0), 1, (1, 0.8, 0.5)), *arms)), ('stone-gold', join(tube([(-0.12, 0.36, 0), (0.12, 0.36, 0)], 0.01, 5), *[tube([(x, -0.04, 0.03), (x, 0.36, 0.0)], 0.002, 3) for x in (-0.05, -0.025, 0.0, 0.025, 0.05)]))]


def peel():
    return [('stone-timber', join(tube([(0, -0.9, 0), (0, 1.0, 0)], 0.016, 6), block(-0.15, 0.15, 1.0, 1.36, -0.01, 0.01, bevel=0.004))), ('stone-bread', ball(0.12, (0, 1.2, 0.05), 1, (1, 1, 0.5)))]


def mask():
    m = ball(0.1, (0, 0, 0), 2, (0.85, 1.1, 0.4))
    return [('stone-fur-white', move(m, 0, 0.02, 0.06)), ('stone-eye', join(*[ball(0.02, (sg * 0.035, 0.05, 0.1), 1, (1.2, 0.7, 0.5)) for sg in (-1, 1)], ball(0.03, (0, -0.03, 0.095), 1, (1.2, 0.6, 0.5))))]


def jar():
    return [('stone-clay', move(lathe([(0, 0), (0.06, 0), (0.1, 0.1), (0.08, 0.2), (0.04, 0.24), (0.05, 0.27), (0, 0.27)], 10), 0, -0.3, 0.02))]


def bowl(mat='stone-bronze', glow=None):
    out = [(mat, move(lathe([(0, 0), (0.05, 0), (0.11, 0.06), (0.12, 0.08), (0.1, 0.08), (0.04, 0.02), (0, 0.02)], 10), 0, -0.02, 0.05))]
    if glow:
        out.append((glow, ball(0.05, (0, 0.07, 0.05), 1)))
    return out


def orb(mat='lit-wisp', r=0.06):
    return [(mat, ball(r, (0, 0.06, 0.02), 2))]


def satchel():
    return [('stone-cloth-brown', block(-0.13, 0.13, -0.1, 0.12, -0.05, 0.05, bevel=0.02)), ('stone-cloth-cream', tube([(-0.1, 0.06, 0.03), (0.1, 0.1, 0.06)], 0.03, 5))]


def fig(name, pose, hold_r=None, hold_l=None, lift=0.0, light=None, **kw):
    """One of the cast, posed, with what they hold set in their hands."""
    rig = C.biped(name, **kw)
    m = rig.pose(pose, lift=lift)
    W = rig.matrices(pose)
    s = kw.get('h', H_FIG) / H_FIG
    for side, prop in (('R', hold_r), ('L', hold_l)):
        if not prop:
            continue
        hp = W['hand.' + side] @ (rig.bones['hand.' + side][1] + Vector((0, -0.05 * s, 0.03 * s)))
        for mat, bm in prop:
            m.add(mat, move(bm, hp.x, hp.y + lift, hp.z))
        if light:
            key, watts, dy = light
            m.light((hp.x, hp.y + lift + dy, hp.z), key, watts, 0.08, 'shell')
    return m


def seat_lift(seat_y, h=H_FIG):
    return seat_y - 0.845 * h / H_FIG


# -- the townspeople's wardrobe: (dress, cloth, extras)
def citizen(k, **over):
    """A townsperson by day, the k-th of a repeating set."""
    sets = [dict(dress='toga', cloth='stone-cloth-cream', hair='stone-hair-grey', age='old'), dict(dress='tunic', cloth='stone-cloth-ochre', trim='stone-cloth-red', skin='b'),
            dict(dress='robe', cloth='stone-cloth-green', age='long', cloak='stone-cloth-cream', hat='veil', h=1.62), dict(dress='tunic', cloth='stone-cloth-blue', skin='a'),
            dict(dress='robe', cloth='stone-cloth-violet', age='long', h=1.64, skin='b'), dict(dress='toga', cloth='stone-cloth-cream', sash='stone-cloth-red'),
            dict(dress='tunic', cloth='stone-cloth-brown', skin='b', hair='stone-hair'), dict(dress='robe', cloth='stone-cloth-ochre', age='long', h=1.6, hat='veil', cloak='stone-cloth-blue')]
    d = dict(sets[k % len(sets)])
    d.update(over)
    return d


def folk(k, **over):
    """One of the animal folk, the k-th of a repeating set."""
    sets = [dict(species='kin', h=1.85, bulk=1.1, dress='robe', cloth='stone-cloth-red', eyes_lit=True), dict(species='fox', dress='tunic', cloth='stone-cloth-teal'),
            dict(species='cat', h=1.55, dress='robe', cloth='stone-cloth-violet', cloak='stone-cloth-blue'), dict(species='badger', bulk=1.2, dress='tunic', cloth='stone-cloth-brown'),
            dict(species='frog', h=1.3, bulk=1.2, dress='robe', cloth='stone-cloth-red'), dict(species='raccoon', h=1.5, dress='tunic', cloth='stone-cloth-green', cloak='stone-cloth-brown'),
            dict(species='goat', dress='robe', cloth='stone-cloth-cream'), dict(species='bear', h=1.9, bulk=1.4, dress='tunic', cloth='stone-cloth-ochre')]
    d = dict(sets[k % len(sets)])
    d.update(over)
    return d


def cast():
    out = []
    Mof = layout.M_of

    def put(model, M, only=None, tag=None):
        out.append((model, M, only, tag))

    def at(key, anchor, dy=0.0, dyaw=0.0):
        x, y, z, yaw = layout.where(key, anchor)
        return place(x, y + dy, z, yaw + dyaw)

    def pair(M, day, night, tag=None):
        if day is not None:
            put(day, M, 'day', tag)
        if night is not None:
            put(night, M, 'night', tag)

    # ---- 1 the fold: shepherd, dog, eight sheep / goat with a lit crook, eight hatchlings
    pair(at('fold', 'shepherd'), fig('shepherd', C.STAFF, hold_r=staff(1.8, crook=True), dress='tunic', cloth='stone-cloth-brown', hat='straw', skin='b', cloak='stone-cloth-brown'),
         fig('goatherd', C.STAFF, hold_r=staff(1.8, crook=True, lit='lit-wisp'), light=('lit-wisp', 160.0, 0.9), species='goat', dress='robe', cloth='stone-cloth-brown', cloak='stone-cloth-green'))
    pair(at('fold', 'dog'), C.quadruped('fold-dog', 'dog', 'stone-fur-black').pose(C.Q_LOOK_UP), None)
    sheep = [C.quadruped('sheep%d' % k, 'sheep', 'stone-fur-white').pose(p) for k, p in enumerate((C.Q_GRAZE, C.Q_STAND, C.Q_LOOK_UP))]
    hides = ('stone-scale-teal', 'stone-fur-green', 'stone-scale-gold', 'stone-scale-red')
    hatch = [C.dragon('hatch%d' % k, 0.3, hides[k]).pose(p) for k, p in enumerate((C.D_STAND, C.D_ALERT, C.D_SLEEP, C.D_TROT))]
    for k in range(8):
        pair(at('fold', 'sheep%d' % k), sheep[k % 3], hatch[k % 4] if k != 5 else None)
    put(C.dragon('hatch-fence', 0.3, 'stone-scale-teal').pose(C.D_PERCH), at('fold', 'fence'), 'night')

    # ---- 2 the odeon: actor with a mask, six watching / cat illusionist, five lights, six watching
    pair(at('odeon', 'stage'), fig('actor', C.WAVE, hold_l=mask(), dress='toga', cloth='stone-cloth-violet', sash='stone-cloth-cream'),
         fig('illusionist', C.CAST_SPELL, species='cat', h=1.6, dress='robe', cloth='stone-cloth-violet', cloak='stone-cloth-violet', hat='point', eyes_lit=True))
    lights = tkit.Model('five-lights')
    for k, mat in enumerate(('lit-violet', 'lit-cyan', 'lit-wisp', 'lit-magenta', 'lit-cyan')):
        a = (-60 + 30 * k) * RAD
        p = (1.5 * math.sin(a), 2.6 + 0.9 * math.cos(a), 0.7)
        lights.add(mat, ball(0.13, p, 2), 'night')
        lights.light(p, mat, 120.0, 0.13, 'night')
    put(lights, at('odeon', 'stage'), 'night')
    for k in range(6):
        y = layout.where('odeon', 'aud%d' % k)[1]
        d = citizen(k + 1, dress='seated')
        n = folk(k + 2, dress='seated')
        pair(at('odeon', 'aud%d' % k, dy=seat_lift(0, d.get('h', H_FIG))), fig('aud-d%d' % k, C.SIT, **d), None)
        pair(at('odeon', 'aud%d' % k, dy=seat_lift(0, n.get('h', H_FIG))), None, fig('aud-n%d' % k, C.SIT, **n))
        del y

    # ---- 3 the tavern table: two players and a watcher / boar, cat and a mouse
    for k, (d, n) in enumerate(((dict(dress='seated', cloth='stone-cloth-red', skin='a'), dict(species='boar', bulk=1.3, dress='seated', cloth='stone-cloth-brown')),
                                (dict(dress='seated', cloth='stone-cloth-ochre', skin='b', hair='stone-hair-grey', age='old'), dict(species='cat', h=1.55, dress='seated', cloth='stone-cloth-violet')))):
        pair(at('tavern-table', 'seat%d' % k, dy=seat_lift(0, d.get('h', H_FIG))), fig('player-d%d' % k, C.SIT_PLAY, **d), None)
        pair(at('tavern-table', 'seat%d' % k, dy=seat_lift(0, n.get('h', H_FIG))), None, fig('player-n%d' % k, C.SIT_PLAY, **n))
    x, y, z, yaw = layout.where('tavern-table', 'seat2')
    pair(place(x, 0, z, yaw), fig('watcher-d', C.STAND, dress='toga', cloth='stone-cloth-cream'), fig('watcher-n', C.STAND, species='mouse', h=1.0, dress='robe', cloth='stone-cloth-blue'))
    for k in range(2):                                                # the second table: one sitting with a cup
        d, n = citizen(k + 3, dress='seated'), folk(k + 5, dress='seated')
        pair(at('tavern-table2', 'seat%d' % k, dy=seat_lift(0, d.get('h', H_FIG))), fig('t2-d%d' % k, C.SIT, **d), None)
        pair(at('tavern-table2', 'seat%d' % k, dy=seat_lift(0, n.get('h', H_FIG))), None, fig('t2-n%d' % k, C.SIT, **n))

    # ---- 4 the anvil: bronze-caster / badger smith, a mouse on the bellows
    pair(at('forge', 'smith'), fig('caster', C.STRIKE, hold_r=hammer(), dress='tunic', cloth='stone-cloth-brown', apron='stone-cloth-brown', skin='b', bulk=1.12),
         fig('badger-smith', C.STRIKE, hold_r=hammer(), species='badger', bulk=1.25, dress='tunic', cloth='stone-cloth-brown', apron='stone-cloth-brown'))
    pair(at('forge', 'bellows'), fig('caster-boy', C.HOLD, h=1.3, dress='tunic', cloth='stone-cloth-red'), fig('bellows-mouse', C.HOLD, species='mouse', h=1.0, dress='tunic', cloth='stone-cloth-red'))

    # ---- 5 the counting table: money-changer and client / raccoon, and a drake on the takings
    Mm = Mof('mensa')
    stool = tkit.Model('stool')
    stool.add('stone-timber', block(-0.2, 0.2, 0, 0.46, -0.2, 0.2, bevel=0.02))
    put(stool, Mm @ place(-0.1, 0, -0.75))
    d, n = dict(dress='seated', cloth='stone-cloth-cream', hair='stone-hair-grey', age='old'), dict(species='raccoon', h=1.5, dress='seated', cloth='stone-cloth-green')
    pair(at('mensa', 'banker', dy=seat_lift(0.46)), fig('changer', C.SIT_PLAY, **d), None)
    pair(at('mensa', 'banker', dy=seat_lift(0.46, 1.5)), None, fig('raccoon-banker', C.SIT_PLAY, **n))
    pair(at('mensa', 'client'), fig('client-d', C.POINT, dress='toga', cloth='stone-cloth-blue', sash='stone-cloth-cream', skin='b'), fig('client-n', C.POINT, species='fox', dress='robe', cloth='stone-cloth-teal', cloak='stone-cloth-brown'))
    put(C.dragon('hoard-drake', 0.34, 'stone-scale-gold', 'stone-scale-red').pose(C.D_SLEEP), at('mensa', 'hoard'), 'night')

    # ---- 6 the schola steps: scholar and three listeners / owl sage with a light
    pair(at('porch', 'speaker'), fig('scholar', C.POINT, dress='toga', cloth='stone-cloth-cream', hair='stone-hair-grey', age='old', hat='wreath'),
         fig('owl-sage', C.POINT, hold_r=orb('lit-wisp', 0.07), light=('lit-wisp', 200.0, 0.25), species='owl', dress='robe', cloth='stone-cloth-blue', cloak='stone-cloth-brown'))
    listeners = ((dict(dress='toga', cloth='stone-cloth-blue', skin='b'), dict(species='frog', h=1.35, bulk=1.2, dress='robe', cloth='stone-cloth-red'), C.STAND),
                 (dict(dress='tunic', cloth='stone-cloth-green'), dict(species='fox', dress='robe', cloth='stone-cloth-teal'), C.TALK),
                 (dict(dress='tunic', cloth='stone-cloth-cream', h=1.12), dict(species='mouse', h=0.95, dress='tunic', cloth='stone-cloth-blue'), C.STAND),
                 (dict(dress='robe', cloth='stone-cloth-ochre', age='long', h=1.6), dict(species='hedgehog', h=1.3, bulk=1.2, dress='robe', cloth='stone-cloth-green'), C.HOLD))
    for k, (d, n, p) in enumerate(listeners):
        pair(at('porch', 'listener%d' % k), fig('listen-d%d' % k, p, **d), fig('listen-n%d' % k, p, **n))

    # ---- 7 the shrine: priestess / stag druid; lanterns in the old olive after hours
    pair(at('shrine', 'keeper'), fig('priestess', C.HOLD, hold_r=bowl('stone-bronze', 'lit-ember'), dress='robe', cloth='stone-cloth-cream', cloak='stone-cloth-violet', hat='veil', age='long', h=1.66),
         fig('stag-druid', C.STAFF, hold_r=staff(1.9, lit='lit-cyan'), light=('lit-cyan', 150.0, 0.95), species='stag', h=1.85, dress='robe', cloth='stone-cloth-green', cloak='stone-cloth-brown'))
    lan = tkit.Model('olive-lanterns')
    rr = tkit.rng('olive-lanterns')
    boughs = layout.old_olive_boughs()
    for k in range(9):
        bx, by, bz = boughs[k % len(boughs)]
        p = (bx + (rr.random() - 0.5) * 2.2, by - 0.4 - 1.1 * rr.random(), bz + (rr.random() - 0.5) * 2.2)
        lan.add('stone-rope', tube([(p[0], p[1], p[2]), (p[0], p[1] + 0.9, p[2])], 0.006, 3), 'night')
        parts.lantern(lan, place(*p), 'night', 55.0, size=0.75)
    put(lan, np.eye(4), 'night')

    # ---- 8 the domus door: mother and child / a mouse family
    pair(place(-3.3, 0.14, 111.9, 110), fig('mother', C.TALK, dress='robe', cloth='stone-cloth-ochre', age='long', h=1.63, cloak='stone-cloth-cream'), fig('mouse-mother', C.TALK, species='mouse', h=1.08, dress='robe', cloth='stone-cloth-violet'))
    pair(place(-2.9, 0.14, 109.6, 60), fig('child', C.WAVE, dress='tunic', cloth='stone-cloth-cream', h=1.08), fig('mouse-child', C.WAVE, species='mouse', h=0.66, dress='tunic', cloth='stone-cloth-red'))
    put(fig('mouse-father', C.STAND, species='mouse', h=1.12, dress='tunic', cloth='stone-cloth-brown', apron='stone-cloth-cream'), place(-3.7, 0.14, 109.0, 80), 'night')

    # ---- 9 the garden: gardener, a cat on the wall / hedgehog gardener, a pocket drake
    pair(at('garden', 'gardener'), fig('gardener', C.WATER, hold_r=jar(), dress='tunic', cloth='stone-cloth-green', hat='straw', skin='b'),
         fig('hedgehog-gardener', C.WATER, hold_r=jar(), species='hedgehog', h=1.3, bulk=1.2, dress='tunic', cloth='stone-cloth-green', hat='straw'))
    Mg = Mof('garden')
    pair(Mg @ place(-9.75, 2.96, -4.2, 250), C.quadruped('wall-cat', 'cat', 'stone-fur-fox').pose(C.Q_SIT), C.dragon('pocket-drake', 0.2, 'stone-scale-teal').pose(C.D_PERCH))

    # ---- 10 the dovecote: courier / crow postmaster; pigeons on the roof / bats about it
    pair(at('dovecote', 'keeper'), fig('courier', C.TALK, hold_l=satchel(), dress='tunic', cloth='stone-cloth-blue', cloak='stone-cloth-brown', skin='b'),
         fig('crow-postmaster', C.TALK, hold_l=satchel(), species='crow', dress='robe', cloth='stone-cloth-blue', cloak='stone-cloth-violet'))
    pig = [C.bird('pigeon%d' % k, 'pigeon').pose(p) for k, p in enumerate((C.B_PERCH, C.B_PECK))]
    bat = C.bird('bat', 'bat').pose(C.b_fly(26))
    for k in range(7):
        put(pig[k % 2], at('dovecote', 'perch%d' % k, dyaw=(k * 67) % 90 - 45), 'day')
    Md = Mof('dovecote')
    for k in range(9):
        a = TAU * k / 9 + 0.3
        put(bat, Md @ place(4.0 * math.sin(a) + (k % 3 - 1), 12.5 + 1.2 * (k % 4), 4.0 * math.cos(a), math.degrees(a) + 90, 1.3), 'night')

    # ---- the company
    # fountain rim: lyre player / frog bard
    for name, only, kw in (('lyre-player', 'day', dict(dress='seated', cloth='stone-cloth-violet', age='long', h=1.66)), ('frog-bard', 'night', dict(species='frog', h=1.35, bulk=1.2, dress='seated', cloth='stone-cloth-red'))):
        put(fig(name, C.LYRE, hold_l=lyre(), **kw), place(2.62, seat_lift(1.2, kw['h']), 55 + 2.5, 46), only)
    # piazza floor: sixteen wisps. By Office hours the pigeons, which walk and fly: forecourt.py pigeon()
    rr = tkit.rng('flock')
    for k in range(22 + 11):                                         # what the pigeons that stood here drew of it, so that every wisp is where it was
        rr.random()
    wisps, motes = tkit.Model('wisps'), []
    for k in range(16):
        a, d = rr.random() * TAU, 0.6 + 3.6 * rr.random()
        p = (9.5 + d * math.sin(a), 0.4 + 2.0 * rr.random(), 59.0 + d * math.cos(a))
        motes.append(place(*p) @ np.diag([0.028 + 0.02 * rr.random()] * 3 + [1.0]))
        if k % 3 == 0:
            wisps.light(p, 'lit-wisp', 30.0, 0.1, 'night')
    wisps.add('lit-wisp', tkit.scatter(geo(ball(1.0, (0, 0, 0), 1)), motes), 'night')      # laid, not built in: batch.js draws a laid one as a soft light adrift
    put(wisps, np.eye(4), 'night')
    # the cardo: cart, its beast and driver
    Mc = Mof('cart')
    pair(Mc @ place(0, 0, 3.1, 0), C.quadruped('donkey', 'donkey', 'stone-fur-grey').pose(C.Q_PULL), C.quadruped('pack-lizard', 'lizard', 'stone-fur-green', 0.9).pose(C.Q_PULL))
    pair(Mc @ place(-1.5, 0, 2.4, 0), fig('driver-d', C.WALK, hold_r=staff(1.2), dress='tunic', cloth='stone-cloth-brown', cloak='stone-cloth-brown', hat='hood'),
         fig('driver-n', C.WALK, hold_r=staff(1.2), species='cat', h=1.55, dress='robe', cloth='stone-cloth-violet', eyes_lit=True))
    # the cardo: two children and a hoop / two mice and a wisp
    pair(place(-0.9, 0.04, 105.6, 150), fig('hoop-child', C.RUN, dress='tunic', cloth='stone-cloth-ochre', h=1.14, skin='b'), fig('wisp-mouse', C.RUN, species='mouse', h=0.82, dress='tunic', cloth='stone-cloth-red'))
    pair(place(1.6, 0.04, 102.2, 200), fig('wave-child', C.WAVE, dress='tunic', cloth='stone-cloth-cream', h=1.2), fig('wave-mouse', C.WAVE, species='mouse', h=0.86, dress='tunic', cloth='stone-cloth-blue'))
    toy = tkit.Model('hoop')
    hoop = lathe([(0.42, -0.012), (0.45, -0.012), (0.45, 0.012), (0.42, 0.012)], 24)
    turn(hoop, 'z', 90)
    toy.add('stone-timber', move(hoop, 0, 0.47, 0), 'day')
    toy.add('lit-wisp', ball(0.13, (0, 0.9, 0), 2), 'night')
    toy.light((0, 0.9, 0), 'lit-wisp', 90.0, 0.13, 'night')
    put(toy, place(-0.2, 0.05, 107.0, 20))
    # the bakery: baker with a peel / bear baker
    pair(at('oven', 'baker'), fig('baker', C.STAFF, hold_r=peel(), dress='tunic', cloth='stone-cloth-cream', apron='stone-cloth-cream', hat='cap', bulk=1.1),
         fig('bear-baker', C.STAFF, hold_r=peel(), species='bear', h=1.9, bulk=1.4, dress='tunic', cloth='stone-cloth-cream', apron='stone-cloth-cream', hat='cap'))
    # the gate: two legionaries / two dragon-kin
    for side in 'lr':
        pair(at('gate', 'guard-' + side), fig('legionary-' + side, C.GUARD, hold_r=spear(), hold_l=shield(), dress='tunic', cloth='stone-cloth-red', armour=True, hat='helmet'),
             fig('kin-' + side, C.GUARD, hold_r=spear(), hold_l=shield(), species='kin', h=1.88, bulk=1.15, dress='tunic', cloth='stone-cloth-red', armour=True, eyes_lit=True))
    # the stalls: seller and customer
    stalls = ((dict(dress='tunic', cloth='stone-cloth-ochre', apron='stone-cloth-brown', skin='b'), dict(species='fox', dress='tunic', cloth='stone-cloth-teal', apron='stone-cloth-cream'), citizen(4), folk(2)),
              (dict(dress='tunic', cloth='stone-cloth-brown', hat='straw'), dict(species='badger', bulk=1.2, dress='tunic', cloth='stone-cloth-green'), citizen(2), folk(4)),
              (dict(dress='robe', cloth='stone-cloth-blue', age='long', h=1.62), dict(species='raccoon', h=1.5, dress='robe', cloth='stone-cloth-violet'), citizen(5), folk(6)))
    for k, (sd, sn, cd, cn) in enumerate(stalls):
        pair(at('stall%d' % k, 'seller'), fig('seller-d%d' % k, C.TALK, **sd), fig('seller-n%d' % k, C.TALK, **sn))
        pair(at('stall%d' % k, 'customer'), fig('buyer-d%d' % k, C.HOLD, **cd), fig('buyer-n%d' % k, C.HOLD, **cn))
    # townspeople about the piazza, in pairs talking and alone walking
    walkers = ((-9.6, 40.6, 120, C.TALK, 0, 0), (-8.2, 41.3, 290, C.STAND, 1, 1), (6.4, 47.2, 200, C.TALK, 5, 5), (7.4, 46.0, 30, C.STAND, 2, 2), (12.0, 40.0, 250, C.WALK, 6, 3),
               (-18.5, 71.0, 40, C.WALK, 3, 7), (16.5, 52.0, 300, C.WALK, 7, 6), (3.2, 36.2, 180, C.STAND, 0, 4), (-5.0, 84.0, 20, C.WALK, 4, 1), (3.4, 93.0, 170, C.WALK, 1, 5),
               (-3.3, 126.0, 10, C.TALK, 2, 2), (3.3, 133.5, 200, C.STAND, 6, 0))
    for k, (x, z, yaw, p, dk, nk) in enumerate(walkers):
        y = 0.14 if (z > 80 and 2.5 < abs(x) < 4.3) else 0.0
        pair(place(x, y, z, yaw), fig('town-d%d' % k, p, **citizen(dk)), fig('town-n%d' % k, p, **folk(nk)))

    # ---- the companion: the dog, and the wyrmling in its place. Three spots, one a board.
    dog_wait, dog_look, dog_lead = [C.quadruped('dog-' + n, 'dog', 'stone-fur-tan').pose(p) for n, p in (('wait', C.Q_SIT), ('look', C.Q_STAND), ('lead', C.Q_LOOK_BACK))]
    wy_wait, wy_look, wy_lead = [C.dragon('wyrmling-' + n, 0.42).pose(p) for n, p in (('wait', C.D_STAND), ('look', C.D_ALERT), ('lead', C.D_LOOK_BACK))]
    pair(place(-0.95, 0, 34.5, 160), dog_wait, wy_wait, 'companion-steps')
    pair(place(-0.3, 0, 36.0, 302), dog_look, wy_look, 'companion-13')
    pair(place(1.4, 0.03, 94.4, 0), dog_lead, wy_lead, 'companion-18')

    # ---- the sky: eagle / great dragon
    Mr = Mof('rotunda')
    eagle = C.bird('eagle', 'eagle', 1.5)
    great = C.dragon('great-dragon', 6.8, 'stone-scale-red', 'stone-scale-gold')
    x, y, z, yaw = layout.where('rotunda', 'apex')
    put(eagle.pose(C.B_PERCH), place(x, y, z, 10), 'day', 'sky-perch')
    x, y, z, yaw = layout.where('rotunda', 'dome')
    put(great.pose(C.D_LOOM), getattr(great, 'stands', place(0.0, 13.85, 15.6, 3)), 'night', 'sky-perch')      # on the block behind the pediment, neck up over it; the site's own (polish/temple.py) says where it stands
    put(eagle.pose(C.b_fly(14)), place(0.6, 10.4, 43.6, 150) @ tkit.rot('z', 14), 'day', 'sky-fly')
    put(great.pose(C.D_FLY), place(4.0, 31.0, 21.0, 205) @ tkit.rot('z', -12), 'night', 'sky-fly')
    put(eagle.pose(C.b_fly(10)), place(0.7, 21.0, -0.5, 70), 'day', 'sky-oculus')
    put(great.pose(C.D_FLY), place(1.5, 31.0, -1.0, 70), 'night', 'sky-oculus')
    # the aqueduct: three roosting drakes
    for k in range(3):
        put(C.dragon('roost%d' % k, 0.5, hides[k]).pose(C.D_PERCH if k != 1 else C.D_SLEEP), at('aqueduct', 'roost%d' % (k + 1 if k < 2 else 4), dyaw=200), 'night')
    return out


DEFAULT = {'companion-steps', 'sky-perch'}
BOARD_TAGS = {
    '13-companion': {'companion-13', 'sky-perch'},
    '18-follow': {'companion-18', 'sky-perch'},
    '09-cardo': {'sky-perch'},
    '14-dome': {'companion-steps', 'sky-perch'},
    '04-look-back': {'companion-steps', 'sky-perch'},
    '01-aerial': {'companion-steps', 'sky-perch'},
    '15-plan': {'companion-steps', 'sky-perch'},
    '19-flight': {'companion-steps', 'sky-fly'},
    '20-oculus': {'sky-oculus'},
}


def visible(board):
    return BOARD_TAGS.get(board, DEFAULT)
