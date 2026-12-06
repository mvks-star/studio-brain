---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/case-study-cheese.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/case-study-cheese.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Case study — Cheese Escape-style horror maze (Oct 2026)

A full run of this skill on a real game, as an example of depth and output.
Revenue amounts are left out on purpose.

## Game

- Genre: "Cheese Escape" clone (maze, AI rat hunts players, collect cheese, keys open doors, escape).
- Unique mechanic (the 20%): **interactive puzzles** — valves, levers, presses, rotating wire puzzle,
  crowbar/plank/hammer tools — instead of only "pick up key, open door".
- 20-player servers, one AI rat, optional paid "Become a Rat" pass, troll dev products, revives,
  Halloween event shop.

## Data collected

Public APIs (25 Oct): 83 playing, 141k visits in 25 days, 71% like ratio on only 41 votes,
9th in search for "cheese escape". Competitors: original 3.5k CCU / 9-player servers / 87% likes;
a June-2026 clone already at 2.4k CCU / 12-player servers → the niche can hold thousands.

Creator Hub export (9–24 Oct):

| Metric | Value |
|---|---|
| DAU | 9–13k |
| Source of plays | 75% Sponsored Ads, ~6% friends, ~3% search |
| D1 / D7 | 6–7.5% / 0.3–1% |
| Avg session / minutes per DAU | 7.4 / 9.3 |
| New users still playing at 1 / 2 / 4.5 / 10 / 20 min | 89 / 75 / **50** / 25 / 7.5% |
| Bounce < 60 s | ~14% |
| Ads CTR / home rec CTR / search CTR | 9.6% / 4.6% / **1.8%** (45k search impressions/day) |
| Home rec impressions | 43 → 6,755/day in one week (algorithm testing) |
| Payer conversion | ~0.08% |
| Audience | ~86% non-English (Spanish ~29%, Indonesian 12%, Arabic ~10%) |

CCU check: 12,628 DAU × 9.26 min ÷ 1440 ≈ 81 vs 83 live. ✔

## Diagnosis

- Not a traffic problem — a **retention** problem: ads buy one-visit players.
- Smooth first-session decay (no cliff) → the hook is weak, not one broken step.
- Search impressions high but CTR low → title/icon don't show the puzzles; no "Escape" keyword.
- Text is English-only while most players aren't.

## Code audit findings (verified)

- Saved `Tools` table used as both array and dictionary → JSON keeps only the array part →
  event-shop items wiped (proved with `HttpService:JSONEncode`).
- Purchases returning `PurchaseGranted` with no effect (target left; no rat for "Jail").
- Escape reward granted from a client remote; legit fast players **kicked** (< 30 s).
- Funnel labels copy-pasted wrong ("RedKey" logged as "Used BlueKey") → dashboard misleading.
- Later re-check: a rework's data-module changes were lost (live script == "_old" backup), so the
  new InventoryService failed Init → **no flashlight for anyone** in a dark horror maze. Found only
  by play-testing and reading the console.
- Wire puzzle uses ClickDetectors → check gamepad/touch (masterclass: ~30% console).

## Plan produced (order)

1. P0: restore the lost data-module methods, republish; check how the rework got reverted.
2. Bugs: purchases that eat Robux, server-side escape validation (no kick), correct + complete funnel.
3. First 5 minutes: "🧀 3/10" counter, feedback on every pickup, rat encounter at 60–90 s with
   chase music, first hit non-lethal for new players, stages + checkpoints.
4. Come back tomorrow: daily reward not during tutorial, Rat Ticket on day 2 (free "play as the
   rat" — the strongest D1 hook from the roadmap), quests + coins using unused save fields,
   experience notifications.
5. Translation (5 languages; route RichText/typewriter text through Translator); retitle with
   "Cheese Escape" + puzzle-focused icon from the best ad creative.
6. Money last: consumable revives at death, cheap starter pack, rat-trial → pass upsell.
7. Measure 3–4 days after shipping against the baseline; ads back up when D1 ≈ 15%.

## Masterclass check of that plan

Covered: tension (rat early + music), funnels, title = first 30 s, live-ops hypotheses, loss-leader
starter pack, D1 focus.

Gaps the masterclass adds:
- Test the first 5 minutes on a **fresh alt account**.
- **Contextual tutorial** instead of the front-loaded 3-step one; auto-equip the flashlight.
- More **consumables** than revives (one-run rat repel, cheese radar) and **purchase points**
  where players stand (spawn, death screen, escape screen, next to the hardest puzzle).
- A **whale** item and **social flex** (visible rat skins, escape titles/badges).
- **Weekly cadence** with Discord core-audience beta on Friday; watch small YouTubers playing.
- **Gamepad/touch** pass on every puzzle interaction.
