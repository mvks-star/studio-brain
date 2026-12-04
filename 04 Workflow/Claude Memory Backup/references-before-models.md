---
name: references-before-models
description: "Models and maps are NEVER invented — first reference images (owner generates in ChatGPT/Gemini from my grouped prompts), then build from them with the skills"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a3006957-e08b-462f-88fa-3112d13fe6a5
  modified: 2026-11-26T10:21:24.315Z
---

Before any 3D model, map or visual build: (1) write grouped reference prompts (one sheet per group: e.g. all sleds on one turnaround sheet, all props on one sheet, map concept + top-down layout), (2) owner generates them in ChatGPT/Gemini and sends them, (3) build strictly from those references using the skills (roblox-map-builder, lowpoly-style, blender-image-to-3d Design Spec: hero → turnaround → spec → build → compare), (4) compare result to the reference before showing. Also use the owner's earlier references in the vault. A map is never a "placeholder" — build it as the real map. **Map visuals, props and buildings are modelled in Blender (meshes), never assembled from Studio Parts** — the owner calls Part-built maps ugly (26.11). Studio is only for gameplay collision (simple invisible parts), placement of the uploaded meshes, lighting and scripts.

**Why:** 26.11 I (and a subagent) invented 23 models and a gray-box map without references or skills; the owner was angry — this was an agreed workflow ("сначала генерируем референсы, потом по ним делаем").

**How to apply:** for every visual task: grouped prompts first, wait for images, then build; subagent briefs must include the reference images and the skill to follow. Related: [[reference-reply-format]], [[check-before-asking]].
