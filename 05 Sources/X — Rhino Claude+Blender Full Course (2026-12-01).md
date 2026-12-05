---
type: source
tags: [source, x, blender, 3d, claude, characters, rigging, workflow]
status: processed
updated: 2026-12-05
source: "https://x.com/0xRhinoX/status/2127816264097636454 ; article https://x.com/i/article/2126295712283435008"
---
# X: Rhino, «stop blaming the model» + курс «How to Make Anything in 3D With Claude and Blender»

Прислал владелец 5.12. Связано: [[Low-poly Model Pipeline]], [[Task Router]], [[Replicate Mode]].

**Что смотрели:**
- текст поста и полный текст статьи-курса, через api.fxtwitter.com, сохранено в `00 Inbox/files/2026-12-05/rhino_article.md`;
- видео 21 с: кадры раз в 2 с и полосы с операциями (`rhino_santa_frames/`);
- статью @0xKense1 «Create 3D Game Models for Free, 15 Steps», на которую курс ссылается (`kense_article.md`);
- её список «14 GitHub projects» (`kense_14_tools.txt`);
- README AnyMachine и EL4CTEO/blender-skills (`repos/`);
- пакет `@el4cteo/blender-skills` 1.4.2 из npm: 28 скиллов, MIT, скрипты прочитаны.

Остальные вложенные посты прочитаны только как текст.

## Пост (факты)
- Сравнивают два результата Opus 5.6, референс и Blender у них одни и те же:
  - внизу первый промпт: «надувной Санта для газона»;
  - вверху результат через 3 промпта: румяные щёки, золотая пряжка, сапоги, и он бегает.
- Тезис поста: проблема не в модели, а в постановке задачи.
- **Видео (кадры) показывает метод.** Это лепка глиной по этапам с полосой этапов внизу: `BLOCK-IN → FORMS → DETAIL → PAINT → RENDER`. Каждая операция — отдельный именованный шаг с номером:
  - `arm.block`, `legs.block`, `hat.block`;
  - `beard.mass`, `hat.fold`, `mitten.shape`, `pompom.roll`;
  - `pupils.dot`, `cheeks.dab`, `nose.push`;
  - `belt.wrap`, `buckle.set`, `coat.front`;
  - `paint.mittenL`, `paint.belt`;
  - `run.cycle`, `turntable.orbit`.

  Сначала идёт одна глина без цвета, покраска только на этапе PAINT.

## Что говорит сам автор: ответы под постом и его серия постов (факты, `rhino_conversation.json`, `rhino_recent_posts.txt`)
- **«Статья ниже» — это курс.** Все посты серии (David, Санта, Гринч, снеговик, эльф, конфета) цитируют одну и ту же статью «How to Make Anything in 3D…». Отдельной статьи с промптами Санты нет.
- Ответы автора под постом:
  - «prompt one was basically "make santa" and it did exactly that»;
  - про второй промпт: «mostly details. the shape barely moved, the running was the big jump», то есть промпт 2 добавил детали, промпт 3 — движение;
  - «the model does have to follow the steps».
- **Главная мысль серии: описывать, как предмет делают в жизни, шаг за шагом, в его материале.** Хороший результат каждый раз:
  - конфета: «boiled the syrup, poured it on a slab, pulled it on a hook 3 times, laid the red stripes, twisted it 7.5 turns», пайплайн «boil, pull, stripe, twist, render»;
  - стеклянный снеговик: «melted the glass with a torch, blew it, pulled the arms with tweezers, silvered it, painted the scarf», пайплайн «melt, blow, silver, paint, render»;
  - шоколадный Санта: «poured the chocolate, cracked the mould, wrapped it in foil, then printed the beard», пайплайн «pour, set, wrap, print, render»;
  - щелкунчик: «cut the log, carved the jaw hinge, sanded it, then painted»; «a nutcracker is literally a jaw. only one of them carved it»;
  - пряник: «pressed a cookie cutter through the dough and trimmed 16 scraps. opus skipped the cookie part».
- **Плохой результат каждый раз описан как сборка из примитивов:** «square santa robot», «a gingerbread man made of balls», «plastic toy with spike ears and ball hands», «three stacked snowballs», «pile of marble blobs with two pebble eyes».
- **Хороший результат перечислен по узнаваемым чертам:**
  - Санта: «rosy cheeks, gold buckle, boots, and he runs»;
  - эльф: «curly hair, freckles, a fuzzy felt hat, striped socks»;
  - Давид: «kept the curls, the frown, the straight nose and the tense neck».
- На видео шкала этапов: `BLOCK-IN → FORMS → DETAIL → PAINT → RENDER`, операции с именами по частям.
- Про стилизованные игровые модели (ответ автора): «Claude in Blender can lower the polys, simplify textures and match the toon shading to the og style. just keep the og rig and UVs or the models break in animations».
- Один и тот же промпт на одной и той же модели в разные дни дал разное качество: эльф 4.11 $8 против 3.12 $19. Автор перезапускает одни промпты на каждой модели.

## Курс (факты, главное)
1. **Цикл:** ты описываешь → Claude пишет Python → Blender строит и рендерит → Claude сравнивает с референсом, **максимум 3 круга** → ты «ок» → следующая часть.
2. **Откуда берётся форма:**
   - можно измерить линейкой → код;
   - пришлось бы лепить (лица, животные, складки) → 3D-генератор (Tripo, Hunyuan3D), потом Claude чистит, ригает и анимирует;
   - вкус → решает человек.

   Цитата: «персонаж из кода выходит игрушечным роботом».
3. **Референс, который можно измерить:**
   - ортогональные виды, белый фон, без теней, один масштаб;
   - до любой геометрии `parts.json`: размер каждой части в см, позиция от центра основания, цвет и материал, к чему крепится; владелец проверяет список.
4. **Одна часть за промпт, свежая сессия.** Рендер 768 px. Сборку проверять цифрами: зазор до соседа 0, пересечения, треугольники, габарит против parts.json.
5. CLAUDE.md для Blender:
   - путь к Blender, запуск `blender -b … --python`;
   - каждый шаг — отдельный .py;
   - метры, Z вверх, origin в центре основания;
   - после каждого изменения рендер 768 px и список ошибок;
   - 3 круга, потом стоп.
6. **Персонажи:** развёртка в A-pose с пустыми руками → генератор → импорт и чистка → суставы по 5-см сетке → арматура и веса → тест поз (найти растяжения) → клипы → экспорт.
7. Свет: key 45°, fill на половине мощности, rim сзади, 85 мм. Превью в EEVEE, финал в Cycles.
8. Экспорт: веб — GLB; Unity/UE — FBX без leaf bones, scale 1; Roblox — FBX до 20k треугольников на меш, после импорта проверять масштаб.
9. «Когда ломается»: таблица симптом → причина (см. файл статьи). Например:
   - одежда тянется за руками → веса по частям тела;
   - чёрные грани → пересчитать нормали.

## @0xKense1, 15 шагов (факты, для персонажей)
- **Шаг 09.** Пометить каждую грань частью тела (голова, торс, руки, кисти, ноги, одежда) по цвету текстуры **и** по позиции; где части только касаются — разрезать ребро.
- **Шаг 10.** Суставы снимаются с орто-рендера с 5-см сеткой в `joints.json`, точки рисуются на рендерах. Плечо на 3 см выше нужного тянет весь рукав.
- **Шаг 11, веса правилами:**
  - торс и воротник: 0 на костях рук;
  - голова двигает только голову и волосы;
  - кисть 100 % на своей кости;
  - пояс 100 % на Hips;
  - не больше 4 костей на вершину.

  Сглаживать веса **только внутри одной части**. Сглаживание через границу частей даёт шипы.
- **Шаг 12, тест поз:** руки вверх на 90°, вперёд на 60°, шаг каждой ногой, голова на 60°. Для каждой позы печатать самое растянутое ребро против позы покоя и 10 худших вершин с их костью. 3 круга.
- **Шаг 13.** Все клипы от одной позы покоя, с лимитами суставов.
- **Шаг 14.** Каждый клип проверять цифрами: скольжение стопы, вершины ниже пола, совпадение первого и последнего кадра.

## 14 инструментов (список Kense)
Blender MCP, blender-skills (28 скиллов), build123d, Building Tools, Tripo (аддон + SDK), AutoRemesher, RetopoFlow, PyMeshLab, xatlas, Material Maker, ArmorPaint, meshoptimizer, glTF-Transform.

## Проверено в нашем облаке (5.12)
- Tripo, Meshy и Hugging Face (Hunyuan) закрыты сетью облачного контейнера (000). Генератор здесь недоступен без ключа и разрешения хоста.
- `pip install bpy` (Blender 5.3): Workbench и EEVEE рендерят **без GPU** через llvmpipe:
  1. поставить `apt-get install libegl1 libgl1 libgl1-mesa-dri libglx-mesa0`;
  2. запускать с `EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=1`.

  Workbench 0.2 с; EEVEE около 30 с на первый кадр (компиляция шейдеров).
- `@el4cteo/blender-skills` ставится из npm. Полезные скрипты: `stress_poses.py`, `bind_mesh.py`, `rig_check.py`, `garment.py`, `groom.py` (hair cards), `toon_setup.py`, `qa_check.py`, `sculpt_ops.py`, `auto_retopo`.

## Выводы (наши)
- **Промпт для Эмбер по методу автора — три слоя:**
  1. «как это делают в жизни», в материале стиля: PSX-аниме персонаж = низкополигональная модель коробкой по рёбрам, волосы — вырезанные и согнутые полосы, текстура 256 px нарисована пикселями, тун-свет;
  2. список узнаваемых черт, которые обязаны быть видны: сонные веки с толстой чёрной подводкой, острые нижние ресницы, рыжая колючая грива с тёмным низом, чокер с кольцом, полосатый лонгслив, ремень с пряжкой E и люверсами, цепь, широкие рваные штаны с заплатками, бахрома снизу, массивные ботинки;
  3. движение: «и она двигается» — это и есть большой скачок из ответа автора.
- Видео с Сантой опровергает тезис «персонаж из кода = робот», если работать **лепкой по этапам**: глина, именованные операции, покраска в конце. Это ближе к нашему [[image-to-sculpt]] и к SDF-сборке Эмбер v7, чем к примитивам.
- В нашу работу с Эмбер переносим:
  - числа до геометрии (`parts.json`, `joints.json`);
  - одну часть за шаг и 3 круга, потом стоп;
  - этапы BLOCK-IN → FORMS → DETAIL → PAINT, без цвета до формы;
  - веса правилами по частям и стресс-позы с цифрами растяжения;
  - экспорт с проверкой повторным импортом.
- Генератор (Tripo, около $0.6 за модель) для Эмбер — только с ключом владельца. Без него идём лепкой.
