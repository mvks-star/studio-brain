# Lessons — sleds r3 pilot

- `reference crop selection -> fixed fourth-column crops at 825:1100 with hero 20:275, side 295:465, top 450:768`; this made the held-out hero and measured build views reproducible before modelling.
- `side view alone -> side + top audit measurements`; the top crop exposed the sleigh's narrow 0.58 width/length ratio and prevented a boxy, over-wide hull.
- `straight bars for curls -> sweep outlines and kit.handle_arc geometry`; the signature scrolls and runner front curls must change the silhouette, so they stay as real geometry.
- `set up lights/world -> call lpm.reset(wipe_scene=True) -> reset first, then set up the render scene`; otherwise the comparison renders are black even though the model exists.
- `single concave ribbon ngon -> independent four-point sweep segments`; Blender's cap triangulation produced large false gold panels that only appeared in the held-out hero.
- `trust one flattering hero -> inspect hero plus side/top diffs`; the hero caught the trim failure while `bl_compare` still returned usable top/side numbers.
- `hard-code BLENDER_EEVEE_NEXT -> choose the enum exposed by the installed Blender`; this machine's Blender 5.3 exposes `BLENDER_EEVEE`.
- `export after finish_roblox through stale view-layer iteration -> select from live scene objects`; Blender 5.3 can expose a `None` view-layer slot after source objects are removed.
