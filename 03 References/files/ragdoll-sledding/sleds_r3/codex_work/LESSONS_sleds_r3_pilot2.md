# Lessons — sleds_r3 pilot 2

- Problem: relying on a concave S polygon with a curl loop made the sweep fill
  the wrong interior region. What worked: keep the red side panel a single
  non-self-intersecting boundary and put curls in separate `handle_arc` geometry.
  The side IoU improved from 0.461 to 0.575 after this construction change.

- Problem: intended horizontal cross bars were authored as vertical prisms by
  assuming `prism(..., rotate=90)` changed the cylinder axis. What worked:
  author cross bars as `grid_box` slabs with X length and small Z height. This
  removed the worst front-view band error (front `band_max_err` 0.8243 to 0.1992).

- Problem: the reference aspect conflict is real: top width predicts a wider
  front/back than the supplied front/back views. What worked: build length and
  width from side+top as the task directs, and report the front/back mismatch
  instead of distorting the top view.

- Problem: many short ribbon segments plus repeated low-poly arcs exceed the
  2,000-triangle sled budget and can merge into non-manifold/degenerate gold.
  What worked: lowering arc segment counts and removing only non-signature end
  loops reduced the build from 3,204 to 2,492 tris, but a future pass must weld
  or simplify the gold network before export.

- Problem: a material beauty render can hide silhouette errors. What worked:
  use `bl_qa.ortho_views(..., side_from="-X")` and `bl_compare` for the four
  reference views, while keeping the EEVEE hero/turntable only for owner review.
