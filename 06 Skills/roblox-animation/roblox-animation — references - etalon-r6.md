---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/etalon-r6.md"
---
> Снимок `rstudio-skills/roblox-animation/references/etalon-r6.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# ETALON — the owner's reference R6 animations (measured 2026-12-05)

> **Owner 2026-12-05: "this is THE animation standard".** The old defaults of this skill (procedural cycles, the
> "starting timings" table, SKATER fight style) were rejected as garbage. Every new R6 animation starts from the
> numbers here, and is checked against them. A clip the owner sends for a specific job still beats this file for
> that job.

**Source:** Ragdoll Sledding workspace on 2026-12-05.
- `BestWalkAnimR6`: 4 walks by different authors.
- `High Quality R6 Combat Animations`: 62 clips. 40 of them are unique; the rest are mirrored or duplicate copies.

**Copies in the vault:** `03 References/files/animations/refs/r6_workspace_2026-12-05/`:
- `keyframes_dump.txt`: every key of every clip;
- `metrics.json` and `deep.json`: all curves at 60 fps;
- `summary.md`: one row per clip;
- `sheets/*.png`: key poses, 3/4 front + profile, HIT frames marked.

**Re-measure any clip:** `scripts/dump_keyframes.luau` → `scripts/analyze_keyframes.py` → `scripts/keyframe_deep.py`.

**Licence:** ❓ community models. Learn the style and the numbers from them. Ship their KeyframeSequences only if the owner confirms.

**Axes:**
- Body space = HumanoidRootPart (+X right, +Y up, −Z forward).
- `yaw` + = torso turned to its left.
- `pitch` + = leaning forward.
- Limb `fwd` + = the limb points forward; `out` + = raised sideways.
- `y` = torso height offset in studs (− = lower).
- Angles in degrees, times in seconds, 60 fps.

## 1. How the etalon clips are built (production facts)
- **Every pose is Linear easing.** Nobody hand-eases in the Roblox editor: the curves are made in Moon Animator or
  Blender and **baked** at 60 fps (key every 0.0167 s) or 30 fps (0.0333 s). The ease lives in the baked spacing.
  → We bake at 60 fps, Linear, like them. Never ship 5 sparse keys with Roblox easing for a body motion.
- **Sparse keys (2–6) only for static poses and holds:** Block, BlockingHitReaction (2 keys, 0.133 s), Equip/Unequip
  (2–4 keys, arms only), Parryed, Revive.
- **Priority:**
  - Idle = `Idle`, Walk = `Movement`, everything else (run, dash, attacks, reactions, traversal) = `Action`.
  - Two of the author walks were wrong (one `Action`, one `Core`). Ours: walk always `Movement`.
- **Markers:**
  - `Hit` on the contact frame of every attack.
  - `Event` at 0.033 s on dashes (start velocity / VFX).
  - `Pause` on Ledge Hang (0.567 s: the script freezes the hang).
  - `Grip` on the paired grab (2.05 s). Grip and Grip Victim are a **synced pair** of equal length, 3.283 s.
- **Mirrors instead of new work:** HitReaction1/2, Dash A/D, Clash1/2 and WallRun L/R are mirrors (yaw sign flipped).
  Variants 3–5 of hit and block reactions are plain copies, so the game picks randomly from 2 real ones.
- **Loops:** walk, run, idle, block, wall run, knocked walk/idle. Everything else is one-shot.

## 2. The two combat styles — pick one per game, never mix inside a combo
| | **Style A: "full body" (legs work)** | **Style B: "torso only" (legs locked)** |
|---|---|---|
| Clips | Combat1–5 with `Hit`, DownSlam, Uptilt, Dash | second Combat1/2/5 set (0.725 s), Clash1/2 |
| Legs relative to the torso | 36–155° of motion: stance changes, kicks, spins | **0°: legs never move relative to the torso.** The whole body pivots as one block |
| Torso | yaw whip up to ±89° (Combat2: −82 → +84 = 166° in 0.1 s), crouched y −0.25…−0.58 | yaw −96…+107 (whole-body twist), almost no drop (y −0.19…+0.08) |
| Arms | chamber early, the torso delivers | **lag the torso by 2–10 frames** (drag), the free arm whips after |
| Reads as | martial arts, kicks, flips, launchers | arcade, fast mash combos, low-effort readable, works under any walk animation |
| Use when | a real fighting game, PvP with stance | simulators, mash-attacks, animations layered over running |

The owner's note: in some combat clips the legs don't animate at all and only the torso moves — that is Style B,
which is deliberate.

## 3. Attack timing (Style A, measured)
| Clip | Length | Hit | Anticipation / strike / recover | Torso at the hit | Crouch y | What it is |
|---|---|---|---|---|---|---|
| Combat1 | 0.517 | 0.217 | 26 / 16 / 58 % | yaw 4 → −49 | −0.14…−0.40 | left jab with a body twist |
| Combat2 | 0.667 | 0.283 | 27 / 15 / 58 % | −82 → +2 (whip) | −0.34…−0.58 | hook |
| Combat3 | 0.700 | 0.267 | 21 / 17 / 62 % | +89 → −57 | −0.25…−0.58 | kick (leg up, body leans back) |
| Combat4 | 0.617 | 0.183 | 11 / 19 / 70 % | +19 → −37 | −0.32…−0.57 | quick follow-up |
| Combat5 | 0.817 | 0.150 | 4 / 14 / 82 % | 46 → −86, then a full spin | −0.53…+0.23 | finisher: spinning kick, early hit |
| DownSlam | 0.833 | 0.467 | 42 / 14 / 44 % | front flip (pitch 360°) | −1.0…+0.8 | air axe kick |
| Uptilt | 1.000 | 0.417 | 37 / 5 / 58 % | 360° spin | −0.48…0 | launcher |

**Rules from these numbers:**
1. **Hit lands at 30–42 % of the clip** (fast pokes). Big moves land at 42–56 %. Finishers can hit very early (18 %) and spend the rest on show.
2. **Recovery is the longest part, 58–70 %.** It ends in a **hold of 0.27–0.35 s** on the end pose (the combo window), not a return to idle.
3. **Strike = 0.07–0.12 s** (14–19 %): that is 4–7 frames at 60 fps from coil to contact.
4. **Overlap chain:** the striking limb's own motion (relative to the torso) peaks **0.08–0.13 s before the Hit** (the chamber).
   The torso's turn speed peaks **1 frame before the Hit** (0.017 s). The head peaks together with the torso.
   So the arm loads first, then the body whips and carries it into contact.
5. **Speeds:** the torso peaks at 800–1900 °/s on a strike, limbs at 1000–2000 °/s, spins at 3000 °/s.
   Peak/mean speed = 3–5 (snappy: slow, slow, BANG, settle). The share of the clip moving faster than half the peak is only 14–32 %.
6. **Settle after the peak:** 0.08–0.3 s for punches, 0.6 s for spins and flips.
7. **Stance:** Style A fights crouched (torso y −0.25…−0.58). The body drops into the strike, never stands tall.
8. **Combos are seamless: each attack STARTS exactly at the previous one's END pose** (torso yaw and height):
   - Style A: Combat1 ends at yaw −52 / y −0.39 → Combat2 starts at −52 / −0.40. Combat2 ends at +82 / −0.58 → Combat3 starts at +74 / −0.58.
   - Style B: Combat1 ends at +107 → Combat2 starts at +106. Combat2 ends at −137 → Combat5 starts at −130.
   - The sides alternate L/R through the combo.

   Build a combo as one long strip in Blender, then cut it at the end holds. Never return to the guard between hits.

**Style B timing** (0.706–0.725 s, keys every 0.0196 s):
- the torso peaks at 0.27–0.37 s (38–51 %);
- the arms peak 2–10 frames after the torso;
- holds: a short one at the start (0–0.13 s) and a long end hold (0.4–0.68 s);
- peak/mean 2.8–4.9.

## 4. Reactions, defence, movement skills
| Clip | Length | Keys | Shape |
|---|---|---|---|
| HitReaction (2 real) | 0.517 / 0.583 | 23 | All parts jolt together in the **first 0.08–0.13 s**: torso yaw ±63, pitch back −27, drop −0.16. **The head moves with the torso** (corr +0.92, it gets thrown, no counter-rotation). Settle 0.27 s, then a hold 0.13–0.2 s. Fast share 0.19 = one jolt, then still |
| BlockingHitReaction | 0.133 | 2 | a nudge only: yaw −15, pitch −2. Played over Block |
| Block | 0.167 / 0.333 | 2 | static pose, loop. Variant 2 leans back −20 and crouches −0.31 |
| Blockbroken | 2.2 loop | 5 | stagger: pitch −17…+18, crouch −0.4…−0.5, slow |
| Parryed | 1.133 | 6 | arms thrown wide, sparse keys, hold 0.5–0.9 |
| Clash1/2 | 0.5 | 31/51 | mirrored pair, Style B, yaw ±36, hold from 0.3–0.37 |
| Dash W/A/S/D | 0.283 | 18 | `Event`@0.033. W: lean forward up to 38°, yaw up to 59. S: lean back −34. A/D: yaw ∓20. Hold the end pose 0.08–0.1 s. Peak speed at 0.03–0.05 s (instant burst) |
| Landed | 0.467 | 23 | arms react first (0.02–0.08), torso 0.17, head last 0.33 (overlap down the chain). Deep squat y −1.18, pitch +42, recovers by the end |
| KnockedDownFlat | 2.0 | 57 | fall onto the back (pitch −73…−102) with a turn, hold 0.5–2.0 |
| Knocked idle / walk | 2.0 / 1.333 loop | baked | lying, y −2.1, small breathing; walk = crawl with the legs together (L/R corr +0.97) |
| WallRun L/R | 0.605 loop | 24 | lean 40° forward, yaw 20° toward the wall side, big leg swing ±65 |
| Ledge Hang / Climb | 0.967 / 1.633 | 19 / 50 | hang pulls up y 0.23 → 0.88 then `Pause`. Climb baked at 30 fps |
| Equip / Unequip | 0.233 / 0.133 | 4 / 2 | arms only, no body |

## 5. Cycles — key pose tables (copy these, then adjust)
At contact the front leg is forward, the back leg back. Passing = legs together. "Same" = the mirror on the other step.
| Clip | Cycle | Lean | Crouch y | Bob | Twist yaw / head | Contact: front leg / back leg | Arms at contact (front / back) |
|---|---|---|---|---|---|---|---|
| Walk1 (haynob) | 1.0 (clip has 3 cycles) | 2–4 | 0 | 0.11 | ±2.5 / 0 | +22 / −30 | +26 / −10, out 5 |
| Walk2 (emm1gar) | 0.917 | 5 | 0 | 0.11 | ±5 / ±3 | +23 / −50 | +35 / −35 |
| Walk3 (Gusthavuo) | 0.867 | 6–7 | −0.08…−0.16 | 0.08 | ±3.4 / ±2 | +22 / −34 | +11 / −24, out 8 |
| **Walk4 (roblox_boi)** | 0.760 | 5–12 | −0.18…−0.31 | 0.13 | ±4.4 / ∓4.3 | +43 / −49 | ±55, out 11 |
| Combat Walk | 1.333 | 4–8 | −0.07 | 0.06 | **±12.5 / ∓12.5** | +19 / −26 | right arm ±24, **left arm held (guard)** |
| **Run** | 0.533 | **26–28** | −0.28…−0.45 | 0.17 | **±26.5 / ∓24** | +30 / −100 | ±100 (anime pump), arms out to 40 |
| Run (variant) | 0.533 | same | same | same | same | same | right arm held back (−60…−77, out 33–62): carries something |

**Cycle rules:**
1. **Arms are opposite to the same-side leg** (corr −0.85…−0.97). The legs are opposite to each other (−0.8…−0.94), never perfectly mirrored in time.
2. **The back leg reaches further than the front leg:** back 1.2–2.2× the front (−30 vs +22, −50 vs +23, −100 vs +30 in the run). The body leans over the front foot.
3. **Lowest point = contact** (max leg spread), highest around passing. Bob 0.06–0.13 studs for a walk, 0.17 for a run, twice per cycle.
4. **Torso twist is always countered by the head:** corr −1.0, head yaw ≈ −torso yaw, so the face stays forward. Walk 2.5–5°, combat walk 12.5°, run 26.5°.
5. **Lean:** walk 2–12°, run 26–28°, wall run 40°. Crouch grows with speed (walk 0…−0.3, run −0.28…−0.45).
6. **Walk cycle 0.76–1.0 s, run 0.533 s.** Match the game's WalkSpeed with `AdjustSpeed`.
7. **Overlap in cycles:** the arms' and legs' own peaks are spread 0.1–0.5 s apart. No two parts peak on the same frame (Walk1: arms 1.73, head 1.75, torso 1.85, legs 2.25 / 2.78).
8. **Character via one arm:** a held or guard arm (combat walk, run variant) instantly says "fighter" or "carrying". Use it instead of inventing new legs.

## 6. Idle (etalon)
1.683 s loop, 102 baked keys, priority Idle. Almost still:
- breathing = torso y moves 0.016 studs;
- arms drift ±2–4°;
- legs 2°;
- head yaw a constant −3, torso yaw a constant +2 (slightly turned, not square to the camera).

The parts' slow peaks are spread over the loop (torso 0.38, legs 1.2, arms 1.5–1.6, head 1.55), so nothing moves in sync.
**An idle is subtle:** if a viewer notices the loop, it is too big.

## 7. Checklist before showing the owner (compare with the etalon numbers)
- [ ] Style picked (A or B) and kept for the whole set; walk/run/idle from §5–6 numbers.
- [ ] Baked at 60 fps, Linear; sparse keys only for static poses.
- [ ] Priority and Loop as in §1; `Hit` marker on contact; `Event` on dash start.
- [ ] Attack:
  - hit at 30–42 % (finishers may be earlier);
  - strike 4–7 frames;
  - recovery ≥ 55 % with an end hold of 0.27–0.35 s;
  - torso peak 1 frame before the Hit;
  - limb chamber 0.08–0.13 s before it;
  - crouch −0.25…−0.6 (Style A).
- [ ] Reaction: jolt in the first 0.1 s, the head goes with the body, settle about 0.27 s, then a hold.
- [ ] Cycle:
  - arms opposite to the legs;
  - back leg further than the front;
  - lowest at contact;
  - head counters the torso twist;
  - lean and crouch per speed;
  - no two parts peaking on the same frame.
- [ ] Mirrors made for L/R variants instead of new work.
- [ ] `analyze_keyframes.py` run on our clip: its numbers sit inside the etalon ranges above (write any exception and why).
