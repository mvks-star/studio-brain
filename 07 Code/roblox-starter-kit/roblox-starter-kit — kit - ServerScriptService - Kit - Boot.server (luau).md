---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Boot.server.luau"
lines: 63
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Boot.server.luau` (2026-11-20, 63 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ServerScriptService = game:GetService("ServerScriptService")

local ORDER = { "Analytics", "DataService", "Economy", "Marketplace", "Shop", "Daily", "Playtime", "Codes", "Settings", "Tutorial", "Spin" }

local function collect(folder: Instance?, order: { string }?)
	local list = {}
	if not folder then
		return list
	end
	local seen = {}
	for _, name in order or {} do
		local child = folder:FindFirstChild(name)
		if child and child:IsA("ModuleScript") then
			table.insert(list, child)
			seen[child] = true
		end
	end
	local rest = {}
	for _, child in folder:GetChildren() do
		if child:IsA("ModuleScript") and not seen[child] then
			table.insert(rest, child)
		end
	end
	table.sort(rest, function(a, b)
		return a.Name < b.Name
	end)
	table.move(rest, 1, #rest, #list + 1, list)
	return list
end

local modules = collect(script.Parent:WaitForChild("Services"), ORDER)
local gameModules = collect(ServerScriptService:FindFirstChild("Game"))
table.move(gameModules, 1, #gameModules, #modules + 1, modules)

local loaded = {}
for _, module in modules do
	local ok, result = pcall(require, module)
	if not ok then
		warn("[Kit] Failed to require " .. module.Name .. ": " .. tostring(result))
	elseif type(result) == "table" then
		table.insert(loaded, { Name = module.Name, Module = result })
	end
end

for _, entry in loaded do
	if type(entry.Module.Init) == "function" then
		local ok, err = pcall(entry.Module.Init, entry.Module)
		if not ok then
			warn("[Kit] Init failed in " .. entry.Name .. ": " .. tostring(err))
		end
	end
end

for _, entry in loaded do
	if type(entry.Module.Start) == "function" then
		task.spawn(function()
			local ok, err = pcall(entry.Module.Start, entry.Module)
			if not ok then
				warn("[Kit] Start failed in " .. entry.Name .. ": " .. tostring(err))
			end
		end)
	end
end
```
