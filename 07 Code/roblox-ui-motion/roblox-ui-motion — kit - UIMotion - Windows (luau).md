---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Windows.luau"
lines: 221
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Windows.luau` (2026-12-06, 62ff3a5, 221 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Windows — окна по ИМЕНИ, без путей через "/".

	Как находится окно по имени (первое совпадение):
	  1) Windows.Register(name, frame, options)          — явно из кода
	  2) Windows.Alias(name, "OtherName")                — старое имя -> новое
	  3) GuiObject с атрибутом UIWindow = name в PlayerGui (ставит UIKit.Panel)
	  4) прямой ребёнок любого ScreenGui в PlayerGui с таким именем

	options (Register или атрибуты на самом окне WindowGroup / WindowStyle):
	  Group = "Main"   в группе открыто одно окно (новое закрывает старое); "None" — без группы
	  Style = "Pop"    Pop (масштаб с перелётом) | Rise (выезжает снизу + pop) |
	                   Fade (CanvasGroup) | None (просто Visible)

	Windows.Open(name, options?) / Close(name) / Toggle(name, force?) / CloseAll(group?) / IsOpen(name)
	Windows.Get(name) -> GuiObject?            Windows.SetOpen(frame, open) — то же для объекта
	Windows.Opened / Windows.Closed — события (name, frame).
	Пока окно закрыто, его лучи / вращение моделей не тратят кадры (Effects смотрит видимость).
]]
local Players = game:GetService("Players")

local Tween = require(script.Parent.Tween)

local Windows = {}

local openedEvent = Instance.new("BindableEvent")
local closedEvent = Instance.new("BindableEvent")
Windows.Opened = openedEvent.Event
Windows.Closed = closedEvent.Event

local registry = {} -- [name] = { Frame, Group, Style }
local aliases = {} -- [alias] = name
local byFrame = setmetatable({}, { __mode = "k" }) -- [frame] = entry
local openInGroup = {} -- [group] = entry
local basePositions = setmetatable({}, { __mode = "k" })

local OPEN_POP = { Time = 0.34, Style = Enum.EasingStyle.Back }
local CLOSE_POP = { Time = 0.16, Style = Enum.EasingStyle.Quad, Direction = Enum.EasingDirection.In }

local function PlayerGui(): Instance?
	local player = Players.LocalPlayer
	return player and player:FindFirstChild("PlayerGui")
end

local function MakeEntry(name: string, frame: GuiObject, options)
	options = options or {}
	local entry = byFrame[frame]
	if not entry then
		entry = { Name = name, Frame = frame, Open = frame.Visible }
		byFrame[frame] = entry
	end
	entry.Group = options.Group or frame:GetAttribute("WindowGroup") or entry.Group or "Main"
	entry.Style = options.Style or frame:GetAttribute("WindowStyle") or entry.Style or "Pop"
	-- В группу окно попадает только через Open: уже видимые штуки вроде HUD не закроются.
	return entry
end

function Windows.Register(name: string, frame: GuiObject, options)
	local entry = MakeEntry(name, frame, options)
	registry[name] = entry
	return entry
end

function Windows.Alias(alias: string, name: string)
	aliases[alias] = name
end

local function Find(name: string): GuiObject?
	local root = PlayerGui()
	if not root then
		return nil
	end
	for _, object in root:GetDescendants() do
		if object:IsA("GuiObject") and object:GetAttribute("UIWindow") == name then
			return object
		end
	end
	for _, gui in root:GetChildren() do
		if gui:IsA("LayerCollector") then
			local child = gui:FindFirstChild(name)
			if child and child:IsA("GuiObject") then
				return child
			end
		end
	end
	return nil
end

local function Resolve(name: string)
	local real = aliases[name] or name
	local entry = registry[real]
	if entry and entry.Frame.Parent then
		return entry
	end
	local frame = Find(real)
	if frame then
		return Windows.Register(real, frame)
	end
	return nil
end

function Windows.Get(name: string): GuiObject?
	local entry = Resolve(name)
	return entry and entry.Frame
end

function Windows.IsOpen(name: string): boolean
	local entry = Resolve(name)
	return entry ~= nil and entry.Open
end

-- ── Анимации стилей ───────────────────────────────────────────────────────────────────
local function AnimateOpen(entry)
	local frame = entry.Frame
	frame.Visible = true
	if entry.Style == "Fade" and frame:IsA("CanvasGroup") then
		frame.GroupTransparency = 1
		Tween.Play(frame, { GroupTransparency = 0 }, "Smooth")
	elseif entry.Style == "Rise" then
		local base = basePositions[frame] or frame.Position
		basePositions[frame] = base
		frame.Position = base + UDim2.fromScale(0, 0.06)
		Tween.Play(frame, { Position = base }, OPEN_POP)
		Tween.Layer(frame, "Scale", "Open", 1, OPEN_POP, 0.85)
	elseif entry.Style ~= "None" then
		Tween.Layer(frame, "Scale", "Open", 1, OPEN_POP, 0)
	end
end

local function AnimateClose(entry)
	local frame = entry.Frame
	local function Hide()
		-- не прячем, если окно успели снова открыть
		if not entry.Open then
			frame.Visible = false
		end
	end
	if entry.Style == "Fade" and frame:IsA("CanvasGroup") then
		Tween.Play(frame, { GroupTransparency = 1 }, "Fade").Completed:Once(Hide)
	elseif entry.Style == "None" then
		Hide()
	else
		if entry.Style == "Rise" and basePositions[frame] then
			Tween.Play(frame, { Position = basePositions[frame] + UDim2.fromScale(0, 0.04) }, CLOSE_POP)
		end
		Tween.Layer(frame, "Scale", "Open", 0, CLOSE_POP, nil, Hide)
	end
end

local function SetEntryOpen(entry, open: boolean)
	if entry.Open == open and not (open and not entry.Frame.Visible) then
		return
	end
	entry.Open = open
	local group = entry.Group
	if open then
		if group ~= "None" then
			local current = openInGroup[group]
			if current and current ~= entry and current.Open then
				SetEntryOpen(current, false)
			end
			openInGroup[group] = entry
		end
		AnimateOpen(entry)
		openedEvent:Fire(entry.Name, entry.Frame)
	else
		if openInGroup[group] == entry then
			openInGroup[group] = nil
		end
		AnimateClose(entry)
		closedEvent:Fire(entry.Name, entry.Frame)
	end
end

function Windows.Open(name: string, options)
	local entry = Resolve(name)
	if not entry then
		warn("[UIMotion.Windows] Нет окна", name)
		return
	end
	if options then
		MakeEntry(entry.Name, entry.Frame, options)
	end
	SetEntryOpen(entry, true)
end

function Windows.Close(name: string)
	local entry = Resolve(name)
	if entry then
		SetEntryOpen(entry, false)
	end
end

-- force = nil -> переключить; true / false -> открыть / закрыть.
function Windows.Toggle(name: string, force: boolean?)
	local entry = Resolve(name)
	if not entry then
		warn("[UIMotion.Windows] Нет окна", name)
		return
	end
	local open = if force == nil then not entry.Open else force
	SetEntryOpen(entry, open)
end

-- Для объекта без имени (старый UIManager.SetOpenState).
function Windows.SetOpen(frame: GuiObject, open: boolean, options)
	local entry = byFrame[frame] or MakeEntry(frame.Name, frame, options or { Group = "None" })
	SetEntryOpen(entry, open)
end

function Windows.CloseAll(group: string?)
	for _, entry in byFrame do
		if entry.Open and entry.Group ~= "None" and (group == nil or entry.Group == group) then
			SetEntryOpen(entry, false)
		end
	end
end

return Windows
```
