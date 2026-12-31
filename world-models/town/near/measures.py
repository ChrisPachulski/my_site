# What somebody's tunic and mantle are cut to. Taken from their own joints, as they stand in their pose; whatever person.json says under "clothes" goes before that.
#   "clothes": {"size": 1, "broad": 1, "tunic": {"long": 1.40, ...}, "mantle": {"wide": 1.30, ...}}      metres on them, not on a grown man
# The old man's were found by hand and are written out in his person.json: everybody else's are his, at their size.
SHOULDER, HIP, NECK, ACROSS = 1.4615, 0.973, 1.5683, 0.1947  # where the old man has these: how high, and how far from his middle
# how high the mantle's upper edge is on him, by degrees round from the front by the left
EDGE = [(64, 1.40), (72, 1.46), (84, 1.525), (100, 1.545), (118, 1.50), (140, 1.41), (165, 1.33), (190, 1.26), (225, 1.15), (270, 1.075), (320, 1.050), (360, 1.055), (380, 1.075)]


def measures(person, J):
    """(size, broad, tunic, mantle). J: where their joints are, metres, y up."""
    said = person.get('clothes', {})
    shoulder = (J['upperarm01.L'][1] + J['upperarm01.R'][1]) / 2
    hip = (J['upperleg01.L'][1] + J['upperleg01.R'][1]) / 2
    size = said.get('size', shoulder / SHOULDER)
    broad = said.get('broad', abs(J['upperarm01.L'][0] - J['upperarm01.R'][0]) / 2 / ACROSS)
    most = min(size, 1.0)                                    # the cloths' sheet (shape.py) has room for his and no wider

    def on(y):
        """A height on the old man, on them."""
        return hip + (y - HIP) * (shoulder - hip) / (SHOULDER - HIP)
    # to the sleeves' ends: 3 cm past the elbow as they hold their arms out; if it is more, the forearm begins through the cloth and stays there
    arm = sum((a - b) ** 2 for a, b in zip(J['lowerarm01.L'], J['upperarm01.L'])) ** 0.5
    sleeve = min(0.515 * most, ACROSS * broad + arm + 0.033 * size)
    # half its width; how deep the sleeves are; how long it is; half the slit for the head
    tunic = dict(half=min(0.490 * most, sleeve - 0.025), sleeve=sleeve, deep=0.28 * most, long=1.40 * most, slit=0.170 * most)
    # the thread the belt lies on, down from the shoulder, and how high that is on them
    tunic |= dict(belt=0.600 * most, at=on(1.085))
    # the pit of the throat, higher than the old man's, whose tunic has sagged, and the nape; where the slit's ends come to lie, from their middle
    tunic |= dict(throat=J['neck01'][1] - 0.150 * size, nape=J['neck01'][1] - (NECK - 1.500) * size, neck=0.088 * broad)
    # metres of it from edge to edge; from the body to the forearm's top, and down the other side; how high its lower edge is; how deep the gathers are, in how many folds
    mantle = dict(wide=1.30 * most, over=0.50 * size, hang=0.52 * most, hem=0.36 * size, rope=0.15 * size, pleats=4, edge=[(d, on(y)) for d, y in EDGE])
    for mine, name in ((tunic, 'tunic'), (mantle, 'mantle')):
        theirs = said.get(name, {})
        odd = set(theirs) - set(mine)
        if odd:
            raise SystemExit(f'person.json: clothes.{name} has no {sorted(odd)}')
        mine.update(theirs)
    if tunic['sleeve'] > 0.516 or tunic['long'] > 1.401 or mantle['wide'] > 1.301:
        raise SystemExit('the cloths do not fit on their sheet: sleeve 0.515, long 1.40 and wide 1.30 at most')
    return size, broad, tunic, mantle
