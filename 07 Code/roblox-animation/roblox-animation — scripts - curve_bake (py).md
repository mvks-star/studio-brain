---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/curve_bake.py"
lines: 219
---
> Код из `rstudio-skills/roblox-animation/scripts/curve_bake.py` (2026-12-06, 62ff3a5, 219 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""
curve_bake.py (roblox-animation skill) - pose-to-pose curve engine + per-frame bake for R6IK with rigid FK legs solved
to planted feet (first used: Survivor horror set 2026-12-05, studio-brain work/horror_2026-12-05/build.py = full example).
Runs inside Blender (background). Used by build.py.

Channels (all functions of t in seconds):
  torso: x, y (world offsets, studs), up, yaw (+ = turn left), lean (+ = forward), roll (+ = top to the right)
  head:  yaw (WORLD, + left), down (+ = look down), roll
  armL/armR: p (forward pitch), ab (raise sideways), yin (swing inward), zrel (common drag, world Z in torso frame)
  legs: per side: foot track -> plant/step solve, or FK (pitch_w, out) with blend weight w (0 plant, 1 FK)
"""
import bpy
import math
from mathutils import Matrix, Vector, Quaternion

D = math.radians


def Rx(d):
    return Matrix.Rotation(D(d), 3, "X")


def Ry(d):
    return Matrix.Rotation(D(d), 3, "Y")


def Rz(d):
    return Matrix.Rotation(D(d), 3, "Z")


# ---------------- curves ----------------
class Curve:
    """Monotone cubic (PCHIP) through keys: no overshoot, flat at extremes (natural ease), continuous velocity.
    Overshoot/settle must be written as keys. period -> wraps (loop)."""

    def __init__(self, keys, period=None):
        ks = sorted((float(t), float(v)) for t, v in keys)
        self.period = period
        if period:
            core = ks[:-1] if abs(ks[-1][0] - period) < 1e-9 else ks
            ks = [(t - period, v) for t, v in core[-3:]] + core + [(t + period, v) for t, v in core[:4]]
        self.x = [k[0] for k in ks]
        self.y = [k[1] for k in ks]
        n = len(ks)
        self.d = [0.0] * n
        if n > 1:
            h = [self.x[i + 1] - self.x[i] for i in range(n - 1)]
            dl = [(self.y[i + 1] - self.y[i]) / h[i] if h[i] > 0 else 0 for i in range(n - 1)]
            for i in range(1, n - 1):
                if dl[i - 1] * dl[i] <= 0:
                    self.d[i] = 0.0
                else:
                    w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                    self.d[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])

    def __call__(self, t):
        if self.period:
            t = t % self.period
        x, y, d = self.x, self.y, self.d
        if len(x) == 1 or t <= x[0]:
            return y[0]
        if t >= x[-1]:
            return y[-1]
        lo, hi = 0, len(x) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if x[m] <= t:
                lo = m
            else:
                hi = m
        h = x[hi] - x[lo]
        s = (t - x[lo]) / h
        h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
        return h00 * y[lo] + h10 * h * d[lo] + h01 * y[hi] + h11 * h * d[hi]


def const(v):
    return lambda t: v


def C(keys, period=None):
    if isinstance(keys, (int, float)):
        return const(float(keys))
    return Curve(keys, period)


def breath_wave(phase):
    """Scared breath: quick inhale (35 %), slower exhale. -1 (empty) .. +1 (full). phase in cycles."""
    ph = phase % 1.0
    if ph < 0.35:
        return -math.cos(math.pi * ph / 0.35)
    return math.cos(math.pi * (ph - 0.35) / 0.65)


def tremor(t, hz=8.0, seed=0.0):
    return math.sin(2 * math.pi * hz * t + seed) + 0.5 * math.sin(2 * math.pi * (hz * 1.5) * t + 1.3 + seed)


def smoother(s):
    s = min(1.0, max(0.0, s))
    return s * s * s * (s * (s * 6 - 15) + 10)


class Foot:
    """Planted positions + steps. steps = [(t0, t1, (x, y), lift)], start = (x, y). Returns (x, y, lift_add)."""

    def __init__(self, start, steps):
        self.start = start
        self.steps = sorted(steps)

    def __call__(self, t):
        pos = self.start
        for t0, t1, dst, lift in self.steps:
            if t < t0:
                return (pos[0], pos[1], 0.0)
            if t <= t1:
                s = (t - t0) / (t1 - t0)
                e = smoother(s)
                return (pos[0] + (dst[0] - pos[0]) * e, pos[1] + (dst[1] - pos[1]) * e, lift * math.sin(math.pi * s))
            pos = dst
        return (pos[0], pos[1], 0.0)

    def planted(self, t):
        return all(not (t0 < t < t1) for t0, t1, _, _ in self.steps)


# ---------------- rig bake ----------------
LEG_O = {"L": Vector((0.5, 0.0, -2.0)), "R": Vector((-0.5, 0.0, -2.0))}   # pivot -> sole centre (rest)


class Baker:
    def __init__(self, arm):
        self.arm = arm
        pb = arm.pose.bones
        self.M = {n: pb[n].bone.matrix_local.to_3x3() for n in ("Torso", "Head", "LeftUpperArm", "RightUpperArm", "LegFK.L", "LegFK.R")}
        self.prevq = {}
        self.log = []

    def rot(self, name, Rlocal, frame):
        pb = self.arm.pose.bones[name]
        M = self.M[name]
        pb.rotation_mode = "QUATERNION"
        q = (M.inverted() @ Rlocal @ M).to_quaternion()
        if name in self.prevq:
            q.make_compatible(self.prevq[name])
        self.prevq[name] = q.copy()
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=frame, group=name)

    def bake(self, S, first, last, fps=60):
        """S = spec dict of channel functions. Keys every frame (etalon: baked 60 fps, Linear)."""
        arm, sc = self.arm, bpy.context.scene
        tb = arm.pose.bones["Torso"]
        for f in range(first, last + 1):
            t = (f - first) / fps
            sc.frame_set(f)
            yaw, lean, roll = S["yaw"](t), S["lean"](t), S["roll"](t)
            Rt = Rz(yaw) @ Ry(roll) @ Rx(-lean)
            self.rot("Torso", Rt, f)
            w = Vector((S["x"](t), S["y"](t), S["up"](t)))
            tb.location = self.M["Torso"].inverted() @ w
            tb.keyframe_insert("location", frame=f, group="Torso")
            # head: world rotation (does not inherit the torso); Rx(-down) tips the face (+Y) down
            Rh = Rz(S["hyaw"](t)) @ Ry(S["hroll"](t)) @ Rx(-S["hdown"](t))
            self.rot("Head", Rh, f)
            for side, bone, sgn in (("L", "LeftUpperArm", -1), ("R", "RightUpperArm", 1)):
                zrel = S.get("zrel" + side, S.get("zrel", lambda _t: 0.0))(t)
                p, ab, yin = S["p" + side](t), S["ab" + side](t), S["yin" + side](t)
                Ra = Rz(zrel) @ Rz(sgn * yin) @ Ry(-sgn * ab) @ Rx(p)
                self.rot(bone, Ra, f)
            bpy.context.view_layer.update()
            for side, sx in (("L", -1), ("R", 1)):
                P = arm.matrix_world @ arm.pose.bones[f"LegFK.{side}"].head
                o = LEG_O[side]
                L = o.length
                B = Rz(yaw + S["toe" + side](t))
                fx, fy, lift = S["foot" + side](t)
                # plant: exact horizontal sole position, height emerges from the torso height
                uxy = Vector(((fx - P.x) / L, (fy - P.y) / L))
                m = uxy.length
                if m > 0.995:
                    uxy *= 0.995 / m
                    m = 0.995
                uz = -math.sqrt(1 - m * m)
                z_e = P.z + L * uz
                if lift > 1e-4:   # step: raise the sole by `lift` above the emergent height (continuous at both ends)
                    uz2 = max(-1.0, min(-0.05, (z_e + lift - P.z) / L))
                    r = math.sqrt(1 - uz2 * uz2)
                    uxy = uxy.normalized() * r if uxy.length > 1e-6 else Vector((0, r))
                    uz = uz2
                u = Vector((uxy.x, uxy.y, uz))
                v = (B @ o).normalized()
                Rplant = v.rotation_difference(u).to_matrix() @ B
                wfk = S["w" + side](t)
                if wfk > 1e-4:
                    Rfk = Rz(yaw + S["toe" + side](t)) @ Ry(-sx * S["out" + side](t)) @ Rx(S["pitch" + side](t))
                    q = Rplant.to_quaternion().slerp(Rfk.to_quaternion(), wfk)
                    Rw = q.to_matrix()
                else:
                    Rw = Rplant
                self.rot(f"LegFK.{side}", Rt.inverted() @ Rw, f)
        return True


def set_linear(arm):
    act = arm.animation_data.action
    fcs = []
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])) > 0:
        fcs = list(act.fcurves)
    else:
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    fcs.extend(bag.fcurves)
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    return len(fcs)
```
