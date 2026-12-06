---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Teams.luau"
lines: 78
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Teams.luau` (2026-12-06, 62ff3a5, 78 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Teams = {}

local function shuffled(list)
	local out = table.clone(list)
	for i = #out, 2, -1 do
		local j = math.random(i)
		out[i], out[j] = out[j], out[i]
	end
	return out
end

function Teams.CountFor(count, total: number): number
	if type(count) == "number" then
		return count
	end
	local best, bestAt = 1, -1
	for atLeast, n in count or {} do
		if total >= atLeast and atLeast > bestAt then
			best, bestAt = n, atLeast
		end
	end
	return best
end

function Teams.Assign(round, players: { Player }, spec)
	spec = spec or { Kind = "FFA" }
	local list = shuffled(players)
	if spec.Kind == "Teams" then
		local names = spec.Names or { "Red", "Blue" }
		for i, player in list do
			round:SetTeam(player, names[(i - 1) % #names + 1])
		end
	elseif spec.Kind == "Roles" then
		local index = 1
		for _, role in spec.Roles or {} do
			local count = if role.Rest then #list - index + 1 else Teams.CountFor(role.Count, #list)
			for _ = 1, count do
				local player = list[index]
				if not player then
					break
				end
				round:SetRole(player, role.Name)
				round:SetTeam(player, role.Team or role.Name)
				index += 1
			end
		end
		for i = index, #list do
			warn("[Rounds] No role left for " .. list[i].Name .. " (add a role with Rest = true)")
		end
	elseif spec.Kind ~= "FFA" then
		warn("[Rounds] Unknown Teams.Kind " .. tostring(spec.Kind) .. ", playing FFA")
	end
	round.StartTeams = #round:TeamNames()
end

function Teams.AddLate(round, player: Player, spec)
	spec = spec or { Kind = "FFA" }
	if spec.Kind == "Teams" then
		local best, bestCount
		for _, name in spec.Names or { "Red", "Blue" } do
			local count = #round:Members(name)
			if not bestCount or count < bestCount then
				best, bestCount = name, count
			end
		end
		round:SetTeam(player, best)
	elseif spec.Kind == "Roles" then
		for _, role in spec.Roles or {} do
			if role.Rest then
				round:SetRole(player, role.Name)
				round:SetTeam(player, role.Team or role.Name)
			end
		end
	end
end

return Teams
```
