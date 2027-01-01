# Who somebody is, from people/ID/person.json (figure.mjs puts it into the figure's own file), as MakeHuman's targets and their weights.
#   years     how old, 1 to 90                          sex      0 a woman, 1 a man, or "female" and "male"
#   muscle    0 to 1, 0.5 as most have                  weight   0 to 1, 0.5 as most have
#   kin       how much of each: {"caucasian": 1, "african": 0, "asian": 0}; their sum is made one
#   tall      -1 to 1, the build of a short or a tall one, not the height, which the town's bones say
#   fair      0 to 1, MakeHuman's "ideal" proportions   features  {"nose/nose-hump-incr": 0.5, ...}, anything in its targets folder
#   face      how they look when at rest: calm (if nothing is said), smile, amused, stern, tired; or {"mouth-corner-puller": 0.3, ...}, MakeHuman's muscles of the face
#   hands     what their fingers do: the lines above HANDS in body.py
#   feet      "down": flat on the ground, however the town's bones hold them (within 6 cm and 15 degrees), as all have it but the old man; "posed": as the bones have them, for tiptoes
#   rests     what they lean on, for their cloths to fall on: solid.py
#   uneven    metres that the left corner of their mouth is higher than the right, 0 if it is not said: a thousandth or two is somebody's own
#   cost      milliseconds they take to draw at 0.6, 0.9 and 2.2 m (shoot-cost.mjs, then set-cost.mjs): near.js draws two at once only where both have it and it fits
#   targets   instead of all that: the whole list, [[name, weight], ...], as the old man by the fountain has it
#   height    metres, and "fit": false, for him alone, who was made before bodies were fitted to their bones
AGES = ((1, 'baby'), (10, 'child'), (25, 'young'), (90, 'old'))
MANY = ((0.0, 'min'), (0.5, 'average'), (1.0, 'max'))


# A few of MakeHuman's muscles together. Its own face at rest has the brows high in the middle and the mouth's ends down, which looks sad: the inner brow is let down in all of them.
# {}: both sides, left and right.
FACES = {
    'calm': {'mouth-corner-puller': 0.20, 'eyebrows-{}-inner-up': -0.35, 'eye-{}-slit': 0.10},
    'smile': {'mouth-corner-puller': 0.46, 'eyebrows-{}-inner-up': -0.30, 'eye-{}-slit': 0.24, 'mouth-retraction': 0.10},
    'amused': {'mouth-corner-puller': 0.32, 'eyebrows-{}-inner-up': -0.35, 'eyebrows-left-extern-up': 0.35, 'eye-{}-slit': 0.18},
    'stern': {'mouth-corner-puller': 0.10, 'eyebrows-{}-down': 0.40, 'eyebrows-{}-inner-up': -0.30, 'mouth-compression': 0.20},
    'tired': {'mouth-corner-puller': 0.10, 'eyebrows-{}-inner-up': -0.20, 'eye-{}-closure': 0.16},
}
# What makes a child's face one, beyond MakeHuman's own child, all of it at eight and nothing at sixteen. {}: l and r.
YOUNG = {
    'eyes/{}-eye-scale-incr': 1.0, 'cheek/{}-cheek-volume-incr': 0.08, 'eyes/{}-eye-trans-in': 0.45, 'cheek/{}-cheek-bones-decr': 0.45, 'nose/nose-scale-vert-decr': 0.40, 'nose/nose-point-up': 0.35, 'nose/nose-hump-decr': 0.45,
    'nose/nose-scale-depth-decr': 0.25, 'nose/nose-width1-decr': 0.15, 'chin/chin-height-decr': 0.25, 'chin/chin-prominent-decr': 0.05, 'chin/chin-bones-decr': 0.50, 'chin/chin-width-decr': 0.50, 'head/head-oval': 0.25,
    'eyes/{}-eye-corner2-up': 0.35, 'head/head-age-decr': 0.50, 'mouth/mouth-scale-horiz-decr': 0.25, 'forehead/forehead-scale-vert-incr': 0.35, 'neck/neck-scale-horiz-decr': 1.0, 'neck/neck-scale-depth-decr': 0.80,
    'neck/neck-double-decr': 0.60, 'torso/measure-shoulder-dist-decr': 1.0, 'arms/{}-upperarm-shoulder-muscle-decr': 0.80,
}


def both(name, sides):
    return [name.format(s) for s in sides] if '{}' in name else [name]


def childlike(who):
    return min(1.0, max(0.0, (16 - who.get('years', 30)) / 8))


def among(x, stops):
    """x between two of the stops: [(name, how much of it)]."""
    x = min(max(x, stops[0][0]), stops[-1][0])
    for (a, low), (b, high) in zip(stops, stops[1:]):
        if x <= b:
            t = (x - a) / (b - a)
            return [(n, w) for n, w in ((low, 1 - t), (high, t)) if w > 1e-6]


def sex(who):
    s = who.get('sex', 1)
    return {'female': 0.0, 'male': 1.0}.get(s, s)


def targets(who):
    if 'targets' in who:
        return [tuple(t) for t in who['targets']]
    ages, kin = among(who.get('years', 30), AGES), who.get('kin', {'caucasian': 1})
    sexes = [(n, w) for n, w in (('female', 1 - sex(who)), ('male', sex(who))) if w > 1e-6]
    builds = [(f'{m}muscle-{f}weight', a * b) for m, a in among(who.get('muscle', 0.5), MANY) for f, b in among(who.get('weight', 0.5), MANY)]
    out = [(f'macrodetails/{k}-{s}-{a}', v / sum(kin.values()) * p * q) for k, v in kin.items() if v for s, p in sexes for a, q in ages]
    tall, fair = who.get('tall', 0), who.get('fair', 0.5)
    for s, p in sexes:
        for a, q in ages:
            for b, r in builds:
                out.append((f'macrodetails/universal-{s}-{a}-{b}', p * q * r))
                if tall:
                    out.append((f'macrodetails/height/{s}-{a}-{b}-{"max" if tall > 0 else "min"}height', p * q * r * abs(tall)))
                if fair and a != 'baby':
                    out.append((f'macrodetails/proportions/{s}-{a}-{b}-idealproportions', p * q * r * fair))
    young = childlike(who)
    out += [(n, w * young) for k, w in YOUNG.items() for n in both(k, 'lr') if young]
    face = who.get('face', 'calm')
    face = FACES[face] if isinstance(face, str) else face
    out += [(f'expression/units/{k}/{n}', w * v / sum(kin.values())) for k, v in kin.items() if v for m, w in face.items() for n in both(m, ('left', 'right'))]
    return out + list(who.get('features', {}).items())


def lined(who):
    """How far their skin has gone from a child's, 0, and a grown one's, 1, to an old one's, 2."""
    y = who.get('years', 30)
    return min(1.0, max(0.0, (y - 8) / 12)) + min(1.0, max(0.0, (y - 32) / 36))
