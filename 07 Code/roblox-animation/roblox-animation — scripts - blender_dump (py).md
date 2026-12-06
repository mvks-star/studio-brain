---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/blender_dump.py"
lines: 72
---
> Код из `rstudio-skills/roblox-animation/scripts/blender_dump.py` (2026-12-06, 62ff3a5, 72 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""
blender_dump.py (roblox-animation skill) - runs INSIDE Blender. Writes our R6 clip (the __Rig bones of the R6IK work
copy) in the exact line format of dump_keyframes.luau, so analyze_keyframes.py / keyframe_deep.py measure OUR clip the
same way they measured the etalon (the etalon gate, SKILL.md section 6). Conversion: Blender (x, y, z) -> Roblox
(x, z, -y), part centres from the rest pose, Motor6D Transform = C0^-1 W0^-1 W1 C1 with the standard R6 C0/C1.

    g = {}; exec(open(r"<skill>/scripts/blender_dump.py", encoding="utf-8").read(), g)
    g["roblox_dump"]("MyClip", 1, 241, "Idle", True, {"Hit": 0.25}, r"<work>/myclip_dump.txt")

Then (no system Python needed - Blender ships one with numpy; OpenCV is stubbed, metrics only):
    "<blender>/5.3/python/bin/python.exe" analyze_keyframes.py myclip_dump.txt <out>   (with cv2_stub/ on PYTHONPATH
    or copied next to the analyser) ; keyframe_deep.py myclip_dump.txt <out>
Note: analyze_keyframes.py writes metrics.json into <out>; copy the analysers into the work folder first.
"""
import bpy, math
from mathutils import Matrix
FPS = 60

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
```
