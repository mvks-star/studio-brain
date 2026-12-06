---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Layout.luau"
lines: 100
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Layout.luau` (2026-12-06, 62ff3a5, 100 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Layout — служебная разметка.

	  Layout.AutoFit(scroll, opts?)   CanvasSize ScrollingFrame'а всегда ровно по содержимому:
	      UIListLayout / UIGridLayout (AbsoluteContentSize) + UIPadding + запас. Пересчитывается при
	      добавлении/удалении элементов и при смене размера окна (телефон <-> ПК).
	      Margin = 4   px запаса в конце
	      Axis = "Y"   "Y" — вертикальный список, "X" — горизонтальная лента
	      Возвращает функцию отключения.
	  Layout.AutoFitPaths(gui, paths, opts?)   ждёт и подключает каждый путь:
	      Layout.AutoFitPaths(playerGui.Main, { { "ShopFrame", "Scroll" }, { "Inventory", "Body", "List" } })
	  Атрибут AutoFit = true (или число = Margin) на ScrollingFrame — подключается сам после UIMotion.Start().
]]
local Layout = {}

function Layout.AutoFit(scroll: ScrollingFrame, opts: { [string]: any }?): () -> ()
	local o = opts or {}
	local layout = scroll:FindFirstChildWhichIsA("UIGridStyleLayout")
	if not layout then
		return function() end
	end
	local margin = o.Margin or 4
	local horizontal = o.Axis == "X"
	scroll.AutomaticCanvasSize = if horizontal then Enum.AutomaticSize.X else Enum.AutomaticSize.Y

	local function Update()
		local pad = scroll:FindFirstChildWhichIsA("UIPadding")
		local extra = 0
		if pad then
			if horizontal then
				local w = scroll.AbsoluteSize.X
				extra = pad.PaddingLeft.Scale * w + pad.PaddingLeft.Offset + pad.PaddingRight.Scale * w + pad.PaddingRight.Offset
			else
				local h = scroll.AbsoluteSize.Y
				extra = pad.PaddingTop.Scale * h + pad.PaddingTop.Offset + pad.PaddingBottom.Scale * h + pad.PaddingBottom.Offset
			end
		end
		local content = if horizontal then layout.AbsoluteContentSize.X else layout.AbsoluteContentSize.Y
		local size = math.ceil(content + extra + margin)
		local canvas = if horizontal then UDim2.fromOffset(size, 0) else UDim2.fromOffset(0, size)
		if scroll.CanvasSize ~= canvas then
			scroll.CanvasSize = canvas
		end
	end

	local connections = {
		layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(Update),
		scroll:GetPropertyChangedSignal("AbsoluteSize"):Connect(Update),
	}
	Update()
	return function()
		for _, connection in connections do
			connection:Disconnect()
		end
	end
end

function Layout.AutoFitPaths(gui: Instance, paths: { { string } }, opts: { [string]: any }?)
	for _, path in paths do
		task.spawn(function()
			local node: Instance? = gui
			for _, name in path do
				node = node and node:WaitForChild(name, 30)
			end
			if node and node:IsA("ScrollingFrame") then
				Layout.AutoFit(node, opts)
			end
		end)
	end
end

local watched = setmetatable({}, { __mode = "k" })

local function Track(object: Instance)
	if not object:IsA("ScrollingFrame") or watched[object] then
		return
	end
	local value = object:GetAttribute("AutoFit")
	if not value then
		return
	end
	watched[object] = true
	Layout.AutoFit(object, { Margin = if type(value) == "number" then value else nil })
end

function Layout.Watch(root: Instance)
	for _, object in root:GetDescendants() do
		Track(object)
	end
	root.DescendantAdded:Connect(function(object)
		task.defer(Track, object)
	end)
end

function Layout.WatchPlayerGui()
	Layout.Watch(game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui"))
end

return Layout
```
