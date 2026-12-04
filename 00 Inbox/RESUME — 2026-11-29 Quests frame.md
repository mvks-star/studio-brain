---
type: resume
tags: [resume, quests, ui, starter-kit]
status: active
updated: 2026-11-29
---
# RESUME 29.11 — окно квестов (сессия ПК MaxSp)

- **Квесты** сделаны модулем кита (rstudio-skills `80f026e`) и проверены в Play в Ragdoll Sledding:
  - `Services/Quests`, `Kit/QuestsConfig`, клиент `Modules/Quests`;
  - окно `StarterGui.Quests`, сборщик `03 References/files/ragdoll-sledding/quests/build_quests_frame.luau`.
- **Окно владелец забраковал:** скругления в квадратной теме (полоса бонуса, иконка). Урок записан в скилл `roblox-ui-designer` (`3036c88`): в квадратной теме ни одного скругления.
- **Следующий шаг:** взять окно квестов из Catch the Artist — `StarterGui.GUI.QuestsFrame` (145 потомков: `DailyQuests` / `WeeklyQuests` с `Template`; кнопка `GUI.HUD.SideButtons.QuestsButton`). Владелец **разрешил брать его за основу и запомнить надолго**.
  - Открыть оба плейса.
  - Сериализовать окно (свойства + id картинок) → пересобрать в `StarterGui.Quests` в Ragdoll Sledding → переподключить контроллер.
  - Описание окна — в скилл (`reference/approved-frames/`) и в vault.
- **Ragdoll Sledding (состояние на 29.11):**
  - Boot кита включён;
  - `SledConfig.AutoRide = false`;
  - клиентский туториал перенесён в `ServerStorage.DisabledModules`;
  - Inventory v2 готов (`1c74801`).
- Связано: [[Systems Roadmap]]
