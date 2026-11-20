---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/Path.luau"
lines: 41
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/Path.luau` (2026-11-20, 41 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Path = {}

function Path.Find(root: Instance, path: string?): Instance?
	if not path or path == "" then
		return root
	end
	local node = root
	for name in string.gmatch(path, "[^%.]+") do
		node = node and node:FindFirstChild(name)
	end
	return node
end

function Path.Wait(root: Instance, path: string?, timeout: number?): Instance?
	if not path or path == "" then
		return root
	end
	local node = root
	for name in string.gmatch(path, "[^%.]+") do
		node = node and node:WaitForChild(name, timeout or 10)
	end
	return node
end

function Path.FindTagged(root: Instance, attribute: string, value: any): GuiObject?
	for _, child in root:GetDescendants() do
		if child:IsA("GuiObject") and child:GetAttribute(attribute) == value then
			return child
		end
	end
	return nil
end

function Path.OnPress(button: GuiButton, callback: () -> ()): RBXScriptConnection
	if button.Active then
		return button.Activated:Connect(callback)
	end
	return button.MouseButton1Click:Connect(callback)
end

return Path
```
