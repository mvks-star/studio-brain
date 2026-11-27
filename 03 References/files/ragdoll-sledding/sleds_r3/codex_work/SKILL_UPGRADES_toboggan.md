# Skill upgrades — Toboggan

- Wrong: feed a side crop with a neutral ground shadow directly to `bl_compare` -> Right: generate a documented alpha color matte from the supplied crop, excluding only the neutral shadow while preserving object colors. Why: shadow pixels changed the side bbox/aspect and made the gate measure the floor instead of the sled.

- Wrong: derive the plank mask from every wood pixel below the deck split -> Right: use a lower-band threshold that excludes the lower halves of the legs, then trace the curl. Why: connected leg pixels changed the traced outer loop and introduced false vertical bulges.

- Wrong: approximate the deck/leg silhouette only with repeated boxes -> Right: add a thin outer-side trace of the measured wood union and red seat region, while retaining boxes/plates for the 3D cross-width structure. Why: the reference is recognized by its exact open gaps, curl, and cushion rhythm; traced overlays improved the side silhouette without spending a high-poly shell.

- Wrong: scale the whole object to fix side aspect without checking the top -> Right: use a measured Z-only correction and re-gate the top footprint separately. Why: the toboggan's width/length ratio is independently constrained by the top crop.

- Wrong: reload temporary turntable frames after `bl_qa.review` -> Right: use the `review()` outputs directly; it composes the requested turntable sheet after rendering temporary frames. Why: the helper cleans up `_tt*.png` files before the caller continues.

- Wrong: claim a gate from bbox-fitting alone -> Right: record the method next to every score and keep the side shadow-matted result in the report. Why: bbox normalization can hide real aspect/placement problems and is not interchangeable with a world-registered silhouette.

