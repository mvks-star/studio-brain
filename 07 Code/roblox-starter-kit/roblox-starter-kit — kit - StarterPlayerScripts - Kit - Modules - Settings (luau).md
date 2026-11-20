---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Settings.luau"
lines: 138
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Settings.luau` (2026-11-20, 138 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Path = require(Kit:WaitForChild("Path"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local Settings = {}

local values: { [string]: boolean } = {}
local callbacks = {}
local rows: { [string]: Frame } = {}

local function default(id: string): boolean
	for _, setting in Config.Settings do
		if setting.Id == id then
			return setting.Default
		end
	end
	return true
end

local function refreshRow(id: string)
	local row = rows[id]
	if not row or not row.Parent then
		return
	end
	local on = row:FindFirstChild("OnBtn", true)
	local off = row:FindFirstChild("OffBtn", true)
	if on then
		on.Visible = values[id] == true
	end
	if off then
		off.Visible = values[id] ~= true
	end
end

local function apply(id: string, value: boolean)
	values[id] = value
	if id == "Music" then
		Sfx:SetEnabled("Music", value)
	elseif id == "Sounds" then
		Sfx:SetEnabled("SFX", value)
	end
	refreshRow(id)
	for _, callback in callbacks do
		task.spawn(callback, id, value)
	end
end

function Settings:Get(id: string): boolean
	if values[id] == nil then
		return default(id)
	end
	return values[id]
end

function Settings:Set(id: string, value: boolean)
	apply(id, value)
	local ok = RemoteBank.SetSetting:InvokeServer(id, value)
	if not ok then
		warn("[Settings] Server refused " .. id)
	end
end

function Settings:OnChanged(callback: (id: string, value: boolean) -> ())
	table.insert(callbacks, callback)
end

local function build(window: GuiObject)
	if window:GetAttribute("KitSettingsBuilt") then
		return
	end
	local list = window:FindFirstChildWhichIsA("ScrollingFrame", true)
	local template = list and list:FindFirstChild("ToggleTemplate")
	if not template then
		warn("[Settings] " .. window.Name .. " has no ScrollingFrame.ToggleTemplate")
		return
	end
	window:SetAttribute("KitSettingsBuilt", true)
	local order = template.LayoutOrder
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") and child.Name ~= "TogglesTitle" and child.Name ~= "Padding" then
			child.Visible = false
		end
	end
	for index, setting in Config.Settings do
		local row = template:Clone()
		row.Name = setting.Id
		row.Visible = true
		row.LayoutOrder = order + index
		local label = row:FindFirstChild("SettingName", true)
		if label then
			label.Text = setting.Name
		end
		for _, name in { "OnBtn", "OffBtn" } do
			local button = row:FindFirstChild(name, true)
			if button and button:IsA("GuiButton") then
				Path.OnPress(button, function()
					Settings:Set(setting.Id, not Settings:Get(setting.Id))
				end)
			end
		end
		row.Parent = list
		rows[setting.Id] = row
		refreshRow(setting.Id)
	end
end

function Settings:Start()
	for _, setting in Config.Settings do
		PlayerData:Watch({ "Settings", setting.Id }, function(value)
			if value == nil then
				value = setting.Default
			end
			if values[setting.Id] ~= value then
				apply(setting.Id, value)
			end
		end)
	end

	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, child in playerGui:GetDescendants() do
		if child.Name == Config.SettingsWindow and child:IsA("GuiObject") then
			build(child)
		end
	end
	playerGui.DescendantAdded:Connect(function(child)
		if child.Name == Config.SettingsWindow and child:IsA("GuiObject") then
			task.defer(build, child)
		end
	end)
end

return Settings
```
