---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/scripts/lpm_trace.py"
lines: 298
---
> Код из `rstudio-skills/blender-image-to-3d/scripts/lpm_trace.py` (2026-12-06, 62ff3a5, 298 строк). Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

```python
"""
lpm_trace.py (studio-brain) - trace reference silhouettes into lpm outlines, the way artists trace a reference
(references/modeling-craft.md). Runs inside Blender, numpy only. Import next to lpm:

    import lpm, lpm_trace as tr
    rgb = tr.load(r"...\\Sleigh_side.png")                        # top-down RGB 0..255
    m = tr.mask(rgb, colours=[(200, 30, 30)], tol=110)            # or tr.mask(rgb) = everything but the background
    loops = tr.loops(m, step=2)                                   # [outer, hole, hole...] pixel loops (x right, y down)
    fit = tr.Fit(m, length=7.5, axis="x", flip_x=True)            # px -> units from the mask bbox (front on the right -> -Y)
    outer = fit.pts(tr.simplify(loops[0], 2.0))                   # [(u, v)] in units, v up, ground at 0
    part = tr.sweep_x("side_L", outer, holes, x0, x1, color)      # (y, z) outline extruded along X (side panels, tubs)
    trim = tr.curve_tube("trim", [(x, y, z), ...], 0.06, color)    # gold edges, runners, scroll curls
    spiral = tr.spiral((cy, cz), 0.05, 0.25, 1.5)                 # 2D points of a scroll curl
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import lpm


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    return (px[..., :3] * 255.0).round(), px[..., 3]


def background(rgb):
    c = np.concatenate([rgb[:10, :10].reshape(-1, 3), rgb[:10, -10:].reshape(-1, 3), rgb[-10:, :10].reshape(-1, 3), rgb[-10:, -10:].reshape(-1, 3)])
    return np.median(c, axis=0)


def mask(rgb, colours=None, tol=90, bg_tol=45):
    """colours=None: every pixel that differs from the corner background. Else pixels within `tol` (sum of abs diff)
    of any listed colour (and not background)."""
    if isinstance(rgb, tuple):
        rgb = rgb[0]
    fg = np.abs(rgb - background(rgb)).sum(axis=2) > bg_tol
    if colours is None:
        return fg
    d = np.min(np.stack([np.abs(rgb - np.array(c, np.float32)).sum(axis=2) for c in colours]), axis=0)
    return fg & (d < tol)


def _components(m):
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    sizes = {}
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        n += 1
        stack = [(y0, x0)]
        lab[y0, x0] = n
        cnt = 0
        while stack:
            y, x = stack.pop()
            cnt += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
        sizes[n] = cnt
    return lab, sizes


def largest(m, min_frac=0.0):
    """Keep the largest 4-connected component (plus others bigger than min_frac of it)."""
    lab, sizes = _components(m)
    if not sizes:
        return m
    big = max(sizes.values())
    keep = [k for k, s in sizes.items() if s == big or (min_frac and s >= big * min_frac)]
    return np.isin(lab, keep)


_N8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def _trace(m):
    """Moore-neighbour boundary of the component containing the first raster pixel; returns [(x, y)]."""
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return []
    i = np.lexsort((xs, ys))[0]
    start = (ys[i], xs[i])
    h, w = m.shape

    def on(y, x):
        return 0 <= y < h and 0 <= x < w and m[y, x]

    pts = [start]
    cur, back = start, 6
    for _ in range(4 * m.sum() + 10):
        found = False
        for k in range(8):
            d = (back + 1 + k) % 8
            ny, nx = cur[0] + _N8[d][0], cur[1] + _N8[d][1]
            if on(ny, nx):
                back = (d + 4) % 8
                cur = (ny, nx)
                found = True
                break
        if not found or (cur == start and len(pts) > 2):
            break
        pts.append(cur)
    return [(int(x), int(y)) for y, x in pts]


def loops(m, step=1, min_hole=30, keep_largest=True):
    """[outer, hole1, hole2, ...] boundary loops of the (largest) shape, pixel coords (x right, y down).
    `step` downsamples first (2 = half resolution, faster). Holes = background regions not touching the border."""
    if step > 1:
        m = m[::step, ::step]
    if keep_largest:
        m = largest(m)
    out = [[(x * step, y * step) for x, y in _trace(m)]]
    bgm = ~m
    lab, sizes = _components(bgm)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    for k, s in sorted(sizes.items(), key=lambda kv: -kv[1]):
        if k in border or s < min_hole / (step * step):
            continue
        hole = lab == k
        out.append([(x * step, y * step) for x, y in _trace(hole)])
    return out


def simplify(pts, eps):
    """Ramer-Douglas-Peucker for a closed loop (eps in pixels)."""
    if len(pts) < 4:
        return pts
    p = np.array(pts, np.float64)
    a = 0
    b = int(np.argmax(((p - p[0]) ** 2).sum(axis=1)))

    def rdp(seg):
        if len(seg) < 3:
            return seg.tolist()
        s, e = seg[0], seg[-1]
        d = e - s
        n = math.hypot(*d) or 1e-9
        dist = np.abs(d[0] * (seg[:, 1] - s[1]) - d[1] * (seg[:, 0] - s[0])) / n
        i = int(np.argmax(dist))
        if dist[i] > eps:
            return rdp(seg[:i + 1])[:-1] + rdp(seg[i:])
        return [s.tolist(), e.tolist()]

    first = rdp(p[a:b + 1])
    second = rdp(np.vstack([p[b:], p[:1]]))
    res = first[:-1] + second[:-1]
    return [(float(x), float(y)) for x, y in res]


class Fit:
    """Maps pixel coords of a mask to model units. The mask bbox spans `length` units along its image width
    (axis='x') or height (axis='y'). Output (u, v): u along the image width (flip_x mirrors it, e.g. front on the image
    right -> negative Y), v up from the bbox bottom (ground = 0) or centred (centre_v=True, for top/front views)."""

    def __init__(self, m, length, axis="x", flip_x=False, centre_u=True, centre_v=False, scale=None):
        ys, xs = np.nonzero(m)
        self.x0, self.x1, self.y0, self.y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        span = (self.x1 - self.x0) if axis == "x" else (self.y1 - self.y0)
        self.s = scale or (length / span)
        self.flip, self.cu, self.cv = flip_x, centre_u, centre_v

    def pt(self, x, y):
        u = (x - (self.x0 + self.x1) / 2 if self.cu else x - self.x0) * self.s
        v = (self.y1 - y) * self.s if not self.cv else ((self.y0 + self.y1) / 2 - y) * self.s
        return (-u if self.flip else u, v)

    def pts(self, loop):
        return [self.pt(x, y) for x, y in loop]

    def size(self):
        return ((self.x1 - self.x0) * self.s, (self.y1 - self.y0) * self.s)


def _area(loop):
    return 0.5 * sum(loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1] for i in range(len(loop)))


def sweep_x(name, outer, holes=(), x0=-0.05, x1=0.05, color=0):
    """(y, z) outline (+ holes) extruded along X from x0 to x1. Concave and holed outlines are capped correctly."""
    bm = bmesh.new()
    loops_ = [list(outer)] + [list(h) for h in holes if len(h) >= 3]
    lv0, lv1 = [], []
    for lp in loops_:
        a = [bm.verts.new(Vector((x0, y, z))) for y, z in lp]
        b = [bm.verts.new(Vector((x1, y, z))) for y, z in lp]
        lv0.append(a)
        lv1.append(b)
        n = len(lp)
        for i in range(n):
            try:
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            except ValueError:
                pass
    flat0 = [v for lp in lv0 for v in lp]
    flat1 = [v for lp in lv1 for v in lp]
    flat2 = [Vector((y, z)) for lp in loops_ for y, z in lp]
    for tri in tessellate_polygon([[Vector((0, y, z)) for y, z in lp] for lp in loops_]):
        a2, b2, c2 = (flat2[k] for k in tri)
        if abs((b2 - a2).cross(c2 - a2)) < 1e-7:
            continue
        try:
            bm.faces.new([flat0[k] for k in tri])
            bm.faces.new([flat1[k] for k in reversed(tri)])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return lpm._object(name, bm, color)


def offset(loop, d):
    """Offset a closed 2D loop by d (positive = outward for a counter-clockwise loop)."""
    if _area(loop) < 0:
        d = -d
    n = len(loop)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(loop[i - 1]), Vector(loop[i]), Vector(loop[(i + 1) % n])
        e1, e2 = (p1 - p0), (p2 - p1)
        n1 = Vector((e1.y, -e1.x)).normalized() if e1.length > 1e-9 else Vector((0, 0))
        n2 = Vector((e2.y, -e2.x)).normalized() if e2.length > 1e-9 else Vector((0, 0))
        nn = n1 + n2
        if nn.length < 1e-6:
            nn = n1
        nn.normalize()
        k = max(0.4, nn.dot(n1)) if n1.length else 1
        q = p1 + nn * (d / k)
        out.append((q.x, q.y))
    return out


def resample(pts, step, closed=False):
    """Even spacing along a polyline (units)."""
    p = [Vector(x) for x in pts] + ([Vector(pts[0])] if closed else [])
    out = [p[0]]
    carry = 0.0
    for a, b in zip(p, p[1:]):
        seg = (b - a).length
        t = step - carry
        while t <= seg:
            out.append(a.lerp(b, t / seg))
            t += step
        carry = seg - (t - step)
    return [tuple(v) for v in out]


def spiral(centre, r_in, r_out, turns, n=None, start_deg=0.0, cw=False):
    """2D Archimedean spiral points from r_in to r_out (a scroll curl)."""
    n = n or max(8, int(10 * turns))
    s = -1 if cw else 1
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(start_deg) + s * 2 * math.pi * turns * t
        r = r_in + (r_out - r_in) * t
        pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)))
    return pts


def curve_tube(name, pts3d, radius, color=0, resolution=1, closed=False, fill_caps=True):
    """Tube along a 3D polyline (Blender curve with bevel_depth -> mesh, no bpy.ops). resolution = bevel segments per
    quarter (1 -> 8-sided tube, 0 -> 4-sided)."""
    cu = bpy.data.curves.new(name + "_cu", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = resolution
    cu.use_fill_caps = fill_caps
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts3d) - 1)
    for p, c in zip(sp.points, pts3d):
        p.co = (c[0], c[1], c[2], 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return lpm._object(name, bm, color)
```
