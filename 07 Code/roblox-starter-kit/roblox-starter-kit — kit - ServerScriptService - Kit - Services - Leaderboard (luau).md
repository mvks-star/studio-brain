---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Leaderboard.luau"
lines: 352
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Leaderboard.luau` (2026-12-06, 62ff3a5, 352 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local DataService = require(script.Parent.DataService)

local Leaderboard = {}

local SETTINGS = Config.Leaderboards or {}
local BOARDS = SETTINGS.Boards or {}
local ENTRIES = SETTINGS.Entries or 10
local RETRY_COUNT = 4
local RETRY_DELAY = 2
local FALLBACK_USER_ID = 1

local stores = {}
local boardsByStat = {}
local rigsByStat = {}
local lastWritten = {}
local nameCache = {}
local iconCache = {}
local rigStates = setmetatable({}, { __mode = "k" })
local warned = {}
local running = false

local function warnOnce(key, message)
	if warned[key] then return end
	warned[key] = true
	warn("[Leaderboard] " .. message)
end

local function clock(seconds)
	return string.format("%02d:%02d:%02d", seconds // 3600, seconds % 3600 // 60, seconds % 60)
end

local function short(seconds)
	local d, h, m, s = seconds // 86400, seconds % 86400 // 3600, seconds % 3600 // 60, seconds % 60
	if d > 0 then return string.format("%dd %dh %dm", d, h, m) end
	if h > 0 then return string.format("%dh %dm", h, m) end
	if m > 0 then return string.format("%dm %ds", m, s) end
	return string.format("%ds", s)
end

local FORMATTERS = {
	Number = function(v) return Format.Number(v) end,
	Commas = function(v) return Format.Commas(v) end,
	Clock = clock,
	Short = short,
}

local function formatValue(stat, value)
	local board = BOARDS[stat]
	local fn = FORMATTERS[board.Format or "Number"] or FORMATTERS.Number
	return (board.Prefix or "") .. fn(math.max(0, math.floor(tonumber(value) or 0))) .. (board.Suffix or "")
end

local function liveValue(player, stat)
	local board = BOARDS[stat]
	if board.Path == "Playtime" then
		return math.floor(tonumber(DataService:GetPlaytime(player)) or 0)
	end
	return math.floor(tonumber(DataService:Get(player, board.Path, 0)) or 0)
end

local function retry(operation, label)
	local lastError
	for attempt = 1, RETRY_COUNT do
		local ok, result = pcall(operation)
		if ok then return true, result end
		lastError = result
		if attempt < RETRY_COUNT then task.wait(RETRY_DELAY) end
	end
	warn("[Leaderboard] " .. label .. " failed: " .. tostring(lastError))
	return false, lastError
end

function Leaderboard:StoreName(stat)
	return Config.DataStore .. "_LB_" .. (SETTINGS.Version or "v1") .. "_" .. stat
end

function Leaderboard:WriteStat(userId, stat, value)
	local store = stores[stat]
	if not store then return false end
	local intValue = math.floor(tonumber(value) or 0)
	if intValue <= 0 then return true end
	local ok = retry(function()
		store:SetAsync(tostring(userId), intValue)
	end, "SetAsync " .. stat .. " uid=" .. userId)
	return ok == true
end

function Leaderboard:WritePlayer(player, force)
	if player.UserId <= 0 or not DataService:IsLoaded(player) then return end
	local cache = lastWritten[player.UserId] or {}
	lastWritten[player.UserId] = cache
	for stat in BOARDS do
		local value = liveValue(player, stat)
		if force or cache[stat] ~= value then
			if self:WriteStat(player.UserId, stat, value) then cache[stat] = value end
		end
	end
end

function Leaderboard:GetTop(stat)
	local store = stores[stat]
	if not store then return {} end
	local ascending = BOARDS[stat].Ascending == true
	local ok, pages = retry(function()
		return store:GetSortedAsync(ascending, ENTRIES)
	end, "GetSortedAsync " .. stat)

	local entries = {}
	if ok and pages then
		for _, entry in ipairs(pages:GetCurrentPage()) do
			local userId = tonumber(string.match(tostring(entry.key), "%d+"))
			if userId and userId > 0 then
				local value = tonumber(entry.value) or 0
				local online = Players:GetPlayerByUserId(userId)
				if online and DataService:IsLoaded(online) then
					local live = liveValue(online, stat)
					if live > 0 then value = live end
				end
				table.insert(entries, { UserId = userId, Value = value })
			end
		end
	end

	table.sort(entries, function(a, b)
		if ascending then return a.Value < b.Value end
		return a.Value > b.Value
	end)
	local top = {}
	for rank = 1, math.min(#entries, ENTRIES) do
		entries[rank].Rank = rank
		top[rank] = entries[rank]
	end
	return top
end

function Leaderboard:GetName(userId)
	if nameCache[userId] then return nameCache[userId] end
	local ok, name = retry(function()
		return Players:GetNameFromUserIdAsync(userId)
	end, "GetNameFromUserIdAsync " .. userId)
	if ok and name then
		nameCache[userId] = name
		return name
	end
	return "Unknown"
end

function Leaderboard:GetHeadshot(userId)
	if iconCache[userId] then return iconCache[userId] end
	local ok, content = pcall(function()
		return Players:GetUserThumbnailAsync(userId, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100)
	end)
	if ok and content then
		iconCache[userId] = content
		return content
	end
	return ""
end

local function statForBoard(model)
	local attr = model:GetAttribute("Stat")
	if type(attr) == "string" and BOARDS[attr] then return attr end
	local lowered = string.lower(model.Name)
	for stat in BOARDS do
		if string.find(lowered, string.lower(stat), 1, true) then return stat end
	end
	return nil
end

function Leaderboard:CollectBoards()
	local folder = workspace:FindFirstChild(SETTINGS.Folder or "Leaderboards")
	if not folder then
		warnOnce("folder", "workspace." .. tostring(SETTINGS.Folder) .. " not found, no boards shown")
		return
	end
	for _, model in ipairs(folder:GetChildren()) do
		if model:IsA("Model") then
			local stat = statForBoard(model)
			local surfaceGui = model.PrimaryPart and model.PrimaryPart:FindFirstChild("SurfaceGui")
			local frame = surfaceGui and surfaceGui:FindFirstChild("Leaderboard")
			local list = frame and frame:WaitForChild("ScrollingFrame", 5)
			if not stat then
				warnOnce("stat:" .. model.Name, "no Config.Leaderboards.Boards entry for board " .. model.Name .. " (set attribute Stat)")
			elseif not list then
				warnOnce("gui:" .. model.Name, "board " .. model.Name .. " needs PrimaryPart.SurfaceGui.Leaderboard.ScrollingFrame")
			else
				boardsByStat[stat] = boardsByStat[stat] or {}
				table.insert(boardsByStat[stat], list)
				local rigs = model:FindFirstChild("Rigs")
				if rigs then
					rigsByStat[stat] = rigsByStat[stat] or {}
					for _, rig in ipairs(rigs:GetChildren()) do
						if string.find(rig.Name, "Top") then rigsByStat[stat][rig.Name] = rig end
					end
				end
			end
		end
	end
end

function Leaderboard:Render(list, stat, entries)
	for slot = 1, ENTRIES do
		local row = list:FindFirstChild(tostring(slot))
		if row then
			local entry = entries[slot]
			if entry then
				local nameLabel = row:FindFirstChild("UsernameStat")
				local amountLabel = row:FindFirstChild("AmountStat")
				local icon = row:FindFirstChild("PlayerProfile")
				if nameLabel and nameLabel:IsA("TextLabel") then nameLabel.Text = self:GetName(entry.UserId) end
				if amountLabel and amountLabel:IsA("TextLabel") then amountLabel.Text = formatValue(stat, entry.Value) end
				if icon and icon:IsA("ImageLabel") then icon.Image = self:GetHeadshot(entry.UserId) end
				row.Visible = true
			else
				row.Visible = false
			end
		end
	end
end

local function rigState(rig)
	local state = rigStates[rig]
	if state then return state end
	state = { Tracks = {}, Current = nil, UserId = nil }
	rigStates[rig] = state
	rig.Destroying:Once(function() rigStates[rig] = nil end)
	return state
end

local function stopRig(rig)
	local state = rigStates[rig]
	if not state then return end
	if state.Current then pcall(function() state.Current:Stop(0.2) end) end
	state.Current = nil
	for id, track in state.Tracks do
		pcall(function() track:Destroy() end)
		state.Tracks[id] = nil
	end
end

local function playRig(rig, animId)
	local humanoid = rig:FindFirstChildOfClass("Humanoid")
	if not humanoid then return end
	local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator", humanoid)
	local state = rigState(rig)
	local track = state.Tracks[animId]
	if not track then
		local anim = Instance.new("Animation")
		anim.AnimationId = animId
		local ok, loaded = pcall(function() return animator:LoadAnimation(anim) end)
		if not ok or not loaded then
			warnOnce("anim:" .. animId, "cannot load rig animation " .. animId)
			return
		end
		loaded.Looped = true
		loaded.Priority = Enum.AnimationPriority.Action
		state.Tracks[animId] = loaded
		track = loaded
	end
	if state.Current and state.Current ~= track then pcall(function() state.Current:Stop(0.2) end) end
	pcall(function() track:Play(0.2) end)
	state.Current = track
end

local function dressRig(rig, userId)
	local humanoid = rig:FindFirstChildOfClass("Humanoid")
	if not humanoid then return false end
	local ok, description = pcall(function() return Players:GetHumanoidDescriptionFromUserId(userId) end)
	if not ok or not description then return false end
	if not pcall(function() humanoid:ApplyDescription(description) end) then return false end
	if SETTINGS.RigCollisionGroup then
		task.wait(0.25)
		for _, part in ipairs(rig:GetDescendants()) do
			if part:IsA("BasePart") then part.CollisionGroup = SETTINGS.RigCollisionGroup end
		end
	end
	return true
end

function Leaderboard:UpdateRigs(stat, entries)
	local animations = SETTINGS.RigAnimations or {}
	for rigName, rig in rigsByStat[stat] or {} do
		local rank = tonumber(string.match(rigName, "%d+"))
		local entry = rank and entries[rank]
		if rig.Parent and entry then
			local state = rigState(rig)
			local list = animations[rigName]
			if state.UserId ~= entry.UserId then
				stopRig(rig)
				if dressRig(rig, entry.UserId > 0 and entry.UserId or FALLBACK_USER_ID) then
					state.UserId = entry.UserId
					if list and #list > 0 then playRig(rig, list[math.random(1, #list)]) end
				end
			elseif list and #list > 0 and not (state.Current and state.Current.IsPlaying) then
				playRig(rig, list[math.random(1, #list)])
			end
		end
	end
end

function Leaderboard:Refresh()
	for stat in BOARDS do
		if boardsByStat[stat] or rigsByStat[stat] then
			local entries = self:GetTop(stat)
			for _, list in ipairs(boardsByStat[stat] or {}) do self:Render(list, stat, entries) end
			self:UpdateRigs(stat, entries)
		end
	end
end

function Leaderboard:Init()
	for stat in BOARDS do
		stores[stat] = DataStoreService:GetOrderedDataStore(self:StoreName(stat))
	end
end

function Leaderboard:Start()
	running = true
	DataService:OnBeforeRelease(function(player)
		self:WritePlayer(player, true)
		lastWritten[player.UserId] = nil
	end)
	game:BindToClose(function() running = false end)

	task.spawn(function()
		task.wait(SETTINGS.FirstWrite or 30)
		while running do
			for _, player in ipairs(Players:GetPlayers()) do
				task.spawn(self.WritePlayer, self, player, false)
			end
			task.wait(SETTINGS.WriteEvery or 120)
		end
	end)

	task.spawn(function()
		self:CollectBoards()
		while running do
			self:Refresh()
			task.wait(SETTINGS.RefreshEvery or 60)
		end
	end)
end

return Leaderboard
```
