---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/pose_from_video.py"
lines: 314
---
> Код из `rstudio-skills/roblox-animation/scripts/pose_from_video.py` (2026-12-06, 62ff3a5, 314 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""
pose_from_video.py (roblox-animation skill) - fit an R6 pose to every frame of a reference video by render-and-compare.
Runs in HEADLESS Blender on a COPY of the R6IK rig:

    blender --background <R6IK copy>.blend --python pose_from_video.py -- <job.json>

job.json:
  {"refdir": ".../ref", "views": ["front", "side"], "frames": [0, 1, ...], "w": 192, "h": 204,
   "mode": "calib" | "solve", "out": ".../result.json", "init": ".../result.json" (optional, previous result),
   "guess": {"<frame>": {param: value}} (optional), "calib_frames": [0, 9, 19, 28]}
Ref images: <refdir>/<view>_<frame:03d>.png (crops of the reference clip, same size w x h).

How it works:
- Legs become FK: a LegFK bone at the Roblox hip pivot carries each rigid leg block (no IK, no foot fitting).
- Our rig is skinned with the reference's colours: faces along X green, along Y red, along Z cyan, head light grey.
- Both images are reduced to labels (red/green/cyan/head/background by hue, robust to shading); loss = share of
  mismatching labels inside the union of non-background pixels, summed over the views.
- Pose params (degrees / studs), all as rotations about WORLD axes in the bone's rest frame (no local-axis guessing):
  lean (forward +), yaw (turn left +), roll (top to the right +), up, fwd, side (torso move),
  legL_p / legR_p (forward +), legL_o / legR_o (outward +), armL_p / armR_p (forward +), armL_o / armR_o (outward +),
  head_p (extra head pitch, forward +). The head follows the torso rotation (R6 neck).
- Camera params per view: az, el (deg), dist (studs), lens (mm), tz (target height), sx, sy (lens shift).
- mode calib: alternate camera fit / pose fit on calib_frames. mode solve: per frame coordinate descent starting from
  the previous frame (temporal coherence). Writes params + loss per frame.
"""
import bpy
import json
import math
import os
import sys
import time
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
JOB = json.load(open(argv[0], encoding="utf-8"))
W, H = JOB.get("w", 192), JOB.get("h", 204)
VIEWS = JOB.get("views", ["front", "side"])
sc = bpy.context.scene
arm = bpy.data.objects["Armature"]
PARTS = ["Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
TMP = os.path.join(os.path.dirname(JOB["out"]), "_tmp")
os.makedirs(TMP, exist_ok=True)

POSE_KEYS = ["lean", "yaw", "roll", "up", "fwd", "side", "legL_p", "legL_o", "legR_p", "legR_o",
             "armL_p", "armL_o", "armR_p", "armR_o", "head_p"]
LIN = {"up", "fwd", "side"}
CAM_KEYS = ["az", "el", "dist", "lens", "tz", "sx", "sy"]
CAM_SCALE = {"az": 1.0, "el": 0.5, "dist": 0.4, "lens": 2.0, "tz": 0.05, "sx": 0.01, "sy": 0.01}


def R(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


# ---------- rig setup ----------
def setup():
    for o in sc.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for side, sx, leg in (("L", -1, "Bone.001_L.002"), ("R", 1, "Bone.001_R.002")):
        if f"LegFK.{side}" in eb:
            continue
        b = eb.new(f"LegFK.{side}")
        b.head = (sx * 1.0, 0, 2.0)
        b.tail = (sx * 1.0, 0, 0.0)
        b.roll = 0
        b.parent = eb["Torso"]
        b.use_deform = False
        eb[leg].parent = b
        eb[leg].use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    # reference colours by rest-pose face axis
    def mat(name, rgb):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    mg, mr, mb, mh = mat("FIT_g", (0.05, 0.6, 0.15)), mat("FIT_r", (0.7, 0.04, 0.04)), mat("FIT_b", (0.05, 0.55, 0.75)), mat("FIT_h", (0.8, 0.8, 0.78))
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    for name in PARTS:
        o = bpy.data.objects[name]
        me = o.data
        me.materials.clear()
        if name == "Head":
            me.materials.append(mh)
            for p in me.polygons:
                p.material_index = 0
            continue
        for m in (mg, mr, mb):
            me.materials.append(m)
        mw = o.matrix_world.to_3x3()
        for p in me.polygons:
            n = (mw @ p.normal).normalized()
            p.material_index = max(range(3), key=lambda i: abs(n[i]))
    arm.data.pose_position = "POSE"
    for o in sc.objects:
        if o.type == "MESH" and o.name not in PARTS:
            o.hide_render = True
        if o.type in ("LIGHT", "CAMERA") and not o.name.startswith("FIT_cam"):
            o.hide_render = True
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.render_aa = "OFF"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.image_settings.file_format = "PNG"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("W")
    sc.world.color = (0, 0, 0)
    sc.render.film_transparent = False


CAMS = {}


def make_cam(view):
    cd = bpy.data.cameras.new("FIT_cam_" + view)
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24
    co = bpy.data.objects.new("FIT_cam_" + view, cd)
    sc.collection.objects.link(co)
    CAMS[view] = co


def set_cam(view, c):
    co = CAMS[view]
    t = Vector((0, 0, c["tz"]))
    a, e = math.radians(c["az"]), math.radians(c["el"])
    co.location = t + c["dist"] * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    co.data.lens = c["lens"]
    co.data.shift_x, co.data.shift_y = c["sx"], c["sy"]


# ---------- pose ----------
def rotw(name, Rw):
    pb = arm.pose.bones[name]
    M = pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion = (M.inverted() @ Rw @ M).to_quaternion()


def apply_pose(p):
    Rt = R("Z", p["yaw"]) @ R("Y", p["roll"]) @ R("X", -p["lean"])
    rotw("Torso", Rt)
    arm.pose.bones["Torso"].location = (p["side"], p["up"], -p["fwd"])
    rotw("Head", Rt @ R("X", -p["head_p"]))
    rotw("LegFK.L", R("Y", p["legL_o"]) @ R("X", p["legL_p"]))
    rotw("LegFK.R", R("Y", -p["legR_o"]) @ R("X", p["legR_p"]))
    rotw("LeftUpperArm", R("Y", p["armL_o"]) @ R("X", p["armL_p"]))
    rotw("RightUpperArm", R("Y", -p["armR_o"]) @ R("X", p["armR_p"]))
    bpy.context.view_layer.update()


# ---------- images ----------
def to_labels(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn + 1e-6
    sat = d / (mx + 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    lab = np.zeros(r.shape, np.int8)
    fg = (sat > 0.35) & (mx > 0.12)
    lab[fg & ((h < 0.06) | (h > 0.92))] = 1
    lab[fg & (h > 0.2) & (h < 0.46)] = 2
    lab[fg & (h >= 0.46) & (h < 0.72)] = 3
    lab[(sat < 0.18) & (mx > 0.62)] = 4
    return lab


_IMG = {}


def load_rgb(path):
    img = _IMG.get(path)
    if img is None:
        img = bpy.data.images.load(path, check_existing=False)
        _IMG[path] = img
    else:
        img.reload()
    a = np.empty(len(img.pixels), np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)[..., :3]


REF = {}


def ref_labels(view, f):
    k = (view, f)
    if k not in REF:
        REF[k] = to_labels(load_rgb(os.path.join(JOB["refdir"], f"{view}_{f:03d}.png")))
    return REF[k]


def render_labels(view):
    sc.camera = CAMS[view]
    p = os.path.join(TMP, f"r_{view}.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    return to_labels(load_rgb(p))


def loss_view(view, f):
    a, b = render_labels(view), ref_labels(view, f)
    u = (a > 0) | (b > 0)
    return float(((a != b) & u).sum()) / max(1, int(u.sum()))


EVALS = [0]


def pose_loss(p, f):
    apply_pose(p)
    EVALS[0] += 1
    return sum(loss_view(v, f) for v in VIEWS)


def descend(params, keys, fn, steps, scale, passes=3):
    best = fn(params)
    for st in steps:
        for _ in range(passes):
            improved = False
            for k in keys:
                for sgn in (1, -1):
                    q = dict(params)
                    q[k] = q[k] + sgn * st * scale(k)
                    v = fn(q)
                    if v < best - 1e-5:
                        best, params, improved = v, q, True
                        break
            if not improved:
                break
    return params, best


def pscale(k):
    return 0.025 if k in LIN else 1.0


DEFAULT_POSE = {k: 0.0 for k in POSE_KEYS}
DEFAULT_CAM = {
    "front": {"az": 90, "el": 8, "dist": 11, "lens": 50, "tz": 2.7, "sx": 0, "sy": 0},
    "side": {"az": 0, "el": 8, "dist": 11, "lens": 50, "tz": 2.7, "sx": 0, "sy": 0},
}


def main():
    t0 = time.time()
    setup()
    for v in VIEWS:
        make_cam(v)
    prev = json.load(open(JOB["init"], encoding="utf-8")) if JOB.get("init") and os.path.exists(JOB["init"]) else {}
    cams = prev.get("cams", DEFAULT_CAM)
    poses = {int(k): v for k, v in prev.get("poses", {}).items()}
    for k, v in JOB.get("guess", {}).items():
        base = dict(DEFAULT_POSE)
        base.update(v)
        poses.setdefault(int(k), base)
    for v in VIEWS:
        set_cam(v, cams[v])
    log = []
    if JOB["mode"] == "calib":
        fr = JOB["calib_frames"]
        for rnd in range(JOB.get("rounds", 2)):
            for v in VIEWS:
                def cam_loss(c, v=v):
                    set_cam(v, c)
                    s = 0.0
                    for f in fr:
                        apply_pose(poses[f])
                        s += loss_view(v, f)
                    return s
                cams[v], lv = descend(cams[v], CAM_KEYS, cam_loss, [8, 4, 2, 1], lambda k: CAM_SCALE[k], passes=2)
                set_cam(v, cams[v])
                log.append({"round": rnd, "cam": v, "loss": round(lv, 4)})
            for f in fr:
                poses[f], lp = descend(poses[f], POSE_KEYS, lambda p, f=f: pose_loss(p, f), [8, 4, 2, 1], pscale, passes=2)
                log.append({"round": rnd, "frame": f, "loss": round(lp, 4)})
            json.dump({"cams": cams, "poses": poses, "log": log, "evals": EVALS[0], "sec": round(time.time() - t0, 1)},
                      open(JOB["out"], "w", encoding="utf-8"), indent=1)
    else:
        last = None
        losses = {}
        for f in JOB["frames"]:
            start = dict(poses.get(f) or last or DEFAULT_POSE)
            if last and f not in poses:
                start = dict(last)
            p, lp = descend(start, POSE_KEYS, lambda q, f=f: pose_loss(q, f), JOB.get("steps", [6, 3, 1.5]), pscale,
                            passes=JOB.get("passes", 2))
            poses[f], last, losses[f] = p, p, round(lp, 4)
            json.dump({"cams": cams, "poses": poses, "loss": losses, "evals": EVALS[0], "sec": round(time.time() - t0, 1)},
                      open(JOB["out"], "w", encoding="utf-8"), indent=1)
    if JOB.get("dump"):
        os.makedirs(JOB["dump"], exist_ok=True)
        for f in sorted(poses):
            apply_pose(poses[f])
            for v in VIEWS:
                sc.camera = CAMS[v]
                sc.render.filepath = os.path.join(JOB["dump"], f"{v}_{f:03d}.png")
                bpy.ops.render.render(write_still=True)


main()
```
