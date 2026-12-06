---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/Ragdoll.luau"
lines: 66
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Combat/Ragdoll.luau` (2026-12-06, 62ff3a5, 66 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")

local GROUP = "KitRagdoll"

local Ragdoll = {}

function Ragdoll.Init()
	PhysicsService:RegisterCollisionGroup(GROUP)
	PhysicsService:CollisionGroupSetCollidable(GROUP, GROUP, false)
end

function Ragdoll.Prepare(character: Model)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.BreakJointsOnDeath = false
		humanoid.RequiresNeck = false
	end
end

function Ragdoll.Apply(character: Model)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not humanoid or not root or character:GetAttribute("Ragdolled") then
		return
	end
	character:SetAttribute("Ragdolled", true)
	for _, motor in character:GetDescendants() do
		if motor:IsA("Motor6D") and motor.Part0 and motor.Part1 and motor.Part1 ~= root and motor.Part0 ~= root then
			local a0 = Instance.new("Attachment")
			a0.Name = "RagdollA0"
			a0.CFrame = motor.C0
			a0.Parent = motor.Part0
			local a1 = Instance.new("Attachment")
			a1.Name = "RagdollA1"
			a1.CFrame = motor.C1
			a1.Parent = motor.Part1
			local socket = Instance.new("BallSocketConstraint")
			socket.Name = "RagdollSocket"
			socket.Attachment0 = a0
			socket.Attachment1 = a1
			socket.LimitsEnabled = true
			socket.UpperAngle = 60
			socket.TwistLimitsEnabled = true
			socket.TwistLowerAngle = -45
			socket.TwistUpperAngle = 45
			socket.Parent = motor.Part1
			motor.Enabled = false
		end
	end
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") and part ~= root then
			part.CollisionGroup = GROUP
			part.CanCollide = true
		end
	end
	root.CanCollide = false
	if not Players:GetPlayerFromCharacter(character) then
		root:SetNetworkOwner(nil)
	end
	humanoid.PlatformStand = true
	humanoid.AutoRotate = false
end

return Ragdoll
```
