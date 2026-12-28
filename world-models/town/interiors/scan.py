# A museum's scan of a carved head made small enough to keep: the raw file (a hundred megabytes, never committed) in, and out of it
#
#   scans/<name>.npz      the head in few triangles, most of them on its face: V places in metres, the axis through the head at 0, y up from its foot, its face along +z;
#                         T triangles; K how deep each corner lies among what is round it (0 a hollow, 1 a ridge); N which way the scan itself looks there, of 127
#   scans/<name>.json     where the raw file came from, its SHA-256, and what was done to it
#   <raw>/<name>-relief.npy          the scan's own surface, as fine as it was taken, seen from all round the axis: red, how far it leans round the axis; green, how far up;
#                         blue, how far from the axis it is, of REACH: what stands behind something else is not to wear that one's surface. scripts/make-photos.py writes it as public/world/village/sets/<name>/relief.webp, and the site's shader
#                         (src/world/village/interiors/sets.js) lays it on the few triangles
#
#   blender --background --python scan.py -- <folder of raw files> [name]
#
# A room asks for one by cast(name): a sculpt.Skin, as faces.py makes them.
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
KEPT = os.path.join(HERE, 'scans')
REACH = 0.16
# high: how tall it is made, foot and all, in metres. The scan's file has no unit in it: this makes her head a child's, 0.21 m from chin to crown. front: which way it looks
# in the file, degrees about its upright, from +x. face: the middle of the face, over the foot and off the axis, as shares of the height, and how far round that the triangles are thick.
# locks: how thick they are where the hair is cut deep, as a share of the face's: with none of it said, by how far that is from the face.
# faces: in place of face where a scan has more than one: the middle of each as (up, across, out, how far round), across along its own right, +x. Nothing is thinned for being behind.
# bow: how far the head is bent forward, degrees. Its picture is then taken with the head held upright and the axis through its middle, by lifted(): down and ahead are printed and kept in the
# .json. The mesh stays bowed, so the room's shader moves a spot the same way before it looks it up, and turns the way it finds there back.
SCANS = {
    'minatia-polla': dict(file='smk/KAS1227-minatia-polla.stl', high=0.455, front=-90.0, triangles=10400, face=(0.66, 0.17, 0.17), locks=0.86, wide=1024, tall=1024,
                          page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_ung_pige,_Minatia_Polla,_,_KAS1227,_Statens_Museum_for_Kunst,_3D_model.stl',
                          url='https://upload.wikimedia.org/wikipedia/commons/9/9e/Ubekendt%2C_Portr%C3%A6t_af_ung_pige%2C_Minatia_Polla%2C_%2C_KAS1227%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # The goddess of marriage, for the shrine: larger than life, 0.27 m from chin to crown. Her neck leans back from under her head, so the front of it and her breast keep their own corners.
    'hera-barberini': dict(file='smk/KAS622-hera-barberini.stl', high=0.580, front=-90.0, triangles=6900, face=(0.74, 0.10, 0.25), wide=1024, tall=1024,
                           page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Hoved_fra_statuen_Hera_Barberini,_,_KAS622,_Statens_Museum_for_Kunst,_3D_model.stl',
                           url='https://upload.wikimedia.org/wikipedia/commons/b/bd/Ubekendt%2C_Hoved_fra_statuen_Hera_Barberini%2C_%2C_KAS622%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # Two heads back to back, seen from the side: its front here is the seam between them, Aristophanes looks to -x and Menander to +x, so one side of both faces is to the room.
    'aristophanes-menander': dict(file='smk/KAS341-aristophanes-menander.stl', high=0.46, front=-90.0, triangles=8000, face=(0.64, -0.30, 0.30), locks=0.95, wide=1536, tall=1024,
                                  page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6tter_af_Aristophanes_%26_Menander,_gr%C3%A6ske_komediedigtere,_,_KAS341,_Statens_Museum_for_Kunst,_3D_model.stl',
                                  url='https://upload.wikimedia.org/wikipedia/commons/c/c6/Ubekendt%2C_Portr%C3%A6tter_af_Aristophanes_%26_Menander%2C_gr%C3%A6ske_komediedigtere%2C_%2C_KAS341%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # Of these two the face's middle is given out in the air before the nose, and wide: nothing is so near it that it is kept whole, so the triangles thin out evenly from the nose back.
    'homer': dict(file='smk/KAS210-homer.stl', high=0.52, front=-90.0, triangles=3000, face=(0.72, 0.50, 0.40), wide=1024, tall=1024,
                  page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portræt_af_Homer_8_årh_fKr_,_græsk_digter,_,_KAS210,_Statens_Museum_for_Kunst,_3D_model.stl',
                  url='https://upload.wikimedia.org/wikipedia/commons/9/96/Ubekendt%2C_Portr%C3%A6t_af_Homer_8_%C3%A5rh_fKr_%2C_gr%C3%A6sk_digter%2C_%2C_KAS210%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    'plato': dict(file='smk/KAS2111-plato.stl', high=0.40, front=-90.0, triangles=2600, face=(0.60, 0.62, 0.47), wide=1024, tall=1024,
                  page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Platon_427-347_fKr_,_græsk_filosof,_,_KAS2111,_Statens_Museum_for_Kunst,_3D_model.stl',
                  url='https://upload.wikimedia.org/wikipedia/commons/3/33/Ubekendt%2C_Platon_427-347_fKr_%2C_gr%C3%A6sk_filosof%2C_%2C_KAS2111%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # a statue's head and shoulders, well over life, looking down: up on a bracket he looks at whoever stands before him
    'antinous-dionysus': dict(file='smk/KAS1513-antinous-dionysus.stl', high=0.66, front=-62.0, triangles=7500, face=(0.55, 0.18, 0.16), locks=0.55, bow=35.0, wide=1024, tall=1024,
                              page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Buste_fra_statue_af_Antinoos_som_Dionysos,_med_efeukrans_med_druer,_,_KAS1513,_Statens_Museum_for_Kunst,_3D_model.stl',
                              url='https://upload.wikimedia.org/wikipedia/commons/8/8b/Ubekendt%2C_Buste_fra_statue_af_Antinoos_som_Dionysos%2C_med_efeukrans_med_druer%2C_%2C_KAS1513%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # a magistrate for the customs desk, head, shoulders and toga, a little over life; he looks to his right, so his face and not his shoulders gives the front
    'togate-man': dict(file='smk/KAS685-togate-man.stl', high=0.76, front=-108.0, triangles=8900, face=(0.795, 0.14, 0.135), locks=0.92, wide=1024, tall=1024,
                       page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Mand_med_kortstudset_h%C3%A5r_og_sk%C3%A6g_Toga_med_vandret_fold,_trabea,_,_KAS685,_Statens_Museum_for_Kunst,_3D_model.stl',
                       url='https://upload.wikimedia.org/wikipedia/commons/b/b2/Ubekendt%2C_Mand_med_kortstudset_h%C3%A5r_og_sk%C3%A6g_Toga_med_vandret_fold%2C_trabea%2C_%2C_KAS685%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # The one of these whose page gives his size: 0.52 m, foot and all, so his head is as large as life. The face's middle is given out before the nose, as homer's is. The foot's own triangles, a fifth of them, are not used (counting-house.py portrait()).
    'julius-caesar': dict(file='smk/KAS297-julius-caesar.stl', high=0.52, front=-90.0, triangles=9700, face=(0.70, 0.40, 0.36), locks=0.95, wide=1024, tall=1024,
                          page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Julius_Caesar,_,_KAS297,_Statens_Museum_for_Kunst,_3D_model.stl',
                          url='https://upload.wikimedia.org/wikipedia/commons/1/11/Ubekendt%2C_Julius_Caesar%2C_%2C_KAS297%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # A herm, squared to the wall it stands at: its front is its block's, and the head on it is turned a little to its own right. Life size, 0.19 m from its beard to the helmet's rim.
    'miltiades': dict(file='smk/KAS519-miltiades.stl', high=0.560, front=-90.0, triangles=7300, face=(0.54, 0.20, 0.19), locks=0.80, wide=1024, tall=1024,
                      page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Hjelmklædt_kriger,_Miltiades,_,_KAS519,_Statens_Museum_for_Kunst,_3D_model.stl',
                      url='https://upload.wikimedia.org/wikipedia/commons/0/02/Ubekendt%2C_Hjelmkl%C3%A6dt_kriger%2C_Miltiades%2C_%2C_KAS519%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # A watchman for the gate house, head, chest and cloak: life size, 0.23 m from chin to crown. He looks to his right, so his face and not his shoulders gives the front, and the face's middle is given out before the nose, as homer's is; the second of the two is his cloak.
    # His shoulders are wider than REACH: gatehouse.js says where that ends. The turned foot's own triangles are not used (gatehouse.py watchman()).
    'bearded-man': dict(file='smk/KAS1087-bearded-general.stl', high=0.60, front=-114.0, triangles=8050, faces=[(0.74, 0.03, 0.40, 0.34), (0.37, 0.26, 0.09, 0.15)], locks=0.90, wide=1536, tall=1536,
                        page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_sk%C3%A6gget_mand_med_feltherrekappe_over_venstre_skulder,_,_KAS1087,_Statens_Museum_for_Kunst,_3D_model.stl',
                        url='https://upload.wikimedia.org/wikipedia/commons/e/e3/Ubekendt%2C_Portr%C3%A6t_af_sk%C3%A6gget_mand_med_feltherrekappe_over_venstre_skulder%2C_%2C_KAS1087%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # The philosopher emperor, a little over life: his face looks straight ahead, and behind the beard's edge and the ears his neck keeps its own corners.
    'marcus-aurelius': dict(file='smk/KAS979-marcus-aurelius.stl', high=0.66, front=-90.0, triangles=8500, face=(0.67, 0.18, 0.18), locks=0.78, wide=1024, tall=1024,
                            page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_Marcus_Aurelius_kejser_161-180_eKr_,_,_KAS979,_Statens_Museum_for_Kunst,_3D_model.stl',
                            url='https://upload.wikimedia.org/wikipedia/commons/7/7b/Ubekendt%2C_Portr%C3%A6t_af_Marcus_Aurelius_kejser_161-180_eKr_%2C_%2C_KAS979%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # A lady for the bakery, a little over life: her face looks to the left of her shoulders, and it is the face that gives the front. Its middle is given out before the nose, as homer's is. Her foot is not used (bakery.py lady()).
    'roman-lady': dict(file='smk/KAS720-roman-lady.stl', high=0.56, front=-68.0, triangles=9600, face=(0.75, 0.40, 0.36), locks=0.90, wide=1024, tall=1024,
                       page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_romersk_dame_Frisure_med_midterskilning_og_let_b%C3%B8lgende_h%C3%A5r_samlet_i_nakken,_,_KAS720,_Statens_Museum_for_Kunst,_3D_model.stl',
                       url='https://upload.wikimedia.org/wikipedia/commons/8/88/Ubekendt%2C_Portr%C3%A6t_af_romersk_dame_Frisure_med_midterskilning_og_let_b%C3%B8lgende_h%C3%A5r_samlet_i_nakken%2C_%2C_KAS720%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # The strong man at rest, for the smithy: over life, 0.40 m from the crown to the end of his beard. His face gives the front and not his shoulders, which are turned from it; he looks down.
    'herakles-farnese': dict(file='smk/KAS701-herakles-farnese.stl', high=0.720, front=-50.0, triangles=7950, faces=((0.66, -0.09, 0.50, 0.37), (0.98, -0.09, 0.17, 0.16)), locks=0.92, bow=28.0, wide=1280, tall=1280,
                             page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Herakles_fra_statue_af_Herakles_Farnese_typen,_,_KAS701,_Statens_Museum_for_Kunst,_3D_model.stl',
                             url='https://upload.wikimedia.org/wikipedia/commons/6/62/Ubekendt%2C_Herakles_fra_statue_af_Herakles_Farnese_typen%2C_%2C_KAS701%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # the logician for the copy house, old, bald, a cloak over his shoulders, his head pushed forward: a tenth over life. His turned foot is not used (tenement.py logician())
    'chrysippos': dict(file='smk/KAS602-chrysippos.stl', high=0.560, front=-90.0, triangles=8000, face=(0.68, 0.36, 0.33), locks=0.90, wide=1024, tall=1024,
                       page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_Chrysippos_ca_280-207_fKr_,_gr%C3%A6sk_filosof,_,_KAS602,_Statens_Museum_for_Kunst,_3D_model.stl',
                       url='https://upload.wikimedia.org/wikipedia/commons/d/d8/Ubekendt%2C_Portr%C3%A6t_af_Chrysippos_ca_280-207_fKr_%2C_gr%C3%A6sk_filosof%2C_%2C_KAS602%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # A man whose name the museum does not give, for the hall where it is names that tell four doors apart. He looks a little to his right; the foot's own triangles are not used (bellhall.py nobody()).
    'unnamed-man': dict(file='smk/KAS1100-portrait-of-a-man.stl', high=0.58, front=-98.0, triangles=8400, face=(0.69, 0.20, 0.19), locks=0.85, wide=1024, tall=1024,
                        page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_mand,_,_KAS1100,_Statens_Museum_for_Kunst,_3D_model.stl',
                        url='https://upload.wikimedia.org/wikipedia/commons/b/be/Ubekendt%2C_Portr%C3%A6t_af_mand%2C_%2C_KAS1100%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
    # A bearded man with his helmet pushed up off his face, for the post: life size, 0.20 m from his beard to the helmet's rim. The face's middle is given out before the nose, as homer's is. The foot's own triangles are not used (post.py portrait()).
    'phocion': dict(file='smk/KAS2373-phocion-hermes.stl', high=0.58, front=-81.0, triangles=8500, face=(0.43, 0.42, 0.36), locks=0.90, wide=1024, tall=1024,
                    page='https://commons.wikimedia.org/wiki/File:Ubekendt,_Hoved_tidligere_p%C3%A5sat_Hermes,_s%C3%A5kaldt_Fokion,_,_KAS2373,_Statens_Museum_for_Kunst,_3D_model.stl',
                    url='https://upload.wikimedia.org/wikipedia/commons/9/92/Ubekendt%2C_Hoved_tidligere_p%C3%A5sat_Hermes%2C_s%C3%A5kaldt_Fokion%2C_%2C_KAS2373%2C_Statens_Museum_for_Kunst%2C_3D_model.stl'),
}


def cast(name):
    """The head a room stands on something: its normals the way its skin lies, its hollows for the dust."""
    import sculpt
    got = np.load(os.path.join(KEPT, name + '.npz'))
    V, T, K = got['V'].astype(float), got['T'].astype(np.int64), got['K'].astype(float) / 255
    N = np.zeros_like(V)
    if 'N' in got.files:
        N = got['N'].astype(float)
    else:                                                             # one cut before the scan's own were kept
        F = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        for k in range(3):
            np.add.at(N, T[:, k], F)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    return sculpt.Skin(V, T, N[T].reshape(-1, 3), np.round(K[T].ravel() * 12) / 12, None, 'stone')


def blurred(a, r):
    """A picture that closes on itself left to right, softened over r spots each way, three times a box."""
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode='wrap' if axis else 'edge'), axis=axis)
            hi, lo = (c[2 * r + 1:], c[:-2 * r - 1]) if axis == 0 else (c[:, 2 * r + 1:], c[:, :-2 * r - 1])
            a = (hi - lo) / (2 * r + 1)
    return a


def lifted(A, bow, down=0.0, ahead=0.0):
    """Places, or ways with nothing taken off, as they are once a head that is bowed so many degrees is held upright."""
    if not bow:
        return A
    s, c = math.sin(math.radians(bow)), math.cos(math.radians(bow))
    return np.stack([A[:, 0], A[:, 1] * c + A[:, 2] * s - down, A[:, 2] * c - A[:, 1] * s - ahead], axis=1)


def make(name, raw):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    o = SCANS[name]
    path = os.path.join(raw, o['file'])
    with open(path, 'rb') as f:
        sha = hashlib.file_digest(f, 'sha256').hexdigest()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    me = ob.data
    V = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get('co', V)
    V = V.reshape(-1, 3).astype(float)
    was = len(me.polygons)
    # Metres, y up, the face along +z, the axis through the middle of the head.
    k = o['high'] / np.ptp(V[:, 2])
    a = math.radians(o['front'])
    ahead, right = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    U = np.stack([V[:, :2] @ right, V[:, 2] - V[:, 2].min(), V[:, :2] @ ahead], axis=1) * k
    head = U[(U[:, 1] > 0.55 * o['high'])]
    mid = (head.min(axis=0) + head.max(axis=0)) / 2
    U[:, [0, 2]] -= mid[[0, 2]]
    me.vertices.foreach_set('co', U.astype(np.float32).ravel())
    me.update()
    T = np.empty(was * 3, dtype=np.int32)
    me.loops.foreach_get('vertex_index', T)
    T = T.reshape(-1, 3)
    print('SCAN %s: %d triangles, %.3f by %.3f by %.3f m, sha256 %s' % (name, was, *np.ptp(U, axis=0), sha), flush=True)

    # Its own surface, seen from all round.
    W, H = o['wide'], o['tall']
    bow, down, ahead = o.get('bow', 0.0), 0.0, 0.0
    if bow:
        S = lifted(U, bow)
        down = float(S[:, 1].max()) - o['high']
        top = S[S[:, 1] - down > 0.55 * o['high'], 2]
        ahead = float(top.min() + top.max()) / 2
    N = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertex_normals.foreach_get('vector', N)
    N = lifted(N.reshape(-1, 3), bow)
    tree = BVHTree.FromPolygons(lifted(U, bow, down, ahead).tolist(), T.tolist())
    if bow:
        print('BOWED %.1f degrees: held upright for its picture, down %.4f, ahead %.4f' % (bow, down, ahead), flush=True)
    R, L = np.zeros((H, W)), np.zeros((H, W, 3))
    met = np.zeros((H, W), dtype=bool)
    for j in range(H):
        y = o['high'] * (1 - (j + 0.5) / H)
        for i in range(W):
            t = ((i + 0.5) / W - 0.5) * math.tau
            s, c = math.sin(t), math.cos(t)
            at, _, f, d = tree.ray_cast(Vector((0.4 * s, y, 0.4 * c)), Vector((-s, 0, -c)), 0.4)
            if at is None:
                continue
            n = N[T[f]].mean(axis=0)
            R[j, i], met[j, i] = 0.4 - d, True
            L[j, i] = n[0] * c - n[2] * s, n[1], n[0] * s + n[2] * c
    L /= np.maximum(np.linalg.norm(L, axis=2), 1e-9)[..., None]
    deep = np.clip(0.5 + (R - blurred(R, 9)) / 0.0045, 0, 1)
    pic = np.stack([0.5 + 0.5 * L[..., 0], 0.5 + 0.5 * L[..., 1], np.clip(R / REACH, 0, 1)], axis=2)
    pic[~met] = [0.5, 0.5, 0.0]
    np.save(os.path.join(raw, name + '-relief.npy'), (pic * 255).round().astype(np.uint8))      # Blender's Python has nothing to write WebP with: scripts/make-photos.py does it
    print('LAID %d by %d, %.0f percent of it met' % (W, H, 100 * met.mean()), flush=True)

    # Few triangles: evenly to a hundred thousand, then the hollow behind and the underside off, then by where the face is.
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('few', 'DECIMATE')
    m.ratio = 100000 / was
    bpy.ops.object.modifier_apply(modifier=m.name)
    me = ob.data
    P = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get('co', P)
    P = P.reshape(-1, 3)
    Q = np.empty(len(me.polygons) * 3, dtype=np.int32)
    me.loops.foreach_get('vertex_index', Q)
    Q = Q.reshape(-1, 3)
    ways = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertex_normals.foreach_get('vector', ways)
    ways = ways.reshape(-1, 3).copy()
    whole = BVHTree.FromPolygons(P.tolist(), Q.tolist())
    faces = o.get('faces') or [(o['face'][0], 0.0, o['face'][1], o['face'][2])]
    far = np.min([np.linalg.norm((P - [x * o['high'], up * o['high'], out * o['high']]) * [1.0, 0.85, 0.9], axis=1) / (r * o['high']) for up, x, out, r in faces], axis=0)
    back = 0.0 if 'faces' in o else np.clip((P[:, 2] + 0.02) / -0.05, 0, 1)
    keep = np.clip(1.25 - 0.55 * far, 0.42, 1.0) * (1 - 0.45 * back)
    if 'locks' in o:                                                  # where the surface turns within a finger's breadth there are curls, or a lock on the neck
        edges = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 0]]])
        turns, many = np.zeros(len(P)), np.bincount(edges[:, 0], minlength=len(P))
        bend = 1 - np.sum(ways[edges[:, 0]] * ways[edges[:, 1]], axis=1)
        for _ in range(8):
            turns = np.bincount(edges[:, 0], bend, minlength=len(P)) / np.maximum(many, 1)
            bend = turns[edges[:, 1]]
        cut = np.clip(turns / np.percentile(turns, 85), 0, 1)
        keep = np.maximum(keep, o['locks'] * cut * (1 - 0.35 * back))
    keep = np.where(P[:, 1] < 0.21 * o['high'], 0.42, keep)            # its foot is turned: too few corners and it is no longer round
    group = ob.vertex_groups.new(name='face')
    for q in range(41):
        some = np.flatnonzero(np.round(keep * 40) == q)
        if len(some):
            group.add(some.tolist(), q / 40, 'REPLACE')
    m = ob.modifiers.new('fewer', 'DECIMATE')
    m.ratio = o['triangles'] / len(me.polygons)
    m.vertex_group, m.vertex_group_factor, m.invert_vertex_group = 'face', 2.6, True
    bpy.ops.object.modifier_apply(modifier=m.name)
    me = ob.data
    me.calc_loop_triangles()
    P = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get('co', P)
    P = P.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
    me.loop_triangles.foreach_get('vertices', T)
    T = T.reshape(-1, 3)
    T = T[~np.all(P[T][:, :, 1] < 0.0015, axis=1)]                    # what it stands on
    used, T = np.unique(T, return_inverse=True)
    P, T = P[used], T.reshape(-1, 3)
    S = lifted(P, bow, down, ahead)
    i = ((np.arctan2(S[:, 0], S[:, 2]) / math.tau + 0.5) * W).astype(int) % W
    j = np.clip(((1 - S[:, 1] / o['high']) * H).astype(int), 0, H - 1)
    look = np.array([ways[Q[whole.find_nearest(Vector(p))[2]]].mean(axis=0) for p in P.tolist()])
    look /= np.maximum(np.linalg.norm(look, axis=1), 1e-9)[:, None]
    os.makedirs(KEPT, exist_ok=True)
    np.savez_compressed(os.path.join(KEPT, name + '.npz'), V=np.round(P, 5).astype(np.float32), T=T.astype(np.uint16), K=(deep[j, i] * 255).astype(np.uint8), N=np.round(look * 127).astype(np.int8))
    done = 'turned to face +z, scaled to %.3f m, %d triangles cut to %d with most of them on the face; its surface laid out round its axis as a %d by %d picture' % (o['high'], was, len(T), W, H)
    if bow:
        done += ', with the head held upright: bow %.1f, down %.4f, ahead %.4f' % (bow, down, ahead)
    with open(os.path.join(KEPT, name + '.json'), 'w') as f:
        json.dump(dict(page=o['page'], file=o['url'], sha256=sha, bytes=os.path.getsize(path), done=done), f, indent=2, ensure_ascii=False)
        f.write('\n')
    front = P[T].mean(axis=1)
    near = np.min([np.linalg.norm(front - [x * o['high'], up * o['high'], out * o['high']], axis=1) / (r * o['high']) for up, x, out, r in faces], axis=0)
    print('KEPT %s: %d triangles, %d of them on the face, %d corners' % (name, len(T), int((near < 1).sum()), len(P)), flush=True)


if '--' in sys.argv and os.path.basename(sys.argv[sys.argv.index('--python') + 1]) == 'scan.py':
    given = sys.argv[sys.argv.index('--') + 1:]
    for each in given[1:] or SCANS:
        make(each, given[0])
