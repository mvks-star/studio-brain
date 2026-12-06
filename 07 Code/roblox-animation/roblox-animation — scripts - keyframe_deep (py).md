---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/keyframe_deep.py"
lines: 54
---
> Код из `rstudio-skills/roblox-animation/scripts/keyframe_deep.py` (2026-12-06, 62ff3a5, 54 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
"""Second pass (python keyframe_deep.py <dump.txt> [out_dir]): pose tables of cycles at contact/passing, and overlap chains + spacing of actions. Writes deep.json."""
import json, math, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_keyframes as A

DUMP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "keyframes_dump.txt")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(DUMP))
seqs = A.parse(DUMP)
out = {}
KEYS = ["torso_y", "torso_pitch", "torso_yaw", "torso_roll", "head_yaw", "head_pitch", "right_arm_fwd", "left_arm_fwd", "right_arm_out", "left_arm_out", "right_leg_fwd", "left_leg_fwd"]


def part_speed(frames, name):
    s = [0.0]
    for i in range(1, len(frames)):
        Ra = frames[i - 1][name][:3, :3]; Rb = frames[i][name][:3, :3]
        if name != "Torso":       # relative to the torso -> the limb's own motion, not carried by the body
            Ra = frames[i - 1]["Torso"][:3, :3].T @ Ra; Rb = frames[i]["Torso"][:3, :3].T @ Rb
        s.append(math.degrees(math.acos(np.clip((np.trace(Ra.T @ Rb) - 1) / 2, -1, 1))) * 60)   # deg/s
    s[0] = s[1] if len(s) > 1 else 0
    return np.convolve(np.array(s), np.ones(3) / 3, mode="same")


for s in seqs:
    ts, frames = A.sample(s)
    ang = [A.body_angles(W) for W in frames]
    cur = {k: np.degrees(np.unwrap(np.radians([a[k] for a in ang]))) if k != "torso_y" else np.array([a[k] for a in ang]) for k in KEYS}
    r = {"name": s["name"], "idx": s["idx"], "group": s["group"], "length": s["keys"][-1]["t"]}
    if s["loop"]:
        spread = cur["right_leg_fwd"] - cur["left_leg_fwd"]
        cands = {"contact_R_front": int(np.argmax(spread)), "contact_L_front": int(np.argmin(spread)), "passing": int(np.argmin(np.abs(spread)))}
        r["poses"] = {n: {"t": round(i / 60, 3), **{k: round(float(cur[k][i]), 2 if k == "torso_y" else 1) for k in KEYS}} for n, i in cands.items()}
        y = cur["torso_y"]; r["lowest_t"] = round(int(np.argmin(y)) / 60, 3); r["highest_t"] = round(int(np.argmax(y)) / 60, 3)
    sp = {n: part_speed(frames, n) for n in A.PARTS}
    r["peak_t"] = {n: round(float(ts[int(np.argmax(v))]), 3) for n, v in sp.items()}
    r["peak_dps"] = {n: round(float(v.max())) for n, v in sp.items()}
    tot = sum(sp.values()); pk = tot.max()
    above = tot > 0.5 * pk
    r["fast_fraction"] = round(float(above.mean()), 2)          # share of the clip moving faster than half the peak
    r["peak_over_mean"] = round(float(pk / max(tot.mean(), 1e-6)), 1)
    i0 = int(np.argmax(tot))
    after = np.nonzero(tot[i0:] < 0.1 * pk)[0]
    r["settle_after_peak_s"] = round(float(after[0] / 60), 3) if len(after) else None
    out[f"{s['group']}#{s['idx']} {s['name']}"] = r

json.dump(out, open(os.path.join(OUT, "deep.json"), "w"), indent=1)
for k, r in out.items():
    line = f"{k[:28]:<28} peaks {r['peak_t']} fast={r['fast_fraction']} pk/mean={r['peak_over_mean']} settle={r['settle_after_peak_s']}"
    print(line)
    if "poses" in r:
        for n, p in r["poses"].items(): print("    ", n, p)
        print("     lowest", r["lowest_t"], "highest", r["highest_t"])
```
