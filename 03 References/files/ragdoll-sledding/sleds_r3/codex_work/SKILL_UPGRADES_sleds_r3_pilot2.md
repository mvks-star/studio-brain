# Skill upgrades from sleds_r3 pilot 2

- Wrong: use a closed sweep polygon that includes both the outer S curve and a
  curled inner loop. Right: use one simple non-self-intersecting silhouette for
  the main panel, then add the curl as a separate arc/sweep. Why: LPM cap
  tessellation can legally fill a self-intersecting polygon's convex regions,
  destroying the reference's negative space and IoU.

- Wrong: use `prism(..., rotate=90)` as if the rotate parameter changes the
  prism's vertical axis. Right: make a horizontal support with `grid_box`, or
  rotate the mesh data explicitly around Y after creation. Why: this prevents
  false vertical bars that poison front/back comparisons.

- Wrong: budget each decorative part independently and only inspect the final
  merged count. Right: reserve a triangle budget for repeated gold ribbons and
  arcs before coding, with a hard running estimate for each builder. Why: ornate
  trim can consume more triangles than the main body and can create merge
  topology problems.

- Wrong: fit the front view to its own width when the task says side+top are the
  anchors. Right: compute all four ratios first, select the instructed anchors,
  and record the predicted front/back mismatch in the audit/report. Why: it
  avoids chasing contradictory generated views and preserves the measured top
  silhouette.
