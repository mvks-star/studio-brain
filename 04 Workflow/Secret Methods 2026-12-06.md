---
type: research
tags: [research, skills, quality]
status: proposal
updated: 2026-12-06
---
# Секретные методы по скиллам (ресёрч агента, 6.12)

Агент (Sonnet) по заданию из [[Gamedev Priorities]]: планка до поиска, как в replicate-mode. Правила из раздела «что поменять» — **предложения**, в скиллы не внесены (ждут владельца). Непроверенное — ❓.

# Секретные методы — 6.12.2026

Гипотеза: сильные заставляют ИИ **собирать готовые ассеты** и писать логику, а не **рисовать визуал кодом**.

**Итог (5 строк):**
1. UI (designer) — ⚠️→✅ по методу: картинки + 9-slice это официальный путь Roblox; новая находка: Gemini НЕ делает прозрачность, наш промпт «transparent background» надо заменить на chroma-green + вырезание.
2. Blender / lowpoly — ✅: у самого Studio есть `generate_mesh` (лимит треугольников, 4 превью, сегментация до 8 частей) и `segment_mesh`; CC0-паки (Kenney) как «библиотека». Видео-доказательств от топ-авторов нет ❓.
3. Анимации — ✅ как черновик: `generate_animation` (R15, до 10 с), Animation Capture (видео → R15, <15 с), Mixamo/HEAT ретаргет. Всё в бете; наш ETALON-стиль и гейты остаются как приёмка.
4. Карты — ⚠️: ассеты-паки + модульные киты (официальный гайд) — да, мы уже так делаем (ShapeKit); новое — `generate_procedural_model`, `insert_asset`.
5. Катсцены ⚠️ (камера ключами в Moon Animator + экспорт CFrame), build-fx ❌ (это по природе код, внешнего «секрета» нет), image-gen ⚠️ (методы есть, но это про нашу собственную проблему прозрачности).

**Честная оговорка:** «сильных креаторов с доказательством на видео» по этим темам найти не удалось — поиск выдаёт официальные доки Roblox и DevForum-треды. Критерий «показано работающим в видео/посте» выполнен для доков/DevForum, но не для «секретов топ-студий». Всё, что опирается только на сторонний блог, помечено ❓.

---

## Планка (по духу replicate-mode): фиксируем ДО поиска
- **Считается методом:** конкретный, повторяемый, с названным инструментом/паком/шагами, показанный в доках, DevForum-треде, девлоге или видео.
- **Не считается:** общие советы («используй ИИ»), маркетинг, платные курсы и подписки (RoDesigner и т.п. — только метод, не рекомендация), непроверяемые числа («×5 быстрее»).

---

## 1. roblox-ui-designer (+ ui-motion)
**Планка:** метод = шаги от картинки до работающего ImageButton с названным инструментом. Не метод: «нарисуй красивый UI».

**Методы:**
1. **9-slice вместо градиентов/страйков.** ImageLabel/ImageButton → `ScaleType = Slice` → 9-Slice Editor, линии границ; углы не масштабируются. Проверено: официальная дока. [docs 9-slice](https://create.roblox.com/docs/en-us/ui/9-slice), [9-Slice Editor, DevForum](https://devforum.roblox.com/t/full-release-of-the-9-slice-editor/1580023). ✅ верифицировано (метод), «×5 быстрее» — оценка владельца ❓.
2. **Тень = размытый прямоугольник, нарезанный 9-slice, под элементом** (вместо UIStroke/Shadow кодом). Ответ в DevForum: [Figma→Roblox, shadows & icons](https://devforum.roblox.com/t/help-with-exporting-figma-to-roblox-drop-shadows-icons/2985833). Верифицировано как приём из треда, не как «поток топ-студии».
3. **Лимит 1024×1024:** Roblox ужимает картинку больше 1024, ломая измеренные SliceCenter — в 9-slice лучше мелкий исходник/несколько картинок. Источник — реплика сообщества ❓: [DevForum](https://devforum.roblox.com/t/how-to-use-9-slice-on-more-complex-images-not-just-a-solid-1-color/558297), [Figma→Studio треды](https://devforum.roblox.com/t/importing-high-resolution-uis-from-figma-to-roblox-studio/2504749).
4. **Прозрачность из ИИ-картинок: Gemini (Nano Banana) не выдаёт alpha.** Рабочий приём — генерировать на сплошном #00FF00 и вырезать (HSV/colorkey). Примеры: [Philipp Schmid](https://www.philschmid.de/generate-stickers), [nano-banana-2-skill (GitHub, green screen + despill)](https://github.com/kingbootoshi/nano-banana-2-skill). Там же: Nano Banana плохо держит ровные сетки и иногда подмешивает зелёный в спрайты ❓ (отзыв одного разработчика: [roboticape](https://roboticape.com/2026/03/07/generating-game-sprites-with-gemini-image-generation-nano-banana-pro-lessons-learned/)). Для 9-slice это критично: ровные края.

**Что поменять в скилле:** в промпте из [[Image UI Test (2026-12-01)]] заменить «transparent background» на «solid flat #00FF00 background, no green in the element, same corner radius on all corners», добавить шаг «вырезать ключом и проверить кайму/края перед измерением SliceCenter»; для тени — готовый размытый 9-slice-слой вместо UIStroke/UIShadow кодом.

---

## 2. roblox-ui-motion
**Планка:** метод = готовый ассет/анимационный файл, а не твин-код. Не найдено ничего за пределами уже имеющегося (UIMotion — код, это норма: движение UI в Roblox делается именно твином). **Вывод: гипотеза к этому скиллу неприменима ❌.** Совет только один — картинки-слои (блик, ореол) брать готовыми спрайтами и вращать/сдвигать кодом (уже так в UIMotion).

---

## 3. blender-image-to-3d (+ lowpoly-style)
**Планка:** метод = инструмент, превращающий референс/текст в сетку без ручного моделинга, с лимитами и показанными шагами. Не метод: «используй ИИ-генератор» без названия и лимитов.

**Методы:**
1. **Studio Assistant `/generate_mesh`:** текст ИЛИ картинка (не оба), опциональный Part как bbox, лимит треугольников (по умолчанию 10 000, меньше = low-poly), для текста — план сегментации (до 8 частей) → 4 превью → Confirm → Add to place. ✅ [Assistant guide](https://create.roblox.com/docs/en-us/assistant/guide.md). Статус беты в доке не указан ❓.
2. **`/segment_mesh`** (early preview): режет импортированный MeshPart на части (до 5 имён за прогон) — полезно после Hunyuan/TRELLIS GLB для «подвижные части отдельно». ✅ та же дока; результат зависит от топологии.
3. **GenerationService:GenerateModelAsync** — схемы `Car5`, `Body1` (мульти-меш, с лимитом треугольников): [доки](https://create.roblox.com/docs/parts/model-generation). Только две фиксированные схемы; для нас вторично.
4. **CC0-паки как «библиотека»:** Kenney (Fantasy Town Kit 160+ объектов, Platformer Kit, Retro Urban Kit; форматы FBX/OBJ/GLB, импорт через Home → Import 3D): [гайд Kenney по импорту](https://kenney.nl/knowledge-base/game-assets-3d/importing-3d-models-into-game-engines), [Fantasy Town Kit](https://opengameart.org/content/fantasy-town-kit). Лицензию каждого пака проверять; «Roblox-made» ассеты бесплатны по памяти владельца.
- Из хранилища уже известно: Hunyuan/TRELLIS/TripoSG и ограничения лицензий — [[3D Generators]], [[Blender Quality Analysis 2026-11-26]]; автор miniansoti «Fully made with AI», какие именно инструменты — ❓ ([[miniansoti — источник (модели, VFX, ИИ)]]).

**Что поменять в скилле:** маршрут 0 перед моделингом в Blender: «простой статичный проп / низкополигонный → `generate_mesh` с лимитом 3–10K треугольников и референс-картинкой; проверить гейтами; Blender — только для того, что Studio не тянет (риг, точные пропорции)». Для lowpoly-style: добавить «лимит треугольников = стиль» (задавать в `generate_mesh`, а не ретопить вручную).

---

## 4. roblox-animation
**Планка:** метод = готовый движок/файл движения (генерация, видео-захват, ретаргет библиотечных клипов) с названными шагами и ограничениями. Не метод: «аниматоры используют ИИ».

**Методы:**
1. **Studio `generate_animation` (Prompt to Animation):** File → Beta Features → Animation Generation; Assistant → `/generate_animation` → New Animation (из текста) или Upscale (R6 → R15, «Motion Rebuilder»); длительность до 10 с; выход — стандартный R15; не R6 и не Advanced R15. Источник — **сторонний блог** [obby.fun](https://www.obby.fun/blog/roblox-studio-ai-animation) ❓ (официальной доки не нашёл; официальный DevForum лишь сообщает, что команда над этим работает: [Prompt-to-Avatar post](https://devforum.roblox.com/t/studio-beta-generate-game-characters-with-prompt-to-avatar/4964945)). Инструмент `generate_animation` есть в нашем Roblox Studio MCP (виден в списке инструментов сессии) — можно проверить на практике.
2. **Animation Capture (видео → R15):** Animation Editor → Avatar tab → Clip Editor → Import → Live Animation Creator; mp4/mov, один человек, один непрерывный кадр <15 с, стабильная камера; ключи появляются через ~минуту. ✅ [официальная дока](https://create.roblox.com/docs/en-us/animation/capture), [Live Animation Creator Beta](https://devforum.roblox.com/t/live-animation-creator-beta/1908284). Беты.
3. **Mixamo/HEAT → R15 через Blender:** импорт R15-рига, ретаргет HEAT Bridge, экспорт FBX → Animation Editor: [HEAT tutorial, DevForum](https://devforum.roblox.com/t/motion-capture-animation-into-roblox-with-heat-tutorial/3127168); проблема: R15 = 15 костей, у Mixamo больше, и без ретаргета не играет: [Mixamo import problem](https://devforum.roblox.com/t/mixamo-importing-problem/3039356). Библиотечные клипы Mixamo — проверить лицензию ❓.
4. Подводный камень (из блога ❓): петля не гарантируется, проверять скольжение стоп и склейку последнего-первого кадра — то же, что наши гейты foot slide / loop pop.
- Не включено сознательно: DevForum-эксперимент «AAA-анимация из игры → R15» ([тред](https://devforum.roblox.com/t/aaa-animation-retarget-to-roblox-tlou2-test/3937995)) — это вытаскивание чужих ассетов из файлов игры и автор сам пишет «worked sorta».

**Что поменять в скилле:** добавить «Шаг 0: черновик движения» — для R15-клипа сначала `generate_animation` или Animation Capture (владелец снимает видео-референс), затем наш ETALON-анализ/гейты как приёмка и правка ключей; для R6 (наш основной) — только Motion Rebuilder как референс-источник, не как финал. Предложение проверить на одном клипе по replicate-mode (число: foot slide, loop pop против etalon).

---

## 5. roblox-map-builder
**Планка:** метод = готовый набор модулей/паков + правила сборки (сетка, пивоты), показанный в доках/девлоге. Не метод: «строй из блоков красиво».

**Методы:**
1. **Модульные киты с единой сеткой и пивотами в логичном углу/точке стыка;** в Studio отключить Collisions, Snap to Grid, Rotate 45°; для sample-кита шаг 7.5 stud: ✅ [Assemble modular environments](https://create.roblox.com/docs/en-us/tutorials/use-case-tutorials/modeling/assemble-modular-environments). Кейс Beyond the Dark: одна сетка 16 stud на весь проект, 1 stud ≈ 28 см: [building architecture](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture). ✅.
2. **`/generate_procedural_model`** (текст/картинка → масштабируемая модель в `GeneratedFolder`, лимит 50 за 24 ч) и **`/insert_asset [ID]`** из Creator Store: ✅ [Assistant guide](https://create.roblox.com/docs/en-us/assistant/guide.md). Procedural Models на момент анонса (апрель 2026) были «скоро»: [Roblox newsroom](https://about.roblox.com/en-au/newsroom/2026/04/roblox-studio-going-agentic) ❓ текущий статус проверить.
3. **Material Generator** (бесшовные тайлы в `MaterialVariant`; Studs Per Tile, Organic) для пола/стен вместо раскраски кодом; Texture Generator — для текстуры конкретного меша (Beta): [Material Generator](https://create.roblox.com/docs/en-us/studio/material-generator), [Texture Generator](https://create.roblox.com/docs/en-us/studio/texture-generator). ✅ (какие PBR-карты сейчас — ❓).
4. Kenney-киты (см. п.3 выше) как готовые модули.

**Что поменять в скилле:** в Layout-фазу добавить «единая сетка и пивоты кита фиксируются ДО расстановки (по Roblox-гайду), киты/паки до примитивов; полы/стены — `MaterialVariant` из Material Generator, а не покраска».

---

## 6. roblox-cutscenes
**Планка:** метод = камера делается ассетом/редактором (не числами в коде) и воспроизводится известным способом. Не метод: «используй TweenService».

**Методы:**
1. **Moon Animator: камера ключами (CFrame-трек) + рига, экспорт папки CFrame на кадр (60 FPS), воспроизведение в LocalScript через RenderStepped (Scriptable камера, AutoRotate выкл.), Reference Part = HumanoidRootPart для следования за персонажем.** [DevForum: Camera animations for cutscenes](https://devforum.roblox.com/t/camera-animations-for-cutscenes-and-gameplay/1181691). Верифицировано как приём; тред 2021 года, есть жалобы на рассинхрон при низком FPS ❓; эффекты/субтитры всё равно кодом. Moon Animator — плагин из Marketplace, не наш.
2. Приём без плагина: анимировать Part и каждый кадр ставить `Camera.CFrame` в RenderStepped (тот же тред/ответы).

**Что поменять в скилле:** оставить Cutscene-кит (он уже делает то, что Moon не умеет: эффекты, субтитры, HUD-lock), но добавить режим «импорт камеры»: принимать папку CFrame-кадров из Moon Animator/Blender (владелец снимает) как шот. Подтверждается как возможность, не как обязательное правило.

---

## 7. roblox-build-fx
**Планка:** внешний метод, где эффект «сборки по частям» делается ассетом, а не кодом. **Не найден.** Все примеры (DevForum, Coddy) — тот же код: спрятать часть, сместить, твинить обратно с задержкой, возвращать Completed последнего твина: [тред](https://devforum.roblox.com/t/tycoon-animations/833635), [Coddy](https://coddy.tech/learn/courses/roblox_game_factory_tycoon/build_animation). Реплика о лагах твина на сервере → эффект на клиенте ❓ (один ответ). Наш Assembler (один Heartbeat + BulkMoveTo, восстановление) уже сильнее. **Гипотеза ❌ для этого скилла.** Поменять: ничего; убедиться, что эффект запускается на клиенте.

---

## 8. roblox-image-gen
**Планка:** метод = конкретная модель/режим/параметр, дающий нужный тип картинки (спрайт, текстура, ортовид), с известными ограничениями.

**Методы:**
1. **Chroma-green для «прозрачных» картинок** (см. п.4 UI): [Schmid](https://www.philschmid.de/generate-stickers), [nano-banana-2-skill](https://github.com/kingbootoshi/nano-banana-2-skill). Заявление «Nano Banana 2.1 умеет 9-slice/прозрачность» ❓ ([layer.ai](https://layer.ai/models/google-nano-banana-2-1)) — только листинг, не проверено.
2. **Спрайт-листы через Gemini:** сетки неровные, нужна ручная нарезка ❓ ([roboticape](https://roboticape.com/2026/03/07/generating-game-sprites-with-gemini-image-generation-nano-banana-pro-lessons-learned/)).
3. **Studio Texture Generator** принимает картинку-референс стиля/палитры: [доки](https://create.roblox.com/docs/en-us/studio/texture-generator) — для текстур мешей вместо Gemini-картинки.

**Что поменять в скилле:** правило «для элементов с прозрачностью — просить сплошной #00FF00 и резать; ChatGPT-путь для alpha ❓ не проверен, держать как запасной»; для текстуры меша сначала Texture Generator.

---

## Сводка: кому что менять
| Скилл | Гипотеза | Главное изменение |
|---|---|---|
| ui-designer | ⚠️→✅ | промпт: chroma-green; тень = 9-slice blur |
| ui-motion | ❌ n/a | нет |
| blender-image-to-3d / lowpoly | ✅ | шаг 0: `generate_mesh` + лимит тр. |
| animation | ✅ (бета) | шаг 0: generate_animation/Animation Capture как черновик + наши гейты |
| map-builder | ⚠️ | сетка/пивоты кита до расстановки; MaterialVariant |
| cutscenes | ⚠️ | импорт камеры из Moon/Blender |
| build-fx | ❌ | нет |
| image-gen | ⚠️ | chroma-green, Texture Generator |

---

## Источники
- [Roblox: UI 9-slice](https://create.roblox.com/docs/en-us/ui/9-slice)
- [9-Slice Editor (DevForum)](https://devforum.roblox.com/t/full-release-of-the-9-slice-editor/1580023)
- [Figma→Roblox: shadows & icons](https://devforum.roblox.com/t/help-with-exporting-figma-to-roblox-drop-shadows-icons/2985833)
- [Figma high-res UI → Studio](https://devforum.roblox.com/t/importing-high-resolution-uis-from-figma-to-roblox-studio/2504749)
- [9-slice на сложных картинках](https://devforum.roblox.com/t/how-to-use-9-slice-on-more-complex-images-not-just-a-solid-1-color/558297)
- [Philipp Schmid — transparent stickers (Nano Banana Pro)](https://www.philschmid.de/generate-stickers)
- [kingbootoshi/nano-banana-2-skill](https://github.com/kingbootoshi/nano-banana-2-skill)
- [roboticape — Gemini sprites lessons](https://roboticape.com/2026/03/07/generating-game-sprites-with-gemini-image-generation-nano-banana-pro-lessons-learned/)
- [layer.ai Nano Banana 2.1](https://layer.ai/models/google-nano-banana-2-1)
- [Roblox Assistant guide](https://create.roblox.com/docs/en-us/assistant/guide.md)
- [Roblox Model generation](https://create.roblox.com/docs/parts/model-generation)
- [Roblox AI accelerated workflows](https://create.roblox.com/docs/ai/accelerated-workflows.md)
- [Roblox newsroom: Studio going agentic (15.04.2026)](https://about.roblox.com/en-au/newsroom/2026/04/roblox-studio-going-agentic)
- [Material Generator](https://create.roblox.com/docs/en-us/studio/material-generator)
- [Texture Generator](https://create.roblox.com/docs/en-us/studio/texture-generator)
- [Kenney — import guide](https://kenney.nl/knowledge-base/game-assets-3d/importing-3d-models-into-game-engines)
- [Fantasy Town Kit (OpenGameArt)](https://opengameart.org/content/fantasy-town-kit)
- [obby.fun — Studio AI animation (сторонний ❓)](https://www.obby.fun/blog/roblox-studio-ai-animation)
- [Prompt-to-Avatar (DevForum)](https://devforum.roblox.com/t/studio-beta-generate-game-characters-with-prompt-to-avatar/4964945)
- [Animation capture (docs)](https://create.roblox.com/docs/en-us/animation/capture)
- [Live Animation Creator Beta](https://devforum.roblox.com/t/live-animation-creator-beta/1908284)
- [HEAT mocap → Roblox](https://devforum.roblox.com/t/motion-capture-animation-into-roblox-with-heat-tutorial/3127168)
- [Mixamo import problem](https://devforum.roblox.com/t/mixamo-importing-problem/3039356)
- [Assemble modular environments](https://create.roblox.com/docs/en-us/tutorials/use-case-tutorials/modeling/assemble-modular-environments)
- [Beyond the Dark — building architecture](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture)
- [Camera animations for cutscenes (Moon Animator)](https://devforum.roblox.com/t/camera-animations-for-cutscenes-and-gameplay/1181691)
- [Tycoon animations (DevForum)](https://devforum.roblox.com/t/tycoon-animations/833635)
- [Coddy: build animation](https://coddy.tech/learn/courses/roblox_game_factory_tycoon/build_animation)
- Vault: [[Image UI Test (2026-12-01)]], [[3D Generators]], [[Blender Quality Analysis 2026-11-26]], [[miniansoti — источник (модели, VFX, ИИ)]], [[Gamedev Priorities]]
