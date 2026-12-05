import bpy
F = (0.5, -0.866); C1 = (0.26, -0.22)
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
res = []
for f in (781, 805, 820, 829, 832, 840, 860, 870, 880, 901):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    mn = 99
    for n in ("Head", "Torso"):
        o = bpy.data.objects[n].evaluated_get(dg); me = o.to_mesh()
        for v in me.vertices:
            p = o.matrix_world @ v.co
            mn = min(mn, (p.x - C1[0]) * F[0] + (p.y - C1[1]) * F[1])
        o.to_mesh_clear()
    res.append(f"{f} t={(f-1)/60:.2f} back_u={mn:.2f}")
print("WALL " + " | ".join(res))
