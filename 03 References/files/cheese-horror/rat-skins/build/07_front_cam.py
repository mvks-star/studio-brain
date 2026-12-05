# Replicate gate camera: the fixed front ortho view registered to ref/tt_santa_front.png (200x235).
# Set once on the v4 Santa (E1, 2026-12-05): ref silhouette bbox (11,8)-(139,231) = render bbox within 2 px.
# Never refit this camera between rounds, otherwise size errors stop counting.
# Usage: blender --background <RatSkin_X.blend> --python build/07_front_cam.py -- <out.png>
import bpy, sys, math
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
cam = sc.camera
cam.data.type = "ORTHO"; cam.data.ortho_scale = 7.303
cam.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
cam.location = (-17.25, 106.53, 7.24)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 200, 235, 100
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("FRONTCAM", out)
