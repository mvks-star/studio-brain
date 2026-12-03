import bpy, os, json
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = {}
for name in ["Mouse", "RatSkin_Gingerbread", "RatSkin_Santa", "RatSkin_Elf", "RatSkin_Snowman"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = os.path.join(W, "ref" if name == "Mouse" else "exports", name + ".obj")
    bpy.ops.wm.obj_import(filepath=p)
    o = [x for x in bpy.context.scene.objects if x.type == "MESH"][0]
    from mathutils import Vector
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = [round(min(v[i] for v in bb), 2) for i in range(3)]; mx = [round(max(v[i] for v in bb), 2) for i in range(3)]
    res[name] = {"tris": sum(len(f.vertices) - 2 for f in o.data.polygons), "min": mn, "max": mx, "uv": len(o.data.uv_layers), "mat": [m.name for m in o.data.materials]}
print("ROUNDTRIP", json.dumps(res))
