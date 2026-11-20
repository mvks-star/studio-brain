---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/TODO-build.md"
---
> Снимок `r-projects/Unwrap-the-Present/TODO-build.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Unwrap THE Present! 🎁: build plan

> Written 2026-11-04. Target launch **Thu 2026-11-19 or Fri 2026-11-20**: the wave's 17–39 day
> peak window then lands on Dec 6–28 (MARKET-2026-11-04.md).
> Owners:
> - **[Claude]**: code, configs, docs.
> - **[You]**: Studio setup, build, art, ads, group.
> - **[Both]**: playtests and tuning.

## 0. Setup (Nov 5)
- [x] [You] Group: HyperVisor Studio. Universe 10774699261 with the Lobby place 129071034452318 (2026-11-04).
- [x] [You] Living Room place created: 88796148206150 (2026-11-05).
- [ ] [You] Turn on API Services (DataStore, MemoryStore) for the universe.
- [x] [Claude] **Lobby build (2026-11-04):** graphics, snowy map, 5 portals with zones, 5 stalls, 5 boards,
  invisible walls, void zone, snowfall. Visuals only, no scripts; see [[Unwrap THE Present — LOBBY|LOBBY.md]].
- [ ] [You] Lobby: set Lighting.Technology = Future, then publish.
- [ ] [Claude] Packages: `ReplicatedStorage.Shared`, `ServerScriptService.Shared`. Init loaders. `PlacesConfig`.

## 1. Week 1 (Nov 5–11): the core loop is playable
- [ ] [Claude] DataService (ProfileStore schema v1), GemService, PlaceRouter.
- [ ] [Claude] PartyPadService (Solo / Friends / Public pads → reserved server) and the run-place guard.
- [ ] [Claude] RunStateService, PresentService (12 layers, tiles, layer clear + shrink), TearService.
- [ ] [Claude] BagService, SellService (Shredder), RunShopService (tools 1–7, bag, speed).
- [ ] [Claude] HUD (coins, bag, LAYER x/12 bar), RunShop UI, Results UI, return to lobby.
- [ ] [You] Living Room map, Shredder, lobby layout with pads; placeholder present materials.
- [ ] [Both] **Playtest 1 (Nov 11):** solo run time, first-sale time, tool pacing.

## 2. Week 2 (Nov 12–18): everything that makes it fly
- [ ] [Claude] ElfService, ToyDropService + Toy Index, WorkshopService + Workshop UI, CosmeticShop.
- [ ] [Claude] Game passes and dev products (DESIGN §7), PurchaseService, the "Clear this layer" product.
- [ ] [Claude] Badges, analytics funnels, tutorial arrows, rejoin prompt, daily and group rewards, leaderboards.
- [ ] [Claude] Finale cutscene (the Cheese Cutscene module can be reused), layer-clear FX, bubble-wrap popping.
- [ ] [Claude] **Story intro cutscene** (first run only, saved flag `Flags.IntroSeen`; skippable after 3 s; 5-second
  camera swoop on later runs). Explains why a giant present is in the room and why you unwrap it.
  Built with the `roblox-cutscenes` skill (Director + ScreenFX). Beats (~25 s):
  1. **Snowy town at night** (2 s establishing shot). Santa's sleigh fights a blizzard over the rooftops.
  2. **The slip** (3 s). A gust hits; the biggest present on the sleigh (gold tag "THE BIG ONE") slides off the back.
  3. **Down the chimney** (3 s). It drops into a house chimney: soot puff out of the fireplace, BOOM.
  4. **It grows** (3 s). Camera inside the living room: the present lands on the rug, sparkles, and swells to
     house size. Ornaments rattle, the toy train derails.
  5. **The tag** (4 s). A magic gift tag floats down to the player: *"To whoever unwraps me first. Before
     Christmas morning! — S."* Sparkles from the tag shrink the player to toy size (this is why everything is giant).
  6. **The elf** (5 s). The elf house door bursts open; Head Elf: *"Santa's biggest present fell down here!
     Help us unwrap it before morning, and whatever's inside is yours!"* He points at the Shredder ("paper = coins")
     and the workshop counter ("better tools!").
  7. **Go** (2 s). The camera returns to the player; the tutorial arrow points at the nearest piece of paper.
  - Why the player cares: **the mystery prize** + **"before morning"** (soft urgency; the speed badge and
    leaderboard time make it real). The finale pays it off: the teddy bear's golden key opens **Chapter 2: the North Pole**.
  - Needs: a sleigh + Santa silhouette model, a house exterior shot (reuse the lobby's snowy pines/mountains), the gift
    tag model, a Head Elf NPC (the elf rig from DESIGN), 4–5 voice-less speech bubbles, sounds (wind, crash, sparkle, elf giggle).
  - Owners: [Claude] script + camera + FX + bubbles; [You] review the timing, Santa/sleigh model if you want a custom one.
- [ ] [You] Tool models, glove skins, toy models (40), elf model, sounds.
- [ ] [You] Icon, 3 thumbnails, title and description that keeps the secret ("what's inside?").
- [ ] [Both] **Playtest 2 (Nov 16):** full run with 3–6 players, mobile check, economy tuning.
- [ ] [Claude] Re-check the wave (MARKET table) on Nov 18 before launch.

## 3. Launch (Nov 19–20) and after
- [ ] [You] Publish, start ads, post in the group.
- [ ] [Claude] Day 1–3: read the funnel, likes and avg visit. Fix the biggest drop first.
- [ ] [Both] +1 week: HARD mode. +2 weeks: Chapter 2 North Pole. Dec 18: Christmas event. January: Mystery Box rename.
