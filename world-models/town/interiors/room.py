# What an inside is built, lit and written with. A building's own script (smithy.py) makes a Room, adds its pieces, sets its lights and
# calls write(). Run by scripts/build-interior.mjs in headless Blender; the README beside this has the steps.
#
#   room = Room('smithy', 'day')
#   room.add(mat, shape, M, to=, grain=, mapped=, dice=, ghost=)   a piece. mat: a paint of src/world/village/interiors/paints.js. shape: what
#                         tkit and sculpt make. M: where it stands (tkit.place ...). to: the mesh it is in: 'still', or the name of one the site
#                         moves, which turns about room.pivot(name, at). grain: the axis its wood runs along before M. mapped: lit by the
#                         light map (walls, floors: large and flat); else by its own corners. dice: no face longer than this, so a shadow has
#                         corners to lie on. ghost: throws no shade (flames, glowing things). only: the ways, [x, y, z], its faces may look:
#                         the rest are left out. face: a flat piece that looks along +z before M, on which its paint draws a picture. lit_at: how far, [x, y, z], from its place it is baked: for what lies shut up until the site opens it
#   room.point/area/sun(channel, ...)                      a light, of one of the three channels: baked apart, so the site can turn each up and down
#   room.close = ['name']  meshes looked at from very near: pack.py keeps their places and their light finer
#   room.shade(shape)     stands in the light's way and is not drawn
#   room.write(folder)    bakes with Cycles, and leaves <id>-<mode>.npz for pack.py
#
# Frame: the site's, metres, +y up from the town's ground (0 here, -0.45 there), +x east, +z south.
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import tkit                                                   # noqa: E402
from interiors.paints import ALBEDO, IDS                      # noqa: E402

CREASE = math.cos(math.radians(48))                           # two faces further apart than this do not shade into each other
CHANNELS = 3
LEVEL = ('brick', 'plaster', 'flag')                          # laid in courses, whatever way they stand
MAP = int(os.environ.get('ROOM_MAP', 1024))
SAMPLES = int(os.environ.get('ROOM_SAMPLES', 256))
EYES = int(os.environ.get('ROOM_EYES', 70))                    # from how many places a face is looked for before it is left out
TO_BLENDER = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], dtype=float)


def calls():
    """The frames of whoever asked, the nearest first."""
    f = sys._getframe(1)
    while f:
        yield f
        f = f.f_back


def triangles(shape):
    """A shape as corners: spots, normals weighed by the faces round them (a bevel's corners look the way its large faces do, so
    the shader finds the edge by where the normal shortens), and the way each corner's face mostly looks."""
    if hasattr(shape, 'N') and hasattr(shape, 'K'):                 # sculpt.Skin: it knows its own
        T = shape.L.reshape(-1, 3)
        return shape.V[T.ravel()], shape.N.copy(), T, shape.K / max(1e-6, np.max(shape.K, initial=1.0))
    bm = tkit.to_bm(shape) if isinstance(shape, tkit.Geo) else shape
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update()
    V = np.array([v.co[:] for v in bm.verts]).reshape(-1, 3)
    T = np.array([[v.index for v in f.verts] for f in bm.faces], dtype=np.int64).reshape(-1, 3)
    bm.free()
    A = V[T]
    F = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])                # its length is twice the area
    area = np.linalg.norm(F, axis=1)
    keep = area > 1e-10
    T, F, area = T[keep], F[keep], area[keep]
    U = F / area[:, None]
    round_ = [[] for _ in range(len(V))]
    for i, t in enumerate(T):
        for v in t:
            round_[v].append(i)
    N = np.zeros((len(T) * 3, 3))
    for i, t in enumerate(T):
        for k, v in enumerate(t):
            near = np.array(round_[v])
            near = near[U[near] @ U[i] > CREASE]
            n = (F[near] * area[near, None]).sum(axis=0)
            N[i * 3 + k] = n / (np.linalg.norm(n) or 1.0)
    return V[T.ravel()], N, T, None


def laid(P, N, grain):
    """Where a corner is on its piece, for its grain: along it, and across, by the side it is on. 'level': along the ground, and up."""
    if grain == 'level':
        a = np.abs(N).argmax(axis=1)
        return np.stack([np.where(a == 0, P[:, 2], P[:, 0]), np.where(a == 1, P[:, 2], P[:, 1])], axis=1)
    g = 'xyz'.index(grain)
    a = np.abs(N).argmax(axis=1)
    others = [[k for k in range(3) if k != ax] for ax in range(3)]
    u = np.array([g if ax != g else others[ax][0] for ax in range(3)])[a]
    v = np.array([next(k for k in others[ax] if k != (g if ax != g else others[ax][0])) for ax in range(3)])[a]
    i = np.arange(len(P))
    return np.stack([P[i, u], P[i, v] + 0.37 * a], axis=1)


class Room:
    def __init__(self, id_, mode, still=('still',)):
        self.id, self.mode, self.pieces, self.shades, self.lights, self.pivots, self.points, self.n = id_, mode, [], [], [], {}, {}, 0
        self.outside, self.close = [], []
        self.began = time.time()
        self.spent = {}

    def add(self, mat, shape, M=None, to='still', grain='y', mapped=False, dice=None, ghost=False, tone=None, only=None, lit_at=None, face=False, soft=False, lay=None):
        """lay: for a piece whose grain runs its own way, P (the corners, on the piece) to where each is: along the grain, and across it."""
        if isinstance(shape, (list, tuple)):
            for s in shape:
                self.add(mat, s, M, to, grain, mapped, dice, ghost, tone, only, lit_at, face, soft, lay)
            return self
        if dice and not hasattr(shape, 'N'):
            bm = tkit.to_bm(shape) if isinstance(shape, tkit.Geo) else shape
            shape = tkit.kit.dice(bm, dice)
        elif not isinstance(shape, tkit.Geo):
            bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
        P, N, T, K = triangles(shape)
        self.n += 1
        by = next(f.f_code.co_name for f in calls() if f.f_code.co_name not in ('add', 'calls') and f.f_code.co_name[0] != '<')
        self.spent[by] = self.spent.get(by, 0) + len(T)
        r = tkit.rng((self.id, self.n))
        seed = r.random() if tone is None else tone
        uv = laid(P, N, 'level' if mat in LEVEL else grain) if lay is None else lay(P)
        uv = uv - uv.min(axis=0) + [r.random() * 9, 0.0 if mat in LEVEL else r.random() * 9]
        if face:                                                     # a picture is drawn on it: 1 to 2 from its left to its right, and up
            uv = 1.0 + (P[:, :2] - P[:, :2].min(axis=0)) / np.ptp(P[:, :2], axis=0)
        if M is not None:
            M = np.array(M, dtype=float)
            P = P @ M[:3, :3].T + M[:3, 3]
            N = N @ np.linalg.inv(M[:3, :3])
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
            if np.linalg.det(M[:3, :3]) < 0:
                flip = np.arange(len(P)).reshape(-1, 3)[:, ::-1].ravel()
                P, N, uv = P[flip], N[flip], uv[flip]
                T = T[:, ::-1]
                K = None if K is None else K[flip]
        if only:                                                     # the sides nobody sees are neither fetched nor given room on the map
            A = P.reshape(-1, 3, 3)
            F = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
            F /= np.maximum(np.linalg.norm(F, axis=1), 1e-12)[:, None]
            keep = np.max(F @ np.array(only, dtype=float).T, axis=1) > 0.35
            some = np.repeat(keep, 3)
            P, N, uv, T, K = P[some], N[some], uv[some], T[keep], None if K is None else K[some]
        self.pieces.append(dict(mesh=to, mat=IDS[mat], P=P, N=N, T=T, uv=uv, seed=np.full(len(P), seed) if K is None or tone is not None else K, toned=K is not None and tone is None, by=by, mapped=mapped, ghost=ghost, aside=lit_at, soft=soft))
        return self

    def pivot(self, name, at):
        self.pivots[name] = [float(v) for v in at]

    def spot(self, name, at):
        """A place the site's code asks for by name."""
        self.points[name] = [round(float(v), 4) for v in at]

    def shade(self, shape):
        self.shades.append(tkit.geo(shape))

    def light(self, channel, kind, at, watts, **more):
        self.lights.append(dict(channel=channel, kind=kind, at=at, watts=watts, **more))

    def point(self, channel, at, watts, radius=0.1):
        self.light(channel, 'POINT', at, watts, radius=radius)

    def area(self, channel, at, to, w, h, watts, spread=180.0):
        """spread: how wide it throws its light, degrees: less than 180 for an opening deep in a roof."""
        self.light(channel, 'AREA', at, watts, to=to, w=w, h=h, **({} if spread == 180.0 else dict(spread=spread)))

    def sun(self, channel, toward, strength, angle=1.0):
        self.light(channel, 'SUN', toward, strength, angle=angle)

    def tris(self):
        return sum(len(p['T']) for p in self.pieces)

    # -- what nobody sees

    def eyes(self, tree, step=0.75):
        """Where a visitor's eye may be: over every open spot of the floor, standing and in a jump, and before the door (self.outside)."""
        lo = np.min([p['P'].min(axis=0) for p in self.pieces if p['mapped']], axis=0)
        hi = np.max([p['P'].max(axis=0) for p in self.pieces if p['mapped']], axis=0)
        from mathutils import Vector
        spots = [(x, z) for x in np.arange(lo[0] + 0.3, hi[0] - 0.2, step) for z in np.arange(lo[2] + 0.3, hi[2] - 0.2, step)]
        free = [(x, z) for x, z in spots if (tree.ray_cast(Vector((x, 1.95, z)), Vector((0, -1, 0)))[0] or Vector((0, 9, 0))).y < 0.06]
        return [Vector((x, y, z)) for x, z in free for y in (1.6, 2.5)] + [Vector(o) for o in self.outside]

    def unseen(self):
        """Marks the faces that no eye reaches: undersides, backs, what is stacked under something else. They stay for the bake, and are not written."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        still = [p for p in self.pieces if p['mesh'] == 'still' and not p['ghost']]
        tree = BVHTree.FromPolygons(np.concatenate([p['P'] for p in still]).tolist(), np.arange(sum(len(p['P']) for p in still)).reshape(-1, 3).tolist())
        eyes = self.eyes(tree)
        order = np.random.default_rng(5).permutation(len(eyes))
        eyes = [eyes[i] for i in order]
        E = np.array([e[:] for e in eyes])
        was = now = 0
        last = 0
        for p in self.pieces:
            A = p['P'].reshape(-1, 3, 3)
            p['keep'] = np.ones(len(A), dtype=bool)
            was += len(A)
            if p['mapped'] or p['mesh'] != 'still':
                now += len(A)
                continue
            F = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
            F /= np.maximum(np.linalg.norm(F, axis=1), 1e-12)[:, None]
            for i in range(len(A)):
                mid = A[i].mean(axis=0)
                some = [mid] + ([mid * 0.25 + c * 0.75 for c in A[i]] if EYES > 20 else [])
                found, facing = False, ()
                for s in some:
                    to = E - s
                    far = np.linalg.norm(to, axis=1)
                    facing = np.flatnonzero(to @ F[i] > 0.02 * far)
                    if not len(facing):
                        break
                    facing = np.concatenate([[last] if last in facing[:1] else [], facing]).astype(int)
                    at = Vector(s + F[i] * 0.0015)
                    for j in facing[:EYES]:
                        way = eyes[j] - at
                        if tree.ray_cast(at, way.normalized(), way.length)[0] is None:
                            found, last = True, j
                            break
                    if found:
                        break
                p['keep'][i] = found or (len(facing) > 0 and np.linalg.norm(np.cross(A[i][1] - A[i][0], A[i][2] - A[i][0])) > 0.03)      # of a large face a strip may show that no sample lies on
            self.halves(p, A, F)
            now += int(p['keep'].sum())
        print('NOTE %d of %d triangles are seen from %d places, %.0f s' % (now, was, len(eyes), time.time() - self.began), flush=True)

    @staticmethod
    def halves(p, A, F):
        """The other half of a flat face one half of which is seen: left out, it is a black tooth in the piece's edge."""
        keep = p['keep']
        spots = np.round(A, 4)
        long = np.linalg.norm(A - np.roll(A, 1, axis=1), axis=2).max(axis=1)
        at = {}
        for i in range(len(A)):
            c = [tuple(v) for v in spots[i]]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                at.setdefault(frozenset((c[a], c[b])), []).append(i)
        more = [i for both in at.values() if len(both) == 2 for i, j in (both, both[::-1]) if keep[j] and not keep[i] and long[i] > 0.03 and F[i] @ F[j] > 0.9995]
        keep[more] = True
        if p['soft']:                                                # a rounded thing among others (soft=True): what stands next to a face that is seen stays, or slivers of it are missing from up close
            keep[[j for both in at.values() if any(keep[i] for i in both) for j in both]] = True

    # -- the bake

    def object(self, name, pieces):
        """Pieces as one Blender mesh, corner for corner."""
        V, L, N, C, off = [], [], [], [], 0
        for p in pieces:
            used, inv = np.unique(p['T'].ravel(), return_inverse=True)
            at = np.zeros((len(used), 3))
            at[inv] = p['P'] if p['aside'] is None else p['P'] + p['aside']
            V.append(at)
            L.append(inv + off)
            N.append(p['N'])
            C.append(np.tile([*ALBEDO[p['mat']], 1.0], (len(inv), 1)))
            off += len(used)
        V, L, N, C = np.concatenate(V) @ TO_BLENDER.T, np.concatenate(L), np.concatenate(N) @ TO_BLENDER.T, np.concatenate(C)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(V))
        me.vertices.foreach_set('co', V.ravel().astype(np.float32))
        me.loops.add(len(L))
        me.loops.foreach_set('vertex_index', L.astype(np.int32))
        me.polygons.add(len(L) // 3)
        me.polygons.foreach_set('loop_start', np.arange(0, len(L), 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.normals_split_custom_set(N.astype(np.float32).tolist())
        me.color_attributes.new('alb', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', C.ravel().astype(np.float32))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        tree = m.node_tree
        tree.nodes.clear()
        out, bsdf, col = (tree.nodes.new(t) for t in ('ShaderNodeOutputMaterial', 'ShaderNodeBsdfDiffuse', 'ShaderNodeVertexColor'))
        col.layer_name = 'alb'
        tree.links.new(col.outputs['Color'], bsdf.inputs['Color'])
        tree.links.new(bsdf.outputs[0], out.inputs[0])
        me.materials.append(m)
        return ob

    def lamps(self):
        made = []
        for l in self.lights:
            d = bpy.data.lights.new('l', l['kind'])
            d.energy = l['watts']
            ob = bpy.data.objects.new('l', d)
            at = TO_BLENDER @ np.array(l['at'], dtype=float)
            if l['kind'] == 'SUN':
                way = -at
                d.angle = math.radians(l['angle'])
            else:
                ob.location = at
                way = TO_BLENDER @ np.array(l['to'], dtype=float) - at if 'to' in l else None
            if l['kind'] == 'POINT':
                d.shadow_soft_size = l['radius']
            if l['kind'] == 'AREA':
                d.shape, d.size, d.size_y = 'RECTANGLE', l['w'], l['h']
                if 'spread' in l:
                    d.spread = math.radians(l['spread'])
            if way is not None:
                from mathutils import Vector
                ob.rotation_euler = Vector(way).to_track_quat('-Z', 'Y').to_euler()
            bpy.context.scene.collection.objects.link(ob)
            made.append((l['channel'], ob))
        return made

    def bake(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.engine = 'CYCLES'
        prefs = bpy.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type = 'METAL'
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type != 'CPU'
            scene.cycles.device = 'GPU'
        except (TypeError, AttributeError):
            scene.cycles.device = 'CPU'
        scene.cycles.max_bounces, scene.cycles.diffuse_bounces = 6, 6
        scene.cycles.sample_clamp_indirect = 8.0
        scene.world = bpy.data.worlds.new('dark')
        scene.world.color = (0, 0, 0)
        solid = [p for p in self.pieces if not p['ghost']]
        maps, corners = [p for p in solid if p['mapped']], [p for p in solid if not p['mapped']]
        A, B = self.object('mapped', maps), self.object('corners', corners)
        if self.shades:
            g = tkit.merge(self.shades)
            me = bpy.data.meshes.new('shade')
            me.from_pydata((g.V @ TO_BLENDER.T).tolist(), [], [list(f) for f in np.split(g.L, np.cumsum(g.C)[:-1])])
            bpy.context.scene.collection.objects.link(bpy.data.objects.new('shade', me))
        lamps = self.lamps()
        # The map's own places.
        bpy.context.view_layer.objects.active = A
        A.select_set(True)
        A.data.uv_layers.new(name='map')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.empty(len(A.data.loops) * 2, dtype=np.float32)
        A.data.uv_layers['map'].data.foreach_get('uv', uv)
        img = bpy.data.images.new('map', MAP, MAP, alpha=False, float_buffer=True)
        tree = A.data.materials[0].node_tree
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = img
        tree.nodes.active = node
        attr = B.data.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
        B.data.color_attributes.active_color = attr
        out_map, out_corner = np.zeros((CHANNELS, MAP, MAP)), np.zeros((CHANNELS, len(B.data.loops)))
        bk = scene.render.bake
        bk.use_pass_direct = bk.use_pass_indirect = True
        bk.use_pass_color = False
        bk.margin = 6
        for c in range(CHANNELS):
            if not any(ch == c for ch, _ in lamps):
                continue
            for ch, ob in lamps:
                ob.hide_render = ch != c
            for ob, target in ((A, 'IMAGE_TEXTURES'), (B, 'VERTEX_COLORS')):
                for o in (A, B):
                    o.select_set(o is ob)
                bpy.context.view_layer.objects.active = ob
                bk.target = target
                scene.cycles.samples = SAMPLES * (2 if target == 'IMAGE_TEXTURES' else 3)
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target=target, margin=6, use_clear=True)
            px = np.empty(MAP * MAP * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            out_map[c] = px.reshape(MAP, MAP, 4)[:, :, :3] @ [0.3, 0.6, 0.1]
            cl = np.empty(len(B.data.loops) * 4, dtype=np.float32)
            B.data.color_attributes['light'].data.foreach_get('color', cl)
            out_corner[c] = cl.reshape(-1, 4)[:, :3] @ [0.3, 0.6, 0.1]
            print('BAKED channel %d, %.0f s' % (c, time.time() - self.began), flush=True)
        at = 0
        for p in corners:
            p['light'] = out_corner[:, at:at + len(p['P'])].T
            at += len(p['P'])
        at = 0
        uv = uv.reshape(-1, 2)
        for p in maps:
            p['map'] = uv[at:at + len(p['P'])]
            at += len(p['P'])
        return out_map

    def write(self, folder):
        print('ROOM %s %s: %d pieces, %d triangles' % (self.id, self.mode, len(self.pieces), self.tris()), flush=True)
        print('NOTE triangles: ' + ', '.join('%s %d' % kv for kv in sorted(self.spent.items(), key=lambda kv: -kv[1])), flush=True)
        self.unseen()
        kept = {}
        for p in self.pieces:
            kept[p['by']] = kept.get(p['by'], 0) + int(p['keep'].sum())
        print('NOTE triangles written: ' + ', '.join('%s %d' % kv for kv in sorted(kept.items(), key=lambda kv: -kv[1])), flush=True)
        light = self.bake()
        for p in self.pieces:
            some = np.repeat(p['keep'], 3)
            for key in ('P', 'N', 'uv', 'light', 'map', 'seed'):
                if key in p:
                    p[key] = p[key][some]
        out = {}
        names = sorted({p['mesh'] for p in self.pieces}, key=lambda n: (n != 'still', n))
        for name in names:
            some = [p for p in self.pieces if p['mesh'] == name]
            n = sum(len(p['P']) for p in some)
            out['P:' + name] = np.concatenate([p['P'] for p in some])
            out['N:' + name] = np.concatenate([p['N'] for p in some])
            out['U:' + name] = np.concatenate([p['map'] if p['mapped'] else p['uv'] for p in some])
            out['L:' + name] = np.concatenate([p.get('light', np.zeros((len(p['P']), 3))) for p in some])
            out['M:' + name] = np.concatenate([np.stack([np.full(len(p['P']), p['mat']), np.clip(p['seed'], 0, 1) * 255, np.full(len(p['P']), 2.0 if p['toned'] else 1.0 * p['mapped'])], axis=1) for p in some])
            assert len(out['P:' + name]) == n
        import json
        meta = dict(id=self.id, mode=self.mode, names=names, pivots=self.pivots, spots=self.points, paints=list(IDS), **({'close': self.close} if self.close else {}))
        path = os.path.join(folder, '%s-%s.npz' % (self.id, self.mode))
        np.savez(path, map=light.astype(np.float32), meta=np.array(json.dumps(meta)), **out)
        print('WROTE %s, %.0f s' % (path, time.time() - self.began), flush=True)
