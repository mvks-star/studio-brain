> Снимок `r-projects/Ideas/MARKET-2026-11-26.md` (2026-11-26). Правки — в репозитории, сюда только переснимать. Карточка: [[Game Ideas]]

# Market check 2026-11-26 (RoTerminal + Roblox search) and 8 ideas

Read 2026-11-26 ~morning UTC in the built-in browser: RoTerminal home, `/list/top`, `/list/new`,
`/list/trends` (words in new game names, this month vs last), `/list/type`; Roblox omni-search API for
"ragdoll", "eat", "mukbang", "feast". `/list/words` and `/list/search` need sign-in — not read.
Method: `roblox-game-growth` → `market-research/idea-validation.md` (scorecard 0–3 × 7, 15+ = build).
**Scores are rough estimates from public trackers, not Roblox data.**

## What's moving

**Words in new games' names (this month vs last):** Ragdoll 797 games **+401%** · Throw 803 **+273%** ·
Food 257 **+217%** · Christma 319 **+480%** · Santa 127 **+568%** · Present 97 **+322%** · Snow +83% ·
Realistic +195% · Evolution +75% · Animal +65% · Million +82%. Falling: +1 −31%, Egg −57%, Steal −57%,
Brainrot −62%, Tycoon −40%, Simulator −40%.

**Game types rising this week:** Rhythm +38.7% (small, 21K) · Animal sim +27.6% (77K) · Pet care +20.2% ·
Strategy +14.5% · Idle +12.8% · Zombies +12% · Disaster survival +11.7% · Horror +11.5% · Physics sim +11% ·
Dress up +10.8% · Cops and robbers / Heists +10.4%. Falling: Social deduction −27.5%, Runner −23%,
Murder mystery −20%, +1 per second −15%.

**Rising games this week:** Superpower Ragdoll Physics +3,018% (6.2K) · Draw Your Cart! +2,905% (8.1K,
Coloring & Drawing) · Illegal Bikes +2,790% · Silent Killer Simulator +2,511% · Dream.exe +2,385%.
Big & climbing: 99 Nights in the Forest +30% (event), Dress To Impress +31%, Build a Bakery +31% (10K),
Steal an Anime Pack +37%, Fish For Sea Animals +25%, Practical Basketball +16%, Barber Empire +14%.

**Ragdoll right now (CCU):** Hyper Realistic Ragdoll 49K (28 days old) · BloxNG crash physics 19K ·
Ragdoll Soccer 17.7K · Mechs vs Kaiju's Ragdoll 10.3K · Realistic Ragdoll MMA 10.1K · Bloody Ragdoll
Physics 8.3K · Superpower Ragdoll Physics 6.2K (+3,018%) · Ragdoll Research 6K · Defeat Ragdolls for
Powers 5.8K · Ragdoll Samurai 5.7K. New this week: Superhero Ragdoll Engine 322, Ragdoll Reality 294,
Horror Ragdoll 150, Ragdoll Buttons 133, Ragdoll Trampoline Park 128.
→ **Wave, and it is filling up** (797 new games this month; most new ones stay < 500 CCU). Only a
sharp twist shipped in days can still catch it (idea-validation §2a).

**Throw wave:** Throw Food For Animals 148K (−6.8%), Throw a Seed 32K (−11%), Shoot Arrows For Animals
25.6K (+12%), Throw a Friend for Monsters 9K. Leader is cooling while the word count grows → late.

## 3 ragdoll ideas

| # | Idea (one line) | Twist vs leaders | Score |
|---|---|---|---|
| R1 | **Ragdoll Sledding! ❄️** — sled down a giant snowy mountain, crash = ragdoll flies, distance/air time = coins, upgrade sled & mountain, Christmas map | Ragdoll + Christmas (+480%) + Snow; leaders are sandbox/fighting, nobody does a seasonal "launch-and-crash" progression | ~14/21 — build only if shipped in ≤5 days |
| R2 | **Ragdoll Stunt Park** — hoverboard / wall run / wall climb stunts, combos for score, every bail is a ragdoll crash with replay cam | We already have SKATER movement systems + `Rig`; stunts + crashes = clip-able moments | ~13/21 |
| R3 | **Ragdoll Chefs** — co-op kitchen (Overcooked-like) where everyone is a wobbly ragdoll; orders, chaos, Christmas dinner level | Cooking 332K + Physics sim +11% + "Fun with friends"; ties into Eat THE Feast world | ~13/21 |

## 5 other ideas

| # | Idea (one line) | Why now (data) | Our edge | Score |
|---|---|---|---|---|
| O1 | **Draw Your Sled!** — draw any sled/vehicle, it becomes a physics vehicle, race down Christmas hills; best drawings rated | Draw Your Cart! +2,905% (8.1K) this week; Christma +480% | **Catch the Artist drawing canvas** already built and battle-tested | ~16/21 → build |
| O2 | **Raise a Reindeer** 🦌 — pet care: hatch/raise baby reindeer, train them to fly, race Santa's sleigh | Pet care +20%, Animal sim +27.6%, Santa +568% | SKATER Flight system for flying races; Starter Kit pets/shop | ~15/21 |
| O3 | **Survive Krampus Night** — 99 Nights-style co-op survival in a snowy village, hide from Krampus (folklore, not IP) | 99 Nights +30%, Horror +11.5%, Christmas | Cheese Horror experience (horror loop, offers), Flashlight system | ~14/21 |
| O4 | **Build a Gingerbread Bakery** — cozy build + bake tycoon, decorate a gingerbread shop, serve customers | Build a Bakery +31% (10K), Food +217%, Christmas | Kit economy/shop/leaderboards; low build risk | ~14/21 |
| O5 | **Christmas Rhythm Battle** — rhythm duels on Christmas songs (royalty-free), win outfits | Rhythm +38.7% (but small, 21K total) | UI motion kit; small build | ~11/21 — only as a mode |

Already on our list and supported by today's data: **Unwrap THE Present** (Present +322%, Christma
+480% — but 97 new "Present" games this month, so ship fast) and **Eat THE Feast** (owner's idea,
[Eat-THE-Feast/](Eat-THE-Feast/README.md), ~17/21).

## Takeaways
- December is the window: Christmas words are exploding; anything we build now should launch with a
  Christmas table/map and swap to a normal one after.
- Ragdoll is crowded; if we touch it, combine it with a season or with systems we already own, and ship
  in days.
- Our unfair advantages: CTA drawing canvas (→ Draw Your Sled), Unwrap co-op giant-task design
  (→ Eat THE Feast), SKATER movement systems (→ Stunt Park, Reindeer flight), Starter Kit for everything.
