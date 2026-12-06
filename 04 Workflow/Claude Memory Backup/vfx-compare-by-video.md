---
name: vfx-compare-by-video
description: "Match effects to a reference with Studio video_capture + ffmpeg numbers, not many screenshots; iterate until close, click test last"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-11-21T11:13:30.176Z
---

To match a VFX to a reference, record a video in Play (`video_capture`) and compare with ffmpeg (`video-breakdown/scripts/vcompare.pl` + `examples/IceRecorder.luau`), reading the number table first and one sheet only when needed. Iterate: fix the 3 biggest gaps → record → compare, until every moment is within ~30 %. The click-to-play test comes only at the very end.

**Why:** the owner called "build from memory, check once" a bad analysis, and saw per-moment screenshots as slow and token-heavy. The video route measured ~3–4× cheaper per pass (21.11, IceSlam).

But numbers are not the point: the owner rejected a numerically matched IceSlam made of parts. VFX = many particle layers (flipbooks, flashes, rings, smoke, sparks, ground decals), as in pro cards (VFXmith library), with meshes only as a base. Get the layer set right first, compare second.

**How to apply:** any "make it like this reference" VFX task. Patch code in Edit with `multi_edit` (diff only), then restart Play. Details and pitfalls are in the vault note "VFX Compare Loop". Related: [[studio-plugin-detection]].
