---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/init.luau"
lines: 555
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/init.luau` (2026-12-06, 62ff3a5, 555 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local RunService = game:GetService("RunService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("RoundsConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Analytics = require(script.Parent.Analytics)
local Round = require(script.Round)
local Teams = require(script.Teams)
local Maps = require(script.Maps)
local Results = require(script.Results)

local VOTE_KINDS = { Map = "MapSelect", Mode = "ModeSelect" }

local Rounds = {}

local signals = {}
for _, name in { "PhaseChanged", "RoundStarted", "PlayerOut", "RoundEnded" } do
	signals[name] = Instance.new("BindableEvent")
	Rounds[name] = signals[name].Event
end

local state: Folder
local modes = {}
local current = nil
local phase = "Waiting"
local skip = false
local forceStart = false
local pick = { Map = nil, Mode = nil }
local votes = { Map = {}, Mode = {} }
local options = { Map = nil, Mode = nil }
local rotation = { Map = 0, Mode = 0 }
local roundCount = 0
local warned = {}

local function warnOnce(key: string, message: string)
	if not warned[key] then
		warned[key] = true
		warn("[Rounds] " .. message)
	end
end

local function call(round, name: string, ...)
	local fn = round.Mode[name]
	if type(fn) ~= "function" then
		return nil
	end
	local ok, result = pcall(fn, round, ...)
	if not ok then
		warnOnce(round.ModeId .. name, round.ModeId .. "." .. name .. " failed: " .. tostring(result))
		return nil
	end
	return result
end

local function setPhase(name: string, duration: number?)
	phase = name
	skip = false
	state:SetAttribute("Phase", name)
	state:SetAttribute("EndsAt", if duration then workspace:GetServerTimeNow() + duration else 0)
	signals.PhaseChanged:Fire(name, duration)
end

local function minPlayers(): number
	return if RunService:IsStudio() then Cfg.StudioMinPlayers or Cfg.MinPlayers else Cfg.MinPlayers
end

local function eligible(): { Player }
	local list = {}
	for _, player in Players:GetPlayers() do
		if DataService:IsLoaded(player) and player.Character and not player:GetAttribute("AFK") then
			table.insert(list, player)
		end
	end
	return list
end

local function hold(duration: number?, stop: (() -> boolean)?): string
	local ends = os.clock() + (duration or math.huge)
	while os.clock() < ends do
		if skip then
			return "Skip"
		end
		if stop and stop() then
			return "Stop"
		end
		task.wait(0.25)
	end
	return "Time"
end

local function enabledModes(): { string }
	local list = {}
	for _, id in Cfg.Modes do
		if modes[id] then
			table.insert(list, id)
		else
			warnOnce("mode" .. id, "Mode " .. id .. " is in RoundsConfig.Modes but has no module")
		end
	end
	return list
end

local function sample(list: { string }, count: number): { string }
	local pool = table.clone(list)
	for i = #pool, 2, -1 do
		local j = math.random(i)
		pool[i], pool[j] = pool[j], pool[i]
	end
	return table.move(pool, 1, math.min(count, #pool), 1, {})
end

local function publishVotes(kind: string)
	local list = options[kind]
	if not list then
		state:SetAttribute(kind .. "Options", nil)
		state:SetAttribute(kind .. "Votes", nil)
		state:SetAttribute(kind .. "Labels", nil)
		return
	end
	local counts = {}
	for _, option in list do
		counts[option] = 0
	end
	for player, option in votes[kind] do
		if player.Parent and counts[option] then
			counts[option] += 1
		end
	end
	local encoded, labels = {}, {}
	for _, option in list do
		table.insert(encoded, option .. "=" .. counts[option])
		table.insert(labels, if kind == "Mode" and modes[option] then modes[option].Name or option else option)
	end
	state:SetAttribute(kind .. "Labels", table.concat(labels, ","))
	state:SetAttribute(kind .. "Options", table.concat(list, ","))
	state:SetAttribute(kind .. "Votes", table.concat(encoded, ","))
	return counts
end

local function choose(kind: string, all: { string }): string?
	if #all == 0 then
		return nil
	end
	if pick[kind] and table.find(all, pick[kind]) then
		local chosen = pick[kind]
		pick[kind] = nil
		return chosen
	end
	local how = Cfg[VOTE_KINDS[kind]]
	if how == "Vote" and options[kind] then
		local counts = publishVotes(kind)
		local best, bestCount = {}, -1
		for _, option in options[kind] do
			if counts[option] > bestCount then
				best, bestCount = { option }, counts[option]
			elseif counts[option] == bestCount then
				table.insert(best, option)
			end
		end
		return best[math.random(#best)]
	elseif how == "Rotation" then
		rotation[kind] = rotation[kind] % #all + 1
		return all[rotation[kind]]
	end
	return all[math.random(#all)]
end

local function intermission(): (string?, string?)
	local all = { Map = Maps.List(Cfg.MapsFolder), Mode = enabledModes() }
	for kind in VOTE_KINDS do
		table.clear(votes[kind])
		local votable = Cfg[VOTE_KINDS[kind]] == "Vote" and #all[kind] > 1 and not pick[kind]
		options[kind] = if votable then sample(all[kind], Cfg.Vote.Options or 3) else nil
		publishVotes(kind)
	end
	setPhase("Intermission", Cfg.Phases.Intermission)
	local ended = hold(Cfg.Phases.Intermission, function()
		return not forceStart and #eligible() < minPlayers()
	end)
	local map = choose("Map", all.Map)
	local mode = choose("Mode", all.Mode)
	for kind in VOTE_KINDS do
		options[kind] = nil
		publishVotes(kind)
	end
	if ended == "Stop" then
		return nil, nil
	end
	if not mode then
		warnOnce("nomodes", "No round modes: add modules to Rounds/Modes or Game/Modes and list them in RoundsConfig.Modes")
	end
	return map, mode
end

local function freeze(round, on: boolean)
	for _, player in round.Players do
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if humanoid and on then
			round.Frozen[player] = { humanoid.WalkSpeed, humanoid.JumpPower, humanoid.JumpHeight }
			humanoid.WalkSpeed, humanoid.JumpPower, humanoid.JumpHeight = 0, 0, 0
		elseif humanoid and round.Frozen[player] then
			humanoid.WalkSpeed, humanoid.JumpPower, humanoid.JumpHeight = table.unpack(round.Frozen[player])
		end
	end
	if not on then
		table.clear(round.Frozen)
	end
end

local function place(round, player: Player, index: number)
	local spawns = Maps.Spawns(round.Map, round.Team[player])
	if #spawns == 0 then
		warnOnce("spawns", "No spawn parts (named Spawn or tagged RoundSpawn) in the round map")
		return
	end
	Maps.Place(player, spawns, index)
end

local function placeAll(round)
	local counters = {}
	for _, player in round.Players do
		local key = round.Team[player] or ""
		counters[key] = (counters[key] or 0) + 1
		place(round, player, counters[key])
	end
end

local function startRound(mapName: string?, modeId: string)
	roundCount += 1
	local mode = modes[modeId]
	local map = if mapName then Maps.Load(Cfg.MapsFolder, mapName) else nil
	local round = Round.new(roundCount, modeId, mode, map)
	if map then
		round:Track(map)
	end
	round.OnOut = function(player, reason)
		signals.PlayerOut:Fire(round, player, reason)
		call(round, "OnPlayerOut", player, reason)
	end
	local players = eligible()
	if (Cfg.MaxPlayers or 0) > 0 and #players > Cfg.MaxPlayers then
		players = table.move(players, 1, Cfg.MaxPlayers, 1, {})
	end
	for _, player in players do
		round:Add(player)
	end
	Teams.Assign(round, players, mode.Teams)
	current = round
	state:SetAttribute("RoundId", round.Id)
	state:SetAttribute("Map", mapName)
	state:SetAttribute("Mode", mode.Name or modeId)
	setPhase("Starting", Cfg.Phases.Starting)
	placeAll(round)
	freeze(round, true)
	hold(Cfg.Phases.Starting)
	freeze(round, false)
	call(round, "Start")
	signals.RoundStarted:Fire(round)
	for _, player in players do
		Analytics:Custom(player, "RoundJoined")
	end
	return round
end

local function topBy(round, scores, keys)
	local best, bestScore = {}, nil
	for _, key in keys do
		local score = scores[key] or 0
		if bestScore == nil or score > bestScore then
			best, bestScore = { key }, score
		elseif score == bestScore then
			table.insert(best, key)
		end
	end
	return best, bestScore or 0
end

local function teamResult(round, teams: { string }, reason: string)
	if #teams ~= 1 then
		return { Winners = {}, Reason = reason }
	end
	return { Winners = round:Members(teams[1]), WinnerTeam = teams[1], Reason = reason }
end

local function checkWin(round, timedOut: boolean)
	local custom = call(round, "CheckWin", timedOut)
	if custom then
		return custom
	end
	local mode = round.Mode
	local alive = round:GetAlive()
	if #alive == 0 then
		return { Winners = {}, Reason = "NoneLeft" }
	end
	local win = mode.Win or "LastAlive"
	if win == "LastAlive" then
		if timedOut or (#round.Players > 1 and #alive <= 1) then
			return { Winners = alive, Reason = if timedOut then "Time" else "LastAlive" }
		end
	elseif win == "LastTeam" then
		local teams = round:TeamNames(true)
		if timedOut then
			local counts = {}
			for _, team in teams do
				for _, player in round:Members(team) do
					if round:IsAlive(player) then
						counts[team] = (counts[team] or 0) + 1
					end
				end
			end
			return teamResult(round, (topBy(round, counts, teams)), "Time")
		elseif round.StartTeams > 1 and #teams <= 1 then
			return teamResult(round, teams, "LastTeam")
		end
	elseif win == "MostScore" or win == "FirstTo" then
		local byTeam = round.StartTeams > 0
		local keys = if byTeam then round:TeamNames() else round.Players
		local best, score = topBy(round, if byTeam then round.TeamScore else round.Score, keys)
		local reached = win == "FirstTo" and score >= (mode.Target or math.huge)
		if timedOut or reached then
			local reason = if reached then "Target" else "Time"
			if byTeam then
				return teamResult(round, best, reason)
			end
			return { Winners = best, Reason = reason }
		end
	else
		warnOnce("win" .. tostring(win), "Unknown Win " .. tostring(win) .. " in mode " .. round.ModeId)
	end
	return nil
end

local function play(round)
	local duration = round.Mode.Duration or Cfg.Phases.Playing
	setPhase("Playing", duration)
	local result
	local ended = hold(duration, function()
		result = round.Finished or checkWin(round, false)
		return result ~= nil
	end)
	if not result then
		result = checkWin(round, true) or { Winners = {} }
		result.Reason = if ended == "Skip" then "Forced" else (result.Reason or "Time")
	end
	return result
end

local function finish(round, result)
	result.Winners = result.Winners or {}
	result.Places = Results.Places(round)
	setPhase("Ending", Cfg.Phases.Ending)
	call(round, "End", result)
	Results.Reward(round, result, Cfg.Rewards or {})
	signals.RoundEnded:Fire(round, result)
	RemoteBank.RoundResult:FireAllClients(Results.Summary(round, result))
	hold(Cfg.Phases.Ending)
end

local function cleanup(round)
	setPhase("Cleanup")
	freeze(round, false)
	round:Cleanup()
	current = nil
	state:SetAttribute("RoundId", nil)
	state:SetAttribute("Map", nil)
	state:SetAttribute("Mode", nil)
	if Cfg.ReturnToLobby then
		for _, player in round.Players do
			if player.Parent then
				task.spawn(player.LoadCharacter, player)
			end
		end
	end
end

local function loop()
	while true do
		if not forceStart and #eligible() < minPlayers() then
			setPhase("Waiting")
			hold(nil, function()
				return forceStart or #eligible() >= minPlayers()
			end)
		end
		local map, mode = intermission()
		forceStart = false
		if mode then
			local round
			local ok, err = pcall(function()
				round = startRound(map, mode)
				finish(round, play(round))
			end)
			if not ok then
				warn("[Rounds] Round failed: " .. tostring(err))
			end
			if round then
				cleanup(round)
			end
		end
	end
end

local function onCharacter(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	humanoid.Died:Connect(function()
		local round = current
		if round and round:IsAlive(player) and round.Mode.DeathOut ~= false and (phase == "Playing" or phase == "Starting") then
			round:Eliminate(player, "Died")
		end
	end)
	local round = current
	if round and round:IsAlive(player) and phase == "Playing" then
		task.defer(place, round, player, math.random(1, 99))
	end
end

local function onJoined(player: Player)
	local round = current
	if round and phase == "Playing" and Cfg.LateJoin == "Join" and round.Mode.LateJoin ~= false then
		round:Add(player)
		Teams.AddLate(round, player, round.Mode.Teams)
		if player.Character then
			place(round, player, math.random(1, 99))
		end
	end
end

function Rounds:GetRound()
	return current
end

function Rounds:GetPhase(): string
	return phase
end

function Rounds:ForceStart()
	if phase == "Waiting" then
		forceStart = true
	elseif phase == "Intermission" then
		forceStart = true
		skip = true
	end
end

function Rounds:Skip()
	skip = true
end

function Rounds:SetNext(kind: string, name: string)
	pick[kind] = name
end

local function loadModes()
	local folders = { script:FindFirstChild("Modes") }
	local gameFolder = ServerScriptService:FindFirstChild("Game")
	if gameFolder and gameFolder:FindFirstChild("Modes") then
		table.insert(folders, gameFolder.Modes)
	end
	for _, folder in folders do
		for _, module in folder:GetChildren() do
			if module:IsA("ModuleScript") then
				local ok, mode = pcall(require, module)
				if ok and type(mode) == "table" then
					modes[module.Name] = mode
				else
					warn("[Rounds] Mode " .. module.Name .. " failed to load: " .. tostring(mode))
				end
			end
		end
	end
end

local function registerAdmin()
	local module = script.Parent:FindFirstChild("Admin")
	local ok, Admin = pcall(require, module)
	if not module or not ok then
		return
	end
	Admin:Register("RoundStart", { Category = "Rounds", Name = "Start round now", Run = function()
		Rounds:ForceStart()
		return "Starting (phase was " .. phase .. ")"
	end })
	Admin:Register("RoundSkip", { Category = "Rounds", Name = "Skip current phase", Run = function()
		local was = phase
		Rounds:Skip()
		return "Skipped " .. was
	end })
	Admin:Register("RoundNextMap", { Category = "Rounds", Name = "Next map", Args = { { Name = "Map", Type = "String", Default = "" } }, Run = function(_, a)
		assert(table.find(Maps.List(Cfg.MapsFolder), a.Map), "No map " .. a.Map .. " (" .. table.concat(Maps.List(Cfg.MapsFolder), ", ") .. ")")
		Rounds:SetNext("Map", a.Map)
		return "Next map: " .. a.Map
	end })
	Admin:Register("RoundNextMode", { Category = "Rounds", Name = "Next mode", Args = { { Name = "Mode", Type = "Choice", Options = enabledModes() } }, Run = function(_, a)
		Rounds:SetNext("Mode", a.Mode)
		return "Next mode: " .. a.Mode
	end })
end

function Rounds:Init()
	state = Instance.new("Folder")
	state.Name = "RoundState"
	state:SetAttribute("Phase", "Waiting")
	state:SetAttribute("MinPlayers", minPlayers())
	state.Parent = ReplicatedStorage
	loadModes()
	registerAdmin()
end

function Rounds:Start()
	if not Cfg.Enabled then
		return
	end
	RemoteBank.Rounds.OnServerInvoke = function(player, action, kind, option)
		if action == "Vote" and phase == "Intermission" and options[kind] and table.find(options[kind], option) then
			votes[kind][player] = option
			publishVotes(kind)
			return true
		end
		return false
	end
	local function hook(player: Player)
		player.CharacterAdded:Connect(function(character)
			onCharacter(player, character)
		end)
		if player.Character then
			task.spawn(onCharacter, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(hook)
	for _, player in Players:GetPlayers() do
		hook(player)
	end
	DataService:OnProfileLoaded(onJoined)
	Players.PlayerRemoving:Connect(function(player)
		if current then
			current:MarkLeft(player)
		end
		for kind in VOTE_KINDS do
			if votes[kind][player] then
				votes[kind][player] = nil
				publishVotes(kind)
			end
		end
	end)
	task.spawn(loop)
end

return Rounds
```
