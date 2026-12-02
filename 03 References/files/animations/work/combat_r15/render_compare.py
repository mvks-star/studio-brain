# Headless Blender: render SKATER R6 (left, blue) vs our R15 retarget (right, orange) from Studio pose dumps.
# blender -b --factory-startup --python render_compare.py -- poses.json out_dir [clip ...]
import bpy, json, sys, os
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
data = json.load(open(argv[0], encoding="utf-8"))
out = argv[1]
clips = argv[2:] or list(data["clips"].keys())
os.makedirs(out, exist_ok=True)

P = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
COLORS = {"R6": (0.25, 0.45, 0.95, 1), "R15": (0.95, 0.5, 0.15, 1)}
HEAD_COLOR = {"R6": (0.55, 0.7, 1, 1), "R15": (1, 0.8, 0.45, 1)}
OFFSET = {"R6": Vector((-2.6, 0, 0)), "R15": Vector((2.6, 0, 0))}

scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.light = "STUDIO"
scene.display.shading.show_shadows = True
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.82, 0.84, 0.88)

def to_matrix(c):
    x, y, z = c[0:3]
    R = Matrix(((c[3], c[4], c[5]), (c[6], c[7], c[8]), (c[9], c[10], c[11])))
    Rb = P @ R @ P.transposed()
    m = Rb.to_4x4()
    m.translation = P @ Vector((x, y, z))
    return m

objs = {}
for rig in ("R6", "R15"):
    for name, s in data["sizes"][rig].items():
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object
        o.name = f"{rig}_{name}"
        o.scale = (s[0], s[2], s[1])
        bpy.ops.object.transform_apply(scale=True)
        o.color = HEAD_COLOR[rig] if name == "Head" else COLORS[rig]
        objs[(rig, name)] = o

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -3.05))
bpy.context.active_object.color = (0.9, 0.9, 0.92, 1)

cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 45
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

VIEWS = {"front34": (Vector((7, 15, 3)), Vector((0, 0, 0))), "side": (Vector((17, 0, 1)), Vector((0, 0, 0)))}

def look(cam, eye, target):
    cam.location = eye
    d = target - eye
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

for clip in clips:
    frames = data["clips"][clip]
    for view, (eye, target) in VIEWS.items():
        look(cam, eye, target)
        folder = os.path.join(out, f"{clip}_{view}")
        os.makedirs(folder, exist_ok=True)
        for i, fr in enumerate(frames):
            for rig in ("R6", "R15"):
                for name, c in fr[rig].items():
                    o = objs.get((rig, name))
                    if o:
                        m = to_matrix(c)
                        m.translation += OFFSET[rig]
                        o.matrix_world = m
            scene.render.filepath = os.path.join(folder, f"f{i:03d}.png")
            bpy.ops.render.render(write_still=True)
    print("CLIP_OK", clip, len(frames))
