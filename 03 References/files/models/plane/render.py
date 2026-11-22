import bpy, math
from mathutils import Vector

OUT = r"C:\Users\MaxSp\AppData\Local\Temp\claude\be2208caef4d4686\34c44698-b6ee-4fc2-a07b-1ded4704bbcb\scratchpad\plane"
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "FLAT"
sh.color_type = "MATERIAL"
sh.show_object_outline = True
sh.object_outline_color = (0.05, 0.04, 0.04)
sc.view_settings.view_transform = "Standard"
sc.world.color = tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in (93, 118, 173))
cam = bpy.data.objects["RefCam"]
sc.camera = cam
cam.data.type = "ORTHO"


def shoot(name, loc, target, w, h, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.ortho_scale = max(w, h) / 20
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = OUT + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)


shoot("v_front", (0, -60, 3.05), (0, 0, 3.05), 282, 170)
shoot("v_side", (60, 5.5, 3.05), (0, 5.5, 3.05), 245, 170)
cam.location = (0, 5.9, 60)
cam.rotation_euler = (0, 0, math.pi)
cam.data.ortho_scale = 15
sc.render.resolution_x, sc.render.resolution_y = 300, 300
sc.render.filepath = OUT + "\\v_top.png"
bpy.ops.render.render(write_still=True)
