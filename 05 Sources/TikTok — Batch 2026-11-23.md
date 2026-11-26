---
type: source
tags: [source, tiktok, ai-gamedev, 3d, performance, animation, references]
status: draft
updated: 2026-11-23
---
# TikTok — Batch 2026-11-23 (10 видео)

- Файлы: `00 Inbox/files/tiktok-2026-11-23/tt01.mp4` … `tt10.mp4` (прислал владелец 23.11, ссылок на посты нет — только ник автора с водяного знака).
- Вид: короткие видео TikTok, 16–68 с, у всех есть звук.
- Как смотрели: ffmpeg → 1 кадр/с листами 5×2, полный кадр для карточек с промптами. Текст = вшитые субтитры + надписи + карточки.
- ✅ 26.11: расшифровка tt05/tt06 не нужна (владелец: всё полезное записано); видео tt05, tt06 удалены. Было: **речь без субтитров не расшифрована**: tt05, tt06 (субтитров нет), у tt01/02/07/08/10 субтитры прочитаны с шагом 1 с — пропущены отдельные слова (в тексте ниже [в скобках] — восстановлено по смыслу). Для полного текста нужен Whisper.

## Видео
| # | Автор | Тема | Тип |
|---|---|---|---|
| tt01 | @oddblockstudios | Lag Hunt — 4 Sonnet-сабагента ищут лаги | метод |
| tt02 | @momentumcash | 3D-модели убивают FPS — как чинить | метод (видео помечено «AI-generated») |
| tt03 | @cordhub_ | «10 min + Codex» — воксельные пропсы | референс |
| tt04 | @cordhub_ | «VFX с GPT 6.2 Astra. Codex лучше Claude» — аура | референс / байт |
| tt05 | @gfxcomet | UI-частицы `ParticleEmitter2D` (Studio Beta) + STATS UI | новость + референс |
| tt06 | @oddblockstudios | Silhouette Method — 94 % точность 3D | метод |
| tt07 | @oddblockstudios | Промпт: design spec перед сборкой 3D | метод |
| tt08 | @momentumcash | Animation Critic Method | метод |
| tt09 | @bonorostudios | Хэтч спиритов — sneak peek | референс |
| tt10 | @oddblockstudios | Design Spec Method — one-shot 3D | метод (подробно) |

### tt01 — Lag Hunt (sonnet agents find what slows phones)
Речь: «Have your Claude agent deploy Sonnet [subagents] to hunt down [lag in] your Roblox game. [One on] scripts, [one on] parts and models, one on your effects and one on UI. I have each [find what] slows down phones, [fix the] worst one first, so your game runs smoother for every player.»
Карточка «claude agent sends out 4 sonnet subagents to hunt lag»:
- **scripts** — loops that never rest
- **parts** — too many, too detailed
- **effects** — particles on phones
- **sounds + ui** — heavy stuff on screen
- → **fixes the worst first**

### tt02 — Your 3D Models Are Killing Your FPS (here's how to fix it)
Речь: «Tell your Claude [to find] every 3D model slowing down your Roblox game. Have it simplify collisions, remove unnecessary shadows, lower detail on distant objects, and combine parts that never move separately. Then test performance before and after to log what improved.» На экране: «BEFORE: LAGGY / AFTER: SMOOTH».

### tt03 — Btw, 10 min + Codex
Только надпись. Показ воксельных пропсов в одном стиле: сундук, подарок, сейф, зелье, корона на подушке, мешок денег, кристаллы, фонарь, яйцо на подставке. Референс стиля «вокселя/студы» для пропсов симулятора.

### tt04 — Just makin these VFX With GPT 6.2 Astra
Надписи: «Just makin these VFX With GPT 6.2 Astra.» / «Codex is better than Claude.» Аура из бирюзово-фиолетовых лент вокруг R6-персонажа. Утверждение «Codex лучше» — без доказательств, это вовлечение. Референс ауры.

### tt05 — UI Particles (gfxcomet)
Пост @RobloxCreators: «Add sparkle, feedback, and polish to your UI with 2D particles, now in Studio Beta. Control speed, drag, and spread, then animate color, size, and transparency over time. Perfect for hit feedback, celebration bursts, and ambient sparkle.» Devforum (с экрана):
- `ParticleEmitter2D` — новый UI-модификатор: вставляешь под любой `GuiObject`, текстура через `TextureContent`, можно спрайтшиты.
- Включить: **File → Beta Features → UI Particles**, перезапустить Studio.
- Вспышка: `:Emit(n)`, есть `:Clear()`.
- ⚠️ «During this Studio beta period, you can't publish live games…» — пока бета, в живую игру не опубликовать ❓ (точную формулировку проверить на devforum).
Дальше: STATS-окно (персонаж + плитки 60 %, 9, 5, 56, 15, 6, 40h 30m) с пиксельным dissolve-переходом, gfxcomet.com. ❓ Речь не расшифрована.

### tt06 — Silhouette Method (how we get 94% accurate 3d models)
Шаги на экране: 1/6 the mockup → 2/6 claude's first 3D build → 3/6 lay the outlines on top (68 %, «only in the mockup / only in the 3D model / both match») → 4/6 round 1: crop, compare, fix (92 %) → 5/6 round 4: matched (94 %) → 6/6 final model → рендер в Blender со свечением. Промпт дословно — в [[Design Spec Method]]. ❓ Речь не расшифрована.

### tt07 — Roblox devs, try this prompt to generate 3d models
Речь: «Tell your Claude [to write] a design spec before it builds. Give it a hero shot, an exploded diagram and a turnaround shot. Write down every number: the size of each part, exact counts, a hex code [for] every colour, what glows and what moves. [Tell] it to build the 3D model based off of [the spec], not the images.» Карточка-пример спеки GOBBLE RAIL — в [[Design Spec Method]].

### tt08 — The Animation Critic Method (10/10 method)
Речь: «Tell your Claude [to use] Blender to create custom animations for your Roblox game. Then have [a] Fable 5.2 critic agent to review the animations frame by frame and have it identify stiff movements, awkward poses, bad [timing] and unnatural transitions. Then tell Claude to automatically fix the keyframes and animation curves based on the critic's feedback. Repeat until the animations pass the review, then import them into Roblox Studio.»
Карточка «FABLE 5.2 CRITIC · FRAME BY FRAME» (лог):
- reviewing sword_slash · 24 frames
- frame 6 — stiff legs, no crouch
- frame 10 — arm moves, body doesn't
- frame 14 — no weight on front foot
- frame 24 — snaps back to idle
- fixing keyframes + curves…
- pass 3 · all frames approved

### tt09 — how did I get addicted to hatching spirits in my own game
Надписи: «how did I get addicted to hatching spirits in my own game» / «spirits hatching sneak peek». Референс хэтча: алтарь, «TAP TO OPEN», цвет вспышки = редкость (бирюза → фиолетовый → золотое кольцо → розовые серпы → белая вспышка), плашка «COMBO NEW!», кнопки **HATCH AGAIN / LEAVE**, «+MORE GEMS».

### tt10 — Design Spec Method (how we one-shot our roblox game's 3d models)
Речь: «Teaching you guys something I call the spec method to one-shot 3D models using Claude Code. A common theme from my videos is that context is key. … [The first step] that I take is to generate the reference images: hero image, a turnaround image and an exploded diagram. Then the next [step] is turn the pictures into a spec. You'll notice that sometimes Code isn't really good with vision, so I'll hand [it to] a better vision model like Gemini to build this, explaining in high detail exactly what's going on in this diagram. [Here's the] exact prompt that I use to generate these specs. [The] spec has to cover proportions, parts, colours, glow and moving parts. Here's an example of the spec and the build. See this? … And once I [hand Claude] that information, it will generate this. And here's how [it] looks in my game.»
Слайды: 2/7 step 1: generate the references · 3/7 step 2: turn the pictures into a spec («a vision model reads the images and writes down every number») · 4/7 what the spec has to cover («where there's no number, the agent guesses; guesses are where models break») · spec vs the build · step 3: hand claude the spec + the images («one prompt in Blender») · в игре: босс-файт «DAY 2 BOSS FIGHT».

## Главное
1. **Контекст решает (3 видео oddblockstudios):** перед 3D-сборкой — картинки-референсы (hero, turnaround, exploded) → спека с цифрами от сильной vision-модели (Gemini) → Claude строит по спеке в Blender → сверка силуэтов (IoU) раундами до остановки роста.
2. **Цифры вместо «на глаз»:** пропорции в % длины, точные количества, hex на каждый материал, что светится, что двигается. Где нет числа — агент гадает, там модель ломается.
3. **Критик-агент для анимаций:** отдельный агент смотрит кадр за кадром и пишет конкретные ошибки по номерам кадров; Claude правит ключи и кривые; цикл до «approved».
4. **Lag Hunt:** 4 параллельных сабагента по зонам (скрипты / парты / эффекты / звук+UI), чинить худшее первым, мерить до и после.
5. **UI-частицы нативно** (`ParticleEmitter2D`) — скоро конфетти/искры в UI без костылей; пока бета.
6. Референсы: воксельные пропсы (tt03), аура (tt04), STATS UI с dissolve (tt05), хэтч-ревил с цветом редкости (tt09).

## Выводы (мои)
- tt06 ≈ то, что у нас уже есть в [[Low-poly Model Pipeline]] (IoU-цикл). **Новое — шаг «спека с цифрами» перед сборкой** и правило «строить по спеке, а не по картинкам». Это закрывает дыру «детали внутри силуэта не видны цифрам».
- Vision у Gemini сильнее → совпадает с CLAUDE.md («Gemini — визуальная критика»). Спеку пишет Gemini, строит Claude.
- Animation Critic закрывает часть роли «Аниматор персонажей ❌» в [[Team]]; критик — Gemini (визуал), Fable 5.2 — как в видео.
- «Codex лучше Claude» (tt04) — байт без сравнения, не учитываем.
- @oddblockstudios — 3 из 10 видео, все про AI-пайплайн → кандидат в разработчики для отслеживания. **25.11 владелец: частично да.**

## План
| # | Что | Куда | Приоритет |
|---|---|---|---|
| 1 | Шаг «Design Spec» в 3D-пайплайн: Gemini пишет спеку по промпту → Claude строит по спеке → IoU-цикл | [[Design Spec Method]] → `blender-image-to-3d` (Hybrid mode) | 🔥 1 |
| 2 | Прогнать на одной модели (напр. пропс для Starter Kit/Unwrap) и сравнить «без спеки / со спекой» | [[Low-poly Model Pipeline]] | 🔥 1 |
| 3 | Lag Hunt как чек-лист + 4 сабагента (только чтение, отчёт «худшее первым») | [[Launch Checklist]], роль QA в [[Team]] | 2 |
| 4 | Animation Critic: Blender-анимация → критик кадр за кадром → правки → импорт | новый скилл/заметка, роль «Аниматор» | 2 |
| 5 | `ParticleEmitter2D` — следить за релизом, потом добавить в `roblox-ui-motion` (конфетти, искры) | [[Kit Libraries]] | 3 |
| 6 | Референсы tt03/04/05/09 — кадры в `03 References` | `03 References/` | 3 |
| 7 | Расшифровать речь tt05, tt06 и пропуски. **25.11 владелец: Whisper не ставить** (чужие репо — риск). Замена без установки: ElevenLabs Scribe через уже подключённый коннектор (звук вырезаем ffmpeg), платно кредитами — ждёт «да» владельца | этот файл | ✅ 26.11 отменено: не нужно, видео удалены |

## Решения владельца (23.11) → куда записано
> ⚠️ Всё ниже — **не проверено** (видео + пояснения владельца). Перед использованием проверить в реальной игре/модели; в скиллах помечено «untested».
| # | Решение | Записано |
|---|---|---|
| tt02 | Оптимизация моделей (коллизии, тени, дальние объекты, склейка) → в Starter Kit. От владельца: самое полезное — выключать физику у объектов, до которых игрок не дотянется (за игровой зоной, декор) | `rstudio-skills/roblox-starter-kit/reference/performance.md` + раздел в его SKILL.md |
| tt01 | Lag Hunt + защита от эксплоитов и оптимизация скриптов — нужно, но **экономно**: один дешёвый агент, не четыре | там же, «Agent budget» |
| tt10/07 | Design Spec: hero → turnaround (одной картинкой ради экономии; по ракурсам отдельно только если сложно/не выходит) → exploded → спека → сборка. Moving parts учитывать для экспорта. Мелкие повторяющиеся детали **рисовать, а не моделить** (кукуруза = конус с нарисованными рядами) | `blender-image-to-3d` SKILL.md (Hybrid mode) + `references/design-spec.md`; [[Design Spec Method]] |
| tt06 | Silhouette Method — уже делаем | [[Low-poly Model Pipeline]] |
| tt09 | «TAP TO OPEN» — идеальная минималистичная подсказка (шрифт, цвет, размер, иконка); анимация открытия — на заметку | [[Tap To Open — Hatch Reveal]] |
| tt08 | Animation Critic → новый скилл для анимаций R6/R15, **не тестили** | `rstudio-skills/roblox-animation/DRAFT.md` (черновик, не SKILL.md) |
| tt05 | `ParticleEmitter2D` — поэкспериментировать | план п. 5 |
| tt04 | Аура — очень понравились эффекты | [[Aura R6 — cordhub]] |
| tt03 | Воксельные пропсы — референс второго стиля построек | `rstudio-skills/roblox-map-builder/reference/voxel-props.md` + кадры `voxel/` |

## Связано с
[[Low-poly Model Pipeline]] · [[Design Spec Method]] · [[VFX Compare Loop]] · [[Team]] · [[Launch Checklist]] · [[Kit Libraries]] · [[Game Feel]]
