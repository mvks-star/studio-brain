--[[
	skaterstudios.com

	You may use this in your game attribution free. No credit required.
	You may not re-sell or re-distribute the system.
]]

const Players = game:GetService("Players")
const RunService = game:GetService("RunService")
const Workspace = game:GetService("Workspace")
const UserInputService = game:GetService("UserInputService")

script.Parent:WaitForChild("__Index", 10)

const Observers = require("./__Index/Observers")
const Maid = require("./__Index/Maid")
const Util = require("./skaterstudios.com_Util")
const ArmAiming = require("./skaterstudios.com_ArmAiming")
const CameraSway = require("./skaterstudios.com_CameraSway")
const Configuration = require("./skaterstudios.com_Configuration")

const LocalPlayer = Players.LocalPlayer
const Character = script.Parent.Parent
const AllowedAncestors: { Instance } = { Character }

const Humanoid = Character:WaitForChild("Humanoid")

if not Humanoid:IsA("Humanoid") then
	return
end

const Mouse = LocalPlayer:GetMouse()

const CharacterMaid = Maid.new()
CharacterMaid:LinkToInstance(Character)

const IsR15 = Humanoid.RigType == Enum.HumanoidRigType.R15

const FindShoulder = function(Side: string): Motor6D?
	const Torso = Character:WaitForChild(if IsR15 then (string.gsub(Side, " Shoulder", "UpperArm")) else "Torso", Configuration.RigWaitTimeout)

	if not Torso then
		return nil
	end

	const Joint = Torso:WaitForChild(if IsR15 then (string.gsub(Side, " ", "")) else Side, Configuration.RigWaitTimeout)

	if Joint and Joint:IsA("Motor6D") then
		return Joint
	end

	return nil
end

const RightShoulder = FindShoulder("Right Shoulder")

const RightShoulderRestC0 = if RightShoulder then RightShoulder.C0 else CFrame.identity
const ShoulderOffset = if IsR15 then RightShoulderRestC0.Position else Configuration.RightShoulderOffset
const ShoulderBaseYaw = if IsR15 then 0 else Configuration.RightShoulderBaseYaw

local AimingTool: Tool? = nil
local Tracks: { [string]: AnimationTrack } = {}
local SwayPhase = 0
local SwayIntensity = 0
local SwayRoll = 0
local SwayPitch = 0
local AimHorizontal = 0
local AimVertical = 0
local PreviousAimHorizontal = 0
local PreviousAimVertical = 0
const BaseFieldOfView = if Workspace.CurrentCamera then Workspace.CurrentCamera.FieldOfView else 70

local FocusHeld = false
local FocusAlpha = 0
local BeamAngle = Configuration.MaxSpotLightAngle
local EmitterPart: BasePart? = nil
local EmitterLight: SpotLight? = nil

const PlayClick = function()
	Util.PlayAnimation(Tracks, "Click")
end

const FindSpotLight = function(Tool: Tool): SpotLight?
	for _, Descendant in Tool:GetDescendants() do
		if Descendant:IsA("SpotLight") then
			return Descendant
		end
	end

	return nil
end

const SolveEmitterOrigin = function(Tool: Tool): Vector3?
	const LightPart = Tool:FindFirstChild("LightPart")

	if LightPart and LightPart:IsA("BasePart") then
		return LightPart.Position
	end

	const Handle = Tool:FindFirstChild("Handle")

	if Handle and Handle:IsA("BasePart") then
		return Handle.Position
	end

	return nil
end

const CreateEmitter = function(Tool: Tool)
	const Source = FindSpotLight(Tool)

	if not Source then
		return
	end

	const Part = Instance.new("Part")
	Part.Name = "FlashlightEmitter"
	Part.Size = Vector3.one * 0.2
	Part.Transparency = 1
	Part.Anchored = true
	Part.CanCollide = false
	Part.CanQuery = false
	Part.CanTouch = false
	Part.CastShadow = false
	Part.Parent = Workspace

	const Beam = Source:Clone()
	Beam.Face = Enum.NormalId.Front
	Beam.Angle = Configuration.MaxSpotLightAngle
	Beam.Range = Configuration.SpotLightRange
	Beam.Enabled = false
	Beam.Parent = Part

	EmitterPart = Part
	EmitterLight = Beam
	BeamAngle = Configuration.MaxSpotLightAngle
end

const DestroyEmitter = function()
	if EmitterPart then
		EmitterPart:Destroy()
	end

	EmitterPart = nil
	EmitterLight = nil
end

const UpdateEmitter = function(DeltaTime: number)
	const Part = EmitterPart
	const Beam = EmitterLight
	const Tool = AimingTool

	if not Part or not Beam or not Tool then
		return
	end

	Beam.Enabled = Tool:GetAttribute("LightOn") == true

	const Origin = SolveEmitterOrigin(Tool)

	if not Origin then
		return
	end

	const Target = Mouse.Hit.Position
	const Direction = Target - Origin

	if Direction.Magnitude < 1e-3 then
		return
	end

	const RootPart = Character:FindFirstChild("HumanoidRootPart")

	if not RootPart or not RootPart:IsA("BasePart") then
		Part.CFrame = CFrame.lookAt(Origin, Target)

		return
	end

	const Clamped = ArmAiming.ClampDirection(Direction, RootPart.CFrame.LookVector, Configuration.MaxBeamAngle)

	Part.CFrame = CFrame.lookAt(Origin, Origin + Clamped * Direction.Magnitude)

	const DesiredAngle = ArmAiming.SolveConeAngle(
		Direction.Magnitude,
		Configuration.BeamSpotRadius,
		Configuration.MinSpotLightAngle,
		Configuration.MaxSpotLightAngle
	)

	const Alpha = ArmAiming.SolveLerpAlpha(Configuration.BeamAngleLerpSpeed, DeltaTime)

	BeamAngle += (DesiredAngle - BeamAngle) * Alpha

	Beam.Angle = BeamAngle * (1 + (Configuration.FocusAngleMultiplier - 1) * FocusAlpha)
end

const UpdateFocus = function(DeltaTime: number)
	const Camera = Workspace.CurrentCamera

	if not Camera then
		return
	end

	const TargetAlpha = if FocusHeld and AimingTool ~= nil then 1 else 0

	if FocusAlpha == TargetAlpha then
		return
	end

	const Alpha = ArmAiming.SolveLerpAlpha(Configuration.FocusLerpSpeed, DeltaTime)

	FocusAlpha += (TargetAlpha - FocusAlpha) * Alpha

	if math.abs(TargetAlpha - FocusAlpha) < 1e-3 then
		FocusAlpha = TargetAlpha
	end

	Camera.FieldOfView = BaseFieldOfView + (Configuration.FocusFieldOfView - BaseFieldOfView) * FocusAlpha

	if EmitterLight then
		EmitterLight.Range = Configuration.SpotLightRange * (1 + (Configuration.FocusRangeMultiplier - 1) * FocusAlpha)
	end
end

const SolveAimDirection = function(): Vector3?
	const Delta = Mouse.Hit.Position - Mouse.Origin.Position

	if Delta.Magnitude < 1e-4 then
		return nil
	end

	return Delta.Unit
end

const SolveRootJointCompensation = function(RootPart: BasePart): number
	const RootJoint = RootPart:FindFirstChild("RootJoint")

	if RootJoint and RootJoint:IsA("Motor6D") then
		return ArmAiming.SolveTorsoCompensation(RootJoint.C0)
	end

	return 0
end

const RestArms = function(Alpha: number)
	if not RightShoulder then
		return
	end

	RightShoulder.C0 = RightShoulder.C0:Lerp(RightShoulderRestC0, Alpha)
end

const UpdateAiming = function(DeltaTime: number)
	if not RightShoulder then
		return
	end

	const Alpha = ArmAiming.SolveLerpAlpha(Configuration.ArmLerpSpeed, DeltaTime)
	const RootPart = Character:FindFirstChild("HumanoidRootPart")
	const AimDirection = SolveAimDirection()

	if AimingTool == nil or AimDirection == nil or not RootPart or not RootPart:IsA("BasePart") then
		RestArms(Alpha)

		return
	end

	const HorizontalAngle, VerticalAngle = ArmAiming.SolveAimAngles(
		RootPart.CFrame,
		AimDirection,
		Configuration.MaxHorizontalAngle,
		Configuration.MaxVerticalAngle
	)

	const TorsoCompensation = SolveRootJointCompensation(RootPart)

	AimHorizontal = HorizontalAngle
	AimVertical = VerticalAngle

	RightShoulder.C0 = RightShoulder.C0:Lerp(
		ArmAiming.SolveShoulderC0(
			ShoulderOffset,
			ShoulderBaseYaw,
			HorizontalAngle,
			VerticalAngle,
			TorsoCompensation
		),
		Alpha
	)
end

const SolveHorizontalSpeed = function(): number
	const RootPart = Humanoid.RootPart

	if not RootPart then
		return 0
	end

	const Velocity = RootPart.AssemblyLinearVelocity

	return Vector3.new(Velocity.X, 0, Velocity.Z).Magnitude
end

const UpdateCameraSway = function(DeltaTime: number)
	const Camera = Workspace.CurrentCamera

	if not Camera then
		return
	end

	const FadeAlpha = ArmAiming.SolveLerpAlpha(Configuration.CameraSwayFadeSpeed, DeltaTime)
	const TargetIntensity = if AimingTool ~= nil then 1 else 0

	SwayIntensity += (TargetIntensity - SwayIntensity) * FadeAlpha

	if SwayIntensity < 1e-3 then
		SwayRoll = 0
		SwayPitch = 0
		PreviousAimHorizontal = AimHorizontal
		PreviousAimVertical = AimVertical

		return
	end

	const HorizontalDelta = AimHorizontal - PreviousAimHorizontal
	const VerticalDelta = AimVertical - PreviousAimVertical

	PreviousAimHorizontal = AimHorizontal
	PreviousAimVertical = AimVertical

	const AimRoll = CameraSway.SolveLagAngle(
		HorizontalDelta,
		DeltaTime,
		Configuration.CameraSwayAimRollScale,
		Configuration.CameraSwayMaxAimRoll
	)

	const AimPitch = CameraSway.SolveLagAngle(
		VerticalDelta,
		DeltaTime,
		Configuration.CameraSwayAimPitchScale,
		Configuration.CameraSwayMaxAimPitch
	)

	const NormalisedSpeed = CameraSway.SolveNormalisedSpeed(SolveHorizontalSpeed(), Configuration.CameraSwayMaxSpeed)

	SwayPhase = CameraSway.AdvancePhase(SwayPhase, DeltaTime, NormalisedSpeed, Configuration.CameraSwayWalkFrequency)

	const WalkRoll, WalkPitch = CameraSway.SolveWalkAngles(
		SwayPhase,
		NormalisedSpeed,
		Configuration.CameraSwayWalkRoll,
		Configuration.CameraSwayWalkPitch
	)

	const SmoothAlpha = ArmAiming.SolveLerpAlpha(Configuration.CameraSwaySmoothSpeed, DeltaTime)

	SwayRoll += (WalkRoll + AimRoll - SwayRoll) * SmoothAlpha
	SwayPitch += (WalkPitch + AimPitch - SwayPitch) * SmoothAlpha

	Camera.CFrame = Camera.CFrame * CameraSway.SolveOffset(SwayRoll, SwayPitch, SwayIntensity)
end

CharacterMaid:GiveTask(UserInputService.InputBegan:Connect(function(Input: InputObject, GameProcessed: boolean)
	if GameProcessed then
		return
	end

	if Input.UserInputType == Enum.UserInputType.MouseButton2 then
		FocusHeld = true
	end
end))

CharacterMaid:GiveTask(UserInputService.InputEnded:Connect(function(Input: InputObject)
	if Input.UserInputType == Enum.UserInputType.MouseButton2 then
		FocusHeld = false
	end
end))

CharacterMaid:GiveTask(RunService.RenderStepped:Connect(function(DeltaTime: number)
	UpdateAiming(DeltaTime)
end))

RunService:BindToRenderStep("FlashlightCamera", Enum.RenderPriority.Camera.Value + 1, function(DeltaTime: number)
	UpdateEmitter(DeltaTime)
	UpdateFocus(DeltaTime)
	UpdateCameraSway(DeltaTime)
end)

CharacterMaid:GiveTask(function()
	RunService:UnbindFromRenderStep("FlashlightCamera")

	const Camera = Workspace.CurrentCamera

	if Camera then
		Camera.FieldOfView = BaseFieldOfView
	end
end)

CharacterMaid:GiveTask(Observers.observeTag("Flashlight", function(Tool: Tool)
	if not Tool:IsA("Tool") then
		return nil
	end

	const Animator = Humanoid:FindFirstChildOfClass("Animator")

	if not Animator then
		return nil
	end

	AimingTool = Tool
	Tracks = Util.LoadAnimations(Animator)
	CreateEmitter(Tool)

	Util.PlayAnimation(Tracks, "Idle")
	Util.PlayAnimation(Tracks, "Equip")

	const ToolMaid = Maid.new()
	const SourceLight = FindSpotLight(Tool)

	if SourceLight then
		ToolMaid:GiveTask(Observers.observeProperty(SourceLight, "Enabled", function(Enabled)
			if Enabled == true then
				SourceLight.Enabled = false
			end

			return nil
		end))
	end

	ToolMaid:GiveTask(Tool.Activated:Connect(PlayClick))

	return function()
		ToolMaid:DoCleaning()
		Util.UnloadAnimations(Tracks)

		FocusHeld = false

		DestroyEmitter()

		if AimingTool == Tool then
			AimingTool = nil
		end
	end
end, AllowedAncestors))