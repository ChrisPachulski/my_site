# The street's own makers: what the south's houses, wares, gate and garden are made by in place of the boards' generators, for this district alone.
#
# Each module here has install(), which sets its functions over the kit's before layout.py asks for them; own(), what it adds to the plan
# (districts/south.py's kind of list); and GONE, the names of the models in districts/south_*.py that it takes the place of.
#
#   houses   the four houses' fronts by the piazza's makers (polish/walls.py, fronts.py), a street's own colours, trades and awnings
#   wares    what stands along the street: the card seller, the urn, the draper, the news, the notices, baskets, crates, the cart, the road
#   gate     the gate, its toll and guard, the dovecote that is the post
#   garden   the walled garden
#
# export_site.py builds one district a process, so what is set over the kit here is seen by nobody else. TOWN_SOUTH names the modules to use,
# comma-separated, for a look at one by itself (the others are then the first coat's); unset, all that are there.
import importlib
import os
import sys

import numpy as np

MODULES = ('houses', 'wares', 'gate', 'garden')


def building():
    """Whether this process builds the south."""
    return '--district' in sys.argv and sys.argv[sys.argv.index('--district') + 1] == 'south'


def using():
    wanted = os.environ.get('TOWN_SOUTH')
    names = MODULES if wanted is None else [n for n in wanted.split(',') if n]
    here = os.path.dirname(os.path.abspath(__file__))
    return [importlib.import_module('polish.south.' + n) for n in names if os.path.exists(os.path.join(here, n + '.py'))]


WHOLE = {}                                                            # shapes by their id, held so that it stays theirs


def whole(g):
    """A shape made with few faces already: thrifty() leaves it as it is."""
    WHOLE[id(g)] = g
    return g


# The kit's lamps this district does without, {(model, which key): whether it is one of them, by where it is in the model}: a district shows fifty-six
# after hours, and each of these has another within two metres. Their lanterns still glow.
SPENT = {
    ('gate', 'lit-window'): lambda x, y, z: y > 5.0,                     # over the arch, above the pair beside it
    ('insula-w', 'lit-lamp'): lambda x, y, z: 1.7 < abs(x) < 2.1,
    ('insula-e', 'lit-lamp'): lambda x, y, z: x > 5.0,
}


def install():
    import tkit
    lit = tkit.Model.light

    def light(self, at, key='lamp', *a, **k):
        spent = SPENT.get((self.name, key))
        if not spent or not spent(*at):
            lit(self, at, key, *a, **k)
    tkit.Model.light = light
    for module in using():
        module.install()
    exporter = sys.modules.get('export_site') or sys.modules['__main__']
    told = []

    def write_layer(glb, pieces, tree):                              # export_site.py defines its own below the import that brings us here: ours is set over it once it is asked for
        glb.lay, glb.mesh = coarse(glb.lay), plainer(glb.mesh)
        WAY.clear()
        got = told[0](glb, thrifty(pieces), tree)
        print('WAYS', sum(w[2] for w in WAY), 'triangles; furthest out', sorted(((round(w[3], 1), *w[:3]) for w in WAY), reverse=True)[:8], flush=True)
        return got

    def later():
        if not told:
            told.append(exporter.write_layer)
            exporter.write_layer = write_layer
    global ready
    ready = later


ready = None                                                          # districts/south.py own() calls it


# -- what the site fetches of it

LIES = ('ground', 'line')                                            # drawn as ground: a group of their own
WALLS = {'stone-plaster', 'stone-plaster-ochre', 'stone-plaster-rose', 'stone-infill', 'stone-dado', 'stone-ashlar', 'stone-room'}
FAR = {'stone-slate', 'stone-tile', 'stone-paving', 'stone-basalt'}   # made of few faces already


def thrifty(pieces):
    """The same pieces for fewer bytes and faces. All that stands is one group, since the site draws by the piece of ground and not by the group, and one
    kind of thing is then listed once. And a thing that is laid where nobody comes near it (over head height, or deep in a shop) is laid with fewer faces."""
    made, out, saved, all_ = {}, [], [0, 0], {}
    for _, _, layer, _, g, M, many in pieces:
        n, wide = all_.get((layer, id(g)), (0, 0.0))
        all_[layer, id(g)] = n + g.tris * many, max(wide, float(np.linalg.norm(M[:3, 0])))
    for name, group, layer, mat, g, M, many in pieces:
        own = group if group in LIES or group.startswith('until') or '@' in group else 'street'
        mid = M[:3, 3] + M[:3, :3] @ ((g.V.min(axis=0) + g.V.max(axis=0)) / 2) if own == 'street' else None
        if own == 'street' and mat == 'stone-wood-worn' and g.tris < 9 and mid[1] > 3.3 and abs(mid[0]) > 4.25 and mid[2] < 153:      # the pegs of the framing that faces no street
            continue
        if own == 'street' and id(g) not in WHOLE and mat not in FAR and mat not in WALLS and not mat.startswith(CUT_OUT) and type(g).__name__ != 'Leafage' and g.tris >= (28 if mat.startswith(GROWN) else 16 if mat == 'stone-bark' else 48):
            of_all, wide = all_[layer, id(g)]                          # one answer for all its copies: a thing thinned six ways is six things to fetch
            thick, wide = np.sort(np.ptp(g.V, axis=0))[[0, 2]] * wide
            share = min(seen_from(mid) if many or g.tris >= 120 else 1, max(0.55 if g.tris < 48 else 0.3, round(MOST / of_all, 2)) if of_all > MOST else 1)
            if thick > 0.012 and mat not in FLAT and not (thick < 0.2 and wide > 1.2 and g.tris < 500 or wide > 2.0 and not many and mat.startswith('stone-glaze')):                     # what is no bigger than a hand is told in a hand's worth of faces
                least, each = FACES[not many]
                share = min(share, max(0.25, round((least + each * wide ** 0.75) / g.tris, 2)))
                if mat == 'stone-clay' and mid[1] < 2.0:                  # a pot at one's feet is seen to be round
                    share = min(1, 1.45 * share)
            if mat == 'stone-bark' and not many:                          # stems, a hundred short lengths of them
                share = min(share, 0.6)
            if share > 0.92 or many and g.tris * share < (15 if mat.startswith(GROWN) else 30) and g.tris < 90:
                share = 1
            if share < 1:
                key = (id(g), share)
                if key not in made:
                    made[key] = (fewer(g, share), g)                 # g is kept: its id is the key
                saved[0] += g.tris
                g = made[key][0]
                saved[1] += g.tris
        out.append((name, own, layer, mat, g, M, many))
    print('THRIFT %d things of %d shapes: %d triangles made %d' % (sum(p[6] for p in pieces), len(made), *saved), flush=True)
    return out


def coarse(lay):
    """Glb.lay(), which writes where each thing stands to the millimetre in every column of its matrix: for a thing smaller than the arm is long, four of them do."""
    def laid(name, part, group, mat, Ms, K):
        out = []
        for M in Ms:
            M = np.array(M)
            if np.abs(M[:3, :3]).max() < 0.75 and np.linalg.norm(M[:3, :3], axis=0).min() > 0.02:      # a stroke of chalk is a hair thick: it keeps it
                wide, grown = np.abs(M[:3, :3]).max(), mat.startswith(GROWN)
                fine = 64 if grown and wide > 0.05 else 128 if wide > 0.2 else 256      # nobody can tell a leaf is a hair wider than its neighbour
                M[:3, :3] = np.round(M[:3, :3] * fine) / fine
                if mat not in FLAT:
                    M[:3, 3] = np.round(M[:3, 3] * (128 if grown else 256)) / (128 if grown else 256)
            out.append(M)
        return lay(name, SHORT.setdefault(part, 'p%d' % len(SHORT)), group, mat, out, np.concatenate([np.clip(np.round(np.asarray(K, dtype=float)[:, :2] / 16) * 16, 0, 255), np.round(np.asarray(K, dtype=float)[:, 2:3] / 8) * 8, np.asarray(K, dtype=float)[:, 3:]], axis=1).clip(0, 255))
    return laid


def plainer(mesh):
    """Glb.mesh() for what stands still, a third smaller: a place to a millimetre or two, its shade in eight steps, the triangles in the order a walk over the
    surface meets them, and no corner's way at all where the site can work it out from the faces round it (batch.js, creased())."""
    glb = mesh.__self__
    exporter = sys.modules.get('export_site') or sys.modules['__main__']

    def made(name, prims, extras=None, close=False, grain=exporter.GRAIN):
        if name.startswith('part-'):
            name = 'part-' + SHORT.setdefault(name[5:], 'p%d' % len(SHORT))
        if close or extras:                                              # the cast, and leaves sown over a solid, which take the solid's way
            return mesh(name, prims, extras, close, grain)
        lo, hi = np.min([p[1].min(axis=0) for p in prims], axis=0), np.max([p[1].max(axis=0) for p in prims], axis=0)
        mid = np.round((lo + hi) / 2, 2)
        half = max(float(np.ceil(max(np.abs(hi - mid).max(), np.abs(lo - mid).max()) * 100) / 100), 0.01)
        part = name.startswith('part-')
        step = max(1, 2 ** int(np.floor(np.log2(max(1.0, (0.0030 if part else 0.0010) / half * 32767)))))
        out = []
        for mat, P, N, K in prims:
            Q = np.clip(np.round((P - mid) / half * 32767 / step) * step, -32767, 32767).astype(np.int64)
            K = np.clip(np.concatenate([np.round(np.asarray(K, dtype=float)[:, :2] / 32) * 32, np.asarray(K, dtype=float)[:, 2:]], axis=1), 0, 255).astype(np.int64)
            N = np.asarray(N, dtype=float) / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
            whole = np.repeat(np.linalg.norm(np.cross(Q[1::3] - Q[::3], Q[2::3] - Q[::3]), axis=1) > 0, 3)
            Q, K, N = Q[whole], K[whole], N[whole]
            if not len(Q):
                continue
            got, area = creased(Q.astype(float))
            WAY.append((name, mat, len(Q) // 3, float(np.average(np.degrees(np.arccos(np.clip((got * N).sum(axis=1), -1, 1))), weights=area))))
            row = np.concatenate([Q // step, K], axis=1)
            row = row[walk(row)]
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True)
            order = np.argsort(first)
            rank = np.empty(len(order), dtype=np.int64)
            rank[order] = np.arange(len(order))
            at = row[first[order]]
            if len(at) > 65535:
                raise SystemExit('%s %s has %d vertices: more than an index can number' % (name, mat, len(at)))
            index, less = foretold(rank[inv.ravel()], at)
            out.append({
                'attributes': {
                    'POSITION': glb.attr(np.concatenate([zigzag(less[:, :3], np.int16), np.zeros((len(at), 1), dtype=np.int16)], axis=1), 5122, 'VEC3', True, ([float(v) * step for v in at[:, :3].min(axis=0)], [float(v) * step for v in at[:, :3].max(axis=0)]), stride=8),
                    'COLOR_0': glb.attr((less[:, 3:7] & 255).astype(np.uint8), 5121, 'VEC4', True),
                },
                'indices': glb.attr(index.astype(np.uint16), 5123, 'SCALAR', target=34963),
                'material': glb.mat(mat),
                'extras': {'foretold': step},
            })
        glb.meshes.append({'name': name, 'primitives': out})
        glb.nodes.append({'name': name, 'mesh': len(glb.meshes) - 1, 'translation': [round(float(v), 5) for v in mid], 'scale': [round(half, 7)] * 3})
    return made


SHORT = {}                                                            # what a shape is called in the file, by its hash
WAY = []                                                              # (mesh, material, triangles, how far out in degrees the ways are that the site works out for itself)
CREASE = 68.0                                                         # batch.js EDGE: faces that meet at more are an edge. Wider than export_site.py's 38, since a round thing here has few sides


def creased(P):
    """Each corner's way, worked out as batch.js creased() does: of the faces that meet at its place, those no further than CREASE off its own, by how large each
    is and how wide it opens there. And each corner's face's size."""
    A, B, C = P[::3], P[1::3], P[2::3]
    F = np.cross(B - A, C - A)
    size = np.linalg.norm(F, axis=1)
    F = np.repeat(F / np.maximum(size, 1e-9)[:, None], 3, axis=0)
    T = P.reshape(-1, 3, 3)
    a, b = np.roll(T, -1, axis=1) - T, np.roll(T, 1, axis=1) - T
    wide = np.arccos(np.clip((a * b).sum(axis=2) / np.maximum(np.linalg.norm(a, axis=2) * np.linalg.norm(b, axis=2), 1e-9), -1, 1)).ravel()
    W = F * (np.repeat(size, 3) * wide)[:, None]
    at = np.unique(P, axis=0, return_inverse=True)[1].ravel()
    order = np.argsort(at, kind='stable')
    at, Fs, Ws, N = at[order], F[order], W[order], W[order].copy()
    for k in range(1, len(at)):
        same = np.nonzero(at[k:] == at[:-k])[0]
        if not len(same):
            break
        near = same[(Fs[same] * Fs[same + k]).sum(axis=1) > np.cos(np.radians(CREASE))]
        N[near] += Ws[near + k]
        N[near + k] += Ws[near]
    back = np.empty_like(N)
    back[order] = N
    return back / np.maximum(np.linalg.norm(back, axis=1), 1e-9)[:, None], np.repeat(size, 3)


def zigzag(d, kind):
    d = (d + 32768) % 65536 - 32768
    return np.where(d < 0, -2 * d - 1, 2 * d).astype(np.dtype('u%d' % np.dtype(kind).itemsize)).view(kind)


def foretold(I, at):
    """An index list and its corners as batch.js foretold() reads them: a number is how far it is below the next new one (0: a new corner), and a new corner is
    how far it lies from where the triangle over the shared edge would have it, were the two of them one parallelogram; its shade, how far from its neighbour's."""
    rows, less = at.tolist(), at.copy()
    keys, opposite = [0] * 65536, [0] * 65536
    out, new = [], 0
    for i in range(0, len(I), 3):
        t = [int(v) for v in I[i:i + 3]]
        for k, v in enumerate(t):
            out.append(new - v)
            if v < new:
                continue
            new += 1
            near = t[k - 1] if k else v - 1
            if near < 0:
                continue
            guess = rows[near]
            if k == 2:
                key = t[1] * 65536 + t[0]
                h = (t[1] * 40503 + t[0]) & 65535
                if keys[h] == key:
                    a, b, d = rows[t[0]], rows[t[1]], rows[opposite[h]]
                    guess = [a[0] + b[0] - d[0], a[1] + b[1] - d[1], a[2] + b[2] - d[2], *b[3:]]
            less[v] = [p - q for p, q in zip(rows[v], guess)]
        for a, b, c in ((t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1])):
            h = (a * 40503 + b) & 65535
            keys[h], opposite[h] = a * 65536 + b, c
    return np.array(out, dtype=np.int64), less


def walk(rows):
    """The corners of a list of triangles, three rows each, put in walking order."""
    inv = np.unique(rows, axis=0, return_inverse=True)[1].ravel()
    corner = np.empty(inv.max() + 1, dtype=np.int64)
    corner[inv] = np.arange(len(inv))
    exporter = sys.modules.get('export_site') or sys.modules['__main__']
    return corner[exporter.walked(inv.reshape(-1, 3)).ravel()]


FACES = (46, 260), (30, 150)  # of a thing that is laid many times, and of one that is not: so many faces, and so many more a metre
MOST = 1800                   # triangles all the copies of one thing may come to, near or far
GROWN = ('stone-leaf', 'stone-petal', 'stone-blade', 'stone-sprig', 'stone-fruit')
FLAT = {'stone-paper', 'stone-dark'}                                  # laid on something a hair below: these keep their height
CUT_OUT = ('stone-frond', 'stone-sprig', 'stone-needle', 'stone-blade', 'stone-crown', 'lit-blaze', 'lit-fall', 'lit-spray', 'lit-splash')


def seen_from(p):
    """The share of its faces a thing keeps, by how near an eye comes to it (the site's frame: the open ground is y = -0.45)."""
    x, y, z = abs(p[0]), p[1] + 0.45, p[2]
    if y > 6.2:
        return 0.27
    if y > 3.3:
        return 0.38
    if 4.45 < x < 9.0 and any(a < z < b for a, b in (((101.0, 115.8),) if p[0] > 0 else ((102.2, 118.8), (121.2, 135.8)))):       # in a shop, behind its arch
        return 0.45 if x < 5.1 else 0.32
    return 1


def fewer(g, share):
    """A shape with a share of its faces: what bends least goes first."""
    import bpy
    import tkit
    mesh = tkit.mesh_from(tkit.Geo(g.V, g.L, g.C), 'thrift')
    thing = bpy.data.objects.new('thrift', mesh)
    bpy.context.scene.collection.objects.link(thing)
    less = thing.modifiers.new('less', 'DECIMATE')
    less.ratio = max(share, 40.0 / g.tris)
    seen = thing.evaluated_get(bpy.context.evaluated_depsgraph_get())
    got = seen.to_mesh()
    back = np.array(tkit.kit.TO_BLENDER.to_3x3().inverted())
    V = np.empty(len(got.vertices) * 3)
    got.vertices.foreach_get('co', V)
    C = np.empty(len(got.polygons), dtype=np.int32)
    got.polygons.foreach_get('loop_total', C)
    L = np.empty(len(got.loops), dtype=np.int32)
    got.loops.foreach_get('vertex_index', L)
    seen.to_mesh_clear()
    bpy.data.objects.remove(thing)
    bpy.data.meshes.remove(mesh)
    return tkit.Geo(V.reshape(-1, 3) @ back.T, L.astype(np.int64), C.astype(np.int64)) if len(C) else g
