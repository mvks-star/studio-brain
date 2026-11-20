---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/PlayerData.luau"
lines: 93
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/PlayerData.luau` (2026-11-20, 93 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PlayerData = {}

local replica = nil
local waiting = {}

local function toPath(path): { string }
	if type(path) == "table" then
		return path
	end
	return { path }
end

local function read(data, path: { string })
	local node = data
	for _, key in path do
		if type(node) ~= "table" then
			return nil
		end
		node = node[key]
	end
	return node
end

local function related(a: { string }, b: { string }): boolean
	for i = 1, math.min(#a, #b) do
		if a[i] ~= b[i] then
			return false
		end
	end
	return true
end

function PlayerData:IsReady(): boolean
	return replica ~= nil
end

function PlayerData:Wait()
	if replica then
		return replica
	end
	table.insert(waiting, coroutine.running())
	return coroutine.yield()
end

function PlayerData:Get(path, fallback)
	if not replica then
		return fallback
	end
	local value = read(replica.Data, toPath(path))
	if value == nil then
		return fallback
	end
	return value
end

function PlayerData:Watch(path, callback: (value: any) -> ())
	local list = toPath(path)
	task.spawn(function()
		local current = self:Wait()
		callback(read(current.Data, list))
		current:OnChange(function(_, changed)
			if related(list, changed) then
				callback(read(current.Data, list))
			end
		end)
	end)
end

function PlayerData:Init()
	local module = ReplicatedStorage:WaitForChild("ReplicaClient", 10)
	if not module then
		warn("[PlayerData] ReplicaClient is missing in ReplicatedStorage")
		return
	end
	local ReplicaClient = require(module)
	local userId = Players.LocalPlayer.UserId
	ReplicaClient.OnNew("PlayerData", function(newReplica)
		if newReplica.Tags.UserId ~= userId then
			return
		end
		replica = newReplica
		for _, thread in waiting do
			task.spawn(thread, replica)
		end
		table.clear(waiting)
	end)
	ReplicaClient.RequestData()
end

return PlayerData
```
