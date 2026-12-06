---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/Damage.luau"
lines: 193
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/Damage.luau` (2026-12-06, 62ff3a5, 193 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("CombatConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Services = script.Parent.Parent
local DataService = require(Services.DataService)
local Analytics = require(Services.Analytics)

local KILL_CREDIT_TIME = 10

local Damage = {}

local lastAttacker: { [Model]: { Player: Player?, At: number } } = {}
local nextHit = 1

local killed = Instance.new("BindableEvent")
Damage.Killed = killed.Event

local function optional(name: string)
	local module = Services:FindFirstChild(name)
	if not module then
		return nil
	end
	local ok, result = pcall(require, module)
	return if ok then result else nil
end

function Damage.Assets(): Folder?
	return ReplicatedStorage:FindFirstChild(Cfg.AssetsFolder)
end

function Damage.RegisterStudioKeyframes()
	local assets = Damage.Assets()
	local keyframes = assets and assets:FindFirstChild("Keyframes")
	if not keyframes or not game:GetService("RunService"):IsStudio() then
		return
	end
	local provider = game:GetService("KeyframeSequenceProvider")
	for _, style in keyframes:GetChildren() do
		local folder = assets.Animations:FindFirstChild(style.Name)
		for _, sequence in style:GetChildren() do
			local animation = folder and folder:FindFirstChild(sequence.Name)
			if animation and sequence:IsA("KeyframeSequence") then
				local ok, id = pcall(provider.RegisterKeyframeSequence, provider, sequence)
				if ok then
					animation.AnimationId = id
				end
			end
		end
	end
end

function Damage.PlaySound(name: string, model: Model)
	local assets = Damage.Assets()
	local template = assets and assets:FindFirstChild("Sounds") and assets.Sounds:FindFirstChild(name)
	local root = model:FindFirstChild("HumanoidRootPart")
	if not template or not root then
		return
	end
	local sound = template:Clone()
	sound.Parent = root
	sound:Play()
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	task.delay(math.max(sound.TimeLength, 0.5) + 1, function()
		if sound.Parent then
			sound:Destroy()
		end
	end)
end

function Damage.PlayAnimation(model: Model, style: string, name: string, priority: Enum.AnimationPriority?)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	local assets = Damage.Assets()
	local folder = assets and assets:FindFirstChild("Animations") and assets.Animations:FindFirstChild(style)
	local animation = folder and folder:FindFirstChild(name)
	if not animator or not animation or animation.AnimationId == "" then
		return nil
	end
	local track = animator:LoadAnimation(animation)
	track.Priority = priority or Enum.AnimationPriority.Action
	track:Play()
	return track
end

local function isBlockable(attackerRoot: BasePart, victimRoot: BasePart): boolean
	local toAttacker = attackerRoot.Position - victimRoot.Position
	if toAttacker.Magnitude <= 0 then
		return true
	end
	return victimRoot.CFrame.LookVector:Dot(toAttacker.Unit) >= Cfg.BlockAngle
end

local function sameTeam(a: Model, b: Model): boolean
	local pa, pb = Players:GetPlayerFromCharacter(a), Players:GetPlayerFromCharacter(b)
	local ta = pa and pa:GetAttribute("RoundTeam")
	return ta ~= nil and pb ~= nil and ta == pb:GetAttribute("RoundTeam")
end

function Damage.FindTarget(character: Model, stats): Model?
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root then
		return nil
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	local best, bestDistance = nil, math.huge
	for _, part in workspace:GetPartBoundsInBox(root.CFrame * stats.HitboxOffset, stats.HitboxSize, params) do
		local enemy = part:FindFirstAncestorOfClass("Model")
		local humanoid = enemy and enemy:FindFirstChildOfClass("Humanoid")
		local enemyRoot = enemy and enemy:FindFirstChild("HumanoidRootPart")
		if humanoid and enemyRoot and humanoid.Health > 0 and enemy ~= character then
			local distance = (enemyRoot.Position - root.Position).Magnitude
			if distance < bestDistance then
				best, bestDistance = enemy, distance
			end
		end
	end
	return best
end

function Damage.Apply(attacker: Model, victim: Model, stats)
	if attacker == victim then
		return false
	end
	local attackerHumanoid = attacker:FindFirstChildOfClass("Humanoid")
	local victimHumanoid = victim:FindFirstChildOfClass("Humanoid")
	local attackerRoot = attacker:FindFirstChild("HumanoidRootPart")
	local victimRoot = victim:FindFirstChild("HumanoidRootPart")
	if not attackerHumanoid or not victimHumanoid or not attackerRoot or not victimRoot then
		return false
	end
	if attackerHumanoid.Health <= 0 or victimHumanoid.Health <= 0 or victim:GetAttribute("iframes") or sameTeam(attacker, victim) then
		return false
	end
	if (attackerRoot.Position - victimRoot.Position).Magnitude > Cfg.Security.MaxDamageDistance then
		return false
	end
	if victim:GetAttribute("Block") == true and isBlockable(attackerRoot, victimRoot) then
		Damage.PlaySound("Blocked", victim)
		return false
	end
	local amount = stats.Damage * (tonumber(attacker:GetAttribute("DamageDealt")) or 1) * (tonumber(victim:GetAttribute("DamageTaken")) or 1)
	lastAttacker[victim] = { Player = Players:GetPlayerFromCharacter(attacker), At = os.clock() }
	RemoteBank.CombatFx:FireAllClients("Hit", victimRoot, stats.HitEffect, Players:GetPlayerFromCharacter(victim))
	Damage.PlaySound("Blood", victim)
	victimHumanoid:TakeDamage(amount)
	local animator = victimHumanoid:FindFirstChildOfClass("Animator")
	if animator then
		for _, track in animator:GetPlayingAnimationTracks() do
			if not string.lower(track.Name):find("idle") then
				track:Stop(0.05)
			end
		end
	end
	local hitName = Cfg.HitAnimations[nextHit]
	nextHit = nextHit % #Cfg.HitAnimations + 1
	Damage.PlayAnimation(victim, "ThirdPerson", hitName, Enum.AnimationPriority.Action4)
	return true
end

function Damage.OnDied(victim: Model)
	local credit = lastAttacker[victim]
	lastAttacker[victim] = nil
	local victimPlayer = Players:GetPlayerFromCharacter(victim)
	local killer = credit and os.clock() - credit.At <= KILL_CREDIT_TIME and credit.Player or nil
	if victimPlayer and DataService:IsLoaded(victimPlayer) and DataService:Get(victimPlayer, "Deaths") ~= nil then
		DataService:Increment(victimPlayer, "Deaths", 1)
	end
	if killer and killer.Parent and DataService:IsLoaded(killer) then
		if DataService:Get(killer, "Kills") ~= nil then
			DataService:Increment(killer, "Kills", 1)
		end
		local Quests = optional("Quests")
		if Quests then
			Quests:Track(killer, "Kills", 1)
		end
		Analytics:Custom(killer, "CombatKill")
	end
	killed:Fire(victim, killer)
end

function Damage.Forget(victim: Model)
	lastAttacker[victim] = nil
end

return Damage
```
