"""
build.py - Horror set for R6 (roblox-animation skill test 2026-12-05).
  blender -b R6IK_horror.blend --python build.py -- loop|cutscene [render] [export]
Writes <clip>.blend, renders/<clip>/..., ../../out/<Name>_R6.fbx, <clip>_dump.txt (Roblox-format keyframes).
"""
import bpy, sys, os, math, json
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.expanduser(r"~/.claude/skills/roblox-animation/scripts")
sys.path.insert(0, HERE)
import importlib, horror_lib as H
importlib.reload(H)
from horror_lib import C, Foot, breath_wave, tremor

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["loop"]
CLIP = args[0]
FPS = 60

g = {}
exec(open(os.path.join(SKILL, "anim_tools.py"), encoding="utf-8").read(), g)
gd = {}
exec(open(os.path.join(SKILL, "anim_debug.py"), encoding="utf-8").read(), gd)


def clampf(v, a):
    return max(-a, min(a, v))


def flinch(t, t0, rise=0.06, decay=0.22):
    """0 before t0, snaps to 1 in `rise` s, eases back over `decay` s (a startle that settles)."""
    dt = t - t0
    if dt <= 0 or dt > rise + 3 * decay:
        return 0.0
    if dt < rise:
        return H.smoother(dt / rise)
    return math.exp(-((dt - rise) / decay) ** 2)


# ============================== LOOP: Survivor_FlashlightScan (4.0 s) ==============================
def spec_loop():
    T = 4.0
    yaw = C([(0, 0), (0.7, 0), (1.05, 24), (1.18, 21.5), (1.75, 22.5), (2.05, 20), (2.4, -26), (2.53, -23),
             (3.15, -24.5), (3.55, -1.5), (3.72, 1), (4.0, 0)], T)
    hyaw = C([(0, 0), (0.55, 0), (0.73, 40), (0.82, 37), (1.25, 35), (1.6, 37), (1.9, 33), (2.08, -41), (2.17, -38),
              (2.6, -36), (3.0, -38), (3.32, -4), (3.45, 2), (3.7, 0), (4.0, 0)], T)
    hdown = C([(0, 5), (0.55, 5), (0.75, 1), (1.6, 3), (1.9, 2), (2.1, -2), (3.0, 1), (3.4, 6), (4.0, 5)], T)
    hroll = C([(0, 0), (0.55, 0), (0.78, -5), (1.7, -3), (1.95, 0), (2.12, 5), (3.1, 3), (3.5, 0), (4.0, 0)], T)
    b = lambda t: breath_wave(t / 1.0)
    fl = lambda t: flinch(t, 2.9)   # one nervous flinch per loop (shoulders up, light jerks)
    S = {
        "yaw": lambda t: 8 + yaw(t),
        "lean": lambda t: 10 - 2.0 * b(t) - 3.0 * fl(t - 0.03),
        "roll": lambda t: -0.12 * yaw(t - 0.1),
        "x": lambda t: -0.005 * yaw(t - 0.1),
        "y": lambda t: 0.0,
        "up": lambda t: 0.035 * b(t) + 0.08 * fl(t),
        "hyaw": hyaw, "hdown": lambda t: hdown(t) - 8 * fl(t - 0.02), "hroll": hroll,
        "zrelR": lambda t: clampf(yaw(t - 0.08) - yaw(t), 20),
        "zrelL": lambda t: clampf(yaw(t - 0.13) - yaw(t), 20),
        "pR": lambda t: 92 + 1.5 * b(t - 0.05) + 10 * fl(t - 0.05) + 0.45 * tremor(t, 8, 0.0),
        "abR": lambda t: 8.0,
        "yinR": lambda t: 6 + 0.35 * tremor(t, 8, 2.0),
        "pL": lambda t: 22 + 1.5 * b(t - 0.08) + 12 * fl(t - 0.07) + 0.45 * tremor(t, 8, 4.0),
        "abL": lambda t: 0.0,
        "yinL": lambda t: 18 + 6 * fl(t - 0.07) + 0.35 * tremor(t, 8, 5.0),
        "footL": Foot((-0.62, 0.30), []), "footR": Foot((0.62, -0.32), []),
        "toeL": lambda t: 8.0, "toeR": lambda t: -6.0,
        "wL": lambda t: 0.0, "wR": lambda t: 0.0,
        "pitchL": lambda t: 0.0, "pitchR": lambda t: 0.0, "outL": lambda t: 0.0, "outR": lambda t: 0.0,
    }
    return "Survivor_FlashlightScan", T, S, True, {}


CLIPS = {"loop": spec_loop}
if os.path.exists(os.path.join(HERE, "cutscene_spec.py")):
    exec(open(os.path.join(HERE, "cutscene_spec.py"), encoding="utf-8").read())


# ============================== Roblox-format dump (for analyze_keyframes.py) ==============================
A = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))      # Blender -> Roblox axes (x, z, -y)
CENTER = {"HumanoidRootPart": (0, 0, 3), "Torso": (0, 0, 3), "Head": (0, 0, 4.5), "Left Arm": (-1.5, 0, 3),
          "Right Arm": (1.5, 0, 3), "Left Leg": (-0.5, 0, 1), "Right Leg": (0.5, 0, 1)}


def cf(x, y, z, *r):
    m = Matrix.Identity(4)
    for i in range(3):
        for j in range(3):
            m[i][j] = r[i * 3 + j]
    m[0][3], m[1][3], m[2][3] = x, y, z
    return m


MOT = {
    "Torso": ("HRP", cf(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0), cf(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    "Head": ("Torso", cf(0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0), cf(0, -0.5, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    "Right Arm": ("Torso", cf(1, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0), cf(-0.5, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0)),
    "Left Arm": ("Torso", cf(-1, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0), cf(0.5, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0)),
    "Right Leg": ("Torso", cf(1, -1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0), cf(0.5, 1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0)),
    "Left Leg": ("Torso", cf(-1, -1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0), cf(-0.5, 1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0)),
}


def roblox_dump(name, first, last, priority, loop, markers, path):
    rig = bpy.data.objects["__Rig"]
    sc = bpy.context.scene
    A4 = A.to_4x4()
    lines = [f"S|ours|1|{name}|{priority}|{'true' if loop else 'false'}"]
    for f in range(first, last + 1):
        sc.frame_set(f)
        W = {}
        for n, c in CENTER.items():
            pb = rig.pose.bones[n]
            Mb = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ Matrix.Translation(c)
            W[n] = A4 @ Mb @ A4.inverted()
        hrp = W["HumanoidRootPart"]
        Wb = {n: hrp.inverted() @ m for n, m in W.items()}
        Wb["HRP"] = Matrix.Identity(4)
        t = (f - first) / FPS
        mk = ",".join(k for k, v in markers.items() if abs(v - t) < 0.5 / FPS)
        lines.append(f"K|{t:.4f}|{mk}")
        for part, (p0, c0, c1) in MOT.items():
            T = c0.inverted() @ Wb[p0].inverted() @ Wb[part] @ c1
            R = T.to_3x3()
            b = math.asin(max(-1, min(1, R[0][2])))
            a = math.atan2(-R[1][2], R[2][2])
            c = math.atan2(-R[0][1], R[0][0])
            lines.append(f"P|{part}|{T[0][3]:.3f} {T[1][3]:.3f} {T[2][3]:.3f}|{math.degrees(a):.2f} {math.degrees(b):.2f} {math.degrees(c):.2f}")
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return path


# ============================== render ==============================
def render(clip, first, last, step, views, target, dist, size=(400, 440), lens=40, extras=None):
    sc = bpy.context.scene
    out = os.path.join(HERE, "renders", clip)
    os.makedirs(out, exist_ok=True)
    gd["skin"](gd["PARTS_R6"], "faces")
    for o in sc.objects:
        if o.type != "CAMERA" and (o.type != "MESH" or o.name.startswith(gd["HELPERS"])) and not o.name.startswith("SET_"):
            o.hide_render = True
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "MATERIAL"
    if sc.world:
        sc.world.color = (0.05, 0.05, 0.06)
    cd = bpy.data.cameras.new("_cam")
    cd.lens = lens
    cam = bpy.data.objects.new("_cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.image_settings.file_format = "PNG"
    for v, (az, el) in views.items():
        for f in range(first, last + 1, step):
            sc.frame_set(f)
            tg = Vector(target(f) if callable(target) else target)
            a, e = math.radians(az(f) if callable(az) else az), math.radians(el)
            cam.location = tg + Vector((dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e)))
            cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(out, f"{v}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    return out


def add_set(objs):
    """SET_ meshes = preview-only scenery (floor, wall, the thing); never exported (export keeps only __Rig)."""
    for name, size, loc, rgb, rotz in objs:
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.active_object
        o.name = name
        o.scale = size
        o.rotation_euler = (0, 0, math.radians(rotz))
        m = bpy.data.materials.new(name + "_m")
        m.diffuse_color = (*rgb, 1)
        o.data.materials.append(m)
    return True


# ============================== main ==============================
name, T, S, loop, markers = CLIPS[CLIP]()
N = int(round(T * FPS))
R = g["Rig"]("R6")
R.fk_legs()
R.start(name, 1, N + 1)
arm = R.arm
H.Baker(arm).bake(S, 1, N + 1, FPS)
H.set_linear(arm)
act = arm.animation_data.action
for k, v in markers.items():
    m = act.pose_markers.new(k)
    m.frame = 1 + int(round(v * FPS))

contacts = {}
for side in ("L", "R"):
    ft = S["foot" + side]
    spans, cur = [], None
    for f in range(1, N + 2):
        t = (f - 1) / FPS
        ok = ft.planted(t) and S["w" + side](t) < 1e-4
        if ok and cur is None:
            cur = f
        if not ok and cur is not None:
            if f - 1 - cur > 2:
                spans.append((cur, f - 1))
            cur = None
    if cur is not None and N + 1 - cur > 2:
        spans.append((cur, N + 1))
    contacts[side] = spans

rep = R.report(contacts=contacts, loop=loop)
rep["joint_gap"] = R.joint_gap(step=3)
soles = {s: [R.sole(s, f).z for f in range(1, N + 2, 3)] for s in ("L", "R")}
rep["sole_z"] = {s: [round(min(v), 3), round(max(v), 3)] for s, v in soles.items()}
rep["contacts"] = contacts

prio = "Idle" if loop else "Action"
dump = roblox_dump(name, 1, N + 1, prio, loop, markers, os.path.join(HERE, f"{CLIP}_dump.txt"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, f"{CLIP}.blend"))

if "export" in args:
    fbx = os.path.normpath(os.path.join(HERE, "..", "..", "out", f"{name}_R6.fbx"))
    rep["export"] = R.export(fbx)
    rep["verify"] = R.verify_fbx(fbx)

if "chart" in args:
    rep["chart"] = R.spacing_chart(os.path.join(HERE, f"{CLIP}_spacing.png"), view="front" if loop else "side")

json.dump(rep, open(os.path.join(HERE, f"{CLIP}_report.json"), "w"), indent=1, default=str)
print("REPORT", json.dumps(rep, default=str))

if "render" in args:
    RENDER = globals().get("RENDER_" + CLIP)
    if RENDER:
        RENDER()
    else:
        add_set([("SET_floor", (14, 14, 0.1), (0, 0, -0.05), (0.25, 0.25, 0.27), 0)])
        render(CLIP, 1, N + 1, 2, {"quarter": (55, 12), "side": (0, 6)}, (0, 0, 2.6), 13)
