import bpy, os, sys
SKILL = os.path.expanduser(r"~/.claude/skills/roblox-animation/scripts")
g = {}; exec(open(os.path.join(SKILL, "anim_tools.py"), encoding="utf-8").read(), g)
R = g["Rig"]("R6")
out = []
for f in range(R.first, R.last + 1, 6):
    zl, zr = R.sole("L", f).z, R.sole("R", f).z
    tl = R.tip("Torso", f, "low").z
    out.append(f"{f:4d} t={(f-1)/60:5.2f} L={zl:+.2f} R={zr:+.2f} torsoLow={tl:+.2f}")
print("SOLES\n" + "\n".join(out))
