---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Admin.luau"
lines: 371
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Admin.luau` (2026-12-06, 62ff3a5, 371 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local Settings = Config.Admin or {}

local Admin = {}

local commands = {}
local order = {}
local log = {}
local admins: { [Player]: boolean } = {}
local boostToken = 0

local function service(name: string)
	local module = script.Parent:FindFirstChild(name)
	if not module then
		return nil
	end
	local ok, result = pcall(require, module)
	return if ok then result else nil
end

function Admin:IsAdmin(player: Player): boolean
	if admins[player] ~= nil then
		return admins[player]
	end
	local ok = (Settings.StudioAdmins and RunService:IsStudio())
		or table.find(Settings.UserIds or {}, player.UserId) ~= nil
		or (game.CreatorType == Enum.CreatorType.User and game.CreatorId ~= 0 and player.UserId == game.CreatorId)
	local groupId = if (Settings.GroupId or 0) ~= 0
		then Settings.GroupId
		elseif game.CreatorType == Enum.CreatorType.Group then game.CreatorId
		else 0
	if not ok and groupId ~= 0 then
		local success, rank = pcall(player.GetRankInGroup, player, groupId)
		ok = success and rank >= (Settings.MinRank or 254)
	end
	admins[player] = ok == true
	return admins[player]
end

-- def = { Category, Name, Args = { { Name, Type, Default?, Min?, Max?, Options? } }, Run = fn(admin, args) -> message }
function Admin:Register(id: string, def)
	if commands[id] then
		warn("[Admin] Command registered twice: " .. id)
	else
		table.insert(order, id)
	end
	def.Args = def.Args or {}
	commands[id] = def
end

local function parse(arg, value)
	local kind = arg.Type
	if kind == "Player" then
		local userId = tonumber(value)
		if userId == 0 then
			return Players:GetPlayers()
		end
		local target = userId and Players:GetPlayerByUserId(userId)
		return if target then { target } else nil
	elseif kind == "Number" then
		local n = tonumber(value)
		if not n or n ~= n or n == math.huge or n == -math.huge then
			return nil
		end
		return math.clamp(n, arg.Min or -1e15, arg.Max or 1e15)
	elseif kind == "String" then
		return if type(value) == "string" then string.sub(value, 1, arg.Max or 200) else nil
	elseif kind == "Bool" then
		return value == true
	elseif kind == "Currency" then
		return if type(value) == "string" and Config.Currencies[value] then value else nil
	elseif kind == "Item" then
		return if type(value) == "string" and Config.Shop[value] then value else nil
	elseif kind == "Choice" then
		return if table.find(arg.Options or {}, value) then value else nil
	end
	warn("[Admin] Unknown arg type " .. tostring(kind))
	return nil
end

local function addLog(admin: Player, id: string, message: string)
	table.insert(log, 1, string.format("%s  %s  %s: %s", os.date("!%H:%M:%S"), admin.Name, id, message))
	if #log > (Settings.LogSize or 50) then
		table.remove(log)
	end
end

local function run(admin: Player, id, values)
	local def = type(id) == "string" and commands[id]
	if not def then
		return { Success = false, Message = "Unknown command" }
	end
	values = if type(values) == "table" then values else {}
	local args = {}
	for i, arg in def.Args do
		local value = parse(arg, values[i])
		if value == nil then
			return { Success = false, Message = "Bad " .. arg.Name }
		end
		args[arg.Name] = value
	end
	local ok, message = pcall(def.Run, admin, args)
	if not ok then
		warn("[Admin] " .. id .. " failed: " .. tostring(message))
		message = "Error: " .. tostring(message)
	end
	message = tostring(message or "Done")
	addLog(admin, id, message)
	Analytics:Custom(admin, "Admin_" .. id)
	return { Success = ok, Message = message }
end

local function list()
	local result = {}
	for _, id in order do
		local def = commands[id]
		local args = {}
		for _, arg in def.Args do
			table.insert(args, { Name = arg.Name, Type = arg.Type, Default = arg.Default, Min = arg.Min, Max = arg.Max, Options = arg.Options })
		end
		table.insert(result, { Id = id, Category = def.Category or "Game", Name = def.Name or id, Args = args })
	end
	return result
end

local function names(targets): string
	if #targets == #Players:GetPlayers() and #targets > 1 then
		return "everyone"
	end
	local list = {}
	for _, p in targets do
		table.insert(list, p.Name)
	end
	return table.concat(list, ", ")
end

local function humanoid(player: Player): Humanoid?
	local character = player.Character
	return character and character:FindFirstChildOfClass("Humanoid")
end

local function root(player: Player): BasePart?
	local character = player.Character
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

local function eachLoaded(targets, fn)
	local count = 0
	for _, target in targets do
		if DataService:IsLoaded(target) then
			fn(target)
			count += 1
		end
	end
	return count
end

local function builtIns()
	local Target = { Name = "Target", Type = "Player" }

	Admin:Register("GiveCurrency", { Category = "Economy", Name = "Give currency",
		Args = { Target, { Name = "Currency", Type = "Currency" }, { Name = "Amount", Type = "Number", Default = 100, Min = 1 } },
		Run = function(_, a)
			local n = eachLoaded(a.Target, function(p) Economy:Add(p, a.Currency, math.floor(a.Amount), "Gameplay", "Admin") end)
			return string.format("+%s %s to %s (%d)", Format.Commas(a.Amount), a.Currency, names(a.Target), n)
		end })

	Admin:Register("SetCurrency", { Category = "Economy", Name = "Set currency",
		Args = { Target, { Name = "Currency", Type = "Currency" }, { Name = "Amount", Type = "Number", Default = 0, Min = 0 } },
		Run = function(_, a)
			eachLoaded(a.Target, function(p) DataService:Set(p, { "Currencies", a.Currency }, math.floor(a.Amount)) end)
			return string.format("%s = %s for %s", a.Currency, Format.Commas(a.Amount), names(a.Target))
		end })

	Admin:Register("GiveItem", { Category = "Economy", Name = "Give item",
		Args = { Target, { Name = "Item", Type = "Item" } },
		Run = function(_, a)
			eachLoaded(a.Target, function(p) Economy:GiveItem(p, a.Item) end)
			return a.Item .. " to " .. names(a.Target)
		end })

	Admin:Register("ServerBoost", { Category = "Events", Name = "Server boost (x currency)",
		Args = { { Name = "Multiplier", Type = "Number", Default = 2, Min = 1, Max = 10 }, { Name = "Minutes", Type = "Number", Default = 15, Min = 1, Max = 180 } },
		Run = function(_, a)
			boostToken += 1
			local token = boostToken
			workspace:SetAttribute("ServerBoost", a.Multiplier)
			workspace:SetAttribute("ServerBoostEnds", os.time() + math.floor(a.Minutes * 60))
			RemoteBank.Notify:FireAllClients(string.format("x%s boost for %d minutes!", tostring(a.Multiplier), a.Minutes))
			task.delay(a.Minutes * 60, function()
				if boostToken == token then
					workspace:SetAttribute("ServerBoost", nil)
					workspace:SetAttribute("ServerBoostEnds", nil)
				end
			end)
			return "Boost x" .. a.Multiplier .. " for " .. a.Minutes .. " min"
		end })

	Admin:Register("Announce", { Category = "Server", Name = "Announce",
		Args = { { Name = "Text", Type = "String", Default = "", Max = 150 } },
		Run = function(admin, a)
			local filtered = TextService:FilterStringAsync(a.Text, admin.UserId)
			local text = filtered:GetNonChatStringForBroadcastAsync()
			RemoteBank.Notify:FireAllClients(text)
			return text
		end })

	Admin:Register("Kick", { Category = "Players", Name = "Kick",
		Args = { Target, { Name = "Reason", Type = "String", Default = "Kicked by an admin" } },
		Run = function(admin, a)
			local done = {}
			for _, p in a.Target do
				if p ~= admin then
					p:Kick(a.Reason)
					table.insert(done, p)
				end
			end
			return "Kicked " .. names(done)
		end })

	Admin:Register("Bring", { Category = "Players", Name = "Bring to me",
		Args = { Target },
		Run = function(admin, a)
			local me = root(admin)
			assert(me, "You have no character")
			for i, p in a.Target do
				local part = root(p)
				if p ~= admin and part then
					part.CFrame = me.CFrame * CFrame.new((i % 4) * 3 - 4.5, 0, -4)
				end
			end
			return "Brought " .. names(a.Target)
		end })

	Admin:Register("GoTo", { Category = "Players", Name = "Go to",
		Args = { Target },
		Run = function(admin, a)
			local me, there = root(admin), root(a.Target[1])
			assert(me and there, "No character")
			me.CFrame = there.CFrame * CFrame.new(0, 0, 4)
			return "Went to " .. a.Target[1].Name
		end })

	Admin:Register("Speed", { Category = "Players", Name = "Walk speed",
		Args = { Target, { Name = "Speed", Type = "Number", Default = 16, Min = 0, Max = 250 } },
		Run = function(_, a)
			for _, p in a.Target do
				local h = humanoid(p)
				if h then
					h.WalkSpeed = a.Speed
				end
			end
			return "Speed " .. a.Speed .. " for " .. names(a.Target)
		end })

	Admin:Register("Heal", { Category = "Players", Name = "Heal",
		Args = { Target },
		Run = function(_, a)
			for _, p in a.Target do
				local h = humanoid(p)
				if h then
					h.Health = h.MaxHealth
				end
			end
			return "Healed " .. names(a.Target)
		end })

	Admin:Register("Respawn", { Category = "Players", Name = "Respawn",
		Args = { Target },
		Run = function(_, a)
			for _, p in a.Target do
				task.spawn(p.LoadCharacter, p)
			end
			return "Respawned " .. names(a.Target)
		end })

	Admin:Register("Inspect", { Category = "Data", Name = "Show currencies",
		Args = { Target },
		Run = function(_, a)
			local parts = {}
			for _, p in a.Target do
				local values = {}
				for _, id in Config.CurrencyOrder do
					table.insert(values, id .. " " .. Format.Commas(Economy:Get(p, id)))
				end
				table.insert(parts, p.Name .. ": " .. table.concat(values, ", "))
			end
			return table.concat(parts, " | ")
		end })

	Admin:Register("ResetDaily", { Category = "Data", Name = "Daily reward claimable again",
		Args = { Target },
		Run = function(_, a)
			eachLoaded(a.Target, function(p) DataService:Set(p, { "Daily", "LastClaimDay" }, 0) end)
			return "Daily reset for " .. names(a.Target)
		end })

	Admin:Register("ResetTutorial", { Category = "Data", Name = "Restart tutorial",
		Args = { Target },
		Run = function(_, a)
			eachLoaded(a.Target, function(p) DataService:Set(p, "Tutorial", 1) end)
			return "Tutorial reset for " .. names(a.Target) .. " (rejoin to see it)"
		end })

	local Quests = service("Quests")
	if Quests then
		Admin:Register("CompleteQuests", { Category = "Data", Name = "Complete all quests",
			Args = { Target },
			Run = function(_, a)
				eachLoaded(a.Target, function(p) Quests:CompleteAll(p) end)
				return "Quests done for " .. names(a.Target)
			end })
	end

	local Social = service("Social")
	if Social then
		Admin:Register("ResetSocial", { Category = "Data", Name = "Reset social rewards",
			Args = { Target },
			Run = function(_, a)
				eachLoaded(a.Target, function(p) Social:Reset(p) end)
				return "Social rewards reset for " .. names(a.Target)
			end })
	end
end

function Admin:Init()
	builtIns()
end

function Admin:Start()
	RemoteBank.Admin.OnServerInvoke = function(player, action, id, values)
		if not self:IsAdmin(player) then
			return nil
		end
		if action == "List" then
			return list()
		elseif action == "Log" then
			return log
		elseif action == "Run" then
			return run(player, id, values)
		end
		return nil
	end
	local function onPlayer(player: Player)
		if self:IsAdmin(player) then
			player:SetAttribute("KitAdmin", true)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		admins[player] = nil
	end)
end

return Admin
```
