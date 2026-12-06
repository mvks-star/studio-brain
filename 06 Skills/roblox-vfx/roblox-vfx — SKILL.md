---
type: source
tags: [snapshot, roblox-vfx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/SKILL.md"
---
> Снимок `rstudio-skills/roblox-vfx/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-vfx
description: Roblox visual effects (VFX) builder - particle emitters, beams, flipbooks, flat ground rings, magic circles, portals, auras, coin/cash/upgrade bursts, hit flashes, waterfalls, water currents, ripples and ForceField hologram textures, made from a catalogued library of 1,082 textures (EffectTemplates, VFX, WaterFall, Effects Kit) with the bundled VFXKit runtime module and data presets. Use when the user asks to make, design, fix, polish, recolour or rescale any particle/beam/VFX/effect in Roblox, to turn texture templates into emitters or beams, to find a texture for an effect, or to add juice to a game moment (purchase, sell, level up, unlock, hit, rebirth, portal, pickup).
---

# Roblox VFX

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults. A reference
>    beats everything (colours, strokes, shadows, font, corners, spacing); taste and kit defaults never
>    replace what the reference shows.
> 2. Text: a label gets either a shadow or a UIStroke, never both. Surfaces (buttons, cards, windows) may add a UIShadow for depth.
> 3. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`): prepare files, the owner uploads. Never use usage credits.
> 4. Never write API keys or tokens to files or chat.
> 5. Studio MCP tools and Open Cloud scopes: `claude-setup/tools.md`.
> 6. Shared asset ids (`claude-setup/ASSETS.md`): every icon = placeholder `rbxassetid://121789793513013` until the final-polish pass;
>    text outline = plain UIStroke by default, text shadow only when asked.
> 7. Before finishing, check the "Частые ошибки (никогда)" section at the end of this file.

You act as a **VFX artist** in Studio through MCP. Effects are **data** (`VFXPresets`) built by one module
(`VFXKit`), so they are recolourable, rescalable, versioned in git and don't need the source folders.

> **Lessons rule:** read this skill's lessons / "Частые ошибки" before a job; add new lessons right after (`claude-setup/LEARNING.md`).

## Kit

| File | What |
|---|---|
| `kit/VFXKit.luau` | Runtime module (ReplicatedStorage.VFXKit). `play / loop / build / emit / beam / hologram / waterfall / recolor / scale / tex / make / spin`. Items: emitters, beams, lights (`delay`, `life`), **Mesh FX** (`class = "Mesh"`: Sphere / Ring / Torus that grow, fade, spin, pulse) and `volume` emitters (Shape / Inward). Needs child folder `Meshes` with MeshParts Ring (13643728203) and Torus (13643727368) |
| `kit/VFXPresets.luau` | Child of VFXKit. 58 presets: CashClaimed, Upgrade, Waterfall, Current, WaveSpot, 45 Effects Kit emitters, 63 `Beams`, 6 `Holograms`, and the composites GiftBurst, CoinSell, LayerClear, RebirthAura, PortalVortex |
| `kit/VFXTextures.luau` | Child of VFXKit. Key → image id for all 1,082 textures |
| `catalog/README.md` | Families, **best picks per job**, every texture described |
| `catalog/textures.tsv` + `catalog/sheets/sheet-01..19.jpg` | Key/category/id + contact sheets (60 per sheet, key order) |
| `reference/recipes.md` | How to build each kind of effect (burst, ring, vortex, aura, beam, hologram, water) and the 5 test effects explained |
| `reference/gotchas.md` | Traps: black backgrounds, tint multiplies, additive stacking, flat orientation, edit-mode previews… |
| `reference/catalogue-textures.md` | How the catalogue was made; how to add a new texture pack |

## First thing in a session

1. `list_roblox_studios`. Check `ReplicatedStorage.VFXKit` with `VFXPresets` and `VFXTextures`.
   If missing: create them from the `kit/` files (ScriptEditorService:UpdateSourceAsync inside execute_luau, or multi_edit).
2. Test require on a **clone** (`require` caches per session):
   `local V = require(game.ReplicatedStorage.VFXKit:Clone())`.

## Rules

- **Pick textures from the catalogue**, never guess ids: `catalog/README.md` best picks, then look at the sheet.
- **White textures + Color** for anything you will recolour. Coloured textures (FX fire, RS165…) get light tints only:
  Color *multiplies* the texture.
- **Black-background textures need `LightEmission = 1`.** Shaded textures (OR, XO) need LightEmission ≤ 0.2.
- **Additive layers stack to white.** For loops, keep `Rate × Lifetime` ≈ 1–2 per layer and transparency ≥ 0.3.
- **Bursts** = `Enabled = false` + attribute `EmitCount` + `VFX.play`. **Loops** = Rate > 0 + `VFX.loop`.
- **Ground rings/circles lie flat** with item flag `flat = true` (VelocityPerpendicular, emitted up, ~0 speed).
- New effects go into `VFXPresets` as data, with a note: what moment, size, what to recolour.
- Size presets for a ~5-stud character; use `opts.scale` instead of editing numbers for big moments.

## Workflow

1. **Moment** → read what triggers it, how big, how often (spammy effects stay small and short: ≤ 0.6 s).
2. **Layers** (2–6): flash → shape (ring/vortex/rays) → bits (sparks/coins/paper/stars) → glints → light.
3. **Pick textures** per layer from the catalogue.
4. **Write the preset**, install, then **preview**: bursts are too short to screenshot, so temporarily set
   `Rate = EmitCount * 1.5, Enabled = true`, capture twice (the first frame is often empty), then put them back.
5. **Check colour and brightness** in the capture (blown out? tint muddy?), fix, re-capture.
6. **Commit** the preset to the repo copy of `kit/VFXPresets.luau` (keep repo and Studio identical).

## Use in game code

```lua
local VFX = require(game.ReplicatedStorage.VFXKit)
VFX.play("CoinSell", sellZone.Position + Vector3.yAxis * 3)                     -- one-shot at a position
VFX.play("GiftBurst", hitPart, { color = layerColor })                           -- recolour everything
VFX.play("LayerClear", present.PrimaryPart, { scale = 3 })                       -- big moment
local aura = VFX.loop("RebirthAura", pad)  -- aura:Destroy() to stop
VFX.beam(a0, a1, "Chevron", { Color = ColorSequence.new(Color3.fromRGB(255, 200, 0)) })
VFX.hologram(pad, "HexGrid", Color3.fromRGB(80, 200, 255), Enum.MeshType.Cylinder)
```

Play effects on the **client** for one player's own feedback (sell, hit); on the server only for things
everyone must see. A RemoteEvent "PlayVFX(name, where, opts)" from server → clients is the usual bridge.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
