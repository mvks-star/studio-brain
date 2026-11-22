---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-22
source: "rstudio-skills/roblox-ui-designer/kit/UIKit.luau"
lines: 2123
---
> Код из `rstudio-skills/roblox-ui-designer/kit/UIKit.luau` (2026-11-22, 2123 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIKit — "Studs" style UI builder + runtime helpers for Roblox.
	Part of the roblox-ui-designer skill: repo file roblox-ui-designer/kit/UIKit.luau, installed
	copy in ~/.claude/skills/roblox-ui-designer/kit/. Runnable screens: reference/recipes/.

	Two halves:
	  BUILD   (used from Studio via execute_luau, or at runtime if needed)
	          components: Panel / Button / Text / FancyText / Sticker / Card / ScrollGrid / TabBar /
	          Inset / Surface / Pill / Badge / Sunray / Dimmer / ListRow / StatRow / AvatarRow /
	          ProgressBar / HUDTile / BoostIcon / Toast
	          helpers: new / Gradient / Stroke / Bevel / Studs / Corner / Shadow / Decor / Ramp /
	          Sequence / OutlineColor / Font / Asset / FitClip / TileStuds / WithVisible / StripShadows
	          UIKit.FinalizeStuds(window)  -- run once the window has an AbsoluteSize
	  SETTERS (used by LocalScripts)
	          UIKit.SetColor / SetEnabled / SetTabSelected / ApplyRarity / SetLocked / SetEquipped / SetProgress
	  Motion (hover, pop, spin, confetti, number counters...) lives in UIMotion, not here.

	COLOURS: every Color/Gradient field accepts a "colour spec":
	  "Primary"            theme role (Primary, Danger, Secondary, Tertiary, Info, Premium,
	                       Upgrade, Disabled, Header, Empty) -> resolved through UIKit.Theme.Roles
	  "Green" / "Epic"     palette name (UIKit.Colors) or rarity name
	  "#5BD62A" / Color3   ONE base colour -> auto 3-stop ramp (light top, base, dark bottom)
	  {Base="#5BD62A", Light=0.4, Dark=0.3}   ramp with custom strength
	  {"#a", "#b", "#c"}   explicit stops, evenly spaced
	  {{0,"#a"},{0.35,"#b"},{1,"#c"}}   positioned stops
	  {Flat="#hex"}        no gradient
	  ColorSequence        used as is
	Themes: UIKit.SetTheme("Studs" | "Bright" | library name (ModuleScript in a Folder "Themes" under this ModuleScript) | customTable) BEFORE building; new ones via UIKit.DefineTheme(name, base, overrides).
	UIKit.RegisterColors{ MyGreen = {...} } adds named gradients.

	Install: in a game, ReplicatedStorage.Modules.UIKit (ModuleScript); for a throwaway test build any
	ModuleScript works (e.g. game.CoreGui.UIKit). In edit mode require a CLONE so source edits are
	picked up: local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())

	All sizes are Scale-based. Strokes use StrokeSizingMode.ScaledSize, so thickness is a
	fraction of the element's size and the whole window scales cleanly on any screen.
]]

local UIKit = {}

-- ════════════════════════════════════════════════════════════════════════════
-- TOKENS
-- ════════════════════════════════════════════════════════════════════════════

local FAMILY = "rbxasset://fonts/families/GothamSSm.json"
UIKit.Fonts = {
	Heavy = Font.new(FAMILY, Enum.FontWeight.Heavy), -- titles, buttons, names
	ExtraBold = Font.new(FAMILY, Enum.FontWeight.ExtraBold), -- secondary labels, rarity, inputs
	Bold = Font.new(FAMILY, Enum.FontWeight.Bold), -- body / descriptions
	Medium = Font.new(FAMILY, Enum.FontWeight.Medium),
}

UIKit.Assets = {
	Studs = "rbxassetid://82443028083298", -- stud pattern overlay (on every coloured surface)
	Slash = "rbxassetid://112589768271794", -- glossy diagonal slash in the header, top-left
	Shine = "rbxassetid://118158003530604", -- sparkle burst behind item icons on cards
	Sunray = "rbxassetid://116499879226954", -- rotating rays behind rewards
	SunraySoft = "rbxassetid://138697200333310",
	Trash = "rbxassetid://72452476105638",
	Search = "rbxassetid://78436755454675",
	Chevron = "rbxassetid://95495811511188",
	Placeholder = "rbxassetid://95347905813717", -- template item icon
	Lock = "rbxassetid://127840518509577",
	Check = "rbxassetid://113622468789402", -- checkmark for claimed states; not used by the kit itself (recipes: K.Asset("Check"))
	StudsAspect = 1.61, -- width / height of the Studs texture (measured), used for its tile size
}

-- Named 3-stop vertical gradients (top -> bottom). Light top, saturated middle, dark bottom.
UIKit.Colors = {
	Green = { "#FFF600", "#3CFF00", "#0FB500" }, -- confirm / buy / equip / claim
	Red = { "#FF7700", "#FF3C00", "#D50000" }, -- close / decline / delete
	Yellow = { "#FFF600", "#FFC300", "#D57200" }, -- secondary action / gold
	Orange = { "#FFE100", "#FFBB00", "#D54000" }, -- tertiary action ("Unequip All")
	Blue = { "#00FFF2", "#00D0FF", "#008ED5" },
	Cyan = { "#00FFE1", "#00D0FF", "#0064D5" },
	Purple = { "#FF00E5", "#BF00FF", "#8700D5" },
	Violet = { "#AB3DFF", "#932DFF", "#6A00FF" },
	Pink = { "#FF00DD", "#FF00A1", "#DD0004" },
	Magenta = { "#FB00FF", "#CC00FF", "#8000D5" },
	Lime = { "#95FF00", "#33FF00", "#1FBD00" },
	Amber = { "#FFCC00", "#FF8000", "#D55900" },
	Rust = { "#FF8800", "#D76400", "#AD4200" },
	Sunset = { "#FFEA00", "#FFA600", "#FF1E00" },
	Ocean = { "#00D9FF", "#0091EB", "#0456D0" },
	Grey = { "#D3D3D3", "#BABABA", "#707070" }, -- disabled / equipped / unselected tab
	Dark = { "#3A3A3A", "#262626", "#141414" },
	BevelHighlight = { "#FFF4B3", "#FFFFFF" }, -- inner highlight stroke gradient

	-- "Bright" set, sampled from glossy simulator-style references (softer, pastel-lit tops).
	BrightGreen = { "#E2FF6E", "#A8F02A", "#62BE12" },
	BrightRed = { "#FF7A95", "#F23D5F", "#C9183F" },
	BrightGold = { "#FFE680", "#FFC93A", "#F29C12" },
	BrightOrange = { "#FFC07A", "#FF9433", "#E0650F" },
	BrightCyan = { "#7DF3FF", "#33D6F7", "#12A9E0" },
	BrightBlue = { "#7CE2FF", "#2EC0F5", "#0E8CD8" },
	BrightPink = { "#FF8AD0", "#FF4DAE", "#E0258A" },
	BrightPurple = { "#D98BFF", "#AE4BFF", "#7E22E6" },
	BrightGrey = { "#E6E6E6", "#C4C4C4", "#8F8F8F" },

	-- Fancy text gradients (titles like "LUCKY BLOCK!", "Mythic Spawned!", "OP").
	TextGold = { "#FFF7A8", "#FFD23A", "#FF9F1A" },
	TextFire = { "#FFE27A", "#FF8A2B", "#FF3B2B" },
	TextPink = { "#FFB3E6", "#FF4DC4", "#D61F9A" },
	TextPurple = { "#E6B3FF", "#B25CFF", "#7A22E6" },
	TextLime = { "#F2FF9E", "#8CFF3A", "#2FD12F" },
	TextCyan = { "#C2FBFF", "#4FE3FF", "#159FE0" },
	-- Robux / cash amounts ("\u{E002} 99", "$1,500"): ExtraBold, black outline 0.10. Approved Nov 2026.
	TextMoney = { "#6FFF00", "#3CFF00", "#0FB500" },

	-- Rainbow: horizontal spectrum (use Rotation 0, or animate with UIMotion.Gradient).
	-- Mark only one thing per screen as rainbow (the special/limited/OP item). Last stop = first
	-- stop so an offset-scrolling gradient loops seamlessly.
	Rainbow = { "#FF3B3B", "#FF9A2B", "#FFE22B", "#4CFF3A", "#2BD9FF", "#4D6BFF", "#C04DFF", "#FF3B3B" },
	TextRainbow = { "#FF6B6B", "#FFB04D", "#FFF04D", "#7CFF5A", "#5AE6FF", "#7A8CFF", "#D57AFF", "#FF6B6B" },
}

-- Rarity ladder. Gradient = card background; Text = gradient for the rarity word.
UIKit.Rarity = {
	Common = { Order = 1, Gradient = { "#F4F4F4", "#C9C9C9", "#8E8E8E" }, Text = { "#FFFFFF", "#DADADA", "#A8A8A8" }, Color = Color3.fromHex("#C9C9C9") },
	Uncommon = { Order = 2, Gradient = { "#B6FF4A", "#3CFF00", "#0FB500" }, Text = { "#6FFF00", "#3CFF00", "#0FB500" }, Color = Color3.fromHex("#3CFF00") },
	Rare = { Order = 3, Gradient = { "#00FFF2", "#00D0FF", "#008ED5" }, Text = { "#00FFF2", "#00D0FF", "#008ED5" }, Color = Color3.fromHex("#00D0FF") },
	Epic = { Order = 4, Gradient = { "#FF00E5", "#BF00FF", "#8700D5" }, Text = { "#FF66F0", "#D04DFF", "#9B2BE0" }, Color = Color3.fromHex("#BF00FF") },
	Legendary = { Order = 5, Gradient = { "#FFF600", "#FFC300", "#D57200" }, Text = { "#FFF600", "#FFC300", "#FF9500" }, Color = Color3.fromHex("#FFC300") },
	Mythic = { Order = 6, Gradient = { "#FF6200", "#FF1E00", "#D40000" }, Text = { "#FF8A3D", "#FF2E2E", "#E00000" }, Color = Color3.fromHex("#FF1E00") },
	Exclusive = { Order = 7, Gradient = { "#FF00DD", "#FF00A1", "#DD0004" }, Text = { "#FF66EB", "#FF2EB5", "#E0004B" }, Color = Color3.fromHex("#FF00A1") },
}

local WHITE = Color3.new(1, 1, 1)
local BLACK = Color3.new(0, 0, 0)
local CENTER = Vector2.new(0.5, 0.5)

local function ThemeValue(group: string, key: string, default: any): any
	local section = UIKit.Theme[group]
	local value = if type(section) == "table" then section[key] else nil
	if value == nil then
		return default
	end
	return value
end

-- ════════════════════════════════════════════════════════════════════════════
-- THEMES
-- ════════════════════════════════════════════════════════════════════════════
-- A theme decides: what each ROLE colour is, window/inset surfaces, outline style
-- ("Black" = pure black edges, "Tinted" = dark shade of the surface colour), corner radii
-- (scale of the element's smaller side; nil = square) and whether studs are drawn.
UIKit.Themes = {
	Studs = { -- the TemplateGui look (default)
		Name = "Studs",
		Outline = "Black",
		Roles = {
			Primary = "Green", Danger = "Red", Secondary = "Yellow", Tertiary = "Orange", Info = "Cyan",
			Premium = "Pink", Upgrade = "Violet", Disabled = "Grey", Header = "Rust", Empty = "Dark",
		},
		Body = { Color = BLACK, Transparency = 0.5 },
		Insets = {
			Dark = { Color = BLACK, Transparency = 0.55 },
			Light = { Color = WHITE, Transparency = 0.95 },
			Solid = { Color = Color3.fromRGB(14, 14, 16), Transparency = 0.1 },
		},
		Corners = nil,
		Studs = true,
		-- text shadow: optional, off by default (no Roles). Opt in per theme (Roles) or per label (K.Text Shadow = true)
		Text = { Shadow = { Offset = 0.18, Spread = 0.08 } },
	},
	Bright = { -- glossy navy look from the reference pack (Item Shop, Stats, Season pass...)
		Name = "Bright",
		Outline = "Tinted",
		Roles = {
			Primary = "BrightGreen", Danger = "BrightRed", Secondary = "BrightGold", Tertiary = "BrightOrange",
			Info = "BrightBlue", Premium = "BrightPink", Upgrade = "BrightPurple", Disabled = "BrightGrey",
			Header = "BrightCyan", Empty = "Dark",
		},
		Body = { Color = Color3.fromHex("#1F2B3A"), Transparency = 0.12 },
		Insets = {
			Dark = { Color = Color3.fromHex("#111923"), Transparency = 0.2 },
			Light = { Color = Color3.fromHex("#2C3B4D"), Transparency = 0.35 },
			Solid = { Color = Color3.fromHex("#172230"), Transparency = 0 },
		},
		Corners = { Panel = 0.025, Box = 0.06, Button = 0.1, Pill = 0.3, Tile = 0.12 },
		Studs = true,
	},
}
UIKit.Theme = UIKit.Themes.Studs

local VALID_OUTLINES = { Black = true, Tinted = true }
local LOCK_STYLES = { Veil = true, Cover = true, Secret = true }
-- Card lock looks (UIKit.Card / UIKit.SetLocked). Veil: the item stays readable, dimmed; small lock badge top-right
-- (0.3 of the tile width); requirement text in the rarity-word slot. Cover: opaque fill + big centred lock (explicit /
-- legacy). Secret: not discovered yet = opaque neutral fill, no lock, big "?" Mark, icon / name / rarity hidden.
local LOCK_LOOK = {
	Veil = { Transparency = 0.45, IconSize = UDim2.fromScale(0.3, 0.3), IconAxis = Enum.SizeConstraint.RelativeXX, IconPosition = UDim2.fromScale(0.84, 0.16), TextPosition = UDim2.fromScale(0.5, 0.775) },
	Cover = { Transparency = 0, IconSize = UDim2.fromScale(0.6, 0.6), IconAxis = Enum.SizeConstraint.RelativeXY, IconPosition = UDim2.fromScale(0.5, 0.4), TextPosition = UDim2.fromScale(0.5, 0.8) },
	Secret = { Transparency = 0, IconSize = UDim2.fromScale(0.6, 0.6), IconAxis = Enum.SizeConstraint.RelativeXY, IconPosition = UDim2.fromScale(0.5, 0.4), TextPosition = UDim2.fromScale(0.5, 0.8) },
}
-- Default fills: Cover = the neutral "Dark" ramp (Danger red read as an error), Secret = a slate ramp.
local LOCK_COLOR_DEFAULT = "Dark"
local LOCK_SECRET_DEFAULT = "#3B4A66"
-- Secret "?" Mark: 0.55 of the tile height, centred (moves up when a requirement text sits at y 0.8).
local SECRET_MARK = { Size = UDim2.fromScale(0.7, 0.55), Position = UDim2.fromScale(0.5, 0.5), PositionWithText = UDim2.fromScale(0.5, 0.42), Max = 120 }
local MARK_DEFAULT = { Size = UDim2.fromScale(0.5, 0.36), Position = UDim2.fromScale(0.5, 0.42), Max = 80 }
-- Equipped badge centre (fractions of the card); the Veil lock badge sits at (0.84, 0.16), so a card is never both.
local EQUIPPED_POSITION = UDim2.fromScale(0.9, 0.1)
local DECOR_ZINDEX = { PanelTop = 3, PanelCorner = 3, PanelBody = 1, HeaderOverlay = 2, ButtonOverlay = 1, CardOverlay = 1 }

local function IsArray(value): boolean
	return value[1] ~= nil
end

local function DeepCopy(value): any
	if type(value) ~= "table" then
		return value
	end
	local copy = {}
	for key, item in value do
		copy[key] = DeepCopy(item)
	end
	return copy
end

local function DeepEqual(a, b): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not DeepEqual(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end

-- Arrays (Decor, colour stops) are replaced, plain tables merged key by key.
local function DeepMerge(base, overrides)
	local result = DeepCopy(base)
	for key, value in overrides do
		local current = result[key]
		if type(value) == "table" and type(current) == "table" and key ~= "Decor" and not IsArray(value) and not IsArray(current) then
			result[key] = DeepMerge(current, value)
		else
			result[key] = DeepCopy(value)
		end
	end
	return result
end

local function ValidateTheme(theme)
	local label = tostring(theme.Name)
	local studs = UIKit.Themes.Studs
	for _, key in { "Roles", "Body", "Insets" } do
		if type(theme[key]) ~= "table" then
			warn(("[UIKit] theme '%s' has no %s, using the Studs value"):format(label, key))
			theme[key] = DeepCopy(studs[key])
		end
	end
	local ownRarity = if type(theme.Rarity) == "table" then theme.Rarity else {}
	for role, value in theme.Roles do
		if type(value) == "string" and not UIKit.Colors[value] and not UIKit.Rarity[value] and not theme.Roles[value] and not ownRarity[value] and string.sub(value, 1, 1) ~= "#" then
			warn(("[UIKit] theme '%s': role %s = '%s' is not a UIKit.Colors palette"):format(label, tostring(role), value))
		end
	end
	local function CheckColor(owner, key: string, path: string, required: boolean, fallback: Color3?)
		local value = owner[key]
		if typeof(value) == "Color3" or (value == nil and not required) then
			return
		end
		if type(value) == "string" and string.sub(value, 1, 1) == "#" then
			local ok, color = pcall(Color3.fromHex, value)
			if ok then
				owner[key] = color
				return
			end
		end
		warn(("[UIKit] theme '%s': %s must be a Color3 or \"#hex\" (got %s), using the default"):format(label, path, tostring(value)))
		owner[key] = fallback
	end
	CheckColor(theme.Body, "Color", "Body.Color", true, studs.Body.Color)
	for style, surface in theme.Insets do
		if type(surface) == "table" then
			local studsSurface = studs.Insets[style] or studs.Insets.Dark
			CheckColor(surface, "Color", "Insets." .. tostring(style) .. ".Color", true, studsSurface.Color)
		end
	end
	if type(theme.Text) == "table" then
		for _, key in { "Color", "Muted", "StrokeColor" } do
			CheckColor(theme.Text, key, "Text." .. key, false, nil)
		end
		if type(theme.Text.Shadow) == "table" then
			CheckColor(theme.Text.Shadow, "Color", "Text.Shadow.Color", false, nil)
		end
	end
	if type(theme.Surfaces) == "table" then
		for key in theme.Surfaces do
			CheckColor(theme.Surfaces, key, "Surfaces." .. tostring(key), false, nil)
		end
	end
	if not VALID_OUTLINES[theme.Outline] then
		warn(("[UIKit] theme '%s': Outline must be \"Black\" or \"Tinted\" (got %s), using Black"):format(label, tostring(theme.Outline)))
		theme.Outline = "Black"
	end
	if type(theme.Lock) == "table" and theme.Lock.Style ~= nil and not LOCK_STYLES[theme.Lock.Style] then
		warn(("[UIKit] theme '%s': unknown Lock.Style '%s' (Veil | Cover | Secret)"):format(label, tostring(theme.Lock.Style)))
	end
	if theme.Decor ~= nil then
		if type(theme.Decor) ~= "table" then
			warn(("[UIKit] theme '%s': Decor must be a list of entries"):format(label))
		else
			for index, entry in theme.Decor do
				if type(entry) ~= "table" or not DECOR_ZINDEX[entry.Slot] then
					warn(("[UIKit] theme '%s': Decor[%s] has unknown Slot '%s'"):format(label, tostring(index), tostring(type(entry) == "table" and entry.Slot)))
				end
				if type(entry) == "table" then
					CheckColor(entry, "Color", "Decor[" .. tostring(index) .. "].Color", false, nil)
				end
			end
		end
	end
end

local function RegisterThemeColors(theme)
	if theme.Colors == nil then
		return
	end
	if type(theme.Colors) ~= "table" then
		warn(("[UIKit] theme '%s': Colors must be a table of palettes"):format(tostring(theme.Name)))
		return
	end
	local fresh = {}
	for name, spec in theme.Colors do
		local existing = UIKit.Colors[name]
		if existing ~= nil and not DeepEqual(existing, spec) then
			warn(("[UIKit] theme '%s': palette '%s' already exists with other stops, keeping the existing one"):format(tostring(theme.Name), tostring(name)))
		elseif existing == nil then
			fresh[name] = spec
		end
	end
	UIKit.RegisterColors(fresh)
end

local loadingThemes = {}

local function LoadTheme(name: string)
	if UIKit.Themes[name] then
		return UIKit.Themes[name]
	end
	local folder = script:FindFirstChild("Themes")
	local module = folder and folder:FindFirstChild(name)
	if not (module and module:IsA("ModuleScript")) then
		warn("[UIKit] unknown theme '" .. name .. "'")
		return nil
	end
	if loadingThemes[name] then
		warn("[UIKit] theme '" .. name .. "' uses itself as Base")
		return nil
	end
	local ok, result = pcall(require, module)
	if not ok or type(result) ~= "table" then
		warn("[UIKit] theme module '" .. name .. "' failed: " .. (if ok then "did not return a table" else tostring(result)))
		return nil
	end
	local overrides = table.clone(result)
	local base = overrides.Base
	overrides.Base = nil
	loadingThemes[name] = true
	local theme = UIKit.DefineTheme(name, base, overrides)
	loadingThemes[name] = nil
	return theme
end

-- Builds a theme from base (name or table, default "Studs") + overrides, registers and returns it.
function UIKit.DefineTheme(name: string, base, overrides)
	if type(name) ~= "string" or name == "" then
		warn("[UIKit] DefineTheme: name must be a non-empty string (got " .. tostring(name) .. "), nothing registered")
		return UIKit.Theme
	end
	local baseTheme = base
	if base == nil then
		baseTheme = UIKit.Themes.Studs
	elseif type(base) == "string" then
		baseTheme = LoadTheme(base)
	end
	if type(baseTheme) ~= "table" then
		warn("[UIKit] DefineTheme '" .. tostring(name) .. "': bad base " .. tostring(base) .. ", using Studs")
		baseTheme = UIKit.Themes.Studs
	end
	if overrides ~= nil and type(overrides) ~= "table" then
		warn("[UIKit] DefineTheme '" .. tostring(name) .. "': overrides must be a table")
		overrides = nil
	end
	local theme = DeepMerge(baseTheme, overrides or {})
	theme.Name = name
	RegisterThemeColors(theme)
	ValidateTheme(theme)
	UIKit.Themes[name] = theme
	return theme
end

-- Activates a theme (name or table) BEFORE building. Unknown name: warns, keeps the current one.
function UIKit.SetTheme(theme)
	if type(theme) == "string" then
		local found = LoadTheme(theme)
		if not found then
			warn("[UIKit] SetTheme: keeping theme '" .. tostring(UIKit.Theme.Name) .. "'")
			return UIKit.Theme
		end
		theme = found
	elseif type(theme) == "table" then
		RegisterThemeColors(theme)
		ValidateTheme(theme)
	else
		warn("[UIKit] SetTheme: expected a theme name or table, got " .. typeof(theme))
		return UIKit.Theme
	end
	UIKit.Theme = theme
	return theme
end

local fontCache = {}

local function MakeFont(family: string, name: any): Font?
	local ok, font = pcall(function()
		return Font.new(family, Enum.FontWeight[name])
	end)
	return if ok then font else nil
end

-- Font for a weight (name such as "Heavy" | "ExtraBold" | "Bold" | "Medium", or an Enum.FontWeight item) in the current theme.
function UIKit.Font(weight: any): Font
	local name = if typeof(weight) == "EnumItem" then weight.Name else (weight or "Heavy")
	local family = ThemeValue("Fonts", "Family", FAMILY)
	if family == FAMILY and UIKit.Fonts[name] then
		return UIKit.Fonts[name]
	end
	local cache = fontCache[family]
	if not cache then
		cache = {}
		fontCache[family] = cache
	end
	if cache[name] == nil then
		local font = MakeFont(family, name)
		if not font then
			warn("[UIKit] bad font weight '" .. tostring(name) .. "' for " .. tostring(family) .. ", using Heavy")
			if cache.Heavy == nil then
				cache.Heavy = MakeFont(family, "Heavy") or UIKit.Fonts.Heavy
			end
			font = cache.Heavy
		end
		cache[name] = font
	end
	return cache[name]
end

-- Asset id from the current theme's Assets, else UIKit.Assets.
function UIKit.Asset(name: string): any
	local value = ThemeValue("Assets", name, nil)
	if value == nil then
		value = UIKit.Assets[name]
	end
	if value == nil then
		warn("[UIKit] unknown asset '" .. tostring(name) .. "'")
	end
	return value
end

local function RarityInfo(name: string)
	local global = UIKit.Rarity[name]
	local themed = ThemeValue("Rarity", name, nil)
	if type(themed) ~= "table" then
		return global
	end
	local merged = if global then table.clone(global) else {}
	for key, value in themed do
		merged[key] = value
	end
	return merged
end

-- Adds / overrides named gradients: UIKit.RegisterColors{ Mint = {"#B8FFE0", "#3DE0A0", "#119966"} }
function UIKit.RegisterColors(map)
	for name, spec in map do
		UIKit.Colors[name] = spec
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- COLOURS
-- ════════════════════════════════════════════════════════════════════════════

local function toColor(value): Color3
	if typeof(value) == "Color3" then
		return value
	end
	return Color3.fromHex(value)
end

-- One base colour -> 3-stop vertical ramp (lighter top, base middle, deeper bottom).
-- light / dark = 0..1 strength (defaults 0.38 / 0.32).
function UIKit.Ramp(base, light: number?, dark: number?): ColorSequence
	local color = toColor(base)
	local h, s, v = color:ToHSV()
	light = light or 0.38
	dark = dark or 0.32
	local top = Color3.fromHSV(h, s * (1 - light * 0.55), math.min(1, v + (1 - v) * 0.8 + light * 0.12))
	local bottom = Color3.fromHSV(h, math.min(1, s * (1 + dark * 0.3)), v * (1 - dark))
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, top),
		ColorSequenceKeypoint.new(0.5, color),
		ColorSequenceKeypoint.new(1, bottom),
	})
end

-- Any colour spec (see header) -> ColorSequence.
function UIKit.Sequence(spec, _depth: number?): ColorSequence
	local depth = _depth or 0
	assert(depth < 8, "[UIKit] colour alias loop")
	local kind = typeof(spec)
	if kind == "ColorSequence" then
		return spec
	elseif kind == "Color3" then
		return UIKit.Ramp(spec)
	elseif kind == "string" then
		local roles = UIKit.Theme.Roles
		if roles[spec] then
			return UIKit.Sequence(roles[spec], depth + 1)
		elseif UIKit.Colors[spec] then
			return UIKit.Sequence(UIKit.Colors[spec], depth + 1)
		elseif RarityInfo(spec) then
			return UIKit.Sequence(RarityInfo(spec).Gradient, depth + 1)
		elseif string.sub(spec, 1, 1) == "#" then
			return UIKit.Ramp(spec)
		end
		error("[UIKit] unknown colour '" .. spec .. "'")
	elseif kind == "table" then
		if spec.Flat then
			return ColorSequence.new(toColor(spec.Flat))
		elseif spec.Base then
			return UIKit.Ramp(spec.Base, spec.Light, spec.Dark)
		end
		local points = {}
		for index, stop in spec do
			if type(stop) == "table" then
				table.insert(points, ColorSequenceKeypoint.new(stop[1], toColor(stop[2])))
			else
				table.insert(points, ColorSequenceKeypoint.new(if #spec == 1 then 0 else (index - 1) / (#spec - 1), toColor(stop)))
			end
		end
		if #points == 1 then
			return ColorSequence.new(points[1].Value)
		end
		return ColorSequence.new(points)
	end
	error("[UIKit] bad colour spec: " .. tostring(spec))
end

-- Edge colour for a surface: black, or a deep shade of the surface's darkest stop (Tinted themes).
function UIKit.OutlineColor(spec): Color3
	if UIKit.Theme.Outline ~= "Tinted" or spec == nil then
		return BLACK
	end
	local points = UIKit.Sequence(spec).Keypoints
	local h, s, v = points[#points].Value:ToHSV()
	return Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.42)
end

-- Rounded corner from the theme (kind = "Panel" | "Box" | "Button" | "Pill" | "Tile").
function UIKit.Corner(target: Instance, kind: string): UICorner?
	local corners = UIKit.Theme.Corners
	local radius = corners and corners[kind]
	if not radius then
		return nil
	end
	return UIKit.new("UICorner", { CornerRadius = UDim.new(radius, 0), Parent = target })
end

-- Instance factory. GuiObjects get sane defaults: no border, transparent, centred anchor.
function UIKit.new(className: string, props: { [string]: any }?, children: { Instance }?): any
	local inst = Instance.new(className)
	if inst:IsA("GuiObject") then
		inst.BorderSizePixel = 0
		inst.BackgroundTransparency = 1
		inst.BackgroundColor3 = WHITE
		inst.AnchorPoint = CENTER
		inst.Position = UDim2.fromScale(0.5, 0.5)
		if inst:IsA("GuiButton") then
			inst.AutoButtonColor = false
		end
		if inst:IsA("TextLabel") or inst:IsA("TextButton") or inst:IsA("TextBox") then
			inst.Text = ""
			inst.TextColor3 = WHITE
			inst.FontFace = UIKit.Font("Heavy")
			inst.TextScaled = true
		end
		if inst:IsA("ImageLabel") or inst:IsA("ImageButton") then
			inst.ScaleType = Enum.ScaleType.Fit
		end
	end
	local parent
	if props then
		for key, value in props do
			if key == "Parent" then
				parent = value
			else
				(inst :: any)[key] = value
			end
		end
	end
	if children then
		for _, child in children do
			child.Parent = inst
		end
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end

-- transparency: optional NumberSequence (e.g. fade edges of a banner).
function UIKit.Gradient(target: Instance, color, rotation: number?, transparency: NumberSequence?): UIGradient
	local gradient = UIKit.new("UIGradient", { Color = UIKit.Sequence(color), Rotation = rotation or 90, Parent = target })
	if transparency then
		gradient.Transparency = transparency
	end
	return gradient
end

-- ScaledSize stroke. position: "Outer" (default) | "Inner" | "Center".
function UIKit.Stroke(target: Instance, thickness: number, color: Color3?, transparency: number?, position: string?, join: Enum.LineJoinMode?): UIStroke
	return UIKit.new("UIStroke", {
		Thickness = thickness,
		Color = color or BLACK,
		Transparency = transparency or 0,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		BorderStrokePosition = Enum.BorderStrokePosition[position or "Outer"],
		LineJoinMode = join or Enum.LineJoinMode.Round,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual,
		Parent = target,
	})
end

-- Signature edge: OUTER outline (black, or tinted in Tinted themes) + white INNER highlight
-- (65% transparent, cream gradient). Text-bearing objects get the strokes on a child
-- "Container" frame so the text is not outlined. color = the surface colour spec (for tinting).
function UIKit.Bevel(target: GuiObject, thickness: number?, join: Enum.LineJoinMode?, color): Instance
	thickness = thickness or 0.08
	local holder: Instance = target
	if target:IsA("TextButton") or target:IsA("TextLabel") or target:IsA("TextBox") then
		holder = UIKit.new("Frame", { Name = "Container", Size = UDim2.fromScale(1, 1), Parent = target })
		local corner = target:FindFirstChildOfClass("UICorner")
		if corner then
			corner:Clone().Parent = holder
		end
	end
	local highlight = UIKit.Stroke(holder, thickness, WHITE, 0.65, "Inner", join)
	highlight.Name = "Highlight"
	UIKit.Gradient(highlight, "BevelHighlight")
	local outline = UIKit.Stroke(holder, thickness, UIKit.OutlineColor(color), 0, "Outer", join)
	outline.Name = "Outline"
	if UIKit.Theme.Outline == "Tinted" then
		target:SetAttribute("TintedOutline", true)
	end
	return holder
end

-- Stud texture overlay. Needs NO clipping: the image is exactly the element's size and draws
-- the texture as one tile (TileSize set by FinalizeStuds), so a rotated element (tilt, shake,
-- wobble, swap) never leaks studs outside its bounds. Roblox ignores ClipsDescendants on
-- rotated UI, which is why the old "huge image inside a clipping BG" leaked when tweened.
-- Rounded corners: the UICorner goes on the image itself.
function UIKit.Studs(target: GuiObject, transparency: number?): Frame?
	if not UIKit.Theme.Studs then
		return nil
	end
	local corner = target:FindFirstChildOfClass("UICorner")
	local bg = UIKit.new("Frame", { Name = "BG", Size = UDim2.fromScale(1, 1), ZIndex = 1, Parent = target })
	local studs = UIKit.new("ImageLabel", {
		Name = "Studs",
		Image = UIKit.Asset("Studs"),
		ImageTransparency = transparency or 0,
		ScaleType = Enum.ScaleType.Tile,
		TileSize = UDim2.fromScale(1, 1),
		Size = UDim2.fromScale(1, 1),
		ZIndex = 1,
		Parent = bg,
	})
	if corner then
		corner:Clone().Parent = bg
		corner:Clone().Parent = studs
	end
	return bg
end

-- Pixel size of the stud texture fitted into a window (texture aspect = UIKit.Assets.StudsAspect).
local function StudsTile(windowSize: Vector2): Vector2
	local aspect = ThemeValue("Assets", "StudsAspect", UIKit.Assets.StudsAspect)
	if windowSize.X / windowSize.Y > aspect then
		return Vector2.new(windowSize.Y * aspect, windowSize.Y)
	end
	return Vector2.new(windowSize.X, windowSize.X / aspect)
end

-- Turns a Studs image (new or legacy "big cropped image") into an element-sized single tile.
function UIKit.TileStuds(image: ImageLabel, tilePixels: Vector2, ownerSize: Vector2)
	image.ScaleType = Enum.ScaleType.Tile
	image.AnchorPoint = Vector2.zero
	image.Position = UDim2.new()
	image.Size = UDim2.fromScale(1, 1)
	image.TileSize = UDim2.fromScale(tilePixels.X / ownerSize.X, tilePixels.Y / ownerSize.Y)
	local holder = image.Parent
	local corner = holder and (holder:FindFirstChildOfClass("UICorner") or (holder.Parent and holder.Parent:FindFirstChildOfClass("UICorner")))
	if corner and not image:FindFirstChildOfClass("UICorner") then
		corner:Clone().Parent = image
	end
end

-- Does this child stick out of its parent (decor bigger than the element: sparkles, rays, slash)?
local function Overflows(child: GuiObject, parent: GuiObject): boolean
	if child:GetAttribute("Spin") or child:GetAttribute("Wobble") then
		return true -- rotating decor always sweeps past the corners
	end
	local size, position = parent.AbsoluteSize, parent.AbsolutePosition
	if size.X > 0 and size.Y > 0 and child.AbsoluteSize.X > 0 then
		local low = child.AbsolutePosition - position
		local high = low + child.AbsoluteSize
		local slack = 1.5
		return low.X < -slack or low.Y < -slack or high.X > size.X + slack or high.Y > size.Y + slack
	end
	-- Not on screen: judge by scale only.
	local s, p, a = child.Size, child.Position, child.AnchorPoint
	local left, top = p.X.Scale - a.X * s.X.Scale, p.Y.Scale - a.Y * s.Y.Scale
	return left < -0.01 or top < -0.01 or left + s.X.Scale > 1.01 or top + s.Y.Scale > 1.01
end

local SURFACE_PROPS = { "Name", "Size", "Position", "AnchorPoint", "Rotation", "ZIndex", "LayoutOrder", "Visible", "BackgroundColor3", "BackgroundTransparency", "BorderSizePixel", "SizeConstraint", "AutomaticSize", "Active", "Interactable", "SelectionOrder" }

local function Recreate(old: GuiObject, className: string): GuiObject
	local new = Instance.new(className)
	for _, property in SURFACE_PROPS do
		pcall(function()
			(new :: any)[property] = (old :: any)[property]
		end)
	end
	for key, value in old:GetAttributes() do
		new:SetAttribute(key, value)
	end
	for _, tag in old:GetTags() do
		new:AddTag(tag)
	end
	for _, child in old:GetChildren() do
		child.Parent = new
	end
	local parent = old.Parent
	local laterDecor = {}
	if parent then
		local seenOld = false
		for _, sibling in parent:GetChildren() do
			if sibling == old then
				seenOld = true
			elseif seenOld and string.sub(sibling.Name, 1, 6) == "Decor_" then
				table.insert(laterDecor, sibling)
			end
		end
	end
	new.Parent = parent
	-- Equal-ZIndex siblings draw in child order: put decor that followed the old BG after the new one again.
	for _, decor in laterDecor do
		decor.Parent = nil
		decor.Parent = parent
	end
	old:Destroy()
	return new
end

-- Picks the cheapest container that stays correct when the element is rotated:
--   only studs (or nothing that sticks out)  -> plain Frame, no clipping (cheap)
--   decor that sticks out (sparkle, rays...) -> CanvasGroup (the only clip Roblox keeps on rotation)
-- A CanvasGroup used for GroupTransparency / GroupColor3 is left alone. Returns the container.
function UIKit.FitClip(bg: GuiObject): GuiObject
	if bg:IsA("CanvasGroup") and (bg.GroupTransparency > 0 or bg.GroupColor3 ~= WHITE) then
		return bg
	end
	local needsClip = false
	for _, child in bg:GetChildren() do
		if child:IsA("GuiObject") and child.Name ~= "Studs" and Overflows(child, bg) then
			needsClip = true
			break
		end
	end
	local className = if needsClip then "CanvasGroup" else "Frame"
	if bg.ClassName ~= className then
		bg = Recreate(bg, className)
	end
	bg.ClipsDescendants = needsClip
	return bg
end

local shadowWarned = false

-- Downward text shadow (UIShadow "Shadow", Text mode). cfg: Offset (fraction of label height, 0.18),
-- Spread (fraction of label height, 0.08: thickens the glyph copy, which has no UIStroke), Color, Transparency, Blur
function UIKit.Shadow(label: GuiObject, cfg): Instance?
	cfg = cfg or {}
	local created, shadow = pcall(Instance.new, "UIShadow")
	if not created then
		if not shadowWarned then
			shadowWarned = true
			warn("[UIKit] text shadow unavailable: " .. tostring(shadow))
		end
		return nil
	end
	local ok, err = pcall(function()
		local blur = cfg.Blur or 0
		shadow.Name = "Shadow"
		shadow.Mode = Enum.ApplyShadowMode.Text
		shadow.Offset = UDim2.new(0, 0, cfg.Offset or 0.18, 0)
		shadow.Spread = UDim2.new(0, 0, cfg.Spread or 0.08, 0)
		shadow.Color = cfg.Color or BLACK
		shadow.Transparency = cfg.Transparency or 0
		shadow.BlurRadius = if typeof(blur) == "UDim" then blur else UDim.new(blur, 0)
	end)
	if not ok then
		shadow:Destroy()
		warn("[UIKit] bad text shadow config for " .. label:GetFullName() .. ": " .. tostring(err))
		return nil
	end
	shadow.Parent = label
	return shadow
end

-- Removes the text shadows (UIShadow named "Shadow") under root, e.g. for a screen that drops them. Returns the count.
function UIKit.StripShadows(root: Instance): number
	local count = 0
	for _, item in root:GetDescendants() do
		if item.Name == "Shadow" and item.ClassName == "UIShadow" then
			item:Destroy()
			count += 1
		end
	end
	return count
end

local function ResolveShadow(spec)
	local override = spec.Shadow
	if override == false then
		return nil
	end
	local themed = ThemeValue("Text", "Shadow", nil)
	if type(themed) ~= "table" then
		themed = nil
	end
	if override == nil then
		local roles = themed and themed.Roles
		if not (spec.ShadowRole and type(roles) == "table" and roles[spec.ShadowRole]) then
			return nil
		end
	elseif override ~= true and type(override) ~= "table" then
		warn("[UIKit] Text Shadow must be true, false or a table (got " .. typeof(override) .. ")")
		return nil
	end
	local defaults = { Offset = 0.18, Spread = 0.08, Color = BLACK, Transparency = 0, Blur = 0 }
	local cfg = {}
	for key, value in defaults do
		if themed and themed[key] ~= nil then
			value = themed[key]
		end
		if type(override) == "table" and override[key] ~= nil then
			value = override[key]
		end
		cfg[key] = value
	end
	return cfg
end

-- Text label in house style: white Heavy text, black scaled outline, TextScaled + max size.
-- spec: Name, Text, Size, Position, AnchorPoint, Weight, Max, Min, Stroke (number|false),
--       StrokeColor, Color, Gradient, GradientRotation (90; 0 = horizontal, e.g. TextRainbow), AlignX, AlignY,
--       ZIndex, LayoutOrder, RichText, Class, Transparency, Rotation, Shadow (true|false|table), ShadowRole, Parent
function UIKit.Text(spec): TextLabel
	local label = UIKit.new(spec.Class or "TextLabel", {
		Name = spec.Name or "Label",
		Text = spec.Text or "",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		FontFace = UIKit.Font(spec.Weight or "Heavy"),
		TextColor3 = spec.Color or ThemeValue("Text", "Color", WHITE),
		TextTransparency = spec.Transparency or 0,
		TextXAlignment = Enum.TextXAlignment[spec.AlignX or "Center"],
		TextYAlignment = Enum.TextYAlignment[spec.AlignY or "Center"],
		TextWrapped = spec.Wrapped ~= false,
		RichText = spec.RichText == true,
		ZIndex = spec.ZIndex or 2,
		LayoutOrder = spec.LayoutOrder or 0,
		Rotation = spec.Rotation or 0,
	})
	local stroke = if spec.Stroke ~= nil then spec.Stroke else ThemeValue("Text", "Stroke", 0.1)
	if stroke ~= false then
		UIKit.Stroke(label, stroke, spec.StrokeColor or ThemeValue("Text", "StrokeColor", BLACK), 0, "Outer")
	end
	UIKit.new("UITextSizeConstraint", { MaxTextSize = spec.Max or 32, MinTextSize = math.min(spec.Min or 1, spec.Max or 32), Parent = label })
	if spec.Gradient then
		UIKit.Gradient(label, spec.Gradient, spec.GradientRotation)
	end
	local shadow = ResolveShadow(spec)
	if shadow then
		UIKit.Shadow(label, shadow)
	end
	if spec.Parent then
		label.Parent = spec.Parent
	end
	return label
end

-- Theme image decor for a slot (PanelTop | PanelCorner | PanelBody | HeaderOverlay | ButtonOverlay | CardOverlay); returns the ImageLabels
function UIKit.Decor(target: Instance, slot: string): { ImageLabel }
	local created = {}
	if not DECOR_ZINDEX[slot] then
		warn("[UIKit] Decor: unknown slot '" .. tostring(slot) .. "'")
		return created
	end
	local entries = UIKit.Theme.Decor
	if type(entries) ~= "table" then
		return created
	end
	for _, entry in entries do
		if type(entry) == "table" and entry.Slot == slot then
			local scaleType = entry.ScaleType or "Stretch"
			if type(entry.Image) ~= "string" or entry.Image == "" then
				warn("[UIKit] Decor entry for slot " .. slot .. " has no Image")
			else
				if scaleType ~= "Stretch" and scaleType ~= "Slice" and scaleType ~= "Tile" and scaleType ~= "Fit" and scaleType ~= "Crop" then
					warn("[UIKit] Decor: unknown ScaleType '" .. tostring(scaleType) .. "', using Stretch")
					scaleType = "Stretch"
				end
				local image = UIKit.new("ImageLabel", {
					Name = "Decor_" .. slot,
					Image = entry.Image,
					ScaleType = Enum.ScaleType[scaleType],
					Size = entry.Size or UDim2.fromScale(1, 1),
					Position = entry.Position or UDim2.fromScale(0.5, 0.5),
					AnchorPoint = entry.AnchorPoint or CENTER,
					ZIndex = entry.ZIndex or DECOR_ZINDEX[slot],
					ImageTransparency = entry.Transparency or 0,
					ImageColor3 = entry.Color or WHITE,
					Rotation = entry.Rotation or 0,
					Active = false,
					Interactable = false,
				})
				if scaleType == "Slice" then
					image.SliceScale = entry.SliceScale or 1
				end
				if entry.SliceCenter then
					image.SliceCenter = entry.SliceCenter
				end
				if entry.TileSize then
					image.TileSize = entry.TileSize
				end
				image.Parent = target
				table.insert(created, image)
			end
		end
	end
	return created
end

local function HasDecor(slot: string): boolean
	local entries = UIKit.Theme.Decor
	if type(entries) ~= "table" then
		return false
	end
	for _, entry in entries do
		if type(entry) == "table" and entry.Slot == slot then
			return true
		end
	end
	return false
end

-- ════════════════════════════════════════════════════════════════════════════
-- COMPONENTS
-- ════════════════════════════════════════════════════════════════════════════

-- Chunky gradient button.
-- spec: Name, Text, Subtext, Color ("Primary"), Size, Position, AnchorPoint, LayoutOrder, ZIndex,
--       Bevel (0.08), Max (32), TextScale (0.6), Glyph (big single symbol, e.g. "X"),
--       Icon (asset id, shown left of the text), Studs (true), HoverStyle (UIMotion style), Parent
function UIKit.Button(spec): TextButton
	local color = spec.Color or "Primary"
	local button = UIKit.new("TextButton", {
		Name = spec.Name or "Button",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	button:SetAttribute("UIKitButton", true)
	if type(color) == "string" then
		button:SetAttribute("UIKitColor", color)
	end
	if spec.HoverStyle then
		button:SetAttribute("HoverStyle", spec.HoverStyle)
	end
	UIKit.Corner(button, "Button")
	UIKit.Gradient(button, color)
	UIKit.Bevel(button, spec.Bevel or 0.08, nil, color)
	if spec.Studs ~= false then
		UIKit.Studs(button)
	end

	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.7, 0.7), SizeConstraint = Enum.SizeConstraint.RelativeYY, Position = UDim2.fromScale(0.06, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = button })
		UIKit.Text({ Name = "Title", Text = spec.Text or "", AlignX = "Left", Size = UDim2.fromScale(0.62, spec.TextScale or 0.6), Position = UDim2.fromScale(0.34, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = spec.Max or 32, Stroke = 0.11, ShadowRole = "Button", Parent = button })
	elseif spec.Glyph then
		UIKit.Text({ Name = "Icon", Text = spec.Glyph, Size = UDim2.fromScale(1, 0.55), Max = spec.Max or 48, Stroke = 0.08, ShadowRole = "Button", Parent = button })
	elseif spec.Subtext then
		UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.9, 0.46), Position = UDim2.fromScale(0.5, 0.36), Max = spec.Max or 32, Stroke = 0.11, ShadowRole = "Button", Parent = button })
		UIKit.Text({ Name = "Subtext", Text = spec.Subtext, Size = UDim2.fromScale(0.9, 0.32), Position = UDim2.fromScale(0.5, 0.75), Weight = "ExtraBold", Max = math.floor((spec.Max or 32) * 0.75), Stroke = 0.12, ShadowRole = "Button", Parent = button })
	else
		UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.9, spec.TextScale or 0.6), Max = spec.Max or 32, Stroke = 0.11, ShadowRole = "Button", Parent = button })
	end
	UIKit.Decor(button, "ButtonOverlay")

	if spec.Parent then
		button.Parent = spec.Parent
	end
	return button
end

-- Dark (recessed) or Light (subtle raised) container box.
-- spec: Name, Size, Position, AnchorPoint, Style ("Dark" | "Light" | "Solid"), Stroke (0.015), LayoutOrder, ZIndex, Parent
-- Stroke is a fraction of the inset's smaller side: 0.015 suits big side panels / previews (~250 px and up);
-- small wells, pills and bars pass 0.03 (the kit's rows, icon wells and TabBar do).
function UIKit.Inset(spec): Frame
	local style = spec.Style or "Dark"
	local frame = UIKit.new("Frame", {
		Name = spec.Name or "Inset",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	local thickness = spec.Stroke or 0.015
	local surface = UIKit.Theme.Insets[style] or UIKit.Theme.Insets.Dark
	frame.BackgroundColor3 = surface.Color
	frame.BackgroundTransparency = surface.Transparency
	local join = if UIKit.Theme.Corners then Enum.LineJoinMode.Round else Enum.LineJoinMode.Miter
	UIKit.Corner(frame, "Box")
	if style == "Light" then
		UIKit.Stroke(frame, thickness, WHITE, 0.9, "Inner", join)
	else
		UIKit.Stroke(frame, thickness, WHITE, if style == "Solid" then 0.88 else 0.9, "Inner", join)
		UIKit.Stroke(frame, thickness, BLACK, 0, "Outer", join)
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Small coloured tag ("NEW!", "x3", "EQUIPPED", "Upgrade II").
-- spec: Name, Text, Color, Size, Position, AnchorPoint, Rotation, ZIndex, Max, Parent
function UIKit.Pill(spec): Frame
	local pill = UIKit.new("Frame", {
		Name = spec.Name or "Pill",
		Size = spec.Size or UDim2.fromScale(0.4, 0.15),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		Rotation = spec.Rotation or 0,
		ZIndex = spec.ZIndex or 4,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	UIKit.Corner(pill, "Pill")
	UIKit.Gradient(pill, spec.Color or "Primary")
	UIKit.Bevel(pill, spec.Bevel or 0.07, nil, spec.Color or "Primary")
	UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.92, 0.72), Max = spec.Max or 20, Stroke = 0.12, ZIndex = (spec.ZIndex or 4) + 1, ShadowRole = "Pill", Parent = pill })
	if spec.Parent then
		pill.Parent = spec.Parent
	end
	return pill
end

-- Notification badge: tilted yellow circle with a big "!" (WarningLabel on HUD buttons).
-- Give it attribute Wobble for UIMotion idle life, or pulse it in the controller.
-- spec: Name ("WarningLabel"), Text ("!"), Color ("Red"), Size (0.45), Position (0.8, 0.24), AnchorPoint, Rotation (12), ZIndex, LayoutOrder, Parent
function UIKit.Badge(spec)
	local parent = spec.Parent
	local badge = UIKit.new("TextLabel", {
		Name = spec.Name or "WarningLabel",
		Size = spec.Size or UDim2.fromScale(0.45, 0.45),
		Position = spec.Position or UDim2.fromScale(0.8, 0.24),
		AnchorPoint = spec.AnchorPoint or CENTER,
		LayoutOrder = spec.LayoutOrder or 0,
		BackgroundTransparency = 0,
		TextTransparency = 1,
		Rotation = spec.Rotation or 12,
		ZIndex = spec.ZIndex or ((parent and parent:IsA("GuiObject") and parent.ZIndex or 1) + 5),
	})
	UIKit.Gradient(badge, spec.Color or "Red")
	-- Border mode: on a TextLabel a Contextual stroke would outline the (hidden) text instead
	UIKit.Stroke(badge, 0.06, BLACK, 0, "Outer").ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	UIKit.new("UICorner", { CornerRadius = UDim.new(1, 0), Parent = badge })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = badge })
	UIKit.Text({ Name = "Mark", Text = spec.Text or "!", Size = UDim2.fromScale(0.8, 0.8), Max = 60, Stroke = 0.12, ZIndex = badge.ZIndex + 1, Parent = badge })
	if parent then
		badge.Parent = parent
	end
	return badge
end

-- Window shell: translucent body, coloured studded header with (icon +) title + close button.
-- spec: Name, Title, Color (header colour spec, default role "Header"), Icon (asset id) or
--       IconGlyph (emoji), Size, Aspect (W/H), HeaderHeight (fraction of H), Closable (true),
--       Visible (false), Margin, Slash (true), BodyTransparency (theme Body.Transparency; a popup over a
--       window uses ~0.12 so the window behind does not show through), Position, AnchorPoint, ZIndex, LayoutOrder, Parent
-- returns { Frame, Header, Title, Icon, Close, Body }
function UIKit.Panel(spec)
	local aspect = spec.Aspect or ThemeValue("Panel", "Aspect", 1.61)
	local headerHeight = spec.HeaderHeight or ThemeValue("Panel", "HeaderHeight", 0.138)
	local headerColor = spec.Color or "Header"
	local bodyStyle = UIKit.Theme.Body
	local panel = UIKit.new("Frame", {
		Name = spec.Name or "Panel",
		Size = spec.Size or UDim2.fromScale(0.5375, 0.593),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundColor3 = bodyStyle.Color,
		BackgroundTransparency = if type(spec.BodyTransparency) == "number" then spec.BodyTransparency else bodyStyle.Transparency,
		Visible = spec.Visible == true,
		ZIndex = spec.ZIndex or 1,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	panel:SetAttribute("UIWindow", spec.Name or "Panel")
	UIKit.Corner(panel, "Panel")
	UIKit.Stroke(panel, 0.007, WHITE, 0.75, "Inner")
	UIKit.Stroke(panel, 0.008, UIKit.OutlineColor(headerColor), 0, "Outer")
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = panel })

	local header = UIKit.new("Frame", {
		Name = "Header",
		Size = UDim2.fromScale(1, headerHeight),
		Position = UDim2.fromScale(0.5, 0),
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundTransparency = 0,
		ZIndex = 2,
		Parent = panel,
	})
	UIKit.Gradient(header, headerColor)
	UIKit.Bevel(header, 0.055, nil, headerColor)
	local headerBG = UIKit.Studs(header)
	-- Glossy slash in the top-left corner (sized in header heights, so it works at any aspect).
	local headerAspect = aspect / headerHeight
	if headerBG and spec.Slash ~= false then
		UIKit.new("ImageLabel", {
			Name = "Slash",
			Image = UIKit.Asset("Slash"),
			Size = UDim2.fromScale(1.76 / headerAspect, 2.73),
			Position = UDim2.fromScale(0.874 / headerAspect, 0.602),
			ZIndex = 2,
			Parent = headerBG,
		})
	end

	-- Optional icon left of the title (slightly bigger than the bar, like the reference headers).
	local icon
	local titleX = 0.019
	if spec.Icon or spec.IconGlyph then
		local iconSize = 1.15 / headerAspect
		if spec.Icon then
			icon = UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(iconSize, 1.15), Position = UDim2.fromScale(0.015, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 4, Parent = header })
		else
			icon = UIKit.Text({ Name = "Icon", Text = spec.IconGlyph, Size = UDim2.fromScale(iconSize, 0.9), Position = UDim2.fromScale(0.015, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 100, Stroke = 0.05, ZIndex = 4, Parent = header })
		end
		titleX = 0.015 + iconSize + 0.012
	end

	local title = UIKit.Text({
		Name = "Title",
		Text = spec.Title or "Title",
		Size = UDim2.fromScale(0.75 - titleX, 0.545),
		Position = UDim2.fromScale(titleX, 0.5),
		AnchorPoint = Vector2.new(0, 0.5),
		AlignX = "Left",
		Max = 48,
		Stroke = 0.08,
		ShadowRole = "Header",
		ZIndex = 3,
		Parent = header,
	})

	local close
	if spec.Closable ~= false then
		close = UIKit.Button({
			Name = "CloseBtn",
			Color = "Danger",
			HoverStyle = "Bounce,Tilt",
			Glyph = "X",
			Bevel = 0.05,
			Size = UDim2.fromScale(1 / headerAspect, 1),
			Position = UDim2.fromScale(1, 0.5),
			AnchorPoint = Vector2.new(1, 0.5),
			ZIndex = 3,
			Parent = header,
		})
	end

	if HasDecor("PanelBody") then
		local holder = UIKit.new("Frame", {
			Name = "BodyDecor",
			Size = UDim2.fromScale(1, 1 - headerHeight),
			Position = UDim2.fromScale(0.5, 1),
			AnchorPoint = Vector2.new(0.5, 1),
			Active = false,
			Interactable = false,
			ZIndex = 1,
			Parent = panel,
		})
		local panelCorner = panel:FindFirstChildOfClass("UICorner")
		for _, image in UIKit.Decor(holder, "PanelBody") do
			if panelCorner and image.Size == UDim2.fromScale(1, 1) then
				-- Same pixel radius as the window: the corner scale is relative to the smaller side, which is shorter here.
				local radius = panelCorner.CornerRadius
				local scale = radius.Scale * math.min(aspect, 1) / math.min(aspect, 1 - headerHeight)
				UIKit.new("UICorner", { CornerRadius = UDim.new(scale, radius.Offset), Parent = image })
			end
		end
	end

	local body = UIKit.new("Frame", {
		Name = "Body",
		Size = UDim2.fromScale(1, 1 - headerHeight),
		Position = UDim2.fromScale(0.5, 1),
		AnchorPoint = Vector2.new(0.5, 1),
		Parent = panel,
	})
	-- Equal visual margin on all sides: 2.2% of width horizontally, converted for height.
	local margin = spec.Margin or ThemeValue("Panel", "Margin", 0.022)
	UIKit.new("UIPadding", {
		PaddingLeft = UDim.new(margin, 0),
		PaddingRight = UDim.new(margin, 0),
		PaddingTop = UDim.new(margin * aspect / (1 - headerHeight), 0),
		PaddingBottom = UDim.new(margin * aspect / (1 - headerHeight), 0),
		Parent = body,
	})
	-- Root-level decor stays outside the header's studs BG, which FitClip may turn into a clipping CanvasGroup.
	UIKit.Decor(panel, "PanelTop")
	UIKit.Decor(panel, "PanelCorner")
	UIKit.Decor(header, "HeaderOverlay")

	if spec.Parent then
		panel.Parent = spec.Parent
	end
	return { Frame = panel, Header = header, Title = title, Icon = icon, Close = close, Body = body }
end

-- Item card: rarity-coloured studded tile with icon, rarity word and name.
-- spec: Name ("Template"), Rarity, Title, Image, Stroke (tile strokes, 0.025; ~0.015 on a big preview card),
--   Size, Position, AnchorPoint, ZIndex, LayoutOrder, Parent
-- Children (for runtime): Tile, Tile.Icon (ImageLabel), Tile.Glyph (TextLabel, hidden),
--   Tile.Viewport (ViewportFrame, hidden), RarityLabel, NameLabel, Lock (hidden, see SetLocked),
--   Equipped (hidden round check badge, see SetEquipped), EquippedPill (hidden, legacy: use SetEquipped),
--   LevelPill (hidden), Select (hidden selection outline)
local function SafeSequence(color, fallback): ColorSequence
	local ok, sequence = pcall(UIKit.Sequence, color)
	if ok then
		return sequence
	end
	warn("[UIKit] bad colour " .. tostring(color) .. ": " .. tostring(sequence) .. ", using " .. tostring(fallback))
	return UIKit.Sequence(fallback)
end

function UIKit.Card(spec): Frame
	local rarity = spec.Rarity or "Common"
	local info = RarityInfo(rarity)
	if not info then
		warn("[UIKit] Card: unknown rarity '" .. tostring(rarity) .. "', using Common")
		rarity = "Common"
		info = RarityInfo("Common")
	end
	local card = UIKit.new("Frame", {
		Name = spec.Name or "Template",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		ZIndex = spec.ZIndex or 1,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	card:SetAttribute("Rarity", rarity)

	local tile = UIKit.new("Frame", { Name = "Tile", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 0, Parent = card })
	UIKit.Corner(tile, "Tile")
	UIKit.Gradient(tile, info.Gradient)
	local join = if UIKit.Theme.Corners then Enum.LineJoinMode.Round else Enum.LineJoinMode.Miter
	local tileStroke = spec.Stroke or 0.025
	UIKit.Stroke(tile, tileStroke, WHITE, 0.5, "Inner", join).Name = "Highlight"
	UIKit.Stroke(tile, tileStroke, UIKit.OutlineColor(info.Gradient), 0, "Outer", join).Name = "Outline"
	local bg = UIKit.Studs(tile)
	if bg then
		UIKit.new("ImageLabel", { Name = "Shine", Image = UIKit.Asset("Shine"), ImageTransparency = 0.1, Size = UDim2.fromScale(1.6, 1.6), ZIndex = 1, Parent = bg })
	end

	UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Image or UIKit.Asset("Placeholder"), Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.42), ZIndex = 2, Parent = tile })
	UIKit.Text({ Name = "Glyph", Text = "", Size = UDim2.fromScale(0.6, 0.5), Position = UDim2.fromScale(0.5, 0.42), Max = 100, Stroke = 0.04, ZIndex = 2, Parent = tile }).Visible = false
	UIKit.new("ViewportFrame", { Name = "Viewport", Size = UDim2.fromScale(0.86, 0.72), Position = UDim2.fromScale(0.5, 0.41), BackgroundTransparency = 1, Ambient = ThemeValue("Surfaces", "ViewportAmbient", Color3.fromRGB(200, 200, 200)), LightColor = WHITE, LightDirection = Vector3.new(-1, -1.5, -1), ZIndex = 2, Visible = false, Parent = tile })

	UIKit.Text({ Name = "RarityLabel", Text = rarity, Weight = "ExtraBold", Size = UDim2.fromScale(0.92, 0.13), Position = UDim2.fromScale(0.5, 0.775), Max = 22, Stroke = 0.12, Gradient = info.Text, ZIndex = 3, Parent = tile })
	UIKit.Text({ Name = "NameLabel", Text = spec.Title or "Item Name", Size = UDim2.fromScale(0.92, 0.15), Position = UDim2.fromScale(0.5, 0.9), Max = 26, Stroke = 0.12, ZIndex = 3, Parent = tile })

	-- Locked state (UIKit.SetLocked), built in the Veil look: see LOCK_LOOK.
	local veil = LOCK_LOOK.Veil
	local lock = UIKit.new("Frame", { Name = "Lock", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLACK, BackgroundTransparency = veil.Transparency, ZIndex = 5, Visible = false, Parent = tile })
	UIKit.Corner(lock, "Tile")
	UIKit.new("UIGradient", { Name = "Fill", Color = SafeSequence(ThemeValue("Lock", "Color", LOCK_COLOR_DEFAULT), LOCK_COLOR_DEFAULT), Rotation = 90, Enabled = false, Parent = lock })
	UIKit.Text({ Name = "Mark", Text = "?", Size = MARK_DEFAULT.Size, Position = MARK_DEFAULT.Position, Max = MARK_DEFAULT.Max, Stroke = 0.06, Color = Color3.fromRGB(200, 200, 200), ZIndex = 6, Parent = lock }).Visible = false
	local lockIcon = UIKit.new("ImageLabel", { Name = "Icon", Image = UIKit.Asset("Lock"), Size = veil.IconSize, SizeConstraint = veil.IconAxis, Position = veil.IconPosition, ZIndex = 6, Parent = lock })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = lockIcon })
	UIKit.Text({ Name = "Requirement", Text = "", Size = UDim2.fromScale(0.92, 0.13), Position = veil.TextPosition, Max = 22, Stroke = 0.12, ZIndex = 6, Parent = lock }).Visible = false
	UIKit.Decor(tile, "CardOverlay")

	-- Legacy equipped look (kept for old controllers); new code uses UIKit.SetEquipped (Equipped badge below).
	UIKit.Pill({ Name = "EquippedPill", Text = "EQUIPPED", Color = "Primary", Size = UDim2.fromScale(0.78, 0.15), Position = UDim2.fromScale(0.5, 0.02), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 7, Parent = card }).Visible = false
	UIKit.Pill({ Name = "LevelPill", Text = "BASE", Color = "Upgrade", Size = UDim2.fromScale(0.5, 0.14), Position = UDim2.fromScale(0.04, 0.04), AnchorPoint = Vector2.new(0, 0), ZIndex = 7, Parent = card }).Visible = false

	local select = UIKit.new("Frame", { Name = "Select", Size = UDim2.fromScale(1, 1), ZIndex = 8, Visible = false, Parent = card })
	UIKit.Stroke(select, 0.045, WHITE, 0, "Outer", Enum.LineJoinMode.Miter)

	-- Equipped badge (UIKit.SetEquipped): round Primary check, 0.34 of the card width, centre (0.9, 0.1), above Select.
	local equipped = UIKit.new("Frame", { Name = "Equipped", Size = UDim2.fromScale(0.34, 0.34), SizeConstraint = Enum.SizeConstraint.RelativeXX, Position = EQUIPPED_POSITION, BackgroundTransparency = 0, ZIndex = 9, Visible = false, Parent = card })
	UIKit.new("UICorner", { CornerRadius = UDim.new(0.5, 0), Parent = equipped })
	UIKit.Gradient(equipped, "Primary")
	UIKit.Bevel(equipped, 0.08, nil, "Primary")
	UIKit.new("ImageLabel", { Name = "Check", Image = UIKit.Asset("Check"), Size = UDim2.fromScale(0.7, 0.7), ZIndex = 10, Parent = equipped })

	if spec.Parent then
		card.Parent = spec.Parent
	end
	return card
end

-- Scrolling grid of square-ish cells. Cells keep their aspect on every screen.
-- spec: Name, Size, Position, AnchorPoint, Columns (5), CellAspect (cell W/H, 1), Gap (0.02), ZIndex, LayoutOrder, Parent
function UIKit.ScrollGrid(spec): ScrollingFrame
	local columns = spec.Columns or 5
	local gap = spec.Gap or 0.02
	local scroll = UIKit.new("ScrollingFrame", {
		Name = spec.Name or "Grid",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		ScrollBarThickness = 5,
		ScrollBarImageColor3 = WHITE,
		ScrollBarImageTransparency = 0.4,
		-- The bar takes its width from the canvas only while it shows: cells fill the width without a bar.
		VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		CanvasSize = UDim2.new(),
		ClipsDescendants = true,
		Selectable = false,
		ZIndex = spec.ZIndex or 1,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	local side = 0.012 -- keeps outer strokes from being clipped
	-- Scale cell sizes are relative to the box inside the UIPadding, so the side padding is not subtracted again.
	local cell = (1 - gap * (columns - 1)) / columns
	local grid = UIKit.new("UIGridLayout", {
		CellSize = UDim2.fromScale(cell, 1),
		CellPadding = UDim2.new(gap, 0, 0, 8),
		SortOrder = Enum.SortOrder.LayoutOrder,
		HorizontalAlignment = Enum.HorizontalAlignment.Left,
		Parent = scroll,
	})
	-- A UIAspectRatioConstraint under a UIGridLayout applies to every cell (cell W/H = CellAspect).
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = spec.CellAspect or 1, Parent = grid })
	-- Top / bottom padding and row gap stay in pixels: room for the cells' outer strokes at any size.
	UIKit.new("UIPadding", {
		PaddingLeft = UDim.new(side, 0),
		PaddingRight = UDim.new(side, 0),
		PaddingTop = UDim.new(0, 6),
		PaddingBottom = UDim.new(0, 8),
		Parent = scroll,
	})
	if spec.Parent then
		scroll.Parent = spec.Parent
	end
	return scroll
end

-- A selected tab in (nearly) the Disabled colour is invisible next to the unselected ones: warn once per theme + colour.
local checkedTabColors = {}
local function SampleSequence(sequence: ColorSequence, t: number): Color3
	local points = sequence.Keypoints
	for index = 2, #points do
		local a, b = points[index - 1], points[index]
		if t <= b.Time then
			return a.Value:Lerp(b.Value, if b.Time > a.Time then (t - a.Time) / (b.Time - a.Time) else 0)
		end
	end
	return points[#points].Value
end
local function CheckTabColor(color)
	local key = tostring(UIKit.Theme.Name) .. "|" .. (if type(color) == "string" then color else tostring(color))
	if checkedTabColors[key] then
		return
	end
	checkedTabColors[key] = true
	local okTab, tab = pcall(UIKit.Sequence, color)
	local okOff, off = pcall(UIKit.Sequence, "Disabled")
	if not (okTab and okOff) then
		return
	end
	local worst = 0
	for _, t in { 0, 0.5, 1 } do
		local a, b = SampleSequence(tab, t), SampleSequence(off, t)
		worst = math.max(worst, math.abs(a.R - b.R), math.abs(a.G - b.G), math.abs(a.B - b.B))
	end
	if worst < 0.08 then
		warn(("[UIKit] TabBar: tab colour '%s' looks like Disabled (unselected tabs) in theme '%s': the selected tab will not stand out. Use \"Secondary\" or the window's accent."):format(tostring(color), tostring(UIKit.Theme.Name)))
	end
end

-- Row of tab buttons in a light inset bar. Tabs: { {Name, Text, Color}, ... }
function UIKit.TabBar(spec): Frame
	local bar = UIKit.Inset({ Name = spec.Name or "TabBar", Style = "Light", Stroke = spec.Stroke or 0.03, Size = spec.Size, Position = spec.Position, AnchorPoint = spec.AnchorPoint, ZIndex = spec.ZIndex, LayoutOrder = spec.LayoutOrder, Parent = spec.Parent })
	UIKit.new("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0.015, 0),
		SortOrder = Enum.SortOrder.LayoutOrder,
		Parent = bar,
	})
	local count = #spec.Tabs
	local width = (0.97 - 0.015 * (count - 1)) / count
	for index, tab in spec.Tabs do
		local button = UIKit.Button({ Name = tab.Name, Text = tab.Text, Color = tab.Color or "Secondary", Size = UDim2.fromScale(width, 0.78), LayoutOrder = index, Parent = bar })
		button:SetAttribute("TabColor", tab.Color or "Secondary")
		CheckTabColor(tab.Color or "Secondary")
	end
	return bar
end

-- Light rays behind a reward. Attribute Spin (deg/s) = UIMotion spins it while it is on screen.
-- spec: Name, Image, Color (Color3), Transparency (0.2), Size (UDim2, default fromScale(1.4, 1.4); a number n = fromScale(n, n)), Position, AnchorPoint, ZIndex, LayoutOrder, Spin (20; 0 = static), Parent
function UIKit.Sunray(spec): ImageLabel
	local size = spec.Size
	if type(size) == "number" then
		size = UDim2.fromScale(size, size)
	end
	local ray = UIKit.new("ImageLabel", {
		Name = spec.Name or "Sunray",
		Image = spec.Image or UIKit.Asset("Sunray"),
		ImageColor3 = spec.Color or WHITE,
		ImageTransparency = spec.Transparency or 0.2,
		Size = size or UDim2.fromScale(1.4, 1.4),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		ZIndex = spec.ZIndex or 1,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	ray:SetAttribute("Spin", spec.Spin or 20)
	if spec.Parent then
		ray.Parent = spec.Parent
	end
	return ray
end

-- Full-screen dim layer for modals. Active = true swallows clicks behind it.
-- zIndex (default 0): with ZIndexBehavior Sibling a 0 draws under the HUD, so nothing is dimmed. Put it between
-- the HUD and the modal: K.Dimmer(gui, 0.4, 9) + K.Panel{..., ZIndex = 10}.
function UIKit.Dimmer(parent: Instance, transparency: number?, zIndex: number?): Frame
	return UIKit.new("Frame", {
		Name = "Dimmer",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = BLACK,
		BackgroundTransparency = transparency or 0.35,
		Active = true,
		ZIndex = zIndex or 0,
		Parent = parent,
	})
end

-- ════════════════════════════════════════════════════════════════════════════
-- BUILD-TIME FINALISATION (Studio)
-- ════════════════════════════════════════════════════════════════════════════

-- Makes stud density identical across a whole window: every Studs image becomes an element-sized
-- tile whose TileSize = the texture fitted to the WINDOW (the template convention), and every BG
-- container gets the cheapest rotation-safe class (UIKit.FitClip). Also upgrades legacy studs
-- (big cropped image in a clipping BG). Needs AbsoluteSize, so the window must be visible inside
-- an enabled ScreenGui (see UIKit.WithVisible). Returns the number of stud images.
function UIKit.FinalizeStuds(window: GuiObject): number
	local windowSize = window.AbsoluteSize
	if windowSize.X < 1 or windowSize.Y < 1 then
		warn("[UIKit] FinalizeStuds: window has no AbsoluteSize (make it visible first)")
		return 0
	end
	local tile = StudsTile(windowSize)
	local count = 0
	local containers = {}
	for _, item in window:GetDescendants() do
		if item:IsA("ImageLabel") and item.Name == "Studs" then
			local holder = item.Parent
			local owner = holder and holder.Parent
			if owner and owner:IsA("GuiObject") then
				local size = owner.AbsoluteSize
				if size.X > 0 and size.Y > 0 then
					UIKit.TileStuds(item, tile, size)
					count += 1
				end
			end
		elseif item.Name == "BG" and (item.ClassName == "Frame" or item.ClassName == "CanvasGroup") then
			table.insert(containers, item)
		end
	end
	for _, bg in containers do
		UIKit.FitClip(bg)
	end
	return count
end

-- Temporarily shows `window` (and enables its ScreenGui / ancestors), runs fn, restores.
-- Returns fn's results: local count = K.WithVisible(win, function() return K.FinalizeStuds(win) end)
function UIKit.WithVisible(window: GuiObject, fn: () -> ...any): ...any
	local restore = {}
	local node: Instance? = window
	while node and node ~= game do
		if node:IsA("GuiObject") then
			restore[node] = { "Visible", node.Visible }
			node.Visible = true
		elseif node:IsA("LayerCollector") then
			restore[node] = { "Enabled", (node :: any).Enabled }
			;(node :: any).Enabled = true
		end
		node = node.Parent
	end
	task.wait()
	local results = table.pack(pcall(fn))
	for inst, pair in restore do
		(inst :: any)[pair[1]] = pair[2]
	end
	if not results[1] then
		error(results[2], 0)
	end
	return table.unpack(results, 2, results.n)
end

-- ════════════════════════════════════════════════════════════════════════════
-- MORE COMPONENTS (reference pack: shop rows, stats, banners, progress, HUD tiles...)
-- ════════════════════════════════════════════════════════════════════════════

local MUTED = Color3.fromRGB(205, 212, 222)

-- Coloured box: promo banner, gamepass card, coloured strip inside a window.
-- spec: Name, Color ("Secondary"), Size, Position, AnchorPoint, Rotation (gradient, 90),
--       Bevel (0.03), Studs (true), LayoutOrder, ZIndex, Parent
function UIKit.Surface(spec): Frame
	local color = spec.Color or "Secondary"
	local frame = UIKit.new("Frame", {
		Name = spec.Name or "Surface",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	UIKit.Corner(frame, "Box")
	UIKit.Gradient(frame, color, spec.Rotation)
	UIKit.Bevel(frame, spec.Bevel or 0.03, nil, color)
	if spec.Studs ~= false then
		UIKit.Studs(frame)
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Big outlined title with gradient fill ("LUCKY BLOCK!", "Mythic Spawned!", timers, prices).
-- spec: as UIKit.Text, plus Gradient ("TextGold"); StrokeColor defaults to a dark shade of it.
function UIKit.FancyText(spec): TextLabel
	local copy = table.clone(spec)
	copy.Gradient = spec.Gradient or "TextGold"
	copy.Stroke = spec.Stroke or 0.14
	copy.Max = spec.Max or 64
	if copy.StrokeColor == nil then
		local points = UIKit.Sequence(copy.Gradient).Keypoints
		local h, s, v = points[#points].Value:ToHSV()
		copy.StrokeColor = Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.3)
	end
	return UIKit.Text(copy)
end

-- Tilted promo sticker ("OP", "OP DEAL", "67% Off, Buy Now!").
function UIKit.Sticker(spec): TextLabel
	local copy = table.clone(spec)
	copy.Name = spec.Name or "Sticker"
	copy.Gradient = spec.Gradient or "TextPink"
	copy.Rotation = spec.Rotation or -12
	copy.ZIndex = spec.ZIndex or 6
	copy.Max = spec.Max or 40
	return UIKit.FancyText(copy)
end

-- Square dark well with slow rays behind an icon (shop rows, rewards).
local function IconWell(parent: Instance, spec, size: UDim2, position: UDim2, anchor: Vector2)
	local well = UIKit.Inset({ Name = "IconWell", Style = "Dark", Stroke = 0.03, Size = size, Position = position, AnchorPoint = anchor, Parent = parent })
	well.ClipsDescendants = true
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = well })
	if spec.Rays ~= false then
		UIKit.Sunray({ Color = spec.RayColor or WHITE, Transparency = 0.6, Size = UDim2.fromScale(1.5, 1.5), Spin = 12, Parent = well })
	end
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.78, 0.78), ZIndex = 3, Parent = well })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.75, 0.75), Max = 100, Stroke = 0.04, ZIndex = 3, Parent = well })
	end
	return well
end

-- Shop / offer row: icon well, title + description, stacked buttons on the right.
-- spec: Name, Title, Description, Icon | Glyph, RayColor, Rays (true),
--       Buttons = { {Name, Text, Subtext, Color, Icon}, ... }, Aspect (row W/H, 4.4),
--       ButtonsWidth (0.26), Style ("Solid"), Size, Position, AnchorPoint, ZIndex, LayoutOrder, Parent
function UIKit.ListRow(spec): Frame
	local aspect = spec.Aspect or 4.4
	local row = UIKit.Inset({ Name = spec.Name or "Row", Style = spec.Style or "Solid", Stroke = 0.02, Size = spec.Size or UDim2.fromScale(1, 1), Position = spec.Position, AnchorPoint = spec.AnchorPoint, ZIndex = spec.ZIndex, LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local wellHeight = 0.8
	IconWell(row, spec, UDim2.fromScale(wellHeight / aspect, wellHeight), UDim2.fromScale(0.025, 0.5), Vector2.new(0, 0.5))

	local buttons = spec.Buttons or {}
	local infoX = 0.025 + wellHeight / aspect + 0.025
	local buttonsWidth = if #buttons > 0 then (spec.ButtonsWidth or 0.26) else 0
	local infoWidth = 1 - infoX - buttonsWidth - 0.05
	UIKit.Text({ Name = "Title", Text = spec.Title or "Title", AlignX = "Left", Size = UDim2.fromScale(infoWidth, 0.28), Position = UDim2.fromScale(infoX, 0.1), AnchorPoint = Vector2.zero, Max = 36, Stroke = 0.1, Parent = row })
	UIKit.Text({ Name = "Description", Text = spec.Description or "", Weight = "Bold", Color = ThemeValue("Text", "Muted", MUTED), AlignX = "Left", AlignY = "Top", Size = UDim2.fromScale(infoWidth, 0.48), Position = UDim2.fromScale(infoX, 0.42), AnchorPoint = Vector2.zero, Max = 20, Stroke = 0.12, Parent = row })

	if #buttons > 0 then
		local column = UIKit.new("Frame", { Name = "Buttons", Size = UDim2.fromScale(buttonsWidth, 0.82), Position = UDim2.fromScale(0.975, 0.5), AnchorPoint = Vector2.new(1, 0.5), Parent = row })
		UIKit.new("UIListLayout", { Padding = UDim.new(0.08, 0), VerticalAlignment = Enum.VerticalAlignment.Center, HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Parent = column })
		for index, buttonSpec in buttons do
			local copy = table.clone(buttonSpec)
			copy.Size = UDim2.fromScale(1, (1 - 0.08 * (#buttons - 1)) / #buttons)
			copy.LayoutOrder = index
			copy.Parent = column
			UIKit.Button(copy)
		end
	end
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Label / value row (stats screen, leaderboard line).
-- spec: Name, Icon | Glyph, Label, Value, Aspect (6), Style ("Solid"), Size, Position, AnchorPoint, ZIndex, LayoutOrder, Parent
function UIKit.StatRow(spec): Frame
	local aspect = spec.Aspect or 6
	local row = UIKit.Inset({ Name = spec.Name or "StatRow", Style = spec.Style or "Solid", Stroke = 0.03, Size = spec.Size or UDim2.fromScale(1, 1), Position = spec.Position, AnchorPoint = spec.AnchorPoint, ZIndex = spec.ZIndex, LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local iconWidth = 0.72 / aspect
	local hasIcon = spec.Icon ~= nil or spec.Glyph ~= nil
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(iconWidth, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = row })
	elseif spec.Glyph then
		UIKit.Text({ Name = "Icon", Text = spec.Glyph, Size = UDim2.fromScale(iconWidth, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 100, Stroke = 0.04, Parent = row })
	end
	local x = if hasIcon then 0.03 + iconWidth + 0.025 else 0.04
	UIKit.Text({ Name = "Label", Text = spec.Label or "Label:", AlignX = "Left", Size = UDim2.fromScale(0.62 - x, 0.5), Position = UDim2.fromScale(x, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 36, Parent = row })
	UIKit.Text({ Name = "Value", Text = spec.Value or "0", AlignX = "Right", Size = UDim2.fromScale(0.34, 0.5), Position = UDim2.fromScale(0.965, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 36, Parent = row })
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Player row (gift / invite / trade lists).
-- spec: Name, DisplayName, Username, Image, Button ({Text, Color} or false), Aspect (5.2), Size,
--       Position, AnchorPoint, ZIndex, LayoutOrder, Parent
function UIKit.AvatarRow(spec): Frame
	local aspect = spec.Aspect or 5.2
	local row = UIKit.Inset({ Name = spec.Name or "PlayerRow", Style = "Solid", Stroke = 0.025, Size = spec.Size or UDim2.fromScale(1, 1), Position = spec.Position, AnchorPoint = spec.AnchorPoint, ZIndex = spec.ZIndex, LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local avatar = UIKit.new("ImageLabel", { Name = "Avatar", Image = spec.Image or "", BackgroundTransparency = 0, BackgroundColor3 = ThemeValue("Surfaces", "AvatarBG", Color3.fromRGB(235, 235, 235)), Size = UDim2.fromScale(0.72 / aspect, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = row })
	UIKit.Corner(avatar, "Box")
	UIKit.Stroke(avatar, 0.04, BLACK, 0, "Outer")
	local x = 0.03 + 0.72 / aspect + 0.025
	UIKit.Text({ Name = "DisplayName", Text = spec.DisplayName or "Player", AlignX = "Left", Size = UDim2.fromScale(0.45, 0.36), Position = UDim2.fromScale(x, 0.4), AnchorPoint = Vector2.new(0, 0.5), Max = 32, Parent = row })
	UIKit.Text({ Name = "Username", Text = "@" .. (spec.Username or "player"), Weight = "Bold", Color = ThemeValue("Text", "Muted", MUTED), AlignX = "Left", Size = UDim2.fromScale(0.45, 0.2), Position = UDim2.fromScale(x, 0.72), AnchorPoint = Vector2.new(0, 0.5), Max = 18, Stroke = 0.12, Parent = row })
	if spec.Button ~= false then
		local buttonSpec = spec.Button or {}
		UIKit.Button({ Name = buttonSpec.Name or "ActionBtn", Text = buttonSpec.Text or "Gift", Color = buttonSpec.Color or "Info", Size = UDim2.fromScale(0.27, 0.6), Position = UDim2.fromScale(0.97, 0.5), AnchorPoint = Vector2.new(1, 0.5), Parent = row })
	end
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Progress bar: dark track, gradient fill, centred label, optional round badge on the left.
-- spec: Name, Fill (0..1), Color ("Primary"), Text, Icon (badge image), TrackColor, Bevel (0.08),
--       Size, Position, AnchorPoint, LayoutOrder, ZIndex, Max, Parent
-- Children: Fill, Label. Update with UIKit.SetProgress (or UIMotion.Numbers.Progress).
-- The track is a CanvasGroup (owner rule 2026-11-22): it clips Fill to the rounded shape, so the
-- fill never pokes out of the corners. Its strokes are Round. The Badge would be clipped too, so it
-- is a sibling "<Name>Badge" placed on the track's left edge (needs spec.Parent, else it stays inside).
function UIKit.ProgressBar(spec): CanvasGroup
	local color = spec.Color or "Primary"
	local track = UIKit.new("CanvasGroup", {
		Name = spec.Name or "Progress",
		Size = spec.Size or UDim2.fromScale(1, 0.1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundColor3 = spec.TrackColor or ThemeValue("Surfaces", "Track", Color3.fromRGB(22, 28, 36)),
		BackgroundTransparency = 0.1,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	UIKit.Corner(track, "Pill")
	UIKit.Stroke(track, spec.Bevel or 0.08, UIKit.OutlineColor(color), 0, "Outer", Enum.LineJoinMode.Round).Name = "Outline"
	local fill = UIKit.new("Frame", { Name = "Fill", Size = UDim2.fromScale(math.clamp(spec.Fill or 0.5, 0, 1), 1), Position = UDim2.fromScale(0, 0.5), AnchorPoint = Vector2.new(0, 0.5), BackgroundTransparency = 0, ZIndex = 2, Parent = track })
	UIKit.Corner(fill, "Pill")
	UIKit.Gradient(fill, color)
	UIKit.Stroke(fill, spec.Bevel or 0.08, WHITE, 0.65, "Inner").Name = "Highlight"
	UIKit.Text({ Name = "Label", Text = spec.Text or "", Size = UDim2.fromScale(0.94, 0.62), Max = spec.Max or 24, ZIndex = 3, Parent = track })
	if spec.Icon then
		-- outside the CanvasGroup (it would clip the badge): same parent, centred on the track's left edge
		local p, s, a = track.Position, track.Size, track.AnchorPoint
		local badge = UIKit.new("ImageLabel", {
			Name = track.Name .. "Badge",
			Image = spec.Icon,
			BackgroundTransparency = 0,
			BackgroundColor3 = ThemeValue("Surfaces", "BadgeBG", Color3.fromRGB(240, 240, 240)),
			Size = UDim2.new(s.Y.Scale * 1.35, s.Y.Offset * 1.35, s.Y.Scale * 1.35, s.Y.Offset * 1.35),
			SizeConstraint = Enum.SizeConstraint.RelativeYY,
			Position = UDim2.new(p.X.Scale - s.X.Scale * a.X, p.X.Offset - s.X.Offset * a.X, p.Y.Scale + s.Y.Scale * (0.5 - a.Y), p.Y.Offset + s.Y.Offset * (0.5 - a.Y)),
			ZIndex = track.ZIndex + 4,
			LayoutOrder = track.LayoutOrder,
		})
		UIKit.new("UICorner", { CornerRadius = UDim.new(0.5, 0), Parent = badge })
		UIKit.Stroke(badge, 0.06, UIKit.OutlineColor(color), 0, "Outer")
		if spec.Parent then
			badge.Parent = spec.Parent
		else
			warn("[UIKit] ProgressBar with Icon needs spec.Parent; the badge stays inside the track and gets clipped")
			badge.Parent = track
		end
	end
	if spec.Parent then
		track.Parent = spec.Parent
	end
	return track
end

-- Square HUD menu tile (Store / Quests / Config): coloured tile, icon, caps label.
-- spec: Name, Text, Icon | Glyph, Color ("Info"), HoverStyle ("Bounce,IconWiggle"), Size, Position, AnchorPoint, ZIndex, LayoutOrder, Parent
function UIKit.HUDTile(spec): TextButton
	local color = spec.Color or "Info"
	local tile = UIKit.new("TextButton", {
		Name = spec.Name or "Tile",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	tile:SetAttribute("UIKitButton", true)
	tile:SetAttribute("HoverStyle", spec.HoverStyle or "Bounce,IconWiggle")
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = tile })
	UIKit.Corner(tile, "Tile")
	UIKit.Gradient(tile, color)
	UIKit.Bevel(tile, 0.05, nil, color)
	UIKit.Studs(tile, 0.3)
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.74, 0.74), Position = UDim2.fromScale(0.5, 0.44), ZIndex = 3, Parent = tile })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.62, 0.55), Position = UDim2.fromScale(0.5, 0.42), Max = 100, Stroke = 0.04, ZIndex = 3, Parent = tile })
	end
	UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(1.05, 0.26), Position = UDim2.fromScale(0.5, 0.86), Max = 22, Stroke = 0.14, ZIndex = 4, Parent = tile })
	if spec.Parent then
		tile.Parent = spec.Parent
	end
	return tile
end

-- Active boost icon with a multiplier ("X2", bottom-right) and an optional timer under it.
-- Both labels hang outside the frame (Count to x 1.08, Timer 1.5 wide below): keep free space around it.
-- spec: Name, Icon | Glyph, Count, Timer, Size, Position, AnchorPoint, ZIndex, LayoutOrder, Parent
function UIKit.BoostIcon(spec): Frame
	local frame = UIKit.new("Frame", { Name = spec.Name or "Boost", Size = spec.Size or UDim2.fromScale(1, 1), Position = spec.Position or UDim2.fromScale(0.5, 0.5), AnchorPoint = spec.AnchorPoint or CENTER, ZIndex = spec.ZIndex or 1, LayoutOrder = spec.LayoutOrder or 0 })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = frame })
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.9, 0.9), ZIndex = 2, Parent = frame })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.85, 0.85), Max = 100, Stroke = 0.04, Parent = frame })
	end
	if spec.Count then
		UIKit.Text({ Name = "Count", Text = spec.Count, AlignX = "Right", Size = UDim2.fromScale(0.75, 0.36), Position = UDim2.fromScale(1.08, 0.98), AnchorPoint = Vector2.new(1, 1), Max = 30, Stroke = 0.14, ZIndex = 3, Parent = frame })
	end
	if spec.Timer then
		UIKit.Text({ Name = "Timer", Text = spec.Timer, Weight = "ExtraBold", Size = UDim2.fromScale(1.5, 0.28), Position = UDim2.fromScale(0.5, 1.14), Max = 22, Stroke = 0.14, ZIndex = 3, Parent = frame })
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Full-width announcement strip with faded edges ("NEW BRAINROT / Chef Crabacadabra").
-- spec: Name, Title, Subtitle, Hint (string, default "(click anywhere to continue)"; false = none),
--       Gradient ("TextPurple"), Size, Position, AnchorPoint, ZIndex (10), LayoutOrder, Parent
-- Children: Title, Subtitle, Hint, Viewport (put a model in it for a 3D preview).
function UIKit.Toast(spec): Frame
	local z = spec.ZIndex or 10
	local strip = UIKit.new("Frame", { Name = spec.Name or "Toast", Size = spec.Size or UDim2.fromScale(1, 0.22), Position = spec.Position or UDim2.fromScale(0.5, 0.5), AnchorPoint = spec.AnchorPoint or CENTER, LayoutOrder = spec.LayoutOrder or 0, BackgroundColor3 = BLACK, BackgroundTransparency = 0, ZIndex = z })
	local fade = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.22, 0.4),
		NumberSequenceKeypoint.new(0.78, 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	UIKit.Gradient(strip, { Flat = BLACK }, 0, fade)
	for _, y in { 0, 1 } do
		local line = UIKit.new("Frame", { Name = "Line", Size = UDim2.new(1, 0, 0, 2), Position = UDim2.fromScale(0.5, y), BackgroundTransparency = 0, ZIndex = z, Parent = strip })
		UIKit.Gradient(line, { Flat = WHITE }, 0, NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.35), NumberSequenceKeypoint.new(1, 1) }))
	end
	UIKit.new("ViewportFrame", { Name = "Viewport", BackgroundTransparency = 1, Size = UDim2.fromScale(0.22, 1.7), Position = UDim2.fromScale(0.24, 0.5), ZIndex = z + 1, Parent = strip })
	UIKit.FancyText({ Name = "Title", Text = spec.Title or "NEW ITEM", Gradient = spec.Gradient or "TextPurple", Size = UDim2.fromScale(0.5, 0.3), Position = UDim2.fromScale(0.58, 0.25), Max = 48, ZIndex = z + 1, Parent = strip })
	UIKit.Text({ Name = "Subtitle", Text = spec.Subtitle or "Item Name", Size = UDim2.fromScale(0.5, 0.25), Position = UDim2.fromScale(0.58, 0.55), Max = 40, ZIndex = z + 1, Parent = strip })
	if spec.Hint ~= false then
		UIKit.Text({ Name = "Hint", Text = spec.Hint or "(click anywhere to continue)", Weight = "ExtraBold", Color = ThemeValue("Text", "Muted", MUTED), Size = UDim2.fromScale(0.5, 0.16), Position = UDim2.fromScale(0.58, 0.8), Max = 26, ZIndex = z + 1, Parent = strip })
	end
	if spec.Parent then
		strip.Parent = spec.Parent
	end
	return strip
end

-- ════════════════════════════════════════════════════════════════════════════
-- SETTERS (LocalScripts) — state changes without animation; UIMotion animates them.
-- ════════════════════════════════════════════════════════════════════════════

-- Recolours a button / pill / surface (its direct UIGradient + tinted outline if any).
function UIKit.SetColor(target: GuiObject, color)
	local gradient = target:FindFirstChildOfClass("UIGradient")
	if gradient then
		gradient.Color = UIKit.Sequence(color)
	end
	if target:GetAttribute("TintedOutline") then
		local holder = target:FindFirstChild("Container") or target
		local outline = holder:FindFirstChild("Outline")
		if outline then
			local points = UIKit.Sequence(color).Keypoints
			local h, s, v = points[#points].Value:ToHSV()
			outline.Color = Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.42)
		end
	end
	if type(color) == "string" then
		target:SetAttribute("UIKitColor", color)
	end
end

-- Enabled = coloured & clickable, disabled = "Disabled" role colour (layout stays stable).
-- Re-enabling uses enabledColor, else the button's own colour from before it was disabled
-- (attribute EnabledColor, saved from UIKitColor), else "Primary".
function UIKit.SetEnabled(button: GuiButton, enabled: boolean, enabledColor: string?)
	button.Active = enabled
	button.AutoButtonColor = false
	if enabledColor then
		button:SetAttribute("EnabledColor", enabledColor)
	elseif not enabled and not button:GetAttribute("Disabled") then
		local own = button:GetAttribute("UIKitColor")
		if type(own) == "string" and own ~= "Disabled" then
			button:SetAttribute("EnabledColor", own)
		end
	end
	button:SetAttribute("Disabled", not enabled)
	UIKit.SetColor(button, if enabled then (button:GetAttribute("EnabledColor") or "Primary") else "Disabled")
end

function UIKit.SetTabSelected(button: GuiButton, selected: boolean)
	if selected then
		CheckTabColor(button:GetAttribute("TabColor") or "Secondary")
	end
	UIKit.SetColor(button, if selected then (button:GetAttribute("TabColor") or "Secondary") else "Disabled")
	button:SetAttribute("Selected", selected)
	local title = button:FindFirstChild("Title")
	if title then
		title.TextColor3 = if selected then ThemeValue("Text", "Color", WHITE) else ThemeValue("Surfaces", "TabTextOff", Color3.fromRGB(225, 225, 225))
	end
end

-- Recolours a UIKit.Card for a rarity. Unknown rarity: warning, Common (attribute, colours and label).
function UIKit.ApplyRarity(card: Instance, rarity: string)
	local info = RarityInfo(rarity)
	if not info then
		warn("[UIKit] ApplyRarity: unknown rarity '" .. tostring(rarity) .. "', using Common")
		rarity = "Common"
		info = RarityInfo("Common")
	end
	card:SetAttribute("Rarity", rarity)
	local tile = card:FindFirstChild("Tile") or card
	local gradient = tile:FindFirstChildOfClass("UIGradient")
	if gradient then
		gradient.Color = UIKit.Sequence(info.Gradient)
	end
	local outline = tile:FindFirstChild("Outline")
	if outline then
		outline.Color = UIKit.OutlineColor(info.Gradient)
	end
	local label = tile:FindFirstChild("RarityLabel", true)
	if label then
		label.Text = rarity
		local textGradient = label:FindFirstChildOfClass("UIGradient")
		if textGradient then
			textGradient.Color = UIKit.Sequence(info.Text)
		end
	end
end

-- Locks / unlocks a UIKit.Card. opts: Style ("Veil" | "Secret" | "Cover", theme Lock.Style), Text (requirement, e.g. "LVL 10"),
-- Color (fill of Cover / Secret). Veil = visible but locked: reward dimmed but readable, small lock badge, Text replaces
-- the rarity word. Secret = not discovered yet: neutral fill (theme Lock.SecretColor), big "?", no lock, item hidden.
-- Cover = opaque colour block (theme Lock.Color, "Dark") + big lock: explicit / legacy.
function UIKit.SetLocked(card: Instance, locked: boolean, opts)
	opts = opts or {}
	local tile = card:FindFirstChild("Tile") or card
	local lock = tile:FindFirstChild("Lock")
	if not lock then
		warn("[UIKit] SetLocked: " .. card:GetFullName() .. " has no Lock child")
		return
	end
	card:SetAttribute("Locked", if locked then true else false)
	local style = "Veil"
	if locked then
		style = opts.Style or ThemeValue("Lock", "Style", "Veil")
		if not LOCK_STYLES[style] then
			warn("[UIKit] SetLocked: unknown style '" .. tostring(style) .. "', using Veil")
			style = "Veil"
		end
	end
	local text = if locked then opts.Text else nil
	local cover = style == "Cover"
	local secret = style == "Secret"
	local opaque = cover or secret
	local fillSpec, fillDefault = nil, LOCK_COLOR_DEFAULT
	if secret then
		fillDefault = LOCK_SECRET_DEFAULT
		fillSpec = opts.Color or ThemeValue("Lock", "SecretColor", LOCK_SECRET_DEFAULT)
	elseif cover then
		fillSpec = opts.Color or ThemeValue("Lock", "Color", LOCK_COLOR_DEFAULT)
	end
	local gradient = lock:FindFirstChildOfClass("UIGradient")
	if opaque and not gradient then
		gradient = UIKit.new("UIGradient", { Name = "Fill", Rotation = 90, Parent = lock })
	end
	if gradient then
		if opaque then
			gradient.Color = SafeSequence(fillSpec, fillDefault)
		end
		gradient.Enabled = opaque
	end
	local look = LOCK_LOOK[style]
	lock.BackgroundColor3 = if opaque then WHITE else BLACK
	lock.BackgroundTransparency = look.Transparency
	local icon = lock:FindFirstChild("Icon")
	if icon then
		icon.Size = look.IconSize
		icon.SizeConstraint = look.IconAxis
		icon.Position = look.IconPosition
		icon.Visible = not secret
		if not icon:FindFirstChildOfClass("UIAspectRatioConstraint") then
			UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = icon })
		end
	elseif locked and not secret then
		warn("[UIKit] SetLocked: " .. lock:GetFullName() .. " has no Icon (card built by an older UIKit)")
	end
	-- Secret: big "?" Mark; leaving Secret puts the Mark back as it was built (hidden, small)
	local mark = lock:FindFirstChild("Mark")
	if mark and mark:IsA("TextLabel") then
		local markLook = if secret then SECRET_MARK else MARK_DEFAULT
		if secret or card:GetAttribute("LockShowedMark") then
			mark.Size = markLook.Size
			mark.Position = if secret and text ~= nil then SECRET_MARK.PositionWithText else markLook.Position
			local limit = mark:FindFirstChildOfClass("UITextSizeConstraint")
			if limit then
				limit.MaxTextSize = markLook.Max
			end
			mark.Visible = secret
			card:SetAttribute("LockShowedMark", if secret then true else nil)
		end
	elseif secret then
		warn("[UIKit] SetLocked: " .. lock:GetFullName() .. " has no Mark label (card built by an older UIKit)")
	end
	-- Secret hides what would give the entry away (icon, name, rarity word, tinted outline); restore it first
	local hidden = card:GetAttribute("LockHidParts")
	if type(hidden) == "string" then
		for name in string.gmatch(hidden, "[^,]+") do
			local part = tile:FindFirstChild(name)
			if part and part:IsA("GuiObject") then
				part.Visible = true
			end
		end
		card:SetAttribute("LockHidParts", nil)
	end
	local outline = tile:FindFirstChild("Outline")
	local savedOutline = card:GetAttribute("LockOutlineColor")
	if outline and typeof(savedOutline) == "Color3" then
		outline.Color = savedOutline
		card:SetAttribute("LockOutlineColor", nil)
	end
	local requirement = lock:FindFirstChild("Requirement")
	if requirement then
		requirement.Visible = text ~= nil
		requirement.Text = if text ~= nil then tostring(text) else ""
		requirement.Position = look.TextPosition
	elseif text ~= nil then
		warn("[UIKit] SetLocked: " .. lock:GetFullName() .. " has no Requirement label")
	end
	-- Veil text sits in the rarity-word slot: hide the rarity word meanwhile, restore it on unlock.
	local rarityLabel = tile:FindFirstChild("RarityLabel")
	if rarityLabel then
		local hide = locked and not opaque and text ~= nil
		if hide and rarityLabel.Visible then
			rarityLabel.Visible = false
			card:SetAttribute("LockHidRarity", true)
		elseif not hide and card:GetAttribute("LockHidRarity") then
			rarityLabel.Visible = true
			card:SetAttribute("LockHidRarity", nil)
		end
	end
	if secret then
		local names = {}
		for _, name in { "Icon", "Glyph", "Viewport", "RarityLabel", "NameLabel" } do
			local part = tile:FindFirstChild(name)
			if part and part:IsA("GuiObject") and part.Visible then
				part.Visible = false
				table.insert(names, name)
			end
		end
		card:SetAttribute("LockHidParts", if #names > 0 then table.concat(names, ",") else nil)
		if outline then
			card:SetAttribute("LockOutlineColor", outline.Color)
			local ok, edge = pcall(UIKit.OutlineColor, fillSpec)
			outline.Color = if ok then edge else BLACK
		end
	end
	lock.Visible = if locked then true else false
	card:SetAttribute("LockStyle", if locked then style else nil)
	-- a locked item is never equipped: the two corner badges would stack
	if locked and card:GetAttribute("Equipped") then
		UIKit.SetEquipped(card, false)
	end
end

-- A colour spec's ramp MIDDLE stop, lightened toward white (default 25%): the light outline of an equipped / today card
-- (a ramp's TOP stop can be another hue: Green starts yellow). Bad spec: warning, Green.
function UIKit.LightColor(spec, amount: number?): Color3
	return SampleSequence(SafeSequence(spec or "Primary", "Green"), 0.5):Lerp(WHITE, amount or 0.25)
end

-- Marks a UIKit.Card equipped: Select outline recoloured to a light Primary (middle stop, 25% lighter) + the round
-- Equipped check badge at the top-right corner. false = badge hidden, outline back to white (and hidden again
-- if SetEquipped showed it). A locked card is not equipped (warning). Sets attribute Equipped.
function UIKit.SetEquipped(card: Instance, equipped: boolean)
	if equipped and card:GetAttribute("Locked") then
		warn("[UIKit] SetEquipped: " .. card:GetFullName() .. " is locked; unlock it first")
		return
	end
	local select = card:FindFirstChild("Select")
	local badge = card:FindFirstChild("Equipped")
	if not badge then
		warn("[UIKit] SetEquipped: " .. card:GetFullName() .. " has no Equipped badge (card built by an older UIKit)")
	end
	local stroke = select and select:FindFirstChildOfClass("UIStroke")
	if equipped then
		if select and not card:GetAttribute("Equipped") then
			card:SetAttribute("EquipShowedSelect", if select.Visible then nil else true)
			select.Visible = true
		end
		if stroke then
			stroke.Color = UIKit.LightColor("Primary")
		end
	else
		if stroke then
			stroke.Color = WHITE
		end
		if select and card:GetAttribute("EquipShowedSelect") then
			select.Visible = false
		end
		card:SetAttribute("EquipShowedSelect", nil)
	end
	if badge then
		badge.Visible = equipped == true
	end
	card:SetAttribute("Equipped", if equipped then true else nil)
end

-- Instant progress update (UIMotion.Numbers.Progress animates it).
function UIKit.SetProgress(bar: Instance, alpha: number, text: string?)
	local fill = bar:FindFirstChild("Fill")
	if fill then
		fill.Size = UDim2.fromScale(math.clamp(alpha, 0, 1), 1)
	end
	local label = bar:FindFirstChild("Label")
	if label and text then
		label.Text = text
	end
end

return UIKit


```
