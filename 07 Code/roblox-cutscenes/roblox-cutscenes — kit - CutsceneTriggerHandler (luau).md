---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/CutsceneTriggerHandler.luau"
lines: 71
---
> Код из `rstudio-skills/roblox-cutscenes/kit/CutsceneTriggerHandler.luau` (2026-12-06, 62ff3a5, 71 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	CutsceneTriggerHandler — запускает катсцену, когда ЛОКАЛЬНЫЙ игрок касается триггера.
	Клиентский модуль с :Init() (StarterPlayerScripts.Functionality). Удаляется вместе с системой.

	Триггер = BasePart с тегом "CutsceneTrigger" ИЛИ part с именем "CutsceneStart" в Workspace.
	Атрибуты триггера:
	  Cutscene = "TestRat"   имя сцены (по умолчанию TestRat)
	  Once = true            только один раз за заход (false — каждый раз)
	  Остальные атрибуты уходят в сцену как params (например SpawnStyle = "Drop", Scale = 0.6).
]]
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CutsceneTriggerHandler = {}

local TAG = "CutsceneTrigger"
local NAME = "CutsceneStart"

local isInitialized = false

function CutsceneTriggerHandler:Init()
	if isInitialized then
		return
	end
	isInitialized = true

	local Cutscene = require(ReplicatedStorage:WaitForChild("Modules"):WaitForChild("Cutscene"))
	local player = Players.LocalPlayer
	local hooked = setmetatable({}, { __mode = "k" })
	local played = {}

	local function Hook(part: Instance)
		if not part:IsA("BasePart") or hooked[part] then
			return
		end
		hooked[part] = true
		part.Touched:Connect(function(hit)
			local character = player.Character
			if not character or not hit:IsDescendantOf(character) or Cutscene.IsPlaying() then
				return
			end
			if part:GetAttribute("Once") ~= false and played[part] then
				return
			end
			local params = part:GetAttributes()
			params.Trigger = part
			if Cutscene.Play(part:GetAttribute("Cutscene") or "TestRat", params) then
				played[part] = true
			end
		end)
	end

	for _, part in CollectionService:GetTagged(TAG) do
		Hook(part)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(Hook)
	for _, part in workspace:GetDescendants() do
		if part.Name == NAME then
			Hook(part)
		end
	end
	workspace.DescendantAdded:Connect(function(part)
		if part.Name == NAME then
			Hook(part)
		end
	end)
end

return CutsceneTriggerHandler
```
