--!strict

--[[
	Author: @skaterstudios
	Website: skaterstudios.com
	Discord Server: discord.gg/skaterstudios

	You may use this in your game attribution free. No credit required.
	You may not re-sell or re-distribute the system.
]]

const ReplicatedStorage = game:GetService("ReplicatedStorage")

const VfxConfiguration = require("../Shared/VfxConfiguration")

const SwimTrails = {}
SwimTrails.__index = SwimTrails

export type Fields = {
	Attachments: { Attachment },
	Emitters: { ParticleEmitter },
	Trails: { Trail },
	Beams: { Beam },
	Active: boolean,
}

export type SwimTrails = setmetatable<Fields, typeof(SwimTrails)>

const Limbs = { "RightHand", "LeftHand", "RightFoot", "LeftFoot" }
const R6Limbs = { RightHand = "Right Arm", LeftHand = "Left Arm", RightFoot = "Right Leg", LeftFoot = "Left Leg" }

--[[
	The template lives in the place, not in code, so it is looked up by name and
	narrowed rather than indexed as if the definitions file knew about it.
]]
function SwimTrails.FindTemplate(): Attachment?
	const System = ReplicatedStorage:FindFirstChild("SwimSystem")

	if System == nil then
		return nil
	end

	const Template = System:FindFirstChild("Trails")

	if Template == nil or not Template:IsA("Attachment") then
		return nil
	end

	return Template
end

function SwimTrails.Collect(self: SwimTrails, Root: Instance)
	for _, Descendant in Root:GetDescendants() do
		if Descendant:IsA("ParticleEmitter") then
			Descendant.Enabled = false
			table.insert(self.Emitters, Descendant)
		elseif Descendant:IsA("Trail") then
			Descendant.Enabled = false
			table.insert(self.Trails, Descendant)
		elseif Descendant:IsA("Beam") then
			Descendant.Enabled = false
			table.insert(self.Beams, Descendant)
		end
	end
end

function SwimTrails.new(Character: Model): SwimTrails
	const State: Fields = {
		Attachments = {},
		Emitters = {},
		Trails = {},
		Beams = {},
		Active = false,
	}

	const self: SwimTrails = setmetatable(State, SwimTrails)
	const Template = SwimTrails.FindTemplate()

	if Template == nil then
		return self
	end

	for _, LimbName in Limbs do
		const Limb = Character:FindFirstChild(LimbName) or Character:FindFirstChild(R6Limbs[LimbName] or LimbName)

		if Limb == nil or not Limb:IsA("BasePart") then
			continue
		end

		const Clone = Template:Clone()
		Clone.Parent = Limb

		table.insert(self.Attachments, Clone)
		SwimTrails.Collect(self, Clone)
	end

	return self
end

function SwimTrails.SetActive(self: SwimTrails, Active: boolean)
	const Enabled = Active and VfxConfiguration.Features.Trails

	if self.Active == Enabled then
		return
	end

	self.Active = Enabled

	for _, Emitter in self.Emitters do
		Emitter.Enabled = Enabled
	end

	for _, TrailInstance in self.Trails do
		TrailInstance.Enabled = Enabled
	end

	for _, BeamInstance in self.Beams do
		BeamInstance.Enabled = Enabled
	end
end

function SwimTrails.Destroy(self: SwimTrails)
	for _, Attachment in self.Attachments do
		Attachment:Destroy()
	end

	table.clear(self.Attachments)
	table.clear(self.Emitters)
	table.clear(self.Trails)
	table.clear(self.Beams)

	self.Active = false
end

return SwimTrails
