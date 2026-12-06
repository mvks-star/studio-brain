---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/examples/IceSlamClick.client.luau"
lines: 35
---
> Код из `rstudio-skills/video-breakdown/examples/IceSlamClick.client.luau` (2026-12-06, 62ff3a5, 35 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local IceSlam = require(ReplicatedStorage:WaitForChild("IceSlamVFX"))

local COOLDOWN = 0.25
local player = Players.LocalPlayer
local last = 0

UserInputService.InputBegan:Connect(function(input, processed)
	if processed then
		return
	end
	if input.UserInputType ~= Enum.UserInputType.MouseButton1 and input.UserInputType ~= Enum.UserInputType.Touch then
		return
	end
	if os.clock() - last < COOLDOWN then
		return
	end
	local ray = workspace.CurrentCamera:ScreenPointToRay(input.Position.X, input.Position.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character, workspace:FindFirstChild("IceSlamVFX") }
	local result = workspace:Raycast(ray.Origin, ray.Direction * 1000, params)
	if not result then
		return
	end
	last = os.clock()
	local ok, err = pcall(IceSlam.Play, result.Position)
	if not ok then
		warn("[IceSlamClick] " .. tostring(err))
	end
end)
```
