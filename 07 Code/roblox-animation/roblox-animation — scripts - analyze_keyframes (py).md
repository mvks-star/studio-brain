---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/analyze_keyframes.py"
lines: 281
---
> Код из `rstudio-skills/roblox-animation/scripts/analyze_keyframes.py` (2026-12-06, 62ff3a5, 281 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""Analyse R6 KeyframeSequences dumped from Studio by dump_keyframes.luau -> metrics.json + sheets/*.png (key poses,
3/4 front + profile, Hit frames marked). Run: python analyze_keyframes.py <dump.txt> [out_dir]  (numpy, opencv). Data: Motor6D Pose.CFrame (= Transform), standard R6 C0/C1.
Body space = HumanoidRootPart: +X right, +Y up, -Z forward.
"""
import json, math, os, re, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
SIZE = {"Torso": (2, 2, 1), "Head": (1.2, 1.2, 1.2), "Right Arm": (1, 2, 1), "Left Arm": (1, 2, 1), "Right Leg": (1, 2, 1), "Left Leg": (1, 2, 1)}


def cf(x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22):
    m = np.eye(4); m[:3, :3] = [[r00, r01, r02], [r10, r11, r12], [r20, r21, r22]]; m[:3, 3] = (x, y, z); return m


# standard R6 motors (read from the rig 2026-12-05): name: (part0, part1, C0, C1)
MOT = {
    "Torso": ("HRP", cf(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0), cf(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    "Head": ("Torso", cf(0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0), cf(0, -0.5, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    "Right Arm": ("Torso", cf(1, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0), cf(-0.5, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0)),
    "Left Arm": ("Torso", cf(-1, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0), cf(0.5, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0)),
    "Right Leg": ("Torso", cf(1, -1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0), cf(0.5, 1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0)),
    "Left Leg": ("Torso", cf(-1, -1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0), cf(-0.5, 1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0)),
}


def euler_xyz(rx, ry, rz):
    a, b, c = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def parse(path):
    seqs, cur, key = [], None, None
    for line in open(path, encoding="utf-8-sig"):
        f = line.rstrip("\n").split("|")
        if f[0] == "S":
            cur = {"group": f[1], "idx": int(f[2]), "name": f[3], "priority": f[4], "loop": f[5] == "true", "keys": []}; seqs.append(cur)
        elif f[0] == "K":
            key = {"t": float(f[1]), "markers": [m for m in f[2].split(",") if m], "pose": {}}; cur["keys"].append(key)
        elif f[0] == "P":
            p = list(map(float, f[2].split())); r = list(map(float, f[3].split()))
            m = np.eye(4); m[:3, :3] = euler_xyz(*r); m[:3, 3] = p
            key["pose"][f[1]] = m
    return seqs


def fk(pose):
    """world (HRP-space) 4x4 of each part for one keyframe; parts missing a pose keep identity Transform"""
    W = {"HRP": np.eye(4)}
    for name in PARTS:
        p0, c0, c1 = MOT[name]
        T = pose.get(name, np.eye(4))
        W[name] = W[p0] @ c0 @ T @ np.linalg.inv(c1)
    return W


def sample(seq, fps=60):
    """Roblox interpolates every part independently between ITS OWN keys (Linear here); sample at 60 fps"""
    keys = seq["keys"]; L = keys[-1]["t"]
    ts = np.arange(0, L + 1e-6, 1 / fps)
    tracks = {}
    for name in PARTS:
        pts = [(k["t"], k["pose"][name]) for k in keys if name in k["pose"]]
        tracks[name] = pts
    frames = []
    for t in ts:
        pose = {}
        for name, pts in tracks.items():
            if not pts: continue
            if t <= pts[0][0]: pose[name] = pts[0][1]; continue
            if t >= pts[-1][0]: pose[name] = pts[-1][1]; continue
            for (t0, m0), (t1, m1) in zip(pts, pts[1:]):
                if t0 <= t <= t1:
                    u = (t - t0) / max(t1 - t0, 1e-9)
                    pose[name] = slerp_m(m0, m1, u); break
        frames.append(fk(pose))
    return ts, frames


def slerp_m(a, b, u):
    from_q = mat2q(a[:3, :3]); to_q = mat2q(b[:3, :3])
    d = np.dot(from_q, to_q)
    if d < 0: to_q = -to_q; d = -d
    if d > 0.9995: q = from_q + u * (to_q - from_q)
    else:
        th = math.acos(d); q = (math.sin((1 - u) * th) * from_q + math.sin(u * th) * to_q) / math.sin(th)
    q /= np.linalg.norm(q)
    m = np.eye(4); m[:3, :3] = q2mat(q); m[:3, 3] = a[:3, 3] + u * (b[:3, 3] - a[:3, 3]); return m


def mat2q(R):
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2, R[2, 1] - R[1, 2])
    y = math.copysign(math.sqrt(max(0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2, R[0, 2] - R[2, 0])
    z = math.copysign(math.sqrt(max(0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2, R[1, 0] - R[0, 1])
    return np.array([w, x, y, z])


def q2mat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def body_angles(W):
    """readable numbers per frame (degrees / studs)"""
    T = W["Torso"]; R = T[:3, :3]
    fwd = -R[:, 2]                         # torso front
    yaw = math.degrees(math.atan2(-fwd[0], -fwd[2]))          # + = turned to its left (counter-clockwise from above)
    up = R[:, 1]
    pitch = math.degrees(math.atan2(-up[2], up[1]))            # + = leaning forward
    roll = math.degrees(math.atan2(-up[0], up[1]))             # + = leaning to its left
    out = {"torso_yaw": yaw, "torso_pitch": pitch, "torso_roll": roll,
           "torso_y": T[1, 3], "torso_x": T[0, 3], "torso_z": -T[2, 3]}
    Ti = np.linalg.inv(T)
    H = (Ti @ W["Head"])[:3, :3]
    hf = -H[:, 2]
    out["head_yaw"] = math.degrees(math.atan2(-hf[0], -hf[2])); out["head_pitch"] = math.degrees(math.asin(np.clip(-hf[1], -1, 1)))
    for limb in ("Right Arm", "Left Arm", "Right Leg", "Left Leg"):
        L = W[limb]; d = -L[:3, 1]                              # limb points down its -Y
        k = limb.lower().replace(" ", "_")
        # body space (HRP): forward swing (+ = limb points forward), side raise (+ = away from body)
        side = 1 if "right" in k else -1
        out[k + "_fwd"] = math.degrees(math.atan2(-d[2], -d[1]))
        out[k + "_out"] = math.degrees(math.atan2(d[0] * side, -d[1]))
        tip = L[:3, 3] + d * 1.0
        out[k + "_tip"] = tip.tolist()
    return out


def analyse(seq):
    keys = seq["keys"]; L = keys[-1]["t"]
    dt = np.diff([k["t"] for k in keys])
    ts, frames = sample(seq)
    A = [body_angles(W) for W in frames]
    num = {k: np.array([a[k] for a in A]) for k in A[0] if not k.endswith("_tip")}
    for k in num:
        if not k.startswith("torso_") or k in ("torso_yaw", "torso_pitch", "torso_roll"):
            if k not in ("torso_x", "torso_y", "torso_z"): num[k] = np.degrees(np.unwrap(np.radians(num[k])))   # no ±180 jumps
    # legs: how much each leg turns relative to the torso (Motor transform), vs in body space
    legloc = {}
    for leg in ("Right Leg", "Left Leg"):
        R0 = np.linalg.inv(frames[0]["Torso"]) @ frames[0][leg]
        mx = 0
        for W in frames:
            R = (np.linalg.inv(W["Torso"]) @ W[leg])[:3, :3]
            mx = max(mx, math.degrees(math.acos(np.clip((np.trace(R0[:3, :3].T @ R) - 1) / 2, -1, 1))))
        legloc[leg] = mx
    rom = {k: float(v.max() - v.min()) for k, v in num.items()}
    # motion energy per frame (sum of part rotation speeds, deg/frame) -> holds and key poses
    sp = np.zeros(len(frames))
    for i in range(1, len(frames)):
        s = 0
        for n in PARTS:
            Ra, Rb = frames[i - 1][n][:3, :3], frames[i][n][:3, :3]
            s += math.degrees(math.acos(np.clip((np.trace(Ra.T @ Rb) - 1) / 2, -1, 1)))
            s += np.linalg.norm(frames[i][n][:3, 3] - frames[i - 1][n][:3, 3]) * 40
        sp[i] = s
    sp[0] = sp[1] if len(sp) > 1 else 0
    sm = np.convolve(sp, np.ones(3) / 3, mode="same")
    # key poses = local minima of motion + first/last
    kp = [0] + [i for i in range(2, len(sm) - 2) if sm[i] <= sm[i - 1] and sm[i] <= sm[i + 1] and sm[i] < 0.6 * sm.max()] + [len(sm) - 1]
    kp2 = []
    for i in kp:
        if not kp2 or i - kp2[-1] >= 4: kp2.append(i)
    holds = []
    run = 0
    for i, v in enumerate(sm):
        if v < 0.08 * max(sm.max(), 1e-6): run += 1
        else:
            if run >= 4: holds.append((round((i - run) / 60, 3), round(i / 60, 3)))
            run = 0
    if run >= 4: holds.append((round((len(sm) - run) / 60, 3), round(len(sm) / 60, 3)))
    markers = [(m, k["t"]) for k in keys for m in k["markers"]]
    res = {"name": seq["name"], "group": seq["group"], "idx": seq["idx"], "priority": seq["priority"], "loop": seq["loop"],
           "length": round(L, 3), "keys": len(keys), "key_dt_median": round(float(np.median(dt)) if len(dt) else 0, 4),
           "baked": bool(len(dt) > 6 and np.std(dt) < 0.004), "markers": markers,
           "rom": {k: round(v, 1) for k, v in rom.items()},
           "leg_local_rom": {k: round(v, 1) for k, v in legloc.items()},
           "upper_body_only": bool(max(rom["right_leg_fwd"], rom["left_leg_fwd"], rom["right_leg_out"], rom["left_leg_out"]) < 8),
           "peak_speed_t": round(float(ts[int(np.argmax(sm))]), 3), "key_poses_t": [round(float(ts[i]), 3) for i in kp2],
           "holds": holds,
           "torso_y_min": round(float(num["torso_y"].min()), 3), "torso_y_max": round(float(num["torso_y"].max()), 3),
           "torso_yaw_range": [round(float(num["torso_yaw"].min()), 1), round(float(num["torso_yaw"].max()), 1)],
           "torso_pitch_range": [round(float(num["torso_pitch"].min()), 1), round(float(num["torso_pitch"].max()), 1)],
           "curves": {k: [round(float(x), 2) for x in v] for k, v in num.items()}, "speed": [round(float(x), 2) for x in sm]}
    # head counter-rotation: correlation of head yaw (relative to torso) with torso yaw
    if num["torso_yaw"].std() > 3 and num["head_yaw"].std() > 1:
        res["head_vs_torso_yaw_corr"] = round(float(np.corrcoef(num["torso_yaw"], num["head_yaw"])[0, 1]), 2)
    if markers:
        hit = markers[0][1]; hi = int(round(hit * 60))
        # coil = extreme of torso yaw before the hit on the opposite side of the yaw at the hit
        yv = num["torso_yaw"]; yh = yv[min(hi, len(yv) - 1)]
        pre = yv[:max(hi, 1)]
        ci = int(np.argmax(pre) if yh < pre.mean() else np.argmin(pre))
        res["phases"] = {"hit": round(hit, 3), "coil_t": round(ci / 60, 3), "anticipation_pct": round(100 * ci / 60 / L), "strike_pct": round(100 * (hit - ci / 60) / L),
                         "recover_pct": round(100 * (L - hit) / L), "yaw_at_coil": round(float(yv[ci]), 1), "yaw_at_hit": round(float(yh), 1),
                         "torso_y_at_hit": round(float(num["torso_y"][min(hi, len(yv) - 1)]), 3)}
    return res, frames


# ───────── pose sheets (orthographic, painter's algorithm, OpenCV) ─────────
COL = {"Torso": (90, 90, 200), "Head": (200, 200, 200), "Right Arm": (80, 180, 80), "Left Arm": (180, 80, 160), "Right Leg": (60, 140, 60), "Left Leg": (140, 60, 120)}


def draw(W, size=220, az=30, el=12):
    img = np.full((size, size, 3), 245, np.uint8)
    a, e = math.radians(az), math.radians(el)
    # camera looks at the character's front (from -Z) rotated by az around Y, el down
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    V = Rx @ Ry
    sc = size / 7.0; cx, cy = size / 2, size * 0.42
    faces = []
    for n in PARTS:
        M = W[n]; sx, sy, sz = (s / 2 for s in SIZE[n])
        corners = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)])
        P = (M[:3, :3] @ corners.T).T + M[:3, 3]
        Q = (V @ P.T).T
        quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
        for qd in quads:
            pts = Q[list(qd)]
            nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            depth = pts[:, 2].mean()
            shade = 0.55 + 0.45 * abs(nrm[2]) / (np.linalg.norm(nrm) + 1e-9)
            faces.append((depth, pts, n, shade, qd))
    faces.sort(key=lambda f: f[0])               # far (+z after view = toward -Z camera?) handled by sorting both ways below
    faces = sorted(faces, key=lambda f: -f[0])
    for depth, pts, n, shade, qd in faces:
        poly = np.array([[cx - p[0] * sc, cy - p[1] * sc] for p in pts], np.int32)   # camera in FRONT: character right (+X) on the viewer's left
        c = tuple(int(v * shade) for v in COL[n])
        cv2.fillConvexPoly(img, cv2.convexHull(poly), c, lineType=cv2.LINE_AA)
        cv2.polylines(img, [cv2.convexHull(poly)], True, (30, 30, 30), 1, cv2.LINE_AA)
    # front marker: a dot on the torso front centre
    f = W["Torso"] @ np.array([0, 0.3, -0.55, 1]); q = V @ f[:3]
    cv2.circle(img, (int(cx - q[0] * sc), int(cy - q[1] * sc)), 3, (0, 0, 255), -1)
    return img


def sheet(res, frames, out):
    idx = [int(round(t * 60)) for t in res["key_poses_t"]][:10]
    hit = [int(round(t * 60)) for _, t in res["markers"]]
    for h in hit:
        if h not in idx: idx.append(min(h, len(frames) - 1))
    idx = sorted(set(min(i, len(frames) - 1) for i in idx))
    tiles = []
    for i in idx:
        t = draw(frames[i]); s = draw(frames[i], az=90, el=5)
        tile = np.vstack([t, s])
        lab = f"f{i} {i / 60:.2f}s" + (" HIT" if i in hit else "")
        cv2.putText(tile, lab, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
        tiles.append(tile)
    top = np.full((26, 220 * len(tiles), 3), 255, np.uint8)
    cv2.putText(top, f"{res['name']}  {res['length']}s  {res['keys']} keys  {res['priority']}  loop={res['loop']}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    open(out, "wb").write(cv2.imencode(".png", np.vstack([top, np.hstack(tiles)]))[1].tobytes())   # cv2.imwrite fails on non-ASCII paths


if __name__ == "__main__":
    dump = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "keyframes_dump.txt")
    HERE = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(dump))
    seqs = parse(dump)
    os.makedirs(os.path.join(HERE, "sheets"), exist_ok=True)
    allres = []
    for s in seqs:
        res, frames = analyse(s)
        safe = re.sub(r"[^A-Za-z0-9]+", "_", f"{s['group']}_{s['idx']:02d}_{s['name']}").strip("_")
        sheet(res, frames, os.path.join(HERE, "sheets", safe + ".png"))
        res["sheet"] = "sheets/" + safe + ".png"
        allres.append(res)
        print(f"{s['group']}#{s['idx']:<2} {s['name'][:24]:<24} L={res['length']:<5} keys={res['keys']:<3} dt={res['key_dt_median']:<6} baked={res['baked']!s:<5} upper={res['upper_body_only']!s:<5} "
              f"yaw={res['torso_yaw_range']} pitch={res['torso_pitch_range']} y={res['torso_y_min']}..{res['torso_y_max']} "
              f"legROM={max(res['rom']['right_leg_fwd'], res['rom']['left_leg_fwd']):.0f} armROM={max(res['rom']['right_arm_fwd'], res['rom']['left_arm_fwd']):.0f} "
              f"holds={res['holds']} ph={res.get('phases')} hc={res.get('head_vs_torso_yaw_corr')}")
    json.dump(allres, open(os.path.join(HERE, "metrics.json"), "w"), indent=0)
```
