---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Admin.luau"
lines: 236
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Admin.luau` (2026-12-06, 62ff3a5, 236 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local TextChatService = game:GetService("TextChatService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Path = require(Kit:WaitForChild("Path"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Hud = require(script.Parent:WaitForChild("Hud"))

local player = Players.LocalPlayer
local Settings = Config.Admin or {}

local Admin = {}

local Iris
local open
local defs = {}
local states = {}
local log = {}
local categories = {}
local byCategory = {}
local windowSize
local windowPosition
local headerStates = {}

local function sortedKeys(map): { string }
	local list = {}
	for key in map do
		table.insert(list, key)
	end
	table.sort(list)
	return list
end

local function playerNames(): { string }
	local list = { "Me", "All" }
	for _, p in Players:GetPlayers() do
		if p ~= player then
			table.insert(list, p.Name)
		end
	end
	return list
end

local function options(arg): { string }
	if arg.Type == "Currency" then
		return Config.CurrencyOrder
	elseif arg.Type == "Item" then
		return sortedKeys(Config.Shop)
	end
	return arg.Options or {}
end

local function default(arg)
	if arg.Type == "Player" then
		return "Me"
	elseif arg.Type == "Number" then
		return arg.Default or 0
	elseif arg.Type == "String" then
		return arg.Default or ""
	elseif arg.Type == "Bool" then
		return arg.Default == true
	end
	return arg.Default or options(arg)[1] or ""
end

local function value(arg, raw)
	if arg.Type ~= "Player" then
		return raw
	end
	if raw == "Me" then
		return player.UserId
	elseif raw == "All" then
		return 0
	end
	local target = Players:FindFirstChild(raw)
	return if target and target:IsA("Player") then target.UserId else -1
end

local function refresh()
	local ok, list = pcall(RemoteBank.Admin.InvokeServer, RemoteBank.Admin, "List")
	if not ok or type(list) ~= "table" then
		warn("[Admin] Could not load commands", list)
		return
	end
	defs = list
	categories = {}
	local byName = {}
	byCategory = byName
	for _, def in defs do
		if not byName[def.Category] then
			byName[def.Category] = {}
			table.insert(categories, def.Category)
		end
		table.insert(byName[def.Category], def)
		if not states[def.Id] then
			states[def.Id] = {}
			for i, arg in def.Args do
				Iris.SetNextWidgetID("KitAdminArg_" .. def.Id .. "_" .. i)
				states[def.Id][i] = Iris.State(default(arg))
			end
		end
	end
	local got, entries = pcall(RemoteBank.Admin.InvokeServer, RemoteBank.Admin, "Log")
	log = if got and type(entries) == "table" then entries else log
end

local function runCommand(def)
	local values = {}
	for i, arg in def.Args do
		values[i] = value(arg, states[def.Id][i]:get())
	end
	local ok, result = pcall(RemoteBank.Admin.InvokeServer, RemoteBank.Admin, "Run", def.Id, values)
	if not ok or type(result) ~= "table" then
		Hud:Notify("Admin: no reply", Color3.fromRGB(255, 110, 110))
		return
	end
	Hud:Notify(result.Message or "", if result.Success then Color3.fromRGB(120, 255, 120) else Color3.fromRGB(255, 110, 110))
	refresh()
end

local function argWidget(arg, state, names)
	if arg.Type == "Number" then
		Iris.InputNum({ arg.Name, 1, arg.Min, arg.Max }, { number = state })
	elseif arg.Type == "String" then
		Iris.InputText({ arg.Name }, { text = state })
	elseif arg.Type == "Bool" then
		Iris.Checkbox({ arg.Name }, { isChecked = state })
	else
		Iris.ComboArray({ arg.Name }, { index = state }, if arg.Type == "Player" then names else options(arg))
	end
end

local function draw()
	if not open:get() then
		return
	end
	Iris.Window({ "Admin" }, { isOpened = open, size = windowSize, position = windowPosition })
	local boost = workspace:GetAttribute("ServerBoost")
	if boost then
		local left = math.max((workspace:GetAttribute("ServerBoostEnds") or 0) - os.time(), 0)
		Iris.Text({ string.format("Server boost x%s, %d:%02d left", tostring(boost), left // 60, left % 60) })
	end
	if Iris.Button({ "Refresh" }).clicked() then
		task.spawn(refresh)
	end
	local names = playerNames()
	for _, category in categories do
		if not headerStates[category] then
			Iris.SetNextWidgetID("KitAdminHeader_" .. category)
			headerStates[category] = Iris.State(category == categories[1])
		end
		Iris.CollapsingHeader({ category }, { isUncollapsed = headerStates[category] })
		for _, def in byCategory[category] do
			Iris.Tree({ def.Name })
			for i, arg in def.Args do
				argWidget(arg, states[def.Id][i], names)
			end
			if Iris.Button({ "Run" }).clicked() then
				task.spawn(runCommand, def)
			end
			Iris.End()
		end
		Iris.End()
	end
	Iris.CollapsingHeader({ "Log" })
	for _, line in log do
		Iris.Text({ line })
	end
	Iris.End()
	Iris.End()
end

local function toggle()
	if not Iris then
		return
	end
	local now = not open:get()
	open:set(now)
	if now then
		task.spawn(refresh)
	end
end

local function setup()
	local module = Path.Find(ReplicatedStorage, Settings.Iris or "Modules.Iris")
	if not module or not module:IsA("ModuleScript") then
		warn("[Admin] Iris not found at ReplicatedStorage." .. tostring(Settings.Iris) .. ", admin panel off")
		return
	end
	local ok, lib = pcall(require, module)
	if not ok then
		warn("[Admin] Iris failed to load: " .. tostring(lib))
		return
	end
	Iris = lib.Init()
	open = Iris.State(false)
	windowSize = Iris.State(Vector2.new(380, 460))
	windowPosition = Iris.State(Vector2.new(240, 24))
	local warned = false
	Iris:Connect(function()
		local drawn, err = pcall(draw)
		if not drawn and not warned then
			warned = true
			warn("[Admin] Panel draw failed: " .. tostring(err))
		end
	end)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == (Settings.Key or Enum.KeyCode.F2) then
			toggle()
		end
	end)
	if Settings.Command and Settings.Command ~= "" then
		local command = Instance.new("TextChatCommand")
		command.Name = "KitAdminCommand"
		command.PrimaryAlias = Settings.Command
		command.Triggered:Connect(toggle)
		command.Parent = TextChatService
	end
end

function Admin:Toggle()
	toggle()
end

function Admin:Start()
	if not player:GetAttribute("KitAdmin") then
		player:GetAttributeChangedSignal("KitAdmin"):Wait()
	end
	setup()
end

return Admin
```
