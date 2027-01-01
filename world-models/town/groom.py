"""A dog's coat and eyes for any dog's skin, from anyone's hand: strands for Cycles, and the three maps and guide hairs that src/world/village/fur.js asks for.
blender -b --factory-startup --python groom.py -- --mesh DOG(.glb .obj .blend .npz) [--marks MARKS.json] --out DIR [--low LOW.glb] [--dog poppy] [--litres 5.0]
    [--do maps,guides,strands,eyes,picture] [--object NAME] [--subdivide 0] [--share 1.0] [--view head,front,from-above,stone,side]
MARKS: spots on the skin in the mesh's own frame, z up: nose stop occiput jaw withers breast tailroot tailmid tailtip, and of the left side (or both, .L .R) eye earroot eartip
elbow wrist toes hip knee hock heel hindtoes. Vertex groups named as REGIONS (and nose, lips, inner) are taken in place of what the marks give.
--balls NAME,NAME: the eyeballs that came with the mesh; else the balls are fitted to the sockets. What it writes is in metres, in the mesh's own axes.
"""
###############  what is asked of a coat  ###############
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dog_lids import opened                                                             # noqa: E402

F32 = np.float32
REGIONS = ('muzzle', 'cheek', 'crown', 'ear', 'neck', 'breast', 'back', 'belly', 'legs', 'feet', 'tail')
BARE = ('nose', 'lips', 'nails', 'pads', 'inner')  # and the inner side of the ears; these only where they are marked, or a guess
FULL = 20.0                                        # mm of hair at a full blue in the comb map
SHEET = 1024
THROUGH = np.array([1.00, 0.86, 1.05])                                                  # what light that goes from hair to hair does to a colour in Cycles, undone: measured against the sheet
SEEN = np.array([1.20, 0.84, 0.76])                                                     # the same for colours taken from a picture: a coat of them, rendered, against the picture
STEPS = 7                                                                               # points of one hair

LONG = {'muzzle': 2.2, 'cheek': 2.8, 'crown': 2.8, 'ear': 4.2, 'neck': 7.5, 'breast': 8.0, 'back': 7.5, 'belly': 7.0, 'legs': 5.5, 'feet': 3.8, 'tail': 8.0}      # mm
DOGS = {
    'poppy': {
        'litres': 5.0,
        'colour': {'muzzle': '#bb6e3a', 'cheek': '#c0753e', 'crown': '#ba6b36', 'ear': '#8e4c28', 'neck': '#b86f3e', 'breast': '#c98d5e', 'back': '#ab6035', 'belly': '#bd8253', 'legs': '#ab6034', 'feet': '#b06a3f', 'tail': '#9c5d38',
                   'ridge': '#95552f', 'dark': '#22150f', 'inner': '#a4694a'},  # as the sheet of her has them, light taken out
        'soot': 0.075,                                                          # of the hairs along the back, how many are dark: singly, never in a patch
        'eye': {'r': 10.2, 'turn': 40.0, 'lift': 5.0, 'iris': ('#0d0705', '#1b0e09', '#060303'), 'white': '#2c1d17'},
        'rim': '#0e0806', 'nose': '#0d0c0d', 'collar': '#4b586b', 'lids': '#2a1a14', 'round': (1.85, 0.72, 0.28), 'smudge': 0.60, 'clean': 3.0, 'lidded': 0.5,
    },
    'ruby': {
        'litres': 6.8,
        'colour': {'muzzle': '#7a4a2c', 'cheek': '#1a1615', 'crown': '#161414', 'ear': '#171514', 'neck': '#161413', 'breast': '#181514', 'back': '#151313', 'belly': '#1d1917', 'legs': '#4a2c1a', 'feet': '#8a5530', 'tail': '#141212',
                   'ridge': '#131112', 'dark': '#0c0a0a', 'inner': '#2a2220'},
        'soot': 0.0,
        'eye': {'r': 11.3, 'turn': 40.0, 'lift': 5.0, 'iris': ('#120906', '#2a150d', '#070403'), 'white': '#2c1d17'},
        'rim': '#0a0707', 'nose': '#0d0c0d', 'collar': '#3d0f17', 'lids': '#0f0c0b', 'round': (1.10, 0.98, 0.90), 'smudge': 0.0, 'coat': ('#141315', 0.42, 0.66, 0.92), 'tan': np.array([0.80, 0.70, 0.56]), 'shine': 1.50, 'strap': 10.0,
    },
    'moose': {
        'litres': 8.2,
        'colour': {'muzzle': '#7a4526', 'cheek': '#3a241b', 'crown': '#38231b', 'ear': '#4a2f25', 'neck': '#352119', 'breast': '#3b251d', 'back': '#372219', 'belly': '#432c22', 'legs': '#5a3420', 'feet': '#83502c', 'tail': '#332018',
                   'ridge': '#331f17', 'dark': '#1c110c', 'inner': '#5a3c30'},
        'soot': 0.0,
        'eye': {'r': 12.0, 'turn': 40.0, 'lift': 5.0, 'iris': ('#22150b', '#46321c', '#0e0804'), 'white': '#3a2a22'},
        'rim': '#2a1813', 'nose': '#482d25', 'collar': '#0f4640', 'lids': '#3a231b', 'round': (1.35, 0.92, 0.70), 'smudge': 0.0, 'coat': ('#362119', 0.60, 0.78, 0.75), 'tan': np.array([0.88, 0.84, 0.76]), 'shine': 1.46, 'strap': 6.0, 'pupil': 0.31, 'clean': 9.0,
    },
}


###############  small sums  ###############
def ease(a: float, b: float, v: np.ndarray) -> np.ndarray:
    """0 at a, 1 at b, smooth between; a may be the greater."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def one(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a * b).sum(axis=-1)


def noise(P: np.ndarray, size: float, seed: int = 0) -> np.ndarray:
    """Smooth random numbers, -1 to 1, that change over size mm."""
    q = P / size + seed * 17.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P))
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                n = (i[:, 0] + x) * 73856093 ^ (i[:, 1] + y) * 19349663 ^ (i[:, 2] + z) * 83492791
                n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
                out += ((n % 10007) / 5003.0 - 1.0) * np.where(x, f[:, 0], 1 - f[:, 0]) * np.where(y, f[:, 1], 1 - f[:, 1]) * np.where(z, f[:, 2], 1 - f[:, 2])
    return out


def linear(c: str) -> np.ndarray:
    """A written colour as light."""
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def linear_(v: np.ndarray) -> np.ndarray:
    return np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)


def written(v: np.ndarray) -> np.ndarray:
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def along(P: np.ndarray, line: np.ndarray) -> tuple:
    """How far each spot is from a line of points, its nearest spot on it, and the line's way there."""
    best, near, way = np.full(len(P), 1e9), np.zeros((len(P), 3)), np.zeros((len(P), 3))
    for a, b in zip(line, line[1:]):
        ab = b - a
        t = np.clip((P - a) @ ab / max(float(ab @ ab), 1e-9), 0, 1)
        q = a + t[:, None] * ab
        d = np.linalg.norm(P - q, axis=1)
        m = d < best
        best[m], near[m], way[m] = d[m], q[m], one(ab)
    return best, near, way


###############  a skin, from whatever file  ###############
def read(path: str, name: str = '', subdivide: int = 0) -> dict:
    """V corners and T triangles in the file's own units, uv a triangle's corner (or None), groups a corner. Corners at one spot are made one."""
    if path.endswith('.npz'):
        z = np.load(path)
        Q = z['T' if 'T' in z.files else 'Q']
        T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if Q.shape[1] == 4 else Q
        more = {k: z[k] for k in ('guide', 'ring', 'balls', 'looks', 'marks') if k in z.files}
        return {'V': np.array(z['V'], dtype=float), 'T': T, 'uv': None, 'groups': {k[2:]: z[k].astype(float) for k in z.files if k.startswith('g_')}, **more}
    had = set(bpy.data.objects)
    if path.endswith('.blend'):
        with bpy.data.libraries.load(path) as (there, here):
            here.objects = [n for n in there.objects if not name or n == name]
        for o in here.objects:
            if o is not None and o.name not in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.link(o)
    elif path.endswith('.obj'):
        bpy.ops.wm.obj_import(filepath=path)
    else:
        bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in had]
    meshes = [o for o in new if o.type == 'MESH' and (not name or o.name == name)]
    if not meshes:
        raise SystemExit('no mesh %s in %s; there: %s' % (name, path, [o.name for o in new]))
    o = max(meshes, key=lambda m: len(m.data.polygons))
    bpy.context.view_layer.update()
    me = o.data.copy()
    me.transform(o.matrix_world)
    names = [g.name for g in o.vertex_groups]
    for k in [n for n in names if n in REGIONS + BARE]:
        w, i = np.zeros(len(me.vertices), dtype=F32), names.index(k)
        for v in me.vertices:
            for g in v.groups:
                if g.group == i:
                    w[v.index] = g.weight
        a = me.attributes.new('region_' + k, 'FLOAT', 'POINT')
        a.data.foreach_set('value', w)
    bm = bmesh.new()
    bm.from_mesh(me)
    size = max(max(v.co) for v in bm.verts) - min(min(v.co) for v in bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-5)
    bm.to_mesh(me)
    bm.free()
    if subdivide:
        p = bpy.data.objects.new('finer', me)
        bpy.context.scene.collection.objects.link(p)
        m = p.modifiers.new('finer', 'SUBSURF')
        m.levels = m.render_levels = subdivide
        me = bpy.data.meshes.new_from_object(p.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(p)
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    V, T, L = np.zeros(len(me.vertices) * 3), np.zeros(n * 3, dtype=np.int32), np.zeros(n * 3, dtype=np.int32)
    me.vertices.foreach_get('co', V)
    me.loop_triangles.foreach_get('vertices', T)
    me.loop_triangles.foreach_get('loops', L)
    uv = None
    if me.uv_layers:
        uv = np.zeros(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)[L].reshape(-1, 3, 2)
    groups = {}
    for k in REGIONS + BARE:
        a = me.attributes.get('region_' + k)
        if a:
            w = np.zeros(len(me.vertices), dtype=F32)
            a.data.foreach_get('value', w)
            groups[k] = w.astype(float)
    for x in new:
        bpy.data.objects.remove(x)
    return {'V': V.reshape(-1, 3), 'T': T.reshape(-1, 3).astype(np.int64), 'uv': uv, 'groups': groups}


def volume(V: np.ndarray, T: np.ndarray) -> float:
    return float(dot(V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() / 6)


def sided(marks: dict) -> dict:
    """Marks as points in mm of the common frame (x ahead, y its left, z up, 0 the ground under the withers), and how the file's frame comes to it."""
    M = {k: np.array(v, dtype=float) for k, v in marks.items() if isinstance(v, list)}
    ahead = (M['withers'] - M['tailroot']) * [1, 1, 0]
    ahead = one(ahead)
    R = np.stack([ahead, np.cross([0, 0, 1.0], ahead), [0, 0, 1.0]])
    M = {k: R @ v for k, v in M.items()}
    mid = float(np.mean([M[k][1] for k in ('withers', 'tailroot', 'nose')]))
    for k in [k for k in M if k.endswith('.L') and k[:-1] + 'R' not in M]:
        M[k[:-1] + 'R'] = (M[k] - [0, mid, 0]) * [1, -1, 1] + [0, mid, 0]
    return {'points': M, 'R': R, 'mid': mid}


def framed(raw: dict, marks: dict, litres: float) -> tuple:
    """The skin in the common frame, sized to hold so many litres, with its marks and what was measured of it."""
    f = sided(marks)
    V = raw['V'] @ f['R'].T
    T = raw['T']
    hold = volume(V, T)
    if hold < 0:
        T, hold = T[:, ::-1], -hold
    uv = raw['uv'] if raw['uv'] is None or volume(V, raw['T']) > 0 else raw['uv'][:, ::-1]
    size = (litres * 1e6 / hold) ** (1 / 3)
    base = np.array([f['points']['withers'][0], f['mid'], V[:, 2].min()])
    V = (V - base) * size
    M = {k: (v - base) * size for k, v in f['points'].items()}
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    _, times = np.unique(E, axis=0, return_counts=True)
    told = {'litres': round(litres, 3), 'scale to mm': round(size, 3), 'withers mm': round(float(M['withers'][2]), 1), 'breast to tail root mm': round(float(M['breast'][0] - M['tailroot'][0]), 1),
            'nose to tail root mm': round(float(np.linalg.norm(M['nose'] - M['tailroot'])), 1), 'open edges': int((times == 1).sum()), 'corners': len(V), 'triangles': len(T)}
    return {'V': V, 'T': T, 'uv': uv, 'N': normals(V, T), 'groups': raw['groups'], 'R': f['R'], 'base': base, 'size': size, 'guide': raw.get('guide')}, M, told


def normals(V: np.ndarray, T: np.ndarray) -> np.ndarray:
    F = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return one(np.stack([np.bincount(T.ravel(), np.repeat(F[:, i], 3), len(V)) for i in range(3)], axis=1))


def smoothed(T: np.ndarray, A: np.ndarray, times: int, share: float = 0.5) -> np.ndarray:
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    n = np.maximum(np.bincount(E.ravel(), minlength=len(A)), 1)[:, None]
    for _ in range(times):
        S = np.stack([np.bincount(E[:, 0], A[E[:, 1], i], len(A)) + np.bincount(E[:, 1], A[E[:, 0], i], len(A)) for i in range(A.shape[1])], axis=1)
        A = A + (S / n - A) * share
    return A


def rounds(s: dict, mm: float) -> int:
    """How many rounds of smoothed() carry about so far on this mesh."""
    e = np.median(np.linalg.norm(s['V'][s['T'][:, 0]] - s['V'][s['T'][:, 1]], axis=1))
    return int(np.clip((mm / e) ** 2 * 1.5, 1, 90))


###############  its regions, where no hand has painted them  ###############
def lines(M: dict) -> dict:
    """The lines that a dog's parts lie about, inside it."""
    head, skull = (M['stop'] + M['jaw']) / 2, M['occiput'] + (M['jaw'] - M['stop']) * 0.45
    base = M['withers'] * 0.52 + M['breast'] * 0.48
    out = {'muzzle': [[head, M['nose'] * 0.94 + head * 0.06]], 'head': [[skull, head]], 'neck': [[base, skull]],
           'trunk': [[base, (M['hip.L'] + M['hip.R']) / 2 * [1, 1, 1], M['tailroot'] * 0.6 + (M['hip.L'] + M['hip.R']) * 0.2]], 'tail': [[M['tailroot'], M['tailmid'], M['tailtip']]], 'legs': [], 'feet': [], 'ear': []}
    for s in ('.L', '.R'):
        out['legs'] += [[M['elbow' + s], M['wrist' + s]], [M['knee' + s], M['hock' + s], M['heel' + s]]]
        out['feet'] += [[M['wrist' + s] * 0.25 + M['toes' + s] * 0.75, M['toes' + s]], [M['heel' + s] * 0.4 + M['hindtoes' + s] * 0.6, M['hindtoes' + s]]]
        out['ear'].append([M['earroot' + s], M['eartip' + s]])
    return {k: [np.array(p) for p in v] for k, v in out.items()}


def thickness(s: dict, tree: BVHTree, most: float) -> np.ndarray:
    """How far through the dog it is from each corner straight in, mm."""
    out = np.full(len(s['V']), most)
    for i, (p, n) in enumerate(zip(s['V'], s['N'])):
        d = tree.ray_cast(Vector(p - n * 0.4), Vector(-n), most)[3]
        if d is not None:
            out[i] = d
    return out


def regioned(s: dict, M: dict, tree: BVHTree) -> tuple:
    """How much each corner is of each of REGIONS (they sum to 1), and the nearest line's distance and way for each part."""
    V, N, L = s['V'], s['N'], lines(M)
    long, face = np.linalg.norm(M['withers'] - M['tailroot']), np.linalg.norm(M['nose'] - M['occiput'])
    guess = {'muzzle': 0.10 * face, 'head': 0.20 * face, 'neck': 0.13 * long, 'trunk': 0.20 * long, 'legs': 0.055 * long, 'feet': 0.055 * long, 'tail': 0.03 * long, 'ear': 0.13 * face}
    near = {}
    for k, ways in L.items():
        each = [along(V, w) for w in ways]
        i = np.argmin([e[0] for e in each], axis=0)
        near[k] = tuple(np.stack([e[j] for e in each])[i, np.arange(len(V))] for j in range(3))
    thick = thickness(s, tree, 0.5 * face)
    S = np.stack([near[k][0] / guess[k] for k in L], axis=1)
    S[:, list(L).index('ear')] += 3 * ease(0.16 * face, 0.27 * face, thick)                # an ear is thin
    S[:, list(L).index('tail')] += 3 * ease(0.10 * long, 0.16 * long, thick)
    W = np.exp(-5 * (S - S.min(axis=1, keepdims=True)))
    part = dict(zip(L, (W / W.sum(axis=1, keepdims=True)).T))
    axis = one(M['stop'] - M['occiput'])
    up = one(np.cross(np.cross(axis, [0, 0, 1.0]), axis))
    high = (V - (M['stop'] + M['jaw']) / 2) @ up / np.linalg.norm(M['stop'] - M['jaw'])
    crown = ease(-0.10, 0.35, high)
    front = ease(M['breast'][0] - 0.17 * long, M['breast'][0] - 0.05 * long, V[:, 0]) * ease(0.95, 0.70, V[:, 2] / M['withers'][2])
    under = ease(0.05, 0.75, -N[:, 2]) * (1 - front)
    body = part['trunk'] + part['neck'] * front
    R = {'muzzle': part['muzzle'], 'cheek': part['head'] * (1 - crown), 'crown': part['head'] * crown, 'ear': part['ear'], 'neck': part['neck'] * (1 - front), 'breast': body * front,
         'back': part['trunk'] * (1 - front) * (1 - under), 'belly': part['trunk'] * (1 - front) * under, 'legs': part['legs'], 'feet': part['feet'], 'tail': part['tail']}
    painted = [k for k in REGIONS if k in s['groups']]
    if painted:
        given = np.clip(sum(s['groups'][k] for k in painted), 0, 1)
        R = {k: R[k] * (1 - given) + s['groups'].get(k, 0) for k in REGIONS}
    A = smoothed(s['T'], np.stack([R[k] for k in REGIONS], axis=1), rounds(s, 5.0))
    A = np.maximum(A, 0)
    A = A / np.maximum(A.sum(axis=1, keepdims=True), 1e-9)
    return dict(zip(REGIONS, A.T)), near


###############  how the hair lies, how long, how close  ###############
def combed(s: dict, M: dict, R: dict, near: dict, eyes: list) -> np.ndarray:
    """Which way the hair lies at each corner, along the skin."""
    V, N = s['V'], s['N']
    side = np.where(V[:, 1] > 0, 1.0, -1.0)
    long = np.linalg.norm(M['withers'] - M['tailroot'])
    axis = one(M['occiput'] - M['stop'])
    row = lambda x, y, z: one(np.stack([np.broadcast_to(x, len(V)), np.broadcast_to(y, len(V)) * side, np.broadcast_to(z, len(V))], axis=1).astype(float))      # noqa: E731
    down = ease(0.95, 0.0, N[:, 2])
    ear_way = near['ear'][2] + 0.45 * one(V - near['ear'][1]) * ease(0, 0.1 * long, near['ear'][0])[:, None]
    ways = {'muzzle': axis + row(0, 0.30, -0.10) * 0.3, 'crown': axis + row(0, 0.10, 0) * 0.1, 'cheek': axis + row(-0.1, 0.05, -1) * 0.45, 'ear': ear_way,
            'neck': -near['neck'][2], 'breast': row(-0.05, 0.45, -1), 'back': row(-1, 0, -0.10 - 0.70 * down), 'belly': row(-1, -0.25, 0),
            'legs': near['legs'][2] + [-0.12, 0, 0], 'feet': near['feet'][2] + [0, 0, -0.45], 'tail': near['tail'][2]}
    W = sum(np.broadcast_to(w, V.shape) * R[k][:, None] for k, w in ways.items())
    for a, b, d in (('elbow', None, row(-0.50, 0.05, -1)), ('hip', 'knee', row(-0.75, 0, -1))):                          # over shoulder and thigh it turns down
        for e in ('.L', '.R'):
            line = np.array([M[a + e], M[b + e] if b else M[a + e] * 0.45 + M['withers'] * 0.55])
            w = R['back'] * ease(0.24 * long, 0.08 * long, along(V, line)[0])
            W += (d - W) * w[:, None]
    for e in eyes:
        r = e['r']
        q = V - e['c']
        w = ease(r * 2.6, r * 1.1, np.linalg.norm(q, axis=1)) * (R['muzzle'] + R['crown'] + R['cheek'])
        away = one(q - e['look'] * dot(q, e['look'])[:, None])                          # hair that would run into the eye parts and goes round it
        W -= away * (np.minimum(dot(one(W), away) - 0.25, 0) * w)[:, None]
    for at, turn, wide in ((M['breast'] + [-0.03 * long, 0.065 * long, -0.02 * long], 1.0, 0.055 * long), (M['tailroot'] + [0.03 * long, 0.075 * long, -0.17 * long], -1.0, 0.05 * long)):      # the whorls
        flip = np.stack([np.ones(len(V)), side, np.ones(len(V))], axis=1)
        q = V * flip - at
        w = np.exp(-(np.linalg.norm(q, axis=1) / wide) ** 2) * (R['breast'] + R['back'] + R['neck'])
        W += (one(np.cross(N, q * flip) * (turn * side)[:, None] + 0.55 * q * flip) - W) * (0.45 * w)[:, None]
    W += np.cross(N, W) * (0.10 * noise(V, 34.0, 21) + 0.07 * noise(V, 11.0, 22))[:, None]
    W = one(W - N * dot(W, N)[:, None])
    W = smoothed(s['T'], W, rounds(s, 6.0), 0.6)
    return one(W - N * dot(W, N)[:, None])


def bending(s: dict, way: np.ndarray) -> np.ndarray:
    """How the skin curves away along the hair at each corner, 1/mm."""
    V, T = s['V'], s['T']
    N = one(smoothed(T, s['N'], 2))
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = np.concatenate([E, E[:, ::-1]])
    e, dN = V[E[:, 1]] - V[E[:, 0]], N[E[:, 1]] - N[E[:, 0]]
    a = dot(e, way[E[:, 0]])
    k = np.bincount(E[:, 0], dot(dN, way[E[:, 0]]) * a, len(V)) / np.maximum(np.bincount(E[:, 0], a * a, len(V)), 1e-6)
    return np.clip(smoothed(T, k[:, None], 4)[:, 0], -0.03, 0.16)


def prepared(s: dict, M: dict, R: dict, near: dict, eyes: list, strap: np.ndarray | None = None) -> dict:
    """Everything a hair or a texel needs of the corners about it, in one table: K columns by name."""
    V, N = s['V'], s['N']
    face = np.linalg.norm(M['nose'] - M['occiput'])
    way = combed(s, M, R, near, eyes)
    out = np.where(V[:, 1] > 0, 0.75, -0.75) * N[:, 1] + 0.35 * N[:, 0] + 0.55 * N[:, 2]      # an ear's outer side looks out, ahead and up
    inner = s['groups'].get('inner', R['ear'] * ease(0.10, -0.35, out))
    snout = np.linalg.norm(V - (M['nose'] - one(M['nose'] - M['stop']) * 0.045 * face), axis=1)
    nose = s['groups'].get('nose', ease(0.078 * face, 0.066 * face, snout))
    lips = s['groups'].get('lips', np.zeros(len(V)))
    lid = np.full(len(V), 60.0)
    for e in eyes:
        lid = np.minimum(lid, along(V, np.concatenate([e['lip'], e['lip'][:1]]))[0])
    long = sum(R[k] * LONG[k] for k in REGIONS)
    long = long + (2.8 - long) * inner
    long = long * (1 - 0.45 * R['muzzle'] * ease(0.20 * face, 0.09 * face, snout))
    long = np.where(lid < 7, np.minimum(long, 1.5 + 0.25 * lid), long)
    nails, pads = (s['groups'].get(n, np.zeros(len(V))) for n in ('nails', 'pads'))
    under = np.zeros(len(V)) if strap is None else ease(4.8, 4.0, along(V, np.concatenate([strap, strap[:1]]))[0])                       # what the collar covers
    bare = np.clip(np.maximum.reduce([nose, lips, nails, pads, under, ease(0.7, 0.3, lid)]), 0, 1)
    tone = np.ones((len(V), 3))
    if s['guide'] is not None:                                                          # the painting's own light and dark, against its mean in each region, less than half its hue and half its light, for there is light painted in
        A = linear_(s['guide'])
        mean = sum(R[k][:, None] * ((A * R[k][:, None]).sum(axis=0) / R[k].sum()) for k in REGIONS)
        A = np.maximum(A, 2e-3)
        light, usual = A @ [0.3, 0.6, 0.1], np.maximum(mean, 2e-3) @ [0.3, 0.6, 0.1]
        tint = (A / light[:, None]) / (np.maximum(mean, 2e-3) / usual[:, None])
        face_ = R['muzzle'] + R['cheek'] + R['crown'] + R['ear']                             # there its patches are painted light alone, and show as stains
        tone = smoothed(s['T'], np.clip(tint, 0.5, 1.6) ** (0.40 * (1 - 0.7 * R['ear']))[:, None] * np.clip(light / usual, 0.3, 1.12)[:, None] ** 0.55, rounds(s, 2.0))
        tone = 1 + (tone - 1) * (1 - 0.9 * np.clip(face_, 0, 1))[:, None]
    more = {} if s.get('paint') is None else {'paint': s['paint'], 'sure': s['sure']}
    flat = np.clip(R['muzzle'] + R['cheek'] + R['crown'] + 0.6 * R['ear'] + inner, 0, 1)      # where the coat lies close
    return {**more, 'flat': flat, 'pads': pads, 'way': way, 'bend': bending(s, way), 'inner': inner, 'nose': nose, 'lips': lips, 'nails': nails, 'tone': tone, 'lid': lid, 'long': long, 'bare': bare, 'snout': snout / face, 'bridge': np.exp(-(np.linalg.norm(V - M['stop'], axis=1) / (0.17 * face)) ** 2), 'tip': ease(0.75, 0.05, np.linalg.norm(V - M['tailtip'], axis=1) / np.linalg.norm(M['tailmid'] - M['tailtip']) / 2) * R['tail'], **{'r_' + k: R[k] for k in REGIONS}}



def held(s: dict, K: dict, t: np.ndarray, w: np.ndarray) -> tuple:
    """The skin's place and way out, and the table K, at spots w within triangles t."""
    T = s['T'][t]
    at = lambda A: (A[T] * (w[..., None] if A.ndim == 2 else w)).sum(axis=1)             # noqa: E731
    return at(s['V']), one(at(s['N'])), {k: at(A) for k, A in K.items()}


def painted(dog: dict, P: np.ndarray, N: np.ndarray, k: dict, strand: bool = True) -> tuple:
    """The coat's colour at each spot, as light, and how many hairs of a hundred are dark there. Asked by hairs and texels alike, so both are one coat; but a texel shows a picture's colour as it is, a strand in Cycles must be dyed deeper to look the same."""
    c = {n: linear(v) for n, v in dog['colour'].items()}
    C = sum(k['r_' + n][:, None] * c[n] for n in REGIONS)
    C = C * k['tone']
    dye = lambda C, to, w: C + (to - C) * np.clip(w, 0, 1)[:, None]                      # noqa: E731
    C = dye(C, c['ridge'], 0.55 * k['r_back'] * ease(0.35, 0.95, N[:, 2]))
    C = dye(C, c['inner'], 0.3 * k['inner'])
    C = C * (1 - 0.16 * np.maximum(k['bridge'], 0.8 * ease(26.0, 9.0, k['lid'])))[:, None]                                            # between and round the eyes the skin faces the light, and would look pale
    C = dye(C, c['dark'], 0.86 * k['r_muzzle'] * ease(0.29, 0.07, k['snout']) * ease(-0.5, 0.5, N[:, 2]))
    C = dye(C, linear(dog['lids']), 0.80 * ease(3.4, 0.5, k['lid']))
    C = dye(C, c['dark'], 0.45 * k['tip'])
    if 'paint' in k:                                                                    # the approved picture's own colour, wherever one shows the spot
        A = k['paint'].copy()
        brown = A @ [0.3, 0.6, 0.1]
        A = A + (brown[:, None] * dog['round'] - A) * (0.85 * ease(9.0, 4.0, k['lid']))[:, None]                               # round the eyes it is brown, not violet
        light = A @ [0.3, 0.6, 0.1]
        tan = ease(0.03, 0.10, light)
        if 'coat' in dog:                                                               # on a dark coat the picture's pale grey is shine, and the light is to make that anew
            sat = 1 - A.min(axis=1) / np.maximum(A.max(axis=1), 1e-4)
            base, lo, hi, much = dog['coat']
            shine = much * ease(hi, lo, sat) * ease(0.30, 0.14, light) * (1 - k['r_muzzle'] * ease(0.40, 0.0, N[:, 2]))      # but about the lips it is grey hair
            A = dye(A, linear(base) * np.clip(0.75 + 0.35 * np.log(np.maximum(light, 1e-3) / 0.02), 0.55, 1.35)[:, None], shine)
            light = A @ [0.3, 0.6, 0.1]
            tan = ease(0.03, 0.10, light)
        A = A * (1 + (SEEN * dog.get('tan', 1.0) - 1) * tan[:, None] if strand else 1.0)
        A = A * ((np.clip(light / 0.26, 0.05, 1.0) ** 0.30)[:, None] if strand else 1.0)       # light that goes from hair to hair fills the dark ones up
        A[:, 2] = np.minimum(A[:, 2], (0.62 + 0.6 * (1 - tan)) * A[:, 1])
        A[:, 0] = np.minimum(A[:, 0], 3.0 * A[:, 1])
        A = dye(A, c['dark'], dog['smudge'] * k['r_muzzle'] * ease(0.30, 0.09, k['snout']) * ease(0.0, 0.7, N[:, 2]))
        C = dye(C, A, k['sure'])
        C = dye(C, linear(dog['lids']), 0.7 * ease(1.6, 0.4, k['lid']))
        C = dye(C, linear('#3a2c27'), k['pads'])
    C = C * (1 + 0.05 * noise(P, 30.0, 31) + 0.03 * noise(P, 9.0, 32))[:, None]
    soot = dog['soot'] * k['r_back'] * ease(-0.10, 0.65, N[:, 2]) * (0.75 + 0.25 * noise(P, 60.0, 35)) + 0.3 * dog['soot'] * k['tip'] + 0.003
    return np.clip(C, 0.001, 1), soot


###############  eyes, dropped into the sockets there are  ###############
def looks(M: dict, dog: dict, s: str) -> np.ndarray:
    """The way the socket of side s faces."""
    ahead = one((M['nose'] - M['occiput']) * [1, 1, 0])
    out = one(np.cross([0, 0, 1.0], ahead)) * (1 if s == '.L' else -1)
    a, b = math.radians(dog['eye']['turn']), math.radians(dog['eye']['lift'])
    return one((ahead * math.cos(a) + out * math.sin(a)) * math.cos(b) + np.array([0, 0, math.sin(b)]))


def across(look: np.ndarray) -> tuple:
    x = one(np.cross([0, 0, 1.0], look))
    return x, np.cross(look, x)


def opening(tree: BVHTree, c: np.ndarray, r: float, look: np.ndarray, many: int = 72) -> tuple:
    """Round the look, how far out (radians) the lids begin as seen from c; their lip there; and just behind it the spot of their inner side nearest to c. nan where the way is never shut."""
    x, y = across(look)
    turn = np.arange(many) * 2 * math.pi / many
    at, spot, touch = np.full(many, np.nan), np.full((many, 3), np.nan), np.full((many, 3), np.nan)

    def hit(p: float, q: float) -> np.ndarray | None:
        v = look * math.cos(q) + (x * math.cos(p) + y * math.sin(p)) * math.sin(q)
        d = tree.ray_cast(Vector(c), Vector(v), r * 1.5)[3]
        return None if d is None or d < 0.6 * r else c + v * d
    for i, p in enumerate(turn):
        last = 0.0
        for q in np.radians(np.arange(4, 86, 2.0)):
            if hit(p, q) is not None:
                lo, hi = last, q
                for _ in range(7):
                    mid = (lo + hi) / 2
                    lo, hi = (lo, mid) if hit(p, mid) is not None else (mid, hi)
                at[i], spot[i] = hi, hit(p, hi)
                behind = [h for h in (hit(p, hi + math.radians(g)) for g in (0, 2, 4, 7, 10, 14)) if h is not None]
                touch[i] = min(behind, key=lambda h: np.linalg.norm(h - c))
                break
            last = q
    return at, spot, touch


def sphere(P: np.ndarray) -> tuple:
    b = np.linalg.lstsq(np.concatenate([2 * P, np.ones((len(P), 1))], axis=1), dot(P, P), rcond=None)[0]
    return b[:3], math.sqrt(b[3] + b[:3] @ b[:3])


def fitted(s: dict, M: dict, dog: dict, tree: BVHTree, side: str, ball: np.ndarray | None, look: np.ndarray | None = None) -> tuple:
    """An eye for one socket: its middle and radius, moved until the lids touch it all round; or None and what is wrong with the socket."""
    look = looks(M, dog, side) if look is None else look
    c, r = sphere(ball) if ball is not None else (M['eye' + side] - look * dog['eye']['r'], dog['eye']['r'])
    for _ in range(12):
        at, _, touch = opening(tree, c, r, look)
        ok = ~np.isnan(at)
        if ok.mean() < 0.8 or np.nanmedian(at) < math.radians(12):
            return None, 'no opening between lids at eye%s: %d of %d ways are open and then shut, half of them within %.0f degrees' % (side, ok.sum(), len(at), math.degrees(np.nanmedian(at)) if ok.any() else 0)
        q = touch[ok] - c
        d = np.linalg.norm(q, axis=1)
        if ball is not None:
            break
        step = np.linalg.lstsq(q / d[:, None], d - (r + 0.10), rcond=0.05)[0]
        c = c + 0.7 * step
        if np.linalg.norm(step) < 0.01:
            break
    at, spot, touch = opening(tree, c, r, look)
    ok = ~np.isnan(at)
    turn = np.arange(len(at))
    at = np.interp(turn, turn[ok], at[ok], period=len(at))
    for _ in range(3):
        at = 0.5 * at + 0.25 * (np.roll(at, 1) + np.roll(at, -1))
    x, y = across(look)
    p = turn * 2 * math.pi / len(at)
    V = look * np.cos(at)[:, None] + (x * np.cos(p)[:, None] + y * np.sin(p)[:, None]) * np.sin(at)[:, None]
    gap = np.linalg.norm(touch[ok] - c, axis=1) - r
    told = 'eye%s: r %.1f mm; lids off the ball by %.2f mm at the middle, %.2f at the most; opening %.0f by %.0f degrees' % (side, r, np.median(np.abs(gap)), np.abs(gap).max(), *(math.degrees(np.ptp(np.concatenate([at * f(p)]))) for f in (np.cos, np.sin)))
    return {'c': c, 'r': r, 'look': look, 'edge': c + V * (r + 0.12), 'lip': spot[ok], 'side': side}, told


def eyeball(e: dict, dog: dict, aim: np.ndarray | None = None) -> dict:
    """The ball with its cornea's bulge, painted: V, Q, C, and q, where each corner is round the way it looks (-1 to 1)."""
    look = e['look'] if aim is None else one(aim - e['c'])
    off = math.acos(np.clip(look @ e['look'], -1, 1))
    look = one(e['look'] + (look - e['look']) * min(1.0, math.radians(14) / max(off, 1e-6)))
    a, b = across(look)
    A, B = np.meshgrid(np.linspace(0, math.pi * 0.8, 120), np.arange(180) * 2 * math.pi / 180, indexing='ij')
    w = look * np.cos(A)[..., None] + (a * np.cos(B)[..., None] + b * np.sin(B)[..., None]) * np.sin(A)[..., None]
    V = e['c'] + w * (e['r'] + 0.08 * e['r'] * ease(0.86, 0.15, A))[..., None]
    deep, light, edge = (linear(k) for k in dog['eye']['iris'])
    ray = [noise(np.stack([np.cos(B).ravel() * f, np.sin(B).ravel() * f, A.ravel() * 3], axis=1), 1.0, 11).reshape(A.shape) for f in (9, 26)]
    m = np.clip(ease(0.46, 0.68, A) * 0.75 + 0.30 * ray[0] + 0.22 * ray[1], 0, 1)[..., None]
    C = deep * (1 - m) + light * m
    C = C + (edge - C) * ease(0.72, 0.86, A)[..., None]
    C = C + (linear(dog['eye']['white']) - C) * ease(0.93, 1.03, A)[..., None]
    C = C * ease(dog.get('pupil', 0.44), dog.get('pupil', 0.44) + 0.05, A + 0.012 * ray[1])[..., None] + 0.0012
    n, k = A.shape
    i, j = (v.ravel() for v in np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'))
    return {'V': V.reshape(-1, 3), 'Q': np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k], axis=1), 'C': C.reshape(-1, 3),
            'q': np.stack([np.sin(A) * np.cos(B), np.sin(A) * np.sin(B)], axis=-1).reshape(-1, 2)}


def rim(e: dict, thick: float = 0.17) -> dict:
    """The wet dark edge of the lids: a soft cord that lies on the ball and closes what is left between it and them."""
    P = e['edge']
    n = len(P)
    way = one(np.roll(P, -1, axis=0) - np.roll(P, 1, axis=0))
    out = one(P - e['c'])
    side = np.cross(way, out)
    t = np.arange(10) * 2 * math.pi / 10
    V = P[:, None] + (out[:, None] * np.sin(t)[None, :, None] + side[:, None] * np.cos(t)[None, :, None] * 1.5) * thick
    i, j = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(10), indexing='ij'))
    return {'V': V.reshape(-1, 3), 'Q': np.stack([i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) % n * 10 + (j + 1) % 10, (i + 1) % n * 10 + j], axis=1)}


###############  the hairs  ###############
def thickly(long: np.ndarray, bare: np.ndarray, inner: np.ndarray) -> np.ndarray:
    """Hairs a square cm: the shorter they are, the closer they must stand to hide the skin."""
    return 600 * np.clip(11.0 / np.maximum(long, 1.5), 0.8, 9.0) ** 1.20 * (1 - bare) * (1 - 0.55 * inner)


def raised(P: np.ndarray, tree: BVHTree) -> np.ndarray:
    """How far out each hair's tip must go, mm, for the hair to clear the skin: on a coarse or hollow one it would run under."""
    need = np.zeros(len(P))
    for step, part, clear in ((3, 0.57, 0.15), (6, 1.0, 0.25)):
        for i, p in enumerate(P[:, step].tolist()):
            at, n, _, _ = tree.find_nearest(p)
            short = clear - (Vector(p) - at).dot(n)
            if short > 0:
                need[i] = max(need[i], min(short / part, 4.0))
    return need


def strands(s: dict, K: dict, dog: dict, tree: BVHTree, share: float, seen: np.ndarray, rng: np.random.Generator) -> dict:
    """P the points of every hair (mm), C its colour, r half its thickness, and tri and w, the spot of skin it grows from, so that a rig can carry it."""
    V, T = s['V'], s['T']
    use = np.nonzero(seen[T].any(axis=1))[0]
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)[use] / 200
    many = thickly(K['long'], K['bare'], K['inner'])
    t = np.repeat(use, rng.poisson(area * many[T[use]].mean(axis=1) * share))
    u = rng.random((len(t), 2))
    u = np.where(u.sum(axis=1, keepdims=True) > 1, 1 - u, u)
    w = np.column_stack([1 - u.sum(axis=1), u])
    root, n, k = held(s, K, t, w)
    keep = rng.random(len(t)) > k['bare']
    t, w, root, n, k = t[keep], w[keep], root[keep], n[keep], {a: v[keep] for a, v in k.items()}
    C, soot = painted(dog, root, n, k)
    d = one(k['way'] - n * dot(k['way'], n)[:, None])
    N = len(root)
    lead = rng.choice(N, max(N // 16, 1), replace=False)                                 # one hair in so many leads the tuft round it
    tufts = KDTree(len(lead))
    for i, p in enumerate(root[lead]):
        tufts.insert(p, i)
    tufts.balance()
    near = np.array([tufts.find(p)[1] for p in root])
    gap = root[lead][near] - root
    gap = gap - n * dot(gap, n)[:, None]
    tuft, stray = rng.random(len(lead))[near], rng.random(N) < 0.009 - 0.006 * (k['r_muzzle'] + k['r_cheek'] + k['r_crown'])
    a = rng.normal(0, 0.10, N) + (tuft - 0.5) * 0.28 + stray * rng.normal(0, 0.40, N)
    side = np.cross(n, d)
    d = d * np.cos(a)[:, None] + side * np.sin(a)[:, None]
    long = k['long'] * np.clip(rng.normal(0.95, 0.15, N), 0.45, 1.35) * (0.90 + 0.20 * tuft) * np.where(stray, 1.15, 1)
    stand = 0.105 - 0.06 * k['flat'] - 0.03 * ease(0.6, 0.95, n[:, 2]) * k['r_back'] + 0.02 * k['r_breast']
    lift = stand * np.clip(rng.normal(1, 0.3, N), 0.2, 2.2) * (0.75 + 0.5 * rng.random(len(lead))[near]) * np.where(stray, 2.0, 1)
    pull = np.clip(rng.normal(0.40, 0.18, N), 0, 0.85) * ~stray
    sway, bend = rng.normal(0, 0.05, N), np.where(np.abs(k['bend']) < 1e-4, 1e-4, k['bend'])
    P = np.zeros((N, STEPS, 3), dtype=F32)
    for i, q in enumerate(np.linspace(0, 1, STEPS)):
        g = q * long
        P[:, i] = root + d * (np.sin(bend * g) / bend)[:, None] + n * ((np.cos(bend * g) - 1) / bend + long * lift * (1.9 * q - 0.95 * q * q) - 0.25)[:, None] + gap * (pull * q ** 1.4)[:, None] + side * (sway * long * q * q)[:, None]
    P += n[:, None].astype(F32) * (raised(P, tree)[:, None] * np.linspace(0, 1, STEPS)[None] ** 0.8)[..., None].astype(F32)
    C = C * (np.clip(rng.normal(1, 0.14, N), 0.45, 1.7) * (0.92 + 0.16 * rng.random(len(lead))[near]))[:, None] * np.stack([np.ones(N), 1 + rng.normal(0, 0.03, N), 1 + rng.normal(0, 0.06, N)], axis=1)
    dark = rng.random(N) < soot                                                         # each on its own, whatever its tuft does
    C[dark] = linear(dog['colour']['dark']) * (0.7 + 0.9 * rng.random(dark.sum()))[:, None]
    thick = np.interp(long, [2, 6, 14], [0.034, 0.041, 0.046]) * np.clip(rng.normal(1, 0.15, N), 0.6, 1.5) / math.sqrt(min(1.0, share))
    C = C * (THROUGH if 'paint' not in k else 1 + (THROUGH - 1) * (1 - k['sure'])[:, None])
    return {'P': P, 'C': np.clip(C, 0.002, 0.95), 'r': thick, 'tri': t, 'w': w, 'dark': dark}


def buried(g: dict, tree: BVHTree, rng: np.random.Generator, many: int = 4000) -> dict:
    """Of some hairs: how many end under the skin, and how high over it the others' tips are, mm."""
    i = rng.choice(len(g['P']), min(many, len(g['P'])), replace=False)
    high = []
    for p in g['P'][i][:, [3, 6]].reshape(-1, 3).astype(float):
        at, n, _, _ = tree.find_nearest(Vector(p))
        high.append((Vector(p) - at).dot(n))
    high = np.array(high).reshape(-1, 2)
    return {'hairs looked at': len(i), 'middle under the skin %': round(float((high[:, 0] < -0.05).mean() * 100), 1), 'tip under the skin %': round(float((high[:, 1] < -0.05).mean() * 100), 1), 'tip over it mm': round(float(np.median(high[:, 1])), 2)}


def guides(s: dict, K: dict, rng: np.random.Generator, many: int = 640) -> dict:
    """The few hairs the browser draws as cards, where a dog's outline is seen: root, normal, way, length mm, and the spot of skin."""
    V, T = s['V'], s['T']
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    want = {'ear': 2.6, 'tail': 5.0, 'breast': 4.0, 'neck': 1.6, 'back': 1.0, 'belly': 1.4, 'cheek': 1.0, 'crown': 1.0, 'legs': 1.0, 'muzzle': 0.0, 'feet': 0.0}
    p = area * (sum(K['r_' + k] * v for k, v in want.items()) * (1 - K['bare']))[T].mean(axis=1)
    t = rng.choice(len(T), many, p=p / p.sum())
    u = rng.random((many, 2))
    u = np.where(u.sum(axis=1, keepdims=True) > 1, 1 - u, u)
    w = np.column_stack([1 - u.sum(axis=1), u])
    root, n, k = held(s, K, t, w)
    d = one(one(k['way'] - n * dot(k['way'], n)[:, None]) + rng.normal(0, 0.12, (many, 3)))
    region = np.argmax(np.stack([k['r_' + r] for r in REGIONS]), axis=0)
    return {'root': root, 'normal': n, 'way': one(d - n * dot(d, n)[:, None]), 'long': k['long'] * rng.uniform(0.9, 1.35, many), 'tri': t, 'w': w, 'region': np.array(REGIONS)[region]}


def bristles(M: dict, K: dict, eyes: list, dog: dict, tree: BVHTree, rng: np.random.Generator) -> dict:
    """Whiskers in rows on the lip, hairs of the brow, lashes."""
    face = np.linalg.norm(M['nose'] - M['occiput'])
    axis = one((M['stop'] + M['jaw']) / 2 - M['nose'])
    out = one(np.cross(axis, [0, 0, 1.0]))
    out = out * np.sign(out[1])
    up = np.cross(out, axis)
    up = up * np.sign(up[2])
    dark, light = linear('#1a110c'), linear('#c9a884')
    P, C, r = [], [], []
    f = np.linspace(0, 1, STEPS)[:, None]

    def hair(root: np.ndarray, way: np.ndarray, long: float, thick: float, droop: float, colour: np.ndarray) -> None:
        way = one(way + rng.normal(0, 0.07, 3))
        P.append(root + way * long * f - np.array([0, 0, 1.0]) * long * droop * f * f + axis * long * 0.10 * f * f - way * 0.5)
        C.append(colour)
        r.append(thick)
    for sg in (1, -1):
        for row in range(4):
            for i in range(5):
                at = M['nose'] + axis * face * (0.10 + 0.032 * i + 0.010 * row) - up * face * (0.035 + 0.02 * row)
                hit = tree.ray_cast(Vector(at + out * sg * 0.3 * face), Vector(-out * sg), 0.3 * face)[0]
                if hit is not None:
                    hair(np.array(hit), axis * (0.35 + 0.1 * i) + out * sg + up * (0.10 - 0.22 * row), 16 + 4 * i + 3 * rng.random(), 0.07, 0.2, dark if rng.random() < 0.7 else light)
    for e in eyes:
        x, y = across(e['look'])
        for i in np.linspace(0, len(e['edge']) / 2, 34).astype(int):                    # the upper lid's half of the ring
            p = i * 2 * math.pi / len(e['edge'])
            hair(e['edge'][i] + y * 0.3, e['look'] * 0.9 + y * (0.35 + 0.2 * rng.random()) + x * 0.3 * math.cos(p), 3.2 + 1.4 * rng.random(), 0.030, -0.3, dark)
        for i in range(4):
            hit = tree.find_nearest(Vector(e['c'] + y * e['r'] * (1.45 + 0.4 * rng.random()) + e['look'] * 3 + x * rng.normal(0, 3.5)))[0]
            hair(np.array(hit), y + e['look'] * 0.5 + x * rng.normal(0, 0.45), 9 + 9 * rng.random(), 0.036, 0.4, dark)
    return {'P': np.array(P, dtype=F32), 'C': np.array(C), 'r': np.array(r)}


###############  the browser's maps  ###############
def sheeted(low: dict) -> dict:
    """Which triangle each texel is of, and where in it; the sheet's own ways u and v on the skin. Rows go up, as v does."""
    uv, T, V = low['uv'] * SHEET, low['T'], low['V']
    G, W = np.full((SHEET, SHEET), -1), np.zeros((SHEET, SHEET, 3))
    for i, t in enumerate(uv):
        lo, hi = np.floor(t.min(axis=0) - 1).astype(int).clip(0, SHEET - 1), np.ceil(t.max(axis=0) + 1).astype(int).clip(0, SHEET - 1)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + 0.5, np.arange(lo[1], hi[1] + 1) + 0.5)
        a, b = t[1] - t[0], t[2] - t[0]
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-9:
            continue
        p, q = ((X - t[0, 0]) * b[1] - (Y - t[0, 1]) * b[0]) / det, ((Y - t[0, 1]) * a[0] - (X - t[0, 0]) * a[1]) / det
        w = np.stack([1 - p - q, p, q], axis=-1)
        ok = w.min(axis=-1) > -0.75 / max(1.0, math.sqrt(abs(det)))
        y, x, inside = Y.astype(int)[ok], X.astype(int)[ok], w[ok].min(axis=-1) >= 0
        new = (G[y, x] < 0) | inside
        G[y[new], x[new]], W[y[new], x[new]] = i, w[ok][new]
    e, f = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    a, b = low['uv'][:, 1] - low['uv'][:, 0], low['uv'][:, 2] - low['uv'][:, 0]
    det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]
    tu, tv = (e * b[:, 1:] - f * a[:, 1:]) / det, (f * a[:, :1] - e * b[:, :1]) / det
    wide = np.linalg.norm(tu, axis=1)
    return {'tri': G, 'w': np.clip(W, 0, 1), 'u': one(tu), 'v': one(tv), 'wide': float(np.median(wide)), 'mm': np.clip(wide, np.median(wide) / 4, np.median(wide) * 3) / SHEET}


def drawn(total: np.ndarray, dirs: np.ndarray, on: np.ndarray, steps: np.ndarray, over: dict) -> np.ndarray:
    """Values of the sheet drawn out along the hair, both ways, as many steps as each texel asks; at a piece's edge the hair goes on where the next piece begins."""
    y0, x0 = np.nonzero(on)
    out, many = total[on].copy(), np.ones(len(y0))
    for s in (-1, 1):
        x, y = x0 + 0.5, y0 + 0.5
        for n in range(int(steps.max())):
            i, j = y.astype(int).clip(0, SHEET - 1), x.astype(int).clip(0, SHEET - 1)
            d = dirs[i, j]
            x, y = x + s * d[:, 0], y + s * d[:, 1]
            a, b = y.astype(int).clip(0, SHEET - 1), x.astype(int).clip(0, SHEET - 1)
            off = ~on[a, b]
            to = over[s][i[off], j[off]]
            a[off], b[off] = to // SHEET, to % SHEET
            y[off], x[off] = a[off] + 0.5, b[off] + 0.5
            go = n < steps
            out += total[a, b] * go
            many += go
    return out / many


def crossed(P: np.ndarray, way: np.ndarray, dirs: np.ndarray, on: np.ndarray, mm: np.ndarray) -> dict:
    """For each texel, the one a hair comes to that steps on from it (1) or back (-1) over a seam: numbered by rows, itself where there is no seam."""
    y, x = np.nonzero(on)
    tree = KDTree(len(P))
    for i, p in enumerate(P):
        tree.insert(p, i)
    tree.balance()
    out = {}
    for s in (-1, 1):
        to = np.arange(SHEET * SHEET).reshape(SHEET, SHEET)
        near = np.zeros(len(P), dtype=bool)
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            near |= ~on[(y + a).clip(0, SHEET - 1), (x + b).clip(0, SHEET - 1)]
        for i in np.nonzero(near)[0]:
            j = tree.find(P[i] + s * way[i] * mm[i] * 1.5)[1]
            to[y[i], x[i]] = y[j] * SHEET + x[j]
        out[s] = to
    return out


def grown(I: np.ndarray, on: np.ndarray, many: int) -> tuple:
    """A picture carried many texels past its pieces' edges, and where it then is."""
    I, left = I.copy(), on.copy()
    for _ in range(many):
        for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            to = np.roll(left, d, axis=a) & ~left
            I[to] = np.roll(I, d, axis=a)[to]
            left |= to
    return I, left


def lidded(C: np.ndarray, P: np.ndarray, eyed: list, dog: dict) -> tuple:
    """The coat's colours with the eyes' own surroundings drawn in from the coat outside them; and how much each spot is the bare dark rim."""
    C, bare = C.copy(), np.zeros(len(P))
    for e in eyed:
        r = np.concatenate([e['rim'] + (np.roll(e['rim'], -1, axis=0) - e['rim']) * f for f in np.arange(8) / 8])
        q = np.nonzero(np.linalg.norm(P - e['c'], axis=1) < 34)[0]
        far = np.linalg.norm(P[q][:, None] - r[None], axis=2).min(axis=1)
        inside = (np.linalg.norm(P[q] - e['c'], axis=1) - e['r'] < 0.42) & ((P[q] - e['c']) @ e['look'] > 0)
        out = q[(far > e['clean']) & (far < e['clean'] + 5) & ~inside][::3]
        if 'coat' in dog:                                                               # a tan spot on the brow is no measure for the dark round the eye
            light = C[out] @ [0.3, 0.6, 0.1]
            out = out[light < 1.5 * np.median(light)]
        fix = q[(far < e['clean'] + 2)]
        w = np.exp(-(np.linalg.norm(P[fix][:, None] - P[out][None], axis=2) / 5.0) ** 2) + 1e-12
        mean = (w @ C[out]) / w.sum(axis=1, keepdims=True)
        C[fix] += (mean - C[fix]) * (dog.get('lidded', 1.0) * ease(e['clean'] + 2, e['clean'] - 2, far[far < e['clean'] + 2]))[:, None]
        soft = ease(3.2, 0.6, far) * 0.45
        C[q] += (linear(dog['lids']) - C[q]) * soft[:, None]
        bare[q] = np.maximum(bare[q], np.where(inside, 1.0, ease(0.95, 0.35, far)))
    return C, bare


def landed(V: np.ndarray, s: dict, tree: BVHTree) -> tuple:
    """The size, the turn and the shift that lay a coarse mesh of the same dog, whatever its units and stance, on the fine skin: V @ (k R).T + t; and how far off it then lies, mm: middle, most."""
    span = lambda A: (A.min(axis=0), A.max(axis=0))                                      # noqa: E731
    (a, b), (c, d) = span(V), span(s['V'])
    k = float(np.linalg.norm(d - c) / np.linalg.norm(b - a))
    t = (c + d) / 2 - k * (a + b) / 2
    A = k * np.eye(3)
    for _ in range(60):
        P = V @ A.T + t
        Q = np.array([tree.find_nearest(Vector(p))[0] for p in P])
        off = np.linalg.norm(Q - P, axis=1)
        w = (off <= np.percentile(off, 85))[:, None]                                     # the nose and the lids were made anew, and pull no weight
        mv, mq = (V * w).sum(axis=0) / w.sum(), (Q * w).sum(axis=0) / w.sum()
        U, S_, W = np.linalg.svd((w * (Q - mq)).T @ (V - mv))
        turn = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ W))])
        A = float((S_ * np.diag(turn)).sum() / (w * (V - mv) ** 2).sum()) * (U @ turn @ W)
        t = mq - A @ mv
    off = np.array([tree.find_nearest(Vector(p))[3] for p in V @ A.T + t])
    return A, t, [round(float(np.median(off)), 2), round(float(off.max()), 2)]


def baked(low: dict, s: dict, K: dict, dog: dict, tree: BVHTree, rng: np.random.Generator, eyed: list) -> tuple:
    """colour (no light in it), normal (red, green; in its blue, 1 less how wet) and comb (way on the sheet; length, 1 for FULL): fur.js's three, rows from the top."""
    m = sheeted(low)
    on = m['tri'] >= 0
    g, w = m['tri'][on], m['w'][on]
    w = w / w.sum(axis=1, keepdims=True)
    P, N = (low['V'][low['T'][g]] * w[..., None]).sum(axis=1), one((low['N'][low['T'][g]] * w[..., None]).sum(axis=1))
    t, at = np.zeros(len(P), dtype=int), np.zeros((len(P), 3))
    far = 0.0
    for i, (p, n) in enumerate(zip(P, N)):
        q, f, j, d = tree.find_nearest(Vector(p))
        if d > 0.3 and f.dot(Vector(n)) < 0:                                            # the other side of an ear
            hit = tree.ray_cast(Vector(p + n * 3), Vector(-n), 8)
            if hit[0] is not None and hit[1].dot(Vector(n)) > 0:
                q, f, j, d = hit
        t[i], at[i] = j, q
        far = max(far, float(np.linalg.norm(at[i] - p)))
    A = s['V'][s['T'][t]]
    e, f_, h = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], at - A[:, 0]
    ee, ef, ff, he, hf = dot(e, e), dot(e, f_), dot(f_, f_), dot(h, e), dot(h, f_)
    det = np.maximum(ee * ff - ef * ef, 1e-12)
    b, c = (ff * he - ef * hf) / det, (ee * hf - ef * he) / det
    bary = np.clip(np.stack([1 - b - c, b, c], axis=1), 0, 1)
    Q, Nd, k = held(s, K, t, bary / bary.sum(axis=1, keepdims=True))
    C, soot = painted(dog, Q, Nd, k, False)
    if eyed:
        C, k['rim'] = lidded(C, (low['eyed'][low['T'][g]] * w[..., None]).sum(axis=1), eyed, dog)
    else:
        k['rim'] = ease(1.3, 0.5, k['lid'])
    way = one(k['way'] - N * dot(k['way'], N)[:, None])
    flat = one(np.stack([dot(way, m['u'][g]), dot(way, m['v'][g])], axis=1))
    dirs = np.zeros((SHEET, SHEET, 2))
    dirs[on] = flat
    mm = m['mm'][g]
    over = crossed(P, way, dirs, on, mm)
    grain = np.zeros((SHEET, SHEET))
    grain[on] = noise(P, 0.9, 51) * 0.6 + noise(P, 1.7, 52) * 0.4
    lock = drawn(grain, dirs, on, np.clip(6 / mm, 3, 24), over)
    lock = np.clip((lock - lock.mean()) / lock.std(), -2.5, 2.5)
    seeds = np.zeros((SHEET, SHEET))
    seeds[on] = rng.random(on.sum()) < soot * 0.30 * mm * mm                             # single dark hairs, each a line one texel wide
    steps = np.clip(3.5 / mm, 2, 14)
    dark = np.clip(drawn(seeds, dirs, on, steps, over) * (2 * np.ceil(steps) + 1), 0, 1)
    furry = ease(0.8, 3.5, k['long']) * (1 - k['bare'])
    C = C * (1 + 0.055 * lock * furry)[:, None]
    C = C + (linear(dog['colour']['dark']) - C) * (dog.get('single', 0.35) * dark * furry)[:, None]
    for name, mask in (('nose', k['nose']), ('rim', np.maximum.reduce([k['lips'], k['nails'], k['rim']]))):
        C = C + (linear(dog[name]) - C) * np.clip(mask, 0, 1)[:, None]
    high = np.zeros((SHEET, SHEET))
    high[on] = lock * furry
    gy, gx = np.gradient(grown(high, on, 3)[0])
    gx, gy = gx[on] * 0.115 / mm, gy[on] * 0.115 / mm
    for e in eyed:                                                                      # there the low skin has its new lids, and the fine skin's old ones would shade them wrongly
        Nd = one(Nd + (N - Nd) * ease(e['r'] + 20, e['r'] + 10, np.linalg.norm(P - e['c'], axis=1))[:, None])
    bend = np.stack([dot(Nd, m['u'][g]), dot(Nd, m['v'][g]), np.maximum(dot(Nd, N), 0.2)], axis=1)
    normal = one(bend + np.stack([-gx, -gy, 0 * gx], axis=1))
    wet = np.maximum(k['rim'], 0.7 * np.maximum(k['nose'], k['lips']))
    long = k['long'] * (1 - np.maximum(k['bare'], k['rim']))
    maps = {'colour': written(C), 'normal': np.column_stack([normal[:, :2] * 0.5 + 0.5, 1 - wet]), 'comb': np.column_stack([flat * 0.5 + 0.5, np.clip(long / FULL, 0, 1)])}
    rest = {'colour': written(C).mean(axis=0), 'normal': [0.5, 0.5, 1.0], 'comb': [0.5, 0.5, 0.0]}
    out = {}
    for name, v in maps.items():
        I = np.zeros((SHEET, SHEET, 3))
        I[on] = v
        I, left = grown(I, on, 12)                                                      # past a piece's edge what is nearest it, or its seams show
        I[~left] = rest[name]
        out[name] = I[::-1]
    told = {'of the sheet %': round(float(on.mean() * 100), 1), 'mm a texel': np.percentile(mm, [5, 50, 95]).round(2).tolist(), 'sheet m wide': round(m['wide'] / 1000, 3), 'farthest from the fine skin mm': round(far, 2),
            'mean colour': '#%02x%02x%02x' % tuple(int(v * 255) for v in written(C).mean(axis=0)), 'hair mm, least middle most': [round(float(v), 1) for v in np.percentile(long[k['bare'] < 0.1], [1, 50, 99])], 'dark hair %': round(float(dark[k['r_back'] > 0.5].mean() * 100), 1)}
    return out, told


def saved(path: str, I: np.ndarray) -> None:
    import OpenImageIO as oiio
    f = oiio.ImageOutput.create(path)
    f.open(path, oiio.ImageSpec(I.shape[1], I.shape[0], 3, oiio.UINT8))
    f.write_image(np.ascontiguousarray((np.clip(I, 0, 1) * 255 + 0.5).astype(np.uint8)))
    f.close()


###############  into Blender, for a still  ###############
def attribute(data: bpy.types.ID, name: str, kind: str, where: str, field: str, A: np.ndarray) -> None:
    a = data.attributes.get(name) or data.attributes.new(name, kind, where)
    a.data.foreach_set(field, np.asarray(A, dtype=F32).ravel())


def meshed(name: str, V: np.ndarray, Q: np.ndarray, material: bpy.types.Material, **values: np.ndarray) -> bpy.types.Object:
    m = bpy.data.meshes.new(name)
    m.from_pydata((V / 1000).tolist(), [], Q.tolist())
    m.shade_smooth()
    for k, A in values.items():
        if A.ndim == 2:
            attribute(m, k, 'FLOAT_COLOR', 'POINT', 'color', np.column_stack([A, np.ones(len(A))]))
        else:
            attribute(m, k, 'FLOAT', 'POINT', 'value', A)
    m.materials.append(material)
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def stranded(name: str, g: dict, material: bpy.types.Material, taper: float = 0.25) -> bpy.types.Object:
    c = bpy.data.hair_curves.new(name)
    n = len(g['P'])
    c.add_curves([STEPS] * n)
    attribute(c, 'position', 'FLOAT_VECTOR', 'POINT', 'vector', g['P'] / 1000)
    shape = np.interp(np.linspace(0, 1, STEPS), [0, 0.45, 1], [0.9, 1.0, taper])
    attribute(c, 'radius', 'FLOAT', 'POINT', 'value', (g['r'][:, None] * shape[None]) / 1000)
    attribute(c, 'tint', 'FLOAT_COLOR', 'CURVE', 'color', np.column_stack([g['C'], np.ones(n)]))
    c.materials.append(material)
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    return o


def material(name: str) -> tuple:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')

    def node(kind: str, **inputs: object) -> bpy.types.Node:
        n = t.nodes.new(kind)
        for k, v in inputs.items():
            s = n.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket):
                t.links.new(v, s)
            else:
                s.default_value = v
        return n
    return m, t, out, node


def named(node: object, name: str) -> bpy.types.Node:
    a = node('ShaderNodeAttribute')
    a.attribute_name = name
    return a


def hair_material(name: str, rough: float, round_: float, coat: float = 0.0, ior: float = 1.38) -> bpy.types.Material:
    m, t, out, node = material(name)
    h = node('ShaderNodeBsdfHairPrincipled')
    h.model = 'CHIANG'
    h.parametrization = 'COLOR'
    tint, info = named(node, 'tint'), node('ShaderNodeHairInfo')
    ramp = node('ShaderNodeMapRange', Value=info.outputs['Intercept'])
    ramp.inputs['To Min'].default_value, ramp.inputs['To Max'].default_value = 0.48, 1.12     # darker at the root than at its tip
    mul = node('ShaderNodeVectorMath')
    mul.operation = 'SCALE'
    t.links.new(tint.outputs['Color'], mul.inputs[0])
    t.links.new(ramp.outputs[0], mul.inputs['Scale'])
    t.links.new(mul.outputs[0], h.inputs['Color'])
    for k, v in (('Roughness', rough), ('Radial Roughness', round_), ('Coat', coat), ('Random Roughness', 0.3), ('IOR', ior)):
        h.inputs[k].default_value = v
    t.links.new(h.outputs[0], out.inputs['Surface'])
    return m


def skin_material() -> bpy.types.Material:
    m, t, out, node = material('hide')
    pad, wet = named(node, 'pad'), named(node, 'wet')
    where = node('ShaderNodeTexCoord')
    cells = node('ShaderNodeTexVoronoi', Vector=where.outputs['Object'], Scale=1350.0)
    cells.feature = 'DISTANCE_TO_EDGE'
    fine = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=2600.0)
    grain = node('ShaderNodeMapRange', Value=cells.outputs['Distance'])
    grain.inputs['From Max'].default_value = 0.28
    both = node('ShaderNodeMath')
    both.operation = 'MULTIPLY_ADD'
    t.links.new(fine.outputs[0], both.inputs[0])
    both.inputs[1].default_value = 0.35
    t.links.new(grain.outputs[0], both.inputs[2])
    bump = node('ShaderNodeBump', Height=both.outputs[0], Distance=0.00009)
    t.links.new(pad.outputs['Fac'], bump.inputs['Strength'])
    rough = node('ShaderNodeMapRange', Value=wet.outputs['Fac'])
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.62, 0.40
    s = node('ShaderNodeBsdfPrincipled', Base_Color=named(node, 'skin').outputs['Color'], Roughness=rough.outputs[0], Normal=bump.outputs[0])
    s.inputs['Subsurface Weight'].default_value = 0.12
    s.inputs['Subsurface Radius'].default_value = (0.0016, 0.0007, 0.0004)
    s.inputs['Subsurface Scale'].default_value = 1.0
    t.links.new(s.outputs[0], out.inputs['Surface'])
    return m


def plain(name: str, colour: str, rough: float, coat: float = 0.0, attr: str = '') -> bpy.types.Material:
    m, t, out, node = material(name)
    s = node('ShaderNodeBsdfPrincipled', Roughness=rough)
    if attr:
        t.links.new(named(node, attr).outputs['Color'], s.inputs['Base Color'])
    else:
        s.inputs['Base Color'].default_value = (*linear(colour), 1)
    s.inputs['Coat Weight'].default_value, s.inputs['Coat Roughness'].default_value = coat, 0.015
    s.inputs['Coat IOR'].default_value = 1.42
    s.inputs['Specular IOR Level'].default_value = 0.0 if attr else 0.5                 # an eye shines on its cornea alone
    t.links.new(s.outputs[0], out.inputs['Surface'])
    return m


###############  light and stage  ###############
def aimed(o: bpy.types.Object, at: np.ndarray, to: np.ndarray) -> bpy.types.Object:
    o.location = Vector(np.asarray(at) / 1000)
    o.rotation_euler = Vector((np.asarray(to) - np.asarray(at)) / 1000).to_track_quat('-Z', 'Y').to_euler()
    return o


def lamp(name: str, at: np.ndarray, to: np.ndarray, size: tuple, watts: float, colour: tuple, mirrored: bool = True, shape: str = 'RECTANGLE') -> None:
    d = bpy.data.lights.new(name, 'AREA')
    d.shape, d.size, d.size_y, d.energy, d.color = shape, size[0] / 1000, size[1] / 1000, watts, colour
    o = aimed(bpy.data.objects.new(name, d), at, to)
    o.visible_glossy = mirrored
    bpy.context.scene.collection.objects.link(o)


def sky(colour: tuple, strength: float) -> None:
    w = bpy.data.worlds.new('sky')
    w.use_nodes = True
    n = w.node_tree.nodes['Background']
    n.inputs[0].default_value, n.inputs[1].default_value = (*colour, 1), strength
    bpy.context.scene.world = w


def softly(to: np.ndarray, view: np.ndarray, grey: str) -> None:
    """A photographer's light grey room: a very broad light overhead, for hair shines in bands under a narrow one from the front, and a small one for the glint in both eyes."""
    side = np.array([-view[1], view[0], 0])
    prof = [(2500, 0), (0, 0), (-900, 0)] + [(-900 - 700 * math.sin(a), 700 - 700 * math.cos(a)) for a in np.linspace(0.1, math.pi / 2, 14)] + [(-1600, 4500)]
    V = np.array([to * [1, 1, 0] + view * p + side * s + np.array([0, 0, z]) for p, z in prof for s in (-6000, 6000)])
    meshed('sheet', V, np.array([(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]), plain('sheet', grey, 0.9))
    lamp('window', to + view * 350 - side * 500 + [0, 0, 1300], to, (2400, 2400), 54, (1.0, 0.97, 0.93), False, 'ELLIPSE')
    lamp('glint', to + view * 1050 - side * 330 + [0, 0, 760], to, (640, 640), 26, (1.0, 0.98, 0.95), True, 'ELLIPSE')
    lamp('wall', to + view * 900 + side * 1500 + [0, 0, 500], to, (1800, 1800), 14, (0.97, 0.98, 1.0), False)
    lamp('back', to - view * 700 - side * 900 + [0, 0, 1100], to, (1200, 900), 14, (1.0, 1.0, 1.0), False)
    sky((0.95, 0.97, 1.0), 0.98)


def terrace(to: np.ndarray, view: np.ndarray) -> None:
    """The town's pale paving under its sun."""
    m, t, out, node = material('paving')
    where = node('ShaderNodeTexCoord')
    big = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=5.0, Detail=9.0)
    pits = node('ShaderNodeTexNoise', Vector=where.outputs['Object'], Scale=160.0, Detail=8.0, Roughness=0.7)
    ramp = node('ShaderNodeMix', Factor=big.outputs[0])
    ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value, ramp.inputs[7].default_value = (*linear('#94846a'), 1), (*linear('#c9baa0'), 1)
    ramp2 = node('ShaderNodeMapRange', Value=pits.outputs[0])
    ramp2.inputs['From Min'].default_value, ramp2.inputs['From Max'].default_value = 0.30, 0.52
    ramp2.inputs['To Min'].default_value = 0.72
    mul = node('ShaderNodeVectorMath')
    mul.operation = 'SCALE'
    t.links.new(ramp.outputs[2], mul.inputs[0])
    t.links.new(ramp2.outputs[0], mul.inputs['Scale'])
    bump = node('ShaderNodeBump', Height=pits.outputs[0], Distance=0.0010, Strength=0.45)
    s = node('ShaderNodeBsdfPrincipled', Roughness=0.8, Normal=bump.outputs[0])
    t.links.new(mul.outputs[0], s.inputs['Base Color'])
    t.links.new(s.outputs[0], out.inputs['Surface'])
    rng = np.random.default_rng(4)
    V, Q = [], []
    for i in range(-9, 10):                                                             # slabs with open joints, none quite level
        for j in range(-6, 14):
            x, y = i * 520 - 60 + (j % 2) * 260, j * 390 + 60
            up, lean = rng.normal(0, 0.8), rng.normal(0, 0.0012, 2)
            for inset, z in ((3.0, -16), (3.0, -4), (7.0, 0)):
                V += [(x + sx * (260 - inset), y + sy * (195 - inset), z + up - 0.9 + lean[0] * sx * 260 + lean[1] * sy * 195) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            b = len(V) - 12
            Q += [(b + 4 * r + k, b + 4 * r + (k + 1) % 4, b + 4 * r + 4 + (k + 1) % 4, b + 4 * r + 4 + k) for r in range(2) for k in range(4)] + [(b + 8, b + 9, b + 10, b + 11)]
    meshed('slabs', np.array(V, dtype=float), np.array(Q), m)
    meshed('joints', np.array([(-4000, -4000, -9), (4000, -4000, -9), (4000, 4000, -9), (-4000, 4000, -9)], dtype=float), np.array([[0, 1, 2, 3]]), plain('joints', '#6d6049', 0.95))
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy, d.angle, d.color = 5.2, math.radians(0.6), (1.0, 0.90, 0.76)
    o = aimed(bpy.data.objects.new('sun', d), to + (view * 0.75 - np.array([-view[1], view[0], 0]) * 0.75 + [0, 0, 0.95]) * 1500, to)
    bpy.context.scene.collection.objects.link(o)
    sky((0.50, 0.66, 0.95), 0.62)


def collared(ring: np.ndarray, tree: BVHTree, wide: float = 8.0) -> dict:
    """A strap round the neck where the ring has it, clear of the skin by the coat under it: V, Q."""
    mid = ring.mean(axis=0)
    way = np.linalg.svd(ring - mid, full_matrices=False)[2][2]
    x, y = across(way)
    many = 200
    turn = np.arange(many) * 2 * math.pi / many
    rows = []
    for off, lift in ((-0.5, 0.2), (-0.48, 1.7), (-0.42, 2.05), (0.0, 2.15), (0.42, 2.05), (0.48, 1.7), (0.5, 0.2), (0.4, 0.0), (-0.4, 0.0)):
        far = np.zeros(many)
        for i, a in enumerate(turn):
            hit = tree.ray_cast(Vector(mid + way * off * wide), Vector(x * math.cos(a) + y * math.sin(a)), 200)
            far[i] = hit[3] or 0
        soft = far.copy()
        for _ in range(60):
            soft = soft * 0.5 + 0.25 * (np.roll(soft, 1) + np.roll(soft, -1))
        taut = np.maximum(soft, far)
        for _ in range(4000):                                                           # leather spans a hollow, it does not follow it
            a, b = np.roll(taut, 1), np.roll(taut, -1)
            taut = np.maximum(taut, 2 * a * b * math.cos(turn[1]) / (a + b))
        far = np.minimum(taut, np.maximum(soft, far) + 12) + 0.4
        for _ in range(6):
            far = far * 0.5 + 0.25 * (np.roll(far, 1) + np.roll(far, -1))
        rows.append(mid + way * off * wide + (x * np.cos(turn)[:, None] + y * np.sin(turn)[:, None]) * (far + 0.3 + lift)[:, None])
    n = len(rows)
    i, j = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(many), indexing='ij'))
    return {'V': np.concatenate(rows), 'Q': np.stack([i * many + j, i * many + (j + 1) % many, (i + 1) % n * many + (j + 1) % many, (i + 1) % n * many + j], axis=1)}


VIEWS = {  # degrees round from her nose to her left, degrees up, mm off, lens mm, f, what is in the middle, stage, high by wide
    'head': (38, 10, 600, 118, 20, 'head', 'studio', 0.85), 'front': (2, 4, 900, 165, 22, 'bust', 'studio', 1.10), 'from-above': (30, 48, 1600, 92, 11, 'body', 'studio', 0.75), 'stone': (38, 15, 1750, 85, 8, 'body', 'stone', 0.70),
    'side': (90, 6, 2100, 100, 11, 'body', 'studio', 0.66),
}


def pictured(path: str, view_: str, s: dict, M: dict, K: dict, dog: dict, eyes: list, strap: np.ndarray | None, tree: BVHTree, args: argparse.Namespace, rng: np.random.Generator) -> None:
    """One of VIEWS, in Cycles."""
    turn, lift, far, lens, stop, what, stage, tall = VIEWS[view_]
    cam_ = args.cams.get({'head': 'three-quarter', 'front': 'front'}.get(view_, ''))     # the camera of the approved picture
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ahead = one((M['nose'] - M['occiput']) * [1, 1, 0])
    face = (M['nose'] + M['occiput']) / 2
    to = {'head': face + [0, 0, -16] - ahead * 26, 'bust': face * [1, 1, 0.98], 'body': (M['nose'] * 0.45 + M['tailroot'] * 0.55) * [1, 1, 0] + [0, 0, 0.55 * M['withers'][2]]}[what]
    a = math.atan2(ahead[1], ahead[0]) + math.radians(turn)
    if cam_:
        a, lift, to, far, stop, tall = math.radians(cam_[0]), cam_[1], np.array(cam_[3:6]), cam_[8], 45, cam_[7] / cam_[6]
        lens = 36 * far / max(cam_[6], cam_[7])
        if view_ == 'head':                                                             # her head is a little longer than the picture's
            to, lens = to + ahead * 9, lens / 1.05
    view = np.array([math.cos(a), math.sin(a), 0])
    at = to + (view * math.cos(math.radians(lift)) + np.array([0, 0, math.sin(math.radians(lift))])) * far
    cam = bpy.data.cameras.new('camera')
    cam.lens, cam.clip_start, cam.dof.use_dof, cam.dof.aperture_fstop = lens, 0.01, True, stop
    sharp = min((e['c'] for e in eyes), key=lambda c: np.linalg.norm(c - at)) if eyes else face
    cam.dof.focus_distance = float((sharp - at) @ one(to - at)) / 1000 - 0.008
    o = aimed(bpy.data.objects.new('camera', cam), at, to)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    head = what != 'body'
    if stage == 'stone':
        terrace(to * [1, 1, 0] + [0, 0, 100], view)
    else:
        softly(to * [1, 1, 0] + [0, 0, 0.8 * to[2]], view, '#9a9b9a' if head else '#6f706f')
    if strap is not None:
        c = collared(strap, tree, dog.get('strap', 8.0))
        meshed('collar', c['V'], c['Q'], plain('collar', dog['collar'], 0.78))
    C, _ = painted(dog, s['V'], s['N'], K)
    dark = np.maximum.reduce([K['nose'], K['lips'], K['nails'], ease(0.9, 0.4, K['lid'])])[:, None]
    skin = (C * 0.6 + C.mean(axis=1)[:, None] * 0.4) * 0.34 * (1 - dark) + linear(dog['nose']) * dark
    rims = ease(1.6, 0.5, K['lid'])[:, None]
    skin = skin * (1 - rims) + linear(dog['rim']) * rims
    meshed('hide', s['V'], s['T'], skin_material(), skin=skin, wet=np.maximum(K['nose'], 0.25 * dark[:, 0]), pad=K['nose'])
    for e in eyes:
        ball, cord = eyeball(e, dog, at), rim(e)
        meshed('eye', ball['V'], ball['Q'], plain('eye', '', 0.5, 1.0, 'iris'), iris=ball['C'])
        meshed('rim', cord['V'], cord['Q'], plain('rim', dog['rim'], 0.55))
    seen = np.linalg.norm(s['V'] - to, axis=1) < 460 if head else np.ones(len(s['V']), dtype=bool)
    stranded('coat', strands(s, K, dog, tree, args.share, seen, rng), hair_material('coat', 0.24, 0.38, 0.0, dog.get('shine', 1.38)))
    stranded('bristles', bristles(M, K, eyes, dog, tree, rng), hair_material('bristle', 0.25, 0.35), 0.12)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', args.samples, False                                # a denoiser smears fine hair; what grain is left is a photograph's
    sc.cycles.adaptive_threshold = 0.006
    sc.cycles.max_bounces, sc.cycles.transmission_bounces = 14, 12
    sc.cycles_curves.shape = 'RIBBONS'
    sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'
    sc.render.resolution_x, sc.render.resolution_y = args.size, int(args.size * tall)
    sc.render.image_settings.file_format, sc.render.filepath = 'JPEG', path
    bpy.ops.render.render(write_still=True)


###############  one dog through all of it  ###############
def asked() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    for name, kind, default in (('mesh', str, None), ('marks', str, ''), ('paint', str, ''), ('out', str, None), ('low', str, ''), ('eyed', str, ''), ('dog', str, 'poppy'), ('litres', float, 0.0), ('do', str, 'maps,guides,eyes'), ('object', str, ''), ('balls', str, ''),
                                ('subdivide', int, 0), ('share', float, 1.0), ('view', str, 'head'), ('size', int, 1200), ('samples', int, 512)):
        p.add_argument('--' + name, type=kind, default=default, required=default is None)
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:])


def back(s: dict, P: np.ndarray) -> np.ndarray:
    """Points of the common frame as the mesh's file has them, sized to real metres."""
    return (P + s['base'] * s['size']) @ s['R'] / 1000


def main(args: argparse.Namespace) -> None:
    np.seterr(invalid='ignore', divide='ignore')
    dog, do, rng, t0 = DOGS[args.dog], args.do.split(','), np.random.default_rng(7), time.time()
    os.makedirs(args.out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    raw = read(args.mesh, args.object, args.subdivide)
    marks = json.load(open(args.marks)) if args.marks else json.loads(str(raw['marks']))
    s, M, told = framed(raw, marks, args.litres or dog['litres'])
    args.cams = {}
    if args.paint:                                                                      # what dog_sheet.py laid on this same skin
        z = np.load(args.paint)
        s['paint'], s['sure'], args.cams = z['paint'].astype(float), z['sure'].astype(float), json.loads(str(z['cams']))
    into = lambda P: (P @ s['R'].T - s['base']) * s['size']                              # noqa: E731
    strap = into(raw['ring']) if 'ring' in raw else None
    tree = BVHTree.FromPolygons(s['V'].tolist(), s['T'].tolist())
    given, faced = {}, {}
    if 'balls' in raw:
        rays = one(np.random.default_rng(1).normal(size=(60, 3)))
        for side, b, v in zip(('.L', '.R'), raw['balls'], raw['looks']):
            given[side], faced[side] = into(b[:3]) + rays * b[3] * s['size'], s['R'] @ v
    for name in [n for n in args.balls.split(',') if n]:                                # eyeballs that came with the mesh
        b = (read(args.mesh, name)['V'] @ s['R'].T - s['base']) * s['size']
        given['.L' if b[:, 1].mean() > 0 else '.R'] = b
    tried = [fitted(s, M, dog, tree, side, given.get(side), faced.get(side)) for side in ('.L', '.R')]
    eyes = [e for e, _ in tried if e]
    told['eyes'] = [t for _, t in tried]
    R, near = regioned(s, M, tree)
    area = np.bincount(s['T'].ravel(), np.repeat(np.linalg.norm(np.cross(s['V'][s['T'][:, 1]] - s['V'][s['T'][:, 0]], s['V'][s['T'][:, 2]] - s['V'][s['T'][:, 0]]), axis=1) / 600, 3), len(s['V']))
    told['cm2 of each region'] = {k: round(float((area * v).sum())) for k, v in R.items()}
    told['painted by hand'] = sorted(s['groups'])
    K = prepared(s, M, R, near, eyes, strap)
    many = thickly(K['long'], K['bare'], K['inner'])
    told['hairs in all'] = int((area * many).sum())
    told['hairs deep, at the thinnest'] = round(float(np.percentile((many * K['long'] * 0.068 / 100)[K['bare'] < 0.05], 1)), 1)
    if 'strands' in do or 'check' in do:
        g = strands(s, K, dog, tree, args.share if 'strands' in do else 0.02, np.ones(len(s['V']), dtype=bool), rng)
        told['hairs'] = buried(g, tree, rng)
        told['dark hairs along the back %'] = round(float(g['dark'][K['r_back'][s['T'][g['tri'], 0]] > 0.7].mean() * 100), 1)
        if 'strands' in do:
            np.savez(os.path.join(args.out, args.dog + '-strands.npz'), P=back(s, g['P'].reshape(-1, 3)).reshape(g['P'].shape).astype(F32), C=g['C'].astype(F32), r=(g['r'] / 1000).astype(F32), tri=g['tri'], w=g['w'].astype(F32))
    if 'guides' in do:
        g = guides(s, K, rng)
        np.savez(os.path.join(args.out, args.dog + '-guides.npz'), root=back(s, g['root']), normal=g['normal'] @ s['R'], way=g['way'] @ s['R'], long=g['long'] / 1000, tri=g['tri'], w=g['w'], region=g['region'])
        told['guides'] = dict(zip(*(a.tolist() for a in np.unique(g['region'], return_counts=True))))
    if 'eyes' in do:
        for e in eyes:
            ball, cord = eyeball(e, dog), rim(e)
            np.savez(os.path.join(args.out, args.dog + '-eye' + e['side'] + '.npz'), V=back(s, ball['V']), Q=ball['Q'], C=ball['C'], q=ball['q'], rim_V=back(s, cord['V']), rim_Q=cord['Q'])
    if 'maps' in do:
        low = s
        if args.low:
            raw = read(args.low)
            A, t, off = landed(raw['V'] @ s['R'].T, s, tree)
            k = float(np.cbrt(np.linalg.det(A)))
            told['low mesh'] = {'one unit of it in mm': round(k, 2), 'turned degrees': round(math.degrees(math.acos(np.clip((np.trace(A) / k - 1) / 2, -1, 1))), 2), 'off the fine skin mm, middle and most': off}
            low = {'V': raw['V'] @ s['R'].T @ A.T + t, 'T': raw['T'], 'uv': raw['uv']}
            for e in eyes:                                                               # the eyes once more, in the low mesh's own place and units
                ball, cord = eyeball(e, dog), rim(e)
                there = lambda P, A=A, t=t: (P - t) @ np.linalg.inv(A).T @ s['R']                       # noqa: E731
                np.savez(os.path.join(args.out, args.dog + '-low-eye' + e['side'] + '.npz'), V=there(ball['V']), Q=ball['Q'], C=ball['C'], q=ball['q'], rim_V=there(cord['V']), rim_Q=cord['Q'])
            if volume(low['V'], low['T']) < 0:
                low['T'], low['uv'] = low['T'][:, ::-1], None if low['uv'] is None else low['uv'][:, ::-1]
            low['N'] = normals(low['V'], low['T'])
        if low['uv'] is None:
            raise SystemExit('maps need a mesh with a UV layer: give one with --low')
        eyed = []
        if args.eyed:                                                                   # the same skin with its lids as dog_lids.py seated them: its corners by the places they had
            was, (now, exn) = opened(args.low)[0], opened(args.eyed)
            turned = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], axis=1).astype(float)  # noqa: E731
            put = lambda P: turned(P) @ s['R'].T @ A.T + t                                   # noqa: E731
            old = KDTree(len(was['skin'][0]['POSITION']))
            for i, p in enumerate(turned(was['skin'][0]['POSITION'])):
                old.insert(p, i)
            old.balance()
            low['eyed'] = put(now['skin'][0]['POSITION'][[old.find(p)[1] for p in raw['V']]])
            for e, r in zip(exn['eyes'], exn['rims']):
                eyed.append({'c': put(np.array([e['at']]))[0], 'r': e['r'] * k, 'look': one(turned(np.array([e['look']]))[0] @ s['R'].T), 'rim': put(np.array(r)), 'clean': dog.get('clean', 6.0)})
        maps, told['maps'] = baked(low, s, K, dog, tree, rng, eyed)
        for name, I in maps.items():
            saved(os.path.join(args.out, '%s-%s.png' % (args.dog, name)), I)
    if 'picture' in do:
        for v in args.view.split(','):
            pictured(os.path.join(args.out, '%s-%s.jpg' % (args.dog, v)), v, s, M, K, dog, eyes, strap, tree, args, rng)
    told['seconds'] = round(time.time() - t0)
    print('GROOM ' + json.dumps(told, indent=1), flush=True)


if __name__ == '__main__':
    main(asked())
