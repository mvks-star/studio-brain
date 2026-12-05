"""Compact per-clip table + per-family numbers from metrics.json (prints; also writes summary.md)."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "metrics.json")))
rows = []
hdr = "| # | clip | len s | keys | key dt | prio | loop | torso yaw | pitch | drop (y) | arm ROM | leg ROM body/local | marker | phases (antic/strike/recover %) | holds |"
rows.append(hdr); rows.append("|" + "---|" * 15)
for r in M:
    c = r["curves"]; rom = r["rom"]
    legb = max(rom["right_leg_fwd"], rom["left_leg_fwd"], rom["right_leg_out"], rom["left_leg_out"])
    legl = max(r["leg_local_rom"].values())
    arm = max(rom["right_arm_fwd"], rom["left_arm_fwd"], rom["right_arm_out"], rom["left_arm_out"])
    yaw = c["torso_yaw"]; pit = c["torso_pitch"]
    ph = r.get("phases"); phs = f"{ph['anticipation_pct']}/{ph['strike_pct']}/{ph['recover_pct']} (hit {ph['hit']}s)" if ph else ""
    mk = ",".join(f"{m}@{t:.3f}" for m, t in r["markers"])
    rows.append(f"| {r['group'][0]}{r['idx']} | {r['name']} | {r['length']} | {r['keys']} | {r['key_dt_median']} | {r['priority']} | {'Y' if r['loop'] else ''} | "
                f"{min(yaw):.0f}..{max(yaw):.0f} | {min(pit):.0f}..{max(pit):.0f} | {r['torso_y_min']:.2f}..{r['torso_y_max']:.2f} | {arm:.0f} | {legb:.0f}/{legl:.0f} | {mk} | {phs} | {len(r['holds'])} |")
open(os.path.join(HERE, "summary.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("\n".join(rows))


# cycles: period from leg swing, amplitudes
def cyc(r):
    c = {k: np.array(v) for k, v in r["curves"].items()}
    rl, ll = c["right_leg_fwd"], c["left_leg_fwd"]; ra, la = c["right_arm_fwd"], c["left_arm_fwd"]
    out = {"leg_amp": round((rl.max() - rl.min()) / 2, 1), "arm_amp": round((ra.max() - ra.min()) / 2, 1),
           "leg_LR_corr": round(float(np.corrcoef(rl, ll)[0, 1]), 2), "arm_vs_sameleg_corr": round(float(np.corrcoef(ra, rl)[0, 1]), 2),
           "bob": round(float(c["torso_y"].max() - c["torso_y"].min()), 3), "lean": round(float(c["torso_pitch"].mean()), 1),
           "twist_amp": round(float((c["torso_yaw"].max() - c["torso_yaw"].min()) / 2), 1),
           "head_yaw_amp": round(float((c["head_yaw"].max() - c["head_yaw"].min()) / 2), 1), "roll_amp": round(float((c["torso_roll"].max() - c["torso_roll"].min()) / 2), 1),
           "arm_out_mean": round(float((c["right_arm_out"].mean() + c["left_arm_out"].mean()) / 2), 1),
           "leg_fwd_mean": round(float(rl.mean()), 1)}
    # bob frequency: count of minima of torso_y per loop
    y = c["torso_y"]; mins = sum(1 for i in range(1, len(y) - 1) if y[i] < y[i - 1] and y[i] <= y[i + 1])
    out["bob_minima"] = mins
    # phase: where the bob minimum sits relative to leg crossing (max leg spread)
    spread = np.abs(rl - ll); out["t_max_spread"] = [round(i / 60, 3) for i in range(1, len(spread) - 1) if spread[i] > spread[i - 1] and spread[i] >= spread[i + 1]]
    out["t_bob_min"] = [round(i / 60, 3) for i in range(1, len(y) - 1) if y[i] < y[i - 1] and y[i] <= y[i + 1]]
    return out


print("\nCYCLES")
for r in M:
    if r["loop"] and r["name"] not in ("Block", "Blockbroken", "Knocked idle", "Idle"):
        print(r["name"], r["length"], cyc(r))
