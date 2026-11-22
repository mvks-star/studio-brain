import bpy, math, os, numpy as np
from mathutils import Vector

OUT = r"C:\Users\MaxSp\AppData\Local\Temp\claude\be2208caef4d4686\34c44698-b6ee-4fc2-a07b-1ded4704bbcb\scratchpad\plane\gate"
REF = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\models\plane\ref_views"
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "FLAT"
sh.color_type = "MATERIAL"
sh.show_object_outline = False
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = not any(c.name == "Plane" for c in o.users_collection)
cam = bpy.data.objects.get("RefCam")
if cam is None:
    cam = bpy.data.objects.new("RefCam", bpy.data.cameras.new("RefCam"))
    sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 16
cam.data.clip_end = 500
sc.render.resolution_x = sc.render.resolution_y = 1024
C = (0, 4.8, 2.9)


def shoot(name, loc, rot):
    cam.location = loc
    cam.rotation_euler = rot
    sc.render.filepath = os.path.join(OUT, "r_" + name + ".png")
    bpy.ops.render.render(write_still=True)


shoot("front", (0, -60, C[2]), (math.pi / 2, 0, 0))
shoot("side", (-60, C[1], C[2]), (math.pi / 2, 0, -math.pi / 2))
shoot("back", (0, 60, C[2]), (math.pi / 2, 0, math.pi))
shoot("top", (0, C[1], 60), (0, 0, math.pi))


def crop(v):
    p = os.path.join(OUT, "ref_" + v + ".png")
    if os.path.exists(p):
        return p
    img = bpy.data.images.load(os.path.join(REF, v + ".png"), check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    cut = px[h - 925:]
    new = bpy.data.images.new("crop_" + v, w, 925, alpha=True)
    new.pixels = cut.ravel().tolist()
    new.filepath_raw = p
    new.file_format = "PNG"
    new.save()
    bpy.data.images.remove(new)
    bpy.data.images.remove(img)
    return p


g = {}
exec(open(r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts\bl_compare.py", encoding="utf-8").read(), g)
PARTS = {"red": (216, 32, 26), "white": (232, 232, 230), "glass": (52, 78, 104), "tire": (26, 26, 28)}
result = {}
for v in ("front", "side", "back", "top"):
    fit = "both" if v == "side" else "height"
    r = g["compare"](crop(v), os.path.join(OUT, "r_" + v + ".png"), OUT, v, PARTS, fit=fit)
    result[v] = r
