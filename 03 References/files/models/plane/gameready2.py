import bpy, bmesh, time
from mathutils import Matrix, Vector

V = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\models\plane"
src = bpy.data.collections["Plane"]
for c in list(bpy.data.collections):
    if c.name.startswith("PlaneGameReady"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
gr = bpy.data.collections.new("PlaneGameReady")
bpy.context.scene.collection.children.link(gr)
objs = {o.name: o for o in src.objects}


def merge(name, names, pivot=(0, 0, 0)):
    mats = []
    bm = bmesh.new()
    for n in names:
        o = objs[n]
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        tmp = o.data.copy()
        tmp.transform(Matrix.Translation(-Vector(pivot)) @ o.matrix_world)
        for p in tmp.polygons:
            p.material_index = mats.index(m)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = pivot
    gr.objects.link(ob)
    return ob


by_mat = {}
moving = set()
for w in ("WheelL", "WheelR", "TailWheel"):
    moving |= {w + "_Tire", w + "_Hub"}
moving |= {"Spinner", "Blade0", "Blade1"}
for n, o in objs.items():
    if n not in moving:
        by_mat.setdefault(o.data.materials[0].name, []).append(n)
names = {"PlaneRed": "BodyRed", "PlaneWhite": "BodyWhite", "PlaneGlass": "Glass"}
for m, ns in by_mat.items():
    merge(names.get(m, m), ns)
for w in ("WheelL", "WheelR", "TailWheel"):
    merge(w, [w + "_Tire", w + "_Hub"], tuple(objs[w + "_Tire"].location))
merge("Propeller", ["Spinner", "Blade0", "Blade1"], tuple(objs["Spinner"].location))

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in gr.objects:
    o.select_set(True)
t = time.time()
bpy.ops.export_scene.fbx(filepath=V + r"\plane_v2_gameready.fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", axis_forward="-Z", axis_up="Y", object_types={"MESH"})
dt = round(time.time() - t, 3)
bpy.ops.wm.save_as_mainfile(filepath=V + r"\plane_v2.blend", copy=True)
result = {"parts": {o.name: [len(o.data.materials), sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 2) for v in o.location]] for o in gr.objects}, "export_s": dt}
