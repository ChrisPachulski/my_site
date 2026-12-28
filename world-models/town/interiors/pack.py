"""Packs a baked room (room.py's .npz) into the one file the site fetches: <id>-<mode>.room, gzipped, with its light map as WebP inside.

python3 pack.py <folder of .npz> <out folder> <id>-<mode> ...
"""
############### what it needs
import gzip
import io
import json
import struct
import sys

import numpy as np
from PIL import Image, ImageFilter


# GRAIN: metres a corner may move. TOP: the share of the light map's spots that is under white. FINE: the paints whose pattern lies one
# way, or draws a picture, by name in paints.py; the rest take theirs from where they are.
# A room may name meshes that are looked at from a hand's breadth (room.close): theirs are SMALL, and their light goes in steps of NEAR.
# LIKE: two corners of one spot that look this much the same way are one. DIM: how coarse a corner's light is, of 255.
GRAIN = 0.0018
SMALL = 0.0008
TOP = 99.7
QUALITY = 64
FINE = ['brick', 'plaster', 'flag', 'stone', 'oak', 'oakdark', 'boards', 'lacquer', 'card', 'back', 'walnut', 'walnutdark', 'deal', 'posthull', 'postroll', 'postweave']
LIKE = 0.97
DIM = 9
NEAR = 3


############### numbers that pack small
def steps(a: np.ndarray, bits: int) -> bytes:
    """Whole numbers, column by column, each as how far it is from the one before, zigzag; two-byte ones as low bytes, then high."""
    d = np.diff(a.astype(np.int64), axis=0, prepend=0)
    half = 1 << (bits - 1)
    d = (d + half) % (1 << bits) - half
    z = np.where(d < 0, -2 * d - 1, 2 * d).T.ravel()
    return z.astype(np.uint8).tobytes() if bits == 8 else (z & 255).astype(np.uint8).tobytes() + (z >> 8).astype(np.uint8).tobytes()


def walked(tri: np.ndarray) -> np.ndarray:
    """Triangles in the order a walk over the surface meets them."""
    rows = tri.tolist()
    across: dict = {}
    for i, t in enumerate(rows):
        for k in range(3):
            across.setdefault((t[k], t[(k + 1) % 3]), []).append(i)
    done, out = [False] * len(rows), []
    for start in range(len(rows)):
        i, turn, trail = start, 0, []
        while True:
            if not done[i]:
                done[i] = True
                t = rows[i]
                a, b, c = t[turn], t[(turn + 1) % 3], t[(turn + 2) % 3]
                out.append((a, b, c))
                trail += [(a, c), (c, b)] if len(out) % 2 else [(c, b), (a, c)]
            nxt = None
            while trail and nxt is None:
                p, q = trail.pop()
                nxt = next(((n, rows[n].index(p)) for n in across.get((p, q), ()) if not done[n]), None)
            if nxt is None:
                break
            i, turn = nxt
    return np.array(out, dtype=np.int64)


def welded(own: np.ndarray, nor: np.ndarray, flat: np.ndarray) -> np.ndarray:
    """Normals as whole numbers, those of one spot that look nearly the same way made one."""
    length = np.maximum(np.linalg.norm(nor, axis=1), 1e-9)
    n = nor / length[:, None]
    _, inv = np.unique(own, axis=0, return_inverse=True)
    order = np.argsort(inv.ravel(), kind='stable')
    out, where = n.copy(), inv.ravel()[order]
    for run in np.split(order, np.flatnonzero(np.diff(where)) + 1):
        left = run
        while len(left) > 1:
            like = n[left] @ n[left[0]] > LIKE
            mean = n[left[like]].sum(axis=0)
            out[left[like]] = mean / np.linalg.norm(mean)
            left = left[~like]
    return folded(out)


def folded(n: np.ndarray) -> np.ndarray:
    """A way as two numbers: the ball laid flat on a square."""
    p = n[:, :2] / np.abs(n).sum(axis=1)[:, None]
    under = (1 - np.abs(p[:, ::-1])) * np.where(p >= 0, 1, -1)
    return np.round(np.where(n[:, 2:] < 0, under, p) * 60).astype(np.int64)


def edged(tri: np.ndarray) -> tuple[bytes, bytes]:
    """Triangles, a byte each: which of the last fifteen edges it stands on (high), and its new corner (low: 0 the next one never seen, 1 to 14 one
    of the last fourteen, 15 spelled out). A triangle that stands on none is 240 and its three corners spelled out: how far each is under the next new one."""
    edges: list = []
    near: list = []
    new, codes, more = 0, bytearray(), []

    def met(v: int) -> int:
        nonlocal new
        if v == new:
            new += 1
            near.insert(0, v)
            return 0
        k = near.index(v) + 1 if v in near[:14] else 15
        if k == 15:
            more.append(new - v)
            near.insert(0, v)
        return k
    for a, b, c in tri.tolist():
        found = None
        for p, q, r in ((a, b, c), (b, c, a), (c, a, b)):
            at = next((i for i, e in enumerate(edges[:15]) if e == (q, p)), None)
            if at is not None and (found is None or at < found[0]):
                found = (at, p, q, r)
        if found:
            at, p, q, r = found
            codes.append(at << 4 | met(r))
            edges[:0] = [(q, r), (r, p)]
        else:
            codes.append(240)
            for v in (a, b, c):
                more.append(new - v)
                if v == new:
                    new += 1
                near.insert(0, v)
            edges[:0] = [(a, b), (b, c), (c, a)]
        del edges[24:], near[24:]
    far = np.array(more, dtype=np.int64)
    return bytes(codes), (far & 255).astype(np.uint8).tobytes() + (far >> 8).astype(np.uint8).tobytes()


def shone(light: np.ndarray, top: np.ndarray) -> np.ndarray:
    """Light as a byte: its square root, so the dark keeps its steps."""
    return np.round(np.sqrt(np.clip(light / top, 0, 1)) * 255)


############### one room
def pack(folder: str, out: str, name: str) -> None:
    raw = np.load(f'{folder}/{name}.npz')
    meta = json.loads(str(raw['meta']))
    maps = raw['map']
    lit = [m[m > 1e-6] for m in maps]
    corner = np.concatenate([raw['L:' + n] for n in meta['names']])
    top = np.array([max(1e-4, np.percentile(s, TOP) if len(s) else 0, np.percentile(corner[:, i], 99.5)) for i, s in enumerate(lit)])
    blobs: list = []
    meshes = []
    for n in meta['names']:
        pos, nor, uv, light, mat = (raw[f'{k}:{n}'] for k in 'PNULM')
        lo, hi = pos.min(axis=0), pos.max(axis=0)
        size = float((hi - lo).max()) or 1.0
        close = n in meta.get('close', [])
        grid = max(1, int(np.ceil(size / (SMALL if close else GRAIN))))
        q = np.round((pos - lo) / size * grid).astype(np.int64)
        mapped = mat[:, 2] == 1
        fine = np.isin(mat[:, 0], [meta['paints'].index(p) for p in FINE])[:, None]
        t = np.where(mapped[:, None], np.round(np.clip(uv, 0, 1) * 4095), np.where(fine, np.round(uv * 256) * 4, 0)).astype(np.int64)
        own = np.concatenate([q, t, mat[:, :2].astype(np.int64)], axis=1)
        m = welded(own, nor, fine[:, 0])
        k = np.concatenate([q, m, t, mat.astype(np.int64)], axis=1)
        _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
        many = np.bincount(inv)
        mean = np.stack([np.bincount(inv, light[:, c]) / many for c in range(3)], axis=1)      # corners that are one take the mean of their light
        tri = inv.reshape(-1, 3)
        tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
        tri = walked(tri)
        _, seen = np.unique(tri.ravel(), return_index=True)
        order = tri.ravel()[np.sort(seen)]
        rank = np.zeros(len(first), dtype=np.int64)
        rank[order] = np.arange(len(order))
        row = k[first][order]
        dim = NEAR if close else DIM
        lamp = (shone(mean[order], top) / dim).round() * dim
        sets = [(row[:, :3], 16), (row[:, 3:5], 8), (row[:, 5:7], 16), (row[:, 7:10], 8), (lamp, 8)]
        if len(order) > 65535:
            raise SystemExit(f'{name} {n}: {len(order)} corners are more than an index can number')
        codes, far = edged(rank[tri])
        body = b''.join(steps(a, b) for a, b in sets) + codes + far
        meshes.append(dict(name=n, corners=len(order), indices=len(tri) * 3, far=len(far) // 2, at=[round(float(v), 5) for v in lo], step=size / grid, bytes=len(body)))
        blobs.append(body)
        if len(sys.argv) > 1 and n == 'still':
            print('  ' + ', '.join(f'{what} {len(gzip.compress(steps(a, b), 9)) // 1024}' for what, (a, b) in zip(('spots', 'normals', 'places', 'own', 'light'), sets)) + f', triangles {len(gzip.compress(codes + far, 9)) // 1024} kB, of {len(order)} corners')
    strip = np.concatenate([shone(m, t) for m, t in zip(maps, top)])[:, :].astype(np.uint8)
    strip = np.concatenate([np.flipud(s) for s in np.split(strip, 3)])
    pic = io.BytesIO()
    Image.fromarray(strip).filter(ImageFilter.GaussianBlur(0.6)).convert('RGB').save(pic, 'WEBP', quality=QUALITY, method=6)
    head = json.dumps(dict(paints=meta['paints'], meshes=meshes, top=[float(v) for v in top], map=[len(pic.getvalue()), maps.shape[1]], pivots=meta['pivots'], spots=meta['spots']), separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    whole = struct.pack('<4sI', b'ROOM', len(head)) + head + b''.join(blobs) + pic.getvalue()
    packed = gzip.compress(whole, 9, mtime=0)
    with open(f'{out}/{name}.room', 'wb') as f:
        f.write(packed)
    tris = sum(m['indices'] for m in meshes) // 3
    print(f'PACKED {name}.room: {len(packed)} bytes ({len(pic.getvalue())} of them its light map), {tris} triangles, {sum(m["corners"] for m in meshes)} corners, {len(meshes)} meshes')


############### every room asked for
for each in sys.argv[3:]:
    pack(sys.argv[1], sys.argv[2], each)
