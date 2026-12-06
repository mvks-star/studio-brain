---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/InventoryConfig.luau"
lines: 77
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/InventoryConfig.luau` (2026-12-06, 62ff3a5, 77 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ICON = {
	Coin = "rbxassetid://78815215542894",
	Rocket = "rbxassetid://136820448140013",
	Shoe = "rbxassetid://107828222124868",
	Shield = "rbxassetid://101303791063668",
	Wheel = "rbxassetid://73752160093088",
	Planet = "rbxassetid://79390006749709",
	Bubble = "rbxassetid://77671482723908",
	Upgrade = "rbxassetid://89894406098582",
	Trail = "rbxassetid://126951886223068",
	AuraBlue = "rbxassetid://135466551243684",
	AuraPurple = "rbxassetid://131963067843593",
	Potion = "rbxassetid://120978487621508",
	Dice = "rbxassetid://120761386242490",
	Bolt = "rbxassetid://128077488507342",
	Magnet = "rbxassetid://106217452184846",
	Cloud = "rbxassetid://113013849044113",
}

local InventoryConfig = {}

InventoryConfig.MaxSlots = 100

InventoryConfig.Stats = {
	{ Id = "Speed", Name = "Speed" },
	{ Id = "Launch", Name = "Launch Power" },
	{ Id = "Coins", Name = "Coin Bonus" },
}

InventoryConfig.Categories = {
	{ Id = "Sleds", Name = "SLEDS", MaxEquipped = 1 },
	{ Id = "Trails", Name = "TRAILS", MaxEquipped = 1 },
}

InventoryConfig.RarityOrder = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Exclusive" }

InventoryConfig.Items = {
	Cardboard = { Name = "Cardboard Box", Category = "Sleds", Rarity = "Common", Icon = ICON.Wheel, Stats = { Speed = 1, Launch = 1, Coins = 1 } },
	Wooden = { Name = "Wooden Sled", Category = "Sleds", Rarity = "Common", Icon = ICON.Shoe, Stats = { Speed = 1.1, Launch = 1, Coins = 1 } },
	Saucer = { Name = "Saucer", Category = "Sleds", Rarity = "Uncommon", Icon = ICON.Shield, Stats = { Speed = 1.2, Launch = 1.1, Coins = 1 } },
	Toboggan = { Name = "Toboggan", Category = "Sleds", Rarity = "Uncommon", Icon = ICON.Upgrade, Stats = { Speed = 1.25, Launch = 1.15, Coins = 1.05 } },
	Tube = { Name = "Snow Tube", Category = "Sleds", Rarity = "Rare", Icon = ICON.Bubble, Stats = { Speed = 1.35, Launch = 1.3, Coins = 1.1 } },
	Bobsled = { Name = "Bobsled", Category = "Sleds", Rarity = "Rare", Icon = ICON.Bolt, Stats = { Speed = 1.5, Launch = 1.2, Coins = 1.1 } },
	Turbo = { Name = "Turbo Sled", Category = "Sleds", Rarity = "Epic", Icon = ICON.Coin, Stats = { Speed = 1.7, Launch = 1.4, Coins = 1.2 } },
	Rocket = { Name = "Rocket Sled", Category = "Sleds", Rarity = "Epic", Icon = ICON.Rocket, Stats = { Speed = 1.9, Launch = 1.6, Coins = 1.2 } },
	Sleigh = { Name = "Santa's Sleigh", Category = "Sleds", Rarity = "Legendary", Icon = ICON.Planet, Stats = { Speed = 2.2, Launch = 1.8, Coins = 1.5 } },
	Aurora = { Name = "Aurora Sled", Category = "Sleds", Rarity = "Mythic", Icon = ICON.AuraPurple, Stats = { Speed = 2.6, Launch = 2.2, Coins = 2 } },
	SnowTrail = { Name = "Snow Trail", Category = "Trails", Rarity = "Common", Icon = ICON.Cloud, Stats = { Coins = 1.05 } },
	CandyTrail = { Name = "Candy Trail", Category = "Trails", Rarity = "Rare", Icon = ICON.Trail, Stats = { Coins = 1.15 } },
	AuroraTrail = { Name = "Aurora Trail", Category = "Trails", Rarity = "Legendary", Icon = ICON.AuraBlue, Stats = { Speed = 1.1, Coins = 1.3 } },
}

InventoryConfig.Starter = { "Cardboard", "Wooden", "Saucer", "Toboggan", "Tube", "Bobsled", "Turbo", "Rocket", "Sleigh", "Aurora", "SnowTrail", "CandyTrail", "AuroraTrail" }

function InventoryConfig.Score(itemId: string): number
	local item = InventoryConfig.Items[itemId]
	if not item then
		return 0
	end
	local score = 0
	for _, stat in InventoryConfig.Stats do
		score += (item.Stats[stat.Id] or 1) - 1
	end
	return score
end

function InventoryConfig.Category(id: string)
	for _, category in InventoryConfig.Categories do
		if category.Id == id then
			return category
		end
	end
	return nil
end

return InventoryConfig
```
