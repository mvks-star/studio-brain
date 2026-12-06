---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/init.luau"
lines: 278
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/init.luau` (2026-12-06, 62ff3a5, 278 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("CombatConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Damage = require(script.Damage)
local Ragdoll = require(script.Ragdoll)

local Combat = {}
Combat.Killed = Damage.Killed
Combat.Damage = Damage

local profiles: { [Player]: any } = {}
local lastAction, lastHit = {}, {}

local function passes(bucket, player: Player, interval: number): boolean
	local now = os.clock()
	if bucket[player] and now - bucket[player] < interval then
		return false
	end
	bucket[player] = now
	return true
end

local function newProfile(player: Player)
	return { Player = player, Combo = 1, Busy = 0, Cooldowns = {}, Windows = {}, BlockToken = 0 }
end

local function onCooldown(profile, name: string): boolean
	local character = profile.Player.Character
	if character and character:GetAttribute("NoCooldowns") then
		return false
	end
	return (profile.Cooldowns[name] or 0) > os.clock() or profile.Busy > os.clock()
end

local actions = {}

function actions.BasicAttack(profile)
	local character = profile.Player.Character
	if not character or onCooldown(profile, "BasicAttack") or character:GetAttribute("Block") then
		return
	end
	local stats = Cfg.Attacks.BasicAttack
	profile.Cooldowns.BasicAttack = os.clock() + Cfg.Timings.BasicAttackCooldown
	profile.Busy = os.clock() + Cfg.Timings.BasicAttackActionTime
	profile.Windows.BasicAttack = os.clock() + Cfg.Timings.BasicAttackDamageWindow
	local name = stats.Combo[profile.Combo]
	profile.Combo = profile.Combo % #stats.Combo + 1
	Damage.PlayAnimation(character, "ThirdPerson", name)
	RemoteBank.CombatFx:FireClient(profile.Player, "Punch", name)
end

function actions.BlockStart(profile)
	local character = profile.Player.Character
	if not character or onCooldown(profile, "Block") or character:GetAttribute("Block") then
		return
	end
	profile.BlockToken += 1
	local token = profile.BlockToken
	character:SetAttribute("Block", true)
	local track = Damage.PlayAnimation(character, "ThirdPerson", "Block")
	RemoteBank.CombatFx:FireClient(profile.Player, "Block", "Block")
	task.spawn(function()
		local ends = os.clock() + Cfg.Timings.BlockMaxDuration
		while profile.BlockToken == token and os.clock() < ends do
			task.wait(Cfg.Timings.BlockPollInterval)
		end
		if track then
			track:Stop()
		end
		if profile.BlockToken == token then
			profile.BlockToken += 1
			if character.Parent then
				character:SetAttribute("Block", false)
			end
			RemoteBank.CombatFx:FireClient(profile.Player, "BlockEnded")
		end
	end)
end

function actions.BlockEnded(profile)
	profile.BlockToken += 1
	local character = profile.Player.Character
	if character then
		character:SetAttribute("Block", false)
	end
end

local function onAction(player: Player, action)
	local profile = profiles[player]
	if not profile or type(action) ~= "string" or not Cfg.Security.AllowedActions[action] then
		return
	end
	if action ~= "BlockEnded" and not passes(lastAction, player, Cfg.RateLimits.ActionMinInterval) then
		return
	end
	actions[action](profile)
end

local function onHit(player: Player, attack, enemy)
	local profile = profiles[player]
	local character = player.Character
	local stats = type(attack) == "string" and Cfg.Attacks[attack]
	if not profile or not character or not stats or not passes(lastHit, player, Cfg.RateLimits.DamageMinInterval) then
		return
	end
	if enemy ~= nil and (typeof(enemy) ~= "Instance" or not enemy:IsA("Model")) then
		return
	end
	if not character:GetAttribute("NoCooldowns") and (profile.Windows[attack] or 0) < os.clock() then
		return
	end
	local target = Damage.FindTarget(character, stats)
	if not target or (enemy and enemy ~= target) then
		return
	end
	Damage.Apply(character, target, stats)
end

local function watchDeath(character: Model)
	Ragdoll.Prepare(character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	humanoid.Died:Once(function()
		Damage.OnDied(character)
		if Cfg.Ragdoll.OnDeath then
			Ragdoll.Apply(character)
		end
	end)
end

local function setupPlayer(player: Player)
	profiles[player] = newProfile(player)
	player.CharacterAdded:Connect(function(character)
		profiles[player] = newProfile(player)
		watchDeath(character)
	end)
	if player.Character then
		task.spawn(watchDeath, player.Character)
	end
end

local DUMMY_BEHAVIOUR = {}

function DUMMY_BEHAVIOUR.Blocking(dummy: Model)
	dummy:SetAttribute("Block", true)
	Damage.PlayAnimation(dummy, "ThirdPerson", "Block")
end

function DUMMY_BEHAVIOUR.Attacking(dummy: Model)
	local humanoid = dummy:FindFirstChildOfClass("Humanoid")
	local root = dummy:FindFirstChild("HumanoidRootPart")
	local stats = Cfg.Attacks.BasicAttack
	local combo = 1
	task.spawn(function()
		while dummy.Parent and humanoid.Health > 0 do
			task.wait(Cfg.Dummies.AttackEvery)
			for _, player in Players:GetPlayers() do
				local enemyRoot = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
				if enemyRoot and (enemyRoot.Position - root.Position).Magnitude <= Cfg.Dummies.AttackRange then
					root.CFrame = CFrame.lookAt(root.Position, Vector3.new(enemyRoot.Position.X, root.Position.Y, enemyRoot.Position.Z))
					Damage.PlayAnimation(dummy, "ThirdPerson", stats.Combo[combo])
					combo = combo % #stats.Combo + 1
					task.wait(0.27)
					local target = Damage.FindTarget(dummy, stats)
					if target then
						Damage.Apply(dummy, target, stats)
					end
					break
				end
			end
		end
	end)
end

function Combat:SpawnDummy(kind: string, at: CFrame, parent: Instance?)
	local ok, dummy = pcall(Players.CreateHumanoidModelFromDescription, Players, Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)
	if not ok then
		warn("[Combat] Could not build a dummy: " .. tostring(dummy))
		return nil
	end
	dummy.Name = kind .. " Dummy"
	dummy:SetAttribute("CombatDummy", kind)
	dummy:PivotTo(at)
	dummy.Parent = parent or workspace
	local humanoid = dummy:FindFirstChildOfClass("Humanoid")
	humanoid.DisplayName = kind .. " Dummy"
	Ragdoll.Prepare(dummy)
	dummy.HumanoidRootPart:SetNetworkOwner(nil)
	if DUMMY_BEHAVIOUR[kind] then
		DUMMY_BEHAVIOUR[kind](dummy)
	end
	humanoid.Died:Once(function()
		Damage.OnDied(dummy)
		Ragdoll.Apply(dummy)
		task.delay(Cfg.Dummies.RespawnDelay, function()
			dummy:Destroy()
			self:SpawnDummy(kind, at, parent)
		end)
	end)
	return dummy
end

local function spawnPlacedDummies()
	for _, marker in workspace:GetDescendants() do
		local kind = marker:IsA("BasePart") and marker:GetAttribute("CombatDummySpawn")
		if kind then
			marker.Transparency = 1
			marker.CanCollide = false
			Combat:SpawnDummy(kind, marker.CFrame + Vector3.new(0, 3, 0), marker.Parent)
		end
	end
end

local function registerAdmin()
	local module = script.Parent:FindFirstChild("Admin")
	local ok, Admin = pcall(require, module)
	if not module or not ok then
		return
	end
	local Target = { Name = "Target", Type = "Player" }
	Admin:Register("CombatNoCooldowns", { Category = "Combat", Name = "No cooldowns on/off", Args = { Target }, Run = function(_, a)
		for _, p in a.Target do
			if p.Character then
				p.Character:SetAttribute("NoCooldowns", not p.Character:GetAttribute("NoCooldowns"))
			end
		end
		return "Toggled no cooldowns"
	end })
	Admin:Register("CombatGod", { Category = "Combat", Name = "Invulnerable on/off", Args = { Target }, Run = function(_, a)
		for _, p in a.Target do
			if p.Character then
				p.Character:SetAttribute("iframes", not p.Character:GetAttribute("iframes"))
			end
		end
		return "Toggled invulnerable"
	end })
	Admin:Register("CombatDummy", { Category = "Combat", Name = "Spawn dummy in front of me", Args = { { Name = "Kind", Type = "Choice", Options = { "Normal", "Attacking", "Blocking" } } }, Run = function(admin, a)
		local root = admin.Character and admin.Character:FindFirstChild("HumanoidRootPart")
		assert(root, "No character")
		Combat:SpawnDummy(a.Kind, root.CFrame * CFrame.new(0, 0, -8) * CFrame.Angles(0, math.pi, 0))
		return "Spawned " .. a.Kind
	end })
end

function Combat:Init()
	Ragdoll.Init()
	registerAdmin()
end

function Combat:Start()
	if not Cfg.Enabled then
		return
	end
	if not Damage.Assets() then
		warn("[Combat] ReplicatedStorage." .. Cfg.AssetsFolder .. " missing (animations, viewmodel, VFX, sounds)")
	end
	Damage.RegisterStudioKeyframes()
	RemoteBank.CombatAction.OnServerEvent:Connect(onAction)
	RemoteBank.CombatHit.OnServerEvent:Connect(onHit)
	Players.PlayerAdded:Connect(setupPlayer)
	for _, player in Players:GetPlayers() do
		setupPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		profiles[player] = nil
		lastAction[player] = nil
		lastHit[player] = nil
	end)
	spawnPlacedDummies()
end

return Combat
```
