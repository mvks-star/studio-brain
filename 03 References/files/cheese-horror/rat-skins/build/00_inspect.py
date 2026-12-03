# Inspect the base rat mesh: dims, UV islands (where each lives in 3D), base render from the concept angle.
import bpy, bmesh, json, os, math, sys
from mathutils import Vector

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(W, "ref")
OUT = os.path.join(W, "review")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=os.path.join(REF, "Mouse.obj"))
obj = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
obj.name = "Rat"
me = obj.data
info = {"verts": len(me.vertices), "faces": len(me.polygons), "dims": list(obj.dimensions), "rot": list(obj.rotation_euler)}
bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
info["bbox_min"] = [min(v[i] for v in bb) for i in range(3)]
info["bbox_max"] = [max(v[i] for v in bb) for i in range(3)]

# UV islands
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
uv = bm.loops.layers.uv.active
seen = set(); islands = []
for f in bm.faces:
    if f.index in seen: continue
    stack = [f]; seen.add(f.index); faces = []
    while stack:
        cur = stack.pop(); faces.append(cur)
        for e in cur.edges:
            for nf in e.link_faces:
                if nf.index in seen: continue
                # same island if the shared edge has the same UVs on both faces
                ok = True
                for v in e.verts:
                    a = [l[uv].uv for l in cur.loops if l.vert == v][0]
                    b = [l[uv].uv for l in nf.loops if l.vert == v][0]
                    if (a - b).length > 1e-4: ok = False
                if ok: seen.add(nf.index); stack.append(nf)
    us = [l[uv].uv for ff in faces for l in ff.loops]
    cs = [obj.matrix_world @ ff.calc_center_median() for ff in faces]
    c = sum(cs, Vector()) / len(cs)
    islands.append({"faces": len(faces), "uv_min": [round(min(u.x for u in us), 3), round(min(u.y for u in us), 3)], "uv_max": [round(max(u.x for u in us), 3), round(max(u.y for u in us), 3)], "center3d": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]})
islands.sort(key=lambda i: -i["faces"])
info["islands"] = islands
bm.free()

# light + camera roughly like the concept: rat seen from front-left, slightly above
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scn.render.resolution_x = scn.render.resolution_y = 512
scn.render.film_transparent = True
world = bpy.data.worlds.new("W"); world.color = (0.8, 0.8, 0.8); scn.world = world
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(30)); scn.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
center = (Vector(info["bbox_min"]) + Vector(info["bbox_max"])) / 2
size = max(obj.dimensions)
for name, az, el in [("front", 0, 5), ("left", 90, 5), ("right", -90, 5), ("back", 180, 5), ("q34", 55, 15), ("top", 0, 85)]:
    d = size * 2.6
    a, e = math.radians(az), math.radians(el)
    cam.location = center + Vector((math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.filepath = os.path.join(OUT, f"00_base_{name}.png")
    bpy.ops.render.render(write_still=True)
with open(os.path.join(OUT, "00_inspect.json"), "w") as f: json.dump(info, f, indent=1)
print("INSPECT", json.dumps({k: info[k] for k in ("verts", "faces", "dims", "bbox_min", "bbox_max")}), "islands", len(islands))
