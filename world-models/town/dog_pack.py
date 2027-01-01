# A dog made by dog_body.py and dog_move.py, packed for src/world/village/fur.js.
#   blender --background --factory-startup --python dog_pack.py -- NAME MOVED.glb SOURCE.glb OUT [MAPS [EYED.glb]]
# or, for one that lies (dog_lie.py): NAME NAME-lying-moved.glb LYING-SOURCE.glb OUT [MAPS], and its files are <name>-lying
# EYED: the standing skin again, corner for corner, with the rims of its eyes and its nose modelled. MAPS may be ''.
# Writes OUT/<name>.glb and OUT/{colour,normal,comb}.ppm, 1024 square and 768 for one that lies, the comb half of that. MAPS: a folder with <name>-colour.png, -normal.png, -comb.png in the skin's own sheet; what is not there is made
# here, plainly: the source's own colours, a comb by bone, locks along it.
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                                  # noqa: E402
import numpy as np                                          # noqa: E402
from mathutils import Vector                                # noqa: E402
from mathutils.bvhtree import BVHTree                       # noqa: E402
from dachshunds import DogRig                               # noqa: E402
from dog_body import DOGS, HEAD, SIZE, ease, load, pieces, stood, tree, unit      # noqa: E402
from dog_move import rigid                                  # noqa: E402

N_ = 1024
GRAIN = 0.00004                                                                                            # metres a step of a corner's place
FULL = 0.020                                                                                               # metres of hair at a full blue in the comb map
IRIS = {'poppy': ('#24120b', '#0d0705'), 'ruby': ('#24120b', '#0d0705'), 'moose': ('#4a2a12', '#1c0f07')}  # its colour, and its edge's
# The middle colour of the back and flanks, in light and not in sRGB: whatever the maps, standing and lying are one dog.
TONE = {'poppy': (0.2163, 0.0880, 0.0472), 'moose': (0.0345, 0.0145, 0.0095)}
# The coat asleep, from its darkest eighth to its lightest, in light: what one dog looks like the other way up. PALETTE printed for the one that lies.
PALETTE = {'poppy': [(0.0450, 0.0185, 0.0096), (0.0680, 0.0278, 0.0145), (0.1082, 0.0453, 0.0235), (0.1447, 0.0598, 0.0316), (0.1805, 0.0723, 0.0383), (0.2178, 0.0862, 0.0457), (0.2612, 0.1090, 0.0575), (0.3499, 0.1643, 0.0870)]}
# What the site draws a painted coat with, in light: the town's sun is stronger than the one it was painted under. One for both bodies.
TINT = {'poppy': (0.50, 0.60, 0.82)}
GAZE = math.radians(10)                                     # how much further ahead they look than their sockets do
STRAPS = {'poppy': '#323a4a', 'ruby': '#4c1615', 'moose': '#17454c'}
# The way the hair lies and how long it is, in metres, by bone, in the frame it stands in (left side; the right is its mirror).
COMB = {
    'body': ((0.0, -0.45, -1.0), 0.0082), 'chest': ((0.0, -0.40, -1.0), 0.0086), 'neck': ((0.0, -0.80, -0.60), 0.0095), 'head': ((0.25, -0.15, -1.0), 0.0050), 'ear': ((0.0, -1.0, -0.12), 0.0070),
    'fore': ((0.0, -1.0, -0.25), 0.0062), 'fore-low': ((0.0, -1.0, -0.15), 0.0050), 'fore-paw': ((0.0, -0.5, 1.0), 0.0032),
    'hind': ((0.0, -1.0, -0.45), 0.0070), 'hind-low': ((0.0, -1.0, -0.20), 0.0050), 'hind-paw': ((0.0, -0.8, 0.6), 0.0032), 'tail': ((0.0, -1.0, -0.40), 0.0085), 'tail2': ((0.0, -1.0, -0.35), 0.0080),
}


def opened(path):
    """A file of dog_move.py's: ({node: ({attribute: array}, triangles)}, extras)."""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    doc, blob = json.loads(b[20:20 + n]), b[28 + n:]

    def take(i):
        a = doc['accessors'][i]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5126: np.float32, 5121: np.uint8, 5125: np.uint32}[a['componentType']], a['count'] * k, doc['bufferViews'][a['bufferView']]['byteOffset']).reshape(a['count'], k)
    out = {}
    for m in doc['meshes']:
        p = m['primitives'][0]
        out[m['name']] = ({k: take(i).astype(float if k not in ('JOINTS_0', 'WEIGHTS_0') else int) for k, i in p['attributes'].items()}, take(p['indices']).reshape(-1, 3).astype(int))
    return out, doc['scenes'][0]['extras']


def spread(M, left, times):
    """What is nearest a piece's edge, past it."""
    left = left.copy()
    for _ in range(times):
        for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            to = np.roll(left, s, axis=a) & ~left
            for m in M:
                m[to] = np.roll(m, s, axis=a)[to]
            left |= to
    return left


def shades(col, by):
    """The mean colour of each by-th of the spots, from the darkest on, and how far along that row each spot is."""
    row = np.argsort(np.argsort(col @ [0.3, 0.6, 0.1])) / len(col) * by - 0.5
    return np.array([col[np.round(row).clip(0, by - 1) == k].mean(axis=0) for k in range(by)]), row


def along(table, row):
    return np.stack([np.interp(row, np.arange(len(table)), np.array(table)[:, k]) for k in range(3)], axis=1)


def main(name, moved, source, out, maps=None, eyed=None):
    global N_
    parts, ex = opened(moved)
    a, T = parts['skin']
    N_ = 768 if '_WAY' in a else 1024
    if eyed:
        e_, eT = opened(eyed)[0]['skin']
        assert (eT == T).all() and np.abs(e_['TEXCOORD_0'] - a['TEXCOORD_0']).max() < 1e-6, eyed + ' is made for another skin'
        turn = e_['NORMAL'] - a['NORMAL']
        a['POSITION'], a['NORMAL'] = e_['POSITION'].copy(), e_['NORMAL'].copy()
        a['_SITN'] = unit(a['_SITN'] + turn)                # the head goes as one piece
    lies = '_WAY' in a                                      # a body made lying: it has one shape, and its hair's way with it
    shapes = ('_SIT',)                                      # sitting, or the breath of one that lies; what the standing one is on its way down goes by its bones alone
    also = [k + n for k in shapes for n in ('', 'N')]
    order = [b[0] for b in ex['bones']]
    rig = DogRig(name)
    big = 1.0 if lies else (DOGS[name]['litres'] / SIZE) ** (1 / 3)      # all of it at the size dog_body.py works at, and grown as it is written
    for b, up, head in ex['bones']:
        rig.bone(b, order[up] if up >= 0 else None, [v / big for v in head])
    for x, _ in parts.values():
        for k in ('POSITION', *shapes):
            x[k] = x[k] / big
    ex['eyes'] = [{**e, 'at': [v / big for v in e['at']], 'r': e['r'] / big} for e in ex['eyes']]
    V, NV, uv, J, W = a['POSITION'], a['NORMAL'], a['TEXCOORD_0'], a['JOINTS_0'], a['WEIGHTS_0'] / 255
    n = len(V)
    # how much closer than on the body the texels lie, by the sheet's pieces: the hair's size and length go by it
    of, u3 = pieces(T, uv[T]), uv[T]
    real = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) * big ** 2
    e1, e2 = u3[:, 1] - u3[:, 0], u3[:, 2] - u3[:, 0]
    drawn = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    dense = np.ones(n)
    for i in range(of.max() + 1):
        dense[T[of == i]] = round(math.sqrt(drawn[of == i].sum() / real[of == i].sum()) * ex['sheet'], 2)
    print('CLOSER', sorted(set(dense.tolist())))
    root = [b.split('~')[0].split('.')[0] for b in order]
    part = lambda *names: (W * np.isin(np.array(root)[J], names)).sum(axis=1)      # noqa: E731

    if lies:
        H, nose = np.array(ex['head']), np.array(ex['nose'])
        way, long = a['_WAY'][:, :3], a['_WAY'][:, 3]
        at_eye = np.min([np.linalg.norm(V - np.array(e['at']) - np.array(e['look']) * e['r'] * 0.8, axis=1) for e in ex['eyes']], axis=0) if ex['eyes'] else np.ones(n)
        long = long * (1 - ease(0.0115, 0.0085, at_eye)) * (1 - 0.55 * ease(0.022, 0.011, at_eye))
        bare = ease(0.0006, 0.0, long)
    else:
        # the hair, by the bones a corner goes with
        way, long = np.zeros((n, 3)), np.zeros(n)
        for k in range(4):
            w = np.array([COMB.get(root[j], ((0, 0, -1), 0.0))[0] for j in J[:, k]], dtype=float)
            w[:, 0] *= np.sign(V[:, 0])
            way += unit(w) * W[:, k:k + 1]
            long += W[:, k] * np.array([COMB.get(root[j], ((0, 0, -1), 0.0))[1] for j in J[:, k]])
        way = unit(way - NV * (way * NV).sum(axis=1, keepdims=True))
        nose = V[V[:, 2].argmax()]
        snout = V[:, 2] - nose[2]
        long *= 1 - 0.55 * part('head') * ease(-0.080, -0.030, snout)
        at_eye = np.min([np.linalg.norm(V - np.array(e['at']) - np.array(e['look']) * e['r'] * 0.8, axis=1) for e in ex['eyes']], axis=0)
        bare = np.maximum(part('head') * ease(0.0115, 0.0085, at_eye), part('head') * ease(-0.0125, -0.0095, snout) * ease(nose[1] - 0.012, nose[1] - 0.009, V[:, 1]))
        bare = np.maximum(bare, ease(0.0035, 0.0015, V[:, 1]) * ease(-0.5, -0.8, NV[:, 1]))
        long *= 1 - bare
        long *= 1 - 0.55 * part('head') * ease(0.022, 0.011, at_eye)

    # the tail goes to a point, in its hair too
    hind = V - np.array(rig.bones['tail'][1])
    tip = V[np.where(part('tail', 'tail2') > 0.5, np.linalg.norm(hind, axis=1), 0).argmax()]
    point = 0.25 + 0.75 * ease(0.0, 0.040, np.linalg.norm(V - tip, axis=1))
    long = long * point

    # every texel's spot on the skin; the first row is the top one, as the file's own v goes
    G, B3 = np.full((N_, N_), -1), np.zeros((N_, N_, 3))
    for i, t in enumerate(uv[T] * N_):
        lo, hi = np.floor(t.min(axis=0) - 1).astype(int).clip(0, N_ - 1), np.ceil(t.max(axis=0) + 1).astype(int).clip(0, N_ - 1)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + 0.5, np.arange(lo[1], hi[1] + 1) + 0.5)
        e1, e2 = t[1] - t[0], t[2] - t[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        b1, b2 = ((X - t[0, 0]) * e2[1] - (Y - t[0, 1]) * e2[0]) / det, ((Y - t[0, 1]) * e1[0] - (X - t[0, 0]) * e1[1]) / det
        w = np.stack([1 - b1 - b2, b1, b2], axis=-1)
        ok = w.min(axis=-1) > -0.75 / max(1.0, math.sqrt(abs(det)))
        yy, xx = Y.astype(int)[ok], X.astype(int)[ok]
        fresh = (G[yy, xx] < 0) | (w[ok].min(axis=-1) >= 0)
        G[yy[fresh], xx[fresh]], B3[yy[fresh], xx[fresh]] = i, w[ok][fresh]
    on = G >= 0
    g, w = G[on], B3[on]
    at = lambda A: (A[T[g]] * w.reshape(-1, 3, *[1] * (A.ndim - 1))).sum(axis=1)      # noqa: E731
    P = at(V)
    E1, E2, d1, d2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]], uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]
    tu, tv = unit((E1 * d2[:, 1:] - E2 * d1[:, 1:]) / det), unit((E2 * d1[:, :1] - E1 * d2[:, :1]) / det)
    lie_ = at(way)
    flat = unit(np.stack([(lie_ * tu[g]).sum(axis=1), (lie_ * tv[g]).sum(axis=1)], axis=1))      # along the sheet's u, and down it
    dirs = np.zeros((N_, N_, 2)); dirs[on] = flat
    q = np.random.default_rng(4)
    grain = q.random((N_, N_)) * 0.6 + np.kron(q.random((N_ // 2, N_ // 2)), np.ones((2, 2))) * 0.4
    yy, xx = np.nonzero(on)
    total = grain[on].copy()
    for s in (-1, 1):
        x_, y_ = xx + 0.5, yy + 0.5
        for _ in range(8):
            d = dirs[y_.astype(int).clip(0, N_ - 1), x_.astype(int).clip(0, N_ - 1)]
            x_, y_ = x_ + s * d[:, 0], y_ + s * d[:, 1]
            iy, ix = y_.astype(int).clip(0, N_ - 1), x_.astype(int).clip(0, N_ - 1)
            off = ~on[iy, ix]
            iy[off], ix[off] = yy[off], xx[off]
            total += grain[iy, ix]
    lock = (total - total.mean()) / total.std()

    # the source's own colours, from the nearest spot of it; under the strap, what is round it
    SV, ST, suv, px = load(source)
    if lies:                                                # as it was turned to lie level
        SV = SV * ex['source']['scale'] @ np.array(ex['source']['turn']).T + ex['source']['shift']
    else:
        SV, _ = stood(SV, ST)
    bvh, h = tree(SV, ST), px.shape[0]
    col = np.zeros((len(P), 3))
    for i, p in enumerate(at(a['_WAS']) if lies else P):
        spot, _, t, _ = bvh.find_nearest(Vector(p))
        c = SV[ST[t]]
        e, f_, r = c[1] - c[0], c[2] - c[0], np.array(spot) - c[0]
        ee, ef, ff, re, rf = e @ e, e @ f_, f_ @ f_, r @ e, r @ f_
        z = max(ee * ff - ef * ef, 1e-18)
        b1, b2 = (ff * re - ef * rf) / z, (ee * rf - ef * re) / z
        s = suv[t, 0] * (1 - b1 - b2) + suv[t, 1] * b1 + suv[t, 2] * b2
        col[i] = px[min(h - 1, max(0, int(s[1] * h))), min(h - 1, max(0, int(s[0] * h)))]
    ring, up = np.array(ex['collar']['at']) / big, np.array(ex['collar']['way'])
    band = (np.abs((P - ring) @ up) < ex.get('under', DOGS[name]['strap_wide'] * 1.15)) & (np.linalg.norm(P - ring, axis=1) < 0.08)
    if not lies:                                            # an ear that hangs over the strap has none of it on it
        band &= at(part('ear')) < 0.3
    if name == 'moose' and lies:                            # the cushion's own grey, where his jaw is made anew
        band |= (np.ptp(col, axis=1) < 0.16 * col.max(axis=1)) & (col.mean(axis=1) > 0.30)
    lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)                         # noqa: E731
    back = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)  # noqa: E731
    col = lin(col) * DOGS[name].get('dim', 0.55)                                                            # the town's sun is as strong as the one the source was lit by
    grey = (col @ [0.3, 0.6, 0.1])[:, None]
    col = back(grey + (col - grey) * 0.80)
    colour = np.zeros((N_, N_, 3)); colour[on] = col
    hole = np.zeros((N_, N_), dtype=bool); hole[on] = band
    known = on & ~hole
    fill = colour.copy(); fill[~known] = 0
    much = known.astype(float)
    for r in (3, 6, 12, 24):                                # a wide blur of what is known, the nearest that reaches it
        ker = np.ones(2 * r + 1)
        blur = lambda M: np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), 0, np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), 1, M))      # noqa: E731
        m = blur(much)
        sums = np.stack([blur(fill[..., c]) for c in range(3)], axis=-1)
        to = hole & (m > 0.5)
        colour[to] = sums[to] / m[to][:, None]
        hole &= ~to
    rim = (ease(0.0104, 0.0090, at(at_eye)) * (1 if lies else at(part('head'))))[:, None]
    colour[on] = colour[on] * (1 - rim) + np.array([0.10, 0.065, 0.05]) * rim      # the lids' edge is dark on all three, whatever was painted there
    furry = ease(0.0006, 0.0030, at(long))[:, None]
    colour[on] = colour[on] * (1 + 0.045 * np.clip(lock, -2, 2)[:, None] * furry)
    strapless = 1 - ease(1.25, 1.0, np.abs((P - ring) @ up) / (DOGS[name]['strap_wide'] / 2 + 0.0008)) * (np.linalg.norm(P - ring, axis=1) < 0.08) * (1 if lies else at(part('ear')) < 0.3)
    comb = np.zeros((N_, N_, 3))
    comb[on] = np.concatenate([(flat * [1, -1]) * 0.5 + 0.5, (at(long) * strapless / FULL)[:, None]], axis=1)      # none under the strap; green: up the sheet
    high, wet = np.zeros((N_, N_)), np.zeros((N_, N_))
    high[on] = lock * furry[:, 0]
    wet[on] = at(bare) * (1 if lies else at(part('head'))) * 0.7
    left = spread([colour, comb, high, wet], on, 10)
    mean = col.mean(axis=0)
    colour[~left], comb[~left] = mean, [0.5, 0.5, 0.0]
    gy, gx = np.gradient(high)
    normal = unit(np.stack([-gx * 0.16, gy * 0.16, np.ones_like(high)], axis=-1)) * 0.5 + 0.5
    normal[..., 2] = 1 - wet
    # the strap's leather has a patch of its own where the sheet is empty
    free = ~left
    c = np.cumsum(np.cumsum(np.pad(free, ((1, 0), (1, 0))).astype(int), axis=0), axis=1)
    z = 40
    whole = c[z:, z:] - c[:-z, z:] - c[z:, :-z] + c[:-z, :-z] == z * z
    py, px_ = np.argwhere(whole)[0]
    tint = TINT.get(name) if maps else None
    leather = back(lin(np.array([int(STRAPS[name][i:i + 2], 16) / 255 for i in (1, 3, 5)])) / (tint or 1))      # that is no coat
    colour[py:py + z, px_:px_ + z], comb[py:py + z, px_:px_ + z], normal[py:py + z, px_:px_ + z] = leather, [0.5, 0.5, 0], [0.5, 0.5, 0.72]
    spot = np.array([px_ + z / 2, py + z / 2]) / N_
    made = {'colour': colour, 'normal': normal, 'comb': comb}
    for k_ in made:
        path = os.path.join(maps, name + ('-lying-' if lies else '-') + k_ + '.png') if maps else ''
        if maps and os.path.exists(path):
            im = bpy.data.images.load(path)
            im.colorspace_settings.name = 'Non-Color'
            M = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], im.channels)[::-1, :, :3].astype(float)
            assert M.shape[0] == N_, path + ' is not %d' % N_
            if k_ == 'comb':
                M[on, 2] *= at(point) * strapless
            M[py:py + z, px_:px_ + z] = made[k_][py:py + z, px_:px_ + z]
            made[k_] = M
            print('MAP', path)
        if k_ == 'colour':
            M = made[k_].copy()
            coat = on.copy()
            coat[on] = (at(NV)[:, 1] > 0.15) & (at(long) > 0.0075)
            is_ = np.median(lin(M[coat]), axis=0)
            print('TONE', is_.round(4).tolist(), int(coat.sum()), 'texels')
            if name in TONE and not (name == 'poppy' and maps):                                 # hers are painted as they are meant
                M = lin(M)
                coat[on] = (at(long) > 0.004) & (at(NV)[:, 1] > -0.4) & ~band
                mine, row = shades(M[coat], 8)
                if lies:
                    print('PALETTE', mine.round(4).tolist())
                if name in PALETTE and not lies:                                                # half of what it differs from its own shade by stays
                    k, ear = ease(0.0006, 0.0030, at(long))[:, None], at(part('ear'))[:, None]  # the ears a shade deeper
                    row = np.interp(M[on] @ [0.3, 0.6, 0.1], np.sort(M[coat] @ [0.3, 0.6, 0.1]), np.sort(row))
                    full = along(PALETTE[name], row) * (np.maximum(M[on], 1e-5) / np.maximum(along(mine, row), 1e-5)).clip(0.75, 1.3) ** 0.5
                    M[on] = M[on] * (1 - k) + full * k * (1 - ear * [0.28, 0.36, 0.40])
                else:
                    M = M * np.array(TONE[name]) / is_
                if name == 'moose' and not lies:            # the town's sun makes white of the palest tan under his tail
                    L_ = (M[on] @ [0.3, 0.6, 0.1])[:, None]
                    k = 1 - at(part('head'))[:, None]
                    M[on] *= 1 - k + k * np.where(L_ > 0.12, 0.12 + (L_ - 0.12) * 0.25, L_) / np.maximum(L_, 1e-5)
                M = back(M)
                if name == 'poppy' and not lies:            # her tail is one red all along, whatever light was painted on it
                    w_ = np.zeros((N_, N_)); w_[on] = at(part('tail', 'tail2'))
                    L_ = lin(M) @ [0.3, 0.6, 0.1]
                    tone_ = np.array(TONE[name]) * 0.92
                    M = back(lin(M) * (1 - 0.9 * w_[..., None]) + 0.9 * w_[..., None] * tone_ * np.clip(L_ / np.median(L_[w_ > 0.5]), 0.75, 1.2)[..., None])
                spread([M], on, 10)                         # the pieces' margins with them
                M[py:py + z, px_:px_ + z] = made[k_][py:py + z, px_:px_ + z]
            made[k_] = M
        if k_ == 'comb':                                    # a way and a length need no more than half
            made[k_] = made[k_].reshape(N_ // 2, 2, N_ // 2, 2, 3).mean(axis=(1, 3))
        with open(os.path.join(out, k_ + '.ppm'), 'wb') as f:
            f.write(b'P6 %d %d 255\n' % made[k_].shape[:2] + (np.clip(made[k_], 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())

    # all that is one mesh on the site: skin, strap, eyeballs
    all_ = [{'p': V, 'n': NV, 'uv': uv, 'j': J, 'w': a['WEIGHTS_0'], 'way': way, 'long': long, 't': T, 'dense': dense, **{k: a[k] for k in also}}]
    s, st = parts['collar']
    m = len(s['POSITION'])
    out_ = np.clip(unit(s['POSITION'] - ring) @ np.eye(3), -1, 1)
    s['POSITION'] = s['POSITION'] + unit(out_ - (out_ @ up)[:, None] * up) * 0.0018      # over the hair on either side
    all_.append({'p': s['POSITION'], 'n': s['NORMAL'], 'uv': np.tile(spot, (m, 1)), 'j': s['JOINTS_0'], 'w': s['WEIGHTS_0'], 'way': np.zeros((m, 3)), 'long': np.zeros(m), 't': st, 'dense': np.ones(m), **{k: s[k] for k in also}})
    skull = np.zeros(n, dtype=bool) if lies else (part('head') > 0.985) & ((W * (np.array(order)[J] == 'head')).sum(axis=1) > 0.985)

    def ridden(p, nn, bone, **more):
        """What rides on a bone of the head, with the little that the head is out of its bone's place in a shape."""
        m, o = len(p), {}
        for k in shapes:
            if lies:
                o[k], o[k + 'N'] = p * 0, nn
                continue
            R, t = rigid(V[skull], V[skull] + a[k][skull])
            o[k], o[k + 'N'] = p @ R.T + t - p, nn @ R.T
        j = np.zeros((m, 4), dtype=int); j[:, 0] = order.index(bone)
        return {'p': p, 'n': nn, 'j': j, 'w': np.tile([255, 0, 0, 0], (m, 1)), 'way': np.tile([0, -1.0, 0.2], (m, 1)), 'dense': np.full(m, HEAD), **o, **more}
    ahead, crown = (H[:, 2], H[:, 1]) if lies else (np.array([0, 0, 1.0]), np.array([0, 1.0, 0]))
    for e in ex['eyes']:
        mid, r, look = np.array(e['at']), e['r'], np.array(e['look'])
        by = -math.copysign(GAZE, np.cross(ahead, look) @ crown)
        look = look * math.cos(by) + np.cross(crown, look) * math.sin(by) + crown * (crown @ look) * (1 - math.cos(by))
        print('GAZE', look.round(4))
        right = unit(np.cross([0, 1, 0], look)); up_ = np.cross(look, right)
        rings, m = np.radians([0, 18, 34, 50, 68, 88]), 14
        p, nn, u = [], [], []
        for a_ in rings:
            for b_ in np.arange(m) * 2 * math.pi / m:
                x, y, z_ = math.sin(a_) * math.cos(b_), math.sin(a_) * math.sin(b_), math.cos(a_)
                v = right * x + up_ * y + look * z_
                p.append(mid + v * r * (1 + 0.035 * max(0.0, 1 - (a_ / 0.62) ** 2))); nn.append(v); u.append((x * 0.5 + 0.5, 0.5 - y * 0.5))
        t = [v for i in range(len(rings) - 1) for j in range(m) for v in ((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))]
        all_.append(ridden(np.array(p), np.array(nn), 'head', uv=np.array(u), long=np.full(len(p), -FULL), t=np.array(t)))
    base = np.cumsum([0] + [len(x['p']) for x in all_])
    one = {k: np.concatenate([x[k] for x in all_]) for k in all_[0] if k != 't'}
    F = np.concatenate([x['t'] + b for x, b in zip(all_, base)])

    # how open each spot is to the light, in each pose
    ray = unit(q.normal(size=(48, 3)))

    def light(pose, lift, k):
        M = rig.matrices(pose)
        M = np.stack([np.array(M[b]) for b in order])
        X = one['p'] + (one[k] if k else 0)
        Nn = one[k + 'N'] if k else one['n']
        B = np.einsum('vk,vkij->vij', one['w'] / 255, M[one['j']])
        X = np.einsum('vij,vj->vi', B[:, :3, :3], X) + B[:, :3, 3] + [0, lift, 0]
        Nn = unit(np.einsum('vij,vj->vi', B[:, :3, :3], Nn))
        t = BVHTree.FromPolygons(X.tolist(), F.tolist())
        got = np.zeros(len(X))
        for i in range(len(X)):
            o = X[i] + Nn[i] * 0.004
            for v in ray:
                d = unit(v + Nn[i] * 1.02)
                hit = t.ray_cast(Vector(o), Vector(d), 0.22)[0] is not None
                got[i] += 0.0 if hit else 0.45 if d[1] < 0 and o[1] / max(-d[1], 1e-6) < 0.25 else 1.0
        return got / len(ray)
    ps = ex['poses']
    ao = {'n': light({}, 0, None)} if lies else {'n': light(ps['stand'], 0, None), '_SITN': light(ps['sit'], ps['down']['sit'] / big, '_SIT')}

    # ribbons of a few hairs where the outline is seen against something else
    f = V[T]
    area = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1)
    want = {'ear': 2.2, 'neck': 1.3, 'chest': 1.2, 'body': 1.0, 'tail': 4.0, 'tail2': 5.0, 'hind': 1.5, 'fore': 1.0, 'head': 0.5}
    if lies:
        want.update(laid=1.0, tail=1.5)
    much = area * np.array([want.get(root[j], 0.0) for j in J[T[:, 0], 0]]) * (long[T].min(axis=1) > 0.004)
    many = 1300
    pick = q.choice(len(T), many, p=much / much.sum())
    r1, r2 = np.sqrt(q.random(many)), q.random(many)
    b = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], axis=1)
    # a root is told by its triangle and where in it, how long it is and which way it leans off: fur.js mixes the corners' own numbers
    roots = np.concatenate([pick[:, None], np.round(b[:, 1:] * 65535), np.round((long[T[pick]] * b).sum(axis=1) * q.uniform(0.9, 1.5, many) / FULL * 65535)[:, None]], axis=1).clip(0, 65535).astype(np.uint16)
    lean = np.round((q.normal(size=(many, 4)) * 0.18).clip(-1, 1) * 127).astype(np.int8)

    blob, views, access = b'', [], []

    def put(x, kind, comp, target=34962, norm=False):
        nonlocal blob
        x = np.ascontiguousarray(x)
        blob += b'\0' * (-len(blob) % 4)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': x.nbytes, 'target': target})
        blob += x.tobytes()
        o = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(x), 'type': kind, **({'normalized': True} if norm else {})}
        if target == 34962 and comp == 5122:
            o.update(min=x.min(axis=0).tolist(), max=x.max(axis=0).tolist())
        access.append(o)
        return len(access) - 1

    def prim(m, ao, index):
        n = len(m['p'])
        four = lambda x, w: np.concatenate([x, np.broadcast_to(np.asarray(w, dtype=float).reshape(-1, 1), (n, 1))], axis=1)      # noqa: E731
        i8 = lambda x: np.round(np.clip(x, -1, 1) * 127).astype(np.int8)      # noqa: E731
        i16 = lambda x, w=0: four(np.round(x * big / GRAIN), w).astype(np.int16)      # noqa: E731
        attr = {
            'POSITION': put(i16(m['p']), 'VEC4', 5122), 'NORMAL': put(i8(four(m['n'], ao['n'])), 'VEC4', 5120, norm=True),
            'TEXCOORD_0': put(np.round(np.clip(m['uv'], 0, 1) * 65535).astype(np.uint16), 'VEC2', 5123, norm=True),
            'JOINTS_0': put(m['j'].astype(np.uint8), 'VEC4', 5121), 'WEIGHTS_0': put(m['w'].astype(np.uint8), 'VEC4', 5121, norm=True),
            '_COMB': put(i8(four(m['way'], m['long'] / FULL)), 'VEC4', 5120, norm=True),
            '_SIT': put(i16(m['_SIT'], np.round(m['dense'] * 1000)), 'VEC4', 5122), **({} if lies else {'_SITN': put(i8(four(m['_SITN'], ao['_SITN'])), 'VEC4', 5120, norm=True)}),
        }
        return {'attributes': attr, 'indices': put(index.astype(np.uint16).ravel(), 'SCALAR', 5123, 34963)}
    meshes = [{'name': 'skin', 'primitives': [prim(one, ao, F)]}, {'name': 'cards', 'primitives': [{'attributes': {'_ROOT': put(roots, 'VEC4', 5123), '_LEAN': put(lean, 'VEC4', 5120, norm=True)}, 'mode': 0}]}]
    extras = {'grain': GRAIN, 'bones': order, 'joints': [[up, *head] for _, up, head in ex['bones']], 'poses': ps, 'sheet': ex['sheet'], 'full': FULL, 'skin': [0, F.size, 0], 'cards': [0, many, 0]}
    if tint:
        extras['tint'] = tint
    if ex['eyes']:
        extras['iris'] = IRIS[name]
    if lies:
        extras['head'] = ex['head']                         # to its left, up and ahead, as its rows' columns
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0, 1], 'extras': extras}], 'nodes': [{'mesh': 0, 'name': 'skin'}, {'mesh': 1, 'name': 'cards'}], 'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    head = json.dumps(doc, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    blob += b'\0' * (-len(blob) % 4)
    with open(os.path.join(out, name + ('-lying' if lies else '') + '.glb'), 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4E4F534A) + head + struct.pack('<II', len(blob), 0x004E4942) + blob)
    print('PACKED', len(blob), 'bytes,', len(one['p']), 'corners,', len(F), 'triangles; light', {k: v.mean().round(2) for k, v in ao.items()}, 'hair mm', (long.max() * 1000).round(1))


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
