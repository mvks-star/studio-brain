---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Sfx.luau"
lines: 127
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Sfx.luau` (2026-11-20, 127 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Config = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Config"))
local Path = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Path"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local Sfx = {}

local groups: { [string]: SoundGroup } = {}
local combos: { [string]: { Count: number, Last: number } } = {}
local music: Sound?

local function group(name: string, volume: number): SoundGroup
	local found = SoundService:FindFirstChild(name)
	local soundGroup = if found and found:IsA("SoundGroup") then found else Instance.new("SoundGroup")
	soundGroup.Name = name
	soundGroup.Volume = volume
	soundGroup.Parent = SoundService
	return soundGroup
end

function Sfx:Play(name: string, pitch: number?)
	local info = Config.Sounds[name]
	if not info or not info.Id or info.Id == "" then
		return
	end
	local sound = Instance.new("Sound")
	sound.SoundId = info.Id
	sound.Volume = info.Volume or 0.5
	sound.PlaybackSpeed = pitch or 1
	sound.SoundGroup = groups.SFX
	sound.Parent = SoundService
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	sound:Play()
	task.delay(10, function()
		if sound.Parent then
			sound:Destroy()
		end
	end)
end

function Sfx:Combo(name: string)
	local now = os.clock()
	local combo = combos[name] or { Count = 0, Last = 0 }
	if now - combo.Last > Config.Combo.Window then
		combo.Count = 0
	end
	combo.Count = math.min(combo.Count + 1, Config.Combo.Max + 1)
	combo.Last = now
	combos[name] = combo
	self:Play(name, 2 ^ ((combo.Count - 1) * Config.Combo.Step / 12))
end

function Sfx:GetComboCount(name: string): number
	local combo = combos[name]
	if not combo or os.clock() - combo.Last > Config.Combo.Window then
		return 0
	end
	return combo.Count
end

function Sfx:SetEnabled(groupName: string, enabled: boolean)
	local soundGroup = groups[groupName]
	if soundGroup then
		soundGroup.Volume = if enabled then 1 else 0
	end
end

local function playMusic()
	if #Config.Music == 0 then
		return
	end
	local index = 0
	music = Instance.new("Sound")
	music.Name = "KitMusic"
	music.SoundGroup = groups.Music
	music.Parent = SoundService
	local function nextTrack()
		index = index % #Config.Music + 1
		local track = Config.Music[index]
		music.SoundId = track.Id
		music.Volume = track.Volume or 0.3
		music:Play()
	end
	music.Ended:Connect(nextTrack)
	nextTrack()
end

local function bindClick(button: Instance)
	if not button:IsA("GuiButton") or button:GetAttribute("NoClick") or button:GetAttribute("KitClickBound") then
		return
	end
	button:SetAttribute("KitClickBound", true)
	Path.OnPress(button, function()
		Sfx:Play("Click")
	end)
end

function Sfx:Init()
	groups.SFX = group("SFX", 1)
	groups.Music = group("Music", 1)
end

function Sfx:Start()
	playMusic()
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, child in playerGui:GetDescendants() do
		bindClick(child)
	end
	playerGui.DescendantAdded:Connect(bindClick)

	for id in Config.Currencies do
		local last = nil
		PlayerData:Watch({ "Currencies", id }, function(value)
			if last and value and value > last then
				Sfx:Combo("Coin")
			end
			last = value
		end)
	end
end

return Sfx
```
