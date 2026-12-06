---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/examples/BrickpopTestController.luau"
lines: 42
---
> Код из `rstudio-skills/roblox-ui-designer/kit/examples/BrickpopTestController.luau` (2026-12-06, 62ff3a5, 42 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
-- Test controller for the Brickpop practice frames (StarterPlayerScripts, LocalScript).
-- Keys 1/2/3 open Confirm / TrollPlayers / PlaytimeRewards; X, NO, YES close; hover/press via UIMotion.Buttons.
-- Setup in Studio before play: StarterGui.BrickpopTest.Enabled = true, windows Visible = false,
-- HoverStyle "Bounce,Tilt" on Close buttons and "Default,Punch" on the rest, Disabled = true on locked/claimed bars.
-- Verified 2026-11-16 in playtest: open pop 0.40 -> 1.10 -> 1.00, hover 1.06, hover+press 0.975, group closes the other window.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIMotion = require(ReplicatedStorage.Modules.UIMotion)
local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("BrickpopTest")
local WINDOWS = { "Confirm", "TrollPlayers", "PlaytimeRewards" }
for _, name in WINDOWS do
	local frame = gui:WaitForChild(name)
	UIMotion.Windows.Register(name, frame, { Group = "Main", Style = "Pop" })
	local close = frame:FindFirstChild("Close", true)
	if close then
		close.Activated:Connect(function()
			UIMotion.Close(name)
		end)
	else
		warn("[BrickpopTest] no Close in", name)
	end
end
local confirm = gui.Confirm.Body
confirm.No.Activated:Connect(function()
	UIMotion.Close("Confirm")
end)
confirm.Yes.Activated:Connect(function()
	task.delay(0.25, UIMotion.Close, "Confirm")
end)
UIMotion.Start()
UserInputService.InputBegan:Connect(function(input, processed)
	if processed then
		return
	end
	local index = ({ [Enum.KeyCode.One] = 1, [Enum.KeyCode.Two] = 2, [Enum.KeyCode.Three] = 3 })[input.KeyCode]
	if index then
		UIMotion.Toggle(WINDOWS[index])
	end
end)
task.delay(1, UIMotion.Open, "PlaytimeRewards")
```
