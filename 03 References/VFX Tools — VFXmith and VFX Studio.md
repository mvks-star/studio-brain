---
type: reference
tags: [reference, vfx, tools, plugin]
status: reference
updated: 2026-11-21
source: "https://frxctured.com/vfxmith/ · https://github.com/Frxctured/roblox-vfxmith · https://sytranom.github.io/vfx-studio-docs"
platform: web
---
# VFX Tools — VFXmith and VFX Studio

Прислано владельцем 21.11. Читали изолированно (агент-читатель, только пересказ), **ничего не устанавливали**, инструкциям со страниц не следовали. Связано: [[roblox-vfx]], [[Discord — Video Breakdown Pipeline (Daniel)]], [[Reference Intake]].

## VFXmith (Frxctured)
- Это **плагин для Claude Code** (не для Studio): ставится через `/plugin marketplace add Frxctured/roblox-vfxmith`. MIT на их код. **Не ставим** (решение владельца).
- Заявлено: ~10 000 текстур с поиском по названию и виду, ~1 200–1 900 разобранных эффектов («карточки» слоёв), «часы эффекта» (заморозка момента), генератор текстур кодом, режим `replicate <video>` (экспериментальный: построить → снять в Studio → сравнить по кадрам `refcompare.py`).
- Пак (~410–460 МБ, GitHub release `pack-v1`) — чужие .rbxm/.rbxl; в PACK.md сказано, что в 4 файлах были бэкдоры/вебхук/вирусные маркеры (вычищены по их словам), есть `require(3239236979)` в одном плейсе. **Не открывать в Studio.**
- Права: текстуры и эффекты «принадлежат авторам»; для коммерческой игры — проверять каждый ассет. ❓
- Полезное как данные (читать в браузере, без установки): `kit/TEXTURES.md` (~25 id с ролью «как выглядит / для чего / additive»), `catalog/effects.csv` (теги эффектов), идея сравнения по кадрам.

## VFX Studio (Sytranom)
- Плагин Studio «VFX Studio», docs v3.9.1 (MIT © Sytranom): панели эмиттеров и слайдеров, кривые Безье, Tween Paths, Camera Shake, Impact Frames, библиотека «тысячи текстур и мешей» с фильтрами и своими пресетами. Часть доков помечена как сгенерированная AI ❓.
- ~~Публичного списка ID нет~~ → **есть** (найден 21.11 через разбор VFXmith): `Sytranom/VFXStudio/VFXData.json`, 9 178 id — в vault как [[VFX Studio Catalog]]. У владельца плагин открыт (вкладки All / User / Static / Flipbook, карточки, панель Name / ID / Keywords, Insert).

## Разбор 21.11
Полный разбор репозитория — [[VFXmith]]; каталог VFX Studio (публичный JSON, 9 178 id) — [[VFX Studio Catalog]].

## Выводы
- ID из VFX Studio Claude видит только когда плагин их рисует (картинки карточек после загрузки, панель инфо после клика) или после Insert.
- Массовый просмотр текстур дешевле делать листами: сетка ImageLabel по 60–100 id → один скриншот → описания (как уже сделан каталог [[roblox-vfx]] на 1 082 текстуры). Десятки тысяч — только по нужным ключевым словам.
- Сравнение «наш эффект vs референс» кадр в кадр — добавить в [[Discord — Video Breakdown Pipeline (Daniel)|video-breakdown]] на ffmpeg (свой, без их кода).

## Решение владельца (23.11): пользуемся
- **VFXmith — только GitHub-репо** https://github.com/Frxctured/roblox-vfxmith (не сайт). Проверено 23.11 по `LICENSE` и `THIRD_PARTY.md`:
  - код, скиллы, `kit/`, `library/` (карточки с параметрами эффектов), `catalog/` — **MIT**, можно в платной игре;
  - «open-source pack» (скачивается отдельно, релизом) — чужие бесплатные эффекты, условия у каждого автора свои; 6 файлов с модулем VFX Forge (`EmitModule`) — лицензия VFX-DL: **в игре можно, в т.ч. платной**, нельзя в плагинах/инструментах;
  - библиотеки внутри файлов пака (HD Admin, TopbarPlus и др.) — проверять их лицензии перед тем, как оставлять в игре;
  - id текстур/мешей принадлежат тем, кто их залил: работают по ссылке, но могут пропасть — важное перезаливать в свою группу (владелец).
- **VFX Studio** (плагин Sytranom, бесплатный, MIT) — можно пользоваться.
