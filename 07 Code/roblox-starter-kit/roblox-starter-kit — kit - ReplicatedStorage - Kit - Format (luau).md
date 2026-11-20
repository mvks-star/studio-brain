---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/Format.luau"
lines: 82
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/Format.luau` (2026-11-20, 82 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Config = require(script.Parent.Config)

local Format = {}

local SUFFIXES = {
	"K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No",
	"Dc", "Ud", "Dd", "Td", "Qad", "Qid", "Sxd", "Spd", "Ocd", "Nod",
	"Vg", "Uvg", "Dvg", "Tvg", "Qavg", "Qivg", "Sxvg", "Spvg", "Ocvg", "Novg",
}

function Format.Number(value: number?, decimals: number?): string
	local n = tonumber(value) or 0
	local sign = if n < 0 then "-" else ""
	n = math.abs(n)
	if n < 1000 then
		return sign .. tostring(math.floor(n))
	end
	local index = 0
	while n >= 1000 and index < #SUFFIXES do
		n /= 1000
		index += 1
	end
	local text = string.format("%." .. (decimals or 1) .. "f", n)
	if text:find("%.") then
		text = (text:gsub("0+$", ""))
		text = (text:gsub("%.$", ""))
	end
	return sign .. text .. SUFFIXES[index]
end

function Format.Commas(value: number?): string
	local n = math.floor(tonumber(value) or 0)
	local sign = if n < 0 then "-" else ""
	local digits = tostring(math.abs(n))
	local text = digits:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if text:sub(1, 1) == "," then
		text = text:sub(2)
	end
	return sign .. text
end

function Format.Time(seconds: number): string
	seconds = math.max(0, math.floor(seconds))
	local hours = seconds // 3600
	if hours > 0 then
		return string.format("%d:%02d:%02d", hours, seconds % 3600 // 60, seconds % 60)
	end
	return string.format("%d:%02d", seconds // 60, seconds % 60)
end

local function currencyIds(): { string }
	local list = table.clone(Config.CurrencyOrder)
	local rest = {}
	for id in Config.Currencies do
		if not table.find(list, id) then
			table.insert(rest, id)
		end
	end
	table.sort(rest)
	table.move(rest, 1, #rest, #list + 1, list)
	return list
end

function Format.Reward(reward): string
	if type(reward) ~= "table" then
		return ""
	end
	local parts = {}
	for _, id in currencyIds() do
		local amount = reward[id]
		if amount then
			table.insert(parts, Format.Commas(amount) .. " " .. Config.Currencies[id].Name)
		end
	end
	if reward.Item then
		local item = Config.Shop[reward.Item]
		table.insert(parts, if item then item.Name else tostring(reward.Item))
	end
	return table.concat(parts, " + ")
end

return Format
```
