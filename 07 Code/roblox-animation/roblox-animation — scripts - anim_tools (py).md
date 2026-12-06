---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/anim_tools.py"
lines: 882
---
> Код из `rstudio-skills/roblox-animation/scripts/anim_tools.py` (2026-12-06, 62ff3a5, 882 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""
anim_tools.py (roblox-animation skill) - runs INSIDE Blender (MCP or background). Posing, IK/FK, loops, checks,
bake and FBX export for our two rigs. Load it like anim_debug.py:

    g = {}; exec(open(r"<skill>/scripts/anim_tools.py", encoding="utf-8").read(), g)
    R = g["Rig"]("R15")                      # or "R6"; the rig .blend must be open (work on a COPY, never the vault file)
    R.start("Run", 1, 41)                    # new action, 60 fps, frame range
    R.ik("leg", "L", True)                   # R15 only: IK/FK per limb, keyed (R6 legs are always IK, arms aim at grips)
    R.pose(1, {"TORSO": {"loc": (0, 0, -0.2), "rot": (8, 0, 0)}, "IK_LEG.L": {"loc": (0, -0.9, 0)}})
    R.mirror_pose(11, src_frame=1)           # same pose, sides swapped (passing/contact of the other leg)
    R.close_loop()                           # last frame = first frame
    R.report(contacts={"L": [(1, 9)], "R": [(21, 29)]})   # gates: foot slide, loop pop, root, names, fps
    R.export(r"<vault>/03 References/files/animations/out/Run_R15.fbx")   # bake Roblox bones -> FBX

Units: 1 Blender unit = 1 stud (R6 torso 2x2x1). Rotations in degrees, local XYZ euler of the pose bone
(quaternion bones are converted). Our rigs face +Y (front), up = +Z, character left = -X, right = +X.
"""
import bpy
import math
import os
from mathutils import Euler, Vector

# ---------- loop-safe motion helpers (t = 0..1 over the cycle; all periodic, so loops never pop) ----------
def impact(t, t0, decay=0.08, period=0.12):
    """Damped jolt after an event at t0 (foot plant, hit): 0 before, kicks to ~1 at period/4, rings out with `decay`.
    Multiply by the amplitude (deg / studs). Shift t0 by 0.02-0.06 for parts further from the hit (head, arms) =
    overlap; heavier parts: bigger amplitude, longer decay. This is what makes a step feel HEAVY on rigid R6 legs."""
    dt = (t - t0) % 1.0
    return math.exp(-dt / decay) * math.sin(2 * math.pi * dt / period)


def tremor(t, amp=1.0, harmonic=13, seed=0.0):
    """Fast shaking (~8 Hz on a 1.6 s cycle with harmonic 13): two detuned integer harmonics, loop-safe."""
    return amp * (math.sin(2 * math.pi * harmonic * t + seed) + 0.5 * math.sin(2 * math.pi * (harmonic + 4) * t + 1.3 + seed))


def twitch(t, t0, width=0.04):
    """A single sharp jerk at t0 (0 -> 1 -> 0 within `width`), for chaos: head snaps, arm spasms. Loop-safe."""
    dt = ((t - t0 + 0.5) % 1.0) - 0.5
    return math.exp(-(dt / width) ** 2)


def wobble(t, seed=1.0, amp=1.0):
    """Slow irregular drift (sum of integer harmonics with odd phases) - breaks robotic symmetry."""
    return amp * (0.6 * math.sin(2 * math.pi * 1 * t + seed) + 0.3 * math.sin(2 * math.pi * 3 * t + 2.1 * seed)
                  + 0.2 * math.sin(2 * math.pi * 5 * t + 0.7 * seed))


ROBLOX = {
    "R6": ["HumanoidRootPart", "Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg"],
    "R15": ["HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand",
            "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
            "RightUpperLeg", "RightLowerLeg", "RightFoot"],
}

SPEC = {
    "R6": {
        "ctrl": "Armature", "export": "__Rig", "root": "MasterControl", "torso": "Torso", "head": "Head",
        "feet": {"L": "LeftLeg-IKTarget", "R": "RightLeg-IKTarget"},
        "grips": {"L": "Agarre1", "R": "Agarre2"}, "look": "seguir",
        "foot_parts": {"L": "Left Leg", "R": "Right Leg"},
        "controls": ["MasterControl", "Torso", "Head", "LeftLeg-IKTarget", "RightLeg-IKTarget", "LeftUpperArm",
                     "RightUpperArm", "Agarre1", "Agarre2", "seguir"],
    },
    "R15": {
        "ctrl": "Roblox_R15", "export": "Roblox_R15", "root": "ROOT", "torso": "TORSO", "head": "HEAD",
        "feet": {"L": "IK_LEG.L", "R": "IK_LEG.R"}, "hands": {"L": "IK_Hand.L", "R": "IK_Hand.R"},
        "poles": {"leg.L": "POLE_LEG.L", "leg.R": "POLE_LEG.R", "arm.L": "POLE_ARM.L", "arm.R": "POLE_ARM.R"},
        "props": "PROPERTIES", "foot_parts": {"L": "LeftFoot", "R": "RightFoot"},
        "controls": ["ROOT", "TORSO", "UpTorso", "HEAD", "IK_LEG.L", "IK_LEG.R", "FOOT_ROLL.L", "FOOT_ROLL.R",
                     "POLE_LEG.L", "POLE_LEG.R", "IK_Hand.L", "IK_Hand.R", "POLE_ARM.L", "POLE_ARM.R",
                     "FK_UpperArm.L", "FK_LowerArm.L", "FK_Hand.L", "FK_UpperArm.R", "FK_LowerArm.R", "FK_Hand.R",
                     "FK_UpperLeg.L", "FK_LowerLeg.L", "FK_Foot.L", "FK_UpperLeg.R", "FK_LowerLeg.R", "FK_Foot.R"],
    },
}


def _swap(name):
    for a, b in ((".L", ".R"), ("Left", "Right"), ("Agarre1", "Agarre2")):
        if a in name:
            return name.replace(a, b)
        if b in name:
            return name.replace(b, a)
    return name


class Rig:
    def __init__(self, kind):
        if kind not in SPEC:
            raise ValueError("kind must be R6 or R15")
        self.kind = kind
        self.s = SPEC[kind]
        self.arm = bpy.data.objects.get(self.s["ctrl"])
        if not self.arm:
            raise RuntimeError(f"{self.s['ctrl']} not found - open the {kind} rig copy first")
        self.sc = bpy.context.scene
        self.first, self.last = self.sc.frame_start, self.sc.frame_end
        act = self.arm.animation_data.action if self.arm.animation_data else None
        self.name = act.name.rsplit("_", 1)[0] if act else "Anim"

    # ---------- setup ----------
    def start(self, name, first=1, last=61, fps=60):
        self.sc.render.fps, self.sc.render.fps_base = fps, 1
        self.sc.frame_start, self.sc.frame_end = first, last
        ad = self.arm.animation_data or self.arm.animation_data_create()
        ad.action = bpy.data.actions.new(f"{name}_{self.kind}")
        for pb in self.arm.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
            pb.scale = (1, 1, 1)
        self.name, self.first, self.last = name, first, last
        return ad.action.name

    def ik(self, limb, side, on=True, frame=None):
        """R15: switch a limb IK (True) / FK (False) and key the switch. limb 'arm'|'leg', side 'L'|'R'."""
        if self.kind != "R15":
            return
        props = self.arm.pose.bones[self.s["props"]]
        key = f"{limb.upper()}_IK_FK.{side}"
        props[key] = 1.0 if on else 0.0
        props.keyframe_insert(f'["{key}"]', frame=frame or self.sc.frame_current, group="PROPERTIES")

    def ik_parent(self, limb, side, value, frame=None):
        """R15: what the IK target follows (0 = ROOT, other values per rig UI). Keyed."""
        if self.kind != "R15":
            return
        props = self.arm.pose.bones[self.s["props"]]
        key = f"{limb.upper()}_IK_PARENT.{side}"
        props[key] = value
        props.keyframe_insert(f'["{key}"]', frame=frame or self.sc.frame_current, group="PROPERTIES")

    def r6_rigid_legs(self):
        """R6 only, on the WORK COPY: make each leg a rigid block on the Roblox hip pivot that swings (pitch) toward its
        IK target - real R6 IK. The rig's own 2-bone knee chain shifts the leg block off the hip when it bends
        (gap up to 1 stud = detached leg in game). Adds LegAim.L/R (head = Roblox Hip pivot (+-1, 0, 2), parent Torso,
        Damped Track to FootAim.L/R = a point 0.5 outward of the foot target, so the sole centre lands on the target)
        and re-parents the leg block bone to it. Idempotent."""
        if self.kind != "R6":
            return
        arm = self.arm
        if "LegAim.L" in arm.data.bones:
            return
        for o in self.sc.objects:
            o.select_set(False)
        bpy.context.view_layer.objects.active = arm
        arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        eb = arm.data.edit_bones
        for side, sx, leg, tgt in (("L", -1, "Bone.001_L.002", "LeftLeg-IKTarget"), ("R", 1, "Bone.001_R.002", "RightLeg-IKTarget")):
            b = eb.new(f"LegAim.{side}")
            b.head = (sx * 1.0, 0, 2.0)
            b.tail = (sx * 1.0, 0, 0.0)
            b.roll = 0
            b.parent = eb["Torso"]
            b.use_deform = False
            eb[leg].parent = b
            eb[leg].use_connect = False
            h = eb.new(f"FootAim.{side}")
            t = eb[tgt].head.copy()
            h.head = (t.x + sx * 0.5, t.y, t.z)
            h.tail = (t.x + sx * 0.5, t.y, t.z + 0.3)
            h.parent = eb[tgt]
            h.use_deform = False
        bpy.ops.object.mode_set(mode="POSE")
        for side in ("L", "R"):
            c = arm.pose.bones[f"LegAim.{side}"].constraints.new("DAMPED_TRACK")
            c.target, c.subtarget = arm, f"FootAim.{side}"
            c.track_axis = "TRACK_Y"
        bpy.ops.object.mode_set(mode="OBJECT")

    # ---------- posing ----------
    def _set(self, pb, rot=None, loc=None):
        if rot is not None:
            e = Euler([math.radians(v) for v in rot], "XYZ")
            if pb.rotation_mode == "QUATERNION":
                pb.rotation_quaternion = e.to_quaternion()
            elif pb.rotation_mode == "AXIS_ANGLE":
                q = e.to_quaternion()
                ax, ang = q.to_axis_angle()
                pb.rotation_axis_angle = (ang, *ax)
            else:
                pb.rotation_euler = e.to_matrix().to_euler(pb.rotation_mode)
        if loc is not None:
            pb.location = loc

    def _key(self, pb, frame, interp):
        path = {"QUATERNION": "rotation_quaternion", "AXIS_ANGLE": "rotation_axis_angle"}.get(pb.rotation_mode, "rotation_euler")
        for p in ("location", path):
            pb.keyframe_insert(p, frame=frame, group=pb.name)
        if interp:
            self._interp(pb.name, frame, interp)

    def _fcurves(self):
        act = self.arm.animation_data.action
        if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])) > 0:
            return list(act.fcurves)
        out = []
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    out.extend(bag.fcurves)
        return out

    def _interp(self, bone, frame, interp):
        for fc in self._fcurves():
            if f'"{bone}"' in fc.data_path:
                for k in fc.keyframe_points:
                    if abs(k.co.x - frame) < 0.01:
                        k.interpolation = interp

    def pose(self, frame, spec, interp=None):
        """spec = {bone: {"rot": (x, y, z) deg, "loc": (x, y, z) studs}}. Bones not in spec keep their value and are
        keyed too only if listed. interp: None (Bezier auto), 'CONSTANT' (holds / planted IK feet), 'LINEAR'."""
        self.sc.frame_set(frame)
        for bone, v in spec.items():
            pb = self.arm.pose.bones.get(bone)
            if not pb:
                print(f"[anim_tools] warn: no bone {bone}")
                continue
            self._set(pb, v.get("rot"), v.get("loc"))
            self._key(pb, frame, interp)

    def key_all(self, frame, interp=None):
        """Key every control at its current value (use on extremes so in-betweens cannot drift)."""
        self.sc.frame_set(frame)
        for b in self.s["controls"]:
            pb = self.arm.pose.bones.get(b)
            if pb:
                self._key(pb, frame, interp)

    def read(self, frame):
        """Current control values at a frame: {bone: {"rot": deg XYZ, "loc": studs}}."""
        self.sc.frame_set(frame)
        out = {}
        for b in self.s["controls"]:
            pb = self.arm.pose.bones.get(b)
            if pb:
                out[b] = {"rot": [round(math.degrees(x), 2) for x in pb.matrix_basis.to_euler("XYZ")],
                          "loc": [round(x, 4) for x in pb.location]}
        return out

    def mirror_pose(self, frame, src_frame):
        """Key at `frame` the pose of `src_frame` with left/right swapped (rot y,z and loc x negated)."""
        src = self.read(src_frame)
        spec = {}
        for b, v in src.items():
            rx, ry, rz = v["rot"]
            lx, ly, lz = v["loc"]
            spec[_swap(b)] = {"rot": (rx, -ry, -rz), "loc": (-lx, ly, lz)}
        self.pose(frame, spec)

    def plant(self, side, f0, f1, world=None):
        """Plant a foot (IK target) on the ground from f0 to f1: same location keys, CONSTANT between them.
        Planted feet are what makes a cycle read as weight - check with report(contacts=...)."""
        b = self.s["feet"][side]
        pb = self.arm.pose.bones[b]
        self.sc.frame_set(f0)
        loc = tuple(pb.location) if world is None else world
        for f in (f0, f1):
            self.pose(f, {b: {"loc": loc}})
        self._interp(b, f0, "CONSTANT")

    def walk_cycle(self, name, frames, stride=0.5, contact=(0.6, 0.6), lift=(0.4, 0.4), body=None, swing_offset=None,
                   passes=3, swing_power=1.0):
        """R6 in-place walk in one call (rigid legs must be on: r6_rigid_legs). Builds both feet (treadmill on contact,
        eased swing with lift), keys body(t) -> {bone: {"rot", "loc"}} for every frame (t = 0..1 over the cycle),
        then fits: ground lock (lowest sole of both feet at z = 0) and sole x/y on contact (same speed for both feet;
        a longer contact gets a longer stride automatically). swing_offset(side, u) -> (dx, dz) adds a sideways kick /
        extra height during the swing (u = 0..1 of the swing). Returns {speed (studs/s), contacts}.
        swing_power > 1 = heavy step: the foot hangs back, then swings late and slams down (1.5-1.8 for zombies).
        frames = cycle length at 60 fps (frame 1 .. frames + 1, last = first)."""
        import math as _m
        N = frames
        self.start(name, 1, N + 1)
        LC, RC = contact
        LS = stride
        S_ = {"L": LS, "R": LS * RC / LC}
        C_ = {"L": LC, "R": RC}
        LIFT = {"L": lift[0], "R": lift[1]}
        PH = {"L": 0.0, "R": 0.5}
        B_ = self.s["feet"]
        X0 = {"L": -0.5, "R": 0.5}

        def tt(f, side):
            return (((f - 1) / N) + PH[side]) % 1.0

        def foot(side, f):
            t, c, s = tt(f, side), C_[side], S_[side]
            if t < c:
                return 0.0, s * (1 - 2 * t / c), 0.0
            u = ((t - c) / (1 - c)) ** swing_power
            dx, dz = swing_offset(side, u) if swing_offset else (0.0, 0.0)
            return dx, -s + 2 * s * (0.5 - 0.5 * _m.cos(_m.pi * u)), LIFT[side] * _m.sin(_m.pi * u) + dz

        allf = list(range(1, N + 2))
        S = {}
        for f in allf:
            spec = dict(body(((f - 1) / N) % 1.0)) if body else {}
            spec.setdefault(self.s["root"], {"loc": (0, 0, 0)})
            for side in "LR":
                dx, y, z = foot(side, f)
                spec[B_[side]] = {"loc": (dx, y, z)}
            S[f] = spec
            self.pose(f, spec)

        def on(side, f):
            return tt(f, side) < C_[side]

        def want(side, f):
            return S_[side] * (1 - 2 * tt(f, side) / C_[side])

        tor = self.s["torso"]
        for _ in range(passes):
            for f in allf:
                z = min(self.sole(s, f).z for s in "LR")
                rec = S[f].setdefault(tor, {"loc": (0, 0, 0)})
                l = list(rec.get("loc", (0, 0, 0)))
                l[1] -= z
                rec["loc"] = tuple(l)
                self.pose(f, {tor: rec})
            for side in "LR":
                for f in allf:
                    if not on(side, f):
                        continue
                    p = self.sole(side, f)
                    l = list(S[f][B_[side]]["loc"])
                    l[0] += X0[side] - p.x
                    l[1] += want(side, f) - p.y
                    S[f][B_[side]]["loc"] = tuple(l)
                    self.pose(f, {B_[side]: S[f][B_[side]]})
        self.pose(N + 1, self.read(1))
        spans = {}
        for side in "LR":
            fl = [f for f in allf[:-1] if on(side, f)]
            runs, cur = [], [fl[0]]
            for f in fl[1:]:
                if f == cur[-1] + 1:
                    cur.append(f)
                else:
                    runs.append(cur)
                    cur = [f]
            runs.append(cur)
            spans[side] = [(r[0], r[-1]) for r in runs if len(r) > 3]
        speed = 2 * LS / (LC * N / self.sc.render.fps)
        return {"speed": round(speed, 3), "contacts": spans}

    def probe(self, bone, part, deg=25):
        """Which way does +deg about each local axis of `bone` move mesh `part`? Returns {"X": "forward/up", ...}
        in character terms (front +Y, up +Z, the character's own left/right; "in"/"out" relative to the body
        centre). Run it before posing a limb - never derive rotation signs by reasoning (cost 2 rounds, 30.11)."""
        pb = self.arm.pose.bones[bone]
        o = bpy.data.objects[part]

        def centre():
            bpy.context.view_layer.update()
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = ev.to_mesh()
            c = sum((ev.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
            ev.to_mesh_clear()
            return c

        saved = (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.rotation_euler.copy())
        base = centre()
        out = {}
        for i, ax in enumerate("XYZ"):
            rot = [0, 0, 0]
            rot[i] = deg
            self._set(pb, rot=rot)
            d = centre() - base
            words = []
            if abs(d.y) > 0.05:
                words.append("forward" if d.y > 0 else "back")
            if abs(d.z) > 0.05:
                words.append("up" if d.z > 0 else "down")
            if abs(d.x) > 0.05:
                words.append("out" if (d.x > 0) == (base.x > 0) else "in")
            out[ax] = "/".join(words) or "twist"
            pb.rotation_quaternion, pb.rotation_euler = saved[1], saved[2]
        bpy.context.view_layer.update()
        return out

    def run_cycle(self, name, frames, leg_keys=None, stance=0.27, hop=0.3, body=None, out=0.06, passes=3):
        """R6 in-place run in one call (r6_rigid_legs on). Each leg follows an ANGLE profile from the hip (deg, + =
        forward): leg_keys = [(t, deg), ...] over 0..1, starting at touchdown (t=0). Default = owner's 03 Koşma style:
        touchdown +38, toe-off -38 at `stance`, heel kicked back to -95, knee drive forward +60, reach down to +38.
        Right leg = same profile half a cycle later. Torso ground-locked on stance frames (stance sole at z = 0),
        hop arc in flight; stance soles fitted to one steady speed. Returns {speed, contacts}."""
        import math as _m
        N = frames
        self.start(name, 1, N + 1)
        K = leg_keys or [(0.0, 38), (stance, -38), (0.5, -95), (0.82, 60), (1.0, 38)]
        PH = {"L": 0.0, "R": 0.5}
        SX = {"L": -1.0, "R": 1.0}
        B_ = self.s["feet"]

        def ang(side, f):
            t = (((f - 1) / N) + PH[side]) % 1.0
            for (t0, a0), (t1, a1) in zip(K, K[1:]):
                if t0 <= t <= t1:
                    u = (t - t0) / (t1 - t0) if t1 > t0 else 0
                    if t0 >= stance:
                        u = 0.5 - 0.5 * _m.cos(_m.pi * u)
                    return a0 + (a1 - a0) * u
            return K[-1][1]

        def on(side, f):
            return ((((f - 1) / N) + PH[side]) % 1.0) < stance

        def tnorm(f):
            return ((f - 1) / N) % 1.0

        flight = [(stance, 0.5), (0.5 + stance, 1.0)]

        def hop_at(f):
            t = tnorm(f)
            for a, b in flight:
                if a < t < b:
                    return hop * _m.sin(_m.pi * (t - a) / (b - a))
            return 0.0

        allf = list(range(1, N + 2))
        tgt_rest = {s: self.arm.data.bones[B_[s]].head_local.copy() for s in "LR"}
        corr = {(s, f): 0.0 for s in "LR" for f in allf}
        S = {}
        tor = self.s["torso"]
        for f in allf:
            spec = dict(body(tnorm(f))) if body else {}
            spec.setdefault(self.s["root"], {"loc": (0, 0, 0)})
            S[f] = spec
            self.pose(f, spec)

        def place_legs(f):
            self.sc.frame_set(f)
            for s in "LR":
                piv = self.arm.matrix_world @ self.arm.pose.bones[f"LegAim.{s}"].head
                a = _m.radians(ang(s, f) + corr[(s, f)])
                aim = piv + Vector((SX[s] * out * _m.sin(_m.pi * max(0.0, (tnorm(f) + PH[s]) % 1.0 - stance))
                                    , 2.0 * _m.sin(a), -2.0 * _m.cos(a)))
                tw = aim - Vector((SX[s] * 0.5, 0, 0))
                loc = tuple(tw - tgt_rest[s])
                S[f][B_[s]] = {"loc": loc}
                self.pose(f, {B_[s]: S[f][B_[s]]})

        speed = None
        for _ in range(passes):
            for f in allf:
                place_legs(f)
            for f in allf:
                sup = [s for s in "LR" if on(s, f)]
                z = min(self.sole(s, f).z for s in (sup or "LR"))
                want = 0.0 if sup else hop_at(f)
                rec = S[f].setdefault(tor, {"loc": (0, 0, 0)})
                l = list(rec.get("loc", (0, 0, 0)))
                l[1] += want - z
                rec["loc"] = tuple(l)
                self.pose(f, {tor: rec})
            for f in allf:
                place_legs(f)
            for s in "LR":
                fl = [f for f in allf[:-1] if on(s, f)]
                if len(fl) < 2:
                    continue
                ys = {f: self.sole(s, f).y for f in fl}
                f0, f1 = fl[0], fl[-1]
                for f in fl:
                    want_y = ys[f0] + (ys[f1] - ys[f0]) * (fl.index(f) / (len(fl) - 1))
                    corr[(s, f)] += _m.degrees((want_y - ys[f]) / 2.0)
                speed = abs(ys[f0] - ys[f1]) / ((f1 - f0) / self.sc.render.fps)
        for f in allf:
            place_legs(f)
        self.pose(N + 1, self.read(1))
        spans = {}
        for s in "LR":
            fl = [f for f in allf[:-1] if on(s, f)]
            runs, cur = [], [fl[0]]
            for f in fl[1:]:
                if f == cur[-1] + 1:
                    cur.append(f)
                else:
                    runs.append(cur)
                    cur = [f]
            runs.append(cur)
            spans[s] = [(r[0], r[-1]) for r in runs if len(r) > 2]
        return {"speed": round(speed or 0, 2), "contacts": spans}

    # ---------- poses fitted from a video (scripts/pose_from_video.py) ----------
    def fk_legs(self):
        """R6: legs as rigid FK blocks on the Roblox hip pivot (LegFK.L/R, parent Torso) - same setup as the solver."""
        if self.kind != "R6" or "LegFK.L" in self.arm.data.bones:
            return
        for o in self.sc.objects:
            o.select_set(False)
        bpy.context.view_layer.objects.active = self.arm
        self.arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.arm.data.edit_bones
        for side, sx, leg in (("L", -1, "Bone.001_L.002"), ("R", 1, "Bone.001_R.002")):
            b = eb.new(f"LegFK.{side}")
            b.head = (sx * 1.0, 0, 2.0)
            b.tail = (sx * 1.0, 0, 0.0)
            b.roll = 0
            b.parent = eb["Torso"]
            b.use_deform = False
            eb[leg].parent = b
            eb[leg].use_connect = False
        bpy.ops.object.mode_set(mode="OBJECT")

    def fk_pose(self, p, frame=None):
        """Apply/key a pose dict in the solver's parameters (world-axis rotations in each bone's rest frame)."""
        from mathutils import Matrix as _M

        def R_(ax, d):
            return _M.Rotation(math.radians(d), 3, ax)

        def rotw(name, Rw):
            pb = self.arm.pose.bones[name]
            M = pb.bone.matrix_local.to_3x3()
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = (M.inverted() @ Rw @ M).to_quaternion()
            if frame is not None:
                pb.keyframe_insert("rotation_quaternion", frame=frame, group=name)

        Rt = R_("Z", p["yaw"]) @ R_("Y", p["roll"]) @ R_("X", -p["lean"])
        rotw("Torso", Rt)
        tb = self.arm.pose.bones["Torso"]
        tb.location = (p["side"], p["up"], -p["fwd"])
        if frame is not None:
            tb.keyframe_insert("location", frame=frame, group="Torso")
        rotw("Head", Rt @ R_("X", -p.get("head_p", 0)))
        rotw("LegFK.L", R_("Y", p["legL_o"]) @ R_("X", p["legL_p"]))
        rotw("LegFK.R", R_("Y", -p["legR_o"]) @ R_("X", p["legR_p"]))
        rotw("LeftUpperArm", R_("Y", p["armL_o"]) @ R_("X", p["armL_p"]))
        rotw("RightUpperArm", R_("Y", -p["armR_o"]) @ R_("X", p["armR_p"]))

    @staticmethod
    def mirror_params(p):
        q = dict(p)
        for a, b in (("legL_p", "legR_p"), ("legL_o", "legR_o"), ("armL_p", "armR_p"), ("armL_o", "armR_o")):
            q[a], q[b] = p[b], p[a]
        for k in ("yaw", "roll", "side"):
            q[k] = -p[k]
        return q

    def apply_fit(self, result_json, name, symmetric=True, harmonics=6, frames=None, edit=None):
        """Key a fitted cycle on the rig: optional mirror symmetry (frame f averaged with the mirror of f + N/2 - kills
        solver noise), Fourier low-pass over the loop (keeps harmonics 0..K: smooth and seamless, no jitter), FK legs,
        a key on every frame, last frame = first. edit(p, t) -> p lets you correct the result (e.g. smaller arms).
        Returns the smoothed params per frame."""
        import json as _j
        res = _j.load(open(result_json, encoding="utf-8"))
        P = {int(k): v for k, v in res["poses"].items()}
        N = frames or len(P)
        keys = list(P[0].keys())
        if symmetric:
            half = N // 2
            P = {f: {k: 0.5 * (P[f][k] + self.mirror_params(P[(f + half) % N])[k]) for k in keys} for f in range(N)}
        S = {f: {} for f in range(N)}
        for k in keys:
            x = [P[f][k] for f in range(N)]
            for f in range(N):
                v = 0.0
                for h in range(harmonics + 1):
                    a = sum(x[n] * math.cos(2 * math.pi * h * n / N) for n in range(N)) * (1 if h == 0 else 2) / N
                    b = sum(x[n] * math.sin(2 * math.pi * h * n / N) for n in range(N)) * (0 if h == 0 else 2) / N
                    v += a * math.cos(2 * math.pi * h * f / N) + b * math.sin(2 * math.pi * h * f / N)
                S[f][k] = v
        if edit:
            S = {f: edit(dict(S[f]), f / N) for f in range(N)}
        self.fk_legs()
        self.start(name, 1, N + 1)
        for f in range(N + 1):
            self.fk_pose(S[f % N], frame=f + 1)
        return S

    def tip(self, part, frame, end="low"):
        """World centre of a part's end (rest-pose lowest/highest vertices): sole of a leg, hand of a hanging arm."""
        key = (part, end)
        cache = self.__dict__.setdefault("_tip_ids", {})
        o = bpy.data.objects[part]
        if key not in cache:
            arms = [a for a in bpy.data.objects if a.type == "ARMATURE"]
            old = {a.name: a.data.pose_position for a in arms}
            for a in arms:
                a.data.pose_position = "REST"
            bpy.context.view_layer.update()
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = ev.to_mesh()
            zs = [(i, (ev.matrix_world @ v.co).z) for i, v in enumerate(me.vertices)]
            ev.to_mesh_clear()
            lo, hi = min(z for _, z in zs), max(z for _, z in zs)
            cache[key] = [i for i, z in zs if (z < lo + 0.05 if end == "low" else z > hi - 0.05)]
            for a in arms:
                a.data.pose_position = old[a.name]
            bpy.context.view_layer.update()
        self.sc.frame_set(frame)
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        p = sum((ev.matrix_world @ me.vertices[i].co for i in cache[key]), Vector()) / len(cache[key])
        ev.to_mesh_clear()
        return p

    def spacing_chart(self, out_png, tracks=None, view="side", first=None, last=None, size=(1600, 760)):
        """Spacing chart like the owner's example: top = path of each tracked point in the side (or front) view, a dot
        every frame and a big dot every 5 frames (dense dots = slow, gaps = fast); bottom = speed (studs/s) per frame.
        Read it for: ease in/out (dots bunch at extremes), impacts (speed spikes then drops), floaty motion (flat
        speed, even spacing = no weight). tracks = [(label, part, end, rgb)]; default torso, both soles, both hands."""
        import numpy as np
        first, last = first or self.first, last or self.last
        if tracks is None:
            fp = self.s["foot_parts"]
            arms = ("Left Arm", "Right Arm") if self.kind == "R6" else ("LeftHand", "RightHand")
            tracks = [("torso", "Torso" if self.kind == "R6" else "UpperTorso", "high", (230, 60, 60)),
                      ("sole L", fp["L"], "low", (250, 200, 30)), ("sole R", fp["R"], "low", (250, 120, 30)),
                      ("hand L", arms[0], "low", (60, 200, 250)), ("hand R", arms[1], "low", (60, 110, 250))]
        frames = list(range(first, last + 1))
        P = {lab: [self.tip(part, f, end).copy() for f in frames] for lab, part, end, _ in tracks}
        W, H = size
        top = int(H * 0.62)
        img = np.zeros((H, W, 3), dtype=np.float32)
        img[:] = (24 / 255, 25 / 255, 30 / 255)
        ax = (lambda p: (p.y, p.z)) if view == "side" else (lambda p: (-p.x, p.z))
        allp = [ax(p) for v in P.values() for p in v]
        xs, ys = [a for a, _ in allp], [b for _, b in allp]
        x0, x1, y0, y1 = min(xs) - 0.3, max(xs) + 0.3, min(ys) - 0.3, max(ys) + 0.3
        sc = min((W - 40) / (x1 - x0), (top - 40) / (y1 - y0))

        def to_px(a, b):
            return int(20 + (a - x0) * sc), int(top - 20 - (b - y0) * sc)

        def dot(x, y, r, c):
            yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
            m = xx * xx + yy * yy <= r * r
            ys0, xs0 = max(0, y - r), max(0, x - r)
            ys1, xs1 = min(H, y + r + 1), min(W, x + r + 1)
            if ys0 >= ys1 or xs0 >= xs1:
                return
            img[ys0:ys1, xs0:xs1][m[ys0 - (y - r):ys1 - (y - r), xs0 - (x - r):xs1 - (x - r)]] = c

        def line(p, q, c, r=1):
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) + 1
            for k in range(n + 1):
                dot(int(p[0] + (q[0] - p[0]) * k / n), int(p[1] + (q[1] - p[1]) * k / n), r, c)

        img[top:top + 2, :] = 0.35
        fps = self.sc.render.fps
        vmax = 1e-6
        speeds = {}
        for lab, part, end, rgb in tracks:
            pts = P[lab]
            speeds[lab] = [0.0] + [(pts[i] - pts[i - 1]).length * fps for i in range(1, len(pts))]
            vmax = max(vmax, max(speeds[lab]))
        for lab, part, end, rgb in tracks:
            c = np.array(rgb, dtype=np.float32) / 255
            px = [to_px(*ax(p)) for p in P[lab]]
            for i in range(1, len(px)):
                line(px[i - 1], px[i], c * 0.6, 0)
            for i, q in enumerate(px):
                dot(q[0], q[1], 5 if i % 5 == 0 else 2, c)
            sp = speeds[lab]
            gx = lambda i: int(20 + i * (W - 40) / max(1, len(sp) - 1))
            gy = lambda v: int(H - 12 - v / vmax * (H - top - 30))
            for i in range(1, len(sp)):
                line((gx(i - 1), gy(sp[i - 1])), (gx(i), gy(sp[i])), c, 1)
        for i in range(0, len(frames), 5):
            x = int(20 + i * (W - 40) / max(1, len(frames) - 1))
            img[H - 10:H - 4, x] = 0.6
        im = bpy.data.images.new("_spacing", W, H, alpha=True)
        rgba = np.ones((H, W, 4), dtype=np.float32)
        rgba[..., :3] = img[::-1]
        im.pixels.foreach_set(rgba.ravel())
        im.filepath_raw = out_png
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
        return {"png": out_png, "max_speed": {k: round(max(v), 2) for k, v in speeds.items()}, "vmax_axis": round(vmax, 2)}

    def close_loop(self):
        """Loops: the last frame repeats the first (Roblox does not interpolate last -> first)."""
        first = self.read(self.first)
        self.pose(self.last, first)

    # ---------- measuring ----------
    def world(self, bone, frame, arm=None):
        self.sc.frame_set(frame)
        a = arm or self.arm
        pb = a.pose.bones[bone]
        return a.matrix_world @ pb.head

    def sole(self, side, frame):
        """World point under the foot: centre of the lowest vertices of the foot mesh (R6 leg block / R15 foot).
        Bone heads are useless here - the R6 leg bone head is the hip."""
        o = bpy.data.objects.get(self.s["foot_parts"][side])
        cache = self.__dict__.setdefault("_sole_ids", {})
        if side not in cache:
            arms = [a for a in bpy.data.objects if a.type == "ARMATURE"]
            old = {a.name: a.data.pose_position for a in arms}
            for a in arms:
                a.data.pose_position = "REST"
            bpy.context.view_layer.update()
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = ev.to_mesh()
            pts = [(i, (ev.matrix_world @ v.co).z) for i, v in enumerate(me.vertices)]
            ev.to_mesh_clear()
            low = min(z for _, z in pts)
            cache[side] = [i for i, z in pts if z < low + 0.05]
            for a in arms:
                a.data.pose_position = old[a.name]
            bpy.context.view_layer.update()
        self.sc.frame_set(frame)
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        pts = [ev.matrix_world @ me.vertices[i].co for i in cache[side]]
        ev.to_mesh_clear()
        return sum(pts, Vector()) / len(pts)

    def foot_slide(self, contacts):
        """contacts = {"L": [(f0, f1), ...], "R": [...]} -> max horizontal drift (studs) of the sole during each contact."""
        res = {}
        for side, spans in contacts.items():
            worst = 0.0
            for f0, f1 in spans:
                base = self.sole(side, f0).copy()
                for f in range(f0, f1 + 1):
                    p = self.sole(side, f)
                    worst = max(worst, (Vector((p.x, p.y)) - Vector((base.x, base.y))).length)
            res[side] = round(worst, 3)
        return res

    def contact_speed(self, contacts):
        """In-place walk/run cycles: a foot on the ground must slide BACK at one steady speed (treadmill) and not drift
        sideways. Returns per side: mean speed (studs/s along -Y), spread (max-min, studs/s), side drift (studs).
        Gate: spread < 15 % of mean, side drift < 0.05. In game: AnimationTrack:AdjustSpeed(WalkSpeed / mean)."""
        fps = self.sc.render.fps
        res = {}
        for side, spans in contacts.items():
            speeds, drift = [], 0.0
            for f0, f1 in spans:
                prev = self.sole(side, f0).copy()
                x0 = prev.x
                for f in range(f0 + 1, f1 + 1):
                    p = self.sole(side, f).copy()
                    speeds.append((prev.y - p.y) * fps)
                    drift = max(drift, abs(p.x - x0))
                    prev = p
            mean = sum(speeds) / len(speeds)
            res[side] = {"mean": round(mean, 2), "spread": round(max(speeds) - min(speeds), 2), "side_drift": round(drift, 3)}
        return res

    def joint_gap(self, step=2):
        """Max offset (studs) of each Roblox bone from where its joint sits on the parent (rest). Roblox plays the
        bone translation too, so a gap here = a limb visibly detached in game. R6IK fakes a knee by shifting the leg
        block when its hidden chain bends (lifted foot, dropped torso). Gate: < 0.05 (Head/limbs)."""
        exp = bpy.data.objects[self.s["export"]]
        worst = {}
        for f in range(self.first, self.last + 1, step):
            self.sc.frame_set(f)
            for pb in exp.pose.bones:
                if not pb.parent or pb.name not in ROBLOX[self.kind]:
                    continue
                rest = (pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local).translation
                now = (pb.parent.matrix.inverted() @ pb.matrix).translation
                worst[pb.name] = max(worst.get(pb.name, 0.0), (now - rest).length)
        return {k: round(v, 3) for k, v in worst.items() if k != "Torso"}

    def loop_pop(self):
        a, b = self.read(self.first), self.read(self.last)
        worst = 0.0
        for k in a:
            worst = max(worst, max(abs(x - y) for x, y in zip(a[k]["rot"], b[k]["rot"])))
            worst = max(worst, 10 * max(abs(x - y) for x, y in zip(a[k]["loc"], b[k]["loc"])))
        return round(worst, 2)

    def report(self, contacts=None, loop=True):
        """Gates: fps 60, export bone names exact, HumanoidRootPart static (in-place), loop pop < 1,
        planted feet slide < 0.05 studs. Returns a dict; read it, fix the worst item first."""
        exp = bpy.data.objects[self.s["export"]]
        names = [b.name for b in exp.data.bones]
        missing = [n for n in ROBLOX[self.kind] if n not in names]
        hrp = [self.world("HumanoidRootPart", f, exp) for f in (self.first, (self.first + self.last) // 2, self.last)]
        drift = max((p - hrp[0]).length for p in hrp)
        out = {"fps": self.sc.render.fps, "frames": [self.first, self.last], "missing_bones": missing,
               "root_drift": round(drift, 3)}
        if loop:
            out["loop_pop"] = self.loop_pop()
        if contacts:
            out["foot_slide"] = self.foot_slide(contacts)
        gates = [out["fps"] == 60, not missing, drift < 0.01]
        if loop:
            gates.append(out["loop_pop"] < 1)
        if contacts:
            gates.append(all(v < 0.05 for v in out["foot_slide"].values()))
        out["pass"] = all(gates)
        return out

    # ---------- deliver ----------
    def export(self, path, first=None, last=None):
        """Bake the Roblox-named bones (visual keys), copy them into a clean armature with only those bones,
        export FBX (armature only, this action, 60 fps), delete the copy. The work file is not changed otherwise."""
        first, last = first or self.first, last or self.last
        src = bpy.data.objects[self.s["export"]]
        hidden = (src.hide_get(), src.hide_viewport)
        src.hide_set(False)
        src.hide_viewport = False
        dup = src.copy()
        dup.data = src.data.copy()
        dup.name = f"EXPORT_{self.kind}"
        dup.hide_select = False
        self.sc.collection.objects.link(dup)
        if dup.animation_data:
            dup.animation_data.action = None
        keep = set(ROBLOX[self.kind])
        frames = list(range(first, last + 1))
        mats = {}
        for f in frames:
            self.sc.frame_set(f)
            mats[f] = {n: src.pose.bones[n].matrix.copy() for n in keep if n in src.pose.bones}
        active = bpy.context.view_layer.objects.active
        if active and active.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        for o in self.sc.objects:
            o.select_set(False)
        bpy.context.view_layer.objects.active = dup
        dup.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in list(dup.data.edit_bones):
            if eb.name not in keep:
                dup.data.edit_bones.remove(eb)
        bpy.ops.object.mode_set(mode="POSE")
        for pb in dup.pose.bones:
            for c in list(pb.constraints):
                pb.constraints.remove(c)
            pb.rotation_mode = "QUATERNION"
        act = bpy.data.actions.new(f"{getattr(self, 'name', 'Anim')}_{self.kind}_baked")
        dup.animation_data_create().action = act
        order = [n for n in ROBLOX[self.kind] if n in dup.pose.bones]
        for f in frames:
            for n in order:
                dup.pose.bones[n].matrix = mats[f][n]
                bpy.context.view_layer.update()
            for n in order:
                pb = dup.pose.bones[n]
                pb.keyframe_insert("location", frame=f, group=n)
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
        bpy.ops.object.mode_set(mode="OBJECT")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.sc.frame_start, self.sc.frame_end = first, last
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE"},
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                                 axis_up="Y", add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X",
                                 use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_bones=True,
                                 bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                                 bake_anim_force_startend_keying=False, bake_anim_step=1.0, bake_anim_simplify_factor=0.0)
        info = {"fbx": path, "bones": order, "frames": [first, last], "keys": len(frames)}
        bpy.data.objects.remove(dup, do_unlink=True)
        src.hide_set(hidden[0])
        src.hide_viewport = hidden[1]
        bpy.context.view_layer.objects.active = self.arm
        return info

    def verify_fbx(self, path, frames=None):
        """Re-import the FBX and compare bone positions with the rig (studs). Blender's importer shifts keys so the
        imported action starts one frame later - aligned here by the first key. Gate: max error < 0.01."""
        src = bpy.data.objects[self.s["export"]]
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
        new = [bpy.data.objects[n] for n in set(bpy.data.objects.keys()) - before]
        arm = next(o for o in new if o.type == "ARMATURE")
        shift = int(round(arm.animation_data.action.frame_range[0])) - self.first
        worst = 0.0
        frames = frames or range(self.first, self.last + 1, max(1, (self.last - self.first) // 8))
        for f in frames:
            for n in ROBLOX[self.kind]:
                if n in arm.pose.bones:
                    a = self.world(n, f, src)
                    b = self.world(n, f + shift, arm)
                    worst = max(worst, (a - b).length)
        bones = sorted(arm.pose.bones.keys())
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        return {"max_error": round(worst, 4), "frame_shift": shift, "bones": bones, "pass": worst < 0.01}
```
