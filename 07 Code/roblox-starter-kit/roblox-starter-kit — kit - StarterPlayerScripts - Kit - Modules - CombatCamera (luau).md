---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/CombatCamera.luau"
lines: 112
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/CombatCamera.luau` (2026-12-06, 62ff3a5, 112 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("CombatConfig"))
local Rig = require(Kit:WaitForChild("Rig"))

local player = Players.LocalPlayer

local CombatCamera = {}

local connections = {}

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function bobbing(humanoid: Humanoid)
	local camera = workspace.CurrentCamera
	local f1, f2, f3, f4, sway, roll, int, int2 = 0, 0, 0, 0, 0, 0, 10, 10
	return RunService.RenderStepped:Connect(function(dt)
		local scaled = dt * 60
		if humanoid.Health <= 0 then
			return
		end
		local velocity = humanoid.RootPart and humanoid.RootPart.AssemblyLinearVelocity or Vector3.zero
		local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
		if scaled > 3 then
			f1, f2 = 0, 0
		else
			f1 = lerp(f1, math.cos(os.clock() * 0.5 * math.random(10, 15)) * (math.random(5, 20) / 200) * scaled, 0.05 * scaled)
			f2 = lerp(f2, math.cos(os.clock() * 0.5 * math.random(5, 10)) * (math.random(2, 10) / 200) * scaled, 0.05 * scaled)
		end
		camera.CFrame *= CFrame.fromEulerAnglesXYZ(0, 0, math.rad(f3))
			* CFrame.fromEulerAnglesXYZ(math.rad(f4 * scaled), math.rad(sway * scaled), roll)
			* CFrame.Angles(0, 0, math.rad(f4 * scaled * (math.min(speed, 50) / 5)))
			* CFrame.fromEulerAnglesXYZ(math.rad(f1), math.rad(f2), math.rad(f2 * 10))
		roll = math.clamp(lerp(roll, -camera.CFrame:VectorToObjectSpace(velocity / math.max(humanoid.WalkSpeed, 0.01)).X * 0.08, 0.1 * scaled), -0.35, 0.2)
		f3 = lerp(f3, math.clamp(UserInputService:GetMouseDelta().X, -5, 5), 0.25 * scaled)
		f4 = lerp(f4, math.sin(os.clock() * int) / 5 * math.min(1, int2 / 10), 0.25 * scaled)
		sway = if speed > 1 then lerp(sway, math.cos(os.clock() * 0.5 * math.floor(int)) * (int / 200), 0.25 * scaled) else lerp(sway, 0, 0.05 * scaled)
		if speed > 12 then
			int, int2 = 20, 18
		elseif speed > 0.1 then
			int, int2 = 12, 14
		else
			int2 = 0
		end
	end)
end

local function tilting(character: Model)
	local root = character:FindFirstChild("HumanoidRootPart")
	local rootJoint = Rig.Motor(character, "RootJoint", 5)
	local leftHip = Rig.Motor(character, "LeftHip", 5)
	local rightHip = Rig.Motor(character, "RightHip", 5)
	if not root or not rootJoint or not leftHip or not rightHip then
		return nil
	end
	local base = { rootJoint.C0, leftHip.C0, rightHip.C0 }
	local side, forward = 0, 0
	local amount = Cfg.Camera.Tilt
	return RunService.RenderStepped:Connect(function()
		local force = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		if force.Magnitude > 2 then
			side = root.CFrame.RightVector:Dot(force.Unit)
			forward = root.CFrame.LookVector:Dot(force.Unit)
		else
			side, forward = 0, 0
		end
		rootJoint.C0 = rootJoint.C0:Lerp(base[1] * CFrame.Angles(math.rad(forward * amount), math.rad(-side * amount), 0), 0.2)
		leftHip.C0 = leftHip.C0:Lerp(base[2] * CFrame.Angles(math.rad(-side * amount), 0, 0), 0.2)
		rightHip.C0 = rightHip.C0:Lerp(base[3] * CFrame.Angles(math.rad(side * amount), 0, 0), 0.2)
	end)
end

local function onCharacter(character: Model)
	for _, c in connections do
		c:Disconnect()
	end
	table.clear(connections)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	workspace.CurrentCamera.FieldOfView = Cfg.Camera.FieldOfView
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	if Cfg.Camera.Bobbing then
		table.insert(connections, bobbing(humanoid))
	end
	if Cfg.Camera.Tilt and Cfg.Camera.Tilt ~= 0 then
		local c = tilting(character)
		if c then
			table.insert(connections, c)
		end
	end
end

function CombatCamera:Start()
	if not Cfg.Enabled or not Cfg.Camera.FirstPerson then
		return
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

return CombatCamera
```
