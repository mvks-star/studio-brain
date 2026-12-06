---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/QuestsConfig.luau"
lines: 63
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/QuestsConfig.luau` (2026-12-06, 62ff3a5, 63 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local QuestsConfig = {}

QuestsConfig.ResetOffset = 0

QuestsConfig.Window = { Scroll = false, VisibleRows = 3 }

QuestsConfig.Sets = {
	Daily = { Name = "DAILY", Count = 3, Period = 86400, Bonus = nil },
	Weekly = { Name = "WEEKLY", Count = 3, Period = 604800, Bonus = nil },
}

QuestsConfig.SetOrder = { "Daily", "Weekly" }

QuestsConfig.BonusExample = { Text = "Complete all daily quests", Reward = { Currency = "Coins", Amount = 1000 } }

QuestsConfig.RewardPrefix = { Coins = "$" }

QuestsConfig.SkipProduct = "QuestsSkip"

QuestsConfig.RerollProduct = 0

QuestsConfig.Pools = {
	Daily = {
		{ Id = "PlayMinutes", Title = "Warm Up", Text = "Play for %d minutes", Track = "Playtime", Goal = 10, Reward = { Currency = "Coins", Amount = 300 } },
		{ Id = "Runs", Title = "Sled Rookie", Text = "Finish %d sled runs", Track = "Runs", Goal = 5, Reward = { Currency = "Coins", Amount = 400 } },
		{ Id = "Distance", Title = "Long Ride", Text = "Fly %d studs in total", Track = "Distance", Goal = 1500, Reward = { Currency = "Coins", Amount = 500 } },
		{ Id = "Coins", Title = "Coin Collector", Text = "Earn %d coins", Track = "Coins", Goal = 1000, Reward = { Currency = "Coins", Amount = 350 } },
		{ Id = "Record", Title = "New Best", Text = "Beat your record %d time", Track = "Record", Goal = 1, Reward = { Currency = "Coins", Amount = 600 } },
	},
	Weekly = {
		{ Id = "WeekPlay", Title = "Regular", Text = "Play for %d minutes", Track = "Playtime", Goal = 120, Reward = { Currency = "Coins", Amount = 3000 } },
		{ Id = "WeekRuns", Title = "Sled Veteran", Text = "Finish %d sled runs", Track = "Runs", Goal = 60, Reward = { Currency = "Coins", Amount = 4000 } },
		{ Id = "WeekDistance", Title = "Marathon", Text = "Fly %d studs in total", Track = "Distance", Goal = 25000, Reward = { Currency = "Coins", Amount = 5000 } },
		{ Id = "WeekCoins", Title = "Rich Rider", Text = "Earn %d coins", Track = "Coins", Goal = 15000, Reward = { Currency = "Coins", Amount = 3500 } },
	},
}

function QuestsConfig.Find(setId: string, questId: string)
	for _, q in QuestsConfig.Pools[setId] or {} do
		if q.Id == questId then
			return q
		end
	end
	return nil
end

function QuestsConfig.PeriodIndex(setId: string, now: number?): number
	local set = QuestsConfig.Sets[setId]
	return math.floor(((now or os.time()) + QuestsConfig.ResetOffset) / set.Period)
end

function QuestsConfig.SecondsLeft(setId: string, now: number?): number
	local set = QuestsConfig.Sets[setId]
	local t = (now or os.time()) + QuestsConfig.ResetOffset
	return set.Period - (t % set.Period)
end

function QuestsConfig.RewardText(reward): string
	return (QuestsConfig.RewardPrefix[reward.Currency] or "+") .. tostring(reward.Amount)
end

return QuestsConfig
```
