---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Maps.luau"
lines: 67
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Maps.luau` (2026-12-06, 62ff3a5, 67 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")

local Maps = {}

local warned = {}

function Maps.List(folderName: string): { string }
	local folder = ServerStorage:FindFirstChild(folderName)
	local list = {}
	if folder then
		for _, child in folder:GetChildren() do
			if child:IsA("Model") then
				table.insert(list, child.Name)
			elseif not warned[child] then
				warned[child] = true
				warn("[Rounds] ServerStorage." .. folderName .. "." .. child.Name .. " is not a Model, skipped")
			end
		end
	end
	table.sort(list)
	return list
end

function Maps.Load(folderName: string, name: string): Instance?
	local folder = ServerStorage:FindFirstChild(folderName)
	local source = folder and folder:FindFirstChild(name)
	if not source then
		warn("[Rounds] Map " .. tostring(name) .. " not found in ServerStorage." .. folderName)
		return nil
	end
	local map = source:Clone()
	map.Name = "RoundMap"
	map:SetAttribute("MapName", name)
	map.Parent = workspace
	return map
end

local function isSpawn(part: Instance): boolean
	return part:IsA("BasePart") and (part.Name == "Spawn" or CollectionService:HasTag(part, "RoundSpawn"))
end

function Maps.Spawns(map: Instance?, team: string?): { BasePart }
	local all, forTeam = {}, {}
	for _, part in (map or workspace):GetDescendants() do
		if isSpawn(part) then
			table.insert(all, part)
			if team and part:GetAttribute("Team") == team then
				table.insert(forTeam, part)
			end
		end
	end
	return if #forTeam > 0 then forTeam else all
end

function Maps.Place(player: Player, spawns: { BasePart }, index: number): boolean
	local character = player.Character
	if not character or not character:FindFirstChild("HumanoidRootPart") or #spawns == 0 then
		return false
	end
	local spawn = spawns[(index - 1) % #spawns + 1]
	character:PivotTo(spawn.CFrame * CFrame.new(0, spawn.Size.Y / 2 + 3, 0))
	return true
end

return Maps
```
