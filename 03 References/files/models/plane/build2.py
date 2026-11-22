import bpy, bmesh, math
from mathutils import Vector, Matrix

for c in list(bpy.data.collections):
    if c.name.startswith("Plane"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)


def lin(rgb):
    return tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb) + (1,)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = lin(rgb)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin(rgb)
    return m


M = {
    "red": mat("PlaneRed", (216, 32, 26)),
    "white": mat("PlaneWhite", (232, 232, 230)),
    "glass": mat("PlaneGlass", (52, 78, 104)),
    "prop": mat("PropDark", (66, 66, 70)),
    "spinner": mat("SpinnerGrey", (190, 192, 196)),
    "tire": mat("Tire", (26, 26, 28)),
    "hub": mat("WheelHub", (150, 152, 156)),
}
P = globals().get("P", {})
col = bpy.data.collections.new("Plane")
bpy.context.scene.collection.children.link(col)


def mesh_obj(name, bm, m, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    o.location = loc
    col.objects.link(o)
    return o


def ring(bm, y, top, bot, hw, ch):
    hh = (top - bot) / 2
    zc = (top + bot) / 2
    c = min(ch * min(hw, hh), hw * 0.9, hh * 0.9)
    pts = [(hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh)]
    return [bm.verts.new((x, y, zc + z)) for x, z in pts]


def loft(name, stations, m, ch):
    bm = bmesh.new()
    rings = [ring(bm, *s, ch) for s in stations]
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m)


def sections(name, secs, m):
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in s] for s in secs]
    n = len(secs[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m)


def box(name, size, loc, m, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[0], 3, "X") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[2], 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return mesh_obj(name, bm, m)


def slab(name, outline, z0, z1, m):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in outline]
    hi = [bm.verts.new((x, y, z1)) for x, y in outline]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(outline)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m)


def fin_part(name, pts, half, m):
    bm = bmesh.new()
    l = [bm.verts.new((half, y, z)) for y, z in pts]
    r = [bm.verts.new((-half, y, z)) for y, z in pts]
    bm.faces.new(l)
    bm.faces.new(list(reversed(r)))
    n = len(pts)
    for i in range(n):
        bm.faces.new((l[i], r[i], r[(i + 1) % n], l[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m)


def rod(name, p0, p1, thick, m, wide=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(thick, wide or thick, d.length), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=d.to_track_quat("Z", "Y").to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=bm.verts)
    return mesh_obj(name, bm, m)


def cyl_x(name, center, radius, width, seg, m):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radius, radius2=radius, depth=width)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    return mesh_obj(name, bm, m, center)


def wheel(name, center, radius, width, seg=10):
    cyl_x(name + "_Tire", center, radius, width, seg, M["tire"])
    cyl_x(name + "_Hub", center, radius * 0.45, width * 1.12, seg, M["hub"])


FUS = P.get("FUS", [
    (0.45, 2.62, 1.62, 0.55),
    (0.90, 2.68, 1.36, 0.80),
    (1.35, 2.80, 1.20, 0.90),
    (1.80, 2.86, 1.10, 0.97),
    (2.65, 3.35, 1.10, 0.99),
    (4.30, 3.35, 1.18, 0.99),
    (5.50, 3.22, 1.40, 0.80),
    (6.70, 3.03, 1.61, 0.60),
    (7.70, 2.92, 1.80, 0.40),
    (8.60, 2.82, 1.98, 0.26),
    (9.45, 2.74, 2.30, 0.10),
])
CH = P.get("CH", 0.35)
loft("Fuselage", FUS, M["red"], CH)


def fus_at(y):
    for a, b in zip(FUS, FUS[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * t for i in range(4)]
    return list(FUS[-1] if y > FUS[-1][0] else FUS[0])


SPAN = 13.75
HS = SPAN / 2
WY0, WY1 = P.get("WY0", 2.77), P.get("WY1", 4.57)
WZ0, WZ1 = P.get("WZ0", 3.22), P.get("WZ1", 3.65)
TIP = P.get("TIP", 5.59)
DH = P.get("DH", 0.11 / 5.5)


def wsec(x, y0, y1, z0, z1):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


dz = lambda x: DH * max(0.0, abs(x) - 1.0)
sections("Wing", [wsec(-TIP, WY0, WY1, WZ0 + dz(TIP), WZ1 + dz(TIP)), wsec(-1.0, WY0, WY1, WZ0, WZ1), wsec(1.0, WY0, WY1, WZ0, WZ1), wsec(TIP, WY0, WY1, WZ0 + dz(TIP), WZ1 + dz(TIP))], M["red"])
for s in (1, -1):
    a0, b0, c0 = dz(TIP), dz(6.55), dz(HS)
    zm = (WZ0 + WZ1) / 2 + c0
    secA = wsec(s * TIP, WY0, WY1, WZ0 + a0, WZ1 + a0)
    secB = wsec(s * 6.55, WY0, WY1 - 0.05, WZ0 + b0, WZ1 + b0)
    secC = [(s * HS, WY0 + 0.22, zm - 0.06), (s * HS, WY1 - 0.65, zm - 0.06), (s * HS, WY1 - 0.65, zm + 0.06), (s * HS, WY0 + 0.22, zm + 0.06)]
    if s < 0:
        secA, secB, secC = [list(reversed(x)) for x in (secA, secB, secC)]
    sections("WingTip" + ("L" if s > 0 else "R"), [secA, secB, secC], M["white"])

for s in (1, -1):
    rod(f"Strut{s}", (s * 0.95, 2.6, 1.3), (s * 3.92, 3.1, WZ0 + dz(3.92) + 0.02), 0.13, M["red"])

WS = P.get("WS", (1.88, 2.58))


def top_pts(y):
    f = fus_at(y)
    hh = (f[1] - f[2]) / 2
    c = min(CH * min(f[3], hh), f[3] * 0.9, hh * 0.9)
    return f[3], c, f[1]


bm = bmesh.new()
rows = []
for y in WS:
    hw, c, top = top_pts(y)
    k = 0.92
    rows.append([bm.verts.new((sx, y, sz)) for sx, sz in ((-hw * k, top - c + hw * (1 - k) + 0.025), (-(hw - c) * k, top + 0.02), ((hw - c) * k, top + 0.02), (hw * k, top - c + hw * (1 - k) + 0.025))])
for i in range(3):
    bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
mesh_obj("Windshield", bm, M["glass"])
for s in (1, -1):
    for nm, y0, y1, z0, z1 in (("WinF", 2.80, 3.67, 2.52, 3.27), ("WinR", 3.81, 4.49, 2.52, 3.20)):
        hw = fus_at((y0 + y1) / 2)[3]
        box(f"{nm}{s}", (0.04, y1 - y0, z1 - z0), (s * (hw + 0.005), (y0 + y1) / 2, (z0 + z1) / 2), M["glass"])

bm = bmesh.new()
for s in (1, -1):
    ys = sorted(set([round(3.72 + i * (9.2 - 3.72) / 10, 3) for i in range(11)] + [f[0] for f in FUS if 3.72 < f[0] < 9.2]))
    lo, hi = [], []
    for y in ys:
        f = fus_at(y)
        zc = (f[1] + f[2]) / 2
        z0, z1 = 2.18, 2.36
        x = s * (f[3] + 0.012)
        lo.append(bm.verts.new((x, y, z0)))
        hi.append(bm.verts.new((x, y, z1)))
    for i in range(len(ys) - 1):
        q = (lo[i], lo[i + 1], hi[i + 1], hi[i]) if s > 0 else (hi[i], hi[i + 1], lo[i + 1], lo[i])
        bm.faces.new(q)
mesh_obj("Stripe", bm, M["white"])

st = [(0.30, 7.85), (1.15, 8.03), (2.34, 8.31), (2.52, 8.55), (2.52, 8.95), (2.32, 9.15), (0.55, 9.35), (0.2, 9.42)]
slab("Stabilizer", st + [(-x, y) for x, y in reversed(st)], 2.58, 2.72, M["red"])
fin_part("Fin", [(6.67, 3.0), (7.68, 3.46), (8.44, 4.92), (9.50, 4.92), (9.50, 2.50)], 0.08, M["red"])
fin_part("FinTop", [(8.44, 4.92), (8.66, 5.37), (9.50, 5.40), (9.50, 4.92)], 0.085, M["white"])

WX, WYc, WR = 1.59, 2.37, 0.44
for s in (1, -1):
    rod(f"GearLeg{s}", (s * 0.62, 2.3, 1.15), (s * (WX - 0.17), WYc, WR + 0.12), 0.12, M["red"], 0.34)
    wheel(f"Wheel{'L' if s > 0 else 'R'}", (s * WX, WYc, WR), WR, 0.34)
rod("TailGearLeg", (0, 8.75, 2.0), (0, 9.07, 1.56), 0.08, M["red"])
wheel("TailWheel", (0, 9.07, 1.56), 0.19, 0.12, 8)

PIV = (0, 0.35, 2.12)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.26, radius2=0.02, depth=0.5)
bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, -0.2, 0), verts=bm.verts)
mesh_obj("Spinner", bm, M["spinner"], PIV)
for k, a in enumerate((math.radians(-27), math.radians(153))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(1.42, 0.06, 0.24), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(15), 3, "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.79, 0, 0), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, "Y"), verts=bm.verts)
    mesh_obj(f"Blade{k}", bm, M["prop"], PIV)

result = {"objects": len(col.objects), "tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects)}
