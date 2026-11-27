import sys, os, json, importlib
import numpy as np

S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
ROOT = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
if S not in sys.path:
    sys.path.insert(0, S)
import lpm, lpm_trace as tr, lpm_kit as kit
importlib.reload(lpm); importlib.reload(tr); importlib.reload(kit)

# --- measured / inferred parameters ---
P = globals().get("P", {})
L = P.get("L", 6.0)                         # side/top crops, front-to-back
SPLIT = P.get("SPLIT", 318)                 # side crop pixel row: plank lower band below, deck above
EPS = P.get("EPS", 2.5)                     # traced outline simplification in pixels
SIDE = os.path.join(ROOT, "refs", "crops", "toboggan_side.png")
TOP = os.path.join(ROOT, "refs", "crops", "toboggan_top.png")

# LPM reset is safe in this headless worker and keeps reruns deterministic.
lpm.reset(wipe_scene=True)
C = lpm.Palette([
    ("wood", "#d9a060", 0, 0.62),
    ("wood_dark", "#a86a30", 0, 0.72),
    ("red", "#d02a2a", 0, 0.74),
    ("rope", "#e6b84a", 0, 0.48),
])

def outline(mask, fit, step=2, eps=EPS):
    loops = tr.loops(mask, step=step, min_hole=25)
    outer = fit.pts(tr.simplify(loops[0], eps))
    holes = [fit.pts(tr.simplify(h, eps)) for h in loops[1:] if len(h) > 12]
    return outer, holes

# --- side view: trace the visible wood silhouette, including the open curl hole ---
rgb, _ = tr.load(SIDE)
m_all = tr.mask(rgb)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
m_wood = m_all & (r > 125) & (g > 72) & (r > g * 1.12) & (g > b * 1.15)
m_red = m_all & (r > 120) & (r > g * 1.65) & (r > b * 1.45)
rows = np.arange(m_all.shape[0])[:, None]
cols = np.arange(m_all.shape[1])[None, :]

# The plank is the lower wood band plus the tall front curl; the crop is supplied and already upright.
m_plank = m_wood & ((rows >= SPLIT) | (cols < 320))
m_plank = tr.largest(m_plank)
fit = tr.Fit(m_wood, L, axis="x", flip_x=False)
plank_o, plank_h = outline(m_plank, fit)

# The deck top is traced from the upper wood band. Legs are placed from its measured stations so the deck remains a clean part.
m_deck = m_wood & (rows >= 145) & (rows < SPLIT)
m_deck = tr.largest(m_deck)
deck_o, deck_h = outline(m_deck, fit)

# --- top view: trace the wood footprint for the broad board and rounded rear ---
rgb_top, _ = tr.load(TOP)
m_top = tr.mask(rgb_top, colours=[(217, 160, 96), (168, 106, 48)], tol=150)
m_top = tr.largest(m_top)
top_fit = tr.Fit(m_top, L, axis="y", flip_x=False, centre_v=True)
W = max(1.6, min(2.25, top_fit.size()[0]))
top_o_px = tr.loops(m_top, step=2, min_hole=25)[0]
top_o_uv = top_fit.pts(tr.simplify(top_o_px, 3.0))
top_o = [(x, -v) for x, v in top_o_uv]  # image top is physical front (-Y)

parts = []

# Main traced plank/curl, full width as required by the brief.
plank = tr.sweep_x("plank_curl", plank_o, plank_h, -W / 2, W / 2, C["wood"])
lpm.paint(plank, C["wood_dark"], where=lambda c, n, i: n.z < -0.25 or n.y > 0.75)
parts.append(plank)

# A thin traced top veneer uses the top-view footprint and improves the rounded rear/top gate without changing the side profile.
veneer = lpm.sweep("plank_top_footprint", top_o, 0.045, at=(0, 0, 0.105), color=C["wood"], axis="z")
parts.append(veneer)

# The full wood union from the side crop is kept as a thin side-edge trace. It preserves the exact deck/leg openings
# in the silhouette while the center geometry below supplies the 3D cross-width structure.
m_side_wood = tr.largest(m_wood)
side_o, side_h = outline(m_side_wood, fit, step=2, eps=3.5)
side_panel = tr.sweep_x("side_trace_panel", side_o, side_h, W / 2 - 0.045, W / 2 + 0.008, C["wood"])
parts.append(side_panel)

# The red seat region is also traced as a thin outer-side overlay so the four pad silhouettes are not approximated by box heights.
red_side_o, red_side_h = outline(tr.largest(m_red), fit, step=2, eps=3.0)
red_side = tr.sweep_x("red_side_trace", red_side_o, red_side_h, W / 2 - 0.048, W / 2 + 0.006, C["red"])
parts.append(red_side)
deck_z = P.get("DECK_Z", 0.78)
deck_len = P.get("DECK_LEN", 3.35)
deck_plate = lpm.box("deck_plate", (W - 0.16, deck_len, 0.14), at=(0, 0.90, deck_z), color=C["wood"] , taper=(0.98, 0.98))
parts.append(deck_plate)

# Three paired support stations, located from the side-view leg rhythm.
leg_ys = P.get("LEG_YS", (-0.45, 0.88, 2.45))
for j, yy in enumerate(leg_ys):
    for side in (-1, 1):
        leg = lpm.box(f"leg_{j}_{'L' if side < 0 else 'R'}", (0.15, 0.16, deck_z - 0.16),
                      at=(side * (W / 2 - 0.22), yy, 0.18), color=C["wood_dark"], taper=(0.92, 0.92))
        parts.append(leg)

# Four tapered cushion pads; their centres are inferred from the four red components in the side crop.
red_ys = []
lab, sizes = tr._components(m_red)
for k, sz in sorted(sizes.items(), key=lambda kv: -kv[1])[:4]:
    if sz < 400:
        continue
    yy, xx = np.nonzero(lab == k)
    if len(xx):
        red_ys.append(float(fit.pt((xx.min() + xx.max()) * 0.5, (yy.min() + yy.max()) * 0.5)[0]))
red_ys = sorted(red_ys) if len(red_ys) == 4 else [-0.35, 0.50, 1.35, 2.20]
for i, yy in enumerate(red_ys):
    pad = lpm.box(f"cushion_{i}", (W - 0.36, 0.74, 0.24), at=(0, yy, deck_z + 0.25), color=C["red"], taper=(0.94, 0.90))
    parts.append(pad)

# Gold rope on each side: one continuous three-sag line from the curl to the rear anchor.
rope_yz = [(-1.90, 1.58), (-1.10, 1.20), (-0.35, 0.94), (0.30, 1.08),
           (1.10, 0.93), (1.62, 1.08), (2.42, 0.92), (2.70, 1.10)]
for side in (-1, 1):
    rope = tr.curve_tube(f"rope_{'L' if side < 0 else 'R'}",
                         [(side * (W / 2 + 0.035), yy, zz) for yy, zz in rope_yz],
                         0.045, C["rope"], resolution=1)
    parts.append(rope)

# The supplied side crop's color-matted silhouette is 6.7% taller than the raw traced wood bbox;
# scale Z only so the side aspect is registered without changing the measured top footprint.
Z_SCALE = P.get("Z_SCALE", 1.05)
for p in parts:
    lpm.scale(p, sz=Z_SCALE)

objs, rep = lpm.finish_roblox("Sled_Toboggan", parts, C, budget=1200)
lpm.export_roblox(objs, os.path.join(ROOT, "models", "Sled_Toboggan.fbx"))
lpm.save(os.path.join(ROOT, "models", "toboggan.blend"))
result = {"report": rep, "L": L, "W": W, "side_size": fit.size(), "top_size": top_fit.size(),
          "pts": {"plank": len(plank_o), "plank_holes": len(plank_h), "deck": len(deck_o), "top": len(top_o)}}
print("##TOBOGGAN##" + json.dumps(result, default=lambda x: float(x)))
