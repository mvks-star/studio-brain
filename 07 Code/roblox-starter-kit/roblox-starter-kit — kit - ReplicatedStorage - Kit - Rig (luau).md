---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/Rig.luau"
lines: 158
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/Rig.luau` (2026-12-06, 62ff3a5, 158 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Rig = {}

local ToR6 = {
	UpperTorso = "Torso", LowerTorso = "Torso",
	RightHand = "Right Arm", RightLowerArm = "Right Arm", RightUpperArm = "Right Arm",
	LeftHand = "Left Arm", LeftLowerArm = "Left Arm", LeftUpperArm = "Left Arm",
	RightFoot = "Right Leg", RightLowerLeg = "Right Leg", RightUpperLeg = "Right Leg",
	LeftFoot = "Left Leg", LeftLowerLeg = "Left Leg", LeftUpperLeg = "Left Leg",
}

local ToR15 = {
	Torso = "UpperTorso",
	["Right Arm"] = "RightHand", ["Left Arm"] = "LeftHand",
	["Right Leg"] = "RightFoot", ["Left Leg"] = "LeftFoot",
}

local Motors = {
	RootJoint = { R15 = { "LowerTorso", "Root" }, R6 = { "HumanoidRootPart", "RootJoint" } },
	Neck = { R15 = { "Head", "Neck" }, R6 = { "Torso", "Neck" } },
	Waist = { R15 = { "UpperTorso", "Waist" }, R6 = { "HumanoidRootPart", "RootJoint" } },
	RightShoulder = { R15 = { "RightUpperArm", "RightShoulder" }, R6 = { "Torso", "Right Shoulder" } },
	LeftShoulder = { R15 = { "LeftUpperArm", "LeftShoulder" }, R6 = { "Torso", "Left Shoulder" } },
	RightHip = { R15 = { "RightUpperLeg", "RightHip" }, R6 = { "Torso", "Right Hip" } },
	LeftHip = { R15 = { "LeftUpperLeg", "LeftHip" }, R6 = { "Torso", "Left Hip" } },
}

Rig.Limbs = { "RightHand", "LeftHand", "RightFoot", "LeftFoot" }

local warned = {}

local function warnOnce(key, message)
	if warned[key] then
		return
	end
	warned[key] = true
	warn("[Rig] " .. message)
end

function Rig.Kind(character)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		return if humanoid.RigType == Enum.HumanoidRigType.R6 then "R6" else "R15"
	end
	if character and character:FindFirstChild("Torso") and not character:FindFirstChild("UpperTorso") then
		return "R6"
	end
	return "R15"
end

function Rig.Name(kind, name)
	if kind == "R6" then
		return ToR6[name] or name
	end
	return ToR15[name] or name
end

local function isPart(instance)
	return instance ~= nil and instance:IsA("BasePart")
end

function Rig.Find(character, name)
	if not character then
		return nil
	end
	local direct = character:FindFirstChild(name)
	if isPart(direct) then
		return direct
	end
	local mapped = Rig.Name(Rig.Kind(character), name)
	local part = character:FindFirstChild(mapped)
	if isPart(part) then
		return part
	end
	return nil
end

function Rig.Wait(character, name, timeout)
	local kind = Rig.Kind(character)
	local mapped = Rig.Name(kind, name)
	local part = character:WaitForChild(mapped, timeout or 10)
	if not isPart(part) then
		warnOnce(kind .. name, ("%s has no '%s' (%s rig)"):format(character.Name, mapped, kind))
		return nil
	end
	return part
end

local function wrapConstraint(joint)
	return setmetatable({}, {
		__index = function(_, k)
			if k == "C0" then
				return joint.Attachment0.CFrame
			elseif k == "C1" then
				return joint.Attachment1.CFrame
			elseif k == "Part0" then
				return joint.Attachment0.Parent
			elseif k == "Part1" then
				return joint.Attachment1.Parent
			elseif k == "Instance" then
				return joint
			end
			return joint[k]
		end,
		__newindex = function(_, k, v)
			if k == "C0" then
				joint.Attachment0.CFrame = v
			elseif k == "C1" then
				joint.Attachment1.CFrame = v
			else
				joint[k] = v
			end
		end,
	})
end

function Rig.IsJoint(instance)
	return instance ~= nil and (instance:IsA("Motor6D") or instance:IsA("AnimationConstraint"))
end

function Rig.Motor(character, key, timeout)
	local entry = Motors[key]
	if not entry then
		warnOnce("motor" .. tostring(key), "unknown motor '" .. tostring(key) .. "'")
		return nil
	end
	local kind = Rig.Kind(character)
	local path = entry[kind]
	local parent = character:WaitForChild(path[1], timeout or 10)
	local joint = parent and parent:WaitForChild(path[2], timeout or 10)
	if not Rig.IsJoint(joint) then
		warnOnce(kind .. key, ("%s has no joint %s.%s (%s rig)"):format(character.Name, path[1], path[2], kind))
		return nil
	end
	if joint:IsA("AnimationConstraint") then
		if not joint.Attachment0 or not joint.Attachment1 then
			warnOnce(kind .. key .. "att", ("%s joint %s has no attachments"):format(character.Name, key))
			return nil
		end
		return wrapConstraint(joint)
	end
	return joint
end

function Rig.FindLimbs(character, names)
	local found = {}
	for _, name in names or Rig.Limbs do
		local part = Rig.Find(character, name)
		if part then
			table.insert(found, part)
		else
			warnOnce(Rig.Kind(character) .. "limb" .. name, ("%s: limb '%s' not found"):format(character.Name, name))
		end
	end
	return found
end

return Rig
```
