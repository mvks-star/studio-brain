---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/UIShine.luau"
lines: 134
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/UIShine.luau` (2026-11-20, 134 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Config"))
local Settings = require(script.Parent:WaitForChild("Settings"))

local TAG = "Shine"
local FIELDS = { "Preset", "Angle", "Width", "Transparency", "LoopDuration", "Delay", "Color", "Double" }

local UIShine = {}

local active: { [GuiObject]: Frame } = {}

local function options(target: GuiObject, overrides)
	local result = table.clone(Config.Shine)
	local presetName = (overrides and overrides.Preset) or target:GetAttribute("ShinePreset") or result.Preset
	local preset = Config.ShinePresets[presetName]
	if not preset then
		warn("[UIShine] Unknown preset " .. tostring(presetName))
		preset = Config.ShinePresets.Soft
	end
	for key, value in preset do
		result[key] = value
	end
	for _, field in FIELDS do
		local value = target:GetAttribute("Shine" .. field)
		if value ~= nil then
			result[field] = value
		end
	end
	for key, value in overrides or {} do
		result[key] = value
	end
	return result
end

local function sequence(o): NumberSequence
	local half = o.Width / 2
	local points = { NumberSequenceKeypoint.new(0, 1) }
	local centers = if o.Double then { 0.5 - o.Width * 1.6, 0.5 } else { 0.5 }
	for _, center in centers do
		table.insert(points, NumberSequenceKeypoint.new(math.max(center - half, 0.001), 1))
		table.insert(points, NumberSequenceKeypoint.new(center, o.Transparency))
		table.insert(points, NumberSequenceKeypoint.new(math.min(center + half, 0.999), 1))
	end
	table.insert(points, NumberSequenceKeypoint.new(1, 1))
	table.sort(points, function(a, b)
		return a.Time < b.Time
	end)
	return NumberSequence.new(points)
end

function UIShine.Apply(target: GuiObject, overrides): Frame?
	if active[target] then
		return active[target]
	end
	local o = options(target, overrides)

	local shine = Instance.new("Frame")
	shine.Name = "KitShine"
	shine.Size = UDim2.fromScale(1, 1)
	shine.BackgroundColor3 = o.Color
	shine.BackgroundTransparency = 0
	shine.BorderSizePixel = 0
	shine.Active = false
	shine.ZIndex = target.ZIndex + 10
	local corner = target:FindFirstChildOfClass("UICorner")
	if corner then
		corner:Clone().Parent = shine
	end

	local gradient = Instance.new("UIGradient")
	gradient.Rotation = o.Angle
	gradient.Transparency = sequence(o)
	local angle = math.rad(o.Angle)
	local direction = Vector2.new(math.cos(angle), math.sin(angle))
	gradient.Offset = direction * -1.5
	gradient.Parent = shine

	shine.Visible = Settings:Get("Shine")
	shine.Parent = target
	active[target] = shine

	task.spawn(function()
		local sweep = TweenInfo.new(o.LoopDuration, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		while shine.Parent do
			gradient.Offset = direction * -1.5
			local tween = TweenService:Create(gradient, sweep, { Offset = direction * 1.5 })
			tween:Play()
			tween.Completed:Wait()
			task.wait(o.Delay)
		end
	end)
	return shine
end

function UIShine.Remove(target: GuiObject)
	local shine = active[target]
	if shine then
		shine:Destroy()
		active[target] = nil
	end
end

local function onTagged(instance: Instance)
	if instance:IsA("GuiObject") then
		UIShine.Apply(instance)
	end
end

function UIShine:Start()
	for _, instance in CollectionService:GetTagged(TAG) do
		onTagged(instance)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(onTagged)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(instance)
		UIShine.Remove(instance)
	end)
	Settings:OnChanged(function(id, value)
		if id ~= "Shine" then
			return
		end
		for target, shine in active do
			if shine.Parent then
				shine.Visible = value
			else
				active[target] = nil
			end
		end
	end)
end

return UIShine
```
