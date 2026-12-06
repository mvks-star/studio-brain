---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/SocialConfig.luau"
lines: 61
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/SocialConfig.luau` (2026-12-06, 62ff3a5, 61 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
-- Social rewards, how each action is checked: roblox-starter-kit SKILL.md "Social rewards".
local SocialConfig = {}

SocialConfig.Window = "SocialRewards"

SocialConfig.Actions = {
	Group = {
		Enabled = true,
		Order = 1,
		Name = "Join the group",
		GroupId = 0, -- 0 = off
		Reward = { Coins = 500 },
	},
	Notifications = {
		Enabled = true,
		Order = 2,
		Name = "Turn on notifications",
		Reward = { Coins = 250 },
	},
	Event = {
		Enabled = false,
		Order = 3,
		Name = "RSVP to the event",
		EventId = "", -- Roblox experience event id
		Reward = { Gems = 5 },
	},
	Invite = {
		Enabled = true,
		Order = 4,
		Name = "Invite friends",
		RewardPerFriend = { Coins = 50 },
		InvitesPerDay = 5,
		Message = "Come play with me!",
	},
	Referral = {
		Enabled = true,
		Name = "A friend joined from your invite",
		InviterReward = { Gems = 3 },
		NewPlayerReward = { Coins = 200 },
		MaxPerPlayer = 50, -- inviter stops getting rewards after this many referrals
		NewPlayerMaxPlaytime = 300, -- seconds; older players joining via invite are not "new"
	},
}

SocialConfig.PendingStore = "SocialPending_v1"

function SocialConfig.Sorted()
	local list = {}
	for id, info in SocialConfig.Actions do
		if info.Enabled and info.Order then
			table.insert(list, { Id = id, Info = info })
		end
	end
	table.sort(list, function(a, b)
		return a.Info.Order < b.Info.Order
	end)
	return list
end

return SocialConfig
```
