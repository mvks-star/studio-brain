---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/retarget_r6_r15.luau"
lines: 210
---
> Код из `rstudio-skills/roblox-animation/scripts/retarget_r6_r15.luau` (2026-12-06, 62ff3a5, 210 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```lua
--[[ R6 → R15 retarget by world orientation (roblox-animation skill, 2.12). Run in Studio (Edit) via MCP execute_luau.
Inputs (set at the bottom): r6Rig (Model with R6 Motor6Ds), r15Rig (R15 Model, Motor6D or AnimationConstraint joints),
a list of R6 KeyframeSequences, an output folder. Per clip it samples the R6 keys at 60 fps (Linear), poses the R6 rig by
forward kinematics, then poses R15: torso twist split LowerTorso 40 % / UpperTorso 100 %, head copies the R6 head, arms and
legs are two-bone IK to the R6 limb direction (arms reach 90 % → soft elbows; feet never go below the rest ground → knees
bend when the body drops). Joints absent from the R6 clip are left out, so the clip blends with walk/idle like the source.
Markers (Hit) are copied. Output: R15 KeyframeSequence with the same name, loop and priority. ]]

local FPS = 60
local ARM_REACH = 0.9
local LEG_REACH = 0.99
local LOWER_TORSO_SHARE = 0.4

local function rotOnly(cf: CFrame): CFrame
	return cf - cf.Position
end

local function between(a: Vector3, b: Vector3): CFrame
	local axis = a:Cross(b)
	local dot = math.clamp(a:Dot(b), -1, 1)
	if axis.Magnitude < 1e-6 then
		if dot > 0 then
			return CFrame.identity
		end
		local ortho = if math.abs(a.X) < 0.9 then Vector3.xAxis else Vector3.yAxis
		return CFrame.fromAxisAngle(a:Cross(ortho).Unit, math.pi)
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(dot))
end

local function jointsOf(rig: Model)
	local joints = {}
	for _, j in rig:GetDescendants() do
		if j:IsA("Motor6D") and j.Part0 and j.Part1 then
			joints[j.Part1.Name] = { Name = j.Name, Part0 = j.Part0.Name, C0 = j.C0, C1 = j.C1 }
		elseif j:IsA("AnimationConstraint") and j.Attachment0 and j.Attachment1 then
			joints[j.Attachment1.Parent.Name] = { Name = j.Name, Part0 = j.Attachment0.Parent.Name, C0 = j.Attachment0.CFrame, C1 = j.Attachment1.CFrame }
		end
	end
	return joints
end

local function fk(joints, transforms)
	local world = { HumanoidRootPart = CFrame.identity }
	local function solve(name)
		if world[name] then
			return world[name]
		end
		local j = joints[name]
		world[name] = solve(j.Part0) * j.C0 * (transforms[name] or CFrame.identity) * j.C1:Inverse()
		return world[name]
	end
	for name in joints do
		solve(name)
	end
	return world
end

local function sampler(sequence: KeyframeSequence)
	local tracks, length = {}, 0
	for _, kf in sequence:GetKeyframes() do
		length = math.max(length, kf.Time)
		for _, pose in kf:GetDescendants() do
			if pose:IsA("Pose") and pose.Weight > 0 then
				tracks[pose.Name] = tracks[pose.Name] or {}
				table.insert(tracks[pose.Name], { T = kf.Time, CF = pose.CFrame })
			end
		end
	end
	for _, list in tracks do
		table.sort(list, function(a, b)
			return a.T < b.T
		end)
	end
	local function at(name, t)
		local list = tracks[name]
		if not list then
			return nil
		end
		if t <= list[1].T then
			return list[1].CF
		end
		for i = 2, #list do
			if t <= list[i].T then
				local a, b = list[i - 1], list[i]
				return a.CF:Lerp(b.CF, (t - a.T) / math.max(b.T - a.T, 1e-6))
			end
		end
		return list[#list].CF
	end
	return at, length, tracks
end

local function retargetClip(r6Rig: Model, r15Rig: Model, sequence: KeyframeSequence): KeyframeSequence
	local j6, j15 = jointsOf(r6Rig), jointsOf(r15Rig)
	local at, length, tracks = sampler(sequence)
	local rest6, rest15 = fk(j6, {}), fk(j15, {})
	local limbs = {
		{ R6 = "Right Arm", Up = "RightUpperArm", Low = "RightLowerArm", End = "RightHand", Parent = "UpperTorso", Reach = ARM_REACH, Pole = "Back", Ground = false },
		{ R6 = "Left Arm", Up = "LeftUpperArm", Low = "LeftLowerArm", End = "LeftHand", Parent = "UpperTorso", Reach = ARM_REACH, Pole = "Back", Ground = false },
		{ R6 = "Right Leg", Up = "RightUpperLeg", Low = "RightLowerLeg", End = "RightFoot", Parent = "LowerTorso", Reach = LEG_REACH, Pole = "Front", Ground = true },
		{ R6 = "Left Leg", Up = "LeftUpperLeg", Low = "LeftLowerLeg", End = "LeftFoot", Parent = "LowerTorso", Reach = LEG_REACH, Pole = "Front", Ground = true },
	}
	for _, limb in limbs do
		limb.A = (j15[limb.Up].C1.Position - j15[limb.Low].C0.Position).Magnitude
		limb.B = (j15[limb.Low].C1.Position - j15[limb.End].C0.Position).Magnitude
	end
	local out = Instance.new("KeyframeSequence")
	out.Name = sequence.Name
	out.Loop = sequence.Loop
	out.Priority = sequence.Priority
	local frames = math.max(1, math.floor(length * FPS + 0.5))
	for f = 0, frames do
		local t = math.min(f / FPS, length)
		local t6 = {}
		for name, j in j6 do
			t6[name] = at(name, t) or CFrame.identity
		end
		local w6 = fk(j6, t6)
		local world = { HumanoidRootPart = CFrame.identity }
		local tr = {}
		local function place(name, desiredRot, translate)
			local j = j15[name]
			local parentWorld = world[j.Part0]
			local desired = CFrame.new(rest15[name].Position + (translate or Vector3.zero)) * desiredRot
			local transform = (parentWorld * j.C0):Inverse() * desired * j.C1
			if not translate then
				transform = rotOnly(transform)
			end
			tr[name] = transform
			world[name] = parentWorld * j.C0 * transform * j.C1:Inverse()
		end
		local dTorso = rotOnly(w6.Torso) * rotOnly(rest6.Torso):Inverse()
		local dMove = w6.Torso.Position - rest6.Torso.Position
		place("LowerTorso", CFrame.identity:Lerp(dTorso, LOWER_TORSO_SHARE) * rotOnly(rest15.LowerTorso), dMove)
		place("UpperTorso", dTorso * rotOnly(rest15.UpperTorso))
		place("Head", rotOnly(w6.Head) * rotOnly(rest6.Head):Inverse() * rotOnly(rest15.Head))
		for _, limb in limbs do
			local root = (world[limb.Parent] * j15[limb.Up].C0).Position
			local dir = -w6[limb.R6].UpVector
			local target = root + dir * (limb.A + limb.B) * limb.Reach
			if limb.Ground then
				local restAnkle = (rest15[limb.Low] * j15[limb.End].C0).Position
				if target.Y < restAnkle.Y then
					target = Vector3.new(target.X, restAnkle.Y, target.Z)
				end
			end
			local toTarget = target - root
			local d = math.clamp(toTarget.Magnitude, math.abs(limb.A - limb.B) + 1e-3, limb.A + limb.B - 1e-3)
			local u = toTarget.Unit
			local pole = if limb.Pole == "Front" then w6[limb.R6].LookVector else -w6[limb.R6].LookVector - Vector3.yAxis * 0.5
			local side = (pole - u * pole:Dot(u))
			side = if side.Magnitude > 1e-4 then side.Unit else (if math.abs(u.Y) < 0.9 then u:Cross(Vector3.yAxis).Unit else Vector3.xAxis)
			local cosA = math.clamp((limb.A ^ 2 + d ^ 2 - limb.B ^ 2) / (2 * limb.A * d), -1, 1)
			local elbow = root + u * (limb.A * cosA) + side * (limb.A * math.sqrt(1 - cosA ^ 2))
			local restDown = -rest15[limb.Up].UpVector
			local upperRot = between(restDown, (elbow - root).Unit) * rotOnly(rest15[limb.Up])
			place(limb.Up, upperRot)
			local lowerRot = between(-upperRot.UpVector, (root + u * d - elbow).Unit) * upperRot
			place(limb.Low, lowerRot)
			place(limb.End, if limb.Ground then rotOnly(rest15[limb.End]) else lowerRot)
		end
		local present = {
			LowerTorso = tracks.Torso, UpperTorso = tracks.Torso, Head = tracks.Head,
			RightUpperArm = tracks["Right Arm"], RightLowerArm = tracks["Right Arm"], RightHand = tracks["Right Arm"],
			LeftUpperArm = tracks["Left Arm"], LeftLowerArm = tracks["Left Arm"], LeftHand = tracks["Left Arm"],
			RightUpperLeg = tracks["Right Leg"] or tracks.Torso, RightLowerLeg = tracks["Right Leg"] or tracks.Torso, RightFoot = tracks["Right Leg"] or tracks.Torso,
			LeftUpperLeg = tracks["Left Leg"] or tracks.Torso, LeftLowerLeg = tracks["Left Leg"] or tracks.Torso, LeftFoot = tracks["Left Leg"] or tracks.Torso,
		}
		local kf = Instance.new("Keyframe")
		kf.Time = t
		local poses = {}
		local function pose(name, parentPose)
			local p = Instance.new("Pose")
			p.Name = name
			p.CFrame = tr[name] or CFrame.identity
			p.Weight = if name == "HumanoidRootPart" or present[name] then 1 else 0
			p.EasingStyle = Enum.PoseEasingStyle.Linear
			p.Parent = parentPose
			poses[name] = p
			return p
		end
		local hrp = pose("HumanoidRootPart", kf)
		local lower = pose("LowerTorso", hrp)
		local upper = pose("UpperTorso", lower)
		pose("Head", upper)
		for _, s in { "Right", "Left" } do
			pose(s .. "Hand", pose(s .. "LowerArm", pose(s .. "UpperArm", upper)))
			pose(s .. "Foot", pose(s .. "LowerLeg", pose(s .. "UpperLeg", lower)))
		end
		kf.Parent = out
	end
	for _, kf in sequence:GetKeyframes() do
		for _, marker in kf:GetMarkers() do
			local frame = math.floor(kf.Time * FPS + 0.5)
			for _, target in out:GetKeyframes() do
				if math.abs(target.Time - frame / FPS) < 1e-4 then
					local m = Instance.new("KeyframeMarker")
					m.Name = marker.Name
					m.Value = marker.Value
					m.Parent = target
				end
			end
		end
	end
	return out
end

return retargetClip
```
