---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/RUNPLACE-VISUAL.md"
---
> Снимок `r-projects/Unwrap-the-Present/RUNPLACE-VISUAL.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Run place "The Living Room": visual design + reference prompts

> Written 2026-11-05, before building. Mechanics are in [[Unwrap THE Present — DESIGN|DESIGN.md]] §3. This file is about how it
> **looks** and where things **are**. Reference images come from Gemini using the prompts below; they're
> for mood, colours, shapes and layout, not to be copied 1:1.

## 1. Concept: you're toy-sized in a giant living room

- **Scale:** players are toy-sized in a family living room on Christmas Eve, and everything is about **12×**:
  - the sofa is 60 studs long and the fireplace 70 wide;
  - the Christmas tree is 110 tall;
  - the present (60 × 60 × 60) sits on the round rug in the middle and towers over everyone.
- **Why this framing:**
  - the room's walls are a natural boundary;
  - the furniture works as landmarks ("sell at the fireplace", "shop under the tree");
  - the scale sells "a present as big as a house";
  - it continues the lobby's winter mood: snow is outside the window, warmth is inside.
- **Mood:** cozy and magical, not horror. The fireplace gives warm orange light, the tree adds fairy lights,
  and cool blue moonlight comes through the windows. There's a soft shadow under the present.
- **Style:** the same low-poly stylized look as the lobby. Chunky shapes with soft bevels, bright saturated
  colours, flat materials. It's built from the catalogued mesh packs (rounded cubes, cylinders, ramps, rings).

## 2. Layout (top view, north = −Z, studs)

```
 ┌───────────────────────────── north wall: window (snowy night, moon) ─────────────────────────────┐
 │  🎄 Christmas tree (110 tall)          🔥 FIREPLACE (70 wide, stockings)      ▣ SHREDDER (sell)  │
 │  └ ELF WORKSHOP counter (run shop)       mantel: clock, candles             conveyor + coin pile │
 │                                                                                                   │
 │  toy blocks                    ╭──────────── round rug (Ø 120) ────────────╮                      │
 │                                │          🎁 GIANT PRESENT 60×60×60          │      🛋 SOFA (60)    │
 │  nutcracker                    │        (12 layers, active layer = tiles)    │   coffee table:     │
 │  soldiers                      │   toy train track circling the rug          │   TEAM UPGRADES     │
 │                                ╰─────────────────────────────────────────────╯   (cookies & milk)  │
 │                                                                                                   │
 │   ELF HOUSE (helpers spawn)          doormat: SPAWN + "Back to lobby" door        armchair, lamp   │
 └──────────────────────────────────────── south wall: hallway door ─────────────────────────────────┘
 room interior ≈ 280 × 220, walls 140 high (invisible ceiling at ~90)
```

- **Spawn:** the doormat by the hallway door (south). The first view is the present dead ahead, with the Shredder visible to the right.
- **Sell:** the Shredder sits north-east by the fireplace, about 70 studs from the present. That's a short run, but enough that bag size and speed upgrades matter.
- **Shop:** the Elf Workshop counter is built into the base of the Christmas tree (north-west).
- **Team upgrades:** the coffee table by the sofa (east), with cookies and milk on it.
- **Elf house:** a small toy house (south-west), where purchased elves walk out from.
- **Back to lobby:** the hallway door (south), plus the Results screen after the finale.

## 3. The present's 12 layers (what each one looks like)

| # | Layer | Look |
|---|---|---|
| 1 | Tissue paper | Pale pink/white, crumpled, soft |
| 2 | Gift wrap | Red with white snowflakes |
| 3 | Ribbons & bows | Gold and green bands; big bows are "boss tiles" |
| 4 | Tape mess | Yellowish translucent tape criss-crossing brown paper |
| 5 | Bubble wrap | Translucent blue-white bubbles that pop |
| 6 | Cardboard | Brown corrugated, "fragile" stamps (as shapes, no text) |
| 7 | Packing peanuts | White/pastel peanut piles that spill |
| 8 | Wooden crate | Planks with nails |
| 9 | Tangled lights | Dark green wires, multicolour neon bulbs |
| 10 | Steel safe | Grey riveted metal, big dial |
| 11 | Ice block | Clear blue ice, frost |
| 12 | Golden box | Shiny gold, gems, glowing seams, then the finale |

**Tools** (they show in hand and on the shop wall):
1. Bare hands
2. Red knitted mittens
3. Blue scissors
4. Yellow box cutter
5. Green hedge trimmer
6. Orange chainsaw
7. Cyan laser cutter
8. Glowing candy-cane saber

**Elves:** half a player tall, green outfits, red pointy hats with white pom-poms, carrying bundles of paper.

**Finale:**
1. The golden box bursts open with light rays and confetti.
2. A smaller present pops out (the joke).
3. It turns into a giant teddy bear holding a golden key, the Chapter 2 teaser.

## 4. Prompts for Gemini

Use the **same style line** at the start of every prompt so all the images match. Make 2–4 variants of each
and send back the best one. Must-have: **A, B, C**. Nice to have: D–G.

**Style line (paste first):**
> Stylized 3D game concept render in the style of a modern Roblox simulator game: chunky low-poly shapes with soft bevels, bright saturated colors, clean flat materials, soft global illumination, cozy Christmas Eve mood, no realistic textures, no text, no logos, 16:9.

**A. Room overview (layout + mood)**
> A giant cozy family living room seen from a high three-quarter bird's-eye view, as if the players are toy-sized. In the center, on a huge round red-and-cream rug, sits an enormous wrapped present the size of a house: red wrapping paper with white snowflakes, a thick gold ribbon and a big bow on top, with torn paper pieces scattered around. Tiny blocky Roblox-style players, about one twelfth of the present's height, stand around it tearing paper off. On the north wall a giant stone fireplace with a warm fire and stockings; next to it a big red-and-white paper-shredder machine where paper turns into piles of gold coins. In the north-west corner a huge decorated Christmas tree with fairy lights and a small elf workshop counter built into its base. On the east side a giant sofa and a coffee table with cookies and a glass of milk. A tall window shows a snowy night and the moon. A toy train track circles the rug. Wooden plank floor, cream wallpaper with thin red stripes. Warm orange fireplace light mixed with cool blue moonlight.

**B. The present's layers (cutaway)**
> A cutaway 3D render of a giant gift box showing 12 nested layers from the outside in, each layer a slightly smaller box inside the previous one, cut open on one corner like an onion: 1 crumpled pale pink tissue paper, 2 red wrapping paper with white snowflakes, 3 gold and green ribbons and bows, 4 messy criss-crossed yellow packing tape, 5 translucent blue bubble wrap, 6 brown corrugated cardboard, 7 white packing peanuts, 8 wooden crate with nails, 9 tangled Christmas light strings with colorful glowing bulbs, 10 riveted grey steel safe with a dial, 11 clear blue ice block, 12 glowing golden box with gems at the core. Plain soft light-blue background.

**C. The Shredder (sell station)**
> Three-quarter view of a giant toy-like paper shredder machine used as the SELL station: a red and white body with chunky rounded edges, a wide feed slot on top where tiny players throw bundles of torn wrapping paper, a curved pipe spitting shiny gold coins into an overflowing basket, a glowing green light on top, a small conveyor belt in front, a Christmas garland and a red bow on the machine. It stands on a wooden living-room floor next to a fireplace.

**D. Elf Workshop (run shop) + tools**
> A small elf workshop shop counter built into the base of a giant Christmas tree in a living room: a wooden toy-like counter with candy-cane posts and a little roof, and a pegboard wall showing unwrapping tools in a row from weak to strong: red knitted mittens, blue scissors, yellow box cutter, green hedge trimmer, orange chainsaw, futuristic cyan laser cutter, glowing red-and-white candy-cane saber. Two cheerful elf shopkeepers in green outfits and red hats. Warm lantern light.

**E. Layer swatches (for textures)**
> A game material swatch sheet, 4 columns by 3 rows of square tiles with white gutters, each tile showing one stylized surface seen straight on, simple bold shapes readable at small size: crumpled pink tissue paper; red wrapping paper with white snowflakes; gold ribbon with a bow; criss-crossed yellow tape on brown paper; blue bubble wrap; brown corrugated cardboard; white packing peanuts; wooden crate planks with nails; tangled green wires with colorful bulbs; riveted grey steel; clear blue ice with frost; shiny gold with small gems.

**F. Elf helper character sheet**
> A character concept sheet of a tiny Christmas elf helper with blocky stylized proportions (big head, short body): green outfit, red pointy hat with a white pom-pom, pointy ears, rosy cheeks. Three poses: walking, tearing wrapping paper, carrying a big bundle of red paper. Plus three upgrade colour variants: green, blue, gold. White background.

**G. Finale reveal**
> A cinematic moment: the last layer of a giant present, a glowing golden box, bursts open with rays of golden light and confetti. A smaller present pops out and turns into a giant cute teddy bear holding a big golden key. Tiny blocky players cheer around it on a round living-room rug, with a fireplace and Christmas tree in the background. Warm magical lighting.

## 5. How the references will be used

| Image | Used for |
|---|---|
| A | Room proportions, furniture placement, lighting mood. Checked against the layout above |
| B, E | Colours and shapes of each layer's tiles. If you upload E's tiles to Roblox as images, they become real textures on the tiles |
| C, D | The Shredder and the shop counter, built from catalogue shapes |
| F | Elf NPC model (blocky rig built from parts) |
| G | Finale cutscene staging (the Cutscene skill) |

## 6. Reference received

- **A (room overview)**, 2026-11-05: [refs/runplace-A-overview.webp](refs/runplace-A-overview.webp). Kept from it:
  - the present on the round rug with the toy train track;
  - the fireplace with stockings, and the Shredder next to it with baskets of coins;
  - the Christmas tree with an elf house at its base;
  - the sofa and the coffee table with milk and cookies;
  - a wooden lodge with big windows onto a snowy forest.
- **Ignored, per the user:** the shop booths, portals and leaderboards in the picture. Those belong to the lobby, not the run.
