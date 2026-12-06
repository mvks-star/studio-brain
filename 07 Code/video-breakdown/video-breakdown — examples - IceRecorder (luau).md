---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/examples/IceRecorder.luau"
lines: 87
---
> Код из `rstudio-skills/video-breakdown/examples/IceRecorder.luau` (2026-12-06, 62ff3a5, 87 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TIMES = { 0.433, 0.566, 0.666, 0.8, 1.1, 1.5, 2.0 }
local ORIGIN = Vector3.new(200, 8, 200)
local VIEW = CFrame.lookAt(Vector3.new(200, 14.31, 209.25), Vector3.new(200, 10.0, 200.22))

local function prepare()
	local player = Players.LocalPlayer
	local char = player.Character or player.CharacterAdded:Wait()
	local root = char:WaitForChild("HumanoidRootPart")
	root.Anchored = true
	root.CFrame = CFrame.new(0, 60, -900)
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, false)
	for _, g in player.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") then
			g.Enabled = false
		end
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "__Sync"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 1000
	gui.ResetOnSpawn = false
	local black = Instance.new("Frame")
	black.Size = UDim2.fromScale(1, 1)
	black.BackgroundColor3 = Color3.new(0, 0, 0)
	black.BorderSizePixel = 0
	black.Parent = gui
	gui.Parent = player.PlayerGui
	local cam = workspace.CurrentCamera
	RunService:BindToRenderStep("__PinCam", Enum.RenderPriority.Camera.Value + 1, function()
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfView = 70
		cam.CFrame = VIEW
	end)
	return black
end

return function(overrides)
	if overrides == "prepare" then
		prepare()
		local warm = require(ReplicatedStorage.IceSlam).new(ORIGIN, { seed = 1 })
		for _, t in TIMES do
			warm:Render(t)
			task.wait(0.3)
		end
		warm:Destroy()
		task.wait(0.5)
		return "prepared"
	end
	local IceSlam = require(ReplicatedStorage.IceSlam)
	for key, value in overrides or {} do
		IceSlam.Shape[key] = value
	end
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("__Sync")
	local black = if gui then gui.Frame else prepare()
	local function show(sec)
		black.Visible = false
		task.wait(sec)
		black.Visible = true
		task.wait(0.2)
	end
	black.Visible = true
	task.wait(0.4)
	show(0.4)
	local fx = IceSlam.new(ORIGIN, { seed = 1 })
	for _, t in TIMES do
		fx:Render(t)
		show(0.4)
	end
	fx:Destroy()
	local live = IceSlam.new(ORIGIN, { seed = 1 })
	black.Visible = false
	local t0 = os.clock()
	while os.clock() - t0 < 3 do
		live:Render(os.clock() - t0)
		RunService.RenderStepped:Wait()
	end
	live:Destroy()
	black.Visible = true
	task.wait(0.3)
	return "done"
end
```
