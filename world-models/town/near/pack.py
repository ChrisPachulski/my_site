# He is written as one gzipped file for src/world/village/near.js: a line of JSON, its length before it, and then numbers in rows.
#   blender --background --factory-startup --python pack.py -- FIGURE.json SHAPE.npz SHEETS OUT/talk-a.near
# Each row of numbers is what it differs by from the one before it, its low bytes and then its high ones: that is what gzip makes small.
#   place   three of 16 bits, steps of 'step' metres from 'from'       lean   its normal, laid out on a square (octahedral), two of 8 bits
#   spot    two of 16 bits over the sheet                              bones  four bones and four weights of 8 bits, the weights sum 255
#   give    how far a corner of the tunic goes besides as his right arm rises, steps of half a millimetre; which: whose it is
#   sort    what it is of (shape.py) and how open it lies              face   the triangles
import gzip
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.environ['NEAR_LIBS'])
import numpy as np                                           # noqa: E402

from shape import SHEET                                      # noqa: E402
from wear import unit                                        # noqa: E402

NAMES = ('tunic', 'cord', 'mantle', 'fringe', 'sandalL', 'sandalR', 'belt', 'roll')


def packed(A, wide):
    """Rows of whole numbers as what each differs by from the last, byte by byte."""
    A = np.asarray(A, np.int64)
    d = np.diff(A, axis=0, prepend=0) & (0xFFFF if wide == 2 else 0xFF)
    planes = [((d >> (8 * j)) & 0xFF).astype(np.uint8).T.ravel() for j in range(wide)]
    return b''.join(p.tobytes() for p in planes)


def square(N):
    N = np.where(np.isfinite(N).all(1, keepdims=True) & (np.abs(N).sum(1, keepdims=True) > 1e-6), N, [0.0, 1.0, 0.0])
    n = N / np.abs(N).sum(1, keepdims=True)
    q = n[:, :2].copy()
    low = n[:, 2] < 0
    q[low] = (1 - np.abs(n[low][:, 1::-1])) * np.where(n[low][:, :2] >= 0, 1, -1)
    return np.round(q * 127).astype(int) + 128


def ordered(T, n):
    """The triangles so that each is near the last, and the corners as they are first met."""
    at = [[] for _ in range(n)]
    for i, t in enumerate(T):
        for v in t:
            at[v].append(i)
    done, out, stack = np.zeros(len(T), bool), [], []
    for s in range(len(T)):
        stack.append(s)
        while stack:
            i = stack.pop()
            if done[i]:
                continue
            done[i] = True
            out.append(i)
            for v in T[i]:
                stack += [j for j in at[v] if not done[j]]
    T = T[out]
    _, first = np.unique(T.ravel(), return_index=True)
    order = T.ravel()[np.sort(first)]
    new = np.zeros(n, int)
    new[order] = np.arange(len(order))
    return new[T], order


def few(W, bones):
    """The four bones that count, 255 in all."""
    i = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, i, 1)
    w = w / w.sum(1, keepdims=True)
    q = np.floor(w * 255 / 5).astype(int) * 5                 # a fiftieth is fine enough, and far less to send
    q[:, 0] += 255 - q.sum(1)
    i = np.where(q > 0, i, 0)
    k = np.argsort(i, axis=1, kind='stable')                  # always in one order, so that a row is like the last
    return np.take_along_axis(i, k, 1), np.take_along_axis(q, k, 1)


def main(figure, shape_, sheets, out):
    fig = json.load(open(figure))
    s, d = np.load(shape_), np.load(sheets + '/dressed.npz')
    names = list(s['names'])
    get = lambda q, *ns: [s[n + '.' + q] for n in ns]        # noqa: E731
    step, start = 0.00008, np.array([-1.3, -0.05, -1.3])
    blobs, doc = [], dict(step=step, start=start.tolist(), bones=fig['bones'], pose=fig['pose'], act=fig['act'], meshes=[])

    def row(A, wide):
        b = packed(A, wide)
        blobs.append(b)
        return sum(len(x) for x in blobs[:-1])

    def mesh(name, V, N, uv, W, kind, open_, T, give=None):
        T, order = ordered(T, len(V))
        V, N, uv, W, kind, open_ = [a[order] for a in (V, N, uv, W, kind, open_)]
        i, w = few(W, names)
        m = dict(name=name, corners=len(V), faces=len(T))
        m['place'], m['lean'], m['spot'] = row(np.round((V - start) / step), 2), row(square(unit(N)), 1), row(np.round(uv.clip(0, 1) * 65535), 2)
        m['who'], m['much'], m['sort'] = row(i, 1), row(w, 1), row(np.stack([kind, np.round(open_.clip(0, 1) * 255)], 1), 1)
        m['face'] = row(T, 2)
        if give is not None:                                  # those that move besides: which, and how far
            g = give[order]
            at = np.flatnonzero(np.abs(g).max(1) > step)
            m['gives'], m['which'], m['give'] = len(at), row(at[:, None], 2), row(np.round(g[at] / 0.0005) + 32768, 2)
            print('GIVES', len(at))
        doc['meshes'].append(m)
        print(name, len(V), 'corners', len(T), 'triangles')
    off = np.cumsum([0] + [len(v) for v in get('V', *NAMES)[:-1]])
    mesh('cloth', np.concatenate(get('V', *NAMES)), np.concatenate(get('N', *NAMES)), np.concatenate(get('uv', *NAMES)) / SHEET, np.concatenate(get('W', *NAMES)), np.concatenate(get('kind', *NAMES)), np.concatenate(get('open', *NAMES)), np.concatenate([t + o for t, o in zip(get('T', *NAMES), off)]), np.concatenate([s['give'], np.zeros((sum(len(v) for v in get('V', *NAMES[2:])), 3))]))
    mesh('skin', *[d['skin.' + q] for q in ('V', 'N', 'uv', 'W', 'kind', 'open', 'T')])
    sort = np.argsort(d['hair.sort'], kind='stable')
    h = {k[5:]: d[k][sort] for k in d.files if k.startswith('hair.')}
    doc['hair'] = dict(locks=len(sort), who=names.index('head'), ends=row(np.round((np.concatenate([h['root'], h['mid'], h['tip']], 1) - np.tile(start, 3)) / step), 2), side=row(square(unit(h['side'])), 1), up=row(square(unit(h['up'])), 1), sort=row(np.stack([np.round(h['wide'] * 10000), h['sort']], 1), 1))
    head = json.dumps(doc, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    raw = len(head).to_bytes(4, 'little') + head + b''.join(blobs)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(gzip.compress(raw, 9, mtime=0))
    print('FILE', len(raw), 'raw', os.path.getsize(out), 'sent')


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
