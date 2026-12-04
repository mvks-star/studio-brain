# Fit the base rat's FRONT silhouette to the turnaround (Gingerbread front = bare rat, no hat).
# Our profile: exact mesh slices (edge/plane crossings) per height, tail excluded.
# Ref profile: tt_gingerbread_front.png, background flood-filled from the border, largest blob.
# Output: build/fit_front.json  {z: [...], our: [[y0,y1]...], ref: [[y0,y1]...]} in world units (studs),
# ref scaled so its height (floor → ear top) equals ours.
import bpy, bmesh, os, json
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(W, "build", "rat_common.py")).read())


def ref_mask(name, thr=0.86):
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
    m = ~bg
    # largest 4-connected blob
    lab = -np.ones(m.shape, int); best, bestn = None, 0; cur = 0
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


def slices(obj, faces_ok, zs):
    me = obj.data
    V = np.array([v.co[:] for v in me.vertices])
    E = []
    for p in me.polygons:
        if not faces_ok[p.index]: continue
        vs = list(p.vertices)
        for i in range(len(vs)): E.append((vs[i], vs[(i + 1) % len(vs)]))
    E = np.array(E)
    a, b = V[E[:, 0]], V[E[:, 1]]
    out = []
    for z in zs:
        cr = (a[:, 2] - z) * (b[:, 2] - z) < 0
        if not cr.any(): out.append(None); continue
        t = (z - a[cr, 2]) / (b[cr, 2] - a[cr, 2])
        p = a[cr] + (b[cr] - a[cr]) * t[:, None]
        out.append((float(p[:, 1].min()), float(p[:, 1].max()), float(p[:, 0].min()), float(p[:, 0].max())))
    return out


obj, px = load_base(W)
bm = bmesh.new(); bm.from_mesh(obj.data); bm.faces.ensure_lookup_table()
labels = label_parts(bm)
ok = [labels[f.index] != "tail" for f in bm.faces]
zmin = min(v.co.z for v in obj.data.vertices)
ztop = max(v.co.z for f in bm.faces if ok[f.index] for v in f.verts)
zs = np.linspace(zmin + 0.01, ztop - 0.01, 60)
our = slices(obj, ok, zs)

m = ref_mask("tt_gingerbread_front.png")
rows = np.nonzero(m.any(1))[0]; top, bot = rows.min(), rows.max()
scale = (ztop - zmin) / (bot - top)          # studs per px
cols = np.nonzero(m.any(0))[0]
ref = []
for z in zs:
    r = int(round(bot - (z - zmin) / scale))
    c = np.nonzero(m[r])[0]
    ref.append((float(c.min()), float(c.max())) if len(c) else None)
cx = (cols.min() + cols.max()) / 2
ref_w = [((a - cx) * scale, (b - cx) * scale) if a is not None else None for a, b in [(r if r else (None, None)) for r in ref]]
json.dump({"z": zs.tolist(), "our": our, "ref": ref_w, "zmin": zmin, "ztop": ztop, "scale": scale}, open(os.path.join(W, "build", "fit_front.json"), "w"))
print("FIT zmin %.2f ztop %.2f studs/px %.4f" % (zmin, ztop, scale))
for z, o, r in zip(zs[::3], our[::3], ref_w[::3]):
    ow = (o[1] - o[0]) if o else 0; rw = (r[1] - r[0]) if r else 0
    print("z %.2f  our w %.2f (y %.2f..%.2f, x %.2f..%.2f)  ref w %.2f  ratio %.2f" % (z, ow, *(o if o else (0, 0, 0, 0)), rw, rw / ow if ow else 0))
