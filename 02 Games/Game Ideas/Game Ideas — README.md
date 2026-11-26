> Снимок `r-projects/Ideas/README.md` (2026-11-26). Правки — в репозитории, сюда только переснимать. Карточка: [[Game Ideas]]

# Game ideas (not built yet)

Ideas we liked enough to keep, with the market check behind them. Method: the `roblox-game-growth`
skill ([mvks-star/rstudio-skills](https://github.com/mvks-star/rstudio-skills/tree/main/roblox-game-growth)),
`market-research/idea-validation.md` scorecard (0–3 per criterion, 21 max; 15+ = build).

| Idea | Folder | One line | Score | Checked |
|---|---|---|---|---|
| Own a Word / Займи Слово | [`Own-a-Word/`](Own-a-Word/README.md) | Every word exists once in the whole game: type it first and it's yours forever | ~17/21 | 2026-11-11 |
| Word Siege | [`Word-Siege/`](Word-Siege/README.md) | Two teams, voxel castles, every word you type becomes a weapon or a wall | ~14/21 | 2026-11-11 |
| Eat THE Feast! 🍗 (owner) | [`Eat-THE-Feast/`](Eat-THE-Feast/README.md) | Co-op: eat a giant table (family / Christmas / wedding tables = modes) | ~17/21 | 2026-11-26 |
| 8 ideas (3 ragdoll + 5 other) | [`MARKET-2026-11-26.md`](MARKET-2026-11-26.md) | Draw Your Sled!, Raise a Reindeer, Ragdoll Sledding… | 11–16/21 | 2026-11-26 |

## Reference games (read 2026-11-11, ~19:40 UTC)

Sources: Roblox public APIs (games, votes, badges, game passes), RoTerminal game pages, CCUCheck,
RoWatcher. "Daily players" and "session" are RoTerminal estimates. "$/month" is RoTerminal's Robux estimate.
Use them to compare games, not as real income.

| Game | Universe | Created | CCU now (peak) | Daily players | Session (type median) | Likes | Hook |
|---|---|---|---|---|---|---|---|
| Survive Your Ideas | 10769671316 | 2026-10-06 | 56.7k (76.4k) | 5.29M | 7 min (7.8) | 87% | Type ANY word, it comes to life, survive it. 83.8% returning visits (94th pct). ~$163k/mo |
| Sweep The Moon | 10772543706 | 2026-10-23 | 31.6k (53.3k) | 727k | 22.6 min (11.1) | 97.5% | Giant-task incremental, co-op up to 4, Moon to 100%. ~$106k/mo |
| Barber Simulator | 10770932189 | 2026-10-14 | 16.1k | 364k | 12.6 min (9.1) | 88% | Interactive hair, match the photo for 3 stars, VIP clients |
| LICENSE PLATE GENERATOR | 10769793590 | 2026-10-07 | 11.7k (16.8k) | 452k | 18.6 min (11.1) | 96.6% | Roll Russian plates; **each plate exists once in the whole game**. Top Trending RU #6, KZ #9, UA #12 |
| Voxel Wars | 10773416193 | 2026-10-28 | 11.5k (13.3k) | 363k | 13.1 min (9.2) | 80% | 15v15, everything destructible. 7-day avg only 1.3k: jumped in 2 days. No passes yet |
| Word Game [🇷🇺] | 10766954651 | 2026-09-18 | 2.7k (12.3k on Oct 27) | n/a | n/a | 86% | Last-letter word chain, tables of 2–4. Falling since the peak. 632k favorites (6.6% of visits) |
| Напиши слово быстрее [🇷🇺] | 10773289673 | 2026-10-27 | 0.3k | 13k | 7.5 min (7.8) | 59% | Listen, type, tower grows, lava rises. A Spelling Race copy, no twist |
| Wordle Duel 🇷🇺/🇺🇲 | 9293113801 | 2025-12-03 | 0.1k | 4k | 11.1 min | 73% | Wordle PvP. −49% w/w, dying |

Badge funnels (yesterday's awards):
- Survive Your Ideas: Welcome 1.6M → My First Idea 86.7% → Survivor 4.8% → Unstoppable 2.0%.
- Sweep The Moon: Payday 458k → Spotless 77.9% → Dust Devil 16.4% → Factory Floor 4.6% → Clean Sweep 1.2%.

Store price points:
- Survive Your Ideas: Meta Words bundle 1,820 · /admin 1,449 · /god 499 · /reset 499 · /chaos 399 · 2 Words 279.
- Sweep The Moon: Everything 649 · 2x Cash 249 · Sell As You Sweep 249 · Head Start 199.
- Plate Generator: +1 plate per roll 249/349 · Luck ×2 149 / ×3 249 · Money ×2 249 · +1 wall slot 99/149/199.
- Barber: Infinite Pets 999 · x2 Cash 299 · Infinite Rolls 199.

## What the references teach

1. **"Only you own it" makes sessions long and gives players something to show off.** Plate Generator
   (every plate is unique) has 18.6 min sessions and 97% likes.
2. **Typing is the hottest mechanic right now.** Survive Your Ideas has 5.29M daily players, and
   Rarest Answer Party (created 2026-10-24) has 7.7k CCU. But word games without a collection or
   progression layer cap at ~3–12k CCU (Word Game RU) or die (Wordle Duel, Напиши слово).
3. **Long sessions come from incremental progress you can see** (Sweep 22.6 min). Round games are
   short (Survive Your Ideas 7 min) and survive on returning players.
4. **Copies without a twist fail.** Numberplate RNG has 51 CCU, Shave the Grizzly 101, Напиши слово 300.
5. **Every reference is 2–5 weeks old: this is a wave.** It peaks 14–72 days after release, so
   ship an MVP in 2–3 weeks or borrow only the mechanic for an evergreen game.

## Plan rules from the skill

- `CCU ≈ DAU × minutes ÷ 1440`. 5k CCU = 7.2M minutes/day (e.g. 400k DAU × 18 min, the Plate Generator
  level). 10k CCU = 14.4M minutes/day. Paid ads alone won't get there; it needs the algorithm.
- **Ads only after D1 is healthy.** First spend a small test budget to measure D1 and the first
  5 minutes. Scale ads once D1 ≥ 15–20% (rule of thumb, not Roblox-official).
- Launch window: test in the first week of December. Put the main ad budget on Dec 20 – Jan 10:
  winter holidays in CIS, Christmas break in the West.
- Log a funnel from day 1 (`rbx-instrument-analytics` skill in Studio MCP).

Roblox search shows only the top results. Tiny similar games may exist, but no noticeable ones did
on 2026-11-11.
