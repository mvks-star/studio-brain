---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Tutorial.luau"
lines: 73
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Tutorial.luau` (2026-11-20, 73 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Path = require(Kit:WaitForChild("Path"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local ZONE_SLACK = 4

local Tutorial = {}

local steps = Config.Tutorial.Steps

local function nearPart(player: Player, step): boolean
	local part = Path.Find(workspace, step.Part)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not part or not part:IsA("BasePart") or not root then
		return false
	end
	return (root.Position - part.Position).Magnitude <= (step.Radius or 8) + ZONE_SLACK
end

function Tutorial:GetStep(player: Player): number
	return DataService:Get(player, "Tutorial", 1)
end

function Tutorial:IsDone(player: Player): boolean
	return self:GetStep(player) > #steps
end

function Tutorial:Complete(player: Player, index: unknown): boolean
	if typeof(index) ~= "number" or not DataService:IsLoaded(player) then
		return false
	end
	local current = self:GetStep(player)
	local step = steps[current]
	if not step or index ~= current then
		return false
	end
	if step.Type == "Zone" and not nearPart(player, step) then
		return false
	end
	DataService:Set(player, "Tutorial", current + 1)
	Analytics:Onboarding(player, current, step.Id)
	if current + 1 > #steps and Config.Tutorial.Reward then
		Economy:Grant(player, Config.Tutorial.Reward, "Onboarding", "Tutorial")
	end
	return true
end

function Tutorial:Reset(player: Player)
	DataService:Set(player, "Tutorial", 1)
end

function Tutorial:Init()
	for index, step in steps do
		if step.Type == "Zone" and not Path.Find(workspace, step.Part) then
			warn("[Tutorial] Step " .. index .. " part workspace." .. tostring(step.Part) .. " not found")
		end
	end
end

function Tutorial:Start()
	RemoteBank.TutorialStep.OnServerInvoke = function(player, index)
		return self:Complete(player, index)
	end
end

return Tutorial
```
