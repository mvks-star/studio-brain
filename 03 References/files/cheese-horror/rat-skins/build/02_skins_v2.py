# v2 (owner review 2026-12-03: "textures flat, hats ugly, no snow texture, carrot in the wrong place").
# References: ref/turnaround.png (front / left / right / back per skin, crops ref/tt_<skin>_<view>.png).
# Changes vs v1: Cycles AO bake + smooth normals + top light + procedural texture (fur, cloth, cookie, snow);
# small hats on the crown that flop to the rat's left (-Y) like the turnaround; ears ×1.3; Santa hem higher,
# wide fur bib; Elf zig-zag hem; Snowman short carrot on the snout, tight scarf with a knot on the front-left.
# Usage: blender --background --python build/02_skins_v2.py -- [Gingerbread|Santa|Elf|Snowman|all]
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("RAT_OUT", W)   # replicate rounds write review/exports/textures here, not over the delivery
exec(open(os.path.join(W, "build", "rat_common.py")).read())
TEX = 1024

# ── straighten + mirror (v4): the base rat's head, nose, eyes and arms sit 0.67 studs to its left and the face
# is turned ~20° (probe: body centre y 107.31, head/arms centroid y 106.6); the turnaround rat looks straight
# ahead and is symmetric. Head/arms are rotated −20.4° about z and centred, then the −Y half is mirrored.
CY = 107.31
STR_ANG = math.radians(-20.4); STR_PH = Vector((15.4, 106.63, 0)); ARM_C = Vector((14.96, 106.63, 5.9))


def _rot(p, c, a):
    dx, dy = p.x - c.x, p.y - c.y
    return Vector((c.x + dx * math.cos(a) - dy * math.sin(a), c.y + dx * math.sin(a) + dy * math.cos(a), p.z))


STR_SH = CY - _rot(Vector((14.325, 106.45, 8.3)), STR_PH, STR_ANG).y      # eye midpoint → centre line


def straighten_pt(p, part="body"):
    p = Vector(p)
    if part == "arm": return _rot(p, ARM_C, STR_ANG) + Vector((0, CY - ARM_C.y, 0))
    if part == "tail": return p
    s = 1.0 if part in ("ear", "eye", "nose") else _ss(6.5, 7.4, p.z)
    return p.lerp(_rot(p, STR_PH, STR_ANG) + Vector((0, STR_SH, 0)), s)


def _ss(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0); return t * t * (3 - 2 * t)


# ── landmarks in the straightened base (studs) ──
FRONT_Y = CY
HEAD_TOP = Vector((14.76, CY, 8.56))
NECK_Z = 7.05
NECK_C = Vector((15.79, CY, 7.3)); NECK_N = Vector((-0.35, 0, 1))
NOSE_C = Vector((13.59, CY, 7.42))
EYES = (Vector((14.34, CY - 0.27, 8.26)), Vector((14.34, CY + 0.27, 8.26)))    # replaced by the mesh centroids
ARMS = (Vector((14.87, CY - 0.37, 5.55)), Vector((14.87, CY + 0.37, 5.55)))   # paw/cuff points
SIDE = Vector((0, -1, 0))   # rat's left = viewer's right in the front view: hats flop this way

# ── shape fit to the turnaround (05_fit_front.py, front view, both scaled to the same height) ──
# Ref vs base: body width ≈ same, head+ears much bigger (head/body width 0.65 vs 0.44), nose at 40 % of the
# height from the top vs 30 % → head ×1.5 about a pivot at the neck (grows up and forward, not into the body),
# then the body width is fitted per height to the ref silhouette (k(z), measured at build time).
HEAD_PIV = Vector((15.1, CY, 7.15)); HEAD_C0 = Vector((14.8, CY, 7.9)); HEAD_SCALE = 1.5
EAR_SCALE = float(os.environ.get("EAR_SCALE", 1.3))   # extra on top of the head scale (v4 gate: ref ears higher and wider)
EAR_TILT = math.radians(float(os.environ.get("EAR_TILT", 0)))   # v5: ears lean out to the sides (front ref: ears at eye level, outside the hat)
ARM_S = (1.15, 1.6, 1.5)         # arm scale about the shoulder (depth, thickness, length): ref arms reach the bottom
ARM_TOPZ = 6.66                  # straightened arm top; arm paint masks map base heights through arm_z()
NOSE_S = 1.3                     # ref nose ball ≈ 0.26 of the head width
SNOUT = 0.8                      # ref head is rounder: everything in front of the eyes ×0.8 along x
HS = HEAD_SCALE ** 0.85          # accessory size factor (hats, eyes) relative to the v1 numbers
AZ34 = float(os.environ.get("AZ34", 45))   # turnaround "left/right" panels are 3/4 views, not profiles
CX, KX = 16.84, 0.5              # body centre x (slices); depth follows half of the width fit
FIT = {"z": None, "k": None}
BOT_K = float(os.environ.get("BOT_K", 1.0)); BOT_Z = float(os.environ.get("BOT_Z", 5.0))
# straightened base landmarks; the deformed ones are set in setup_landmarks()
FRONT_Y0, NECK_Z0 = FRONT_Y, NECK_Z
HEAD_TOP0, NECK_C0, NOSE_C0, EYES0, ARMS0 = HEAD_TOP, NECK_C, NOSE_C, EYES, ARMS


def arm_z(z):
    return ARM_TOPZ - (ARM_TOPZ - z) * ARM_S[2]


def head_warp(v):
    v = Vector(v)
    w = (1 - _ss(1.4, 2.4, (v - HEAD_C0).length)) * _ss(6.65, 7.3, v.z)
    h = HEAD_PIV + (v - HEAD_PIV) * HEAD_SCALE
    ex = HEAD_PIV.x + (14.3 - HEAD_PIV.x) * HEAD_SCALE          # eye plane after scaling
    if h.x < ex: h.x = ex + (h.x - ex) * SNOUT
    return v.lerp(h, w)


def body_fit(v):
    v = Vector(v)
    if FIT["z"] is None: return v
    k = float(np.interp(v.z, FIT["z"], FIT["k"]))
    k = 1 + (k - 1) * (1 - _ss(6.6, 7.3, v.z))
    k *= BOT_K + (1 - BOT_K) * _ss(3.7, BOT_Z, v.z)    # v6: Santa front ref bottom is narrower (band 9 +14 px)
    return Vector((CX + (v.x - CX) * (1 + (k - 1) * KX), CY + (v.y - CY) * k, v.z))


def deform(v):
    return body_fit(head_warp(v))


warp = deform   # accessory code below places things with warp(<base-mesh point>)


def setup_landmarks():
    global HEAD_TOP, NOSE_C, EYES, NECK_C, FRONT_Y, NECK_Z, ARMS
    HEAD_TOP = deform(HEAD_TOP0); NOSE_C = deform(NOSE_C0); EYES = tuple(deform(e) for e in EYES0)
    ARMS = tuple(deform(a) for a in ARMS0)
    NECK_C = deform(NECK_C0)
    FRONT_Y = deform(Vector((15.2, FRONT_Y0, 6.0))).y
    NECK_Z = deform(Vector((14.9, FRONT_Y0, NECK_Z0))).z


def fit_profile(obj, labels):
    """per-height width factor k(z) = ref width / our width (front view), ref scaled to our height"""
    me = obj.data
    V = np.array([v.co[:] for v in me.vertices])
    E = np.array([(p.vertices[i], p.vertices[(i + 1) % len(p.vertices)]) for p in me.polygons if labels[p.index] != "tail" for i in range(len(p.vertices))])
    zmin = V[:, 2].min(); ztop = V[np.unique(E.ravel()), 2].max()
    zs = np.linspace(zmin + 0.03, ztop - 0.03, 90)
    our = mesh_slices(V, E, zs)
    m = ref_mask(W, os.environ.get("FIT_REF", "tt_gingerbread_front.png"))   # v6: Santa can fit to its own front view
    rows = np.nonzero(m.any(1))[0]; top, bot = rows.min(), rows.max(); sc = (ztop - zmin) / (bot - top)
    k = []
    for z, o in zip(zs, our):
        c = np.nonzero(m[int(round(bot - (z - zmin) / sc))])[0]
        k.append(((c.max() - c.min()) * sc) / max(o[1] - o[0], 1e-3) if (o and len(c)) else 1.0)
    k = np.convolve(np.pad(np.array(k), 3, mode="edge"), np.ones(7) / 7, mode="valid")
    k = np.clip(k, 0.55, 1.35)
    print("FITK", " ".join("%.2f:%.2f" % (z, kk) for z, kk in zip(zs[::6], k[::6])))
    FIT["z"], FIT["k"] = zs, k


def hexc(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


# ════════════════ noise ════════════════
def _h(i):
    return (np.sin(i[..., 0] * 127.1 + i[..., 1] * 311.7 + i[..., 2] * 74.7) * 43758.5453) % 1.0


def vnoise(p):
    i = np.floor(p); f = p - i; u = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                out = out + w * _h(i + np.array([dx, dy, dz]))
    return out


def fbm(p, octaves=4):
    s, a, f, norm = 0, 0.5, 1.0, 0
    for _ in range(octaves):
        s = s + a * vnoise(p * f); norm += a; a *= 0.5; f *= 2.03
    return s / norm


SPRINKLES = [hexc(h) for h in ("E8343A", "3DBB46", "F6D23A", "3C8DE0", "F07DB8", "FFFFFF")]


def dots(pos, cell, prob, size=0.16):
    g = np.floor(pos / cell); h = _h(g); h2 = _h(g + 17.0)
    ctr = (g + 0.25 + 0.5 * np.stack([h, h2, _h(g + 3.0)], -1)) * cell
    d = np.linalg.norm(pos - ctr, axis=-1)
    return (d < cell * size) & (h < prob), (h2 * len(SPRINKLES)).astype(int) % len(SPRINKLES)


# ════════════════ base parts ════════════════
def label_parts(bm):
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


def catmull(pts, steps=6):
    pts = [Vector(p) for p in pts]; out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(steps):
            t = s / steps; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.mat = self.bm.faces.layers.int.new("mat")
        self.part = self.bm.faces.layers.int.new("part")
        self.ouv = self.bm.loops.layers.uv.new("orig")
        self.rxy = self.bm.loops.layers.uv.new("rest_xy"); self.rz = self.bm.loops.layers.uv.new("rest_z")

    def add_mesh(self, mesh, part_of, skip=None, ear_scale=1.0):
        src = bmesh.new(); src.from_mesh(mesh); src.faces.ensure_lookup_table(); src.verts.ensure_lookup_table()
        suv = src.loops.layers.uv["orig_uv"]; sxy = src.loops.layers.uv["rest_xy"]; sz = src.loops.layers.uv["rest_z"]
        # ears bigger: scale each ear about its base point (owner's turnaround has big ears)
        moved = {}
        if ear_scale != 1.0 or EAR_TILT:
            ear_faces = [f for f in src.faces if part_of[f.index] == 4]
            comps = []
            seen = set()
            for f in ear_faces:
                if f.index in seen: continue
                st = [f]; seen.add(f.index); grp = []
                while st:
                    c = st.pop(); grp.append(c)
                    for e in c.edges:
                        for n in e.link_faces:
                            if n.index not in seen and part_of[n.index] == 4: seen.add(n.index); st.append(n)
                comps.append(grp)
            for grp in comps:
                vs = {v.index: v for f in grp for v in f.verts}
                pts = np.array([list(v.co) for v in vs.values()])
                base = Vector((pts[:, 0].mean(), pts[:, 1].mean(), pts[:, 2].min()))
                sgn = 1.0 if base.y > CY else -1.0
                R = Matrix.Rotation(-sgn * EAR_TILT, 3, "X")
                for i, v in vs.items(): moved[i] = base + R @ ((v.co - base) * ear_scale)
        vmap = {v.index: self.bm.verts.new(moved.get(v.index, v.co)) for v in src.verts}
        for f in src.faces:
            if skip and f.index in skip: continue
            try: nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError: continue
            nf[self.mat] = 0; nf[self.part] = part_of[f.index]
            for l, sl in zip(nf.loops, f.loops):
                l[self.ouv].uv = sl[suv].uv; l[self.rxy].uv = sl[sxy].uv; l[self.rz].uv = sl[sz].uv
        src.free()

    def tube(self, pts, radii, mat, segs=12, closed=False, cap=True, flat=1.0, up=None, wobble=0.0):
        pts = [Vector(p) for p in pts]; n = len(pts)
        rads = radii if hasattr(radii, "__len__") else [radii] * n
        rings = []
        for i, p in enumerate(pts):
            t = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])).normalized()
            ref = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
            a = t.cross(ref).normalized(); b = t.cross(a).normalized()
            ring = []
            for k in range(segs):
                ang = 2 * math.pi * k / segs
                r = rads[i] * (1 + wobble * math.sin(ang * 3 + i * 1.7) * math.cos(ang * 2 - i))
                ring.append(self.bm.verts.new(p + a * math.cos(ang) * r + b * math.sin(ang) * r * flat))
            rings.append(ring)
        fs = []
        for i in range(n if closed else n - 1):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for k in range(segs):
                fs.append(self.bm.faces.new([r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]]))
        if cap and not closed:
            for ring, rr, rev in ((rings[0], rads[0], True), (rings[-1], rads[-1], False)):
                if rr > 1e-4:
                    try: fs.append(self.bm.faces.new(list(reversed(ring)) if rev else ring))
                    except ValueError: pass
        for f in fs: f[self.mat] = mat
        return fs

    def sphere(self, c, r, mat, scale=(1, 1, 1), segs=14, rings=9, wobble=0.0):
        c = Vector(c)
        def pt(phi, th):
            rr = r * (1 + wobble * math.sin(th * 4 + phi * 3))
            return c + Vector((rr * math.sin(phi) * math.cos(th) * scale[0], rr * math.sin(phi) * math.sin(th) * scale[1], rr * math.cos(phi) * scale[2]))
        top = self.bm.verts.new(pt(0, 0)); bot = self.bm.verts.new(pt(math.pi, 0))
        rows = [[self.bm.verts.new(pt(math.pi * i / rings, 2 * math.pi * k / segs)) for k in range(segs)] for i in range(1, rings)]
        fs = []
        for k in range(segs):
            fs.append(self.bm.faces.new([top, rows[0][k], rows[0][(k + 1) % segs]]))
            fs.append(self.bm.faces.new([bot, rows[-1][(k + 1) % segs], rows[-1][k]]))
        for i in range(len(rows) - 1):
            for k in range(segs):
                fs.append(self.bm.faces.new([rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % segs], rows[i][(k + 1) % segs]]))
        for f in fs: f[self.mat] = mat
        return fs

    def lathe(self, base, axis, profile, mat, segs=20):
        axis = Vector(axis).normalized(); ref = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
        a = axis.cross(ref).normalized(); b = axis.cross(a)
        rings = [[self.bm.verts.new(Vector(base) + axis * h + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)] for r, h in profile]
        fs = []
        for i in range(len(rings) - 1):
            for k in range(segs):
                fs.append(self.bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]]))
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            try: fs.append(self.bm.faces.new(list(reversed(ring)) if rev else ring))
            except ValueError: pass
        for f in fs: f[self.mat] = mat
        return fs

    def tri(self, a, b, c, mat, thick=0.05, normal=None):
        """thin double-sided triangle plate"""
        n = Vector(normal) if normal else (Vector(b) - Vector(a)).cross(Vector(c) - Vector(a)).normalized()
        v = [self.bm.verts.new(Vector(p) + n * thick * 0.5) for p in (a, b, c)] + [self.bm.verts.new(Vector(p) - n * thick * 0.5) for p in (a, b, c)]
        fs = [self.bm.faces.new([v[0], v[1], v[2]]), self.bm.faces.new([v[5], v[4], v[3]]),
              self.bm.faces.new([v[0], v[3], v[4], v[1]]), self.bm.faces.new([v[1], v[4], v[5], v[2]]), self.bm.faces.new([v[2], v[5], v[3], v[0]])]
        for f in fs: f[self.mat] = mat


def body_section(bvh, center, plane_n, offset, n=40):
    plane_n = Vector(plane_n).normalized()
    ref = Vector((1, 0, 0)) if abs(plane_n.x) < 0.9 else Vector((0, 1, 0))
    a = plane_n.cross(ref).normalized(); b = plane_n.cross(a)
    pts = []
    for k in range(n):
        ang = 2 * math.pi * k / n
        d = a * math.cos(ang) + b * math.sin(ang)
        hit = bvh.ray_cast(Vector(center) + d * 6, -d, 8)
        if hit[0] is not None: pts.append(hit[0] + d * offset)
    return pts


def front_point(bvh, y, z, offset=0.0):
    hit = bvh.ray_cast(Vector((10, y, z)), Vector((1, 0, 0)), 20)
    return (hit[0] + Vector((-offset, 0, 0))) if hit[0] is not None else None


# ════════════════ accessories per skin (material id → paint style) ════════════════
# mats: 1.. ; style names used by the painter
def hat_curve(base, height, flop, steps=7):
    """crown-of-head cone that rises, then flops toward the rat's left (-Y) and a little back (+X)"""
    up = Vector((0, 0, 1))
    # v4: rises ~half, then folds over to the side and hangs (turnaround: pompom/bell beside the brim, not on top)
    ctrl = [base, base + up * height * 0.45 + Vector((0.03, 0, 0)), base + up * height * 0.78 + SIDE * flop * 0.25 + Vector((0.08, 0, 0)),
            base + up * height * 0.78 + SIDE * flop * 0.72 + Vector((0.12, 0, 0)), base + up * height * 0.5 + SIDE * flop * 1.05 + Vector((0.14, 0, 0))]
    if os.environ.get("HAT_TIP"):   # v6 front ref: the cone stands up and only the tip leans over, pompom at the top right
        ctrl = [base, base + up * height * 0.5 + Vector((0.03, 0, 0)), base + up * height * 0.88 + SIDE * flop * 0.2 + Vector((0.06, 0, 0)),
                base + up * height * 1.0 + SIDE * flop * 0.55 + Vector((0.1, 0, 0)), base + up * height * 0.9 + SIDE * flop * 0.8 + Vector((0.12, 0, 0))]
    return catmull(ctrl, steps)


def skin_santa(B, bvh):
    RED, FUR = 1, 2
    if os.environ.get("BEARD"):   # v5 front ref: no shoulder ring, a white beard from under the nose down the chest
        # v5b: a shell projected onto the chest (rays from the front), thick in the middle, thin at the edges,
        # so it hugs the body in the 3/4 views instead of floating like a plate
        NV, NU = 9, 11
        grid = []
        for iv in range(NV):
            v = iv / (NV - 1); z = NOSE_C.z - 0.4 - 1.55 * v; w = 1.05 * (1 - v) ** 0.9 + 0.1
            row = []
            for iu in range(NU):
                u = -1 + 2 * iu / (NU - 1)
                hit = bvh.ray_cast(Vector((10, CY + u * w, z)), Vector((1, 0, 0)), 20)
                if hit[0] is None: row.append(None); continue
                th = (0.22 * (1 - u * u) + 0.03) * (1 - 0.5 * v)
                row.append((hit[0] + hit[1] * th, hit[0] - hit[1] * 0.02))
            grid.append(row)
        bmv = B.bm.verts
        F = [[(bmv.new(c[0]), bmv.new(c[1])) if c else None for c in row] for row in grid]
        fs = []
        for iv in range(NV - 1):
            for iu in range(NU - 1):
                q = [F[iv][iu], F[iv][iu + 1], F[iv + 1][iu + 1], F[iv + 1][iu]]
                if None in q: continue
                fs.append(B.bm.faces.new([q[0][0], q[3][0], q[2][0], q[1][0]]))
                fs.append(B.bm.faces.new([q[0][1], q[1][1], q[2][1], q[3][1]]))
        def strip(a, b):
            if a and b: fs.append(B.bm.faces.new([a[0], b[0], b[1], a[1]]))
        for iv in range(NV - 1):
            strip(F[iv + 1][0], F[iv][0]); strip(F[iv][-1], F[iv + 1][-1])
        for iu in range(NU - 1):
            strip(F[0][iu], F[0][iu + 1]); strip(F[-1][iu + 1], F[-1][iu])
        for fc in fs: fc[B.mat] = FUR
    else:
        B.tube(body_section(bvh, NECK_C, NECK_N, 0.1, 36), 0.21, FUR, segs=10, closed=True, wobble=0.12)            # collar
    hem = body_section(bvh, (16.6, CY, 5.0), (0, 0, 1), 0.05, 44)
    B.tube(hem, 0.16, FUR, segs=10, closed=True, wobble=0.12)                                                      # hem
    for c in ARMS:                                                                                                    # cuffs
        c = c + Vector((0, 0, 0.0))
        B.tube([c + Vector((0, 0, -0.1)), c + Vector((0, 0, 0.12))], 0.25, FUR, segs=12, wobble=0.1)
    # hat: small red cone on the crown, flopping to the rat's left, thick fluffy brim, big pompom (sizes × head)
    HK = float(os.environ.get("HAT_K", 1.0))     # v6: hat radius factor (front ref: brim 45 px vs our 57 px)
    base = HEAD_TOP + Vector((0.05, 0, 0.04 * HS))
    curve = hat_curve(base, 0.85 * HS * float(os.environ.get("HAT_H", 1.0)), 0.7 * HS)
    n = len(curve)
    B.tube(curve, [(0.44 * (1 - i / (n - 1)) ** 0.9 + 0.05) * HS * HK for i in range(n)], RED, segs=18)
    ring = [base + Vector((0.47 * HS * HK * math.cos(a), 0.47 * HS * HK * math.sin(a), 0.02 + 0.04 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
    B.tube(ring, 0.15 * HS * HK, FUR, segs=10, closed=True, wobble=0.14)
    tip = 0.4 if os.environ.get("HAT_TIP") else 1.0
    B.sphere(curve[-1] + Vector((0.0, -0.06, -0.12)) * HS * tip, 0.2 * HS * HK, FUR, wobble=0.1)
    return {RED: ("cloth", hexc("C21F1D")), FUR: ("fur", hexc("F7F7F4"))}


def skin_elf(B, bvh):
    GREEN, RED, GOLD, LIGHT = 1, 2, 3, 4
    # zig-zag collar: lighter green points over the shoulders
    ring = body_section(bvh, NECK_C + Vector((0, 0, -0.05)), NECK_N, 0.1, 16)
    B.tube(ring, 0.09, GREEN, segs=6, closed=True)
    ctr = Vector((16.3, CY, 7.2))
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]; mid = (p + q) / 2
        out = (mid - Vector((ctr.x, ctr.y, mid.z))).normalized()
        B.tri(p + out * 0.04, q + out * 0.04, mid + Vector((0, 0, -0.6)) + out * 0.3, LIGHT, thick=0.06)
    for c in ARMS:                                                                         # red zig-zag cuffs
        c = c + Vector((0, 0, -0.05))
        B.tube([c + Vector((0, 0, -0.06)), c + Vector((0, 0, 0.1))], 0.22, RED, segs=10)
        for k in range(5):
            a = 2 * math.pi * k / 5; d = Vector((math.cos(a), math.sin(a), 0))
            B.tri(c + d * 0.22 + Vector((0, 0, 0.1)), c + Vector((math.cos(a + 0.6), math.sin(a + 0.6), 0)) * 0.22 + Vector((0, 0, 0.1)),
                  c + Vector((math.cos(a + 0.3), math.sin(a + 0.3), 0)) * 0.25 + Vector((0, 0, 0.32)), RED, thick=0.04)
    # hat: green cone flopping to the rat's left with a gold bell, red crown band with points (sizes × head)
    base = HEAD_TOP + Vector((0.05, 0, 0.03 * HS))
    curve = hat_curve(base, 0.95 * HS, 0.75 * HS)
    n = len(curve)
    B.tube(curve, [(0.42 * (1 - i / (n - 1)) ** 0.85 + 0.035) * HS for i in range(n)], GREEN, segs=18)
    crown = [base + Vector((0.45 * HS * math.cos(a), 0.45 * HS * math.sin(a), 0.06)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    B.tube(crown, 0.08 * HS, RED, segs=8, closed=True)
    for i in range(0, 18, 2):
        p, q = crown[i], crown[(i + 1) % 18]; out = (p - base); out.z = 0; out.normalize()
        B.tri(p + out * 0.07 * HS, q + out * 0.07 * HS, (p + q) / 2 + Vector((0, 0, 0.3 * HS)) + out * 0.05, RED, thick=0.05)
    B.sphere(curve[-1] + Vector((0.0, -0.05, -0.13)) * HS, 0.14 * HS, GOLD)
    return {GREEN: ("cloth", hexc("2E8E2C")), RED: ("cloth", hexc("D0281F")), GOLD: ("metal", hexc("E9B52C")), LIGHT: ("cloth", hexc("4CAF3C"))}


def skin_snowman(B, bvh):
    BLACK, RED, ORANGE, COAL = 1, 2, 3, 4
    # short carrot on the snout tip (where the red nose was), pointing forward
    base = NOSE_C + Vector((0.12, 0.02, 0.0)) * HS
    L = 0.72 * HS
    B.tube(catmull([base, base + Vector((-0.42 * L, -0.01, -0.01)), base + Vector((-L, -0.03, 0.02))], 4), [r * HS for r in (0.17, 0.16, 0.13, 0.11, 0.09, 0.07, 0.05, 0.03, 0.012)], ORANGE, segs=10)
    # small top hat on the crown
    hb = HEAD_TOP + Vector((0.04, 0, 0.0))
    B.lathe(hb, (0.08, 0, 1), [(r * HS, h * HS) for r, h in ((0.46, 0.0), (0.47, 0.05), (0.3, 0.06), (0.29, 0.52), (0.31, 0.55), (0.0, 0.56))], BLACK, segs=24)
    B.lathe(hb + Vector((0.008, 0, 0.08 * HS)), (0.08, 0, 1), [(r * HS, h * HS) for r, h in ((0.302, 0.0), (0.302, 0.12), (0.0, 0.12))], RED, segs=24)
    # tight scarf round the neck + knot and two ends on the front-left (viewer's right in the front view)
    B.tube(body_section(bvh, NECK_C + Vector((0, 0, -0.05)), NECK_N, 0.1, 36), 0.17, RED, segs=10, closed=True, wobble=0.05, flat=1.5)
    k = front_point(bvh, FRONT_Y - 0.42, NECK_Z - 0.05, 0.16)
    if k:
        B.sphere(k, 0.16, RED, scale=(0.8, 1, 0.9))
        B.tube(catmull([k, k + Vector((-0.08, -0.08, -0.45)), k + Vector((-0.12, -0.1, -0.95))], 4), 0.19, RED, segs=8, flat=0.3, up=(1, 0, 0))
        B.tube(catmull([k, k + Vector((-0.06, 0.1, -0.4)), k + Vector((-0.1, 0.16, -0.8))], 4), 0.17, RED, segs=8, flat=0.3, up=(1, 0, 0))
    # coal eyes + buttons
    hc = deform(HEAD_C0)
    for c in EYES:                       # coal ovals lying on the head surface (v3 stuck out sideways like goggles)
        n = (c - hc).normalized()
        fs = B.sphere(c + n * 0.03, 0.2, COAL, scale=(0.45, 0.85, 1.1), wobble=0.06)
        R = Vector((1, 0, 0)).rotation_difference(n).to_matrix(); cc = c + n * 0.03
        for v in {v for f in fs for v in f.verts}: v.co = cc + R @ (v.co - cc)
    for z in (6.4, 5.85, 5.3):
        p = front_point(bvh, FRONT_Y, z, -0.02)
        if p: B.sphere(p, 0.13, COAL, scale=(0.7, 1, 1), wobble=0.1)
    return {BLACK: ("felt", hexc("171717")), RED: ("cloth", hexc("C62828")), ORANGE: ("carrot", hexc("F07F1E")), COAL: ("coal", hexc("1C1C1E"))}


def skin_gingerbread(B, bvh):
    RED, DARKRED = 1, 2
    p = front_point(bvh, FRONT_Y + 0.1, NOSE_C.z - 0.75, -0.05)   # bow just under the nose ball (ref)
    if p:
        B.sphere(p + Vector((-0.02, -0.26, 0.02)), 0.24, RED, scale=(0.45, 1, 0.7))
        B.sphere(p + Vector((-0.02, 0.26, 0.02)), 0.24, RED, scale=(0.45, 1, 0.7))
        B.sphere(p + Vector((-0.08, 0, 0)), 0.1, DARKRED)
        B.tube([p + Vector((-0.04, -0.05, -0.05)), p + Vector((-0.05, -0.2, -0.33))], 0.06, RED, segs=6, flat=0.4, up=(1, 0, 0))
        B.tube([p + Vector((-0.04, 0.05, -0.05)), p + Vector((-0.05, 0.2, -0.33))], 0.06, RED, segs=6, flat=0.4, up=(1, 0, 0))
    return {RED: ("cloth", hexc("D62F3A")), DARKRED: ("cloth", hexc("A01E28"))}


TAIL_MAT = 30
TAIL_STYLE = {"Santa": ("tail", hexc("D9939A")), "Elf": ("elfstripe", hexc("C8423C")),
              "Snowman": ("snow", hexc("FAFCFF")), "Gingerbread": ("tail", hexc("A8452F"))}


def add_tail(B, bvh):
    """turnaround tail: from the bottom of the back straight up the spine to the top of the head, standing off a little"""
    top = HEAD_TOP.z - 0.1
    zs = np.linspace(4.0, top, 10)
    xb = []
    for z in zs:
        hit = bvh.ray_cast(Vector((40, CY, min(z, 7.0))), Vector((-1, 0, 0)), 60)
        xb.append(hit[0].x if hit[0] is not None else 18.0)
    pts = []
    for i, z in enumerate(zs):
        t = i / (len(zs) - 1)
        x = xb[i] + (-0.12 + 0.55 * t ** 1.3) - (0.25 * max(z - 7.0, 0))
        pts.append(Vector((x, CY, z)))
    curve = catmull(pts, 3)
    n = len(curve)
    B.tube(curve, [0.16 * (1 - i / (n - 1)) + 0.045 for i in range(n)], TAIL_MAT, segs=10)


# ════════════════ painting ════════════════
def light(nrm, ao):
    """soft top light + baked AO, like the concept's painted shading"""
    top = 0.72 + 0.34 * np.clip(nrm[..., 2] * 0.5 + 0.5, 0, 1) + 0.06 * np.clip(-nrm[..., 0], 0, 1)
    return (top * (0.45 + 0.55 * ao))[..., None]


def style_color(style, base, pos, nrm, ao):
    L = light(nrm, ao)
    if style == "fur":
        strands = fbm(pos * np.array([22, 22, 9]), 3)
        tint = base * (0.84 + 0.2 * strands)[..., None]
        shadow = hexc("C9D2DE")
        k = np.clip((1 - ao) * 1.4, 0, 1)[..., None]
        return np.clip(tint * (1 - k) + shadow * k, 0, 1) * np.clip(L, 0.7, 1.1)
    if style == "cloth":
        folds = fbm(pos * np.array([3, 3, 1.2]), 3)
        weave = fbm(pos * 40, 2)
        return np.clip(base * (0.8 + 0.3 * folds + 0.06 * weave)[..., None] * L, 0, 1)
    if style == "metal":
        return np.clip(base * (0.75 + 0.5 * np.clip(nrm[..., 2], 0, 1))[..., None] * L, 0, 1)
    if style == "carrot":
        ridges = 0.85 + 0.15 * np.sin(pos[..., 0] * 40)
        return np.clip(base * ridges[..., None] * L, 0, 1)
    if style == "coal":
        g = fbm(pos * 25, 2)
        return np.clip(base * (0.7 + 0.8 * g)[..., None] * np.clip(L, 0.8, 1.2), 0, 1)
    if style == "snow":
        grain = fbm(pos * 6, 4); fine = fbm(pos * 28, 2)
        white, blue, deep = hexc("FAFCFF"), hexc("B9CDE8"), hexc("8AA5CB")
        k = np.clip((1 - ao) * 1.5 + (1 - grain) * 0.45 + np.clip(-nrm[..., 2], 0, 1) * 0.35, 0, 1)[..., None]
        col = white * (1 - k) + blue * k
        col = col * (0.92 + 0.12 * fine)[..., None]
        sparkle = (fbm(pos * 60, 1) > 0.8)[..., None]
        col = np.where(sparkle, np.minimum(col * 1.08 + 0.05, 1), col)
        col = np.where((ao < 0.5)[..., None], col * 0.7 + deep * 0.3, col)
        return np.clip(col * np.clip(L, 0.75, 1.1), 0, 1)
    if style == "tail":
        rings = 0.9 + 0.1 * np.sin(pos[..., 2] * 38)
        return np.clip(base * rings[..., None] * L, 0, 1)
    if style == "elfstripe":
        band = (np.floor(pos[..., 2] * 3.0) % 2 == 0)[..., None]
        return np.clip(np.where(band, hexc("C8423C"), hexc("3D8F35")) * L, 0, 1)
    if style == "felt":
        return np.clip(base * (0.9 + 0.2 * fbm(pos * 30, 2))[..., None] * L + 0.05 * np.clip(nrm[..., 2], 0, 1)[..., None], 0, 1)
    return base * L


def paint_rat(skin, part, pos, nrm, ao, base):
    """rat surface: keep the base fur strokes, repaint per skin, then light"""
    lum = base @ np.array([0.3, 0.59, 0.11])
    strokes = np.clip(lum / 0.5, 0.7, 1.25)[..., None] ** 0.6
    out = base.copy()
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    body = part == "body"; arm = part == "arm"; tail = part == "tail"; ear = part == "ear"; eye = part == "eye"; nose = part == "nose"
    pinkish = base[..., 0] > base[..., 1] + 0.12
    ang = np.arctan2(y - 107.3, x - 16.6)
    front = nrm[..., 0] < -0.25
    if skin in ("Santa", "Elf"):
        out[ear] = hexc("D99098") * strokes[ear]            # big pink ears like the turnaround
        out[ear & ~pinkish] = hexc("8E8E92") * strokes[ear & ~pinkish]
    if skin == "Santa":
        collar = z < NECK_Z0 + (x - 14.9) * 0.35
        coat = body & (z > 5.0) & collar | (arm & ~pinkish)
        cloth = style_color("cloth", np.broadcast_to(hexc("C21F1D"), pos.shape).copy(), pos, nrm, ao)
        out[coat] = cloth[coat] / np.maximum(light(nrm, ao)[coat], 1e-3)          # lit below with the rest
        # wide fur bib on the chest: a V that widens toward the hem
        w = 0.3 + 0.42 * np.clip((NECK_Z0 - z) / (NECK_Z0 - 5.0), 0, 1)
        bib = body & front & (np.abs(y - FRONT_Y0) < w) & (z > 5.0) & (z < NECK_Z0 + 0.05) & (x < 15.6)
        fur = style_color("fur", np.broadcast_to(hexc("F7F7F4"), pos.shape).copy(), pos, nrm, ao)
        out[bib] = fur[bib] / np.maximum(light(nrm, ao)[bib], 1e-3)
    elif skin == "Elf":
        hem = 5.05 + 0.2 * np.abs(((ang * 8 / math.pi) % 2) - 1)       # zig-zag bottom edge
        tunic = body & (z > hem) & (z < NECK_Z0 + (x - 14.9) * 0.35) | (arm & ~pinkish)
        cloth = style_color("cloth", np.broadcast_to(hexc("2E8E2C"), pos.shape).copy(), pos, nrm, ao)
        out[tunic] = cloth[tunic] / np.maximum(light(nrm, ao)[tunic], 1e-3)
        out[nose] = hexc("B23B3B") * strokes[nose]
        st = tail & ((np.floor(z * 3.2) % 2) == 0)
        out[st] = np.where((np.floor(z * 1.6) % 2 == 0)[st][:, None], hexc("C8423C"), hexc("3D8F35"))
    elif skin == "Snowman":
        snow = body | arm | ear | tail
        col = style_color("snow", base, pos, nrm, ao)
        out[snow] = col[snow] / np.maximum(light(nrm, ao)[snow], 1e-3)
        out[eye] = hexc("161616")
    elif skin == "Gingerbread":
        cookie = fbm(pos * 4, 4); pores = fbm(pos * 30, 2)
        brown = hexc("A65F2C") * (0.82 + 0.3 * cookie)[..., None] * (0.92 + 0.12 * pores)[..., None]
        crisp = hexc("7B4019")
        k = np.clip((1 - ao) * 1.2, 0, 0.8)[..., None]
        gb = body | arm | ear
        out[gb] = (brown * (1 - k) + crisp * k)[gb]
        out[tail] = hexc("A86C4A") * strokes[tail]
        out[arm & pinkish] = (crisp * 1.1)[None].repeat((arm & pinkish).sum(), 0)
        white = hexc("FFF9F0")
        face = body & (x < 14.9) & (np.abs(z - (7.78 + 0.07 * np.sin(y * 18))) < 0.04)
        brows = body & (x < 14.85) & (np.abs(z - 8.55) < 0.035) & (np.abs(y - CY) < 0.55)
        back = body & (x > 15.9) & (np.abs(z - (6.35 + 0.12 * np.sin(ang * 9))) < 0.04)
        spine = body & (x > 17.3) & (np.abs(y - (CY + 0.08 * np.sin(z * 9))) < 0.035) & (z > 4.5) & (z < 7.8)
        scal = body & (x > 15.4) & (np.abs(z - (4.65 + 0.2 * np.abs(np.sin(ang * 4)))) < 0.04)
        armst = arm & ~pinkish & ((np.abs(z - (arm_z(5.78) + 0.06 * np.sin(y * 30))) < 0.05) | (np.abs(z - (arm_z(6.05) + 0.06 * np.sin(y * 30))) < 0.05))
        earrim = ear & (z > 9.12)
        icing = face | brows | back | spine | scal | armst | earrim
        out[icing] = white
        btn = body & front & (np.abs(y - FRONT_Y0) < 0.09) & ((np.abs(z - 5.75) < 0.09) | (np.abs(z - 5.35) < 0.09))
        out[btn] = hexc("3DBB46")
        m, ci = dots(pos, 0.3, 0.75)
        sp = m & (body | ear) & ~icing & ~btn & ~((x < 15.2) & (z < 7.0))
        out[sp] = np.array(SPRINKLES)[ci[sp]]
        nd, _ = dots(pos, 0.1, 0.65, 0.2)
        out[nose & nd] = hexc("7E1616")
        return np.clip(out * light(nrm, ao), 0, 1)
    return np.clip(out * light(nrm, ao), 0, 1)


# ════════════════ build ════════════════
PART_IDS = {"body": 1, "arm": 2, "tail": 3, "ear": 4, "eye": 5, "nose": 6}
PN = {v: k for k, v in PART_IDS.items()}


def build(skin):
    obj, px = load_base(W)
    me0 = obj.data
    me0.uv_layers[0].name = "orig_uv"
    # straighten the head/arms and mirror the rat's left half (old zig-zag tail goes; a new one is built)
    bmS = bmesh.new(); bmS.from_mesh(me0); bmS.faces.ensure_lookup_table(); labS = label_parts(bmS)
    vpart = {}
    for f in bmS.faces:
        for v in f.verts: vpart[v.index] = labS[f.index]
    for v in bmS.verts: v.co = straighten_pt(v.co, vpart.get(v.index, "body"))
    # turnaround arms are chunky and reach near the bottom; turnaround nose ball is bigger
    for side in (True, False):
        av = [v for v in bmS.verts if vpart.get(v.index) == "arm" and (v.co.y > CY) == side]
        if not av: continue
        top = max(av, key=lambda v: v.co.z).co.copy()
        for v in av:
            d = v.co - top; v.co = top + Vector((d.x * ARM_S[0], d.y * ARM_S[1], d.z * ARM_S[2]))
    nv = [v for v in bmS.verts if vpart.get(v.index) == "nose"]
    if nv:
        piv = Vector((max(v.co.x for v in nv), CY, sum(v.co.z for v in nv) / len(nv)))
        for v in nv: v.co = piv + (v.co - piv) * NOSE_S
    bmesh.ops.translate(bmS, verts=bmS.verts, vec=(0, -CY, 0))
    bmesh.ops.symmetrize(bmS, input=bmS.verts[:] + bmS.edges[:] + bmS.faces[:], direction="-Y", dist=1e-3)
    bmesh.ops.translate(bmS, verts=bmS.verts, vec=(0, CY, 0))
    bmS.to_mesh(me0); bmS.free(); me0.update()
    global EYES0
    bmL = bmesh.new(); bmL.from_mesh(me0); bmL.faces.ensure_lookup_table(); lab1 = label_parts(bmL)
    eyes = {}
    for f in bmL.faces:
        if lab1[f.index] == "eye":
            for v in f.verts: eyes.setdefault(v.co.y > CY, {})[v.index] = v.co.copy()
    EYES0 = tuple(sum(d.values(), Vector()) / len(d) for k, d in sorted(eyes.items()))
    global ARMS0          # wrist points (cuffs): 30 % up each arm
    arms = {}
    for f in bmL.faces:
        if lab1[f.index] == "arm":
            for v in f.verts: arms.setdefault(v.co.y > CY, {})[v.index] = v.co.copy()
    wr = []
    for k, d in sorted(arms.items()):
        P = np.array([list(p) for p in d.values()]); z0, z1 = P[:, 2].min(), P[:, 2].max(); zr = z0 + 0.3 * (z1 - z0)
        sel = P[np.abs(P[:, 2] - zr) < 0.15 * (z1 - z0)]
        wr.append(Vector(sel.mean(0).tolist()))
    ARMS0 = tuple(wr)
    print("ARMS", [tuple(round(c, 2) for c in a) for a in ARMS0])
    print("STRAIGHT parts", {n: list(lab1.values()).count(n) for n in set(lab1.values())}, "eyes", [tuple(round(c, 2) for c in e) for e in EYES0])
    bmL.free()
    # rest position as two UV layers: subsurf interpolates them, the painter masks by base-mesh coordinates
    rxy = me0.uv_layers.new(name="rest_xy"); rz = me0.uv_layers.new(name="rest_z")
    for l in me0.loops:
        co = me0.vertices[l.vertex_index].co; rxy.data[l.index].uv = (co.x, co.y); rz.data[l.index].uv = (co.z, 0)
    bmL = bmesh.new(); bmL.from_mesh(me0); bmL.faces.ensure_lookup_table(); lab0 = label_parts(bmL); bmL.free()
    FIT["z"] = None
    for v in me0.vertices: v.co = head_warp(v.co)           # bigger head (turnaround proportions)
    fit_profile(obj, lab0)                                    # body width per height = ref silhouette
    for v in me0.vertices: v.co = body_fit(v.co)
    me0.update(); setup_landmarks()
    # smooth cartoon look like the turnaround: one Catmull-Clark level, applied (UVs follow)
    sub = obj.modifiers.new("Sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg)
    sm = bpy.data.meshes.new_from_object(ev); obj.modifiers.clear(); obj.data = sm
    bm0 = bmesh.new(); bm0.from_mesh(obj.data); bm0.faces.ensure_lookup_table()
    # label by rest (base-mesh) coordinates: the thresholds in label_parts are base-mesh heights
    lxy = bm0.loops.layers.uv["rest_xy"]; lz = bm0.loops.layers.uv["rest_z"]
    cur = {v.index: v.co.copy() for v in bm0.verts}
    for f in bm0.faces:
        for l in f.loops: l.vert.co = Vector((l[lxy].uv.x, l[lxy].uv.y, l[lz].uv.x))
    labels = label_parts(bm0)
    for v in bm0.verts: v.co = cur[v.index]
    bvh = BVHTree.FromBMesh(bm0)
    skip = {i for i, n in labels.items() if n == "nose"} if skin == "Snowman" else None
    bm0.free()
    B = Builder()
    B.add_mesh(obj.data, {i: PART_IDS[n] for i, n in labels.items()}, skip, ear_scale=EAR_SCALE)
    colors = {"Santa": skin_santa, "Elf": skin_elf, "Snowman": skin_snowman, "Gingerbread": skin_gingerbread}[skin](B, bvh)
    add_tail(B, bvh)
    colors[TAIL_MAT] = TAIL_STYLE[skin]
    bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces)
    bmesh.ops.triangulate(B.bm, faces=B.bm.faces)
    me = bpy.data.meshes.new("RatSkin_" + skin); B.bm.to_mesh(me)
    ob = bpy.data.objects.new("RatSkin_" + skin, me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(obj)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(55))   # smooth normals in Roblox too
    me.uv_layers.new(name="bake"); me.uv_layers.active = me.uv_layers["bake"]; me.uv_layers["bake"].active_render = True
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    ao = bake_ao(ob)
    img = raster(me, px, skin, colors, ao)
    path = os.path.join(OUT, "textures", f"RatSkin_{skin}.png")
    out = bpy.data.images.new("RatSkin_" + skin, TEX, TEX); out.pixels = img.ravel().tolist(); out.filepath_raw = path; out.file_format = "PNG"; out.save()
    for m in list(me.materials): me.materials.pop()
    mat = bpy.data.materials.new("RatSkin_" + skin); mat.use_nodes = True
    tn = mat.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(path)
    bsdf = mat.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.8
    mat.node_tree.links.new(tn.outputs[0], bsdf.inputs[0])
    me.materials.append(mat)
    for nm in ("orig", "rest_xy", "rest_z"): me.uv_layers.remove(me.uv_layers[nm])
    return ob


def bake_ao(ob):
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"; scn.cycles.samples = 96; scn.cycles.device = "CPU"
    if scn.world is None: scn.world = bpy.data.worlds.new("W")
    scn.world.light_settings.distance = 0.9
    img = bpy.data.images.new("AO", TEX, TEX, float_buffer=True)
    mat = bpy.data.materials.new("AObake"); mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage"); node.image = img
    mat.node_tree.nodes.active = node
    ob.data.materials.clear(); ob.data.materials.append(mat)
    bpy.ops.object.bake(type="AO", margin=8, use_clear=True)
    ao = np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)[..., 0]
    return np.clip(ao, 0, 1)


def raster(me, px, skin, colors, ao_map):
    img = np.zeros((TEX, TEX, 4), dtype=np.float32); filled = np.zeros((TEX, TEX), bool)
    me.calc_loop_triangles()
    buv = me.uv_layers["bake"].data; ouv = me.uv_layers["orig"].data
    rxy = me.uv_layers["rest_xy"].data; rz = me.uv_layers["rest_z"].data
    matl = me.attributes["mat"].data; partl = me.attributes["part"].data
    VN = np.array([v.normal[:] for v in me.vertices])
    for tri in me.loop_triangles:
        A = np.array([buv[l].uv[:] for l in tri.loops]) * TEX
        P = np.array([me.vertices[v].co[:] for v in tri.vertices]); N = VN[list(tri.vertices)]
        O = np.array([ouv[l].uv[:] for l in tri.loops])
        x0, y0 = np.maximum(np.floor(A.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(A.max(0)).astype(int) + 1, TEX - 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        v0, v1 = A[1] - A[0], A[2] - A[0]; den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-9: continue
        dx, dy = gx - A[0][0], gy - A[0][1]
        b1 = (dx * v1[1] - v1[0] * dy) / den; b2 = (v0[0] * dy - dx * v0[1]) / den; b0 = 1 - b1 - b2
        e = -0.6 / max(abs(den) ** 0.5, 1)
        m = (b0 >= e) & (b1 >= e) & (b2 >= e)
        if not m.any(): continue
        bw = np.clip(np.stack([b0[m], b1[m], b2[m]], -1), 0, 1); bw /= bw.sum(-1, keepdims=True)
        pos = bw @ P; nrm = bw @ N; nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
        yy, xx = gy[m].astype(int), gx[m].astype(int)
        ao = ao_map[yy, xx]
        mat = matl[tri.polygon_index].value
        if mat == 0:
            ou = bw @ O
            base = sample(px, ou[:, 0], ou[:, 1])
            part = np.array([PN.get(partl[tri.polygon_index].value, "body")] * len(pos))
            R = np.array([(rxy[l].uv[0], rxy[l].uv[1], rz[l].uv[0]) for l in tri.loops])
            col = paint_rat(skin, part, bw @ R, nrm, ao, base)
        else:
            style, c = colors.get(mat, ("cloth", np.array([1, 0, 1], dtype=np.float32)))
            col = style_color(style, np.broadcast_to(c, pos.shape).copy(), pos, nrm, ao)
        img[yy, xx, :3] = col; filled[yy, xx] = True
    for _ in range(8):
        acc = np.zeros_like(img); cnt = np.zeros((TEX, TEX))
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(img, sx, 1), sy, 0); shf = np.roll(np.roll(filled, sx, 1), sy, 0)
            acc[shf] += sh[shf]; cnt[shf] += 1
        new = (~filled) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]; filled |= new
    img[..., 3] = 1
    return img


def review(ob, skin):
    scn = bpy.context.scene
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scn.render.resolution_x, scn.render.resolution_y = 400, 470
    world = bpy.data.worlds.new("W2"); world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    scn.world = world; scn.view_settings.view_transform = "Standard"
    scn.render.film_transparent = True; scn.render.image_settings.color_mode = "RGBA"   # alpha = silhouette for 06_compare
    for nm, rot, en in (("Key", (40, 0, -60), 2.6), ("Fill", (60, 0, 120), 0.9), ("Front", (80, 0, -90), 0.8)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN")); L.data.energy = en; L.rotation_euler = [math.radians(a) for a in rot]; scn.collection.objects.link(L)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
    V = np.array([ob.matrix_world @ v.co for v in ob.data.vertices]); lo, hi = V.min(0), V.max(0)
    c = Vector(((lo + hi) / 2).tolist()); cam.data.type = "ORTHO"; cam.data.ortho_scale = float(max(hi - lo)) * 1.05
    # turnaround order: FRONT (cam at -X), LEFT 3/4 (nose to the right, cam between -X and +Y), RIGHT 3/4, BACK (cam at +X)
    a = math.radians(AZ34); el = 0.15
    views = [("front", (-1, 0, el)), ("left", (-math.cos(a), math.sin(a), el)), ("right", (-math.cos(a), -math.sin(a), el)), ("back", (1, 0, el))]
    if os.environ.get("CAL"):
        views += [(f"left_az{d}", (-math.cos(math.radians(d)), math.sin(math.radians(d)), el)) for d in (35, 45, 55, 65, 75, 90)]
    for name, d in views:
        cam.location = c + Vector(d).normalized() * 30
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT, "review", f"v4_{skin.lower()}_{name}.png")
        bpy.ops.render.render(write_still=True)


def export(ob, skin):
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "exports", f"RatSkin_{skin}.obj"), export_selected_objects=True, export_materials=True, path_mode="RELATIVE", export_triangulated_mesh=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "exports", f"RatSkin_{skin}.fbx"), use_selection=True, path_mode="COPY", embed_textures=True, axis_forward="-Z", axis_up="Y")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "exports", f"RatSkin_{skin}.blend"))


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
for s in (["Gingerbread", "Santa", "Elf", "Snowman"] if argv[0] == "all" else argv):
    ob = build(s); review(ob, s); export(ob, s)
    print("BUILT", s, "tris", len(ob.data.polygons))
