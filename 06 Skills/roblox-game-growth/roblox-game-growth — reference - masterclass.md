---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/masterclass.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/masterclass.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Roblox masterclass — rules to check every plan against

Condensed from "Roblox Game Development & Business Strategy: Complete Masterclass" (7 pages,
summary of a creator's transcript series). Paraphrased; each rule has a "How to apply" line.

## 1. Market research: pick the right game to make

- Don't clone front-page viral trends; they die fast. Look for **smaller niches with high
  engagement**.
- Track games gaining momentum (RoTerminal, RoWatcher, CCUCheck: see `../market-research/`), sort by visits, and look for a
  **high CCU relative to total visits** — strong retention without big exposure.
- Best targets: released within the last month, simple to build (obby, tycoon/simulator), with a
  solid core loop but an **absent developer** (bugs, broken mechanics, ignored community).
  Their comments and Discord list exactly what to fix.
- Play the reference game **at least 2 hours**; map its progression funnel and friction points.
- Fix its retention gap with long-term progression (classes, skill trees, D1→D7 goals).
  Case: "Farm or Die" took "Alien Ranch" (~3.5k CCU peak, buggy, no long-term progression),
  fixed bugs and added a class system → months of steady income.

**How to apply:** for a new project or a pivot, list 5–10 candidate games with CCU/visits ratio,
age, update date, like ratio; read their complaints; pick one where the fix list is clear.

## 2. Game design: simplicity, UX and the 20% rule

- Roblox design is derivative. Keep a proven loop and change **~20%**: the **Fantasy** (main verb /
  theme: steal, raise, escape…) and one **Unique Mechanic**.
- Simulator core loop: **leave base → get thing → return**. Winners differ in **Tension**,
  **RNG** (before acquisition: lucky block; after: roll stats at base) and **level design**.
- **Tension is paramount**: PvE chase (tsunami, monster), PvP pressure (others can hit you while
  you flee), or timers.
- **Simple scales, fancy fails.** Core audience is young (~9). Every input needs an instant,
  obvious effect. Depth comes from mastering simple actions, not learning systems.
- Build depth through interaction (e.g. free-form base building), not rules.
- Include a **Social Flex**: a visible way to show progress (skins, titles, trails, leaderboards).
- **Cross-platform**: ~30% of top-game players are on console; mobile is large too. Bad gamepad
  or touch UX leaves money on the table.

**How to apply:** name the game's Fantasy, Unique Mechanic and Tension source in one line each.
If the title/icon don't show the unique mechanic, that is a discovery bug. Test every interaction
with gamepad and touch (ClickDetector-only puzzles, small buttons, hover-only hints fail).

## 3. Execution and team

- Ideas are cheap; ~80% of success is the idea + execution, ~20% data optimization.
- The real bottleneck is **reliable talent**. Split roles: developer (code) vs producer
  (design, data, monetization).
- Give contractors a strict **reference sheet** for art style; inconsistent output is the lead's
  fault.
- "Hire fast, fire faster": missed deadlines, excuses or toxicity → remove quickly.
- The lead owns 100% of the outcome.

**How to apply:** in plans, give every task an owner and a check; flag tasks that need assets
from someone else (sounds, models) as blockers early.

## 4. Onboarding and progression funnels

- **The first 90 seconds decide the game.** Post-mortem "Raise Anomaly": ~$44k then died in a
  month — the title promised pet-raising but play started with stealing (drop-off), and
  upgrades 2–3 were priced so high players quit around minute 10.
- Frictionless start: **auto-equip** starting items; no menu navigation needed to play.
- **Contextual tutorials**: teach a mechanic only when the player first needs it (show the food
  shop when food runs out). No front-loaded tutorial.
- Progression walls kill D1. **Test on a fresh alt account**, never on a dev account with
  progress.
- Track **funnel analytics** step by step (first upgrade, second, …) to see exact drop-offs.
- The title must match the first 30 seconds of gameplay.

**How to apply:** walk the first 5 minutes on an alt account with a stopwatch; list every moment
without feedback, every menu, every wall. Add a funnel step for each early milestone.

### 4b. Onboarding format: tutorial, cutscene, or both

Pick one per game (and A/B it with a funnel). All four are valid; what changes is what the player
gets out of the first minute.

| Format | What it is | Good for | Keep it |
|---|---|---|---|
| **Tutorial only** | Contextual hints while playing (arrows, highlights, "press E") | Games whose loop is the hook (obby, simulator, tycoon) | Each step ≤ 10 s, taught when first needed |
| **Cutscene only** | Camera shots + text/voice that sell the world, the threat, the goal | Horror, story, adventure — mood is the hook | 10–30 s, skippable after the first view, ends IN gameplay |
| **Cutscene → tutorial** | Short intro for the "why", then contextual hints for the "how" | Games with a story AND a mechanic to learn | Cutscene ≤ 20 s, first hint fires within 5 s after |
| **Explainer cutscene** | Cutscene that also shows a system (a rival, a mode, a pass perk) in action | Showing what's possible (rat mode, VIP area) so players want it | Show it being used, don't lecture; ≤ 30 s |

Rules that apply to every format:
- The player must be **playing within ~30 s** of joining. Every second of non-play before that is
  where the first-session curve drops.
- **Skippable** after the first time (and for returning players always). Never replay it on rejoin.
- Track it: funnel steps `CutsceneStart` → `CutsceneEnd` / `CutsceneSkipped` → `FirstAction`. Compare
  D1 and minute-2 drop-off between formats before deciding.
- Showing a game pass or premium perk inside the cutscene is fine as **content** ("look what the
  rat can do"), not as an ad wall; the purchase prompt still comes later, contextually.

⚠️ The "4-minute unskippable game-pass video filters out broke players and raises D1" meme is a
joke and the maths is wrong: D1 in Creator Hub is measured over everyone who joined, so players who
quit during the video count as lost. D1 and DAU drop, Roblox recommends the game less (it ranks on
engagement and retention), and the few who remain were your payers anyway. Never recommend long
unskippable intros or ad-walls; recommend the short formats above.

## 5. Live ops (data-driven updates)

- A game is never finished. Two streams: **Patches** (frequent fixes, balance, anti-cheat) and
  **Updates** (weekly content).
- Each update is a **hypothesis**: "If we add X, metric Y improves".
  - Low average playtime → add random events / more to do.
  - Low D1 → fix onboarding.
  - Low payer conversion → cheap starter packs.
- Build hypotheses by **triangulating**: qualitative (Discord, complaints, YouTubers playing),
  quantitative (bounce, D1, funnel drop-offs), competitor research.
- The **core audience** (most dedicated players) beta-tests updates in Discord before launch.
- Never trade the economy's long-term health for short-term revenue.
- Weekly cadence: **Plan Sat · Build Mon–Wed · Internal test Thu · Beta Fri · Launch Sat**.
- Watch low-view YouTube videos of kids playing to spot UI friction.

**How to apply:** every plan item states its target metric; schedule items into that weekly
cadence; after launch compare against the baseline.

## 6. Monetization

- Every product solves a pain: **waiting/effort**, **FOMO**, or **social flex**.
- Biggest lever (tripled the creator's revenue): **consumable developer products** over one-time
  game passes (24 h base lock, instant hatch, 2× offline earnings) — they are rebought.
- **Loss leaders**: very cheap, stackable entry products to get players over the first purchase.
- **Purchase pathways**: not only a HUD shop button — a "not enough cash → open shop" prompt
  (not spammy) and **physical purchase points in the highest-traffic spots** of the map.
- Have **whale products** (expensive, limited) from day 1.

**How to apply:** list the game's pain points (deaths, waiting, losing progress, being seen);
map each to a consumable; place prompts where players already stand (spawn, death screen,
end screen, next to the hard puzzle).

## 7. Mindset

- No "copium": don't blame the algorithm, the market or the team — the metrics are yours.
- Discipline over motivation: do what you said, when you said.
- Pay people on time, every time.
- Failures are data, not defeats. Focus on your own metrics and community.

## Conclusion

Success = simple, tense core loop + obsessive tracking + contextual onboarding + consumable
monetization, iterated weekly.
