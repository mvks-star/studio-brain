---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/DataService.luau"
lines: 403
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/DataService.luau` (2026-11-20, 403 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Config"))

local function library(parent: Instance, name: string)
	local module = parent:WaitForChild(name, 10)
	if not module then
		error("[DataService] " .. name .. " is missing in " .. parent.Name)
	end
	return require(module)
end

local ProfileStore = library(ServerStorage, "ProfileStore")
local ReplicaServer = library(ServerScriptService, "ReplicaServer")

local PLAYTIME_COMMIT = 30
local CLOSE_TIMEOUT = 25
local LOAD_TIMEOUT = 30

local DataService = {}

local store
local token
local profiles: { [Player]: any } = {}
local replicas: { [Player]: any } = {}
local sessionStart: { [Player]: number } = {}
local releasing: { [Player]: boolean } = {}
local loadedCallbacks = {}
local releaseCallbacks = {}
local leaderstatNames = {}

local function buildTemplate()
	local currencies = {}
	for id, info in Config.Currencies do
		currencies[id] = info.Start or 0
	end
	local settings = {}
	for _, setting in Config.Settings do
		settings[setting.Id] = setting.Default
	end
	local template = {
		Currencies = currencies,
		Settings = settings,
		Tutorial = 1,
		Spin = { NextFree = 0 },
		Owned = {},
		Passes = {},
		Daily = { Day = 1, LastClaimDay = 0 },
		Codes = {},
		Stats = { Playtime = 0 },
		PurchaseIds = {},
	}
	for key, value in Config.Data do
		if template[key] ~= nil then
			warn("[DataService] Config.Data." .. key .. " clashes with a kit field, skipped")
		else
			template[key] = value
		end
	end
	return template
end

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

local function migrate(data)
	for oldId, target in Config.Migrations do
		if data.Owned[oldId] then
			data.Owned[oldId] = nil
			if type(target) == "string" then
				data.Owned[target] = true
			elseif type(target) == "table" then
				for currency, amount in target do
					if data.Currencies[currency] ~= nil then
						data.Currencies[currency] += amount
					end
				end
			end
		end
	end
end

local function leaderstatFor(path: { string }): string?
	local name = path[#path]
	if not leaderstatNames[name] then
		return nil
	end
	if #path == 1 or (#path == 2 and path[1] == "Currencies") then
		return name
	end
	return nil
end

local function updateLeaderstat(player: Player, path: { string }, value)
	local name = leaderstatFor(path)
	if not name then
		return
	end
	local folder = player:FindFirstChild("leaderstats")
	local stat = folder and folder:FindFirstChild(name)
	if stat then
		stat.Value = tonumber(value) or 0
	end
end

local function buildLeaderstats(player: Player, data)
	if #Config.Leaderstats == 0 then
		return
	end
	local folder = player:FindFirstChild("leaderstats") or Instance.new("Folder")
	folder.Name = "leaderstats"
	for _, name in Config.Leaderstats do
		local stat = folder:FindFirstChild(name) or Instance.new("NumberValue")
		stat.Name = name
		local value = if data.Currencies[name] ~= nil then data.Currencies[name] else data[name]
		stat.Value = tonumber(value) or 0
		stat.Parent = folder
	end
	folder.Parent = player
end

function DataService:GetProfile(player: Player)
	return profiles[player]
end

function DataService:IsLoaded(player: Player): boolean
	return profiles[player] ~= nil
end

function DataService:WaitForProfile(player: Player, timeout: number?)
	local started = os.clock()
	while player.Parent == Players do
		local profile = profiles[player]
		if profile then
			return profile
		end
		if os.clock() - started >= (timeout or LOAD_TIMEOUT) then
			break
		end
		task.wait(0.1)
	end
	return nil
end

function DataService:GetData(player: Player)
	local profile = profiles[player]
	return profile and profile.Data or nil
end

function DataService:Get(player: Player, path, fallback)
	local data = self:GetData(player)
	if not data then
		return fallback
	end
	local value = read(data, toPath(path))
	if value == nil then
		return fallback
	end
	return value
end

function DataService:Set(player: Player, path, value): boolean
	local replica = replicas[player]
	local profile = profiles[player]
	if not replica or not profile or not profile:IsActive() then
		return false
	end
	local list = toPath(path)
	replica:Set(list, value)
	updateLeaderstat(player, list, value)
	return true
end

function DataService:Increment(player: Player, path, amount: number)
	local current = tonumber(self:Get(player, path, 0)) or 0
	local value = current + amount
	if not self:Set(player, path, value) then
		return nil
	end
	return value
end

function DataService:Insert(player: Player, path, value): boolean
	local replica = replicas[player]
	if not replica then
		return false
	end
	replica:TableInsert(toPath(path), value)
	return true
end

function DataService:Remove(player: Player, path, index: number): boolean
	local replica = replicas[player]
	if not replica then
		return false
	end
	replica:TableRemove(toPath(path), index)
	return true
end

function DataService:Save(player: Player)
	local profile = profiles[player]
	if profile and profile:IsActive() then
		local ok, err = pcall(profile.Save, profile)
		if not ok then
			warn("[DataService] Save failed for " .. player.Name .. ": " .. tostring(err))
		end
	end
end

function DataService:GetPlaytime(player: Player): number
	local total = tonumber(self:Get(player, { "Stats", "Playtime" }, 0)) or 0
	return total + (os.time() - (sessionStart[player] or os.time()))
end

function DataService:OnProfileLoaded(callback)
	table.insert(loadedCallbacks, callback)
	for player, profile in profiles do
		task.spawn(callback, player, profile)
	end
end

function DataService:OnBeforeRelease(callback)
	table.insert(releaseCallbacks, callback)
end

local function commitPlaytime(player: Player)
	local start = sessionStart[player]
	if not start then
		return
	end
	local now = os.time()
	local elapsed = now - start
	if elapsed > 0 and DataService:Increment(player, { "Stats", "Playtime" }, elapsed) then
		sessionStart[player] = now
	end
end

local function subscribe(player: Player, replica)
	if ReplicaServer.ReadyPlayers[player] then
		replica:Subscribe(player)
		return
	end
	local connection
	connection = ReplicaServer.NewReadyPlayer:Connect(function(ready)
		if ready ~= player then
			return
		end
		connection:Disconnect()
		if replicas[player] == replica then
			replica:Subscribe(player)
		end
	end)
end

local function load(player: Player)
	if profiles[player] then
		return
	end
	local profile = store:StartSessionAsync(tostring(player.UserId), {
		Cancel = function()
			return player.Parent ~= Players
		end,
	})
	if not profile then
		if player.Parent == Players then
			player:Kick("Could not load your data. Please rejoin.")
		end
		return
	end

	profile:AddUserId(player.UserId)
	profile:Reconcile()
	migrate(profile.Data)

	profile.OnSessionEnd:Connect(function()
		if profiles[player] ~= profile then
			return
		end
		local replica = replicas[player]
		if replica then
			pcall(replica.Destroy, replica)
		end
		replicas[player] = nil
		profiles[player] = nil
		sessionStart[player] = nil
		if player.Parent == Players then
			player:Kick("Your data was opened on another server. Please rejoin.")
		end
	end)

	if player.Parent ~= Players then
		profile:EndSession()
		return
	end

	local replica = ReplicaServer.New({
		Token = token,
		Tags = { UserId = player.UserId },
		Data = profile.Data,
	})

	profiles[player] = profile
	replicas[player] = replica
	subscribe(player, replica)
	sessionStart[player] = os.time()
	buildLeaderstats(player, profile.Data)

	for _, callback in loadedCallbacks do
		local ok, err = pcall(callback, player, profile)
		if not ok then
			warn("[DataService] OnProfileLoaded callback failed: " .. tostring(err))
		end
	end
	player:SetAttribute("DataLoaded", true)
end

local function release(player: Player)
	local profile = profiles[player]
	if not profile or releasing[player] then
		return
	end
	releasing[player] = true
	commitPlaytime(player)

	for _, callback in releaseCallbacks do
		local ok, err = pcall(callback, player, profile)
		if not ok then
			warn("[DataService] OnBeforeRelease callback failed: " .. tostring(err))
		end
	end

	local replica = replicas[player]
	if replica then
		pcall(replica.Destroy, replica)
	end
	replicas[player] = nil
	sessionStart[player] = nil
	profiles[player] = nil
	releasing[player] = nil

	if profile:IsActive() then
		profile:EndSession()
	end
end

function DataService:Init()
	for _, name in Config.Leaderstats do
		leaderstatNames[name] = true
	end
	store = ProfileStore.New(Config.DataStore, buildTemplate())
	token = ReplicaServer.Token("PlayerData")
	ProfileStore.OnError:Connect(function(message, storeName, key)
		warn("[ProfileStore] " .. tostring(storeName) .. " " .. tostring(key) .. ": " .. tostring(message))
	end)
end

function DataService:Start()
	Players.PlayerAdded:Connect(load)
	Players.PlayerRemoving:Connect(release)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player)
	end

	task.spawn(function()
		while true do
			task.wait(PLAYTIME_COMMIT)
			for player in profiles do
				commitPlaytime(player)
			end
		end
	end)

	game:BindToClose(function()
		for _, player in Players:GetPlayers() do
			task.spawn(release, player)
		end
		local started = os.clock()
		while next(profiles) ~= nil and os.clock() - started < CLOSE_TIMEOUT do
			task.wait(0.1)
		end
	end)
end

return DataService
```
