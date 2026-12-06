---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/Cutscene/init.luau"
lines: 87
---
> Код из `rstudio-skills/roblox-cutscenes/kit/Cutscene/init.luau` (2026-12-06, 62ff3a5, 87 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Cutscene — модульная система катсцен. Клиент. Ставится в ReplicatedStorage.Modules.Cutscene.

	  Cutscene.Play(name, params?) -> boolean   запустить сцену из папки Scenes (false, если уже идёт)
	  Cutscene.Stop()                            прервать текущую (всё уберётся и вернётся игроку)
	  Cutscene.IsPlaying() -> boolean
	  Cutscene.Started / Cutscene.Ended          события (name) — музыка, HUD, аналитика
	  Атрибут игрока InCutscene = true, пока идёт сцена.

	Сцена = ModuleScript в Cutscene.Scenes:
	  return {
	      Options = { HideUI = true, LockControls = true },   -- по умолчанию оба true
	      Run = function(d, params) ... end,                  -- d = Director (см. Director)
	  }

	Удаление системы: удалить Modules.Cutscene (+ Modules.CameraShake, если не нужен) и
	StarterPlayerScripts.Functionality.CutsceneTriggerHandler, и триггеры в Workspace.
]]
local Director = require(script.Director)

local Cutscene = {}

local startedEvent = Instance.new("BindableEvent")
local endedEvent = Instance.new("BindableEvent")
Cutscene.Started = startedEvent.Event
Cutscene.Ended = endedEvent.Event

local current = nil

function Cutscene.IsPlaying(): boolean
	return current ~= nil
end

local function Finish(director)
	if current ~= director then
		return
	end
	current = nil
	director:Finish()
	endedEvent:Fire(director.Name)
end

function Cutscene.Play(name: string, params: { [string]: any }?): boolean
	if current then
		return false
	end
	local module = script.Scenes:FindFirstChild(name)
	if not module then
		warn("[Cutscene] нет сцены " .. tostring(name))
		return false
	end
	local scene = require(module)
	local director = Director.new(name, scene.Options)
	if not (director.Root and director.Humanoid and director.Humanoid.Health > 0) then
		return false
	end
	current = director
	director:Begin()
	startedEvent:Fire(name)

	director.Thread = task.spawn(function()
		local ok, err = pcall(scene.Run, director, params or {})
		if not ok then
			warn("[Cutscene] " .. name .. ": " .. tostring(err))
		end
		Finish(director)
	end)
	-- смерть / респаун во время сцены — прервать
	director.Humanoid.Died:Once(function()
		Cutscene.Stop()
	end)
	return true
end

function Cutscene.Stop()
	local director = current
	if not director then
		return
	end
	if director.Thread and coroutine.status(director.Thread) ~= "dead" then
		pcall(task.cancel, director.Thread)
	end
	Finish(director)
end

return Cutscene
```
