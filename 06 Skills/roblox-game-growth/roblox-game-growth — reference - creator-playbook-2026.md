---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/creator-playbook-2026.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/creator-playbook-2026.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Creator playbook 2026 (YouTube synthesis, 19.11.2026)

Source: NotebookLM extraction of 12 videos. Author priority when they disagree: **rasdev > Tap > MoseyTube77**.
Use these as benchmarks next to `masterclass.md` (Tizzy) and `analytics-playbook.md`.

## Algorithm facts (Recommended For You, since June 2026)
- Evaluation window **28 days**: Day 1, Days 2–7, Days 8–28. Signals: playtime, days played, real sessions,
  days played with friends (intentional co-play), spend days, Robux spent. Likes are not a signal.
- First-play bounce checked at **<60 s** and **61–180 s**. Playtime capped at **60 min/user/day**.
- Only players who came from Recommended For You count for ranking. **Ads, search, friends, curation don't**,
  but ads get the game tested sooner; after an ad, players see it in Continue instead.
- Homepage = **>90%** of traffic. Signals are per-user averages: 50 players who love it beat 50k who don't.
- Kids & Select: **100 highly engaged players** (Nov 2026; was 250/500), keep >25 over 60 days,
  or 50,000 Robux refundable expedited review. Then submit the **Standout Games** nomination form.
- Real gameplay video on the game page: up to **+39% playtime** from recommendations
  (no voice-over, no lyrics, no cinematic trailer, nothing not in the game). 16:9 image = what Search shows.
- No penalty for a slow start. Front page turnover is fast; >70% of top 100 run sponsored ads.

## Idea (rasdev first)
- Find what grows fastest **this week** (emerging hits sit ~200 CCU ~1 month before blowing up), not last
  year's hit. Tools: Reblocks (Homepage, Discover, Exploding Now, Clone Tracker, Front Page Test, Game Doctor),
  Roblox Top Earning page, trackers in `market-research/`.
- Steal the **reason to play** (core loop), change one thing. Gate: "proven reason to play?" +
  "what makes it uniquely ours?". Literal Verb + Noun titles work.
- 18+/16+ players spend ≥50% more (37% of age-checked US daily players are 18+). Build for an audience you are part of.

## First minute (stopwatch test, new account, real phone)
- Playing ≤ **5 s**, first reward **10–20 s**, icon/thumbnail promise delivered by **30 s**, first upgrade **30–40 s**.
- Core loop understood well under 2–5 min; next grind goal reachable in **10–15 min**.
- Show, don't tell (highlight what to click). Pre-filled progress bars (8 stamps → 19% vs 10 with 2 pre-filled → 34%).

## V1 build order (ship in a weekend)
1. Main action on a test dummy → 2. tools + shop → 3. data saving (never wipe a profile if load fails,
server validates every payout) → 4. goal, UI, sound → 5. game passes. Rebirths yes; offline income, second
worlds, codes, cutscenes → not in V1.
- Plan the **Day 8 update/event before launch**. Retention hooks: daily spin (1 h cooldown), 3 of 10 daily
  challenges (24 h reset), daily rewards, co-play bonus + invite button, weekly update with one target metric.

## Monetization (two valid models — pick per game)
- **A. Non-obstructive (rasdev):** repeatable boosts/spins/cosmetics; never sell skipping the goal, no cash
  packs that break the economy, no pay-to-sprint. V1: 2x coins ~99 R$, cosmetic ~50 R$ + repeatable dev products.
- **B. Friction (Tap/Mosey):** fast early game, harder mid/late wall; sell the fix (tiered tools 90/200/450 R$,
  luck boosts) + one chaotic social product ("Nuke All").
- Both: cheap first purchase (9 R$ potion, 27 R$ 72 h starter pack); price to Robux packages (no leftover);
  track spend days and Robux/user; target PCR/CVR ~2–3%.

## Benchmarks
- D1 **12–15%**, D7 **2–3%**; session >10 min on ads → 20+ min on Home. Day 14: no Home pickup → rethink.
- Thumbnails CTR: avg 1–2%, good 3–5%. One focal subject ~half the frame (+44% CTR in a one-variable test).
  Test one variable at a time; up to 5 thumbnails, 7 days each; ads: 10 thumbnails/campaign.
- Ads only after people click AND stay past minute one. ≥ **$16/day × 7 days**; first 24 h = learning;
  data delay up to 48 h. Engagement-goal ads don't stop themselves — pause manually.
- Revenue scale: rank 1 ~$14M/mo, rank 100 ~$130k/mo. Dev keeps 70% of Robux; ~21% of player spend reaches
  the dev after DevEx. Median cashing-out dev ~$1,500/yr. 100 CCU of a 16+ incremental made ~$7k total.

## Live ops
- First **7–14 days**: watch real players, fix bugs, tune monetization daily. Funnel events → fix one drop-off at a time.
- Word of mouth check: Acquisition → Friend Joins + Search Clicks. Flat = ceiling.
