---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/scripts/bl_compare.py"
lines: 175
---
> Код из `rstudio-skills/blender-image-to-3d/scripts/bl_compare.py` (2026-12-06, 62ff3a5, 175 строк). Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

```python
"""
BL COMPARE (studio-brain hybrid, runs INSIDE Blender, numpy only, no Pillow)
Same metrics as compose_review.py --measure, plus per-part numbers and a diff image.

In a live Blender MCP session:
    g = {}
    exec(open(r"<skill>/scripts/bl_compare.py", encoding="utf-8").read(), g)
    res = g["compare"](ref_path, render_path, out_dir, name, parts={"glass": (33, 54, 74), ...})

ref_path     reference crop of ONE view (PNG). Mask: alpha if present, else pixels far from the corner colour.
render_path  render of the same view. Mask: alpha if present (film_transparent), else corner colour.
parts        optional {name: (r, g, b)}: every non-background pixel goes to the nearest part colour
             (within part_tol); for each part the bbox and area are reported as fractions of the
             silhouette bbox, for ref and render, so "window 12 % too narrow" becomes a number.
Writes <out>/<name>_diff.png (grey both, red reference only, blue render only, after bbox alignment)
and returns a dict: iou, aspect diff, 10 band width diffs (top to bottom), per-part deltas.
"""
import bpy
import numpy as np
import os


def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    rgb = (px[..., :3] * 255.0).round()
    return rgb, px[..., 3]


def _srgb(rgb_linear_255):
    c = rgb_linear_255 / 255.0
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, 1), 1 / 2.4) - 0.055) * 255.0


def _mask(rgb, alpha, tol):
    if alpha.min() < 0.98:
        return alpha > 0.06
    h, w, _ = rgb.shape
    corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3), rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    bg = corners.mean(axis=0)
    return np.abs(rgb - bg).sum(axis=2) > tol


def _bbox(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def _norm(mask, height=256):
    x0, y0, x1, y1 = _bbox(mask)
    m = mask[y0:y1, x0:x1]
    s = height / m.shape[0]
    w = max(1, int(round(m.shape[1] * s)))
    yi = np.clip((np.arange(height) / s).astype(int), 0, m.shape[0] - 1)
    xi = np.clip((np.arange(w) / s).astype(int), 0, m.shape[1] - 1)
    return m[yi][:, xi]


def _profile(m, bands=10):
    h = m.shape[0]
    out = []
    for i in range(bands):
        row = m[int((i + 0.5) * h / bands)]
        xs = np.nonzero(row)[0]
        out.append(round(float((xs.max() - xs.min() + 1) / h), 4) if len(xs) else 0.0)
    return out


def _iou_and_diff(a, b):
    h = max(a.shape[0], b.shape[0])
    w = max(a.shape[1], b.shape[1])

    def centre(m):
        c = np.zeros((h, w), bool)
        oy, ox = (h - m.shape[0]) // 2, (w - m.shape[1]) // 2
        c[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m
        return c
    A, B = centre(a), centre(b)
    inter = np.logical_and(A, B).sum()
    union = np.logical_or(A, B).sum()
    diff = np.zeros((h, w, 4), np.float32)
    diff[..., 3] = 1.0
    diff[np.logical_and(A, B)] = (0.43, 0.43, 0.43, 1)
    diff[np.logical_and(A, ~B)] = (0.85, 0.15, 0.15, 1)
    diff[np.logical_and(~A, B)] = (0.15, 0.35, 0.9, 1)
    return round(float(inter / union), 4) if union else 0.0, diff


def _centroid_offset(a, b):
    def c(m):
        ys, xs = np.nonzero(m)
        return ys.mean() / m.shape[0], xs.mean() / m.shape[1]
    (ay, ax), (by, bx) = c(a), c(b)
    return {"y": round(float(by - ay), 4), "x": round(float(bx - ax), 4)}


def _parts(rgb, mask, parts, tol):
    x0, y0, x1, y1 = _bbox(mask)
    W, H = x1 - x0, y1 - y0
    names = list(parts)
    cols = np.array([parts[n] for n in names], np.float32)
    pix = rgb[mask]
    ys, xs = np.nonzero(mask)
    d = np.abs(pix[:, None, :] - cols[None, :, :]).sum(axis=2)
    best = d.argmin(axis=1)
    ok = d.min(axis=1) < tol
    res = {}
    for i, n in enumerate(names):
        sel = np.logical_and(best == i, ok)
        if sel.sum() < 4:
            res[n] = None
            continue
        px, py = xs[sel], ys[sel]
        res[n] = {
            "x0": round(float((px.min() - x0) / W), 3), "x1": round(float((px.max() + 1 - x0) / W), 3),
            "y0": round(float((py.min() - y0) / H), 3), "y1": round(float((py.max() + 1 - y0) / H), 3),
            "area": round(float(sel.sum() / mask.sum()), 4),
        }
    return res


def compare(ref_path, render_path, out_dir, name, parts=None, ref_tol=40, part_tol=90, render_is_linear=False, fit="height", raw=False):
    rr, ra = _load(ref_path)
    nr, na = _load(render_path)
    if render_is_linear:
        nr = _srgb(nr)
    rm, nm = _mask(rr, ra, ref_tol), _mask(nr, na, ref_tol)
    if _bbox(rm) is None or _bbox(nm) is None:
        return {"error": "empty mask"}
    if raw:
        if rm.shape != nm.shape:
            return {"error": "raw needs same image size", "ref": list(rm.shape), "render": list(nm.shape)}
        a, b = rm, nm
    else:
        a, b = _norm(rm), _norm(nm)
    asp_b = b.shape[1] / b.shape[0]
    if fit == "both" and a.shape != b.shape:
        yi = np.clip((np.arange(a.shape[0]) * b.shape[0] / a.shape[0]).astype(int), 0, b.shape[0] - 1)
        xi = np.clip((np.arange(a.shape[1]) * b.shape[1] / a.shape[1]).astype(int), 0, b.shape[1] - 1)
        b = b[yi][:, xi]
    iou, diff = _iou_and_diff(a, b)
    pr, pn = _profile(a), _profile(b)
    res = {
        "iou": iou,
        "aspect_ref": round(a.shape[1] / a.shape[0], 4),
        "aspect_render": round(asp_b, 4),
        "aspect_diff": round(asp_b - a.shape[1] / a.shape[0], 4),
        "band_width_diff": [round(n - r, 4) for r, n in zip(pr, pn)],
        "band_max_err": round(max(abs(n - r) for r, n in zip(pr, pn)), 4),
        "centroid_offset": _centroid_offset(a, b),
        "mode": "raw" if raw else ("fit_both" if fit == "both" else "fit_height"),
    }
    if parts:
        p_ref, p_ren = _parts(rr, rm, parts, part_tol), _parts(nr, nm, parts, part_tol)
        deltas = {}
        for k in parts:
            if p_ref.get(k) and p_ren.get(k):
                deltas[k] = {f: round(p_ren[k][f] - p_ref[k][f], 3) for f in ("x0", "x1", "y0", "y1", "area")}
            else:
                deltas[k] = {"ref": p_ref.get(k) is not None, "render": p_ren.get(k) is not None}
        res["parts_ref"], res["parts_render"], res["parts_delta"] = p_ref, p_ren, deltas
    os.makedirs(out_dir, exist_ok=True)
    h, w = diff.shape[:2]
    img = bpy.data.images.new(name + "_diff", w, h, alpha=True)
    img.pixels = diff[::-1].ravel().tolist()
    img.filepath_raw = os.path.join(out_dir, name + "_diff.png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return res
```
