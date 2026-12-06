---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-build-fx/kit/BuildTestClient.luau"
lines: 58
---
> Код из `rstudio-skills/roblox-build-fx/kit/BuildTestClient.luau` (2026-12-06, 62ff3a5, 58 строк). Карточка: [[roblox-build-fx]] · Репозиторий: [[rstudio-skills]]

```lua
-- TEST ONLY: step on a pad in Workspace.BuildTest -> builds a local copy of
-- ReplicatedStorage.BuildTestModel at the pad's Spot attribute with the pad's Style / Finish / Order attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Assembler = require(ReplicatedStorage:WaitForChild("Assembler"))
local source = ReplicatedStorage:WaitForChild("BuildTestModel")
local folder = workspace:WaitForChild("BuildTest")
local player = Players.LocalPlayer

local busy = {}
local builds = {}

local function onPad(pad)
	pad.Touched:Connect(function(hit)
		local character = player.Character
		if busy[pad] or not character or not hit:IsDescendantOf(character) then
			return
		end
		busy[pad] = true
		if builds[pad] then
			builds[pad]:Destroy()
		end
		local spot = pad:GetAttribute("Spot")
		local model = source:Clone()
		model:PivotTo(spot or pad.CFrame)
		model.Parent = folder
		builds[pad] = model

		local finish = {}
		for name in string.gmatch(pad:GetAttribute("Finish") or "", "[^,%s]+") do
			table.insert(finish, name)
		end
		Assembler.Build(model, {
			Style = pad:GetAttribute("Style"),
			Order = pad:GetAttribute("Order"),
			Finish = finish,
			OnDone = function()
				task.wait(0.5)
				busy[pad] = false
			end,
		})
	end)
end

-- pads stream in and out (StreamingEnabled)
local hooked = {}
local function hook(pad)
	if pad:IsA("BasePart") and not hooked[pad] then
		hooked[pad] = true
		onPad(pad)
	end
end
folder.ChildAdded:Connect(hook)
for _, pad in ipairs(folder:GetChildren()) do
	hook(pad)
end
```
