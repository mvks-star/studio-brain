---
type: registry
tags: [assets]
status: active
updated: 2026-11-19
---
# Assets Registry

Все загруженные в Roblox ассеты (иконки, декали, звуки, меши) — одна строка на ассет. Claude ничего не загружает сам (`rstudio-skills/claude-setup/NO-UPLOADS.md`): готовит файл, ты загружаешь и вписываешь id сюда.

## Правила
- Ассеты игры грузить **на группу этой игры** (Creator Hub → Development Items → выбрать группу), а не в личный инвентарь: личный не засоряется, а права/доступ у ассета те же, что у игры. ❓ Проверить, есть ли у тебя права загрузки в группу Catch the Artist.
- Пока идёт тест — везде плейсхолдер `rbxassetid://121789793513013` (из [[claude-setup]] → ASSETS.md); финальные иконки — только на этапе полиша.
- Общие для всех игр id остаются в `rstudio-skills/claude-setup/ASSETS.md`. Здесь — id конкретных игр.
- Неиспользуемое не удалять сразу: пометить `unused` в таблице.

## Catch the Artist
| Название | Тип | rbxassetid | Файл-исходник | Где используется | Дата |
|---|---|---|---|---|---|

## UI-тема Candybox (серый мастер, тест 2.12)
Загружено Claude 2.12 **с личного аккаунта** exotusizm (5150166103) — разовое разрешение владельца; загрузка от группы Exotusizm Studios через Studio не работает (403). Файлы: `03 References/files/ui/candybox-sheet-request/slices/upload-12/`.
| Название | Тип | rbxassetid | SliceCenter | Дата |
|---|---|---|---|---|
| CBX_header | Image | 126633690484652 | 14,14,413,69 | 2026-12-02 |
| CBX_body | Image | 110114772080771 | 17,17,366,210 | 2026-12-02 |
| CBX_card | Image | 75912399987637 | 15,15,320,133 | 2026-12-02 |
| CBX_button_small | Image | 86443579927025 | 14,14,208,77 | 2026-12-02 |
| CBX_button_square | Image | 122433069334776 | 15,15,71,71 | 2026-12-02 |
| CBX_glyph_x | Image | 77489899073375 | — | 2026-12-02 |

Связано: [[Catch the Artist]], [[roblox-image-gen]]
