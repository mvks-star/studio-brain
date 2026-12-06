---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/stills.py"
lines: 50
---
> Код из `rstudio-skills/roblox-animation/scripts/stills.py` (2026-12-06, 62ff3a5, 50 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""stills.py - character-relative pose stills for review.
  blender -b <clip>.blend --python stills.py -- <clip> <yawdeg_or_auto> f1 f2 ...
Views per frame: FRONT (camera in front of the torso), SIDE (from the character's right), BACK-3/4 (game-like).
Writes renders/stills_<clip>/<frame>_<view>.png"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.expanduser(r"~/.claude/skills/roblox-animation/scripts")
gd = {}
exec(open(os.path.join(SKILL, "anim_debug.py"), encoding="utf-8").read(), gd)
a = sys.argv[sys.argv.index("--") + 1:]
clip, frames = a[0], [int(x) for x in a[1:]]
sc = bpy.context.scene
out = os.path.join(HERE, "renders", "stills_" + clip)
os.makedirs(out, exist_ok=True)
gd["skin"](gd["PARTS_R6"], "faces")
for o in sc.objects:
    if o.type != "CAMERA" and (o.type != "MESH" or o.name.startswith(gd["HELPERS"])):
        o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
fl = bpy.context.active_object
m = bpy.data.materials.new("fl")
m.diffuse_color = (0.3, 0.3, 0.32, 1)
fl.data.materials.append(m)
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x, sc.render.resolution_y = 360, 400
sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "MATERIAL"
cd = bpy.data.cameras.new("c")
cd.type, cd.ortho_scale = "ORTHO", 7.5
cam = bpy.data.objects.new("c", cd)
sc.collection.objects.link(cam)
sc.camera = cam
arm = bpy.data.objects["Armature"]
for f in frames:
    sc.frame_set(f)
    tb = arm.pose.bones["Torso"]
    M = arm.matrix_world @ tb.matrix
    c = M.translation
    fwd = M.to_3x3() @ Vector((0, 0, -1))   # torso bone local -Z = character front (+Y at rest)
    yaw = math.atan2(fwd.y, fwd.x) if abs(fwd.z) < 0.95 else 0
    tgt = Vector((c.x, c.y, max(1.2, c.z + 0.6)))
    for name, az, el in (("front", 0, 5), ("side", -90, 5), ("game", 180, 25)):
        A = yaw + math.radians(az)
        e = math.radians(el)
        cam.location = tgt + 20 * Vector((math.cos(e) * math.cos(A), math.cos(e) * math.sin(A), math.sin(e)))
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{f:04d}_{name}.png")
        bpy.ops.render.render(write_still=True)
```
