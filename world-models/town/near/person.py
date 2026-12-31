# Who somebody is, from people/ID/person.json (figure.mjs puts it into the figure's own file), as MakeHuman's targets and their weights.
#   years     how old, 1 to 90                          sex      0 a woman, 1 a man, or "female" and "male"
#   muscle    0 to 1, 0.5 as most have                  weight   0 to 1, 0.5 as most have
#   kin       how much of each: {"caucasian": 1, "african": 0, "asian": 0}; their sum is made one
#   tall      -1 to 1, the build of a short or a tall one, not the height, which the town's bones say
#   fair      0 to 1, MakeHuman's "ideal" proportions   features  {"nose/nose-hump-incr": 0.5, ...}, anything in its targets folder
#   targets   instead of all that: the whole list, [[name, weight], ...], as the old man by the fountain has it
#   height    metres, and "fit": false, for him alone, who was made before bodies were fitted to their bones
AGES = ((1, 'baby'), (10, 'child'), (25, 'young'), (90, 'old'))
MANY = ((0.0, 'min'), (0.5, 'average'), (1.0, 'max'))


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
    return out + list(who.get('features', {}).items())


def lined(who):
    """How far their skin has gone from a child's, 0, and a grown one's, 1, to an old one's, 2."""
    y = who.get('years', 30)
    return min(1.0, max(0.0, (y - 8) / 12)) + min(1.0, max(0.0, (y - 32) / 36))
