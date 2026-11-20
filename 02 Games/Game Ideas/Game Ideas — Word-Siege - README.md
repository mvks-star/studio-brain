---
type: source
tags: [snapshot, game-ideas]
status: snapshot
updated: 2026-11-20
source: "r-projects/Ideas/Word-Siege/README.md"
---
> Снимок `r-projects/Ideas/Word-Siege/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Game Ideas]] · Репозиторий: [[r-projects]]

# Word Siege / Напиши и Разрушь

> **Status: idea, not built.** Written 2026-11-12 from the market check of 2026-11-11
> ([[Game Ideas — README|../README.md]]). Scorecard ~14/21 → build only with a sharp twist; this is the twist.

## One line

**Team PvP (8v8) + destructible voxel castles + every word you type becomes a projectile, a unit or a
wall** + 5–7 min rounds.

## Why it should work

| From | Proof (2026-11-11) | What we take |
|---|---|---|
| Voxel Wars | 0 → 11.5k CCU in 2 days, 363k daily players, 13.1 min (80th pct), Up-and-Coming RU #4 / UA #2 | Voxel destruction, team bases, map vote after each round |
| Survive Your Ideas | 5.29M daily players, meta words sold for 399–1,820 R$ | "Type a word, it happens" + paid power words |

Survive Your Ideas has short sessions (7 min, 40th pct). Team PvP with a base to defend adds
strategy, a goal per round and rematches, which should lengthen sessions.

**Nobody does it (Roblox search, 2026-11-11):** "word wars", "word siege", "type to attack",
"type to destroy", "typing battle castle", "word castle" show nothing like it.
- Closest: Type To Kill (18–28 CCU).
- DRAW SPELLS MAGIC ARENA (1.5–2.7k) uses drawn gestures, not typing.
- Word Battle (4.8k) is a word-chain quiz, not combat.

## Masterclass check

- **Fantasy:** your words are weapons.
- **Unique mechanic:** any word becomes an effect sized by its length and rarity, and it hits
  destructible castles.
- **Tension:** PvP + your castle crumbling + the Crown at risk.
- **Social flex:** a kill feed with your word, word styles, win streaks.
- **Simple scales:** type, watch it fly. Depth comes from picking the right word at the right time.

## Round

1. **Build phase (30 s):** each team reinforces its voxel castle. Defense words ("wall", "ice",
   "shield", "moat") spawn blocks.
2. **Siege (4–6 min):**
   - Every player types a word on a cooldown, and it becomes an attack: "meteor", "whale",
     "tractor", "grandma".
   - Bigger and rarer words hit harder and take longer to cool down (length × rarity).
   - Players can also fight on foot.
3. **Win:** destroy the enemy Crown, or have more of your castle left when time runs out.
4. **Vote** for the next map or mode (like Voxel Wars). Modes: Classic, King of the Hill,
   Free-for-all, Boss Siege (everyone vs a giant).

## Word → effect

- **Categories:** projectile, creature, vehicle, disaster, wall, heal. A category list with ~2–3k
  mapped nouns, and every other dictionary word becomes a letter-block projectile.
- **Power:** letter points × length × rarity. A server-side table: never trust the client.
- **No repeats per match**, so players have to think of new words. This is the depth.
- **Languages:** RU and EN dictionaries, separate server pools. Only dictionary words, no free text.
  Filter anyway with `TextService`.

## Social flex and virality

- **Kill feed:** "Kirill destroyed 5 players with the word *grandma*". It's built for clips.
- **Destruction:** voxel debris and collapsing towers are the TikTok moment.
- **Showing off:** word styles (fonts, colors, trails), titles, win-streak flames, clan banners.

## Come back tomorrow

- Daily challenge: win with only animal words, or destroy 500 blocks with food.
- Season ladder with ranks; weekly new maps and word categories.
- Level-ups unlock cosmetics and starting defenses (never raw power that breaks PvP).

## Money

- **Power words** (Survive Your Ideas proved players pay for them):
  - /nuke, /meteor shower, /giant: 399–499 R$.
  - A bundle at ~1,800 as the whale item.
  - Limited to 1 per round.
- **2 Words at once:** ~279 (Survive Your Ideas has the same).
- **Consumables:** instant cooldown, castle repair kit, shield for 30 s.
- **Passes:** VIP 199, word styles, private servers.
- **Purchase points:** on the death screen, when your Crown is under 30%, in the lobby vote screen.

## Tech notes

- **Voxel destruction.** Chunked parts with pooled debris and a server-side damage grid. Keep the part
  count low for mobile (Voxel Wars proves it runs on phones). Profile with the `rbx-perf-profiling`
  and `rbx-scene-analysis` skills.
- **Server-authoritative** cooldowns, word validity and damage.
- **Input.** Big text box on mobile. Gamepad users get a quick-word wheel of recently used and suggested words.

## Risks

| Risk | Mitigation |
|---|---|
| Heaviest build of our ideas (4–6 weeks) | Evergreen genre (war, destruction): less dependent on the typing wave |
| Mobile performance with destruction | Chunk limits, debris pooling, LOD; test with the device simulator skill |
| Balance (long words = always best) | Cooldowns scale with power; no repeats; category counters (ice beats fire) |
| Voxel Wars adds typing | Ship the typing + castle combo first; our identity is words, theirs is guns |

## Scorecard (idea-validation §2, 2026-11-11)

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Demand | 2 | Shooter type has 554 games (RoTerminal); word cluster ~80k CCU |
| 2 | Momentum | 2 | Voxel Wars +13,306% growth; Survive Your Ideas rising |
| 3 | New games break in | 2 | Voxel Wars, Survive Your Ideas, Ragdoll Wars (6.1k) |
| 4 | Openness | 2 | No word-combat game; shooters are crowded |
| 5 | Engagement | 2 | Voxel Wars 13.1 min vs 9.2 median |
| 6 | Money | 2 | Power words proven by Survive Your Ideas; Voxel Wars sells nothing yet |
| 7 | Edge | 2 | Clear twist, but 4–6 weeks to ship |
| | **Total** | **~14** | Build only with this twist, after or alongside Own a Word |

## Forecast (odds and ranges, not a promise)

- **Base:** ~300–2,000 CCU.
- **Clips go viral and it lands on Up-and-Coming:** ~5–10k+. High variance: PvP games live or die on
  the first 2 weeks of matchmaking quality (full servers).

## MVP scope (4–6 weeks)

- [ ] 1 map, 2 voxel castles with Crowns, 8v8, build phase + siege
- [ ] Word → effect table (6 categories, ~500 mapped nouns, letter-block fallback)
- [ ] RU + EN dictionaries, server-side validation, no repeats per match
- [ ] Kill feed with the word, end-of-round MVP screen
- [ ] Map/mode vote, 2 modes (Classic, King of the Hill)
- [ ] 3 power words + 2 Words pass + repair kit, purchase points on death and low Crown
- [ ] Funnel: Join → FirstWord → FirstHit → FirstRoundEnd → SecondRound → D1 return
