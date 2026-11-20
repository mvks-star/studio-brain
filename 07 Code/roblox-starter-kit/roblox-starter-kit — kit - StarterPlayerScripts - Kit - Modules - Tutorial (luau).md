---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Tutorial.luau"
lines: 343
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Tutorial.luau` (2026-11-20, 343 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Path = require(Kit:WaitForChild("Path"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
local Windows = require(script.Parent:WaitForChild("Windows"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local TYPE_SPEED = 0.03
local FADE = TweenInfo.new(0.4, Enum.EasingStyle.Exponential, Enum.EasingDirection.Out)

local Tutorial = {}

local player = Players.LocalPlayer
local steps = Config.Tutorial.Steps
local playerGui: PlayerGui
local screen: ScreenGui
local info: GuiObject
local infoText: TextLabel
local highlight: GuiObject
local arrow: GuiObject
local cleanup = {}
local running = 0
local textToken = 0

local function clear()
	for _, fn in cleanup do
		fn()
	end
	table.clear(cleanup)
end

local function fromSource(source: Instance?, name: string): GuiObject?
	local found = source and source:FindFirstChild(name)
	if found and found:IsA("GuiObject") then
		local copy = found:Clone()
		copy.Visible = false
		return copy
	end
	return nil
end

local function buildUi()
	screen = Instance.new("ScreenGui")
	screen.Name = "KitTutorial"
	screen.ResetOnSpawn = false
	screen.IgnoreGuiInset = true
	screen.DisplayOrder = 50
	local source = Path.Find(ReplicatedStorage, Config.Tutorial.UiFolder)

	info = fromSource(source, "Information")
	if not info then
		info = Instance.new("Frame")
		info.Size = UDim2.fromScale(0.5, 0.08)
		info.Position = UDim2.fromScale(0.5, 0.15)
		info.AnchorPoint = Vector2.new(0.5, 0.5)
		info.BackgroundColor3 = Color3.new(0, 0, 0)
		info.BackgroundTransparency = 0.4
		local label = Instance.new("TextLabel")
		label.Name = "Title"
		label.Size = UDim2.fromScale(0.95, 0.8)
		label.Position = UDim2.fromScale(0.5, 0.5)
		label.AnchorPoint = Vector2.new(0.5, 0.5)
		label.BackgroundTransparency = 1
		label.TextScaled = true
		label.TextColor3 = Color3.new(1, 1, 1)
		label.Parent = info
		info.Visible = false
	end
	infoText = info:FindFirstChild("Title", true)

	highlight = fromSource(source, "Highlight")
	if not highlight then
		highlight = Instance.new("Frame")
		highlight.BackgroundTransparency = 1
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = 4
		stroke.Color = Color3.fromRGB(255, 230, 80)
		stroke.Parent = highlight
		highlight.Visible = false
	end
	highlight.AnchorPoint = Vector2.new(0.5, 0.5)

	arrow = fromSource(source, "Arrow")
	if not arrow then
		local label = Instance.new("TextLabel")
		label.Text = "▼"
		label.TextScaled = true
		label.BackgroundTransparency = 1
		label.TextColor3 = Color3.fromRGB(255, 230, 80)
		label.Size = UDim2.fromOffset(48, 48)
		label.Visible = false
		arrow = label
	end
	arrow.AnchorPoint = Vector2.new(0.5, 1)

	info.Parent = screen
	highlight.Parent = screen
	arrow.Parent = screen
	for _, child in screen:GetDescendants() do
		if child:IsA("GuiObject") then
			child.Interactable = false
		end
	end
	screen.Parent = playerGui
end

local function say(text: string)
	textToken += 1
	local token = textToken
	info.Visible = true
	if info:IsA("CanvasGroup") then
		info.GroupTransparency = 1
		TweenService:Create(info, FADE, { GroupTransparency = 0 }):Play()
	end
	if not infoText then
		return
	end
	task.spawn(function()
		for i = 1, #text do
			if textToken ~= token then
				return
			end
			infoText.Text = string.sub(text, 1, i)
			task.wait(TYPE_SPEED)
		end
	end)
end

local function hideText()
	textToken += 1
	if info:IsA("CanvasGroup") then
		local tween = TweenService:Create(info, FADE, { GroupTransparency = 1 })
		tween:Play()
		tween.Completed:Once(function()
			info.Visible = false
		end)
	else
		info.Visible = false
	end
end

local function onScreen(target: GuiObject): boolean
	local node: Instance? = target
	while node and node:IsA("GuiObject") do
		if not node.Visible then
			return false
		end
		node = node.Parent
	end
	local layer = target:FindFirstAncestorWhichIsA("LayerCollector")
	return layer == nil or not layer:IsA("ScreenGui") or layer.Enabled
end

local function pointAt(target: GuiObject)
	local layer = target:FindFirstAncestorWhichIsA("ScreenGui")
	local connection = RunService.RenderStepped:Connect(function()
		local visible = onScreen(target)
		highlight.Visible = visible
		arrow.Visible = visible
		if not visible then
			return
		end
		local offset = if layer and not layer.IgnoreGuiInset then GuiService:GetGuiInset() else Vector2.zero
		local position = target.AbsolutePosition + offset
		local size = target.AbsoluteSize
		local center = position + size / 2
		local bob = math.sin(os.clock() * 6) * 6
		highlight.Position = UDim2.fromOffset(center.X, center.Y)
		highlight.Size = UDim2.fromOffset(size.X * 1.2 + 8, size.Y * 1.2 + 8)
		arrow.Position = UDim2.fromOffset(center.X, position.Y - 8 + bob)
	end)
	table.insert(cleanup, function()
		connection:Disconnect()
		highlight.Visible = false
		arrow.Visible = false
	end)
end

local function pointAtPart(part: BasePart)
	local assets = Path.Find(ReplicatedStorage, Config.Tutorial.AssetsFolder)
	local character = player.Character or player.CharacterAdded:Wait()
	local root = character:WaitForChild("HumanoidRootPart", 5)

	local beamTemplate = assets and assets:FindFirstChild("TutorialBeam")
	if root and beamTemplate and beamTemplate:IsA("Beam") then
		local from = Instance.new("Attachment")
		from.Name = "KitTutorialFrom"
		from.Parent = root
		local to = Instance.new("Attachment")
		to.Name = "KitTutorialTo"
		to.Parent = part
		local beam = beamTemplate:Clone()
		beam.Attachment0 = from
		beam.Attachment1 = to
		beam.Parent = part
		table.insert(cleanup, function()
			beam:Destroy()
			from:Destroy()
			to:Destroy()
		end)
	end

	local arrowTemplate = assets and assets:FindFirstChild("Arrow")
	local marker: BasePart
	if arrowTemplate and arrowTemplate:IsA("BasePart") then
		marker = arrowTemplate:Clone()
	else
		marker = Instance.new("Part")
		marker.Shape = Enum.PartType.Ball
		marker.Size = Vector3.new(2, 2, 2)
		marker.Material = Enum.Material.Neon
		marker.Color = Color3.fromRGB(255, 230, 80)
	end
	marker.Name = "KitTutorialMarker"
	marker.Anchored = true
	marker.CanCollide = false
	marker.CanQuery = false
	marker.CanTouch = false
	local base = marker.CFrame - marker.Position
	marker.Parent = workspace
	local connection = RunService.RenderStepped:Connect(function()
		local t = os.clock()
		local height = part.Size.Y / 2 + marker.Size.Y / 2 + 3 + math.sin(t * 3) * 0.6
		marker.CFrame = CFrame.new(part.Position + Vector3.new(0, height, 0)) * CFrame.Angles(0, t * 2, 0) * base
	end)
	table.insert(cleanup, function()
		connection:Disconnect()
		marker:Destroy()
	end)
end

local function finish()
	clear()
	running = 0
	Sfx:Play("Complete")
	say("Tutorial complete!")
	task.delay(2.5, hideText)
end

local function run(index: number)
	clear()
	running = index
	local step = steps[index]
	if not step then
		return
	end
	Sfx:Play("Step")
	say(step.Text or "")

	local sending = false
	local function done()
		if running ~= index or sending then
			return
		end
		sending = true
		local ok = RemoteBank.TutorialStep:InvokeServer(index)
		sending = false
		if not ok and running == index then
			warn("[Tutorial] Server refused step " .. index)
		end
	end

	if step.Type == "Text" then
		task.delay(step.Duration or 3, done)
	elseif step.Type == "Button" then
		local target = Path.FindTagged(playerGui, "TutorialTarget", step.Target)
		if not target then
			warn("[Tutorial] No GuiObject with TutorialTarget = " .. tostring(step.Target) .. ", skipping")
			done()
			return
		end
		pointAt(target)
		if target:IsA("GuiButton") then
			local connection = Path.OnPress(target, done)
			table.insert(cleanup, function()
				connection:Disconnect()
			end)
		end
	elseif step.Type == "Window" then
		local target = step.Target and Path.FindTagged(playerGui, "TutorialTarget", step.Target)
		if target then
			pointAt(target)
		end
		local connection = Windows.Changed:Connect(function(name, open)
			if name == step.Window and open then
				done()
			end
		end)
		table.insert(cleanup, function()
			connection:Disconnect()
		end)
	elseif step.Type == "Zone" then
		local part = Path.Find(workspace, step.Part)
		if not part or not part:IsA("BasePart") then
			warn("[Tutorial] Part workspace." .. tostring(step.Part) .. " not found, waiting")
			return
		end
		pointAtPart(part)
		task.spawn(function()
			while running == index do
				local character = player.Character
				local root = character and character:FindFirstChild("HumanoidRootPart")
				if root and (root.Position - part.Position).Magnitude <= (step.Radius or 8) then
					done()
				end
				task.wait(0.25)
			end
		end)
	end
end

function Tutorial:Restart(index: number?)
	run(index or 1)
end

function Tutorial:Start()
	playerGui = player:WaitForChild("PlayerGui")
	buildUi()
	task.wait(Config.Tutorial.StartDelay or 0)
	local started = false
	PlayerData:Watch("Tutorial", function(index)
		index = index or 1
		if index > #steps then
			if started then
				finish()
			end
			return
		end
		started = true
		if index ~= running then
			run(index)
		end
	end)
end

return Tutorial
```
