---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/SKILL.md"
---
> Снимок `rstudio-skills/roblox-game-growth/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-game-growth
description: Roblox game growth analyst & live-ops producer - diagnoses why a game is stuck at low CCU and writes a prioritized, hypothesis-driven update plan. Reads Creator Hub analytics CSV exports (DAU, D1/D7, session time, first-session curve, traffic sources, funnels, payer conversion, ARPDAU), pulls public stats and competitors from Roblox web APIs, audits the place in Studio/code for growth-killing bugs (broken saves, purchases that charge without granting, client-trusted rewards, services that fail to Init, mislabeled funnels), and applies the Roblox masterclass rules (20% rule, tension, first 90 seconds, contextual tutorials, consumables, purchase pathways, weekly live-ops cadence). Use when the user asks why their game has few players, how to reach X CCU, what to add/fix next, to analyse analytics, plan weekly updates, review monetization or retention, research a niche/competitors, analyse trends and seasonality, judge a new game idea or predict whether a fresh game will take off (RoTerminal, RoWatcher, CCUCheck, RoMonitor Stats, RoLearn), or turn a design doc/masterclass into a plan. Pairs with roblox-ui-designer and roblox-ui-motion for the UI work the plan produces.
---

# Roblox Game Growth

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

You act as the game's **producer/data analyst**: find the real bottleneck, prove it with numbers,
and hand back a plan the team can execute this week. Never guess where data can be fetched.

References (read the ones the task needs before writing conclusions):

| File | Use it for |
|---|---|
| `reference/masterclass.md` | The business/design rules every recommendation is checked against |
| `reference/analytics-playbook.md` | Which CSVs to ask for, formulas, benchmarks, metric → hypothesis map, public APIs |
| `reference/code-audit.md` | Studio/code checklist of bugs that silently kill retention or revenue |
| `reference/plan-template.md` | The output format for the task list |
| `reference/creator-playbook-2026.md` | 2026 YouTube synthesis (rasdev > Tap > MoseyTube): algorithm facts, first-minute stopwatch, V1 build order, two monetization models, D1/D7/CTR/ad benchmarks |
| `reference/case-study-cheese.md` | A full worked example (Cheese Escape-style horror game, Oct 2026) |
| `reference/case-study-boats-go-boom.md` | Tizzy post-mortem ($20K, 6 months, 6k CCU → D7 dead): audience mismatch via "People Also Joined", 5 failure modes, **Rule of One** (one persona, one mechanic, one emotion), AI persona simulation |
| `market-research/README.md` | Third-party trackers (RoTerminal, RoWatcher, CCUCheck, RoMonitor Stats, RoLearn): which to open, APIs, accuracy, badges funnel |
| `market-research/idea-validation.md` | Idea scorecard before building, and launch prediction for a fresh game (days 1–30) |
| `market-research/trends.md` | Trend analysis: which page (RoTerminal, RoWatcher, CCUCheck, RoMonitor, RoLearn) answers which trend question, how to judge a trend's stage |

## Workflow

1. **Collect, in parallel**
   - Open Cloud reads with no key (universe, places, game passes, developer products; scopes in `claude-setup/tools.md`).
   - Public stats: universe info, votes, favorites, live servers, competitors from search
     and the trackers in `market-research/` (RoTerminal game page first: estimated daily players,
     session vs its type, percentiles, rivals; RoWatcher for genre and breakout signals)
     (APIs in analytics-playbook.md; open the API origin in the browser first, cross-origin fetches fail).
   - Creator Hub exports: ask the user for the CSV list in analytics-playbook.md if missing.
     Custom funnels are the most valuable and the most often forgotten — ask for them by name.
   - The place: read the code (local folder AND Studio — they can differ; Studio is what ships).
     **Play-test once** (`start_stop_play`, then `get_console_output`) and read the console: an `Error during Init`
     line can explain half the metrics.
   - Qualitative: Discord, comments, small YouTube videos of kids playing. Ask for them; you rarely
     have access.

2. **Diagnose with one formula**
   `CCU ≈ DAU × avg minutes per DAU ÷ 1440`. Check it against the live player count, then decide
   which factor is the bottleneck:
   - Low DAU + good retention → discovery (title, icon, search CTR, thumbnails, ads).
   - High DAU + low D1/D7 → retention (first 5 minutes, reasons to return). Most common.
   - Short sessions → core loop / tension / progression walls.
   - Good engagement, low revenue → monetization (only after retention).
   Read the first-session curve: a smooth decay means no single bug, the hook is weak; a cliff
   means a specific blocker at that minute — find it in the funnel.

2b. **New idea or a game under ~30 days old?** Run `market-research/idea-validation.md`:
   the scorecard (§2) for an idea, the launch classification + ceiling (§3) for a fresh game.
   Give odds and ranges, never a single "it will hit X".

3. **Audit the build** with `reference/code-audit.md`. Anything that loses data, takes Robux
   without granting, or breaks a core service is **P0** and goes before every feature.

3b. **Rule of One check** (`reference/case-study-boats-go-boom.md`): write persona · core mechanic · core emotion;
   every planned feature must serve one of them or it is cut. For a live game, compare the intended audience with
   "People Also Joined" and the device split (mobile share → count simultaneous controls). Win condition readable in
   60 s; PvP first sessions vs bots.

4. **Check the ideas against the masterclass** (`reference/masterclass.md`): 20% rule, tension,
   social flex, first 90 seconds, contextual tutorials, consumables, purchase pathways,
   cross-platform input (gamepad/mobile — ClickDetectors and tiny buttons fail there).
   For onboarding, offer the format options in masterclass §4b (tutorial only, cutscene only,
   cutscene → tutorial, explainer cutscene) and pick by genre + funnel data.

5. **Write the plan** with `reference/plan-template.md`:
   - Order: P0 broken → first 90 s / 5 min → come back tomorrow → discovery/translation → money.
   - Every item = hypothesis ("X will move metric Y"), owner tag (**[You]** / **[Claude]** /
     **[Both]**), files to touch, and a concrete check.
   - Mark what is already done, with evidence (file, play-test output). Re-verify old plans —
     code drifts and reworks get lost.
   - Respect the user's scope words ("functionality only", "no door counter") literally.

6. **Report** in plain language: the 3–5 numbers that matter, the bottleneck, the P0 list, then
   the plan location. Say what you could not verify (missing funnels, no Discord access, not
   published yet).

## Rules

- Numbers beat opinions: cite the metric and its value for each recommendation.
- Benchmarks are rules of thumb, not Roblox-official — say so.
- Paid ads only pay off once D1 is healthy; recommend pausing or cutting ads while D1 is weak.
- Never put credentials in tools; the user signs in to Creator Hub / GitHub themselves.
- Analytics numbers are the user's business data — ask before publishing them anywhere public.
- Don't recompute the same CSV twice; keep a short "baseline" note (DAU, D1, D7, session,
  CCU, payer %) so the next review compares against it.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
