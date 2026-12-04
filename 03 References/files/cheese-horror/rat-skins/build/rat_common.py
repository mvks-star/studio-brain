# Shared helpers for the 4 Christmas rat skins (exec'd by the build scripts).
# Base: Mouse.obj (Roblox Default rat, nose -X, up +Z, tail +X after OBJ import), texture Default1_diff.png (256 px).
import bpy, bmesh, os, math, json
import numpy as np
from mathutils import Vector, Matrix

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in dir() else None


def load_base(W):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=os.path.join(W, "ref", "Mouse.obj"))
    obj = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    obj.name = "Rat"
    # apply the import rotation so world == mesh coords
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(obj.data); bm.free()
    img = bpy.data.images.load(os.path.join(W, "ref", "Default1_diff.png"))
    px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    return obj, px


def sample(px, u, v):
    h, w = px.shape[:2]
    x = np.clip((np.asarray(u) % 1.0) * (w - 1), 0, w - 1)
    y = np.clip((np.asarray(v) % 1.0) * (h - 1), 0, h - 1)
    return px[y.astype(int), x.astype(int), :3]


def classify(rgb):
    """Base texture colour → part name."""
    r, g, b = rgb
    if g > 0.45 and g > r + 0.15 and g > b + 0.1: return "eye"
    if r > 0.5 and g < 0.25 and b < 0.25: return "nose"
    if r > 0.55 and r > g + 0.12: return "pink"      # ears, paws, tail
    if r > 0.85 and g > 0.85 and b > 0.85: return "white"
    if r < 0.12 and g < 0.12 and b < 0.12: return "black"
    return "grey"


def label_parts(bm):
    """connected components of the welded base → body / tail / ear / eye / nose / arm (per face index)"""
    comp = {}; cid = 0
    for f in bm.faces:
        if f.index in comp: continue
        st = [f]; comp[f.index] = cid
        while st:
            c = st.pop()
            for e in c.edges:
                for n in e.link_faces:
                    if n.index not in comp: comp[n.index] = cid; st.append(n)
        cid += 1
    info = {}
    for c in range(cid):
        fs = [f for f in bm.faces if comp[f.index] == c]
        pts = np.array([list(v.co) for f in fs for v in f.verts])
        info[c] = (len(fs), pts.min(0), pts.max(0))
    names = {}
    body = max(info, key=lambda c: info[c][0]); names[body] = "body"
    for c, (cnt, mn, mx) in info.items():
        if c == body: continue
        if mx[2] - mn[2] > 3: names[c] = "tail"
        elif mn[2] > 8.15: names[c] = "ear"
        elif mn[2] > 7.9: names[c] = "eye"
        elif mn[0] < 13.6: names[c] = "nose"
        else: names[c] = "arm"
    return {f.index: names[comp[f.index]] for f in bm.faces}


def ref_mask(W, name, thr=0.86):
    """turnaround crop → silhouette (white background flood-filled from the border, largest blob). row 0 = top"""
    img = bpy.data.images.load(os.path.join(W, "ref", name))
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    light = px[..., :3].min(-1) > thr
    bg = np.zeros_like(light); bg[0, :] = light[0, :]; bg[-1, :] = light[-1, :]; bg[:, 0] = light[:, 0]; bg[:, -1] = light[:, -1]
    while True:
        g = bg.copy()
        g[1:] |= bg[:-1]; g[:-1] |= bg[1:]; g[:, 1:] |= bg[:, :-1]; g[:, :-1] |= bg[:, 1:]
        g &= light
        if (g == bg).all(): break
        bg = g
    return largest_blob(~bg)


def largest_blob(m):
    lab = -np.ones(m.shape, int); best, bestn, cur = None, 0, 0
    for sy, sx in zip(*np.nonzero(m)):
        if lab[sy, sx] >= 0: continue
        st = [(sy, sx)]; lab[sy, sx] = cur; n = 0
        while st:
            y, x = st.pop(); n += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and m[yy, xx] and lab[yy, xx] < 0:
                    lab[yy, xx] = cur; st.append((yy, xx))
        if n > bestn: best, bestn = cur, n
        cur += 1
    return lab == best


def mesh_slices(V, E, zs):
    """exact cross-section extents per height: (ymin, ymax, xmin, xmax) or None"""
    a, b = V[E[:, 0]], V[E[:, 1]]; out = []
    for z in zs:
        cr = (a[:, 2] - z) * (b[:, 2] - z) < 0
        if not cr.any(): out.append(None); continue
        t = (z - a[cr, 2]) / (b[cr, 2] - a[cr, 2]); p = a[cr] + (b[cr] - a[cr]) * t[:, None]
        out.append((float(p[:, 1].min()), float(p[:, 1].max()), float(p[:, 0].min()), float(p[:, 0].max())))
    return out
