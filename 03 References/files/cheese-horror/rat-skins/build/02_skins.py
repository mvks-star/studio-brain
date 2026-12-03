# Build the 4 Christmas rat skins from the Roblox base rat (Mouse.obj + Default1_diff.png).
# Usage: blender --background --python build/02_skins.py -- [Gingerbread|Santa|Elf|Snowman|all]
# Output per skin: exports/RatSkin_<Name>.obj/.mtl, textures/RatSkin_<Name>.png, review/<name>_*.png
import bpy, bmesh, os, sys, math, json, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(W, "build", "rat_common.py")).read())
TEX = 1024

# ── landmarks (studs, measured on the base mesh: build/01_parts.py, 01b_profile.py) ──
FLOOR_Z = 3.70
FRONT_Y = 106.65           # chest / arms centre line (head is turned slightly to -Y)
HEAD_TOP = Vector((14.72, 106.62, 8.56))
NECK_Z = 7.05              # collar height at the front
HEM_Z = 4.55               # coat hem
NECK_C = Vector((15.7, 106.95, 7.3))   # neck centre: chin x14.9 z7.0 → nape x16.6 z7.6
NECK_N = Vector((-0.35, 0, 1))         # neck plane normal (rises toward the back)
NOSE_C = Vector((13.63, 106.19, 7.42))


def hexc(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


# ════════════════ base parts ════════════════
def components(bm):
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
    return comp, cid


def label_parts(bm):
    comp, n = components(bm)
    info = {}
    for c in range(n):
        fs = [f for f in bm.faces if comp[f.index] == c]
        pts = np.array([list(v.co) for f in fs for v in f.verts])
        info[c] = (len(fs), pts.min(0), pts.max(0))
    names = {}
    body = max(info, key=lambda c: info[c][0]); names[body] = "body"
    for c, (cnt, mn, mx) in info.items():
        if c == body: continue
        if mx[2] - mn[2] > 3: names[c] = "tail"
        elif mn[2] > 8.15: names[c] = "ear"   # eyes start at z 8.07, ears at 8.22
        elif mn[2] > 7.9: names[c] = "eye"
        elif mn[0] < 13.6: names[c] = "nose"
        else: names[c] = "arm"
    return {f.index: names[comp[f.index]] for f in bm.faces}


# ════════════════ geometry helpers (bmesh, all in world studs) ════════════════
class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.mat = self.bm.faces.layers.int.new("mat")       # material id per face (0 = rat)
        self.part = self.bm.faces.layers.int.new("part")     # rat part id
        self.ouv = self.bm.loops.layers.uv.new("orig")       # base texture UV (rat faces)

    def add_mesh(self, mesh, mat_id=0, part_of=None, skip=None):
        """copy a Blender mesh in; part_of: face index → part id; skip: set of face indices to drop"""
        src = bmesh.new(); src.from_mesh(mesh); src.faces.ensure_lookup_table()
        suv = src.loops.layers.uv.active
        vmap = {}
        for v in src.verts: vmap[v.index] = self.bm.verts.new(v.co)
        for f in src.faces:
            if skip and f.index in skip: continue
            try: nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError: continue
            nf[self.mat] = mat_id
            nf[self.part] = part_of[f.index] if part_of else 0
            for l, sl in zip(nf.loops, f.loops):
                if suv: l[self.ouv].uv = sl[suv].uv
        src.free()

    def tube(self, pts, radii, mat, segs=10, closed=False, cap=True, flat=1.0, up=None):
        """tube along points; flat<1 squashes the section along the 'up' normal (ribbons)"""
        pts = [Vector(p) for p in pts]; n = len(pts)
        rings = []
        for i, p in enumerate(pts):
            if closed: t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
            else: t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            ref = Vector(up) if up else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
            a = t.cross(ref).normalized(); b = t.cross(a).normalized()
            r = radii[i] if hasattr(radii, "__len__") else radii
            ring = []
            for k in range(segs):
                ang = 2 * math.pi * k / segs
                ring.append(self.bm.verts.new(p + a * math.cos(ang) * r + b * math.sin(ang) * r * flat))
            rings.append(ring)
        faces = []
        for i in range(n if closed else n - 1):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for k in range(segs):
                faces.append(self.bm.faces.new([r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]]))
        if cap and not closed:
            for ring, rev in ((rings[0], True), (rings[-1], False)):
                if (radii[0] if ring is rings[0] else radii[-1]) if hasattr(radii, "__len__") else radii > 1e-4:
                    try: faces.append(self.bm.faces.new(list(reversed(ring)) if rev else ring))
                    except ValueError: pass
        for f in faces: f[self.mat] = mat
        return faces

    def sphere(self, c, r, mat, scale=(1, 1, 1), segs=12, rings=8, rot=None):
        c = Vector(c); verts = []
        top = self.bm.verts.new(c + self._sv((0, 0, r), scale, rot)); bot = self.bm.verts.new(c + self._sv((0, 0, -r), scale, rot))
        for i in range(1, rings):
            phi = math.pi * i / rings; row = []
            for k in range(segs):
                th = 2 * math.pi * k / segs
                row.append(self.bm.verts.new(c + self._sv((r * math.sin(phi) * math.cos(th), r * math.sin(phi) * math.sin(th), r * math.cos(phi)), scale, rot)))
            verts.append(row)
        fs = []
        for k in range(segs):
            fs.append(self.bm.faces.new([top, verts[0][k], verts[0][(k + 1) % segs]]))
            fs.append(self.bm.faces.new([bot, verts[-1][(k + 1) % segs], verts[-1][k]]))
        for i in range(len(verts) - 1):
            for k in range(segs):
                fs.append(self.bm.faces.new([verts[i][k], verts[i + 1][k], verts[i + 1][(k + 1) % segs], verts[i][(k + 1) % segs]]))
        for f in fs: f[self.mat] = mat
        return fs

    @staticmethod
    def _sv(v, s, rot):
        v = Vector((v[0] * s[0], v[1] * s[1], v[2] * s[2]))
        return rot @ v if rot else v

    def lathe(self, base, axis, profile, mat, segs=16):
        """profile: [(radius, height)] from bottom to top, around axis (unit) at base"""
        axis = Vector(axis).normalized(); ref = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
        a = axis.cross(ref).normalized(); b = axis.cross(a)
        rings = []
        for r, h in profile:
            ring = [self.bm.verts.new(Vector(base) + axis * h + (a * math.cos(2 * math.pi * k / segs) + b * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)]
            rings.append(ring)
        fs = []
        for i in range(len(rings) - 1):
            for k in range(segs):
                fs.append(self.bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]]))
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            try: fs.append(self.bm.faces.new(list(reversed(ring)) if rev else ring))
            except ValueError: pass
        for f in fs: f[self.mat] = mat
        return fs


def body_section(bvh, center, plane_n, offset, n=40, ref=None):
    """points around the body in the plane through center with normal plane_n, pushed out by offset"""
    plane_n = Vector(plane_n).normalized()
    ref = Vector(ref) if ref else (Vector((1, 0, 0)) if abs(plane_n.x) < 0.9 else Vector((0, 1, 0)))
    a = plane_n.cross(ref).normalized(); b = plane_n.cross(a)
    pts = []
    for k in range(n):
        ang = 2 * math.pi * k / n
        d = a * math.cos(ang) + b * math.sin(ang)
        far = Vector(center) + d * 6
        hit = bvh.ray_cast(far, -d, 8)
        if hit[0] is None: continue
        pts.append(hit[0] + d * offset)
    return pts


def surface_point(bvh, origin, direction, offset=0.0):
    hit = bvh.ray_cast(Vector(origin), Vector(direction).normalized(), 20)
    if hit[0] is None: return None, None
    return hit[0] - Vector(direction).normalized() * offset, hit[1]


# ════════════════ skins ════════════════
# material ids: 0 rat (painted), 1.. accessories (flat colours with a little shading in the bake)
def skin_santa(B, bvh):
    RED, WHITE = 1, 2
    # coat trims: collar ring (tilted plane through the neck), hem ring, front fur band, sleeve cuffs
    B.tube(body_section(bvh, NECK_C, NECK_N, 0.12, 32), 0.2, WHITE, segs=8, closed=True)
    B.tube(body_section(bvh, (16.6, 107.3, HEM_Z), (0, 0, 1), 0.10, 40), 0.17, WHITE, segs=8, closed=True)
    band = []
    for z in np.linspace(HEM_Z, NECK_Z - 0.15, 12):
        p, _ = surface_point(bvh, (10, FRONT_Y, z), (1, 0, 0), -0.08)
        if p: band.append(p)
    B.tube(band, 0.26, WHITE, segs=8, flat=0.45, up=(1, 0, 0))
    for c in ((15.0, 106.25, 5.55), (14.75, 107.02, 5.55)):
        B.tube([Vector(c) + Vector((0, 0, -0.08)), Vector(c) + Vector((0, 0, 0.12))], 0.24, WHITE, segs=10)
    # hat: red bent cone over the head, white fur brim, pompom on the tip
    # concept: brim ≈ head width (1.6), tall cone flopping back toward the tail, big pompom
    # sits on the crown between the ears, brim just above the eyes (eyes top z 8.45, ears at ±0.6 y)
    base = HEAD_TOP + Vector((0.08, 0, 0.0))
    curve = [base, base + Vector((0.06, 0, 0.48)), base + Vector((0.26, 0.03, 0.9)), base + Vector((0.66, 0.08, 1.1)), base + Vector((1.0, 0.12, 0.95))]
    B.tube(curve, [0.5, 0.43, 0.31, 0.18, 0.08], RED, segs=16)
    B.tube([base + Vector((0.53 * math.cos(a), 0.53 * math.sin(a), 0.03 + 0.05 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.16, WHITE, segs=8, closed=True)
    B.sphere(curve[-1] + Vector((0.06, 0.02, -0.14)), 0.24, WHITE)
    return {RED: hexc("C5221F"), WHITE: hexc("F5F5F2")}


def skin_elf(B, bvh):
    GREEN, RED, GOLD, LIGHT = 1, 2, 3, 4
    # zig-zag collar: triangles hanging from the neck ring
    ring = body_section(bvh, NECK_C + Vector((0, 0, -0.05)), NECK_N, 0.1, 18)
    B.tube(ring, 0.1, GREEN, segs=6, closed=True)
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]; mid = (p + q) / 2
        out = (mid - Vector((16.4, 107.2, mid.z))).normalized()
        tip = mid + Vector((0, 0, -0.55)) + out * 0.25
        v = [B.bm.verts.new(p), B.bm.verts.new(q), B.bm.verts.new(tip)]
        f = B.bm.faces.new(v); f[B.mat] = GREEN
        v2 = [B.bm.verts.new(q - out * 0.06), B.bm.verts.new(p - out * 0.06), B.bm.verts.new(tip - out * 0.06)]
        f2 = B.bm.faces.new(v2); f2[B.mat] = GREEN
    # paw cuffs: red zig-zag rings
    for c in ((15.0, 106.25, 5.5), (14.75, 107.02, 5.5)):
        B.tube([Vector(c) + Vector((0, 0, -0.06)), Vector(c) + Vector((0, 0, 0.1))], 0.22, RED, segs=8)
    # hat: green cone flopping back, red zig-zag crown band, gold bell
    base = HEAD_TOP + Vector((0.05, 0, -0.1))
    curve = [base, base + Vector((0.05, 0, 0.5)), base + Vector((0.3, 0, 0.9)), base + Vector((0.7, 0.05, 1.0)), base + Vector((0.95, 0.08, 0.82))]
    B.tube(curve, [0.52, 0.42, 0.28, 0.14, 0.05], GREEN, segs=14)
    crown = [base + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.05)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    B.tube(crown, 0.07, RED, segs=6, closed=True)
    for i, p in enumerate(crown):
        if i % 2: continue
        q = crown[(i + 1) % 16]; out = (p - base); out.z = 0; out.normalize()
        tip = (p + q) / 2 + Vector((0, 0, 0.32)) + out * 0.03
        f = B.bm.faces.new([B.bm.verts.new(p + out * 0.06), B.bm.verts.new(q + out * 0.06), B.bm.verts.new(tip + out * 0.06)]); f[B.mat] = RED
    B.sphere(curve[-1] + Vector((0.04, 0.0, -0.14)), 0.15, GOLD)
    return {GREEN: hexc("2F8F2C"), RED: hexc("D02A22"), GOLD: hexc("E8B830"), LIGHT: hexc("5DBB45")}


def skin_snowman(B, bvh):
    BLACK, RED, ORANGE = 1, 2, 3
    # carrot nose replaces the red ball (nose faces are skipped in build())
    tip = NOSE_C + Vector((-1.0, -0.12, -0.08))
    B.tube([NOSE_C + Vector((0.12, 0, 0)), NOSE_C + Vector((-0.35, -0.04, -0.03)), tip], [0.2, 0.14, 0.015], ORANGE, segs=10)
    # top hat
    base = HEAD_TOP + Vector((0.02, 0, -0.05))
    B.lathe(base, (0.12, 0, 1), [(0.55, 0.0), (0.55, 0.07), (0.36, 0.07), (0.34, 0.65), (0.0, 0.65)], BLACK, segs=20)
    B.lathe(base + Vector((0.012, 0, 0.1)), (0.12, 0, 1), [(0.352, 0.0), (0.352, 0.14), (0.0, 0.14)], RED, segs=20)
    # scarf: ring around the neck + a hanging end on the chest
    B.tube(body_section(bvh, NECK_C + Vector((-0.25, 0, -0.18)), Vector((-0.15, 0, 1)), 0.04, 30), 0.17, RED, segs=8, closed=True)
    # coal eyes (the base eyes are small; concept eyes are big black lumps)
    for c in ((14.38, 106.2, 8.26), (14.17, 106.7, 8.26)):
        B.sphere(c, 0.21, BLACK, scale=(0.75, 1, 1))
    p0, _ = surface_point(bvh, (10, FRONT_Y - 0.35, NECK_Z - 0.2), (1, 0, 0), -0.25)
    end = [p0, p0 + Vector((-0.15, -0.05, -0.55)), p0 + Vector((-0.12, -0.12, -1.1))]
    B.tube(end, [0.24, 0.22, 0.2], RED, segs=8, flat=0.35, up=(1, 0, 0))
    # coal buttons down the chest
    for z in (6.55, 6.0, 5.45):
        p, _ = surface_point(bvh, (10, FRONT_Y + 0.15, z), (1, 0, 0), 0.03)
        if p: B.sphere(p, 0.13, BLACK, scale=(0.7, 1, 1))
    return {BLACK: hexc("161616"), RED: hexc("C62828"), ORANGE: hexc("F08A24")}


def skin_gingerbread(B, bvh):
    RED, DARKRED = 1, 2
    # red bow on the chest (two loops + knot)
    p, _ = surface_point(bvh, (10, FRONT_Y + 0.1, 6.45), (1, 0, 0), 0.05)
    if p:
        B.sphere(p + Vector((-0.02, -0.28, 0.02)), 0.26, RED, scale=(0.45, 1, 0.7))
        B.sphere(p + Vector((-0.02, 0.28, 0.02)), 0.26, RED, scale=(0.45, 1, 0.7))
        B.sphere(p + Vector((-0.08, 0, 0)), 0.11, DARKRED)
        B.tube([p + Vector((-0.04, -0.05, -0.05)), p + Vector((-0.05, -0.2, -0.35))], 0.06, RED, segs=6, flat=0.4, up=(1, 0, 0))
        B.tube([p + Vector((-0.04, 0.05, -0.05)), p + Vector((-0.05, 0.2, -0.35))], 0.06, RED, segs=6, flat=0.4, up=(1, 0, 0))
    return {RED: hexc("D62F3A"), DARKRED: hexc("A01E28")}


# ════════════════ painting (per texel, in 3D) ════════════════
SPRINKLES = [hexc(h) for h in ("E8343A", "3DBB46", "F6D23A", "3C8DE0", "F07DB8", "FFFFFF")]


def hash3(p):
    return (np.sin(p[..., 0] * 127.1 + p[..., 1] * 311.7 + p[..., 2] * 74.7) * 43758.5453) % 1.0


def dots(pos, cell, prob):
    """random dots on a 3D grid: returns (mask, colour index)"""
    g = np.floor(pos / cell); h = hash3(g); h2 = hash3(g + 17.0)
    ctr = (g + 0.25 + 0.5 * np.stack([h, h2, hash3(g + 3.0)], -1)) * cell
    d = np.linalg.norm(pos - ctr, axis=-1)
    return (d < cell * 0.16) & (h < prob), (h2 * len(SPRINKLES)).astype(int) % len(SPRINKLES)


def paint(skin, part, pos, nrm, base, lum):
    """part: array of part names per texel; returns rgb"""
    shade = np.clip(lum / 0.5, 0.65, 1.3)[..., None] ** 0.7     # keep the fur strokes of the base texture
    out = base.copy()
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    body = part == "body"; arm = part == "arm"; tail = part == "tail"; ear = part == "ear"; eye = part == "eye"; nose = part == "nose"
    pinkish = (base[..., 0] > base[..., 1] + 0.12)            # paws / inner ears on the base texture
    if skin == "Santa":
        coat = (body & (z > HEM_Z) & (z < NECK_Z + (x - 14.9) * 0.35) & ~((z > NECK_Z - 0.2) & (x < 15.0))) | (arm & ~pinkish)
        out[coat] = (hexc("C5221F") * shade[coat])
    elif skin == "Elf":
        tunic = (body & (z > HEM_Z + 0.35) & (z < NECK_Z + (x - 14.9) * 0.35) & ~((z > NECK_Z - 0.2) & (x < 15.0))) | (arm & ~pinkish)
        out[tunic] = hexc("2F8F2C") * shade[tunic]
        zig = body & (np.abs(z - (HEM_Z + 0.35 + 0.18 * np.abs(((np.arctan2(y - 107.3, x - 16.5) * 6 / math.pi) % 2) - 1))) < 0.06)
        out[zig] = hexc("1F6B1E")
        out[nose] = hexc("B5484C") * shade[nose]
        stripes = tail & ((np.floor(z * 3.2) % 2) == 0)
        out[stripes] = np.where((np.floor(z * 1.6) % 2 == 0)[stripes][:, None], hexc("D02A22"), hexc("2F8F2C"))
    elif skin == "Snowman":
        snow = body | arm | ear
        sh = np.clip(0.82 + 0.18 * nrm[..., 2] + 0.06 * (lum - 0.5), 0.7, 1.05)[..., None]
        out[snow] = (hexc("F4F8FC") * sh[snow]) * 0.9 + hexc("C8D8EA") * 0.1 * (1 - sh[snow])
        inner = ear & pinkish
        out[inner] = hexc("E7D9E4")
        out[eye] = hexc("141414") * np.clip(shade[eye], 0.8, 1.2)
        out[tail] = hexc("C3CAD2") * shade[tail]
    elif skin == "Gingerbread":
        # concept: deep baked brown, tan inner ears, brown-pink tail, white icing, lots of sprinkles
        brown = hexc("A5602D"); dark = hexc("7A4420")
        gb = body | arm | ear
        out[gb] = brown * shade[gb]
        # base ears are pink on both sides → whole ear baked brown (slightly lighter), icing rim added below
        out[ear] = hexc("B06A36") * shade[ear]
        out[tail] = hexc("A8704E") * shade[tail]
        out[arm & pinkish] = dark * shade[arm & pinkish]
        white = hexc("FFF8EE")
        # icing: wavy line across the face, a wavy line round the back, scallops along the bottom,
        # zig-zag stripes on the arms, rim on the ears
        ang = np.arctan2(y - 107.3, x - 16.6)
        face = body & (x < 14.9) & (np.abs(z - (7.78 + 0.07 * np.sin(y * 18))) < 0.045)
        back = body & (x > 15.9) & (np.abs(z - (6.35 + 0.12 * np.sin(ang * 9))) < 0.045)
        scal = body & (x > 15.6) & (np.abs(z - (4.65 + 0.2 * np.abs(np.sin(ang * 4)))) < 0.045)
        armst = arm & ~pinkish & ((np.abs(z - (5.78 + 0.06 * np.sin(y * 30))) < 0.04) | (np.abs(z - (6.05 + 0.06 * np.sin(y * 30))) < 0.04))
        earrim = ear & (z > 8.82)
        icing = face | back | scal | armst | earrim
        out[icing] = white
        m, ci = dots(pos, 0.3, 0.8)
        chest = (x < 15.2) & (z < 7.0)
        sp = m & (body | ear) & ~icing & ~chest & ~(np.abs(z - 6.35) < 0.12)
        out[sp] = np.array(SPRINKLES)[ci[sp]]
        nd, _ = dots(pos, 0.12, 0.6)
        out[nose & nd] = hexc("8E1A1A")
    return np.clip(out, 0, 1)


# ════════════════ build one skin ════════════════
def build(skin):
    obj, px = load_base(W)
    bm0 = bmesh.new(); bm0.from_mesh(obj.data); bm0.faces.ensure_lookup_table()
    labels = label_parts(bm0)
    bvh = BVHTree.FromBMesh(bm0)
    PART_IDS = {"body": 1, "arm": 2, "tail": 3, "ear": 4, "eye": 5, "nose": 6}
    skip = {i for i, n in labels.items() if n == "nose"} if skin == "Snowman" else None
    bm0.free()
    B = Builder()
    B.add_mesh(obj.data, 0, {i: PART_IDS[n] for i, n in labels.items()}, skip)
    colors = {"Santa": skin_santa, "Elf": skin_elf, "Snowman": skin_snowman, "Gingerbread": skin_gingerbread}[skin](B, bvh)
    bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces)
    bmesh.ops.triangulate(B.bm, faces=B.bm.faces)
    me = bpy.data.meshes.new("RatSkin_" + skin); B.bm.to_mesh(me)
    ob = bpy.data.objects.new("RatSkin_" + skin, me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(obj)
    # new UV for the bake
    me.uv_layers.new(name="bake"); me.uv_layers.active = me.uv_layers["bake"]
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bake(me, px, skin, colors)
    path = os.path.join(W, "textures", f"RatSkin_{skin}.png")
    out = bpy.data.images.new("RatSkin_" + skin, TEX, TEX); out.pixels = img.ravel().tolist(); out.filepath_raw = path; out.file_format = "PNG"; out.save()
    # material with the texture, uv "bake" only for export
    mat = bpy.data.materials.new("RatSkin_" + skin); mat.use_nodes = True
    tn = mat.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(path)
    mat.node_tree.links.new(tn.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs[0])
    me.materials.append(mat)
    me.uv_layers.remove(me.uv_layers["orig"])
    return ob


def bake(me, px, skin, colors):
    """software rasteriser: for every texel of every triangle, interpolate 3D pos / normal / base UV and paint"""
    img = np.zeros((TEX, TEX, 4), dtype=np.float32)
    filled = np.zeros((TEX, TEX), dtype=bool)
    me.calc_loop_triangles()
    buv = me.uv_layers["bake"].data; ouv = me.uv_layers["orig"].data
    matl = me.attributes["mat"].data; partl = me.attributes["part"].data
    PN = {1: "body", 2: "arm", 3: "tail", 4: "ear", 5: "eye", 6: "nose"}
    for tri in me.loop_triangles:
        A = np.array([buv[l].uv[:] for l in tri.loops]) * TEX
        P = np.array([me.vertices[v].co[:] for v in tri.vertices])
        O = np.array([ouv[l].uv[:] for l in tri.loops])
        n = np.array(tri.normal[:])
        x0, y0 = np.floor(A.min(0)).astype(int) - 1; x1, y1 = np.ceil(A.max(0)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, TEX - 1), min(y1, TEX - 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        v0, v1 = A[1] - A[0], A[2] - A[0]
        den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-9: continue
        dx, dy = gx - A[0][0], gy - A[0][1]
        b1 = (dx * v1[1] - v1[0] * dy) / den; b2 = (v0[0] * dy - dx * v0[1]) / den; b0 = 1 - b1 - b2
        e = -0.6 / max(abs(den) ** 0.5, 1)
        m = (b0 >= e) & (b1 >= e) & (b2 >= e)
        if not m.any(): continue
        bw = np.stack([b0[m], b1[m], b2[m]], -1)
        pos = bw @ P; ouvs = bw @ O
        mat = matl[tri.polygon_index].value
        if mat == 0:
            base = sample(px, ouvs[:, 0], ouvs[:, 1])
            lum = base @ np.array([0.3, 0.59, 0.11])
            part = np.array([PN.get(partl[tri.polygon_index].value, "body")] * len(pos))
            col = paint(skin, part, pos, np.repeat(n[None], len(pos), 0), base, lum)
        else:
            c = colors.get(mat, np.array([1, 0, 1], dtype=np.float32))
            # soft fake fur / cloth variation so flat colours don't look plastic
            noise = 0.94 + 0.06 * hash3(np.floor(pos * 9))
            col = np.clip(c[None] * noise[:, None] * (0.9 + 0.1 * n[2]), 0, 1)
        yy, xx = gy[m].astype(int), gx[m].astype(int)
        img[yy, xx, :3] = col; img[yy, xx, 3] = 1; filled[yy, xx] = True
    # dilate 8 px so mip levels don't show seams
    for _ in range(8):
        f = filled.copy(); acc = np.zeros_like(img); cnt = np.zeros((TEX, TEX))
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(img, sx, 1), sy, 0); shf = np.roll(np.roll(filled, sx, 1), sy, 0)
            acc[shf] += sh[shf]; cnt[shf] += 1
        new = (~f) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]; filled |= new
    img[..., 3] = 1
    return img


def review(ob, skin):
    scn = bpy.context.scene
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scn.render.resolution_x, scn.render.resolution_y = 512, 430
    scn.render.film_transparent = False
    world = bpy.data.worlds.new("W"); world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scn.world = world
    scn.view_settings.view_transform = "Standard"
    for nm, rot, en in (("Key", (50, 0, -40), 2.5), ("Fill", (60, 0, 140), 1.0)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN")); L.data.energy = en; L.rotation_euler = [math.radians(a) for a in rot]; scn.collection.objects.link(L)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.lens = 60
    c = Vector((16.0, 107.1, 6.6))
    for name, az, el in (("hero", -38, 12), ("side", 0, 4), ("front", -90, 4), ("back", 140, 10)):
        d = 15; a, e = math.radians(az), math.radians(el)
        cam.location = c + Vector((math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d))
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(W, "review", f"{skin.lower()}_{name}.png")
        bpy.ops.render.render(write_still=True)


def export(ob, skin):
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.obj_export(filepath=os.path.join(W, "exports", f"RatSkin_{skin}.obj"), export_selected_objects=True, export_materials=True, path_mode="RELATIVE", export_triangulated_mesh=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(W, "exports", f"RatSkin_{skin}.fbx"), use_selection=True, path_mode="COPY", embed_textures=True, apply_unit_scale=True, bake_space_transform=False, axis_forward="-Z", axis_up="Y")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "exports", f"RatSkin_{skin}.blend"))


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
todo = ["Gingerbread", "Santa", "Elf", "Snowman"] if argv[0] == "all" else argv
for s in todo:
    ob = build(s)
    review(ob, s)
    export(ob, s)
    print("BUILT", s, "tris", len(ob.data.polygons))
