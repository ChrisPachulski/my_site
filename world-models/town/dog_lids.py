"""Eyelids for a low skin with open sockets: rims, a still ring about each ball with an almond in it, and lids, a shell that turns on the axis through both balls and comes down between ball and rim.
The eyes look so far to the side that their outer corner lies past that axis: a turn alone is good for a blink, and _SHUT, an offset in metres for each corner, added before the turn, makes it close truly.
blender -b --factory-startup --python dog_lids.py -- --skin SKIN.glb --out LIDS.glb [--turn 96] [--open 0.0] [--look PICTURE.png [--colour MAP.png]]
--turn: the bone's degrees when she lies; --open: how much of the eye is still open then.
SKIN.glb has a node "skin" with UVs and, in its scene's extras, eyes: at, r, look. LIDS.glb has the nodes lids and rims in the same metres and axes, with UVs on the skin's sheet: dark at the edge, as the skin is at its own.
"""
###############  what is asked  ###############
import argparse
import json
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

F32 = np.float32
SHUT = 96.0                                                                                                                     # degrees from open to shut
ALMOND = {'wide': 0.80, 'up': 0.57, 'down': 0.55, 'slant': 9.0}                                                                 # half the opening, in the ball's radius; degrees its outer corner is higher
RIM = ((0.0, 0.05), (0.05, 0.72), (0.4, 0.95), (1.1, 1.02), (2.2, 0.80), (3.8, 0.20), (5.6, -0.70))                             # mm out from the opening, mm over the ball
LID = ((0.0, 0.20), (0.0, 0.52), (0.5, 0.64), (2.0, 0.62), (4.5, 0.60), (8.0, 0.60), (12.0, 0.58), (16.0, 0.50), (20.0, 0.30))  # mm back from its edge, mm over the ball
ROUND, WIDE = 36, 14                                                                                                            # corners round a rim, across a lid


###############  files  ###############
def opened(path: str) -> tuple:
    """{node: (attributes, triangles)} and the scene's extras."""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    doc, blob = json.loads(b[20:20 + n]), b[28 + n:]

    def take(i: int) -> np.ndarray:
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        kind = {5126: F32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(blob, kind, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
    out = {}
    for m in doc['meshes']:
        p = m['primitives'][0]
        out[m['name']] = ({k: take(i) for k, i in p['attributes'].items()}, take(p['indices']).reshape(-1, 3).astype(int))
    return out, doc['scenes'][0].get('extras', {})


def closed(path: str, parts: dict, extras: dict) -> None:
    blob, views, access, meshes = b'', [], [], []

    def put(x: np.ndarray, kind: str, comp: int, target: int) -> int:
        nonlocal blob
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': x.nbytes, 'target': target})
        blob += x.tobytes()
        access.append({'bufferView': len(views) - 1, 'componentType': comp, 'count': len(x), 'type': kind, **({'min': x.min(axis=0).tolist(), 'max': x.max(axis=0).tolist()} if kind == 'VEC3' else {})})
        return len(access) - 1
    for name, (a, T) in parts.items():
        at = {k: put(np.ascontiguousarray(v, dtype=F32), 'VEC%d' % v.shape[1], 5126, 34962) for k, v in a.items()}
        meshes.append({'name': name, 'primitives': [{'attributes': at, 'indices': put(np.ascontiguousarray(T.ravel(), dtype=np.uint32), 'SCALAR', 5125, 34963)}]})
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(meshes))), 'extras': extras}], 'nodes': [{'name': m['name'], 'mesh': i} for i, m in enumerate(meshes)],
           'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    j = json.dumps(doc).encode()
    j += b' ' * (-len(j) % 4)
    blob += b'\0' * (-len(blob) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)


###############  small sums  ###############
def one(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def frame(e: dict) -> dict:
    """A ball in mm: its middle, its radius, the way it looks, the ways to its outer corner and up."""
    c, look = np.array(e['at']) * 1000, one(np.array(e['look'], dtype=float))
    x = one(np.cross([0, 1.0, 0], look))
    x = x * np.sign(x[2]) * -1                                                          # to the outer corner, which is the hinder one
    up = one(np.cross(look, x))
    up = up * np.sign(up[1])
    s = math.radians(ALMOND['slant'])
    return {'c': c, 'r': e['r'] * 1000, 'look': look, 'x': x * math.cos(s) + up * math.sin(s), 'y': up * math.cos(s) - x * math.sin(s), 'side': np.sign(c[0])}


def within(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """How far outside the almond a spot is, in radii of the ball: two arcs that meet at its corners."""
    w = ALMOND['wide']
    a, b = ((w * w + h * h) / (2 * h) for h in (ALMOND['up'], ALMOND['down']))
    return np.maximum(np.hypot(u, v + a - ALMOND['up']) - a, np.hypot(u, v - b + ALMOND['down']) - b)


def normals(V: np.ndarray, T: np.ndarray) -> np.ndarray:
    F = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return one(np.stack([np.bincount(T.ravel(), np.repeat(F[:, i], 3), len(V)) for i in range(3)], axis=1))


def woven(rows: int, cols: int, ring: bool) -> np.ndarray:
    """Triangles of a grid of corners, row by row."""
    j = np.arange(cols if ring else cols - 1)
    out = []
    for i in range(rows - 1):
        a, b, c, d = i * cols + j, i * cols + (j + 1) % cols, (i + 1) * cols + (j + 1) % cols, (i + 1) * cols + j
        out += [np.stack([a, b, c], axis=1), np.stack([a, c, d], axis=1)]
    return np.concatenate(out)


def faced(V: np.ndarray, T: np.ndarray, c: np.ndarray) -> np.ndarray:
    """The triangles turned so that most look away from c."""
    m = V[T].mean(axis=1) - c
    return T if (m * np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])).sum() > 0 else T[:, ::-1]


###############  where on the skin's sheet  ###############
def sheeted(e: dict, V: np.ndarray, T: np.ndarray, uv: np.ndarray, tree: BVHTree) -> tuple:
    """For a way round the look (radians from the outer corner) and mm out from the skin's own edge there: the sheet's spot. And how high the skin lies there."""
    edge = {}

    def hit(turn: float, a: float) -> tuple:
        d = e['look'] * math.cos(a) + (e['x'] * math.cos(turn) + e['y'] * math.sin(turn)) * math.sin(a)
        at, _, t, _ = tree.ray_cast(Vector(e['c'] + d * (e['r'] + 10)), Vector(-d), 10)      # from outside, for the skin's edge is turned in
        return at, t

    def spot(turn: float, out: float) -> np.ndarray:
        k = round(turn, 3)
        if k not in edge:
            edge[k] = next((a for a in np.radians(np.arange(20, 88, 1.0)) if hit(turn, a)[1] is not None), math.radians(60))
        for more in np.arange(0, 0.6, 0.02):
            at, t = hit(turn, edge[k] + 0.01 + out / e['r'] + more)
            if t is not None:
                break
        else:
            at, _, t, _ = tree.find_nearest(Vector(e['c'] + e['look'] * e['r']))
        p, q, s = V[T[t]]
        a, b, r = q - p, s - p, np.array(at) - p
        aa, ab, bb, ra, rb = a @ a, a @ b, b @ b, r @ a, r @ b
        z = max(aa * bb - ab * ab, 1e-12)
        i, j = (bb * ra - ab * rb) / z, (aa * rb - ab * ra) / z
        return uv[T[t]].T @ np.clip([1 - i - j, i, j], 0, 1)
    def skin(turn: float, a: float) -> float | None:
        """How far over the ball the skin is, a radians from the look."""
        at, t = hit(turn, a)
        return None if t is None else float(np.linalg.norm(np.array(at) - e['c'])) - e['r']
    return spot, skin


###############  rim and lid  ###############
def rimmed(e: dict, spot: callable, skin: callable) -> tuple:
    turn = np.arange(ROUND) * 2 * math.pi / ROUND
    s = np.linspace(0, 1.2, 1201)
    V, uv = [], []
    first = np.array([s[np.argmax(within(s * math.cos(t), s * math.sin(t)) > 0)] for t in turn])
    a0 = np.arcsin(np.clip(first, 0, 0.99))
    soft = lambda A: 0.5 * A + 0.25 * (np.roll(A, 1) + np.roll(A, -1))                  # noqa: E731
    begins = np.array([next((a for a in np.radians(np.arange(20, 88, 1.0)) if (skin(t, a) or 0) > 0.1), math.radians(75)) for t in turn])
    a0 = np.minimum(a0, begins - 0.5 / e['r'])                                          # where the skin itself reaches farther in, its edge is what the rim wraps
    for _ in range(3):
        a0 = np.minimum(a0, soft(a0))
    far = np.maximum(1.0, ((begins - a0) * e['r'] + 1.6) / RIM[-1][0])                  # where the skin begins farther out the ring is wider, so that no ball shows beyond it
    for _ in range(2):
        far = np.maximum(far, soft(far))
    for out, high in RIM:
        a = a0 + out * (1 + (far - 1) * min(1.0, out / 2.2)) / e['r']
        over = np.array([max(-9.0 if (h := skin(t, b + more / e['r'])) is None else h for more in ((0, 0.4, 0.8) if 0.01 < out < 2 else (0,))) for t, b in zip(turn, a)])  # near its edge the wall goes up before the skin does
        lift = np.interp(out, [0.05, 0.4, 1.1, 2.2, 3.8, 5.6], [0.05, 0.30, 0.42, 0.34, 0.12, -0.60])                                                                      # it runs out on the skin, and ends in it
        high = np.maximum(over + lift, high) if out < 3 else np.where(over > -5, over + lift, high)
        for _ in range(2 if out > 0.01 else 0):
            high = np.maximum(soft(np.broadcast_to(high, turn.shape)), over + lift) if out < 5 else soft(np.broadcast_to(high, turn.shape))
        high = np.broadcast_to(high, turn.shape)
        high = high[:, None]
        d = e['look'] * np.cos(a)[:, None] + (e['x'] * np.cos(turn)[:, None] + e['y'] * np.sin(turn)[:, None]) * np.sin(a)[:, None]
        V.append(e['c'] + d * (e['r'] + high))
        uv.append(np.array([spot(t, max(0.0, out - 0.45)) for t in turn]))
    V = np.concatenate(V)
    return V, np.concatenate(uv), faced(V, woven(len(RIM), ROUND, True), e['c'])


def lidded(e: dict, spot: callable, turn_: float, gape: float) -> tuple:
    """The shell as it lies open, its edge out of sight under the upper rim; the offset that shuts it; and how far, degrees, its edge is over the upper rim when it is open, at the least."""
    ways = lambda th, ph: np.stack([e['side'] * np.cos(th), np.sin(th) * np.sin(ph), np.sin(th) * np.cos(ph)], axis=-1)       # th from the axis, ph up from straight ahead
    th, ph = np.radians(np.arange(2, 140, 1.0)), np.radians(np.arange(-90, 120, 1.0))
    D = ways(*np.meshgrid(th, ph, indexing='ij'))
    inside = (within(D @ e['x'], D @ e['y']) < 0) & (D @ e['look'] > 0)
    has = np.nonzero(inside.any(axis=1))[0]
    lo, hi = np.array([ph[inside[i]].min() for i in has]), np.array([ph[inside[i]].max() for i in has])
    first = th[has][np.nonzero(hi < math.radians(84))[0][0]]                             # nearer the axis than that nothing it does would clear the opening
    span = np.linspace(first, th[has[-1]] + 0.12, WIDE)
    top = np.interp(span, th[has], hi)
    rest = np.maximum(np.interp(span, th[has], lo) - 0.10 + math.radians(SHUT), top + 0.10)
    for _ in range(3):
        rest[1:-1] = np.maximum(rest[1:-1], (rest[:-2] + 2 * rest[1:-1] + rest[2:]) / 4)
    spare = math.degrees((rest - top).min())
    wide = ALMOND['wide'] + 0.05
    across = np.linspace(wide, -wide, WIDE)
    v = np.linspace(-0.9, 0.9, 1801)
    low, high_ = np.zeros(WIDE), np.zeros(WIDE)
    for i, u in enumerate(np.clip(across, -ALMOND['wide'] * 0.995, ALMOND['wide'] * 0.995)):
        ok = v[within(np.full(len(v), u), v) < 0]
        low[i], high_[i] = ok.min(), ok.max()
    edge = low - 0.07 + (high_ - low) * gape
    S = []
    V, uv = [], []
    for back, high in LID:
        d = ways(span, rest + back / e['r'])
        V.append(e['c'] + d * (e['r'] + high))
        w = edge + (high_ + 0.16 - edge) * min(1.0, back / LID[-2][0])
        deep = np.sqrt(np.maximum(1 - across ** 2 - w ** 2, 0.02))
        f = one(e['x'] * across[:, None] + e['y'] * w[:, None] + e['look'] * deep[:, None])
        S.append(e['c'] + f * (e['r'] + high))
        row = []
        for t, h in zip(span, np.interp(span, th[has], hi)):
            v = ways(np.array(t), np.array(h))
            turn = math.atan2(max(0.15, float(v @ e['y'])), float(v @ e['x']))
            row.append(spot(turn, min(back * 0.45, 5.0)))
        uv.append(np.array(row))
    V = np.concatenate(V)
    return V, np.concatenate(uv), faced(V, woven(len(LID), WIDE, False), e['c']), turned(np.concatenate(S), e['c'], -turn_) - V, spare


def turned(V: np.ndarray, c: np.ndarray, degrees: float) -> np.ndarray:
    """Down over the ball, about the axis through both."""
    a = math.radians(degrees)
    q = V - c
    return c + np.stack([q[:, 0], q[:, 1] * math.cos(a) - q[:, 2] * math.sin(a), q[:, 1] * math.sin(a) + q[:, 2] * math.cos(a)], axis=1)


###############  a look at it  ###############
def shown(path: str, V: np.ndarray, T: np.ndarray, uv: np.ndarray, eyes: list, made: dict, turn_: float, colour: str) -> None:
    """Both eyes, open, at the end of a blink, and as they lie: in clay, or in the colours of the skin's sheet."""
    import OpenImageIO as oiio
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.render.resolution_x, s.render.resolution_y = 'BLENDER_WORKBENCH', 460, 380
    s.display.shading.light, s.display.shading.color_type, s.display.shading.show_cavity = 'STUDIO', 'VERTEX', True
    stand = lambda A: np.stack([A[..., 0], -A[..., 2], A[..., 1]], axis=-1)              # noqa: E731

    sheet = oiio.ImageBuf(colour).get_pixels(oiio.FLOAT)[..., :3] if colour else None

    def add(A: np.ndarray, F: np.ndarray, plain: tuple, u: np.ndarray | None = None) -> None:
        me = bpy.data.meshes.new('m')
        me.from_pydata(stand(A).tolist(), [], F.tolist())
        me.shade_smooth()
        C = np.tile(plain, (len(A), 1)) if sheet is None or u is None else np.column_stack([sheet[(u[:, 1] * len(sheet)).astype(int).clip(0, len(sheet) - 1), (u[:, 0] * len(sheet)).astype(int).clip(0, len(sheet) - 1)] ** 2.2, np.ones(len(A))])
        me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', C.astype(F32).ravel())
        o = bpy.data.objects.new('m', me)
        s.collection.objects.link(o)
    rows = []
    for shut, lies in ((0, 0), (SHUT, 0), (turn_, 1)):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        add(V, T, (0.72, 0.60, 0.48, 1), uv)
        for i, e in enumerate(eyes):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=e['r'], location=stand(e['c']), segments=48, ring_count=24)
            bpy.ops.object.shade_smooth()
            ball = bpy.context.object.data
            ball.color_attributes.new('c', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.tile([0.01, 0.007, 0.006, 1], len(ball.vertices)).astype(F32))
            P, F, u = made['rims'][i]
            add(P, F, (0.50, 0.38, 0.30, 1), u)
            P, F, off, u = made['lids'][i]
            add(turned(P + off * lies, e['c'], shut), F, (0.62, 0.48, 0.38, 1), u)
        row = []
        for e in eyes:
            for to in (e['look'], one(e['look'] * [0.35, 1, 1] + [0, 0.10, 0])):
                c = bpy.data.cameras.new('c')
                c.type, c.ortho_scale, c.clip_end = 'ORTHO', 46, 1e5
                o = bpy.data.objects.new('c', c)
                s.collection.objects.link(o)
                o.location = Vector(stand(e['c'] + to * 400))
                o.rotation_euler = Vector(stand(-to)).to_track_quat('-Z', 'Y').to_euler()
                s.camera, s.render.filepath = o, path
                bpy.ops.render.render(write_still=True)
                row.append(oiio.ImageBuf(path).get_pixels(oiio.FLOAT)[..., :3])
        rows.append(np.concatenate(row, axis=1))
    oiio.ImageBuf(np.ascontiguousarray(np.concatenate(rows))).write(path)


def main(args: argparse.Namespace) -> None:
    parts, ex = opened(args.skin)
    a, T = parts['skin']
    V, uv = a['POSITION'].astype(float) * 1000, a['TEXCOORD_0'].astype(float)
    tree = BVHTree.FromPolygons(V.tolist(), T.tolist())
    eyes, made, told = [frame(e) for e in ex['eyes']], {'rims': [], 'lids': []}, {}
    whole = {}
    for e in eyes:
        spot, skin = sheeted(e, V, T, uv, tree)
        r, l = rimmed(e, spot, skin), lidded(e, spot, args.turn, args.open)
        for name, (P, u, F) in (('rims', r), ('lids', l[:3])):
            made[name].append((P, F, l[3], u) if name == 'lids' else (P, F, u))
            whole.setdefault(name, []).append((P, u, F))
        bare = [c for c in l[0] if tree.ray_cast(Vector(c), Vector(one(c - e['c'])), 30)[0] is None and within((c - e['c']) @ e['x'] / e['r'], (c - e['c']) @ e['y'] / e['r']) > 0 and (c - e['c']) @ e['look'] > 0]
        told['left' if e['side'] > 0 else 'right'] = {'open lid over the opening, degrees': round(l[4], 1), 'its corners with no skin over them, open': len(bare)}
    out = {}
    for name, ps in whole.items():
        base = np.cumsum([0] + [len(p[0]) for p in ps])
        P, F = np.concatenate([p[0] for p in ps]), np.concatenate([p[2] + b for p, b in zip(ps, base)])
        out[name] = ({'POSITION': P / 1000, 'NORMAL': normals(P, F), 'TEXCOORD_0': np.concatenate([p[1] for p in ps])}, F)
        told[name + ', triangles'] = len(F)
    out['lids'][0]['_SHUT'] = np.concatenate([m[2] for m in made['lids']]) / 1000
    closed(args.out, out, {'turn': args.turn, 'eyes': ex['eyes'], 'shut': SHUT, 'lids': 'bone lids', 'rims': 'bone head'})
    print('LIDS ' + os.path.basename(args.skin) + ' ' + json.dumps(told), flush=True)
    if args.look:
        shown(args.look, V, T, uv, eyes, made, args.turn, args.colour)


def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    for k in ('skin', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--look', default='')
    p.add_argument('--colour', default='')
    p.add_argument('--turn', type=float, default=SHUT)
    p.add_argument('--open', type=float, default=0.0)
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


if __name__ == '__main__':
    main(asked())
