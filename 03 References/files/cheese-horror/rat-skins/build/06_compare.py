# Gate: our renders (review/v4_<skin>_<view>.png, RGBA) vs the turnaround crops (ref/tt_<skin>_<view>.png).
# Silhouette IoU after bounding-box alignment + aspect (w/h) per view, and a compare sheet per skin:
# row 1 turnaround, row 2 ours (on white), row 3 overlay (grey both, red ref only, blue ours only).
# Usage: blender --background --python build/06_compare.py -- <skins...> [--views front,left,...] [--tag v4]
import bpy, os, sys
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(W, "build", "rat_common.py")).read())
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
views = ["front", "left", "right", "back"]; tag = "v4"
if "--views" in argv: i = argv.index("--views"); views = argv[i + 1].split(","); del argv[i:i + 2]
if "--tag" in argv: i = argv.index("--tag"); tag = argv[i + 1]; del argv[i:i + 2]
skins = argv or ["gingerbread", "santa", "elf", "snowman"]
PW, PH = 200, 235


def load(path):
    img = bpy.data.images.load(path); w, h = img.size
    return np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]


def save(arr, path):
    h, w = arr.shape[:2]; img = bpy.data.images.new("o", w, h)
    a = np.concatenate([arr[::-1], np.ones((h, w, 1), np.float32)], -1) if arr.shape[2] == 3 else arr[::-1]
    img.pixels = a.ravel().tolist(); img.filepath_raw = path; img.file_format = "PNG"; img.save()


def bbox(m):
    r = np.nonzero(m.any(1))[0]; c = np.nonzero(m.any(0))[0]
    return r.min(), r.max() + 1, c.min(), c.max() + 1


def into(m, box, H, Wd):
    """resample mask's bbox content into an H×Wd grid (nearest)"""
    r0, r1, c0, c1 = box
    ys = (r0 + (np.arange(H) + 0.5) * (r1 - r0) / H).astype(int); xs = (c0 + (np.arange(Wd) + 0.5) * (c1 - c0) / Wd).astype(int)
    return m[np.clip(ys, 0, m.shape[0] - 1)][:, np.clip(xs, 0, m.shape[1] - 1)]


def shrink(rgb, f):
    h, w = rgb.shape[0] // f * f, rgb.shape[1] // f * f
    return rgb[:h, :w].reshape(h // f, f, w // f, f, -1).mean((1, 3))


def fit_panel(rgb):
    out = np.ones((PH, PW, 3), np.float32); h, w = min(PH, rgb.shape[0]), min(PW, rgb.shape[1])
    out[:h, :w] = rgb[:h, :w]; return out


for skin in skins:
    rows = [[], [], []]; scores = []
    for view in views:
        ref_name = f"tt_{skin}_{view.split('_')[0]}.png"
        ref = load(os.path.join(W, "ref", ref_name))[..., :3]
        rm = ref_mask(W, ref_name)
        ours = load(os.path.join(W, "review", f"{tag}_{skin}_{view}.png"))
        om = largest_blob(ours[..., 3] > 0.5)
        rb, ob = bbox(rm), bbox(om)
        G = (140, 120)
        a, b = into(rm, rb, *G), into(om, ob, *G)
        iou = (a & b).sum() / max((a | b).sum(), 1)
        ar_r = (rb[3] - rb[2]) / (rb[1] - rb[0]); ar_o = (ob[3] - ob[2]) / (ob[1] - ob[0])
        scores.append((view, iou, ar_r, ar_o))
        # panels
        comp = ours[..., :3] * ours[..., 3:] + (1 - ours[..., 3:])
        # crop ours to its bbox, scale to the ref's bbox height, paste at the ref bbox position
        f = max(1, int(round((ob[1] - ob[0]) / (rb[1] - rb[0]))))
        sm = shrink(comp[ob[0]:ob[1], ob[2]:ob[3]], f)
        panel = np.ones((PH, PW, 3), np.float32)
        y0, x0 = rb[0], max(0, (rb[2] + rb[3]) // 2 - sm.shape[1] // 2)
        hh, ww = min(sm.shape[0], PH - y0), min(sm.shape[1], PW - x0)
        panel[y0:y0 + hh, x0:x0 + ww] = sm[:hh, :ww]
        ov = np.ones((PH, PW, 3), np.float32)
        ob2 = into(om, ob, rb[1] - rb[0], rb[3] - rb[2]); rr = rm[rb[0]:rb[1], rb[2]:rb[3]]
        sub = np.ones(rr.shape + (3,), np.float32)
        sub[rr & ob2] = (0.6, 0.6, 0.6); sub[rr & ~ob2] = (0.9, 0.15, 0.15); sub[~rr & ob2] = (0.2, 0.35, 0.95)
        ov[rb[0]:rb[1], rb[2]:rb[3]] = sub
        rows[0].append(fit_panel(ref)); rows[1].append(panel); rows[2].append(ov)
    sheet = np.concatenate([np.concatenate(r, 1) for r in rows], 0)
    save(sheet, os.path.join(W, "review", f"{tag}_{skin}_cmp.png"))
    print("GATE", skin, " ".join("%s IoU %.3f aspect ref %.2f ours %.2f" % s for s in scores))
