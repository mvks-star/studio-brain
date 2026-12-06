---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Combat.luau"
lines: 352
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Combat.luau` (2026-12-06, 62ff3a5, 352 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("CombatConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))

local player = Players.LocalPlayer

local Combat = {}

local assets: Folder
local character: Model?
local animator: Animator?
local viewAnimator: Animator?
local tracks = {}
local punchCount, punchLocked = 0, false
local blockHeld = false
local cleanup = {}

local function track(item)
	table.insert(cleanup, item)
	return item
end

local function clear()
	for _, item in cleanup do
		if typeof(item) == "RBXScriptConnection" then
			item:Disconnect()
		elseif typeof(item) == "Instance" then
			item:Destroy()
		end
	end
	table.clear(cleanup)
	table.clear(tracks)
	viewAnimator = nil
end

local function registerStudioKeyframes()
	if not RunService:IsStudio() then
		return
	end
	local keyframes = assets:FindFirstChild("Keyframes")
	for _, style in (keyframes and keyframes:GetChildren() or {}) do
		local folder = assets.Animations:FindFirstChild(style.Name)
		for _, sequence in style:GetChildren() do
			local animation = folder and folder:FindFirstChild(sequence.Name)
			if animation and sequence:IsA("KeyframeSequence") then
				local ok, id = pcall(KeyframeSequenceProvider.RegisterKeyframeSequence, KeyframeSequenceProvider, sequence)
				if ok then
					animation.AnimationId = id
				end
			end
		end
	end
end

local function play(style: string, name: string, priority: Enum.AnimationPriority?)
	local folder = assets.Animations:FindFirstChild(style)
	local animation = folder and folder:FindFirstChild(name)
	local target = if style == "FirstPerson" then viewAnimator else animator
	if not target or not animation or animation.AnimationId == "" then
		return nil
	end
	local key = style .. name
	tracks[key] = tracks[key] or target:LoadAnimation(animation)
	local t = tracks[key]
	t.Priority = priority or Enum.AnimationPriority.Action
	t:Play()
	return t
end

local function shake(duration: number, strength: number)
	local camera = workspace.CurrentCamera
	local elapsed = 0
	while elapsed < duration do
		elapsed += RunService.RenderStepped:Wait()
		camera.CFrame *= CFrame.new((math.random() - 0.5) * 0.2 * strength, (math.random() - 0.5) * 0.2 * strength, 0)
	end
end

local function hitStop(duration: number)
	task.spawn(shake, 0.03, 1)
	for _, a in { animator, viewAnimator } do
		for _, t in a:GetPlayingAnimationTracks() do
			t:AdjustSpeed(0)
		end
	end
	task.delay(duration, function()
		for _, a in { animator, viewAnimator } do
			if a and a.Parent then
				for _, t in a:GetPlayingAnimationTracks() do
					t:AdjustSpeed(1)
				end
			end
		end
	end)
end

local function detect(stats, attackName: string)
	local hit = {}
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	task.spawn(function()
		for _ = 1, stats.HitboxAmount do
			local camera = workspace.CurrentCamera
			local any = false
			for _, part in workspace:GetPartBoundsInBox(camera.CFrame * stats.HitboxOffset, stats.HitboxSize, params) do
				local enemy = part:FindFirstAncestorOfClass("Model")
				local humanoid = enemy and enemy:FindFirstChildOfClass("Humanoid")
				if humanoid and humanoid.Health > 0 and enemy ~= character and not hit[enemy] and not enemy:GetAttribute("Immune") then
					hit[enemy] = true
					any = true
					RemoteBank.CombatHit:FireServer(attackName, enemy)
				end
			end
			if any then
				hitStop(Cfg.Timings.HitStop)
			end
			task.wait(Cfg.Timings.BasicAttackDamageWindow / math.max(stats.HitboxAmount, 1))
		end
	end)
end

local function buildViewmodel()
	local template = assets.Models:FindFirstChild("ViewportTemp")
	if not template then
		warn("[Combat] CombatAssets.Models.ViewportTemp missing, no arms in view")
		return
	end
	local model = track(template:Clone())
	model.Name = "KitViewmodel"
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
			part.Anchored = part.Name == "HumanoidRootPart"
			if part.Name == "Fake Left Arm" then
				part.Name = "Left Arm"
			elseif part.Name == "Fake Right Arm" then
				part.Name = "Right Arm"
			end
		end
	end
	local skin = character:FindFirstChild("RightLowerArm") or character:FindFirstChild("Right Arm")
	for _, name in { "Left Arm", "Right Arm" } do
		local arm = model:FindFirstChild(name)
		if arm and skin then
			arm.Color = skin.Color
		end
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	model.PrimaryPart = root
	local controller = Instance.new("AnimationController")
	controller.Parent = model
	viewAnimator = Instance.new("Animator")
	viewAnimator.Parent = controller
	local camera = workspace.CurrentCamera
	model.Parent = camera
	track(RunService.RenderStepped:Connect(function()
		root.CFrame = camera.CFrame
	end))
	local run = play("FirstPerson", "Run")
	if run then
		run:Stop()
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	track(RunService.Heartbeat:Connect(function()
		if run then
			local moving = humanoid.MoveDirection.Magnitude > 0
			if moving and not run.IsPlaying then
				run:Play()
			elseif not moving and run.IsPlaying then
				run:Stop()
			end
		end
	end))
	task.delay(0.1, play, "FirstPerson", "Idle", Enum.AnimationPriority.Idle)
end

local function attack()
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		RemoteBank.CombatAction:FireServer("BasicAttack")
	end
end

local function block(on: boolean)
	blockHeld = on
	RemoteBank.CombatAction:FireServer(if on then "BlockStart" else "BlockEnded")
	if not on and character then
		character:SetAttribute("Block", false)
	end
end

local fx = {}

function fx.Punch(name: string)
	if punchLocked then
		return
	end
	local t = play("FirstPerson", name)
	if not t then
		return
	end
	if not (character and character:GetAttribute("NoCooldowns")) then
		punchCount += 1
		if punchCount >= Cfg.PunchBurst.Count then
			punchCount, punchLocked = 0, true
			task.delay(Cfg.PunchBurst.Lock, function()
				punchLocked = false
			end)
		end
	end
	local stats = Cfg.Attacks.BasicAttack
	local fired = false
	local connection
	connection = t:GetMarkerReachedSignal("Hit"):Connect(function()
		fired = true
		connection:Disconnect()
		detect(stats, "BasicAttack")
	end)
	task.delay(t.Length > 0 and t.Length or 0.7, function()
		connection:Disconnect()
		if not fired then
			detect(stats, "BasicAttack")
		end
	end)
end

function fx.Block(name: string)
	local t = play("FirstPerson", name, Enum.AnimationPriority.Action3)
	if t then
		task.spawn(function()
			while blockHeld and t.IsPlaying do
				task.wait()
			end
			t:Stop()
		end)
	end
end

function fx.BlockEnded()
	blockHeld = false
end

function fx.Hit(root: BasePart, effectName: string, victim: Player?)
	local template = assets.VFX:FindFirstChild("HitEffects") and assets.VFX.HitEffects:FindFirstChild(effectName)
	if template and root and root.Parent then
		local effect = template:Clone()
		effect.CFrame = root.CFrame
		effect.Anchored = true
		effect.CanCollide = false
		effect.Parent = workspace
		for _, emitter in effect:GetDescendants() do
			if emitter:IsA("ParticleEmitter") then
				emitter:Emit(emitter:GetAttribute("EmitCount") or 1)
			end
		end
		task.delay(1.5, function()
			effect:Destroy()
		end)
	end
	if victim == player then
		task.spawn(shake, Cfg.Camera.ShakeOnHit.Duration, Cfg.Camera.ShakeOnHit.Strength)
	end
end

local function bindInput()
	track(UserInputService.InputBegan:Connect(function(input, processed)
		if processed then
			return
		end
		if input.UserInputType == Cfg.Input.Attack then
			attack()
			task.delay(Cfg.Input.AutoRepeat, function()
				while UserInputService:IsMouseButtonPressed(Cfg.Input.Attack) do
					attack()
					task.wait(Cfg.Input.AutoRepeat)
				end
			end)
		elseif input.KeyCode == Cfg.Input.Block then
			block(true)
		end
	end))
	track(UserInputService.InputEnded:Connect(function(input)
		if input.KeyCode == Cfg.Input.Block then
			block(false)
		end
	end))
	if Cfg.Input.TouchButtons and UserInputService.TouchEnabled then
		ContextActionService:BindAction("KitPunch", function(_, state)
			if state == Enum.UserInputState.Begin then
				attack()
			end
			return Enum.ContextActionResult.Sink
		end, true)
		ContextActionService:SetTitle("KitPunch", "Punch")
		ContextActionService:BindAction("KitBlock", function(_, state)
			if state == Enum.UserInputState.Begin then
				block(true)
			elseif state == Enum.UserInputState.End then
				block(false)
			end
			return Enum.ContextActionResult.Sink
		end, true)
		ContextActionService:SetTitle("KitBlock", "Block")
	end
end

local function onCharacter(newCharacter: Model)
	clear()
	character = newCharacter
	local humanoid = newCharacter:WaitForChild("Humanoid", 10)
	animator = humanoid and humanoid:WaitForChild("Animator", 10)
	if not animator then
		warn("[Combat] Animator missing on character")
		return
	end
	if Cfg.Camera.FirstPerson then
		buildViewmodel()
	end
	bindInput()
end

function Combat:Start()
	if not Cfg.Enabled then
		return
	end
	assets = ReplicatedStorage:WaitForChild(Cfg.AssetsFolder, 15)
	if not assets then
		warn("[Combat] ReplicatedStorage." .. Cfg.AssetsFolder .. " missing, combat off")
		return
	end
	registerStudioKeyframes()
	RemoteBank.CombatFx.OnClientEvent:Connect(function(kind, ...)
		if fx[kind] then
			fx[kind](...)
		end
	end)
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

return Combat
```
