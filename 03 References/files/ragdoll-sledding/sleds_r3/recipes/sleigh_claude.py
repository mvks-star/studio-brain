import sys, importlib, math
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
if S not in sys.path:
    sys.path.insert(0, S)
import numpy as np
import lpm, lpm_trace as tr
importlib.reload(lpm); importlib.reload(tr)

V = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3\refs\views"
P = globals().get("P", {})
L = P.get("L", 7.5)
W = P.get("W", 3.94)
SPLIT = P.get("SPLIT", 640)
BODY_X = P.get("BODY_X", (1.58, 1.72))
RED_PROUD = P.get("RED_PROUD", 0.03)
LOW_X = P.get("LOW_X", (1.50, 1.86))
EPS = P.get("EPS", 4.5)

lpm.reset()
C = lpm.Palette([("red", "#c81e1e", 0, 0.6), ("gold", "#e8b830", 0, 0.45), ("seat", "#7a1010", 0, 0.8), ("red_in", "#9a1414", 0, 0.7)])

rgb, _ = tr.load(V + r"\Sleigh_side.png")
m_all = tr.mask(rgb)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
m_red = m_all & (r > 110) & (r > g * 2.2) & (r > b * 2.2)
fit = tr.Fit(m_all, L, axis="x", flip_x=True)
rows = np.arange(m_all.shape[0])[:, None]
m_body = tr.largest(m_all & (rows < SPLIT))
m_low = tr.largest(m_all & ~m_body & (rows >= 300)) | (m_all & (rows >= SPLIT - 12) & (rows < SPLIT + 4))
m_low = tr.largest(m_low)


def outline(m, step=2, eps=EPS):
    lps = tr.loops(m, step=step)
    return fit.pts(tr.simplify(lps[0], eps)), [fit.pts(tr.simplify(h, eps)) for h in lps[1:] if len(h) > 12]


parts = []
body_o, body_h = outline(m_body)
red_o, _ = outline(m_red)
low_o, low_h = outline(m_low)
for s in (1, -1):
    x0, x1 = sorted((s * BODY_X[0], s * BODY_X[1]))
    parts.append(tr.sweep_x(f"body_gold{s}", body_o, body_h, x0, x1, C["gold"]))
    rx = sorted((s * BODY_X[1] - s * 0.01, s * (BODY_X[1] + RED_PROUD)))
    parts.append(tr.sweep_x(f"body_red{s}", red_o, (), rx[0], rx[1], C["red"]))
    lx = sorted((s * LOW_X[0], s * LOW_X[1]))
    parts.append(tr.sweep_x(f"low_gold{s}", low_o, low_h, lx[0], lx[1], C["gold"]))

RECESS = P.get("RECESS", (0.14, 0.16))
tub = [(y, z - RECESS[1]) for y, z in tr.offset(red_o, -RECESS[0])]
parts.append(tr.sweep_x("tub", tub, (), -BODY_X[0] + 0.005, BODY_X[0] - 0.005, C["red_in"]))

top_mid = max(z for y, z in red_o if -0.6 < y < 0.6)
seat_z = top_mid
seat = lpm.box("seat", (2 * BODY_X[0] - 0.12, 1.3, 0.3), at=(0, P.get("SEAT_Y", 0.75), seat_z - RECESS[1] - 0.2), color=C["seat"], taper=(0.97, 0.9))
lpm.paint(seat, C["seat"])
parts.append(seat)

ROLL = P.get("ROLL", (745, 395, 42))
ry, rz = fit.pt(ROLL[0], ROLL[1])
rr = ROLL[2] * fit.s
roll = lpm.prism("roll", 12, rr, 2 * BODY_X[1] + 0.06, at=(0, 0, 0), color=C["gold"])
lpm.rotate(roll, 90, "Y")
lpm.move(roll, -(BODY_X[1] + 0.03), ry, rz)
parts.append(roll)

for k, (bx, bz) in enumerate(P.get("BARS", [(300, 718), (590, 718)])):
    by, bzz = fit.pt(bx, bz)
    bar = lpm.prism(f"bar{k}", 8, 0.07, 2 * LOW_X[0] + 0.04, at=(0, 0, 0), color=C["gold"])
    lpm.rotate(bar, 90, "Y")
    lpm.move(bar, -(LOW_X[0] + 0.02), by, bzz)
    parts.append(bar)

objs, rep = lpm.finish_roblox("Sled_Sleigh", parts, C, budget=P.get("BUDGET", 2000))
result = {"report": rep, "size": fit.size(), "pts": {"body": len(body_o), "body_holes": len(body_h), "red": len(red_o), "low": len(low_o), "low_holes": len(low_h)}}
