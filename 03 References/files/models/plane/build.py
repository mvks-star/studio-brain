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
    "red": mat("PlaneRed", (223, 37, 29)),
    "white": mat("PlaneWhite", (238, 236, 230)),
    "glass": mat("PlaneGlass", (33, 54, 74)),
    "prop": mat("PropDark", (62, 64, 72)),
    "spinner": mat("SpinnerGrey", (176, 182, 188)),
    "tire": mat("Tire", (32, 26, 28)),
    "hub": mat("WheelHub", (140, 142, 146)),
}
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


def ring(bm, y, zc, w, h, chamfer):
    hw, hh = w / 2, h / 2
    c = min(chamfer, hw * 0.9, hh * 0.9)
    pts = [(hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh)]
    return [bm.verts.new((x, y, zc + z)) for x, z in pts]


def loft(name, stations, m):
    bm = bmesh.new()
    rings = [ring(bm, *s) for s in stations]
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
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


def rod(name, p0, p1, thick, m):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(thick, thick, d.length), verts=bm.verts)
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
    cyl_x(name + "_Hub", center, radius * 0.45, width * 1.15, seg, M["hub"])


P = globals().get("P", {})
WZ = P.get("WZ", 4.25)
WT = P.get("WT", 0.36)
SPAN, WY0, WCH = 13.75, 2.2, 2.25
CAB_TOP = WZ - WT / 2

loft("Fuselage", [
    (0.5, 2.72, 1.6, 1.6, 0.4),
    (1.1, 2.72, 1.85, 2.0, 0.45),
    (2.2, (1.55 + CAB_TOP) / 2, 1.9, CAB_TOP - 1.55, 0.45),
    (4.5, (1.6 + CAB_TOP) / 2, 1.9, CAB_TOP - 1.6, 0.45),
    (5.4, 2.8, 1.75, 2.1, 0.4),
    (7.0, 2.85, 1.45, 1.8, 0.35),
    (9.2, 3.0, 0.95, 1.4, 0.28),
    (11.3, 3.2, 0.35, 0.85, 0.1),
], M["red"])

WIN_Z = CAB_TOP - 0.55
box("WindowL", (0.04, 1.9, 0.5), (0.96, 3.75, WIN_Z), M["glass"])
box("WindowR", (0.04, 1.9, 0.5), (-0.96, 3.75, WIN_Z), M["glass"])
ws0, ws1 = Vector((0, 1.25, 3.55)), Vector((0, 2.25, CAB_TOP))
mid = (ws0 + ws1) / 2
ang = math.atan2(ws1.z - ws0.z, ws1.y - ws0.y)
box("Windshield", (1.45, (ws1 - ws0).length, 0.05), (0, mid.y, mid.z), M["glass"], (ang, 0, 0))
box("StripeL", (0.03, 10.2, 0.15), (0.94, 5.7, 2.62), M["white"])
box("StripeR", (0.03, 10.2, 0.15), (-0.94, 5.7, 2.62), M["white"])

box("Wing", (SPAN - 1.5, WCH, WT), (0, WY0 + WCH / 2, WZ), M["red"])
box("WingTipL", (0.75, WCH, WT), (SPAN / 2 - 0.375, WY0 + WCH / 2, WZ), M["white"])
box("WingTipR", (0.75, WCH, WT), (-SPAN / 2 + 0.375, WY0 + WCH / 2, WZ), M["white"])
for sx in (1, -1):
    rod(f"StrutF{sx}", (sx * 0.9, 3.2, 1.9), (sx * 3.4, 2.65, WZ - WT / 2), 0.12, M["red"])
    rod(f"StrutB{sx}", (sx * 0.9, 3.2, 1.9), (sx * 3.4, 3.95, WZ - WT / 2), 0.12, M["red"])

slab("Stabilizer", [(0.3, 9.6), (2.65, 10.4), (2.65, 11.45), (0.3, 11.5), (-0.3, 11.5), (-2.65, 11.45), (-2.65, 10.4), (-0.3, 9.6)], 2.98, 3.14, M["red"])
fin_part("Fin", [(9.0, 3.55), (11.3, 3.55), (11.32, 4.55), (10.25, 4.55)], 0.08, M["red"])
fin_part("FinTop", [(10.25, 4.55), (11.32, 4.55), (11.36, 5.35), (10.8, 5.4)], 0.085, M["white"])

for sx in (1, -1):
    rod(f"GearLeg{sx}", (sx * 0.55, 2.6, 1.7), (sx * 1.8, 2.5, 0.55), 0.14, M["red"])
    wheel(f"Wheel{'L' if sx > 0 else 'R'}", (sx * 1.8, 2.5, 0.55), 0.55, 0.34)
rod("TailGearLeg", (0, 10.8, 2.6), (0, 10.95, 1.95), 0.08, M["red"])
wheel("TailWheel", (0, 10.95, 1.95), 0.2, 0.12, 8)

PIV = (0, 0.2, 2.72)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.4, radius2=0.02, depth=0.7)
bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, -0.3, 0), verts=bm.verts)
mesh_obj("Spinner", bm, M["spinner"], PIV)
for k, a in enumerate((0, math.pi)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(0.26, 0.07, 1.45), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(12), 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 0.8), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, "Y"), verts=bm.verts)
    mesh_obj(f"Blade{k}", bm, M["prop"], PIV)

result = {"objects": len(col.objects), "tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects)}
