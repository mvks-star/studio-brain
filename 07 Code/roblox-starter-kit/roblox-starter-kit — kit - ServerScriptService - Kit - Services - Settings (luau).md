---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Settings.luau"
lines: 36
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Settings.luau` (2026-12-06, 62ff3a5, 36 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)

local Settings = {}

local valid: { [string]: boolean } = {}

function Settings:Get(player: Player, id: string)
	return DataService:Get(player, { "Settings", id })
end

function Settings:Set(player: Player, id: unknown, value: unknown): boolean
	if typeof(id) ~= "string" or not valid[id] or typeof(value) ~= "boolean" then
		return false
	end
	return DataService:Set(player, { "Settings", id }, value)
end

function Settings:Init()
	for _, setting in Config.Settings do
		valid[setting.Id] = true
	end
end

function Settings:Start()
	RemoteBank.SetSetting.OnServerInvoke = function(player, id, value)
		return self:Set(player, id, value)
	end
end

return Settings
```
