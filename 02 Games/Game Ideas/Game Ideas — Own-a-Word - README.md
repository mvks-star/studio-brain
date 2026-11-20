---
type: source
tags: [snapshot, game-ideas]
status: snapshot
updated: 2026-11-20
source: "r-projects/Ideas/Own-a-Word/README.md"
---
> Снимок `r-projects/Ideas/Own-a-Word/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Game Ideas]] · Репозиторий: [[r-projects]]

# Own a Word / Займи Слово

> **Status: idea, not built.** Written 2026-11-12 from the market check of 2026-11-11
> ([[Game Ideas — README|../README.md]]). Scorecard ~17/21 → build.

## One line

**Simulator + words + every word in the dictionary exists once in the whole game** (type it first
and it's yours forever: it appears on your plot with your name and earns; others can steal it in a
typing duel) + 15–25 min sessions.

One codebase, two dictionaries: **"Займи Слово [🇷🇺]"** for CIS and **"Own a Word"** for everyone else.

## Why it should work

It joins the strongest parts of the three best references (numbers from 2026-11-11):

| From | Proof | What we take |
|---|---|---|
| Survive Your Ideas | 5.29M daily players, 83.8% returning | "Type a word, it becomes real" |
| LICENSE PLATE GENERATOR | 18.6 min session, 96.6% likes, Top Trending RU/KZ/UA | "Each item exists once in the whole game" + display wall + luck passes |
| Sweep The Moon | 22.6 min, 97.5% likes | Leave base → collect → return → upgrade loop |
| Rarest Answer Party | 7.7k CCU in 18 days (but 53% likes) | Players care about how rare their word is |

**Nobody does it (Roblox search, 2026-11-11):** "own a word", "claim a word", "steal a word",
"займи слово", "word collector", "rarest word" show no word-ownership game. Closest: Type a Pet! (71 CCU),
Steal the Alphabet (35), Steal a Alphabet (2).

## Masterclass check

- **Fantasy:** you own words, and the world knows it.
- **Unique mechanic:** global first-come ownership + steal duel.
- **Tension:** letter field PvP and PvE (Letter Eater), steals, weekly land-grab drops.
- **Social flex:** "Who owns *dragon*?" lookup, name plates, leaderboards.
- **Simple scales:** type a word, see it appear. No rules to learn first.

## Core loop

1. **Letter Field** (leave base): letters rain down. RNG rarity: common О/А/E, rare Ъ/Ё/Щ (RU) and
   Q/Z/X (EN). Gold and rainbow letters are worth more. Fill your bag.
2. **Return to your plot** and type a word you can spell from the letters in your bag.
3. **Free word → yours.**
   - It appears as a 3D object (or a letter sculpture) with a plate "Owned by <name> since <date>".
   - It earns coins/sec = letter points × length × rarity.
4. **Taken word →** the game shows who owns it. Press **Steal** to start a 20 s typing duel.
   Offline owners are protected by a Lock (consumable or free daily lock).
5. **Upgrade:** bag size, magnet, letter luck, walk speed, plot slots. Unlock bigger plots and themes.

## Tension

- **PvP:** in the field you can bonk other players so they drop letters.
- **PvE:** the **Letter Eater** monster roams the field.
- **Duels:** your best words can be stolen, so you defend them.

## Come back tomorrow / next week

- **Weekly dictionary drop.** A new category unlocks at a fixed time (animals → food → space → …).
  First come, first served. This gives CCU spikes on a schedule and a D7 reason to return.
- **Daily Golden Word.** A riddle, and the first player to solve it gets a legendary word.
- Daily streak shown on join (skill: low D1 → streak + unlock tomorrow).

## Social flex and virality

- A global search board: everyone checks who owns "mom", "Roblox", "pizza".
- Owner plates are visible to everyone who walks past your plot.
- Leaderboards: richest dictionary, longest word, most steals.
- YouTube and TikTok hook: "I claimed ___ before anyone else", "I stole a YouTuber's word".

## Money (only after retention works)

- **Consumables (rebought):**
  - 24 h Lock (protects words from steals; the masterclass "24 h base lock").
  - Letter pack.
  - Wildcard letter.
  - Luck ×2 for 15 min.
- **Passes**, copying the Plate Generator price points:
  - +1 plot slot I/II/III: 99 / 149 / 199.
  - Luck ×2: 149. Luck ×3: 249.
  - Money ×2: 249.
  - +1 letter per catch: 249.
- **Whale from day 1:** Gold frame / animated name plate, 999. VIP 199.
- **Purchase points:** next to the Steal button (Lock offer when someone attacks), on the field
  ("bag full → bigger bag"), on the plot when slots run out. Not only a HUD shop button.

## Tech notes

- **Global uniqueness.** One DataStore key per word, claimed with `UpdateAsync`. A MemoryStore
  sorted map gives a fast "is it taken" check across servers. Plate Generator does the same for plates.
- **Dictionaries.**
  - Whitelisted word lists for RU and EN (pick sources with a license that allows commercial use).
  - Players can only claim dictionary words, never free text. That keeps moderation simple.
  - Still pass any typed text through `TextService` filtering before showing it to others.
- **3D for every word.**
  - The top ~2–3k concrete nouns get a model (Creator Store, our art, or Roblox's in-experience
    generation API, if it fits the budget and rate limits; check the docs first).
  - Every other word becomes a letter-block sculpture, colored by rarity.
- **Duel.** A server-authoritative typing check. Never trust the client for word validity or timing.
- **Cross-platform.** Mobile keyboard input must be big and instant; give gamepad users an
  on-screen letter picker.

## Risks

| Risk | Mitigation |
|---|---|
| Late joiners find the good words taken | 100k+ words per language, steals keep words moving, weekly drops, long words worth more |
| Ownership disputes / griefing | Server-authoritative claims, Lock, duel cooldowns, no free text |
| Wave timing (typing wave started Oct 2026) | MVP in 2–3 weeks. The collection loop is less timing-dependent than round games |
| 3D cost per word | Letter sculptures as the default, models only for popular nouns |

## Scorecard (idea-validation §2, 2026-11-11)

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Demand | 2 | Word cluster ~80k CCU: Survive Your Ideas 56.7k, Rarest Answer Party 7.7k, Word Battle 4.8k, Finish the Word 3.3k, Word Game RU 2.7k, Spelling Race 1.5k |
| 2 | Momentum | 3 | Survive Your Ideas +4,777% growth, Rarest Answer Party new |
| 3 | New games break in | 3 | Survive Your Ideas, Rarest Answer Party, Plate Generator all <6 weeks old |
| 4 | Openness | 2 | Survive Your Ideas holds most word players, but its loop is different; nobody does ownership |
| 5 | Engagement | 2 | Incremental Simulator median 11.1 min; our references 18–22 min |
| 6 | Money | 2 | Simulation genre $15.2K per 1K CCU (RoWatcher, 2026-11-03); word games sell cheaper |
| 7 | Edge | 3 | No ownership game exists; MVP shippable in 2–3 weeks |
| | **Total** | **~17** | Build |

## Forecast (odds and ranges, not a promise)

- **No algorithm pickup:** ~200–1,500 CCU on ads and search.
- **D1 ≥ 20%, session ≥ 15 min, lands on Up-and-Coming:** ~5–15k CCU. My estimate is ~1 in 5 with
  good execution. RoWatcher's base rates: 4–28% of games reach a milestone, depending on early signals.

## MVP scope (2–3 weeks)

- [ ] Letter Field with falling letters, bag, rarity tiers, Letter Eater
- [ ] Plot with 10 slots, word placement, coins/sec
- [ ] RU + EN dictionaries, server-side validation, global claim (DataStore + MemoryStore)
- [ ] Owner lookup board ("Who owns …?")
- [ ] Steal duel (20 s) + Lock
- [ ] Letter-block sculptures + ~300 models for the most typed nouns
- [ ] 5 passes + 3 consumables, purchase points at the Steal button and on a full bag
- [ ] Funnel: Join → FirstLetter → FirstWord → FirstClaim → FirstSteal/Defend → D1 return
- [ ] First weekly drop ready for launch week
