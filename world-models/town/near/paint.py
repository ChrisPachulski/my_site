# The two sheets he is painted on, and his hair.
#   blender --background --factory-startup --python paint.py -- MAKEHUMAN SKIN.png BODY.npz SHAPE.npz OUT      for others than the old man SKIN.png is the folder of MakeHuman's skins
# Writes OUT/cloth.png, cloth-n.png (where it leans: red and green; how open it lies: blue), skin.png, skin-n.png (the same, blue: how it shines), and OUT/dressed.npz for pack.py.
# SKIN.png: MakeHuman's old_lightskinned_male_diffuse.png (CC0), on its own body's sheet.
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import bpy                                                   # noqa: E402
import numpy as np                                           # noqa: E402
from scipy import ndimage as nd                              # noqa: E402

import wear                                                  # noqa: E402
from shape import DROP, SHEET, SIDE, TUNIC_AT, own           # noqa: E402
from wear import smooth, unit                                # noqa: E402

PX = 2048                                                    # the cloths' sheet across, and his skin's
SKIN_PX = 2048
Q = np.random.default_rng(21)


def saved(A, path):
    h, w = A.shape[:2]
    im = bpy.data.images.new('x', w, h, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    P = np.ones((h, w, 4), np.float32)
    P[..., :3] = np.clip(A[::-1], 0, 1)
    im.pixels.foreach_set(P.ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()


def opened(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    P = np.empty(im.size[0] * im.size[1] * im.channels, np.float32)
    im.pixels.foreach_get(P)
    return P.reshape(im.size[1], im.size[0], im.channels)[::-1, :, :3].astype(float)


def rgb(s):
    return np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def grain(shape, *sizes, seed=0):
    """Soft noise about nought, of these sizes in texels (one, or down and across)."""
    q = np.random.default_rng(seed)
    out = np.zeros(shape)
    for s in sizes:
        n = nd.gaussian_filter(q.standard_normal(shape), s, mode='wrap')
        out += n / n.std()
    return out / len(sizes) ** 0.5


def laid(uv, T, w, h, corner):
    """Every texel's triangle and its weights there, a little past the edges."""
    G, B = np.full((h, w), -1), np.zeros((h, w, 3))
    for i, t in enumerate(uv[T] * [w, h]):
        lo, hi = np.floor(t.min(0) - 2).astype(int), np.ceil(t.max(0) + 2).astype(int)
        lo, hi = lo.clip(0, [w - 1, h - 1]), hi.clip(0, [w - 1, h - 1])
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + 0.5, np.arange(lo[1], hi[1] + 1) + 0.5)
        a, b = t[1] - t[0], t[2] - t[0]
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-9:
            continue
        u, v = ((X - t[0, 0]) * b[1] - (Y - t[0, 1]) * b[0]) / det, ((Y - t[0, 1]) * a[0] - (X - t[0, 0]) * a[1]) / det
        k = np.stack([1 - u - v, u, v], -1)
        m = k.min(-1)
        ok = m > -corner / max(1.0, math.sqrt(abs(det)))
        yy, xx = Y.astype(int)[ok], X.astype(int)[ok]
        new = (G[yy, xx] < 0) | (m[ok] >= 0)
        G[yy[new], xx[new]], B[yy[new], xx[new]] = i, k[ok][new]
    return G, B


def frames(V, N, uv, T, g):
    """Along and down the sheet as the site's shader finds them from the picture's own places (three's getTangentFrame), at texels of triangles g."""
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    d1, d2 = uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]
    a, b = np.cross(e2[g], N), np.cross(N, e1[g])
    t, s = a * d1[g][:, :1] + b * d2[g][:, :1], a * d1[g][:, 1:] + b * d2[g][:, 1:]
    k = np.sqrt(np.maximum((t * t).sum(1), (s * s).sum(1)))[:, None] + 1e-20
    return t / k, s / k


def spread(M, on, times):
    on = on.copy()
    for _ in range(times):
        for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            to = np.roll(on, s, a) & ~on
            M[to] = np.roll(M, s, a)[to]
            on |= to
    return M


def braid(shape, along, across, wide, cream, dark, gold):
    """A band woven on tablets: running lozenges between two cords. along, across: metres."""
    x = np.clip(across / wide, 0, 1)
    p = along / (wide * 0.62)
    q = np.abs(p - np.floor(p) - 0.5) * 2
    d = np.abs(x - 0.5) * 2
    c = np.where((d < 0.66)[..., None], dark, cream)
    ring = d / 0.60 + q
    c = np.where((ring < 1.0)[..., None], gold, c)
    c = np.where((ring < 0.62)[..., None], dark, c)
    c = np.where((ring < 0.30)[..., None], cream, c)
    twill = (np.floor(along / 0.0016) + np.floor(across / 0.0016)) % 2
    c = c * (0.93 + 0.10 * twill[..., None])
    cord = np.maximum(np.exp(-((d - 0.70) / 0.05) ** 2), np.exp(-((d - 0.97) / 0.06) ** 2))
    return c * (1 - 0.35 * cord[..., None]), 0.0007 * (d < 0.68) + 0.0005 * (0.5 + 0.5 * np.cos(2 * math.pi * p)) * (ring < 1)


def used(base, a, b, long, side, slit, stripe, cloud, fine, his=True, seed=0):
    """What years have done to his tunic: base with it, and the relief of it. a, b: metres from the middle and down from the shoulder; side 0 is the front. his: with the stain and the darn that are the old
    man's; seed: whose creases."""
    q, ends = np.random.default_rng(40 + side + seed), long
    up = np.zeros(a.shape)
    # small sharp creases lying every way over the big folds, more of them below the belt
    for _ in range(230):
        x, y = q.uniform(-0.48, 0.48), 1.38 * q.uniform(0, 1) ** 0.75
        way, long, tall, bow = q.uniform(0, math.pi), q.uniform(0.03, 0.13), q.uniform(0.0008, 0.0024), q.uniform(-1.5, 1.5)
        near = (np.abs(a - x) < long) & (np.abs(b - y) < long)
        u, v = a[near] - x, b[near] - y
        along, off = u * math.cos(way) + v * math.sin(way), v * math.cos(way) - u * math.sin(way)
        off = off - bow * along ** 2
        up[near] += tall * np.exp(-np.abs(off) / 0.0038) * smooth(np.abs(along) / long, 1.0, 0.35)
    # the lines it was folded along in the chest
    for d in (b - 0.36, b - 0.98, a + 0.012):
        line = np.exp(-np.abs(d + 0.0012 * fine) / 0.0036) * smooth(cloud, -1.6, 0.2)
        up += 0.0020 * line
        base = base * (1 - 0.05 * line[..., None])
    # what skin leaves: round the neck, under the arms, a little down the middle of the front
    neck = np.exp(-(slit / 0.022) ** 2) * (0.7 + 0.3 * smooth(fine, -1, 1))
    pit = np.hypot((np.abs(a) - 0.455) / 0.075, (b - 0.285) / 0.085) + 0.10 * cloud + 0.05 * fine
    middle = np.exp(-(a / 0.10) ** 2) * smooth(b, 0.05, 0.20) * smooth(b, 0.62, 0.35) * (side == 0) * smooth(cloud, -0.8, 1.2)
    grey = 0.17 * neck + 0.13 * smooth(pit, 1.0, 0.5) + 0.05 * middle
    base = base * (1 - grey[..., None] * [0.75, 1.0, 1.45])
    base = base * (1 - 0.10 * np.exp(-((pit - 1.0) / 0.07) ** 2)[..., None] * [0.6, 1.0, 1.7])
    # one old stain nobody could wash out and two faint drips: clouds with a darker rim
    for on, x, y, size, much in ((0, -0.085, 0.43, 0.031, 0.9), (0, -0.030, 0.475, 0.012, 0.8), (0, 0.235, 1.18, 0.034, 0.8), (1, 0.12, 1.10, 0.045, 0.7)):
        if on == side and his:
            d = np.hypot(a - x, (b - y) * 0.85) / size + 0.16 * cloud + 0.10 * fine
            spot = 0.07 * smooth(d, 1.02, 0.80) + 0.13 * np.exp(-((d - 0.95) / 0.09) ** 2)
            base = base * (1 - much * spot[..., None] * [0.6, 1.0, 1.7])
    # where the dyed wool has gone from a stripe the bare threads show
    gone = smooth(grain(a.shape, (0.9, 6), seed=50 + side) + 0.4 * cloud, 1.9, 2.6) * stripe * (0.25 + 0.75 * smooth(np.abs(b - 0.62), 0.16, 0.05) + 0.75 * smooth(b, 1.15, 1.36)).clip(0, 1)
    base = base * (1 - 0.6 * gone[..., None]) + rgb('#85786a') * 0.6 * gone[..., None]
    # a darn on the breast: somebody's careful small square, in wool that did not quite match
    if side == 0 and his:
        u, v = a + 0.135, b - 0.335
        u, v = u + 0.12 * v, v - 0.12 * u
        rag = 0.0030 * np.sin(v * 2100) * np.sin(v * 700 + 1)      # each stitch goes as far into the good cloth as it likes
        own = smooth(np.maximum((np.abs(u) + rag) / 0.014, np.abs(v) / 0.010) + 0.07 * fine, 1.15, 0.75)
        weft = 0.5 + 0.5 * np.cos(2 * math.pi * v / 0.0040)
        base = base * (1 - own[..., None]) + rgb('#b5ab95') * (0.80 + 0.22 * weft)[..., None] * own[..., None]
        up += own * (0.0006 + 0.0007 * weft)
        pull = np.exp(-(v / 0.004) ** 2) * smooth(np.abs(u), 0.045, 0.014) * smooth(np.abs(u), 0.010, 0.016)
        up += 0.0010 * pull
    foot = (long if his else ends) - b + 0.012 * cloud + 0.008 * fine
    soil = 0.42 * smooth(foot, 0.105, 0.0) + 0.22 * smooth(foot, 0.022, 0.004)
    base = base * (1 - (soil * (1 - 0.65 * stripe))[..., None]) + rgb('#7d6a50') * (soil * (1 - 0.65 * stripe))[..., None]
    return base, up


def cloths(s):
    w, h = PX, round(PX * SHEET[1] / SHEET[0])
    k = PX / SHEET[0]                                         # texels a metre
    Y, X = np.mgrid[0:h, 0:w]
    x, y = (X + 0.5) / k, (Y + 0.5) / k
    col, high, sky, on = np.zeros((h, w, 3)), np.zeros((h, w)), np.ones((h, w)), np.zeros((h, w), bool)
    lean = np.zeros((h, w, 3))
    wide = np.zeros((h, w, 3))                                # which way the pattern's x goes, and its y
    down = np.zeros((h, w, 3))
    cloud, fine = grain((h, w), 90, 40, seed=1), grain((h, w), 11, 5, seed=2)
    pick, end_ = grain((h, w), (1.6, 60), seed=3), grain((h, w), (60, 1.6), seed=4)      # a pick or an end of thicker or paler yarn

    def fields(P, N, S, u, v):
        """The fallen cloth's place, facing and openness at rows u and columns v of its corners."""
        at = [np.stack([nd.map_coordinates(A[..., c], [u, v], order=1, mode='nearest') for c in range(3)], -1) for A in (P, N)]
        return (*at, nd.map_coordinates(S, [u, v], order=1, mode='nearest'))

    room = float(s['room'])                                   # metres of cloth to a metre of sheet
    # -- the mantle: rust, dyed in the piece, a band along both its long edges, the short ones turned over and sewn
    if 'M' in s:
        P, N, S = s['M'][s['idm']], s['NM'][s['idm']], s['sm'][s['idm']]
        hm = float(s['hm'])
        nu, nv = np.array(P.shape[:2]) - 1
        mx, my = nu * hm, nv * hm
        r = (slice(0, math.ceil((my / room + 0.02) * k)), slice(0, math.ceil((mx / room + 0.02) * k)))
        a, b = (x[r] - 0.01) * room, (y[r] - 0.01) * room                          # along it, across it
        p, n, o = fields(P, N, S, a / hm, b / hm)
        du, dv = np.gradient(P, hm, axis=0), np.gradient(P, hm, axis=1)
        wide[r], down[r] = [np.stack([nd.map_coordinates(A[..., c], [a / hm, b / hm], order=1, mode='nearest') for c in range(3)], -1) for A in (du, dv)]
        lean[r], sky[r], on[r] = unit(n), o, True
        # madder on brown fleece: deep and uneven, in clouds and in bars across, redder where it is thin or rubbed
        bar = nd.gaussian_filter1d(np.random.default_rng(15).standard_normal(p.shape[1]), 2.2)[None] * (0.5 + 0.5 * smooth(fine[r], -1, 1))
        base = np.broadcast_to(rgb('#4c2b23'), p.shape).copy()
        base *= (1 + 0.085 * cloud[r] + 0.045 * fine[r] + 0.050 * bar / 0.36 + 0.018 * pick[r])[..., None]
        base = base * (1 - 0.10 * smooth(cloud[r], 0.2, 1.6)[..., None] * [0.4, 1.0, 1.3])
        sun = smooth(unit(n)[..., 1], 0.10, 0.85) * smooth(p[..., 1], 0.95, 1.40)      # where the sun has lain on it for years
        crest = smooth(o, 0.62, 0.98)
        fade = np.clip(0.60 * sun + 0.30 * crest * smooth(fine[r] + 0.5 * cloud[r], -0.6, 1.4), 0, 1)[..., None]
        base = base * (1 - fade) + (base * 0.62 + rgb('#7d4231') * 0.30) * fade
        edge, e = np.minimum(b, my - b), np.minimum(a, mx - a)
        # a raised line a few fingers inside its long edges, and across each short end two plain stripes
        line = np.exp(-((edge - 0.045) / 0.0022) ** 2)
        high[r] += 0.0009 * line
        base *= 1 - 0.20 * line[..., None]
        for at in (0.052, 0.070):
            wool = smooth(np.abs(e - at) + 0.0004 * fine[r], 0.0036, 0.0024)
            base = base * (1 - wool[..., None]) + rgb('#241517') * (1 + 0.10 * fine[r])[..., None] * wool[..., None]
            high[r] += 0.0005 * wool
        # all round it ends in a cord of its own threads
        rim = np.minimum(edge, e)
        turn = np.where(edge < e, a, b) / 0.0075 + rim / 0.006
        rope = smooth(rim, 0.0062, 0.0050) * np.sqrt(np.clip(1 - ((rim - 0.0031) / 0.0031) ** 2, 0, 1))
        high[r] += rope * (0.0016 + 0.0006 * np.cos(2 * math.pi * turn))
        base *= (1 + 0.07 * rope * np.cos(2 * math.pi * turn) - 0.22 * np.exp(-((rim - 0.0070) / 0.0014) ** 2))[..., None]
        # worn: its cords and the line inside them rubbed pale, thin places where it slides on his hip and his arm, and lint
        rub = smooth(rim, 0.020, 0.002) * smooth(fine[r] + 0.6 * cloud[r], -0.4, 1.3) + 0.6 * smooth(rim, 0.075, 0.0) * smooth(fine[r], 0.9, 2.0)
        thin_ = smooth(grain(p.shape[:2], (16, 26), seed=61) + 0.5 * crest, 1.35, 2.3)
        pale = np.clip(0.75 * rub + 0.30 * thin_, 0, 0.75)[..., None]
        base = base * (1 - pale) + rgb('#96593f') * pale
        lint = nd.gaussian_filter(smooth(grain(p.shape[:2], (0.8, 1.6), seed=62), 3.1, 3.7), 0.9)
        base = base * (1 - 0.55 * lint[..., None]) + rgb('#b09a80') * 0.55 * lint[..., None]
        dust = smooth(p[..., 1], 0.62, 0.30) * (0.30 + 0.70 * smooth(fine[r] + 0.8 * cloud[r], -1.0, 1.4)) * (0.55 + 0.45 * crest)
        base = base * (1 - 0.42 * dust[..., None]) + rgb('#8a6e54') * 0.42 * dust[..., None]
        col[r] = base

    # -- the tunic: the wool's own cream, a narrow band at the hem, the sleeves and the neck
    ids, H = s['ids'], float(s['h'])
    XX, NX, SX = s['X'], s['NX'], s['sx']
    cut, nx = json.loads(str(s['cut'])), int(s['nx'])
    who = json.loads(str(s['person'])) if 'person' in s else {'targets': []}
    his, says = 'targets' in who, who.get('clothes', {})
    seed = 0 if his else 100 + sum(str(s['who']).encode())
    wool, striped = rgb(says.get('wool', '#b9ae92')), says.get('stripes', True)
    HALF, SLEEVE, DEEP, SLIT = (cut[k] for k in ('half', 'sleeve', 'deep', 'slit'))      # noqa: N806
    for side in (0, 1):
        I = ids[side]                                        # noqa: E741
        ok = I >= 0
        far = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        J = I[far[0], far[1]]                                 # noqa: N806    past its edge, the edge's own
        P, N, S = XX[J], NX[J], SX[J]
        c, t = TUNIC_AT[side]
        r = (slice(int((t - 0.008) * k), min(h, math.ceil((t + (len(I) - 1) * H / room + 0.012) * k))), slice(max(0, int((c - SLEEVE / room - 0.002) * k)), math.ceil((c + SLEEVE / room + 0.002) * k)))
        g = 1 if side == 0 else -1
        a, b = (x[r] - c) * g * room, (y[r] - t) * room
        i, j = b / H, a / H + nx
        p, n, o = fields(P, N, S, i, j)
        dy, dx = np.gradient(P, H, axis=0), np.gradient(P, H, axis=1) * g
        wide[r], down[r] = [np.stack([nd.map_coordinates(A[..., q], [i, j], order=1, mode='nearest') for q in range(3)], -1) for A in (dx, dy)]
        lean[r], sky[r], on[r] = unit(n), o, True
        long = (len(I) - 1) * H
        # undyed wool, off-white, no two hanks quite alike: the bars of them run straight across
        bar = nd.gaussian_filter1d(np.random.default_rng(5 + side + seed).standard_normal(p.shape[0]), 1.6)[:, None] * (0.6 + 0.4 * smooth(cloud[r], -1.2, 0.6))
        base = np.broadcast_to(wool, p.shape).copy()
        base *= (1 + 0.030 * cloud[r] + 0.020 * fine[r] + 0.013 * bar / 0.42 + 0.016 * pick[r] + 0.014 * end_[r])[..., None]
        base *= 1 - 0.035 * smooth(cloud[r], 0.3, 1.7)[..., None] * [0.5, 0.9, 1.5]
        end = np.where(b < DEEP + 0.005, SLEEVE - np.abs(a), 9)
        low = long - b
        # two stripes from the shoulders down, before and behind, woven in: the dyed wool beaten up until it hides the other thread, so it is ribbed across
        his_a, his_b = a / (HALF / 0.490), b / (cut['long'] / 1.40)      # where that is on the old man's
        off = np.abs(np.abs(a) - 0.187 * (HALF / 0.490) - 0.0006 * np.sin(b * 31) - 0.0005 * fine[r])
        stripe = smooth(off + 0.0007 * end_[r] + 0.0003 * fine[r], 0.0146, 0.0112) * bool(striped)      # its edge is lost over two threads, some reaching further than others
        rib = 0.5 + 0.5 * np.cos(2 * math.pi * b / 0.0034)
        dye = rgb(striped if isinstance(striped, str) else '#6b3d31') * (1 + 0.12 * fine[r] + 0.13 * cloud[r] + 0.12 * bar / 0.42 + 0.14 * (rib - 0.5))[..., None]
        lit = smooth(unit(n)[..., 1], 0.10, 0.85) * smooth(p[..., 1], 0.95, 1.40)      # where the sun has lain on it for years
        worn_ = np.clip(0.10 + 0.24 * lit + 0.16 * smooth(o, 0.55, 0.95) + 0.10 * smooth(fine[r] + cloud[r], 0.2, 2.0), 0, 0.5)      # paler where the sun lies and where it is rubbed, and the white thread comes through
        dye = dye * (1 - worn_[..., None]) + base * [0.80, 0.66, 0.62] * worn_[..., None]
        base = base * (1 - stripe[..., None]) + dye * stripe[..., None]
        high[r] += stripe * (0.00012 + 0.00012 * rib)
        guide = (np.exp(-((off - 0.0165) / 0.0011) ** 2) + 0.7 * np.exp(-((off - 0.0200) / 0.0011) ** 2)) * bool(striped)      # heavier ends beside it
        high[r] += 0.00060 * guide
        base *= (1 - 0.09 * guide)[..., None]
        # every edge is a cord: the cloth's own threads twisted together over it
        slit = np.hypot(np.maximum(np.abs(a) - SLIT, 0), b)
        for d, wd in ((slit, 0.0045), (end, 0.0045), (low, 0.0060)):
            t_ = (a if d is not end else b) / 0.0052 + d / 0.0045
            rope = smooth(d, wd, wd * 0.75) * np.sqrt(np.clip(1 - ((d - wd / 2) / (wd / 2)) ** 2, 0, 1))
            high[r] += rope * (0.0008 + 0.0003 * np.cos(2 * math.pi * t_))
            base *= (1 + 0.03 * rope + 0.05 * rope * np.cos(2 * math.pi * t_) - 0.14 * np.exp(-((d - wd) / 0.0012) ** 2))[..., None]
        # a tuck sewn across, and the seam at each side
        tuck = b - 0.545 * (cut['belt'] / 0.600) - 0.0012 * np.sin(a * 23)
        high[r] += 0.0011 * smooth(tuck, 0.0, 0.0015) * smooth(tuck, 0.011, 0.0095)
        base *= 1 - 0.13 * (np.exp(-((tuck - 0.0105) / 0.0013) ** 2) + 0.6 * np.exp(-(tuck / 0.0012) ** 2))[..., None]
        seam = np.where(b > DEEP - 0.005, HALF - np.abs(a), 9)
        high[r] += 0.0010 * smooth(seam, 0.011, 0.008) * (1 + 0.5 * np.sin(b * 2 * math.pi / 0.021 + 2 * fine[r]))
        base *= 1 - 0.16 * (np.exp(-((seam - 0.0095) / 0.0016) ** 2))[..., None]
        dust = smooth(p[..., 1], 0.60, 0.27) * (0.25 + 0.75 * smooth(fine[r] + 0.9 * cloud[r], -1.0, 1.4))
        base = base * (1 - 0.66 * dust[..., None]) + rgb('#8f7a5c') * 0.66 * dust[..., None]
        base, up = used(base, his_a, his_b, 1.40, side, slit, stripe, cloud[r], fine[r], his, seed)
        high[r] += up
        col[r] = base
    # the memory of old creases, and the small unevenness of wool that has been fulled
    m = grain((h, w), (6, 16), seed=6) * 0.5 + grain((h, w), (16, 6), seed=7) * 0.5
    crease = np.exp(-(m / 0.35) ** 2) * smooth(cloud, -0.2, 1.2)
    high += np.where(on, 0.0008 * crease + 0.00016 * grain((h, w), 4, seed=8), 0)

    # -- leather, papyrus, wood, bronze
    def patch(x0, y0, x1, y1):
        y0, y1 = y0 + DROP, y1 + DROP
        r_ = (slice(int(y0 * k), math.ceil(y1 * k)), slice(int(x0 * k), min(w, math.ceil(x1 * k))))
        return r_, x[r_] - x0, y[r_] - y0
    hide = rgb('#4e2e1b')
    r, a, b = patch(SIDE, 1.15, 2.88, 1.89)
    pore = grain(a.shape, 1.1, seed=9)
    worn = grain(a.shape, (3, 14), seed=10)
    col[r] = hide * (1 + 0.10 * pore + 0.14 * worn + 0.16 * cloud[r])[..., None]
    high[r] = 0.00025 * pore
    for y0, y1 in [(1.170, 1.230), (1.245, 1.295), (1.250, 1.278)] + [(1.41 + 0.035 * i, 1.44 + 0.035 * i) for i in range(5)] + [(1.58, 1.608)]:
        r, a, b = patch(SIDE + (0.385 if y0 == 1.250 else 0), y0, 2.88, y1)
        t = b / (y1 - y0)
        d = np.minimum(t, 1 - t)
        rub = smooth(d, 0.16, 0.04) * (0.45 + 0.55 * smooth(worn[:t.shape[0], :t.shape[1]], -0.6, 1.0)) + 0.35 * smooth(grain(t.shape, (2, 22), seed=int(y0 * 1000)), 0.7, 1.8)
        c = hide * (1 + 0.10 * grain(t.shape, 1.0, seed=int(y1 * 1000)) + 0.12 * cloud[r])[..., None]
        c = c * (1 - 0.6 * rub[..., None]) + rgb('#94704c') * 0.6 * rub[..., None]
        dirt = 0.30 * smooth(grain(t.shape, (5, 9), seed=int(y0 * 1000) + 5), 0.3, 1.6)[..., None]
        c = c * (1 - dirt) + rgb('#9c8a70') * dirt
        if y0 < 1.3:                                          # the belt: its own calmer ground
            c = rgb('#5d432f') * (1 + 0.05 * grain(t.shape, 1.0, seed=int(y1 * 1000)) + 0.05 * grain(t.shape, (6, 30), seed=int(y0 * 1000) + 3))[..., None]
            c = c * (1 - 0.6 * dirt) + rgb('#9c8a70') * 0.6 * dirt
            # worn redder in the middle, its edges dark, a line pressed inside each, scratches along it
            c = c * (1 + smooth(d, 0.10, 0.40)[..., None] * [0.20, 0.13, 0.08]) * (1 - 0.38 * smooth(d, 0.12, 0.03))[..., None]
            line = np.exp(-((d - 0.15) / 0.022) ** 2)
            cut = smooth(grain(t.shape, (0.7, 26), seed=int(y0 * 1000) + 7), 1.7, 2.6) * smooth(d, 0.15, 0.25)
            c = c * (1 - 0.42 * line)[..., None] * (1 + 0.55 * cut)[..., None]
            high[r] -= 0.0008 * line + 0.0002 * cut
        if y0 == 1.245:                                       # and the holes in its end, a little pulled
            far = np.hypot(((a + 0.004) % 0.030 - 0.015) / 1.25, (t - 0.5) * 0.050) * (1 + 9 * (a > 0.375))
            hole = smooth(far, 0.0048, 0.0030)
            c = c * (1 - 0.85 * hole - 0.18 * smooth(far, 0.0105, 0.0045) * (1 - hole))[..., None]
            high[r] -= 0.0016 * hole
        col[r] = c
    r, a, b = patch(SIDE, 1.61, 2.88, 1.665)                  # the soles' edges: three thicknesses
    edge = b < 0.031
    layer = np.abs(np.sin((b - 0.003) * math.pi / 0.0095)) ** 0.5
    line = grain(a.shape, (1, 6), seed=12)
    col[r] = rgb('#5d4129') * np.where(edge, 0.55 + 0.50 * layer + 0.12 * line, 0.92 + 0.10 * line)[..., None]
    rub = np.where(edge, 0, smooth(b, 0.040, 0.032))[..., None] * 0.55      # its upper edge, rubbed pale
    col[r] = col[r] * (1 - rub) + rgb('#9a7a56') * rub
    st = np.exp(-((b - 0.045) / 0.0028) ** 2)                  # one row of thread all round, in a groove
    on_ = smooth(np.abs((a / 0.0105) % 1 - 0.5) * 2, 0.40, 0.60)
    col[r] = col[r] * (1 - 0.45 * st * (1 - on_))[..., None] * (1 - 0.8 * (st * on_)[..., None]) + rgb('#b59c74') * 0.8 * (st * on_)[..., None]
    dirt = 0.35 * smooth(grain(a.shape, (6, 14), seed=21), 0.0, 1.6)[..., None]
    col[r] = col[r] * (1 - dirt) + rgb('#9c8a70') * dirt
    high[r] = np.where(edge, 0.0009 * layer, 0) + 0.0005 * st * on_ - 0.0006 * st * (1 - on_)
    r, a, b = patch(SIDE, 1.67, 2.45, 1.89)                   # what a foot has polished
    foot = np.exp(-(((a - 0.17) / 0.10) ** 2 + ((b - 0.08) / 0.05) ** 2))
    col[r] = rgb('#7b5a3c') * (1 - 0.30 * foot + 0.08 * grain(a.shape, 2, seed=13))[..., None]
    r, a, b = patch(SIDE + 0.40, 1.78, 2.88, 1.875)
    col[r] = rgb('#b48d4e') * (1 + 0.06 * grain(a.shape, 2, seed=14) + 0.05 * grain(a.shape, 0.8, seed=15))[..., None]
    r, a, b = patch(SIDE, 1.885, 2.88, 2.46)
    fibre = grain(a.shape, (0.8, 26), seed=16) * 0.6 + grain(a.shape, (30, 0.8), seed=17) * 0.6
    col[r] = rgb('#c9ab74') * (1 + 0.075 * fibre + 0.05 * cloud[r])[..., None] * (1 - 0.18 * smooth(np.abs(a - 0.17), 0.12, 0.16) * (a < 0.36))[..., None]
    high[r] = 0.0002 * fibre
    r, a, b = patch(SIDE + 0.37, 1.90, SIDE + 0.48, 2.02)     # its turns, seen from the end
    q = np.hypot(a - 0.05, b - 0.06)
    col[r] = rgb('#b8975f') * (0.62 + 0.45 * (0.5 + 0.5 * np.sin(q * 2 * math.pi / 0.0052 + np.arctan2(b - 0.06, a - 0.05))))[..., None]
    r, a, b = patch(SIDE + 0.54, 1.89, SIDE + 0.67, 2.015)
    col[r] = rgb('#5b2f18') * (1 + 0.18 * grain(a.shape, (12, 1), seed=18))[..., None]
    r, a, b = patch(SIDE + 0.54, 2.02, SIDE + 0.67, 2.07)
    col[r] = rgb('#9a2f22') * (1 + 0.06 * grain(a.shape, 1.2, seed=19))[..., None]
    for i in range(9):                                        # a title nobody can read from here
        q = np.hypot((a - 0.045 - 0.0065 * i) / 0.0018, (b - 0.025 - 0.003 * math.sin(i * 2.3)) / 0.0062)
        col[r] = np.where((np.abs(q - 0.8) < 0.22)[..., None], rgb('#24140f'), col[r])
    r, a, b = patch(SIDE, 2.472, 2.88, 2.528)                 # the tunic's cords: two strands laid together, seen all round
    t = 0.5 + 0.5 * np.cos(2 * math.pi * (a / 0.0120 + b / 0.030))
    col[r] = wool * (0.80 + 0.22 * np.sqrt(t) + 0.05 * grain(a.shape, 1.0, seed=31))[..., None]
    high[r] = 0.0009 * np.sqrt(t)
    r, a, b = patch(SIDE, 2.530, 2.88, 2.558)                 # the mantle's fringe
    t = 0.5 + 0.5 * np.cos(2 * math.pi * (a / 0.0090 + b / 0.018))
    col[r] = rgb('#4f2a22') * (0.72 + 0.42 * np.sqrt(t) + 0.08 * grain(a.shape, 1.5, seed=32))[..., None]
    high[r] = 0.0006 * np.sqrt(t)
    return col, high, sky, on, lean, wide, down, k


def relief(s, pieces, high, sky, on, lean, wide, down, k):
    """The picture of which way the cloth leans off the light shape, half the colours' size."""
    h, w = high.shape
    gy, gx = np.gradient(high, 1 / k)
    n = np.where(on[..., None], unit(lean - unit(wide) * np.clip(gx, -0.8, 0.8)[..., None] - unit(down) * np.clip(gy, -0.8, 0.8)[..., None]), 0)
    small = lambda A: A[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, *A.shape[2:]).mean((1, 3))      # noqa: E731
    n, o, sx, sy, flat = small(n), small(sky), small(gx), small(gy), small(on.astype(float)) > 0.5
    out = np.dstack([0.5 - 0.5 * sx.clip(-0.8, 0.8), 0.5 - 0.5 * sy.clip(-0.8, 0.8), o])      # what is no cloth leans by its own relief alone
    filled = np.zeros(flat.shape, bool)
    for name in ('tunic', 'mantle'):
        if name + '.V' not in s:
            continue
        V, T, uv, N = (s[name + '.' + q] for q in ('V', 'T', 'uv', 'N'))
        own = s[name + '.kind'] == s[name + '.kind'][0]
        G, B = laid(uv / SHEET, T, w // 2, h // 2, 1.5)
        at = (G >= 0) & flat
        g, b = G[at], B[at]
        N_ = unit((N[T[g]] * b[..., None]).sum(1))
        t, d = frames(V, N_, uv, T, g)
        real = unit(n[at])
        M = np.stack([t, d, N_], -1)
        det = np.linalg.det(M)
        ok = np.abs(det) > 0.02
        c = np.zeros((len(g), 3))
        c[:, 2] = 1
        c[ok] = np.linalg.solve(M[ok], real[ok][..., None])[..., 0]
        c = np.where(c[:, 2:] < 0.15, [0, 0, 1.0], c)
        c = unit(c)
        c[:, :2] = np.clip(c[:, :2], -0.85, 0.85)
        out[at, 0], out[at, 1] = 0.5 + 0.5 * c[:, 0], 0.5 + 0.5 * c[:, 1]
        filled |= at
    out[..., :2][flat & ~filled] = 0.5                        # once, after both: done for each it wiped the one before
    return out


def main(data, skin, body_, shape_, out):
    os.makedirs(out, exist_ok=True)
    s = dict(np.load(shape_))
    col, high, sky, on, lean, wide, down, k = cloths(s)
    who, mine = json.loads(str(s['person'])), own(str(s['who']))
    if hasattr(mine, 'paint'):
        y, x = (np.mgrid[0:col.shape[0], 0:PX] + 0.5) / k
        col, high, *blue = mine.paint(s, col, high, x, y, k)
        sky = blue[0] if blue else sky
    if os.environ.get('GREY'):
        col[:] = rgb('#a5a5a5')
    n = relief(s, None, high, sky, on, lean, wide, down, k)
    saved(col, out + '/cloth.png')
    saved(n, out + '/cloth-n.png')
    import skin as skin_
    skin_.main(data, skin, dict(np.load(body_)), s, out, None if 'targets' in who else who)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
