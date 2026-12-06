---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/case-study-boats-go-boom.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/case-study-boats-go-boom.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Case study: "Boats Go Boom" (Tizzy RBLX post-mortem) + the Rule of One playbook

Source: owner-supplied document "The Comprehensive Game Dev Post-Mortem & Playbook" (game_dev_failure_lessons-v2.pdf,
built from a Tizzy RBLX video, Nov 2026); copy in studio-brain `05 Sources/files/tizzy-boats-go-boom-postmortem.pdf`.
The numbers below are as stated in the document (creator's own report), not independently verified.

## The facts
- Creator with 4 viral hits in a row + a top team (2 lead engineers, environment builder, UI designer, animator/
  modeller, optimisation engineer who gave 3-4x FPS on low-end mobile). Failure was **design, not execution**.
- 6 months (May → Nov), 5-6 complete iterations before launch, **$20,000** spent.
- Peak **6,000 CCU**, then collapse; **D7 "cooked"**. **80 % mobile**.
- Wins that still happened: very good PTR from the title; bounce cut **20 % → 10 %**; **bot-only matches for first
  sessions** lifted D1 (could not save D7 once the destruction novelty wore off).

## Audience mismatch (how it was found)
- "People Also Joined" (Creator Hub) showed players came from **Ragdoll Sandbox** and **Vehicle Warfare** games —
  **zero FPS players**, although the game was designed for FPS players.
- In-game chat interviews: players did not know what "FPS" means.
- Three archetypes in one game, each churned for a different reason:

| Archetype | Wants | Got | Churn cause |
|---|---|---|---|
| FPS sweats (intended) | mastery, fast movement, aim, input chaining | gunplay, grapple, melee abilities, bot matchmaking | movement static on boats, building tedious, too easy (asked for Ranked) |
| Creative builders (20-30 %) | expression, boat customisation, casual testing | free building grid, motor repairs, random boat generator | built for hours, sweats destroyed the motor in seconds |
| Physics-sandbox kids (majority, ~8 y/o on iPad) | instant destruction novelty | destruction kit, explosive boats, simple controls | novelty wore off, slaughtered by sweats, overwhelmed by the UI |

Axiom: **a game for everyone is a game for no one.**

## The 5 failure modes (check every plan against them)
1. **No MVP / "pickle jar effect":** 6 months without live players; the team was too close to see the flaws.
   → Ship a playable core to real players early; validate before building more.
2. **Community echo chamber + feature bloat:** the internal community praised everything, every request got built
   (grapple, melee abilities, motor HP, floating Bedwars, weather events, random boat generator, boat teleport,
   loadouts) → a hybrid with no identity. → Filter requests through the one persona (below), not through the loudest fans.
3. **Muddy win condition:** new players needed up to **15 minutes** to understand how to win (destruction points +
   kills); sandbox players wanted no win condition at all. → The goal must be readable in the first minute.
4. **Mobile cognitive overload:** 80 % mobile had to build, repair, aim, shoot, reload, use abilities, watch motor HP,
   teleport and swap loadouts at once. → Count the simultaneous actions a mobile player must manage; cut to the few
   the core needs.
5. **No ideal player persona:** every feature for one group alienated another.

## Rule of One (from direct-response copywriting)
1. **One ideal player persona** — one archetype (Competitor, Achiever, Explorer or Socializer); every decision is
   filtered through it.
2. **One novel core mechanic** — perfect one signature mechanic with depth or instant novelty (Grapple Sniper Arena:
   map-wide grappling).
3. **One core emotion** — the single feeling that drives long-term retention (mastery, triumph, creative pride,
   chaotic destruction).

## Reference-game deconstruction
Look under the surface: Doomspire Brick Battles looks casual, but its retention comes from hidden mastery (bomb
jumps, rocket jumps, input chaining — movement tutorials with 500k+ views). Grapple Sniper Arena isolated what FPS
players want (movement mastery) and amplified it with one mechanic.

## AI persona simulation (cheap filter before a costly system)
Before building a big system, ask an AI model set up as the target persona: "Would a competitive FPS player care about
building custom boats, or does it hinder their movement flow?" Drop features that fail.

## How to use this in our plans
- Idea / plan review: write the Rule of One line first (persona · mechanic · emotion); every feature in the plan
  names which of the three it serves, or it is cut.
- After launch: read "People Also Joined" in the first days. If the real audience differs from the intended one,
  either serve the real audience or change packaging. Don't keep designing for players who are not there.
- Onboarding: first sessions vs bots/easy opponents for PvP games (D1 lift); the win condition readable within 60 s.
- Mobile: list the simultaneous controls/HUD actions; if a mobile player must juggle more than the core needs, cut.
- Talk to players in game (chat interviews) — it found the "don't know what FPS is" mismatch.
