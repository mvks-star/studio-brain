---
type: reference
tags: [reference, vfx, textures, catalog]
status: active
updated: 2026-11-21
source: "https://raw.githubusercontent.com/Sytranom/VFXStudio/refs/heads/main/VFXData.json (публичный каталог плагина VFX Studio, Sytranom, MIT по докам)"
---
# VFX Studio Catalog

Полный список текстур плагина **VFX Studio** (Sytranom), который у владельца открыт в Studio. Найден через разбор [[VFXmith]] 21.11.
Файл: [vfx-studio-catalog.tsv](<files/vfx-studio-catalog.tsv>) — `id, name, keywords, grid, resolution`, 9 178 строк, 320 КБ.

- Использование: `rbxassetid://<id>`; если `grid` есть — флипбук: `FlipbookLayout = Grid<g>x<g>` (2/4/8), частицы должны «стареть».
- Ключевые слова (сколько текстур): Form 1203, Flare 990, Other 896, Impact 863, Beam 781, Circle 644, Smoke 601, Slashes 583, Text 536, Spec 430, Lightning 331, Fire 299, Swirl 288, Energy 244, Grid 168, Ground 119, Water 112, Star 90. Флипбуков: 2 752.
- Текстура на **чёрном** фоне — только additive (LightEmission 1); на прозрачном — работает и с LightEmission 0.
- Лёд/иней для начала: `125731804949428` FrostFB1 (4×4), `18451844545` CrystalMist2 (8×8), `73183723808058` ShardFBTexture (4×4), `123907985773127` / `115113720377592` GlassShard, `133177921955501` Frost_Shield_Threshold_01, `18454568370` CrystalBeam1, снежинки `42427179`, `11684597215`. Кольцо-флипбук из отзыва: `126034245450101` (4×4).
- Права: текстуры загружены их авторами; для коммерческой игры проверять ❓.

Связано: [[roblox-vfx]], [[VFXmith]], [[Skills Index]].
