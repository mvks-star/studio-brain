---
type: source
tags: [snapshot, roblox-vfx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/reference/catalogue-textures.md"
---
> Снимок `rstudio-skills/roblox-vfx/reference/catalogue-textures.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

# How the catalogue was made (and how to add a pack)

1. In Studio, walk the source folder; for each Decal/Texture/emitter/beam collect the image id (digits only), keyed
   `<PREFIX><index>` in GetDescendants order per category. Emitters/beams: serialize non-default properties
   into Lua table literals (C/V2/V3/NR/NS/CS helpers) → that is the preset data.
2. Thumbnails: `https://thumbnails.roblox.com/v1/assets?assetIds=<up to 100 ids>&size=150x150&format=Png`
   (generic User-Agent, no personal data). Download the PNGs.
3. Contact sheets: PowerShell `System.Drawing` montage, 10 × 6 tiles of 100 px on a dark grey background with the key
   printed under each tile (white textures need a dark background to be seen). No Python/Node needed.
   (The in-app browser stopped rendering screenshots after a few pages: the image montage is more reliable.)
4. Read every sheet; write a family line per prefix (what each key shows, `(black)` for opaque backgrounds,
   `(colour)` for pre-coloured textures) into `catalog/README.md`; pick best picks per job.
5. Regenerate `kit/VFXTextures.luau` and `catalog/textures.tsv`.
