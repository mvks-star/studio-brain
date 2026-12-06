---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Rounds.luau"
lines: 255
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Rounds.luau` (2026-12-06, 62ff3a5, 255 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("RoundsConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Hud = require(script.Parent:WaitForChild("Hud"))

local player = Players.LocalPlayer

local PHASE_TEXT = {
	Waiting = "Waiting for players",
	Intermission = "Intermission",
	Starting = "Get ready!",
	Ending = "Round over",
	Cleanup = "",
}
local VOTE_KINDS = { "Map", "Mode" }

local Rounds = {}

local state: Folder
local changedEvent = Instance.new("BindableEvent")
local resultEvent = Instance.new("BindableEvent")
Rounds.Changed = changedEvent.Event
Rounds.Result = resultEvent.Event

local watching: Player? = nil

function Rounds:GetPhase(): string
	return state and state:GetAttribute("Phase") or "Waiting"
end

function Rounds:TimeLeft(): number
	local endsAt = state and state:GetAttribute("EndsAt") or 0
	return if endsAt > 0 then math.max(0, endsAt - workspace:GetServerTimeNow()) else 0
end

function Rounds:Options(kind: string): ({ string }, { [string]: number }, { [string]: string })
	local list, counts, labels = {}, {}, {}
	for option in string.gmatch(state:GetAttribute(kind .. "Options") or "", "[^,]+") do
		table.insert(list, option)
	end
	local index = 0
	for text in string.gmatch(state:GetAttribute(kind .. "Labels") or "", "[^,]+") do
		index += 1
		if list[index] then
			labels[list[index]] = text
		end
	end
	for option, count in string.gmatch(state:GetAttribute(kind .. "Votes") or "", "([^,=]+)=(%d+)") do
		counts[option] = tonumber(count)
	end
	return list, counts, labels
end

function Rounds:Vote(kind: string, option: string): boolean
	local ok, accepted = pcall(RemoteBank.Rounds.InvokeServer, RemoteBank.Rounds, "Vote", kind, option)
	return ok and accepted == true
end

function Rounds:IsSpectating(): boolean
	return self:GetPhase() == "Playing" and player:GetAttribute("RoundAlive") ~= true
end

local function aliveOthers(): { Player }
	local list = {}
	for _, other in Players:GetPlayers() do
		if other ~= player and other:GetAttribute("RoundAlive") == true then
			table.insert(list, other)
		end
	end
	return list
end

local function humanoidOf(target: Player?): Humanoid?
	local character = target and target.Character
	return character and character:FindFirstChildOfClass("Humanoid")
end

local function watch(target: Player?)
	watching = target
	local subject = humanoidOf(target) or humanoidOf(player)
	if subject then
		workspace.CurrentCamera.CameraSubject = subject
	end
end

function Rounds:Cycle(step: number)
	local list = aliveOthers()
	if #list == 0 then
		watch(nil)
		return
	end
	local index = table.find(list, watching) or 0
	watch(list[(index - 1 + step) % #list + 1])
end

local function clock(seconds: number): string
	seconds = math.ceil(seconds)
	return string.format("%d:%02d", seconds // 60, seconds % 60)
end

local function statusText(): string
	local phase = Rounds:GetPhase()
	if phase == "Waiting" then
		return string.format("%s (%d/%d)", PHASE_TEXT.Waiting, #Players:GetPlayers(), state:GetAttribute("MinPlayers") or 2)
	elseif phase == "Playing" then
		return string.format("%s  %s", state:GetAttribute("Mode") or "Round", clock(Rounds:TimeLeft()))
	elseif phase == "Intermission" then
		return PHASE_TEXT.Intermission .. "  " .. clock(Rounds:TimeLeft())
	end
	return PHASE_TEXT[phase] or phase
end

local function new(class: string, props, parent: Instance?)
	local instance = Instance.new(class)
	for key, value in props do
		(instance :: any)[key] = value
	end
	instance.Parent = parent
	return instance
end

local function panel(props, parent)
	local frame = new("Frame", props, parent)
	frame.BackgroundColor3 = Color3.fromRGB(20, 22, 30)
	frame.BackgroundTransparency = 0.25
	new("UICorner", { CornerRadius = UDim.new(0.2, 0) }, frame)
	return frame
end

local function label(text: string, props, parent)
	local base = { Text = text, BackgroundTransparency = 1, TextColor3 = Color3.new(1, 1, 1), TextScaled = true, Font = Enum.Font.GothamBold }
	for key, value in props do
		base[key] = value
	end
	return new("TextLabel", base, parent)
end

local function buildDefaultUI()
	local gui = new("ScreenGui", { Name = "KitRounds", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 5 }, player:WaitForChild("PlayerGui"))
	local status = panel({ Name = "Status", Size = UDim2.fromScale(0.3, 0.05), Position = UDim2.fromScale(0.5, 0.06), AnchorPoint = Vector2.new(0.5, 0) }, gui)
	local statusLabel = label("", { Size = UDim2.fromScale(0.94, 0.8), Position = UDim2.fromScale(0.03, 0.1) }, status)

	local voteRows = {}
	for i, kind in VOTE_KINDS do
		local row = new("Frame", { Name = kind .. "Vote", BackgroundTransparency = 1, Size = UDim2.fromScale(0.5, 0.045), Position = UDim2.fromScale(0.5, 0.06 + i * 0.055), AnchorPoint = Vector2.new(0.5, 0), Visible = false }, gui)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0.02, 0) }, row)
		voteRows[kind] = row
	end

	local spectate = panel({ Name = "Spectate", Size = UDim2.fromScale(0.3, 0.06), Position = UDim2.fromScale(0.5, 0.82), AnchorPoint = Vector2.new(0.5, 0), Visible = false }, gui)
	local spectateName = label("", { Size = UDim2.fromScale(0.6, 0.8), Position = UDim2.fromScale(0.2, 0.1) }, spectate)
	for _, side in { { "<", 0, -1 }, { ">", 0.82, 1 } } do
		local button = new("TextButton", { Text = side[1], Size = UDim2.fromScale(0.16, 0.8), Position = UDim2.fromScale(side[2] + 0.01, 0.1), BackgroundColor3 = Color3.fromRGB(60, 66, 90), TextColor3 = Color3.new(1, 1, 1), TextScaled = true, Font = Enum.Font.GothamBold }, spectate)
		new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, button)
		button.Activated:Connect(function()
			Rounds:Cycle(side[3])
		end)
	end

	local function refreshVotes()
		for _, kind in VOTE_KINDS do
			local row = voteRows[kind]
			local list, counts, labels = Rounds:Options(kind)
			for _, child in row:GetChildren() do
				if child:IsA("TextButton") then
					child:Destroy()
				end
			end
			row.Visible = #list > 0 and Rounds:GetPhase() == "Intermission"
			for _, option in list do
				local button = new("TextButton", { Name = option, Text = string.format("%s (%d)", labels[option] or option, counts[option] or 0), Size = UDim2.fromScale(1 / math.max(#list, 3) - 0.02, 1), BackgroundColor3 = Color3.fromRGB(45, 110, 200), TextColor3 = Color3.new(1, 1, 1), TextScaled = true, Font = Enum.Font.GothamBold }, row)
				new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, button)
				button.Activated:Connect(function()
					Rounds:Vote(kind, option)
				end)
			end
		end
	end
	for _, kind in VOTE_KINDS do
		state:GetAttributeChangedSignal(kind .. "Votes"):Connect(refreshVotes)
	end
	Rounds.Changed:Connect(refreshVotes)
	refreshVotes()

	task.spawn(function()
		while gui.Parent do
			statusLabel.Text = statusText()
			status.Visible = statusLabel.Text ~= ""
			spectate.Visible = Rounds:IsSpectating() and watching ~= nil
			spectateName.Text = if watching then watching.DisplayName else ""
			task.wait(0.2)
		end
	end)
end

local function onPhase()
	local phase = Rounds:GetPhase()
	if Rounds:IsSpectating() then
		if not watching or watching:GetAttribute("RoundAlive") ~= true then
			Rounds:Cycle(1)
		end
	elseif watching then
		watch(nil)
	end
	changedEvent:Fire(phase)
end

function Rounds:Start()
	if not Cfg.Enabled then
		return
	end
	state = ReplicatedStorage:WaitForChild("RoundState", 30)
	if not state then
		warn("[Rounds] ReplicatedStorage.RoundState missing (server Rounds service not running)")
		return
	end
	state:GetAttributeChangedSignal("Phase"):Connect(onPhase)
	player:GetAttributeChangedSignal("RoundAlive"):Connect(onPhase)
	task.spawn(function()
		while true do
			task.wait(0.5)
			if Rounds:IsSpectating() and (not watching or watching:GetAttribute("RoundAlive") ~= true) then
				Rounds:Cycle(1)
			end
		end
	end)
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or not Rounds:IsSpectating() then
			return
		end
		if input.KeyCode == Enum.KeyCode.Left then
			Rounds:Cycle(-1)
		elseif input.KeyCode == Enum.KeyCode.Right then
			Rounds:Cycle(1)
		end
	end)
	RemoteBank.RoundResult.OnClientEvent:Connect(function(summary)
		resultEvent:Fire(summary)
		if Cfg.DefaultUI and type(summary) == "table" then
			local text = if #summary.Winners > 0 then "Winner: " .. table.concat(summary.Winners, ", ") else "No winner"
			Hud:Notify(text, Color3.fromRGB(255, 220, 90))
		end
	end)
	if Cfg.DefaultUI then
		buildDefaultUI()
	end
	onPhase()
end

return Rounds
```
