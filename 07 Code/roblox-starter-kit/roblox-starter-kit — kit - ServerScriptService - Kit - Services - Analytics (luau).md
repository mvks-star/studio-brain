---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Analytics.luau"
lines: 80
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Analytics.luau` (2026-11-20, 80 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local AnalyticsService = game:GetService("AnalyticsService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")

local Analytics = {}

local sessions: { [Player]: { [string]: string } } = {}
local loggedSteps: { [string]: { [number]: boolean } } = {}

local function safe(name: string, fn, ...)
	local ok, err = pcall(fn, AnalyticsService, ...)
	if not ok then
		warn("[Analytics] " .. name .. " failed: " .. tostring(err))
	end
end

local function sessionId(player: Player, funnel: string): string
	local list = sessions[player]
	if not list then
		list = {}
		sessions[player] = list
	end
	if not list[funnel] then
		list[funnel] = HttpService:GenerateGUID(false)
	end
	return list[funnel]
end

function Analytics:Funnel(player: Player, funnel: string, step: number, stepName: string)
	safe("Funnel " .. funnel, AnalyticsService.LogFunnelStepEvent, player, funnel, sessionId(player, funnel), step, stepName)
end

function Analytics:FunnelOnce(player: Player, funnel: string, step: number, stepName: string)
	local id = sessionId(player, funnel)
	local logged = loggedSteps[id] or {}
	loggedSteps[id] = logged
	if logged[step] then
		return
	end
	logged[step] = true
	self:Funnel(player, funnel, step, stepName)
end

function Analytics:ResetFunnel(player: Player, funnel: string)
	local list = sessions[player]
	if list and list[funnel] then
		loggedSteps[list[funnel]] = nil
		list[funnel] = nil
	end
end

function Analytics:Onboarding(player: Player, step: number, stepName: string)
	safe("Onboarding", AnalyticsService.LogOnboardingFunnelStepEvent, player, step, stepName)
end

function Analytics:Custom(player: Player, eventName: string, value: number?)
	safe("Custom " .. eventName, AnalyticsService.LogCustomEvent, player, eventName, value or 1)
end

function Analytics:Economy(player: Player, flow: Enum.AnalyticsEconomyFlowType, currency: string, amount: number, balance: number, transactionType: string, sku: string?)
	local ok, kind = pcall(function()
		return Enum.AnalyticsEconomyTransactionType[transactionType].Name
	end)
	if not ok then
		warn("[Analytics] Unknown transaction type " .. tostring(transactionType))
		kind = Enum.AnalyticsEconomyTransactionType.Gameplay.Name
	end
	safe("Economy", AnalyticsService.LogEconomyEvent, player, flow, currency, amount, balance, kind, sku)
end

function Analytics:Init()
	Players.PlayerRemoving:Connect(function(player)
		for _, id in sessions[player] or {} do
			loggedSteps[id] = nil
		end
		sessions[player] = nil
	end)
end

return Analytics
```
