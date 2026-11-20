---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Windows.luau"
lines: 112
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Windows.luau` (2026-11-20, 112 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Path = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Path"))

local Windows = {}

local POP = TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local playerGui: PlayerGui
local opened: { [GuiObject]: boolean } = {}
local changed = Instance.new("BindableEvent")

Windows.Changed = changed.Event

function Windows:Get(name: string): GuiObject?
	for _, child in playerGui:GetDescendants() do
		if child.Name == name and child:IsA("GuiObject") then
			return child
		end
	end
	return nil
end

function Windows:IsOpen(name: string): boolean
	local frame = self:Get(name)
	return frame ~= nil and frame.Visible
end

local function pop(frame: GuiObject)
	local scale = frame:FindFirstChild("KitScale") or Instance.new("UIScale")
	scale.Name = "KitScale"
	scale.Parent = frame
	scale.Scale = 0.85
	TweenService:Create(scale, POP, { Scale = 1 }):Play()
end

local function close(frame: GuiObject)
	frame.Visible = false
	opened[frame] = nil
	changed:Fire(frame.Name, false)
end

function Windows:Open(name: string)
	local frame = self:Get(name)
	if not frame then
		warn("[Windows] No window named " .. name)
		return
	end
	for other in opened do
		if other ~= frame then
			close(other)
		end
	end
	frame.Visible = true
	opened[frame] = true
	pop(frame)
	changed:Fire(name, true)
end

function Windows:Close(name: string)
	local frame = self:Get(name)
	if frame then
		close(frame)
	end
end

function Windows:Toggle(name: string)
	if self:IsOpen(name) then
		self:Close(name)
	else
		self:Open(name)
	end
end

local function bind(button: Instance)
	if not button:IsA("GuiButton") or button:GetAttribute("KitWindowBound") then
		return
	end
	local target = button:GetAttribute("OpenWindow")
	if target then
		button:SetAttribute("KitWindowBound", true)
		Path.OnPress(button, function()
			Windows:Toggle(target)
		end)
	elseif button.Name == "CloseBtn" or button.Name == "CloseButton" then
		button:SetAttribute("KitWindowBound", true)
		Path.OnPress(button, function()
			local node = button.Parent
			while node and not opened[node] do
				node = node.Parent
			end
			if node then
				close(node)
			end
		end)
	end
end

function Windows:Init()
	playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
end

function Windows:Start()
	for _, child in playerGui:GetDescendants() do
		bind(child)
	end
	playerGui.DescendantAdded:Connect(bind)
end

return Windows
```
