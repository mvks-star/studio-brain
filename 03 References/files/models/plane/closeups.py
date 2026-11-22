import bpy, math, os
from mathutils import Vector

OUT = r"C:\Users\MaxSp\AppData\Local\Temp\claude\be2208caef4d4686\34c44698-b6ee-4fc2-a07b-1ded4704bbcb\scratchpad\plane\gate"
sc = bpy.context.scene
sh = sc.display.shading
sh.light = "STUDIO"
sh.show_object_outline = True
sh.object_outline_color = (0.05, 0.04, 0.04)
sc.render.film_transparent = False
sc.world.color = tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in (95, 119, 168))
cam = bpy.data.objects["RefCam"]
cam.data.type = "PERSP"
cam.data.lens = 50
sc.render.resolution_x, sc.render.resolution_y = 900, 700


def shoot(name, loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, "c_" + name + ".png")
    bpy.ops.render.render(write_still=True)


shoot("34front", (-11, -12, 7), (0, 3.6, 2.6))
shoot("34back", (12, 19, 8), (0, 5, 2.6))
shoot("cabin", (-5.5, 0.2, 3.6), (0, 2.9, 2.6))
shoot("gear", (-4.5, -2.5, 0.9), (0, 2.4, 1.3))
shoot("tail", (-5, 13, 5), (0, 8.6, 3.4))
cam.data.type = "ORTHO"
sh.light = "FLAT"
sh.show_object_outline = False
sc.render.film_transparent = True
result = "ok"
