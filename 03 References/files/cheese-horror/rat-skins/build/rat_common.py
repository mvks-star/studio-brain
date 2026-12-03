# Shared helpers for the 4 Christmas rat skins (exec'd by the build scripts).
# Base: Mouse.obj (Roblox Default rat, nose -X, up +Z, tail +X after OBJ import), texture Default1_diff.png (256 px).
import bpy, bmesh, os, math, json
import numpy as np
from mathutils import Vector, Matrix

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in dir() else None


def load_base(W):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=os.path.join(W, "ref", "Mouse.obj"))
    obj = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    obj.name = "Rat"
    # apply the import rotation so world == mesh coords
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(obj.data); bm.free()
    img = bpy.data.images.load(os.path.join(W, "ref", "Default1_diff.png"))
    px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    return obj, px


def sample(px, u, v):
    h, w = px.shape[:2]
    x = np.clip((np.asarray(u) % 1.0) * (w - 1), 0, w - 1)
    y = np.clip((np.asarray(v) % 1.0) * (h - 1), 0, h - 1)
    return px[y.astype(int), x.astype(int), :3]


def classify(rgb):
    """Base texture colour → part name."""
    r, g, b = rgb
    if g > 0.45 and g > r + 0.15 and g > b + 0.1: return "eye"
    if r > 0.5 and g < 0.25 and b < 0.25: return "nose"
    if r > 0.55 and r > g + 0.12: return "pink"      # ears, paws, tail
    if r > 0.85 and g > 0.85 and b > 0.85: return "white"
    if r < 0.12 and g < 0.12 and b < 0.12: return "black"
    return "grey"
