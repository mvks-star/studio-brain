---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/etalons/specs/playtime-rewards.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/etalons/specs/playtime-rewards.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Spec card — Playtime Rewards (layout; colours below are the AUTHOR look, for reference only — build in Studs roles) (etalon `x24/04-playtime-rewards.png`, 473×407 px)

Measured 2026-12-02 with `kit/measure.ps1` (Runs at x=60, x=170, y=25, y=110). The etalon is a
compressed screenshot: colours ±10 per channel.

| What | Etalon px | Fraction | Notes |
|---|---|---|---|
| Window | 473 × 407 | aspect **1.162** | |
| Outer outline | ~3 px | 0.007 of height | black |
| Header height | 0–57 | **0.14** | gradient top `#D88AE6` → bottom `#A315CF`, bright 1 px top highlight `#FEF0FE` |
| Title | "Playtime Rewards", left, ~55% of header | | white Heavy, black outline |
| Skip Time button | x 284–418, header height minus ~8 px | 0.285 wide | rainbow fill, white text, black outline |
| Close X | x 420–468 | square | red `#E04D52` → `#D95156`, white X |
| Body | dark purple, translucent | | `#110515`…`#2A2232` |
| Grid | 4 × 3 | | |
| Side margin | ~13 px | 0.028 of width | |
| Tile | ~108 × 104 | 0.228 W; aspect ≈1.04 | pitch 113.5 px → gap ~6 px (0.013 W) |
| Tile top strip "Reward Name" | ~12% tile height | | small grey-white text on lighter strip |
| Claim button | bottom ~20% of tile, full tile width minus ~4 px | | ready `#3CEC15` → `#2BD211`, white "Claim"; locked `#4C4B52`, text `#A3A3A1` |
| Ready tile | bright purple border `#C842F5`/`#B543E3` | | light grey image box, "x500" white Heavy |
| Locked tile | body `#3F1B53`, dim border `#4D1050` | | "Unlock In" smaller white; "15m:12s" **bigger** white Heavy |
| Claimed tile | grey `#707449`-ish dim body | | big lime check `#E0EB57`, Claim hidden |
