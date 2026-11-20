---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Codes/init.luau"
lines: 95
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Codes/init.luau` (2026-11-20, 95 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)

local CODES = require(script:WaitForChild("CodesConfig"))

local COOLDOWN = 2
local MAX_LENGTH = 40

local Codes = {}

local lastTry: { [Player]: number } = {}
local expires: { [string]: number } = {}

local function parseExpires(code: string, value): number?
	if value == nil or type(value) == "number" then
		return value
	end
	local year, month, day = tostring(value):match("^(%d%d%d%d)%-(%d%d?)%-(%d%d?)$")
	if not year then
		warn("[Codes] " .. code .. ": Expires must look like \"2026-12-31\"")
		return 0
	end
	return DateTime.fromUniversalTime(tonumber(year), tonumber(month), tonumber(day), 23, 59, 59).UnixTimestamp
end

local function rewardOf(entry)
	local reward = {}
	for key, value in entry do
		if key ~= "Expires" then
			reward[key] = value
		end
	end
	return reward
end

function Codes:Redeem(player: Player, rawCode: unknown)
	local now = os.clock()
	if now - (lastTry[player] or 0) < COOLDOWN then
		return { Success = false, Message = "Slow down!" }
	end
	lastTry[player] = now

	if typeof(rawCode) ~= "string" or #rawCode > MAX_LENGTH then
		return { Success = false, Message = "Invalid code." }
	end
	local code = rawCode:upper():gsub("%s", "")
	local entry = CODES[code]
	if not entry then
		return { Success = false, Message = "Invalid code." }
	end
	if expires[code] and os.time() > expires[code] then
		return { Success = false, Message = "This code has expired." }
	end
	if not DataService:IsLoaded(player) then
		return { Success = false, Message = "Your data is still loading." }
	end
	if DataService:Get(player, { "Codes", code }) then
		return { Success = false, Message = "You already used this code." }
	end

	local reward = rewardOf(entry)
	DataService:Set(player, { "Codes", code }, os.time())
	Economy:Grant(player, reward, "Gameplay", "Code_" .. code)
	return { Success = true, Message = "Redeemed: " .. Format.Reward(reward) .. "!" }
end

function Codes:Init()
	for code, entry in CODES do
		if code ~= code:upper() then
			warn("[Codes] " .. code .. " must be UPPERCASE in CodesConfig")
		end
		expires[code] = parseExpires(code, entry.Expires)
		if entry.Item and not Config.Shop[entry.Item] then
			warn("[Codes] " .. code .. ": unknown Item " .. tostring(entry.Item))
		end
	end
end

function Codes:Start()
	RemoteBank.RedeemCode.OnServerInvoke = function(player, code)
		return self:Redeem(player, code)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastTry[player] = nil
	end)
end

return Codes
```
