# He is written as one gzipped file for src/world/village/near.js: a line of JSON, its length before it, and then numbers in rows.
#   blender --background --factory-startup --python pack.py -- FIGURE.json SHAPE.npz SHEETS OUT/talk-a.near
# Each row of numbers is what it differs by from what its neighbours lead one to expect (grown; of the lines and the hair, from the one before it), its low bytes and then
# its high ones: that is what gzip makes small.
#   place   three of 16 bits, steps of 'step' metres from 'from'       lean   its normal, laid out on a square (octahedral), two of 8 bits: his skin's only,
#                                                                             the cloths' are worked out again from the triangles
#   spot    two of 16 bits over the sheet                              bones  four bones and four weights of 8 bits, the weights sum 255
#   give    how far a corner of the tunic goes besides as his right arm rises, steps of half a millimetre; which: whose it is
#   sort    what it is of (shape.py) and how open it lies, in 32 steps  walk, older  the triangles (walked)
#   line    the cords and the fringe, as the lines the page spins them round: each, then their points
import gzip
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

from shape import DROP, SHEET, TABBY, TWILL                                      # noqa: E402
from wear import unit                                        # noqa: E402

# NAMES come first, then what somebody has of their own; SPUN goes as lines
NAMES = ('tunic', 'mantle', 'sandalL', 'sandalR', 'belt', 'roll')
SPUN = ('cord', 'fringe')


def packed(A, wide):
    """Rows of whole numbers as what each differs by from the last, byte by byte."""
    A = np.asarray(A, np.int64)
    d = np.diff(A, axis=0, prepend=0) & (0xFFFF if wide == 2 else 0xFF)
    planes = [((d >> (8 * j)) & 0xFF).astype(np.uint8).T.ravel() for j in range(wide)]
    return b''.join(p.tobytes() for p in planes)


def grown(A, wide, around):
    """Rows of whole numbers as what each differs by from what the triangle beside it leads one to expect: around holds three corners a, b, c for each, and a + b - c is
    expected of a place, or simply a's own of anything else (then all three are a). Small numbers of either sign, their low bytes and then their high ones."""
    A = np.asarray(A, np.int64)
    a, b, c = around.T
    d = A - (A[a] + A[b] - A[c])
    d[0] = A[0]
    top = 1 << (8 * wide)
    d = (d + top // 2) % top - top // 2
    z = np.where(d >= 0, 2 * d, -2 * d - 1)
    return b''.join(((z >> (8 * j)) & 0xFF).astype(np.uint8).T.tobytes() for j in range(wide))


def walked(T):
    """The triangles, told by walking over them from one to the next across an open side. A step says what lies across: 0 nothing more, 1 one with a new corner, 2 one whose far corner
    begins the open side before this, 3 ends the one after, 4 both, 5 some older corner, 6 nothing is open and a new patch begins. Which older corner: how many new ones ago, 0 for a new one.
    Gives the steps, the older corners, the corners in the order they are met, and for each the three it is expected from."""
    T = [t for t in np.asarray(T).tolist() if len(set(t)) == 3]
    beside = {}
    for i, t in enumerate(T):
        for k in range(3):
            beside.setdefault((t[k], t[(k + 1) % 3]), []).append((i, t[(k + 2) % 3]))
    done, new, order, around, steps, older = [False] * len(T), {}, [], [], [], []
    sides, open_, begins = [], [], {}                                     # a side: from, to, the corner behind it, the side before, the side after, still there

    def meet(v, three):
        new[v] = len(order)
        order.append(v)
        around.append(three)

    def side(u, v, behind, before, after):
        sides.append([u, v, behind, before, after, True])
        k = begins[u] = len(sides) - 1
        if before is not None:
            sides[before][4] = k
        if after is not None:
            sides[after][3] = k
        open_.append(k)
        return k
    first, left = 0, len(T)
    while left:
        while open_ and not sides[open_[-1]][5]:
            open_.pop()
        if not open_:
            while done[first]:
                first += 1
            done[first] = True
            left -= 1
            steps.append(6)
            for v in T[first]:
                if v in new:
                    older.append(len(order) - new[v])
                else:
                    older.append(0)
                    meet(v, [max(0, len(order) - 1)] * 3)
            a, b, c = T[first]
            p = side(a, b, c, None, None)
            q = side(b, c, a, p, None)
            side(c, a, b, q, p)
            continue
        h = open_.pop()
        u, v, behind, before, after, _ = sides[h]
        far = next(((i, w) for i, w in beside.get((v, u), ()) if not done[i]), None)
        if far is None:
            steps.append(0)
            continue
        i, w = far
        done[i] = True
        left -= 1
        sides[h][5] = False
        lefts = sides[before][5] and sides[before][:2] == [w, u]
        rights = sides[after][5] and sides[after][:2] == [v, w]
        if lefts and rights and before != after:
            steps.append(4)
            sides[before][5] = sides[after][5] = False
            p, q = sides[before][3], sides[after][4]
            sides[p][4], sides[q][3] = q, p
        elif lefts:
            steps.append(2)
            sides[before][5] = False
            side(w, v, u, sides[before][3], after)
        elif rights:
            steps.append(3)
            sides[after][5] = False
            side(u, w, v, before, sides[after][4])
        else:
            k = begins.get(w) if w in new else None
            if w in new:
                steps.append(5)
                older.append(len(order) - new[w])
            else:
                steps.append(1)
                meet(w, [new[u], new[v], new[behind]])
            if k is not None and sides[k][5]:                 # the rim is pinched in two there: what came before that corner now comes before this
                last = sides[k][3]
                side(u, w, v, before, k)
                side(w, v, u, last, after)
            else:
                side(w, v, u, side(u, w, v, before, after), after)
    return bytes(steps), np.array(older), np.array(order), np.array(around)


def square(N):
    N = np.where(np.isfinite(N).all(1, keepdims=True) & (np.abs(N).sum(1, keepdims=True) > 1e-6), N, [0.0, 1.0, 0.0])
    n = N / np.abs(N).sum(1, keepdims=True)
    q = n[:, :2].copy()
    low = n[:, 2] < 0
    q[low] = (1 - np.abs(n[low][:, 1::-1])) * np.where(n[low][:, :2] >= 0, 1, -1)
    return np.round(q * 127).astype(int) + 128


def few(W, bones):
    """The four bones that count, 255 in all."""
    i = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, i, 1)
    w = w / w.sum(1, keepdims=True)
    q = np.floor(w * 255 / 10).astype(int) * 10               # a twenty-fifth is fine enough, and far less to send
    q[:, 0] += 255 - q.sum(1)
    i = np.where(q > 0, i, 0)
    k = np.argsort(i, axis=1, kind='stable')                  # always in one order, so that a row is like the last
    return np.take_along_axis(i, k, 1), np.take_along_axis(q, k, 1)


def spun(s, doc, row, few, sorted_, names, step, start):
    """The cords and the fringe."""
    i, w = few(s['line.W'], names)
    P, each = s['line.P'], s['line.each']
    across = {k: np.round([(v + DROP) / SHEET[1], w_ / SHEET[1]], 5).tolist() for k, v, w_ in ((TABBY, 2.485, 0.030), (TWILL, 2.534, 0.018))}
    print('FAT', s['line.r'].max())
    doc['lines'] = dict(points=len(P), across=across, each=[[int(a), int(b), int(c), *np.round([u0 / SHEET[0], u1 / SHEET[0]], 4).tolist()] for a, b, c, u0, u1 in each], place=row(np.round((P - start) / step), 2), fat=row(np.round(s['line.r'][:, None] / 0.00002), 1), who=row(i, 1), much=row(w, 1), sort=row(sorted_(np.repeat(each[:, 2], each[:, 0].astype(int)), s['line.open']), 1), give=row(np.round(s['line.give'] / 0.0005) + 32768, 2))
    print('lines', len(each), 'of', len(P), 'points')


def main(figure, shape_, sheets, out):
    fig = json.load(open(figure))
    s, d = np.load(shape_), np.load(sheets + '/dressed.npz')
    worn = [f[:-2] for f in s.files if f.endswith('.V')]
    names, mine = list(s['names']), [n for n in NAMES if n in worn] + [n for n in worn if n not in NAMES + SPUN]      # not everybody has a mantle or a book roll
    get = lambda q, *ns: [s[n + '.' + q] for n in ns]        # noqa: E731
    step, start = 0.00016, np.array([-1.3, -0.05, -1.3])
    blobs, doc = [], dict(step=step, start=start.tolist(), bones=fig['bones'], pose=fig['pose'], act=fig['act'], meshes=[])

    def put(b):
        blobs.append(b)
        return sum(len(x) for x in blobs[:-1])

    def row(A, wide):
        return put(packed(A, wide))

    def sorted_(kind, open_):
        return np.stack([kind, np.round(open_.clip(0, 1) * 31)], 1)

    def mesh(name, V, N, uv, W, kind, open_, T, give=None):
        steps, older, order, around = walked(T)
        faces, near = sum(1 for s in steps if s), np.repeat(around[:, :1], 3, 1)
        V, N, uv, W, kind, open_ = [a[order] for a in (V, N, uv, W, kind, open_)]
        i, w = few(W, names)
        m = dict(name=name, corners=len(V), faces=faces, steps=len(steps), olds=len(older))
        m['walk'], m['older'] = put(steps), put((older & 255).astype(np.uint8).tobytes() + (older >> 8).astype(np.uint8).tobytes())
        m['place'], m['spot'] = put(grown(np.round((V - start) / step), 2, around)), put(grown(np.round(uv.clip(0, 1) * 8191), 2, around))
        if name == 'skin':
            m['lean'] = put(grown(square(unit(N)), 1, near))
        m['who'], m['much'], m['sort'] = [put(grown(a, 1, near)) for a in (i, w, sorted_(kind, open_))]
        if give is not None:                                  # those that move besides: which, and how far
            g = give[order]
            at = np.flatnonzero(np.abs(g).max(1) > step)
            m['gives'], m['which'], m['give'] = len(at), row(at[:, None], 2), row(np.round(g[at] / 0.0005) + 32768, 2)
            print('GIVES', len(at))
        doc['meshes'].append(m)
        print(name, len(V), 'corners', faces, 'triangles, told in', len(steps), 'steps and', len(older), 'older corners')
    off = np.cumsum([0] + [len(v) for v in get('V', *mine)[:-1]])
    give = np.concatenate([s['give'][:len(s['tunic.V'])], np.zeros((sum(len(v) for v in get('V', *mine[1:])), 3))]) if 'give' in s.files else None
    mesh('cloth', np.concatenate(get('V', *mine)), np.concatenate(get('N', *mine)), np.concatenate(get('uv', *mine)) / SHEET, np.concatenate(get('W', *mine)), np.concatenate(get('kind', *mine)), np.concatenate(get('open', *mine)), np.concatenate([t + o for t, o in zip(get('T', *mine), off)]), give)
    under = [(s[n + '.uv'] / SHEET) for n in mine if n.startswith('lining')]
    if under:                                                 # where on the sheet a lining lies, for check-skin.mjs: skin may lie over its edge
        doc['lining'] = [[*q.min(0).round(4).tolist(), *q.max(0).round(4).tolist()] for q in under]
    if 'line.P' in s.files:
        spun(s, doc, row, few, sorted_, names, step, start)
    mesh('skin', *[d['skin.' + q] for q in ('V', 'N', 'uv', 'W', 'kind', 'open', 'T')])
    sort = np.argsort(d['hair.sort'], kind='stable')
    h = {k[5:]: d[k][sort] for k in d.files if k.startswith('hair.')}
    doc['hair'] = dict(locks=len(sort), who=row(h['who'][:, None], 1), ends=row(np.round((np.concatenate([h['root'], h['mid'], h['tip']], 1) - np.tile(start, 3)) / step), 2), side=row(square(unit(h['side'])), 1), up=row(square(unit(h['up'])), 1), sort=row(np.stack([np.round(h['wide'] * 10000), h['sort']], 1), 1))
    if 'cost' in fig.get('person', {}):                       # milliseconds at 0.6, 0.9 and 2.2 m (shoot-cost.mjs): by them near.js knows whether two can be drawn at once
        doc['cost'] = fig['person']['cost']
    if 'eyes' in d.files:                                     # who reads: skin.py has worked out where their eyes are and how far they go
        doc['eyes'] = json.loads(str(d['eyes']))
    if 'table' in d.files:                                    # hair that is not the old man's (hair.py)
        doc['hair'].update(json.loads(str(d['table'])))
        grown_ = doc['hair']['grown']
        kind, level = h['sort'].astype(int) & 7, (h['sort'].astype(int) >> 3) & 3
        thick = np.round(h['wide'] * 10000) > np.where(kind == 2, np.where(level > 0, 60, 85), 55)      # as near.js has it
        many = {k: int(sum((16 * g['flat'] * thick + 2 * g['hairs'] * g['steps'])[kind == k])) for k, g in enumerate(grown_) if (kind == k).any()}
        print('HAIR', sum(many.values()), 'triangles, by kind', many, '' if sum(many.values()) <= 100000 else 'OVER 100000')
    head = json.dumps(doc, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    raw = len(head).to_bytes(4, 'little') + head + b''.join(blobs)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(gzip.compress(raw, 9, mtime=0))
    print('FILE', len(raw), 'raw', os.path.getsize(out), 'sent')


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
