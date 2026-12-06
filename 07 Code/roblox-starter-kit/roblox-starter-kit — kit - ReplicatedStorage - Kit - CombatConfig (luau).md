---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/CombatConfig.luau"
lines: 70
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/CombatConfig.luau` (2026-12-06, 62ff3a5, 70 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
-- Fist combat, ported from SKATER STUDIOS First-Person Fist Combat (vault: Combat Port Plan (SKATER)).
local CombatConfig = {}

CombatConfig.Enabled = true

CombatConfig.AssetsFolder = "CombatAssets"

CombatConfig.Timings = {
	BasicAttackCooldown = 0.3,
	BasicAttackActionTime = 0.3,
	BasicAttackDamageWindow = 0.75,
	BlockMaxDuration = 3,
	BlockPollInterval = 0.1,
	HitImmunity = 0.2,
	HitStop = 0.05,
}

CombatConfig.RateLimits = {
	ActionMinInterval = 0.06,
	DamageMinInterval = 0.03,
	SoundMinInterval = 0.05,
}

CombatConfig.Security = {
	MaxDamageDistance = 18,
	AllowedActions = { BasicAttack = true, BlockStart = true, BlockEnded = true },
}

CombatConfig.Attacks = {
	BasicAttack = {
		HitboxSize = Vector3.new(5, 5, 7),
		HitboxOffset = CFrame.new(0, 0, -2),
		HitboxAmount = 2,
		Damage = 13,
		HitEffect = "BasicHit",
		Combo = { "Punch1", "Punch2" },
	},
}

CombatConfig.PunchBurst = { Count = 4, Lock = 1 }

CombatConfig.HitAnimations = { "Hit1", "Hit2" }

CombatConfig.BlockAngle = -0.25

CombatConfig.Input = {
	Attack = Enum.UserInputType.MouseButton1,
	Block = Enum.KeyCode.F,
	AutoRepeat = 0.125,
	TouchButtons = true,
}

CombatConfig.Camera = {
	FirstPerson = true,
	FieldOfView = 95,
	Bobbing = true,
	Tilt = 1,
	ShakeOnHit = { Duration = 0.02, Strength = 4 },
}

CombatConfig.Ragdoll = { OnDeath = true }

CombatConfig.Dummies = {
	RespawnDelay = 3.5,
	AttackRange = 8,
	AttackEvery = 1.5,
}

return CombatConfig
```
