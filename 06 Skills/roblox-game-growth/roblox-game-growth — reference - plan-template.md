---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/plan-template.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/plan-template.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Plan template

Save as `TODO-<topic>.md` in the game folder. Keep it a checklist people can tick.

```markdown
# <Game> — <goal> task list (vN)

Written <date>, based on <analytics export dates> and <code/Studio check, play-tested yes/no>.

Legend: **[Claude]** = code in Studio / repo · **[You]** = Creator Hub, map, art, decisions ·
**[Both]** = you decide, I code. Scope: <the user's words, e.g. "functionality only">.

## Why this order
| Metric | Value | Meaning |
|---|---|---|
| ... 5–10 rows: DAU, source mix, D1, D7, session, first-session 5 min, search CTR, payers, languages |

Order: **broken → first minutes → come back tomorrow → discovery/translation → money.**

## Already done (with evidence)
- ✅ <item> — <file / play-test result>

## P0 — Broken right now
### P0.1 <title> — [Claude]
- Evidence: <console line / test>
- Effects for players: <bullets>
- Fix: <steps, files>
- Check: <how we know it works>
- **[You]** <publish / decision needed>

## 1. Bug fixes
## 2. First minutes (hypothesis: raises 5-min retention / D1)
## 3. Come back tomorrow (hypothesis: raises D1/D7)
## 4. Discovery & translation (hypothesis: raises search CTR / non-English retention)
## 5. Money (only after 2–3 are live)
## 6. Measure
- [ ] Export the same CSVs + new funnel 3–4 days after shipping
- [ ] Targets: D1 __%, 5-min __%, session __ min

## Order
1. ...
```

## Item rules

- One hypothesis per section, one check per item.
- Name files and functions; say "create from code if missing" for UI that may not exist.
- List what the user must provide (asset IDs, map parts, decisions) inside the item, tagged [You].
- Fit the weekly cadence: Plan Sat · Build Mon–Wed · Test Thu · Beta Fri · Launch Sat.
