---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/Config.luau"
lines: 176
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/Config.luau` (2026-12-06, 62ff3a5, 176 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local PLACEHOLDER = "rbxassetid://121789793513013"

local Config = {}

Config.DataStore = "PlayerData_v1"

Config.Currencies = {
	Coins = { Name = "Coins", Icon = PLACEHOLDER, Start = 0, Color = Color3.fromRGB(255, 214, 64) },
	Gems = { Name = "Gems", Icon = PLACEHOLDER, Start = 0, Color = Color3.fromRGB(120, 200, 255) },
	Spins = { Name = "Spins", Icon = PLACEHOLDER, Start = 1, Color = Color3.fromRGB(255, 120, 200) },
}

Config.CurrencyOrder = { "Coins", "Gems" }

Config.Leaderstats = { "Coins" }

Config.Data = {
	Wins = 0,
}

Config.FriendBonus = { PerFriend = 0.1, Max = 0.2 }

Config.Admin = {
	UserIds = {},
	GroupId = 0,
	MinRank = 254,
	StudioAdmins = true,
	Iris = "Modules.Iris",
	Key = Enum.KeyCode.F2,
	Command = "/admin",
	LogSize = 50,
}

Config.Shop = {
	Sword = { Name = "Sword", Currency = "Coins", Price = 100, Icon = PLACEHOLDER, Order = 1 },
	Shield = { Name = "Shield", Currency = "Coins", Price = 250, Icon = PLACEHOLDER, Order = 2 },
	Crown = { Name = "Crown", Currency = "Gems", Price = 10, Icon = PLACEHOLDER, Order = 3 },
}

Config.Migrations = {}

Config.Gamepasses = {
	VIP = { 0 },
}

Config.Products = {
	Coins1 = { Id = 0, Name = "500 Coins", Reward = { Coins = 500 } },
	Coins2 = { Id = 0, Name = "1,500 Coins", Reward = { Coins = 1500 }, Tag = "POPULAR" },
	Gems1 = { Id = 0, Name = "10 Gems", Reward = { Gems = 10 } },
	Donate = { Id = 0, Name = "Donate", Donation = true },
	Spins3 = { Id = 0, Name = "3 Spins", Reward = { Spins = 3 } },
	Spins9 = { Id = 0, Name = "9 Spins", Reward = { Spins = 9 } },
	QuestsSkip = { Id = 0, Name = "Complete All Quests" },
}

Config.Spin = {
	Currency = "Spins",
	FreeEvery = 3600,
	Duration = 5,
	Window = "SpinWheel",
	Wheel = "Spin",
	Arrow = "Arrow",
	Dim = "Black",
	SpinButton = "Buttons.Spin",
	Products = { ["Buttons.3Spins"] = "Spins3", ["Buttons.9Spins"] = "Spins9" },
	RewardScreen = "RewardScreen",
	Rewards = {
		{ Name = "100 Coins", Reward = { Coins = 100 }, Weight = 30 },
		{ Name = "250 Coins", Reward = { Coins = 250 }, Weight = 20 },
		{ Name = "2 Gems", Reward = { Gems = 2 }, Weight = 15 },
		{ Name = "500 Coins", Reward = { Coins = 500 }, Weight = 12 },
		{ Name = "5 Gems", Reward = { Gems = 5 }, Weight = 10 },
		{ Name = "+1 Spin", Reward = { Spins = 1 }, Weight = 8 },
		{ Name = "Crown", Reward = { Item = "Crown" }, Weight = 4 },
		{ Name = "2,500 Coins", Reward = { Coins = 2500 }, Weight = 1 },
	},
}

Config.Daily = {
	Days = {
		{ Coins = 50 },
		{ Coins = 100 },
		{ Gems = 2 },
		{ Coins = 250 },
		{ Gems = 5 },
		{ Coins = 500 },
		{ Gems = 10, Coins = 1000 },
	},
}

Config.Playtime = {
	{ Id = "1", Time = 60, Reward = { Coins = 25 } },
	{ Id = "2", Time = 180, Reward = { Coins = 75 } },
	{ Id = "3", Time = 360, Reward = { Gems = 1 } },
	{ Id = "4", Time = 600, Reward = { Coins = 250 } },
	{ Id = "5", Time = 900, Reward = { Gems = 3 } },
}

Config.KitHud = true

Config.HudButtons = { "Shop", "Daily", "Gifts", "Codes", "Social" }

Config.Leaderboards = {
	Folder = "Leaderboards",
	Version = "v1",
	Entries = 10,
	FirstWrite = 30,
	WriteEvery = 120,
	RefreshEvery = 60,
	RigCollisionGroup = nil,
	Boards = {
		Coins = { Path = { "Currencies", "Coins" }, Format = "Number" },
		Wins = { Path = "Wins", Format = "Commas" },
		Playtime = { Path = "Playtime", Format = "Clock" },
	},
	RigAnimations = {
		Top1 = { "rbxassetid://10713990381", "rbxassetid://10714091938", "rbxassetid://10714362852" },
		Top2 = { "rbxassetid://10714340543", "rbxassetid://10714347256", "rbxassetid://10714388352" },
		Top3 = { "rbxassetid://10714349037", "rbxassetid://10714352626", "rbxassetid://10714089137" },
	},
}

Config.Settings = {
	{ Id = "Music", Name = "Music", Default = true },
	{ Id = "Sounds", Name = "Sounds", Default = true },
	{ Id = "Shine", Name = "Shine Effects", Default = true },
}

Config.SettingsWindow = "SettingsUI"

Config.Sounds = {
	Click = { Id = "", Volume = 0.4 },
	Coin = { Id = "", Volume = 0.5 },
	Purchase = { Id = "", Volume = 0.6 },
	Error = { Id = "", Volume = 0.5 },
	Step = { Id = "", Volume = 0.5 },
	Complete = { Id = "", Volume = 0.7 },
	Tick = { Id = "", Volume = 0.4 },
	Chosen = { Id = "", Volume = 0.7 },
}

Config.Music = {}

Config.Combo = { Window = 0.8, Step = 1, Max = 12 }

Config.Shine = { Preset = "Soft", Angle = 25, LoopDuration = 0.8, Delay = 2.5, Color = Color3.new(1, 1, 1) }

Config.ShinePresets = {
	Soft = { Width = 0.25, Transparency = 0.3 },
	Sharp = { Width = 0.12, Transparency = 0.1 },
	Double = { Width = 0.08, Transparency = 0.15, Double = true },
}

Config.Tutorial = {
	UiFolder = "Modules.Tutorial.UI",
	AssetsFolder = "Modules.Tutorial.ReplicatedStorage.Assets",
	StartDelay = 2,
	Reward = { Coins = 100 },
	Steps = {
		{ Id = "Welcome", Type = "Text", Text = "Welcome! Let's get started.", Duration = 3 },
		{ Id = "OpenShop", Type = "Button", Target = "Shop", Text = "Open the shop" },
		{ Id = "Walk", Type = "Zone", Part = "TutorialPad", Radius = 8, Text = "Walk to the arrow" },
	},
}

function Config.GetPlaytime(id: string)
	for _, entry in Config.Playtime do
		if entry.Id == id then
			return entry
		end
	end
	return nil
end

return Config
```
