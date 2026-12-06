---
type: source
tags: [snapshot, claude-setup]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/tools.md"
---
> Снимок `rstudio-skills/claude-setup/tools.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

# Roblox Studio MCP + Open Cloud: tools reference

Checked 2026-11-16 against the connected Studio MCP. Every call needs `studio_id`. Get it from
`list_roblox_studios`; with several Studios open, pick by `name` / `placeId`.

## Studio MCP tools

### Read / inspect (safe)
| Tool | What it does | Key params | Limits / known issues |
|---|---|---|---|
| `list_roblox_studios` | Lists open Studios: id, name, mode, placeId, universeId | none | Call first every session; ids change on restart |
| `get_studio_state` | Play state, available DataModels (Edit/Client/Server) | studio_id | `Edit` DataModel is gone during play: stop play first |
| `search_game_tree` | Flat tree of instances | `datamodel_type` (required), path, instance_type (IsA), keywords, max_depth (default 3, max 10), head_limit (200) | Path is case-sensitive |
| `inspect_instance` | All properties, attributes, children summary | path (dot, case-insensitive) | Max 20 matches; no datamodel choice (Edit) |
| `script_search` | Fuzzy search by script name | keywords (comma list) | 10 results max, no wildcards |
| `script_grep` | Search inside all scripts | query (string or Luau pattern) | 50 matches max |
| `script_read` | Read a script with line numbers | target_file, optional line range | Script must exist |
| `get_console_output` | Studio Output log | studio_id | Whole log, no filter |
| `screen_capture` | Screenshot of the edit viewport | capture_id, optional camera_position + look_at_position | Edit-time only. UI shows only if the ScreenGui is in StarterGui and visible in the viewport |
| `http_get` | GET Roblox docs | url (create.roblox.com/docs… ending in `.md` or `llms.txt`), query, context_lines, return_full | Other hosts are rejected |
| `search_asset` | Search Creator Store / inventories | query, assetType, scope (auto/creator_store/user/group/universe), price filters, maxResults ≤ 20 | Ask before inserting an asset owned by someone else |
| `list_skills` / `skill` | Roblox built-in skills (rbx-docs-search, rbx-open-cloud-usage, rbx-permissions, rbx-device-simulator-lua, rbx-debug, rbx-unit-test, …) | skill_name | Read-only guidance |

### Edit the place
| Tool | What it does | Key params | Limits / known issues |
|---|---|---|---|
| `execute_luau` | Runs Luau | code, `datamodel_type` Edit/Client/Server | Main thread: Studio freezes until it yields. Batch big work, `task.wait()` per chunk, build outside the DataModel and parent small subtrees |
| `multi_edit` | Several exact-string edits to one script, or creates it | file_path, edits[], className (new scripts only) | Edit DataModel only; atomic, old_string must match exactly |
| `insert_asset` | Inserts an existing asset id | assetId, assetName, assetType, parentPath | Existing ids only (allowed by NO-UPLOADS) |
| `save_place` | Ctrl+S (never publishes) | notes (optional) | Every cloud save is a version: save only when asked or at the end. `NeedsUserAction` = user must save via dialog |
| `start_stop_play` | Start / stop playtest | is_start | |
| `character_navigation` | Walk the character to a point / instance | Client only | Needs play mode |
| `user_mouse_input` / `user_keyboard_input` | Simulated input in play | actions[], Client only | Use to test hover/press animations |
| `wait_job_finished` | Wait for an async job | jobId, timeout (600 s) | |
| `subagent` | Studio-side subagent (explore, screen_capture, unit_test) | subagent_type, task | No nesting |
| `submit_feedback` | Feedback to Roblox about the tools | feedback | Not about the user's game |
| `store_image` | Local png/jpg → IMAGEID URI for other tools | filePath (≤ 5 MB) | Does not upload to Roblox |
| `create_skill` / `edit_skill` | Studio Assistant custom skills | | Our skills live in this repo, not there |

### Blocked (claude-setup/NO-UPLOADS.md)
`upload_image`, `generate_mesh`, `generate_texture`, `generate_material`, `generate_avatar`,
`generate_scene` (with meshgen), `generate_procedural_model`, `generate_animation`, `auto_setup_avatar`,
`segment_mesh`, and `open_cloud_invoke` with POST/PUT/PATCH/DELETE or `files`. They create assets on
the owner's account or change live data. Do not call them, not even to test.

## Open Cloud via `open_cloud_invoke`

No API key is needed: the tool signs requests with the scopes the owner granted in
**Studio → Assistant → MCP Permissions**. Never put keys in files or chat. Endpoint is a path
under `https://apis.roblox.com`. Pass `scopes` so a missing grant gives a clear error.
Only GET was tested. Ids below are placeholders. POST /assets/v1/assets with creator groupId → 403 "User not authenticated" even with asset:write granted (2026-12-02): the Assistant token cannot upload for a group → hand files to the owner.

| Endpoint (GET) | Scope | Works | Error |
|---|---|---|---|
| `/cloud/v2/universes/{u}` | `universe:read` | ✅ | |
| `/cloud/v2/universes/{u}/places/{p}` | `universe.place:read` | ✅ | |
| `/game-passes/v1/universes/{u}/game-passes/creator` | `game-pass:read` | ✅ | (`/cloud/v2/.../game-passes` → 404, wrong path) |
| `/developer-products/v2/universes/{u}/developer-products/creator` | `developer-product:read` | ✅ | (`/cloud/v2/.../developer-products` → 404, wrong path) |
| `/assets/v1/assets/{id}` | `asset:read` | ✅ | |
| `/cloud/v2/users/{id}` | `user.advanced:read` | ✅ | |
| `/cloud/v2/universes/{u}/memory-store/sorted-maps/{map}/items` | `memory-store.sorted-map:read` | ✅ | |
| `/cloud/v2/universes/{u}/memory-store/queues/{q}/items:read` | `memory-store.queue:dequeue` | ⚠️ 404 on empty queue | Not a pure read: hides items it returns. Don't use on live queues |
| `/cloud/v2/universes/{u}/data-stores` | `universe-datastores.control:list` | ❌ | Scope not granted |
| `/cloud/v2/universes/{u}/data-stores/{ds}/entries` | `universe-datastores.objects:list` (+ `:read` for values) | ❌ | 403, scope not granted |
| `/cloud/v2/universes/{u}/ordered-data-stores/{ds}/scopes/{s}/entries` | `universe.ordered-data-store.scope.entry:read` | ❌ | 403, scope not granted |
| Analytics | none | ❌ | Open Cloud has no analytics read API. Use Creator Hub dashboards or `AnalyticsService` + the browser (see roblox-game-growth) |

To enable DataStores: the owner adds the `universe-datastores.*` read scopes and
`universe.ordered-data-store.scope.entry:read` in MCP Permissions. Public, unauthenticated web APIs
(games, votes, search) are in `roblox-game-growth/reference/analytics-playbook.md`.
