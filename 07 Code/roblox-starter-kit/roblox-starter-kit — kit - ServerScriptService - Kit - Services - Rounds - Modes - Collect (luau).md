---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Modes/Collect.luau"
lines: 69
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Modes/Collect.luau` (2026-12-06, 62ff3a5, 69 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")

local Collect = {
	Name = "Coin Rush",
	Teams = { Kind = "FFA" },
	Win = "MostScore",
	DeathOut = false,
	Duration = 60,
	Coins = 20,
	Respawn = 1,
}

local function groundAt(round, x: number, z: number, top: number): Vector3?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { round.Map }
	local hit = workspace:Raycast(Vector3.new(x, top + 50, z), Vector3.new(0, -500, 0), params)
	return hit and hit.Position + Vector3.new(0, 3, 0)
end

local function spawnCoin(round)
	if round.Done or not round.Map then
		return
	end
	local cf, size = round.Map:GetBoundingBox()
	local position
	for _ = 1, 10 do
		local x = cf.Position.X + (math.random() - 0.5) * size.X * 0.8
		local z = cf.Position.Z + (math.random() - 0.5) * size.Z * 0.8
		position = groundAt(round, x, z, cf.Position.Y + size.Y / 2)
		if position then
			break
		end
	end
	if not position then
		return
	end
	local coin = Instance.new("Part")
	coin.Name = "Coin"
	coin.Shape = Enum.PartType.Cylinder
	coin.Size = Vector3.new(0.5, 3, 3)
	coin.CFrame = CFrame.new(position) * CFrame.Angles(0, math.random() * math.pi * 2, 0)
	coin.Color = Color3.fromRGB(255, 205, 40)
	coin.Material = Enum.Material.Neon
	coin.Anchored = true
	coin.CanCollide = false
	coin.Parent = round.Map
	coin.Touched:Connect(function(hit)
		local player = Players:GetPlayerFromCharacter(hit.Parent)
		if player and coin.Parent and round:IsAlive(player) then
			coin:Destroy()
			round:AddScore(player, 1)
			task.delay(Collect.Respawn, spawnCoin, round)
		end
	end)
end

function Collect.Start(round)
	if not round.Map then
		warn("[Rounds] Coin Rush needs a map in ServerStorage.Maps")
		return
	end
	for _ = 1, Collect.Coins do
		spawnCoin(round)
	end
end

return Collect
```
