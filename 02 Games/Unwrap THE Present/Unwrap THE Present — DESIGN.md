---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/DESIGN.md"
---
> Снимок `r-projects/Unwrap-the-Present/DESIGN.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Unwrap THE Present! 🎁: game design

> **Status: not built, not released.** Design v1, written 2026-11-04. All numbers are starting
> tuning values: they live in configs and will change in playtests.

## 1. One line

A present as big as a house sits in the living room. Tear off hundreds of layers of wrapping with
your friends, sell the paper, upgrade from bare hands to a chainsaw, hire elves, and find out
**what's inside**.

## 2. Structure: lobby + run (the format every rival uses)

```
Lobby place (start place)                  Run place ("The Living Room"; later chapters / HARD)
- Workshop: spend 💎 Gems on permanent  →   - One shared giant present per server (1–6 players)
  boosts                                   - Tear → bag → sell → coins → run shop upgrades
- Cosmetics: gloves, tear effects,          - Elves, toys, layer clears, finale reveal
  titles                                   - Results: gems paid → back to lobby
- Toy Index, leaderboards, daily reward      Run progress is NOT saved: leave = lose the run
- Party pads: Solo / Friends / Public       (gems already earned are kept, see §8)
  × Normal / Hard
```

**Persistent (saved):** 💎 Gems, Workshop levels, cosmetics, Toy Index, stats, badges, daily streak,
settings. **Per run (never saved):** coins, paper, tools, bag, elves, run upgrades.

## 3. The run (target: 20–30 min solo on Normal, ~12–18 min with a full team)

1. **Arrival (0:00):** a short camera pan to the giant present. The banner reads "UNWRAP IT!" and the HUD shows
   `LAYER 1/12 · 0%`. The tutorial arrow points at the nearest paper.
2. **Tear (first 10 s):** click or hold on wrapping tiles. Each tile has HP. A torn tile drops paper into your
   **bag**, plays a rip sound and throws confetti.
3. **Sell (first 30 s):** the bag fills fast (20 pieces). Walk to the **Shredder** to turn paper into 🪙 coins.
4. **Upgrade (every ~2–3 min):** the run shop sells the next tool, a bigger bag, walk speed, elves and auto-sell.
5. **Layer clear:** the last tile of a layer falls. The present "pops" one size smaller with a new pattern.
   Everyone gets 💎, and a banner reads "LAYER 4 CLEARED! 💎+3".
6. **Gated layers:** some materials need a minimum tool, the same idea as Punch Out Of Prison's hole shapes.
   Tape needs scissors and a steel safe needs a chainsaw. Shared progress means a strong player helps a weak one.
7. **Toys:** random drops between layers (Common → Mythic). Each one pops up on screen and fills the Toy Index.
8. **Finale:** the last golden box shakes, everyone gathers, and a cutscene reveals what's inside (§6).
9. **Results screen:** time, layers, pieces, best toy and 💎 earned. Buttons: **Back to Lobby** and **Play Again**.

### Layers (Normal present, 12)

| # | Material | Needs tool | Paper value 🪙 | Feel |
|---|---|---|---|---|
| 1 | Tissue paper | Hands | 1 | Instant rips, teaches the loop |
| 2 | Gift wrap | Hands | 2 | |
| 3 | Ribbons & bows | Mittens | 4 | Big bows are mini "boss tiles" |
| 4 | Tape mess | Scissors | 8 | |
| 5 | **Bubble wrap** | Scissors | 15 | Popping is the ASMR moment and should be clip-worthy |
| 6 | Cardboard | Box cutter | 30 | |
| 7 | Packing peanuts | Box cutter | 60 | They spill out and get scooped up |
| 8 | Wooden crate | Hedge trimmer | 120 | |
| 9 | Tangled lights | Hedge trimmer | 250 | The lights blink and sparkle |
| 10 | Steel safe | Chainsaw | 500 | |
| 11 | Ice block | Laser cutter | 1,000 | |
| 12 | Golden box | Laser cutter | 2,500 | Final layer, then the finale |

Tile HP scales with layer and with players: `HP × (1 + 0.35 × (players − 1))`.

### Run shop (🪙 coins, reset every run)

| Tier | Tool | Tear power | Cost |
|---|---|---|---|
| 1 | Hands | 1 | free |
| 2 | Mittens | 2 | 25 |
| 3 | Scissors | 5 | 150 |
| 4 | Box cutter | 12 | 600 |
| 5 | Hedge trimmer | 30 | 2,500 |
| 6 | Chainsaw | 75 | 10,000 |
| 7 | Laser cutter | 200 | 40,000 |
| 8 | Candy-cane saber | 500 | 150,000 (optional, for speed) |

- **Bag:** 20 → 50 → 120 → 300 → 800 → 2,000.
- **Walk speed:** +2 per level, 5 levels.
- **Elves:** up to 6 per player. Each one tears at 50% of your tool power and carries paper to the Shredder.
  They cost 300, 1.5k, 6k, 25k, 80k and 200k.
- **Auto-sell conveyor:** 5,000. A pass gives it from the start.
- **Team upgrades** (anyone pays, everyone benefits, rivals do this too): +25% paper value and Elf hats (+20% elf speed).

## 4. Meta: 💎 Gems and the lobby

**Earning gems (Normal / Hard):**
- Per layer cleared: 2 / 5, paid immediately, saved immediately.
- Completion: 30 / 80, plus a first-time bonus of 50.
- Speed bonus: +10 if under the target time.
- Mythic toy: 10. Duplicate toys convert to 1–5.
- Gem packs for Robux.

**Workshop (permanent boosts).** Cost per level is `25 × 1.6^level` 💎.

| Upgrade | Per level | Max |
|---|---|---|
| Paper Value | +10% | 20 |
| Starting Coins | 0 → 50 → 250 → 1k → 5k | 4 |
| Head Start Tool | start the run with tier +1 | 3 |
| Bigger Bag | +20% capacity | 10 |
| Elf Training | +10% elf speed | 10 |
| Lucky Hands | +5% toy luck | 10 |
| Sneakers | +1 walk speed | 5 |

- **Cosmetics** (💎 or Robux): glove skins (Mittens, Santa, Gold, Lava), tear effects (confetti, snow,
  sparks, candy), trails and titles. Cosmetics are only for looks: no stats.
- **Toy Index:** 40 toys over 6 rarities. Completing a rarity row gives a permanent +3% Paper Value,
  the Cut a Rock "complete your Index" hook. Run toys feed it.
- **Other lobby stands:**
  - leaderboards: fastest Normal, fastest Hard, presents unwrapped;
  - daily reward;
  - group reward (join the group → 50 💎 + Elf Hat);
  - the like-goal stand from the Cheese TODO (§2b).

## 5. Modes and content plan

| When | Content |
|---|---|
| Launch (~Nov 19–20) | Lobby + **The Living Room** (Normal, 12 layers) |
| +1 week | **HARD** Living Room: 15 layers, more HP, ×2.5 gems, its own badges |
| +2 weeks (~Dec 4) | **Chapter 2: The North Pole present**, a giant present in Santa's workshop with new materials and toys |
| Dec 18 → Jan 3 | Christmas event: snow layer, event toys, limited glove |
| January | Rename to "Unwrap THE Mystery Box". Chapter 3 in a non-Christmas setting (a pirate chest, a crashed alien pod) |

## 6. The secret inside

The reveal is the whole hook. Keep it secret in the description ("Can you find out what's inside?").
- **Normal, Chapter 1:** the golden box opens, and inside is... a smaller present. The joke lands, then
  it unwraps itself into a **giant teddy bear** that drops a key to Chapter 2. That's the teaser.
- **Hard:** the same box holds a different secret prize (a rare cosmetic plus a badge). It gives players a reason to beat Hard.
- Final pick together before building the finale.

## 7. Monetization (prices from rivals, 2026-11-04)

| Game pass | R$ | Works in |
|---|---|---|
| 2× Coins | 399 | runs |
| Auto-Sell from start | 299 | runs |
| 2× Bag | 199 | runs |
| Super Elves (+2 elf slots, ×1.5 speed) | 499 | runs |
| 2× Gems | 499 | everywhere |
| VIP (chat tag, +20% gems, VIP lobby corner) | 249 | everywhere |
| Lucky Toys (×2 luck) | 349 | runs |

**Dev products:**
- Gem packs: 49 / 149 / 399 / 999.
- **Clear this layer now** (team-visible, "X cleared the layer for everyone!"): 79–149 depending on layer.
- Skip to the next tool: 79.
- Toy roll: 25.

This fills the 79–99 R$ tier that Cheese is missing (Cheese MARKET §2).

## 8. Leaving a run

Leaving loses the run's coins, tools and elves. That's intended: it's the format, and runs are short.
To soften it without saving the run:
- **Gems are paid and saved per layer**, so leaving never loses gems you already earned.
- **Rejoin:** for 10 minutes after a disconnect, the lobby shows "Rejoin your run?". The run server
  still holds your state in memory, so you come back with your coins and tools. Nothing is written
  to the DataStore.

## 9. Badges (badge #1 doubles as our public funnel; see the market-research README)

1. Welcome (joined the lobby)
2. First Rip (first tile in a run)
3. Layer 3
4. Halfway (layer 6)
5. Unwrapped! (Normal complete)
6. Unwrapped on HARD
7. Speed Unwrapper (Normal under 15 min)
8. Mythic Finder
9. Full Index

## 10. Targets (wave norms, 2026-11-04)

| Metric | Target | Wave norm |
|---|---|---|
| Like ratio | ≥ 90% | 93–95% |
| Avg visit | ≥ 15 min | 13–22 min |
| Run completion (Unwrapped ÷ First Rip) | ≥ 25% | n/a |
| Second run started | ≥ 30% of finishers | n/a |
| D1 retention | ≥ 15% | n/a |
