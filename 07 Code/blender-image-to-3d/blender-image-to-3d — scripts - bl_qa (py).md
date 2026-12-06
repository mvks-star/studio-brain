---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/scripts/bl_qa.py"
lines: 245
---
> Код из `rstudio-skills/blender-image-to-3d/scripts/bl_qa.py` (2026-12-06, 62ff3a5, 245 строк). Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

```python
"""
BL QA (studio-brain, runs INSIDE Blender, numpy only). Ideas from ozanzeng/blender-LPM-skill (MIT):
inspect_scene/gate_report gates, beauty_render and turntable, rewritten for a live MCP session and Roblox.

    g = {}; exec(open(r"<skill>/scripts/bl_qa.py", encoding="utf-8").read(), g)
    rep = g["gates"]("SledGameReady", budget=1500, moving=("Wheel",))     # collection name or list of objects
    g["review"]("SledGameReady", r"<out_dir>", "sled")                    # <name>_hero.png + <name>_turntable.png

gates(): hard = budget, rotation/scale applied, base on z=0, no empty material slots, no degenerate faces,
no loose vertices; warn = non-manifold edges, objects with more than one material on static meshes
(Roblox rule: one mesh per material), moving parts whose origin sits outside their bounds.
review(): EEVEE, 3 suns with soft shadows, ground plane, three-quarter hero + 8-frame 360 turntable sheet,
for the owner's close-up review (FLAT renders hide struts and seams).
"""
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector


def _objs(target):
    if isinstance(target, str):
        col = bpy.data.collections[target]
        return [o for o in col.all_objects if o.type == "MESH"]
    return [o for o in target if o.type == "MESH"]


def gates(target, budget=None, moving=(), ground_tol=0.02):
    objs = _objs(target)
    rows, tris_total, zmin = [], 0, 1e9
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        tris = len(me.loop_triangles)
        tris_total += tris
        mw = o.matrix_world
        zmin = min(zmin, min((mw @ v.co).z for v in me.vertices)) if len(me.vertices) else zmin
        bm = bmesh.new()
        bm.from_mesh(me)
        degenerate = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        nonman = sum(1 for e in bm.edges if not e.is_manifold)
        bm.free()
        is_moving = any(o.name.startswith(m) for m in moving)
        rot_ok = all(abs(a) < 1e-5 for a in o.rotation_euler)
        scale_ok = all(abs(s - 1) < 1e-5 for s in o.scale)
        empty_slots = sum(1 for s in o.material_slots if s.material is None) + (1 if len(o.material_slots) == 0 else 0)
        row = {"object": o.name, "tris": tris, "moving": is_moving, "rotation_applied": rot_ok, "scale_applied": scale_ok,
               "empty_slots": empty_slots, "degenerate": degenerate, "loose_verts": loose, "nonmanifold_edges": nonman,
               "materials": len(o.material_slots)}
        if is_moving and len(me.vertices):
            vs = [v.co for v in me.vertices]
            inside = all(min(v[i] for v in vs) - 1e-4 <= 0 <= max(v[i] for v in vs) + 1e-4 for i in range(3))
            row["pivot_inside_bounds"] = inside
        rows.append(row)
    hard = []
    if budget and tris_total > budget:
        hard.append(f"budget {tris_total} > {budget}")
    if abs(zmin) > ground_tol:
        hard.append(f"base z = {round(zmin, 4)} (must be 0)")
    for r in rows:
        for k in ("rotation_applied", "scale_applied"):
            if not r[k]:
                hard.append(f"{r['object']}: {k} false")
        for k in ("empty_slots", "degenerate", "loose_verts"):
            if r[k]:
                hard.append(f"{r['object']}: {k} {r[k]}")
    warn = []
    for r in rows:
        if r["nonmanifold_edges"]:
            warn.append(f"{r['object']}: {r['nonmanifold_edges']} non-manifold edges")
        if not r["moving"] and r["materials"] > 1:
            warn.append(f"{r['object']}: static mesh with {r['materials']} materials (Roblox rule: one mesh per material)")
        if r.get("pivot_inside_bounds") is False:
            warn.append(f"{r['object']}: pivot outside its bounds")
    return {"pass": not hard, "tris": tris_total, "budget": budget, "hard_fail": hard, "warn": warn, "objects": rows}


def _setup(objs, size):
    sc = bpy.context.scene
    keep = {o.name for o in objs}
    hidden = []
    for o in sc.objects:
        if o.type in ("MESH", "LIGHT") and o.name not in keep and not o.hide_render:
            o.hide_render = True
            hidden.append(o.name)
    lo = Vector((min((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)))
    hi = Vector((max((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)))
    center, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.01)
    made = []
    ground = bpy.data.objects.new("_qa_ground", bpy.data.meshes.new("_qa_ground"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=radius * 6)
    bmesh.ops.translate(bm, vec=(center.x, center.y, lo.z - 0.001), verts=bm.verts)
    bm.to_mesh(ground.data); bm.free()
    gm = bpy.data.materials.get("_qa_ground") or bpy.data.materials.new("_qa_ground")
    gm.diffuse_color = (0.55, 0.6, 0.68, 1)
    ground.data.materials.append(gm)
    sc.collection.objects.link(ground); made.append(ground)
    for i, (az, el, en) in enumerate(((-40, 50, 3.0), (130, 35, 1.2), (60, 70, 0.8))):
        ld = bpy.data.lights.new(f"_qa_sun{i}", "SUN")
        ld.energy = en
        ld.angle = math.radians(8)
        lo_ = bpy.data.objects.new(f"_qa_sun{i}", ld)
        lo_.rotation_euler = (math.radians(90 - el), 0, math.radians(az + 90))
        sc.collection.objects.link(lo_); made.append(lo_)
    cd = bpy.data.cameras.new("_qa_cam")
    cd.lens = 50
    cam = bpy.data.objects.new("_qa_cam", cd)
    sc.collection.objects.link(cam); made.append(cam)
    old = (sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.film_transparent, sc.render.filepath)
    sc.camera = cam
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = size, int(size * 0.75)
    sc.render.film_transparent = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    return sc, cam, center, radius, made, hidden, old


def _restore(sc, made, hidden, old):
    for o in made:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Light):
                bpy.data.lights.remove(data)
            elif isinstance(data, bpy.types.Camera):
                bpy.data.cameras.remove(data)
    for n in hidden:
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = False
    sc.camera, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.film_transparent, sc.render.filepath = old


def _shoot(sc, cam, center, radius, az, el, path):
    d = radius * 3.2
    a, e = math.radians(az), math.radians(el)
    cam.location = center + Vector((d * math.cos(e) * math.cos(a), d * math.cos(e) * math.sin(a), d * math.sin(e)))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def review(target, out_dir, name, size=900, hero_az=-55, hero_el=22, frames=8):
    objs = _objs(target)
    os.makedirs(out_dir, exist_ok=True)
    sc, cam, center, radius, made, hidden, old = _setup(objs, size)
    paths = []
    try:
        hero = os.path.join(out_dir, f"{name}_hero.png")
        _shoot(sc, cam, center, radius, hero_az, hero_el, hero)
        tiles = []
        for i in range(frames):
            p = os.path.join(out_dir, f"_{name}_tt{i}.png")
            _shoot(sc, cam, center, radius, -90 + 360 * i / frames, 18, p)
            img = bpy.data.images.load(p, check_existing=False)
            w, h = img.size
            tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4))
            bpy.data.images.remove(img)
            os.remove(p)
        cols = 4
        rows = math.ceil(frames / cols)
        h, w = tiles[0].shape[:2]
        sheet = np.ones((rows * h, cols * w, 4), np.float32)
        for i, t in enumerate(tiles):
            r, c = divmod(i, cols)
            sheet[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = t
        im = bpy.data.images.new(f"{name}_turntable", cols * w, rows * h, alpha=True)
        im.pixels = sheet.ravel().tolist()
        im.filepath_raw = os.path.join(out_dir, f"{name}_turntable.png")
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
        paths = [hero, os.path.join(out_dir, f"{name}_turntable.png")]
    finally:
        _restore(sc, made, hidden, old)
    return paths


def ortho_views(target, out_dir, name, views=("side", "top", "front"), size=1024, side_from="-X", margin=1.08):
    """Gate renders for bl_compare: Workbench FLAT, material colours, transparent film (alpha mask, no shadows or grey
    background in the silhouette), orthographic, framed on the target bounds. side_from='-X' puts the -Y front on the
    image right, '+X' on the left; top has the front (-Y) at the image top. Writes <out>/<name>_<view>.png."""
    objs = _objs(target)
    sc = bpy.context.scene
    keep = {o.name for o in objs}
    hidden = [o.name for o in sc.objects if o.type == "MESH" and o.name not in keep and not o.hide_render]
    for n in hidden:
        bpy.data.objects[n].hide_render = True
    lo = Vector((min((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)))
    hi = Vector((max((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)))
    c, ext = (lo + hi) / 2, hi - lo
    cd = bpy.data.cameras.new("_qa_ortho")
    cd.type = "ORTHO"
    cd.clip_end = 10000
    cam = bpy.data.objects.new("_qa_ortho", cd)
    sc.collection.objects.link(cam)
    sh = sc.display.shading
    old = (sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y,
           sc.render.filepath, sh.light, sh.color_type, sh.show_object_outline, sc.view_settings.view_transform)
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sh.light, sh.color_type, sh.show_object_outline = "FLAT", "MATERIAL", False
    sc.view_settings.view_transform = "Standard"
    d = ext.length * 4 + 10
    sx = 1 if side_from == "+X" else -1
    setup = {
        "side": ((c.x + sx * d, c.y, c.z), (math.pi / 2, 0, math.pi / 2 if sx > 0 else -math.pi / 2), max(ext.y, ext.z), ext.y / max(ext.z, 1e-6)),
        "front": ((c.x, c.y - d, c.z), (math.pi / 2, 0, 0), max(ext.x, ext.z), ext.x / max(ext.z, 1e-6)),
        "back": ((c.x, c.y + d, c.z), (math.pi / 2, 0, math.pi), max(ext.x, ext.z), ext.x / max(ext.z, 1e-6)),
        "top": ((c.x, c.y, c.z + d), (0, 0, math.pi), max(ext.x, ext.y), ext.x / max(ext.y, 1e-6)),
    }
    out = {}
    try:
        for v in views:
            loc, rot, span, aspect = setup[v]
            cam.location, cam.rotation_euler = loc, rot
            if aspect >= 1:
                sc.render.resolution_x, sc.render.resolution_y = size, max(16, int(size / aspect))
            else:
                sc.render.resolution_x, sc.render.resolution_y = max(16, int(size * aspect)), size
            cd.ortho_scale = span * margin
            p = os.path.join(out_dir, f"{name}_{v}.png")
            os.makedirs(out_dir, exist_ok=True)
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            out[v] = p
    finally:
        (sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y,
         sc.render.filepath, sh.light, sh.color_type, sh.show_object_outline, sc.view_settings.view_transform) = old
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(cd)
        for n in hidden:
            if n in bpy.data.objects:
                bpy.data.objects[n].hide_render = False
    return out
```
